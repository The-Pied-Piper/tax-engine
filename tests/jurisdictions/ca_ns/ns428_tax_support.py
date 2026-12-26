"""What the NS428 Part C line tests (lines 54 to 85, 2025) share: composing the real parts over a
test-local form declaration, the optional lines a caller may type in, and the figures the form
arithmetic gives for a salary-only filer.

Each test composes the federal forms the form reads (Schedule 8, T2204, Schedule 9, T691, the T1
employment income, taxable income and copied-lines forms) and every real NS428 line part, and types
in only the salary plus the optional lines the test is about. The real form part declares no exports
yet, so the form declaration is made up here, exporting the lines read.
"""

from __future__ import annotations

from decimal import Decimal
from itertools import count
from pathlib import Path
from typing import Any

import yaml

from tax_engine.adapters.outbound.yaml_jurisdictions import YamlJurisdictionSource
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.application.services.tax_computation import TaxComputationService
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.domain.record_list import RecordList
from tax_engine.domain.registry import Namespace
from tax_engine.domain.worksheet import Worksheet
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tests.federal_forms import form_parts
from tests.jurisdictions.ca_ns import ns428_credits_support as base
from tests.jurisdictions.ca_ns.ns428_credits_support import parameter_source
from tests.jurisdictions.ca_ns.support import (
    nova_scotia_capabilities,
    nova_scotia_kinds,
    nova_scotia_packages,
    nova_scotia_units,
)

D = Decimal
NS_PARTS = base.NS_PARTS
FORM_NAME = base.FORM_NAME
FEDERAL_FORM_NAMES = (*base.FEDERAL_FORM_NAMES, "t691")

