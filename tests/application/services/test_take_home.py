"""TakeHomeService answers what tax-service's take-home answer was when it did the mapping itself.

`take_home_answers.json` holds the answers tax-service gave for every province and year it serves,
at three salaries; the trace is kept as a hash and the number of lines of each form, at $70,000.
"""

from __future__ import annotations

import hashlib
import json
import threading
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, replace
from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest

from tax_engine import build_take_home, build_tax_computation
from tax_engine.adapters.inbound.take_home_text import EnglishTakeHomeText
from tax_engine.adapters.outbound.yaml_jurisdictions import YamlJurisdictionSource
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.application.models.calculation_result import TaxCalculationResult
from tax_engine.application.models.take_home import (
    TraceEntry,
    UnitDescription,
)
from tax_engine.application.models.take_home_inputs import TakeHomeInput
from tax_engine.application.models.take_home_inputs_request import TakeHomeInputsRequest
from tax_engine.application.models.take_home_request import TakeHomeRequest
from tax_engine.application.ports.jurisdiction_source import JurisdictionSource
from tax_engine.application.ports.tax_calculation import TaxCalculation
from tax_engine.application.services.take_home import TakeHomeService
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.errors import NotFoundError
from tax_engine.domain.jurisdiction import Jurisdiction
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.jurisdictions.ca.catalog.personal_amounts import BIRTH_YEAR
from tax_engine.registrations import JURISDICTIONS, artifact_kinds, units
from tests.manifest_support import real_manifest

ANSWERS: list[dict[str, Any]] = json.loads(
    (Path(__file__).parent / "take_home_answers.json").read_text()
)


@pytest.fixture(scope="module")
def service() -> TakeHomeService:
    return build_take_home()


def _unit(unit: UnitDescription) -> dict[str, Any]:
    return {
        "name": unit.name,
        "placement": unit.placement,
        "singular": unit.singular,
        "plural": unit.plural,
        "spaced": unit.spaced,
        "as_percentage": unit.as_percentage,
    }


def _entry(entry: TraceEntry) -> dict[str, Any]:
    return {
        "label": entry.label,
        "name": entry.name,
        "reference": entry.reference,
        "amount": None if entry.amount is None else str(entry.amount),
        "text": entry.text,
        "unit": None if entry.unit is None else _unit(entry.unit),
    }


@dataclass(frozen=True)
class Case:
    answer: dict[str, Any]

    def __repr__(self) -> str:
        a = self.answer
        return f"{a['jurisdiction']}-{a['year']}-{a['salary']}"


