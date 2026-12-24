"""NS428 (2025) line 19, add lines 9 to 18, from the salary alone, real parts.

Form text (Form NS428, CRA 5003-C, confirmed 26 Nov 2026 from CRA's PDF; its text version matches
on these lines): "Add lines 9 to 18." The sum reads line 9 (basic personal amount), line 10 (age
amount), line 13 (spouse or common-law partner amount) and line 16 (amount for an eligible
dependant) and line 18 (amount for young children); lines 13 and 16 are blank where no partner or
dependant net income is given and are read as 0, and line 18 is 0.00 where no child is listed.
Line 17 is not built.
"""

from __future__ import annotations

from collections.abc import Iterator
from decimal import Decimal
from pathlib import Path
from textwrap import dedent
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca
import tax_engine.jurisdictions.ca_ns
from tax_engine.adapters.outbound.yaml_jurisdictions import YamlJurisdictionSource
from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.application.services.tax_computation import TaxComputationService
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.domain.kinds import AmountKind
from tax_engine.domain.registry import Namespace
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tax_engine.jurisdictions.ca_ns.catalog import NS428_CREDITS_SUBTOTAL_LINE_19
from tax_engine.registrations import artifact_kinds
from tests.federal_forms import form_parts
from tests.jurisdictions.ca_ns.ns428_credits_support import CHART_PARTS
from tests.jurisdictions.ca_ns.ns428_tax_support import children
from tests.jurisdictions.ca_ns.support import (
    nova_scotia_capabilities,
    nova_scotia_kinds,
    nova_scotia_packages,
    nova_scotia_parameter_parsers,
    nova_scotia_units,
)
from tests.kinds import non_negative

D = Decimal
NS_PARTS = Path(tax_engine.jurisdictions.ca_ns.__file__).parent / "manifests" / "2025"
LINE_PART = NS_PARTS / "ns428_line_19.yaml"
IDENTIFIER = "ca-ns/ns428_credits_subtotal_line_19"
FEDERAL_FORM_NAMES = (
    "schedule_5",
    "schedule_8",
    "t2204",
    "t1_employment_income",
    "t1_taxable_income",
    "t1_lines_copied_by_provinces",
    "schedule_9",
)
NS_PART_NAMES = (
    "ns428_line_9.yaml",
    "ns428_line_10_worksheet_lines_1_to_3.yaml",
    "ns428_line_10_worksheet_lines_4_to_7.yaml",
    "ns428_line_10.yaml",
    "ns428_line_11.yaml",
    "ns428_line_12.yaml",
    "ns428_line_13.yaml",
    "ns428_eligible_dependant.yaml",
    "ns428_line_14.yaml",
    "ns428_line_15.yaml",
    "ns428_line_16.yaml",
    "ns428_line_16_copy.yaml",
    *CHART_PARTS,
    "ns428_line_19.yaml",
)

HEADER = dedent("""\
    jurisdiction: CA-NS
    version: 1
    valid_from_tax_year: 2025
    outputs: []
    capabilities: []
    """)
FORM = dedent("""\
    form:
      name: ca-ns/ns428
      required: true
      exports:
        - ca-ns/ns428_credits_subtotal_line_19
    capabilities: []
    """)


def _part_files() -> Iterator[Path]:
    for form in FEDERAL_FORM_NAMES:
        yield from form_parts(form)
    for name in NS_PART_NAMES:
        yield NS_PARTS / name


def _service(tmp_path: Path) -> TaxComputationService:
    """The engine over a temporary Nova Scotia manifest of a test header, a form declaration
    and the real part files, every other namespace being the package list's own. The header and
    the form declaration are made up here, because the shared scaffold owns them."""
    folder = tmp_path / "manifests" / "2025"
    folder.mkdir(parents=True)
    (folder / "00_header.yaml").write_text(HEADER, encoding="utf-8")
    (folder / "01_form.yaml").write_text(FORM, encoding="utf-8")
    for number, found in enumerate(dict.fromkeys(_part_files()), start=2):
        text = found.read_text(encoding="utf-8")
        (folder / f"{number:02d}_{found.name}").write_text(text, encoding="utf-8")
    roots = {**nova_scotia_packages().roots(), Namespace("ca-ns"): tmp_path}
    return TaxComputationService(
        YamlJurisdictionSource(roots, nova_scotia_kinds(), nova_scotia_units()),
        YamlParameterSource(
            nova_scotia_packages().roots(),
            nova_scotia_parameter_parsers(),
            nova_scotia_units(),
        ),
        nova_scotia_capabilities(),
    )