LINE_8 = "ca-ns/ns428_tax_on_taxable_income_line_8"
LINE_52 = base.LINE_52
LINE_54 = "ca-ns/ns428_tax_on_split_income_line_54"
LINE_55 = "ca-ns/ns428_tax_line_55"
LINE_57 = "ca-ns/ns428_dividend_tax_credit_line_57"
LINE_58_AMOUNT = "ca-ns/ns428_minimum_tax_carryover_amount_line_58"
LINE_58 = "ca-ns/ns428_minimum_tax_carryover_line_58"
LINE_59 = "ca-ns/ns428_credits_subtotal_line_59"
LINE_60 = "ca-ns/ns428_tax_line_60"
LINE_61_AMOUNT = "ca-ns/ns428_minimum_tax_t691_amount_line_61"
LINE_61 = "ca-ns/ns428_minimum_tax_additional_line_61"
LINE_62 = "ca-ns/ns428_tax_line_62"
LINE_63 = "ca-ns/ns428_provincial_foreign_tax_credit_line_63"
LINE_64 = "ca-ns/ns428_tax_after_credits_line_64"
LINE_85 = "ca-ns/ns428_tax_line_85"
LINE_99 = "ca-ns/ns428_nova_scotia_tax_line_99"
LINE_86_INPUT = "ca-ns/ns428_political_contributions_line_86"
LINE_86_AT_RATE = "ca-ns/ns428_political_contributions_credit_at_rate_line_86"
LINE_86_MAXIMUM = "ca-ns/ns428_political_contribution_credit_maximum"
LINE_86 = "ca-ns/ns428_political_contributions_credit_line_86"
LINE_87 = "ca-ns/ns428_tax_line_87"
LINE_88_INPUT = "ca-ns/ns428_food_bank_donations_line_88"
LINE_88 = "ca-ns/ns428_food_bank_credit_line_88"
LINE_89 = "ca-ns/ns428_tax_line_89"
LINE_90_INPUT = "ca-ns/ns428_labour_sponsored_shares_cost_line_90"
LINE_90_AT_RATE = "ca-ns/ns428_labour_sponsored_credit_at_rate_line_90"
LINE_90_MAXIMUM = "ca-ns/ns428_labour_sponsored_credit_maximum"
LINE_90 = "ca-ns/ns428_labour_sponsored_credit_line_90"
LINE_91 = "ca-ns/ns428_tax_line_91"
LINE_92 = "ca-ns/ns428_equity_tax_credit_line_92"
LINE_93 = "ca-ns/ns428_tax_line_93"
LINE_94 = "ca-ns/ns428_innovation_equity_tax_credit_line_94"
LINE_95 = "ca-ns/ns428_tax_line_95"
LINE_96 = "ca-ns/ns428_venture_capital_tax_credit_line_96"
LINE_97 = "ca-ns/ns428_tax_line_97"
_RUNS = count()
# An optional input that, typed in with a salary of 20,000, takes the net income below 0.
NEGATIVE_NET_INCOME = "ca/social_benefits_repayment"
LINE_65 = "ca-ns/ns428_net_income_line_65"
LINE_66_A = "ca-ns/ns428_uccb_repayment_line_21300"
LINE_66_B = "ca-ns/ns428_rdsp_income_repayment_line_23200"
LINE_66 = "ca-ns/ns428_uccb_rdsp_repayments_line_66"
LINE_67 = "ca-ns/ns428_family_income_line_67"
LINE_68_A = "ca-ns/ns428_uccb_income_line_11700"
LINE_68_B = "ca-ns/ns428_rdsp_income_line_12500"
LINE_68 = "ca-ns/ns428_uccb_rdsp_income_line_68"
LINE_69 = "ca-ns/ns428_family_income_less_uccb_rdsp_line_69"
# Column 2 (your spouse or common-law partner) of lines 65 to 69, and line 70 which adds line 69 of
# both columns. The partner's net income is Schedule 5 line 4's answer, asked once.
PARTNER_NET_INCOME = "ca/spouse_net_income_line_4"
SPOUSE_ANSWER = "ca/spouse_or_common_law_partner_on_december_31"
LINE_65_C2 = "ca-ns/ns428_spouse_net_income"
LINE_66_C2_A = "ca-ns/ns428_uccb_repayment_line_21300_column_2"
LINE_66_C2_B = "ca-ns/ns428_rdsp_income_repayment_line_23200_column_2"
LINE_66_C2 = "ca-ns/ns428_spouse_uccb_rdsp_repayments_line_66"
LINE_67_C2 = "ca-ns/ns428_spouse_family_income_line_67"
LINE_68_C2_A = "ca-ns/ns428_uccb_income_line_11700_column_2"
LINE_68_C2_B = "ca-ns/ns428_rdsp_income_line_12500_column_2"
LINE_68_C2 = "ca-ns/ns428_spouse_uccb_rdsp_income_line_68"
LINE_69_C2 = "ca-ns/ns428_spouse_family_income_less_uccb_rdsp_line_69"
LINE_70 = "ca-ns/ns428_adjusted_family_income_line_70"
LINE_71 = "ca-ns/low_income_reduction_basic"
LINE_72 = "ca-ns/ns428_low_income_reduction_spouse_line_72"
LINE_73 = "ca-ns/ns428_low_income_reduction_dependant_line_73"
LINE_74_BEFORE_MAXIMUM = "ca-ns/ns428_low_income_reduction_line_74_before_maximum"
LINE_74 = "ca-ns/ns428_low_income_reduction_line_74"
CHART = "ca-ns/young_children_chart"
CHART_MONTHS = "ca-ns/young_children_eligible_months"
LINE_58229 = "ca-ns/ns428_young_children_months_line_58229"
LINE_18_AMOUNT = "ca-ns/young_children_amount_per_month_line_18"
LINE_18 = "ca-ns/ns428_young_children_amount_line_18"
LINE_19 = "ca-ns/ns428_credits_subtotal_line_19"
LINE_75_INPUT = "ca-ns/ns428_dependent_children_number_line_75"
LINE_75_AMOUNT = "ca-ns/dependent_children_amount_line_75"
LINE_75 = "ca-ns/ns428_dependent_children_reduction_line_75"
LINE_76 = "ca-ns/ns428_low_income_reduction_line_76"
CLAIMABLE = "ca-ns/ns428_low_income_reduction_claimable"
EXCLUSIONS_COUNT = "ca-ns/ns428_low_income_reduction_exclusions_count"
LINE_80 = "ca-ns/low_income_reduction_base_amount"
LINE_81 = "ca-ns/ns428_line_81"
LINE_83 = "ca-ns/ns428_line_83"
LINE_84 = "ca-ns/ns428_low_income_reduction_line_84"
INPUTS = {
    "uccb_repayment": "ca/uccb_repayment",
    "rdsp_income_repayment": "ca/rdsp_income_repayment",
    "uccb_income": "ca/uccb_income",
    "rdsp_income": "ca/rdsp_income",
    "spouse_uccb_repayment": LINE_66_C2_A,
    "spouse_rdsp_income_repayment": LINE_66_C2_B,
    "spouse_uccb_income": LINE_68_C2_A,
    "spouse_rdsp_income": LINE_68_C2_B,
}