@pytest.mark.parametrize("case", [Case(a) for a in ANSWERS], ids=repr)
def test_answers_match_what_tax_service_gave(service: TakeHomeService, case: Case) -> None:
    want = case.answer
    got = service.compute(
        TakeHomeRequest(
            JurisdictionCode(want["jurisdiction"]),
            want["year"],
            Decimal(want["salary"]),
            include_rates=True,
            include_trace="trace_sha256" in want,
        )
    )
    assert {f.name: str(f.amount) for f in got.figures} == want["figures"]
    assert all(isinstance(f.amount, Decimal) for f in got.figures)
    assert str(got.income_tax) == want["income_tax"]
    assert str(got.total_deductions) == want["total_deductions"]
    assert str(got.take_home) == want["take_home"]
    assert _unit(got.unit) == want["unit"]
    for rate, key in (
        (got.average_tax_rate, "average_tax_rate"),
        (got.marginal_tax_rate, "marginal_tax_rate"),
    ):
        assert rate is not None
        assert str(rate.value) == want[key]["value"]
        assert _unit(rate.unit) == want[key]["unit"]
    if "trace_sha256" not in want:
        assert got.trace is None
        return
    assert got.trace is not None
    assert [{"form": t.form, "lines": len(t.lines)} for t in got.trace] == want["trace_forms"]
    shown = [
        {"form": t.form, "name": t.name, "lines": [_entry(line) for line in t.lines]}
        for t in got.trace
    ]
    digest = hashlib.sha256(
        json.dumps(shown, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()
    assert digest == want["trace_sha256"]


def test_ontario_2025_at_seventy_thousand(service: TakeHomeService) -> None:
    got = service.compute(TakeHomeRequest(JurisdictionCode("CA-ON"), 2025, Decimal(70000)))
    assert got.take_home == Decimal("53468.68")
    assert got.salary == Decimal("70000.00")


def test_rates_are_left_out_unless_asked_for(service: TakeHomeService) -> None:
    request = TakeHomeRequest(JurisdictionCode("CA-ON"), 2025, Decimal(70000))
    assert request.include_rates is False
    got = service.compute(request)
    assert got.average_tax_rate is None
    assert got.marginal_tax_rate is None


def test_average_rate_is_total_deductions_over_salary(service: TakeHomeService) -> None:
    got = service.compute(
        TakeHomeRequest(JurisdictionCode("CA-ON"), 2025, Decimal(70000), include_rates=True)
    )
    assert got.average_tax_rate is not None
    assert got.average_tax_rate.value == Decimal("0.2362")
    assert got.average_tax_rate.unit.name == "core/percent"


@pytest.mark.parametrize(
    ("salary", "ei"),
    [("2000", "0.00"), ("2001", "1.00"), ("2033", "33.00"), ("2100", "34.23")],
)
def test_ei_is_the_figure_the_form_uses_for_the_credit(
    service: TakeHomeService, salary: str, ei: str
) -> None:
    got = service.compute(TakeHomeRequest(JurisdictionCode("CA-ON"), 2026, Decimal(salary)))
    assert {f.name: str(f.amount) for f in got.figures}["ei"] == ei


def test_average_rate_is_rounded_by_the_dataset_rule_of_the_tax_year(
    service: TakeHomeService,
) -> None:
    got = service.compute(
        TakeHomeRequest(JurisdictionCode("CA-ON"), 2026, Decimal(70000), include_rates=True)
    )
    assert got.average_tax_rate is not None
    assert got.average_tax_rate.value == got.average_tax_rate.value.quantize(Decimal("0.0001"))


def test_trace_is_left_out_unless_asked_for(service: TakeHomeService) -> None:
    request = TakeHomeRequest(JurisdictionCode("CA-ON"), 2025, Decimal(70000))
    assert request.include_trace is False
    assert service.compute(request).trace is None


def _listed(benefits: Any) -> list[tuple[str, str | None, str]]:
    return [(b.title, b.reference, str(b.amount)) for b in benefits]


def test_ontario_lists_its_three_return_benefits_with_zeros(service: TakeHomeService) -> None:
    got = service.compute(TakeHomeRequest(JurisdictionCode("CA-ON"), 2025, Decimal(20000)))
    assert _listed(got.return_benefits) == [
        ("Canada workers benefit (CWB)", "45300", "1633.00"),
        ("Refundable medical expense supplement", "45200", "0.00"),
        ("Provincial or territorial credits", "47900", "0.00"),
    ]
    assert got.other_benefits == ()
    assert all(b.unit.name == "ca/cad" for b in got.return_benefits)
    at_seventy = service.compute(TakeHomeRequest(JurisdictionCode("CA-ON"), 2025, Decimal(70000)))
    assert [str(b.amount) for b in at_seventy.return_benefits] == ["0.00", "0.00", "0.00"]


def test_benefits_do_not_change_take_home(service: TakeHomeService) -> None:
    got = service.compute(TakeHomeRequest(JurisdictionCode("CA-ON"), 2025, Decimal(20000)))
    assert got.take_home == Decimal("20000") - got.total_deductions
    assert got.take_home == Decimal("18532.16")


def test_british_columbia_take_home_is_unchanged_by_its_lists(service: TakeHomeService) -> None:
    got = service.compute(TakeHomeRequest(JurisdictionCode("CA-BC"), 2025, Decimal(70000)))
    assert got.take_home == Decimal("54217.74")
    assert [b.reference for b in got.return_benefits] == ["45300", "45200", "47900"]


def test_nunavut_cost_of_living_credit_shows_in_provincial_credits(
    service: TakeHomeService,
) -> None:
    got = service.compute(TakeHomeRequest(JurisdictionCode("CA-NU"), 2025, Decimal(70000)))
    assert _listed(got.return_benefits)[2] == (
        "Provincial or territorial credits",
        "47900",
        "1386.70",
    )


def test_quebec_lists_its_own_return_and_other_benefits(service: TakeHomeService) -> None:
    got = service.compute(TakeHomeRequest(JurisdictionCode("CA-QC"), 2025, Decimal(20000)))
    assert _listed(got.return_benefits) == [
        ("Refundable medical expense supplement", "45200", "0.00"),
        ("Canada workers benefit (CWB)", "45300", "2679.07"),
        ("Tax credits respecting the work premium", "456", "584.02"),
    ]
    assert _listed(got.other_benefits) == [("Solidarity Tax Credit", None, "363.00")]
    assert got.take_home == Decimal("18455.19")
    at_seventy = service.compute(TakeHomeRequest(JurisdictionCode("CA-QC"), 2025, Decimal(70000)))
    assert [str(b.amount) for b in at_seventy.return_benefits] == ["0.00"] * 3
    assert [str(b.amount) for b in at_seventy.other_benefits] == ["0.00"]


def test_savings_come_off_the_take_home_and_are_listed(service: TakeHomeService) -> None:
    answers = {
        "ca/rrsp_contributions_march_to_december": Decimal("3000"),
        "ca/rrsp_contributions_january_to_march": Decimal("2000"),
    }
    request = TakeHomeRequest(JurisdictionCode("CA-ON"), 2025, Decimal(70000), inputs=answers)
    got = service.compute(request)
    assert [(s.reference, s.amount) for s in got.savings] == [
        ("4", Decimal("5000")),
        ("1", Decimal(0)),
    ]
    assert all(s.unit.name == "ca/cad" for s in got.savings)
    assert got.total_savings == Decimal("5000.00")
    assert got.take_home == Decimal(70000) - got.total_deductions - got.total_savings


class _WithoutTakeHome:
    """The real jurisdictions, each manifest as if it declared no take-home figures."""

    def __init__(self, source: JurisdictionSource) -> None:
        self._source = source

    def get_jurisdiction(self, code: JurisdictionCode) -> Jurisdiction:
        found = self._source.get_jurisdiction(code)
        return Jurisdiction(found.code, tuple(replace(m, take_home=None) for m in found.manifests))


def test_a_jurisdiction_that_declares_no_take_home_figures_is_not_found(
    service: TakeHomeService,
) -> None:
    source = YamlJurisdictionSource(JURISDICTIONS.roots(), artifact_kinds(), units())
    bare = TakeHomeService(
        _WithoutTakeHome(source),
        build_tax_computation(),
        EnglishTakeHomeText(),
    )
    with pytest.raises(NotFoundError, match="CA-ON 2025"):
        bare.compute(TakeHomeRequest(JurisdictionCode("CA-ON"), 2025, Decimal(70000)))


@pytest.mark.parametrize(
    ("year", "figures", "take_home"),
    [
        (
            2025,
            {
                "income_tax": "14678.32",
                "qpp_base": "3591.00",
                "qpp_enhanced": "665.00",
                "qpp2": "0.00",
                "ei": "860.67",
                "qpip": "345.80",
            },
            "49859.21",
        ),
        (
            2026,
            {
                "income_tax": "14346.59",
                "qpp_base": "3524.50",
                "qpp_enhanced": "665.00",
                "qpp2": "0.00",
                "ei": "895.70",
                "qpip": "301.00",
            },
            "50267.21",
        ),
    ],
)
# The income tax is both returns' total payable less the refundable Quebec abatement (5005-R line
# 44000): at $70,000 in 2026 15,540.41 - 1,193.82 = 14,346.59 (Umar, 25 Nov 2026).
def test_quebec_takes_off_both_returns_the_pension_plan_ei_and_qpip(
    service: TakeHomeService, year: int, figures: dict[str, str], take_home: str
) -> None:
    got = service.compute(TakeHomeRequest(JurisdictionCode("CA-QC"), year, Decimal(70000)))
    assert {f.name: str(f.amount) for f in got.figures} == figures
    assert str(got.take_home) == take_home
    assert str(got.income_tax) == figures["income_tax"]
    assert got.average_tax_rate is None  # rates are left out unless asked for
    assert got.marginal_tax_rate is None


@pytest.mark.parametrize(
    "code",
    [
        "CA-ON",
        "CA-AB",
        "CA-BC",
        "CA-MB",
        "CA-NB",
        "CA-NL",
        "CA-NS",
        "CA-NT",
        "CA-NU",
        "CA-PE",
        "CA-SK",
        "CA-QC",
        "CA-YT",
    ],
)
@pytest.mark.parametrize("year", [2025, 2026])
@pytest.mark.parametrize("salary", ["0", "100", "2050", "70000", "250000"])
def test_the_average_rate_is_the_total_deductions_over_the_salary_in_every_jurisdiction(
    service: TakeHomeService, code: str, year: int, salary: str
) -> None:
    # The return's steps and the take-home block each list the deductions; this keeps them equal.
    got = service.compute(
        TakeHomeRequest(JurisdictionCode(code), year, Decimal(salary), include_rates=True)
    )

    assert got.average_tax_rate is not None
    expected = (
        Decimal(0)
        if got.salary == 0
        else (got.total_deductions / got.salary).quantize(
            Decimal("0.0001"), rounding="ROUND_HALF_UP"
        )
    )
    assert got.average_tax_rate.value == expected


def test_quebec_has_an_average_rate_with_qpip_in_it_and_a_marginal_rate(
    service: TakeHomeService,
) -> None:
    got = service.compute(
        TakeHomeRequest(JurisdictionCode("CA-QC"), 2025, Decimal(70000), include_rates=True)
    )
    assert got.average_tax_rate is not None
    assert got.average_tax_rate.value == Decimal("0.2877")
    assert got.marginal_tax_rate is not None
    # By hand 0.4193671 (see the Quebec marginal rate values test); the engine rounds the marginal
    # rate half-up to 0.0001 like the average rate.
    assert got.marginal_tax_rate.value == Decimal("0.4194")
    assert got.marginal_tax_rate.unit.name == "core/percent"


@pytest.mark.parametrize(
    ("code", "salary", "rate"),
    [
        # 2026 at the exact edges of the CPP bands ($74,600) and the end of the federal basic
        # personal amount taper ($259,609): a contribution band reads the band that starts there,
        # a bracket or taper reads the band below, so the rate matches a cent either side.
        ("CA-ON", "74599.99", "0.3436"),
        ("CA-ON", "74600", "0.3246"),
        ("CA-ON", "74600.01", "0.3246"),
        ("CA-ON", "259608.99", "0.4982"),
        ("CA-ON", "259609", "0.4982"),
        ("CA-ON", "259609.01", "0.5353"),
        ("CA-QC", "74599.99", "0.4182"),
        ("CA-QC", "74600", "0.3905"),
        ("CA-QC", "74600.01", "0.3905"),
        ("CA-QC", "259608.99", "0.5021"),
        ("CA-QC", "259609", "0.5021"),
        ("CA-QC", "259609.01", "0.5331"),
    ],
)
def test_the_marginal_rate_at_an_edge_matches_the_cent_either_side(
    service: TakeHomeService, code: str, salary: str, rate: str
) -> None:
    got = service.compute(
        TakeHomeRequest(JurisdictionCode(code), 2026, Decimal(salary), include_rates=True)
    )

    assert got.marginal_tax_rate is not None
    assert got.marginal_tax_rate.value == Decimal(rate)


class _WithBirthYear:
    """A computation that gives every request a year of birth, as a caller that gives one does."""

    def __init__(self, inner: TaxCalculation, born: int) -> None:
        self._inner = inner
        self._born = born

    def compute(self, request: TaxCalculationRequest) -> TaxCalculationResult:
        return self._inner.compute(
            TaxCalculationRequest(
                request.jurisdiction,
                request.tax_year,
                (*request.artifacts, Artifact(BIRTH_YEAR, self._born)),
            )
        )


@pytest.mark.parametrize(
    ("code", "born", "salary", "rate"),
    [
        # No CPP (QPP in Quebec) months: under 18 all year, or 70 (73 in Quebec) or older all year
        # (Schedule 8 line A is 0). No contribution is charged, none is in the rate, and the
        # take-home answers at $0 and across $2,000 to $2,033 without an error.
        ("CA-ON", 2010, "0", "0.0000"),
        ("CA-ON", 2010, "2000", "1.0000"),
        ("CA-ON", 2010, "2033", "1.0000"),
        ("CA-ON", 2010, "20000", "0.1540"),
        ("CA-ON", 1955, "0", "0.0000"),
        ("CA-ON", 1955, "2033", "1.0000"),
        ("CA-ON", 1955, "20000", "0.0163"),
        ("CA-QC", 2010, "0", "0.0000"),
        ("CA-QC", 2010, "2033", "0.0173"),
        ("CA-QC", 2010, "20000", "0.1322"),
        ("CA-QC", 1952, "2033", "0.0173"),
        ("CA-QC", 1952, "20000", "0.0173"),
    ],
)
def test_a_filer_with_no_contribution_months_pays_no_contribution_and_has_none_in_the_rate(
    code: str, born: int, salary: str, rate: str
) -> None:
    source = YamlJurisdictionSource(JURISDICTIONS.roots(), artifact_kinds(), units())
    service = TakeHomeService(
        source, _WithBirthYear(build_tax_computation(), born), EnglishTakeHomeText()
    )

    got = service.compute(
        TakeHomeRequest(JurisdictionCode(code), 2026, Decimal(salary), include_rates=True)
    )

    contributions = [f for f in got.figures if "pp" in f.name]
    assert contributions
    assert all(f.amount == Decimal("0.00") for f in contributions)
    assert got.marginal_tax_rate is not None
    assert got.marginal_tax_rate.value == Decimal(rate)


@pytest.mark.parametrize(
    ("code", "year", "salary", "rate"),
    [
        # At $2,000 of salary EI starts to charge a dollar for a dollar (T2204 line 7) and, in
        # Quebec, the QPIP premium applies (Schedule 10), so the rate at the edge matches the cent
        # above it; the cent below it has neither.
        ("CA-ON", 2025, "1999.99", "0.0000"),
        ("CA-ON", 2025, "2000", "1.0000"),
        ("CA-ON", 2025, "2000.01", "1.0000"),
        ("CA-ON", 2026, "2000", "1.0000"),
        ("CA-QC", 2025, "1999.99", "0.0000"),
        ("CA-QC", 2025, "2000", "1.0049"),
        ("CA-QC", 2025, "2000.01", "1.0049"),
        ("CA-QC", 2026, "1999.99", "0.0000"),
        ("CA-QC", 2026, "2000", "1.0043"),
        ("CA-QC", 2026, "2000.01", "1.0043"),
    ],
)
def test_the_marginal_rate_at_2000_of_salary_matches_the_cent_above_it(
    service: TakeHomeService, code: str, year: int, salary: str, rate: str
) -> None:
    got = service.compute(
        TakeHomeRequest(JurisdictionCode(code), year, Decimal(salary), include_rates=True)
    )

    assert got.marginal_tax_rate is not None
    assert got.marginal_tax_rate.value == Decimal(rate)


class _Counting:
    """The real jurisdictions, counting each lookup (and failing the first `fail` of them)."""

    def __init__(self, source: JurisdictionSource, fail: int = 0) -> None:
        self._source = source
        self._fail = fail
        self.calls: list[JurisdictionCode] = []
        self._lock = threading.Lock()

    def get_jurisdiction(self, code: JurisdictionCode) -> Jurisdiction:
        with self._lock:
            self.calls.append(code)
            failing = len(self.calls) <= self._fail
        if failing:
            raise NotFoundError(f"no jurisdiction {code}")
        return self._source.get_jurisdiction(code)


def _counted(fail: int = 0) -> tuple[TakeHomeService, _Counting]:
    real = YamlJurisdictionSource(JURISDICTIONS.roots(), artifact_kinds(), units())
    counting = _Counting(real, fail)
    return TakeHomeService(counting, build_tax_computation(), EnglishTakeHomeText()), counting


def _request(code: str = "CA-ON", year: int = 2025, salary: int = 70000) -> TakeHomeRequest:
    return TakeHomeRequest(JurisdictionCode(code), year, Decimal(salary))


def test_the_jurisdiction_is_read_once_per_jurisdiction_and_year() -> None:
    counted, counting = _counted()
    counted.compute(_request(salary=70000))
    counted.compute(_request(salary=90000))
    assert counting.calls == [JurisdictionCode("CA-ON")]


def test_another_year_or_jurisdiction_is_read_separately() -> None:
    counted, counting = _counted()
    counted.compute(_request("CA-ON", 2025))
    counted.compute(_request("CA-ON", 2026))
    counted.compute(_request("CA-QC", 2025))
    counted.compute(_request("CA-ON", 2025))
    counted.compute(_request("CA-ON", 2026))
    counted.compute(_request("CA-QC", 2025))
    assert counting.calls == [JurisdictionCode("CA-ON")] * 2 + [JurisdictionCode("CA-QC")]


def test_a_failed_lookup_is_not_cached() -> None:
    counted, counting = _counted(fail=1)
    with pytest.raises(NotFoundError):
        counted.compute(_request())
    assert counted.compute(_request()).take_home == Decimal("53468.68")
    assert len(counting.calls) == 2


def test_a_jurisdiction_without_take_home_figures_raises_on_every_call() -> None:
    source = YamlJurisdictionSource(JURISDICTIONS.roots(), artifact_kinds(), units())
    counting = _Counting(_WithoutTakeHome(source))
    bare = TakeHomeService(counting, build_tax_computation(), EnglishTakeHomeText())
    for _ in range(2):
        with pytest.raises(NotFoundError, match="CA-ON 2025"):
            bare.compute(_request())


@pytest.mark.parametrize("case", [Case(a) for a in ANSWERS[:3]], ids=repr)
def test_a_cached_answer_equals_the_first_one(case: Case) -> None:
    want = case.answer
    counted, _ = _counted()
    request = TakeHomeRequest(
        JurisdictionCode(want["jurisdiction"]), want["year"], Decimal(want["salary"])
    )
    first = counted.compute(request)
    second = counted.compute(request)
    assert second == first
    assert str(second.take_home) == want["take_home"]


def test_concurrent_callers_of_a_cold_key_read_once() -> None:
    counted, counting = _counted()
    workers = 8
    barrier = threading.Barrier(workers)

    def run(_: int) -> Decimal:
        barrier.wait()
        return counted.compute(_request()).take_home

    with ThreadPoolExecutor(workers) as pool:
        results = list(pool.map(run, range(workers)))
    assert results == [Decimal("53468.68")] * workers
    assert counting.calls == [JurisdictionCode("CA-ON")]


SALARY = "ca/employment_income"
BIRTH = "ca/birth_year"
DAYS_1 = "ca/t2222_line_1_days"
DAYS_2 = "ca/t2222_line_2_days"
BC_MONTHS = "ca-bc/bc479_renters_months_line_37"
MB_MONTHS = "ca-mb/mb479_months_rented_line_37"
MB_DAYS = "ca-mb/mb479_days_at_address_line_24"
ALL_CODES = ["AB", "BC", "MB", "NB", "NL", "NS", "NT", "NU", "ON", "PE", "QC", "SK", "YT"]
RRSP_DEC = "ca/rrsp_contributions_march_to_december"
RRSP_MAR = "ca/rrsp_contributions_january_to_march"
RRSP_LIMIT = "ca/rrsp_deduction_limit"
FHSA_2025 = "ca/fhsa_contributions_in_2025"
RRSP_TITLES = {
    RRSP_DEC: "Contributions made from March 4 to December 31",
    RRSP_MAR: "Contributions made from January 1 to March 2",
    RRSP_LIMIT: "RRSP deduction limit",
    FHSA_2025: (
        "Total contributions made to your FHSAs in the tax year (box 18 of your T4FHSA slips)"
    ),
}


def _inputs_of(service: TakeHomeService, code: str, year: int = 2025) -> dict[str, TakeHomeInput]:
    got = service.inputs(TakeHomeInputsRequest(JurisdictionCode(f"CA-{code}"), year))
    return {item.name: item for item in got.inputs}


@pytest.mark.parametrize("code", ALL_CODES)
def test_every_input_of_the_manifest_is_listed_with_its_flag(
    service: TakeHomeService, code: str
) -> None:
    manifest = real_manifest(f"CA-{code}")
    listed = _inputs_of(service, code)
    assert list(listed) == [d.name for d in manifest.inputs]
    assert {name for name, item in listed.items() if not item.optional} == {
        d.name for d in manifest.inputs if d.required
    }
    assert SALARY in listed
    assert not listed[SALARY].optional
    assert listed[BIRTH].optional


def test_the_salary_is_listed_as_the_form_prints_it(service: TakeHomeService) -> None:
    salary = _inputs_of(service, "ON")[SALARY]
    assert (salary.title, salary.reference, salary.kind, salary.optional) == (
        "Employment income",
        "10100",
        "amount",
        False,
    )
    assert salary.unit is not None
    assert salary.unit.name == "ca/cad"


def test_the_birth_year_is_an_optional_count_with_no_limit(service: TakeHomeService) -> None:
    birth = _inputs_of(service, "ON")[BIRTH]
    assert (birth.title, birth.kind, birth.optional) == ("Year of birth", "count", True)
    assert birth.unit is None


@pytest.mark.parametrize("code", ["BC"])
def test_an_input_of_one_jurisdiction_is_not_listed_for_the_others(
    service: TakeHomeService, code: str
) -> None:
    assert BC_MONTHS in _inputs_of(service, code)
    assert all(BC_MONTHS not in _inputs_of(service, other) for other in ALL_CODES if other != code)


@pytest.mark.parametrize("code", ["NT", "NU", "YT"])
def test_the_territories_list_both_days_lines(service: TakeHomeService, code: str) -> None:
    listed = _inputs_of(service, code)
    assert [listed[name].reference for name in (DAYS_1, DAYS_2)] == ["1", "2"]


def test_manitoba_months_and_days_carry_no_unit(service: TakeHomeService) -> None:
    listed = _inputs_of(service, "MB")
    assert (listed[MB_MONTHS].unit, listed[MB_DAYS].unit) == (None, None)


@pytest.mark.parametrize(
    ("code", "name", "answer"),
    [
        ("ON", BIRTH, 1950),
        ("BC", BC_MONTHS, 6),
        ("YT", DAYS_1, 365),
        ("MB", MB_MONTHS, Decimal(12)),
    ],
)
def test_a_listed_optional_input_is_accepted_by_compute(
    service: TakeHomeService, code: str, name: str, answer: int | Decimal
) -> None:
    assert _inputs_of(service, code)[name].optional
    request = TakeHomeRequest(
        JurisdictionCode(f"CA-{code}"), 2025, Decimal(70000), inputs={name: answer}
    )
    assert service.compute(request).salary == Decimal("70000.00")


@pytest.mark.parametrize(("code", "year"), [("CA-ON", 2019), ("CA-ZZ", 2025), ("EX-AA", 2025)])
def test_an_unsupported_jurisdiction_or_year_is_not_found(
    service: TakeHomeService, code: str, year: int
) -> None:
    with pytest.raises(NotFoundError):
        service.inputs(TakeHomeInputsRequest(JurisdictionCode(code), year))


def test_a_jurisdiction_that_declares_no_take_home_figures_has_no_inputs_to_list() -> None:
    source = YamlJurisdictionSource(JURISDICTIONS.roots(), artifact_kinds(), units())
    bare = TakeHomeService(_WithoutTakeHome(source), build_tax_computation(), EnglishTakeHomeText())
    with pytest.raises(NotFoundError, match="CA-ON 2025"):
        bare.inputs(TakeHomeInputsRequest(JurisdictionCode("CA-ON"), 2025))


def _cwb(service: TakeHomeService, code: str, year: int, born: int | None) -> Decimal:
    inputs = {} if born is None else {BIRTH: born}
    request = TakeHomeRequest(JurisdictionCode(f"CA-{code}"), year, Decimal(20000), inputs=inputs)
    (cwb,) = (b for b in service.compute(request).return_benefits if b.reference == "45300")
    return cwb.amount


@pytest.mark.parametrize("year", [2025, 2026])
@pytest.mark.parametrize(
    "code", ["ON", "AB", "BC", "MB", "SK", "NL", "NS", "NT", "NU", "PE", "NB", "YT", "QC"]
)
def test_the_canada_workers_benefit_is_paid_only_from_age_19(
    service: TakeHomeService, code: str, year: int
) -> None:
    full = _cwb(service, code, year, None)
    assert full > 0
    assert _cwb(service, code, year, 1980) == full
    assert _cwb(service, code, year, year - 19) == full
    assert _cwb(service, code, year, year - 18) == Decimal("0.00")
    assert _cwb(service, code, year, year - 17) == Decimal("0.00")


@pytest.mark.parametrize(
    "code", ["ON", "AB", "BC", "MB", "SK", "NL", "NS", "NT", "NU", "PE", "NB", "YT"]
)
@pytest.mark.parametrize(
    "answer",
    ["ca/spouse_or_common_law_partner_on_december_31", "ca/parent_of_a_child"],
)
def test_an_under_19_filer_with_a_spouse_or_a_child_is_paid_the_canada_workers_benefit(
    service: TakeHomeService, code: str, answer: str
) -> None:
    def paid(inputs: dict[str, int | Decimal]) -> Decimal:
        request = TakeHomeRequest(
            JurisdictionCode(f"CA-{code}"), 2025, Decimal(20000), inputs=inputs
        )
        (cwb,) = (b for b in service.compute(request).return_benefits if b.reference == "45300")
        return cwb.amount

    given: dict[str, int | Decimal] = {answer: 1}
    if answer == "ca/spouse_or_common_law_partner_on_december_31":
        given["ca/spouse_net_income_line_4"] = Decimal(0)
    assert paid({BIRTH: 2007, **given}) == paid(given)


# NT479 line 21, the cost of living tax credit with the family supplement, is T1 line 47900.
@pytest.mark.parametrize(
    ("salary", "partner_net_income", "credit"),
    [("10000", "0", "700.00"), ("30000", "5000", "570.00"), ("10000", "50000", "258.31")],
)
def test_the_northwest_territories_credit_follows_the_partner_answer_and_net_income(
    service: TakeHomeService, salary: str, partner_net_income: str, credit: str
) -> None:
    request = TakeHomeRequest(
        JurisdictionCode("CA-NT"),
        2025,
        Decimal(salary),
        inputs={
            "ca/spouse_or_common_law_partner_on_december_31": 1,
            "ca/spouse_net_income_line_4": Decimal(partner_net_income),
        },
    )
    (got,) = (b for b in service.compute(request).return_benefits if b.reference == "47900")
    assert str(got.amount) == credit


def test_a_line_15_answer_of_0_leaves_the_northwest_territories_credit_for_self_only(
    service: TakeHomeService,
) -> None:
    request = TakeHomeRequest(
        JurisdictionCode("CA-NT"),
        2025,
        Decimal("10000"),
        inputs={
            "ca/spouse_or_common_law_partner_on_december_31": 1,
            "ca/spouse_net_income_line_4": Decimal("5000"),
            "ca-nt/nt479_spouse_or_common_law_partner_line_15": 0,
        },
    )
    (got,) = (b for b in service.compute(request).return_benefits if b.reference == "47900")
    assert str(got.amount) == "350.00"


def test_northwest_territories_lists_the_partner_answer_and_the_line_15_answer(
    service: TakeHomeService,
) -> None:
    listed = _inputs_of(service, "NT")
    assert "ca/spouse_or_common_law_partner_on_december_31" in listed
    assert "ca-nt/nt479_spouse_or_common_law_partner_line_15" in listed


@pytest.mark.parametrize("code", ["ON", "QC"])
def test_the_rrsp_and_fhsa_questions_are_listed_as_optional_inputs_with_the_form_titles(
    service: TakeHomeService, code: str
) -> None:
    listed = _inputs_of(service, code)
    for name, title in RRSP_TITLES.items():
        assert (listed[name].title, listed[name].optional) == (title, True)


@pytest.mark.parametrize("code", ["ON", "QC"])
def test_rrsp_and_fhsa_contributions_lower_the_income_tax_without_any_other_answer(
    service: TakeHomeService, code: str
) -> None:
    def income_tax(inputs: dict[str, int | Decimal]) -> Decimal:
        request = TakeHomeRequest(
            JurisdictionCode(f"CA-{code}"), 2025, Decimal(70000), inputs=inputs
        )
        return service.compute(request).income_tax

    base = income_tax({})
    rrsp = income_tax({RRSP_DEC: Decimal(3000), RRSP_MAR: Decimal(2000)})
    assert rrsp == income_tax({RRSP_DEC: Decimal(5000)}) < base
    # A limit below the contributions caps the deduction; a blank limit lets them all through.
    assert base > income_tax({RRSP_DEC: Decimal(5000), RRSP_LIMIT: Decimal(1000)}) > rrsp
    # The FHSA deduction stops at the $8,000 annual amount.
    fhsa = income_tax({FHSA_2025: Decimal(8000)})
    assert fhsa < rrsp
    assert income_tax({FHSA_2025: Decimal(9000)}) == fhsa