def _value(
    tmp_path: Path,
    salary: str,
    partner: str | None = None,
    dependant: str | None = None,
    born: tuple[tuple[int, int, int], ...] = (),
) -> Decimal:
    given: list[Artifact[Any]] = [Artifact(EMPLOYMENT_INCOME, D(salary))]
    if born:
        given.append(children(*born))
    if partner is not None:
        given.append(Artifact(artifact_kinds().kind("ca/spouse_net_income_line_4"), D(partner)))
        given.append(
            Artifact(artifact_kinds().kind("ca/spouse_or_common_law_partner_on_december_31"), 1)
        )
    if dependant is not None:
        given.append(
            Artifact(artifact_kinds().kind("ca/eligible_dependant_net_income_line_4"), D(dependant))
        )
    worksheets = _service(tmp_path).compute(
        TaxCalculationRequest(JurisdictionCode("CA-NS"), 2025, tuple(given))
    )
    (sheet,) = worksheets["ca-ns/ns428"]
    return D(sheet.get(nova_scotia_kinds().kind(IDENTIFIER)).value)


CASES = [("20000", "11744.00"), ("200000", "11744.00")]


@pytest.mark.parametrize(("salary", "expected"), CASES)
def test_line_19_at_the_salary(tmp_path: Path, salary: str, expected: str) -> None:
    assert _value(tmp_path, salary) == D(expected)


@pytest.mark.parametrize(
    ("partner", "expected"), [("0", "23488.00"), ("5000", "19362.00"), ("20000", "11744.00")]
)
def test_line_19_adds_the_partner_amount_line_13_gives(
    tmp_path: Path, partner: str, expected: str
) -> None:
    assert _value(tmp_path, "70000", partner) == D(expected)


@pytest.mark.parametrize(
    ("dependant", "expected"), [("0", "23488.00"), ("5000", "19362.00"), ("20000", "11744.00")]
)
def test_line_19_adds_the_dependant_amount_line_16_gives(
    tmp_path: Path, dependant: str, expected: str
) -> None:
    assert _value(tmp_path, "70000", dependant=dependant) == D(expected)


def test_line_19_adds_the_amount_for_young_children_line_18_gives(tmp_path: Path) -> None:
    # Born 15 June 2021: 1 July to 1 December, 6 months; born 31 January 2025: 1 February on, 11.
    # 17 months at $100 is 1,700.00 on line 18, so 11,744.00 + 1,700.00.
    assert _value(tmp_path, "70000", born=((2025, 6, 15), (2025, 1, 31))) == D("13444.00")


def _part() -> dict[str, Any]:
    part = yaml.safe_load(LINE_PART.read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    return part


def test_the_kind_is_a_registered_non_negative_amount_kind() -> None:
    kind = nova_scotia_kinds().kind(IDENTIFIER)

    assert isinstance(kind, AmountKind)
    assert non_negative(kind)
    assert kind is NS428_CREDITS_SUBTOTAL_LINE_19
    assert IDENTIFIER in nova_scotia_kinds().identifiers()


def test_the_part_names_the_form_and_has_the_one_step() -> None:
    part = _part()

    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": "ca-ns/ns428"}
    (step,) = part["capabilities"]
    assert step == {
        "name": "core/sum",
        "reference": "19",
        "unit": "ca/cad",
        "params": {"rounding": "ca-ns/cent_rounding"},
        "consumes": {
            "parts": [
                "ca-ns/basic_personal_amount",
                "ca-ns/ns428_age_amount_line_10",
                "ca-ns/ns428_spouse_amount_line_13",
                "ca-ns/ns428_eligible_dependant_amount_copied_line_16",
                "ca-ns/ns428_young_children_amount_line_18",
            ]
        },
        "blank": {
            "ca-ns/ns428_spouse_amount_line_13": "0",
            "ca-ns/ns428_eligible_dependant_amount_copied_line_16": "0",
        },
        "produces": {"output": IDENTIFIER},
    }