# (salary, line 69 = adjusted family income, line 81, line 83, line 84, line 85): the ticket's
# figures.
REDUCTION_CASES = [
    ("20000", "19835.00", "4835.00", "241.75", "58.25", "552.33"),
    ("30000", "29735.00", "14735.00", "736.75", "0.00", "1422.86"),
    ("70000", "69335.00", "54335.00", "2716.75", "0.00", "7213.10"),
]
# Boundaries: a salary whose adjusted family income is exactly 15,000.00 (reduction 300.00) and
# exactly 21,000.00 (reduction 0.00).
AT_BASE = ("15116.16", "15000.00", "0.00", "0.00", "300.00")
AT_GONE = ("21176.77", "21000.00", "6000.00", "300.00", "0.00")
CARRYOVER = "ca/minimum_tax_carryover"
RATE = "ca-ns/minimum_tax_rate"

# (salary, line 8 = 53 = 55, line 52 = 56 = 59, line 60 = 62 = 64): the ticket's figures, each
# derived by hand from the form's arithmetic.
CASES = [
    ("20000", "1743.50", "1132.92", "610.58"),
    ("30000", "2613.71", "1190.85", "1422.86"),
    ("70000", "8629.45", "1416.35", "7213.10"),
]


def _part_names() -> list[Path]:
    def number(path: Path) -> int:
        return int(path.name.split("_")[2].split(".")[0])

    lines = sorted(NS_PARTS.glob("ns428_line_*.yaml"), key=lambda path: (number(path), path.name))
    return [
        NS_PARTS / "ns428_eligible_dependant.yaml",
        NS_PARTS / "ns428_low_income_reduction_inputs.yaml",
        *lines,
    ]


def _form(exports: tuple[str, ...]) -> str:
    listed = "\n".join(f"    - {each}" for each in exports)
    return f"form:\n  name: {FORM_NAME}\n  required: true\n  exports:\n{listed}\ncapabilities: []\n"


def service(tmp_path: Path, exports: tuple[str, ...]) -> TaxComputationService:
    """The engine over a temporary Nova Scotia manifest of a test header, a form declaration and
    every real line part of the form, the other namespaces being the package list's own. Line 99 is
    the form's last line and nothing reads it, so it is always exported with the requested ones."""
    folder = tmp_path / "manifests" / "2025"
    folder.mkdir(parents=True)
    (folder / "00_header.yaml").write_text(base.HEADER, encoding="utf-8")
    (folder / "01_s2_form.yaml").write_text(base.NS428_S2_FORM, encoding="utf-8")
    (folder / "01_form.yaml").write_text(
        _form(tuple(dict.fromkeys((*exports, LINE_99)))), encoding="utf-8"
    )
    parts = [*form_parts(*FEDERAL_FORM_NAMES), *_part_names()]
    for number, part in enumerate(dict.fromkeys(parts), start=2):
        (folder / f"{number:02d}_{part.name}").write_text(
            part.read_text(encoding="utf-8"), encoding="utf-8"
        )
    roots = {**nova_scotia_packages().roots(), Namespace("ca-ns"): tmp_path}
    return TaxComputationService(
        YamlJurisdictionSource(roots, nova_scotia_kinds(), nova_scotia_units()),
        parameter_source(),
        nova_scotia_capabilities(),
    )


def children(*born: tuple[int, int, int]) -> Artifact[Any]:
    """The shared list of children, one record for each date of birth (year, month, day)."""
    kinds = nova_scotia_kinds()
    list_kind: Any = kinds.kind("ca/children")
    fields = [kinds.kind(f"ca/child_birth_{part}") for part in ("year", "month", "day")]
    records = [dict(zip(fields, date, strict=True)) for date in born]
    return Artifact(list_kind, RecordList(list_kind.fields, records))


def request(
    salary: str,
    given: dict[str, str] | None = None,
    born: tuple[tuple[int, int, int], ...] = (),
) -> TaxCalculationRequest:
    """The request for `salary`, with the optional lines in `given` (kind identifier to amount)
    typed in and, when `born` is not empty, the children with those dates of birth."""
    kinds = nova_scotia_kinds()
    typed: list[Artifact[Any]] = [Artifact(EMPLOYMENT_INCOME, D(salary))]
    if born:
        typed.append(children(*born))
    answers = dict(given or {})
    if PARTNER_NET_INCOME in answers:
        # The partner's net income counts only with a spouse or common-law partner.
        answers.setdefault(SPOUSE_ANSWER, "1")
    for identifier, amount in answers.items():
        kind = kinds.kind(identifier)
        typed.append(Artifact(kind, kind.value_type(amount)))
    return TaxCalculationRequest(JurisdictionCode("CA-NS"), 2025, tuple(typed))


def sheet(
    tmp_path: Path,
    salary: str,
    exports: tuple[str, ...],
    given: dict[str, str] | None = None,
    born: tuple[tuple[int, int, int], ...] = (),
) -> Worksheet:
    """The form's sheet for `salary`, with the optional lines in `given` typed in and the
    children with the dates of birth in `born`."""
    worksheets = service(tmp_path, exports).compute(request(salary, given, born))
    (result,) = worksheets[FORM_NAME]
    return result


def value(worksheet: Worksheet, identifier: str) -> Decimal:
    return base.value(worksheet, identifier)


def line(
    tmp_path: Path,
    salary: str,
    identifier: str,
    given: dict[str, str] | None = None,
    born: tuple[tuple[int, int, int], ...] = (),
) -> Decimal:
    """The figure of the kind `identifier` on the form's sheet for `salary`."""
    # Line 64 is read by a later form, so it is always exported; the requested kind joins it.
    exports = tuple(dict.fromkeys((identifier, LINE_64)))
    return value(sheet(tmp_path / f"run{next(_RUNS)}", salary, exports, given, born), identifier)


def is_blank(
    tmp_path: Path, salary: str, identifier: str, given: dict[str, str] | None = None
) -> bool:
    """Whether the kind `identifier` is blank on the form's sheet for `salary`."""
    exports = tuple(dict.fromkeys((identifier, LINE_64)))
    worksheet = sheet(tmp_path / f"run{next(_RUNS)}", salary, exports, given)
    return worksheet.get(nova_scotia_kinds().kind(identifier)).is_blank


def part(name: str) -> dict[str, Any]:
    """The real part file `name`, parsed."""
    parsed = yaml.safe_load((NS_PARTS / name).read_text(encoding="utf-8"))
    assert isinstance(parsed, dict)
    return parsed
