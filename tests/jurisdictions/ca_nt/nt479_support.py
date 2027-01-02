"""What the NT479 (cost of living tax credit, lines 1 to 21, 2025) tests share: composing the real
parts over a test-local form declaration, the figures the form prints and its arithmetic in
Decimal.

Each test composes the real Schedule 5, Schedule 8, T1 and NT479 line parts and types in the salary
and, where a test needs them, the optional T1 lines 24400, 25000 and 25600, the year of birth, the
spouse or common-law partner answer, the line 15 answer, the partner's net income and the line 18
amount. The form
declaration is made up here, exporting the lines read, unless a test passes the real `nt479.yaml`.

Form text (Form NT479, CRA 5012-TC, 2025, 5012-tc-25e.txt): "Line 1: Amount from line 23600 of
your return", "Line 2: Enter the total of amounts claimed on line 24400 and line 25000 of your
return.", "Line 3: Line 1 minus line 2 (if negative, enter "0")", "Line 4 and line 62450: Amount
claimed for foreign income from line 25600 of your return that is exempt under a tax treaty",
"Line 5: Line 3 minus line 4 (if negative, enter "0") Adjusted net income", "Line 6: Amount from
line 5 (all columns)", "Line 7: 0.00 | 12,000.00 | 48,000.00" (line 6 minus line 7 is line 8,
"cannot be negative"), "Line 9: Rate 2.6% | 1.25% | 1%", "Line 11: 0.00 | 312.00 | 762.00" (line
10 plus line 11 is line 12), "Line 13 and line 62460: Enter the amount from line 12 or $942,
whichever applies. Basic credit for self (maximum $942)", "Line 14: Basic supplement for self
350.00", "Line 15 and line 62470: If you had a spouse or common-law partner on December 31, 2025,
enter $350. If not, enter "0".", "Line 17: Enter the basic credit for self from line 13.", "Line
18 and line 62480: If you had a spouse or common-law partner on December 31, 2025, enter the basic
credit for self from their Form NT479. If not, enter "0".", "Line 20 and line 62490: Line 16 minus
line 19 (if negative, enter "0") Cost of living tax credit supplement", "If you were under 18
years of age on December 31, 2025, enter "0" on line 20 and continue on line 21.", "If your spouse
or common-law partner claimed the supplement for your family, enter "0" on line 20 and continue on
line 21." and "Line 21 and line 62510: Line 13 plus line 20 Enter this amount on line 47900 of your
return. Northwest Territories credit (maximum $942)"."""

from __future__ import annotations

from collections.abc import Iterator
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path
from textwrap import dedent
from typing import Any

import tax_engine.jurisdictions.ca_nt
from tax_engine.adapters.outbound.yaml_jurisdictions import YamlJurisdictionSource
from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.application.services.tax_computation import TaxComputationService
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.domain.kinds import AmountKind
from tax_engine.domain.registry import Namespace
from tax_engine.domain.worksheet import Worksheet
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tax_engine.jurisdictions.ca.catalog.personal_amounts import BIRTH_YEAR
from tests.federal_forms import FEDERAL_FORMS, form_part_names, form_parts
from tests.jurisdictions.ca_nt.support import (
    northwest_territories_capabilities,
    northwest_territories_kinds,
    northwest_territories_packages,
    northwest_territories_parameter_parsers,
    northwest_territories_units,
)

D = Decimal
CENT = D("0.01")
ZERO = D(0)
NT_PARTS = Path(tax_engine.jurisdictions.ca_nt.__file__).parent / "manifests" / "2025"
FORM_NAME = "ca-nt/nt479"
FORM_PART = NT_PARTS / "nt479.yaml"
BRACKETS = "ca-nt/cost_of_living_credit_brackets"
MAXIMUM = "ca-nt/cost_of_living_credit_maximum"
SUPPLEMENT_SELF = "ca-nt/cost_of_living_supplement_self"
SUPPLEMENT_SPOUSE = "ca-nt/cost_of_living_supplement_spouse"
CENT_ROUNDING = "ca-nt/cent_rounding"
LINE_1 = "ca-nt/nt479_net_income_line_1"
LINE_2 = "ca-nt/nt479_amounts_claimed_line_2"
LINE_3 = "ca-nt/nt479_net_income_less_amounts_claimed_line_3"
LINE_4 = "ca-nt/nt479_foreign_income_exempt_under_treaty_line_4"
LINE_5 = "ca-nt/nt479_adjusted_net_income_line_5"
LINE_7 = "ca-nt/nt479_bracket_lower_bound_line_7"
LINE_8 = "ca-nt/nt479_adjusted_net_income_over_lower_bound_line_8"
LINE_9 = "ca-nt/nt479_bracket_rate_line_9"
LINE_10 = "ca-nt/nt479_credit_on_excess_line_10"
LINE_11 = "ca-nt/nt479_bracket_credit_at_start_line_11"
LINE_12 = "ca-nt/nt479_credit_line_12"
LINE_13 = "ca-nt/nt479_basic_credit_line_13"
LINE_14 = "ca-nt/nt479_basic_supplement_for_self_line_14"
LINE_15_INPUT = "ca-nt/nt479_spouse_or_common_law_partner_line_15"
LINE_15 = "ca-nt/nt479_supplement_for_spouse_line_15"
LINE_16 = "ca-nt/nt479_supplement_line_16"
LINE_18_INPUT = "ca-nt/nt479_spouse_basic_credit_entered"
LINE_18 = "ca-nt/nt479_spouse_basic_credit_line_18"
PARTNER_BASIC_CREDIT = "ca-nt/nt479_partner_basic_credit"
LINE_19 = "ca-nt/nt479_basic_credits_line_19"
LINE_20_INPUT = "ca-nt/nt479_spouse_claimed_supplement"
LINE_20_CONDITIONS = "ca-nt/nt479_line_20_conditions"
LINE_20 = "ca-nt/nt479_cost_of_living_supplement_line_20"
LINE_13_PLUS_20 = "ca-nt/nt479_basic_credit_plus_supplement"
LINE_21 = "ca-nt/nt479_northwest_territories_credit_line_21"
ALL_LINES = (
    LINE_1,
    LINE_2,
    LINE_3,
    LINE_4,
    LINE_5,
    LINE_7,
    LINE_8,
    LINE_9,
    LINE_10,
    LINE_11,
    LINE_12,
    LINE_13,
    LINE_14,
    LINE_15,
    LINE_16,
    LINE_18,
    LINE_19,
    LINE_20,
    LINE_21,
)
# The three columns as printed: lower bound (line 7), rate (line 9) and line 11. "Line 5 is $12,000
# or less" is column 1, so a line 5 exactly at a bound is in the lower column.
COLUMNS = [
    (D("0.00"), D("0.026"), D("0.00")),
    (D("12000.00"), D("0.0125"), D("312.00")),
    (D("48000.00"), D("0.01"), D("762.00")),
]
MAXIMUM_CREDIT = D("942")
SUPPLEMENT = D("350")
PARTNER = "ca/spouse_or_common_law_partner_on_december_31"
PARTNER_CHECKED = (
    "ca/t1_lines_copied_by_provinces.spouse_or_common_law_partner_on_december_31_checked"
)
PARTNER_NET_INCOME = "ca/spouse_net_income_line_4"
PARTNER_NET_INCOME_RECORDS = "ca/schedule_5.spouse_net_income_line_4_if_spouse"
T1_LINE_24400 = "ca/t1_line_24400"
T1_LINE_25000 = "ca/t1_line_25000"
T1_LINE_25600 = "ca/t1_line_25600"
T1_PARTS = form_part_names(
    "t1_taxable_income", "t1_employment_income", "t1_lines_copied_by_provinces"
)

HEADER = dedent("""\
    jurisdiction: CA-NT
    version: 1
    valid_from_tax_year: 2025
    outputs: []
    capabilities: []
    """)

# (salary, T1 line 23600): the salary less the enhanced CPP deduction (T1 line 22215).
NET_INCOMES = [
    ("3500", "3500.00"),
    ("10000", "9935.00"),
    ("14000", "13895.00"),
    ("20000", "19835.00"),
    ("30000", "29735.00"),
    ("70000", "69335.00"),
]


def cent(amount: Decimal) -> Decimal:
    return amount.quantize(CENT, rounding=ROUND_HALF_UP)


def net_income(salary: Decimal) -> Decimal:
    """T1 line 23600 for a salary-only filer (2025): the salary less the enhanced CPP deduction,
    1% of the earnings from $3,500 to $71,300 plus 4% of the earnings from $71,300 to $81,200,
    each rounded half-up to the cent."""
    enhanced = cent(max(min(salary, D("71300")) - D("3500"), D(0)) * D("0.01"))
    second = cent(max(min(salary, D("81200")) - D("71300"), D(0)) * D("0.04"))
    return salary - enhanced - second


def column(line_5: Decimal) -> tuple[Decimal, Decimal, Decimal]:
    """The lower bound (line 7), the rate (line 9) and line 11 printed for the column line 5 falls
    in; a line 5 at a column's upper bound is in that column."""
    chosen = COLUMNS[0]
    for each in COLUMNS:
        if line_5 > each[0]:
            chosen = each
    return chosen


def basic_credit(line_5: Decimal) -> Decimal:
    """Lines 7 to 13 for a line 5, by the form's arithmetic."""
    lower, rate, line_11 = column(line_5)
    return min(cent(max(line_5 - lower, ZERO) * rate) + line_11, MAXIMUM_CREDIT)


def derived(
    salary: Decimal,
    *,
    spouse: bool = False,
    partner_net_income: Decimal = ZERO,
    aged_18_or_older: bool = True,
    spouse_claimed: bool = False,
) -> dict[str, Decimal]:
    """Lines 5 and 7 to 21 by the form's arithmetic in Decimal (no T1 lines 24400, 25000, 25600)."""
    line_5 = net_income(salary)
    lower, rate, line_11 = column(line_5)
    line_8 = max(line_5 - lower, D(0))
    line_10 = cent(line_8 * rate)
    line_12 = line_10 + line_11
    line_13 = min(line_12, MAXIMUM_CREDIT)
    line_15 = SUPPLEMENT if spouse else D(0)
    line_16 = SUPPLEMENT + line_15
    line_18 = basic_credit(max(partner_net_income, ZERO)) if spouse else D(0)
    line_19 = line_13 + line_18
    line_20 = max(line_16 - line_19, D(0)) if aged_18_or_older and not spouse_claimed else D(0)
    return {
        LINE_5: line_5,
        LINE_7: lower,
        LINE_8: line_8,
        LINE_9: rate,
        LINE_10: line_10,
        LINE_11: line_11,
        LINE_12: line_12,
        LINE_13: line_13,
        LINE_14: SUPPLEMENT,
        LINE_15: line_15,
        LINE_16: line_16,
        LINE_18: line_18,
        LINE_19: line_19,
        LINE_20: line_20,
        LINE_21: min(line_13 + line_20, MAXIMUM_CREDIT),
    }


def line_parts() -> list[Path]:
    """Every NT479 line part (`nt479_line_*.yaml`), whatever the implementer splits them into."""
    return sorted(NT_PARTS.glob("nt479_line_*.yaml"))


def steps(*, reference: str | None = None, name: str | None = None) -> list[dict[str, Any]]:
    """The capability selections of the NT479 line parts with this printed `reference` (or this
    capability `name`), in part-file order."""
    import yaml

    found: list[dict[str, Any]] = []
    for path in line_parts():
        part = yaml.safe_load(path.read_text(encoding="utf-8"))
        assert isinstance(part, dict)
        assert part["form"] == {"name": FORM_NAME}, path.name
        for step in part.get("capabilities", []):
            if (reference is None or step.get("reference") == reference) and (
                name is None or step["name"] == name
            ):
                found.append(step)
    return found


def _form(exports: tuple[str, ...]) -> str:
    listed = "\n".join(f"    - {each}" for each in exports)
    return f"form:\n  name: {FORM_NAME}\n  required: true\n  exports:\n{listed}\ncapabilities: []\n"


def _part_files(include_form: bool, federal: tuple[str, ...]) -> Iterator[Path]:
    yield from form_parts("schedule_5", "schedule_8")
    for name in (*T1_PARTS, *federal):
        yield next(FEDERAL_FORMS.rglob(name))
    if include_form:
        yield FORM_PART
    yield from line_parts()


def service(
    tmp_path: Path,
    exports: tuple[str, ...] = ALL_LINES,
    *,
    real_form: bool = False,
    federal: tuple[str, ...] = (),
    declarations: tuple[str, ...] = (),
) -> TaxComputationService:
    folder = tmp_path / "manifests" / "2025"
    folder.mkdir(parents=True)
    (folder / "00_header.yaml").write_text(HEADER, encoding="utf-8")
    if not real_form:
        (folder / "01_form.yaml").write_text(_form(exports), encoding="utf-8")
    for number, text in enumerate(declarations):
        (folder / f"01_declaration_{number}.yaml").write_text(text, encoding="utf-8")
    for number, part in enumerate(dict.fromkeys(_part_files(real_form, federal)), start=2):
        (folder / f"{number:02d}_{part.name}").write_text(
            part.read_text(encoding="utf-8"), encoding="utf-8"
        )
    roots = {**northwest_territories_packages().roots(), Namespace("ca-nt"): tmp_path}
    return TaxComputationService(
        YamlJurisdictionSource(roots, northwest_territories_kinds(), northwest_territories_units()),
        YamlParameterSource(
            northwest_territories_packages().roots(),
            northwest_territories_parameter_parsers(),
            northwest_territories_units(),
        ),
        northwest_territories_capabilities(),
    )


def worksheets(
    tmp_path: Path,
    salary: str,
    *,
    t1_24400: str | None = None,
    t1_25000: str | None = None,
    t1_25600: str | None = None,
    birth_year: int | None = None,
    spouse: int | None = None,
    partner_net_income: str | None = None,
    line_15: int | None = None,
    line_18: str | None = None,
    spouse_claimed: int | None = None,
    exports: tuple[str, ...] = ALL_LINES,
    real_form: bool = False,
    federal: tuple[str, ...] = (),
    declarations: tuple[str, ...] = (),
) -> dict[str, tuple[Worksheet, ...]]:
    kinds = northwest_territories_kinds()
    given: list[Artifact[Any]] = [Artifact(EMPLOYMENT_INCOME, D(salary))]
    for identifier, value in (
        (T1_LINE_24400, t1_24400),
        (T1_LINE_25000, t1_25000),
        (T1_LINE_25600, t1_25600),
    ):
        if value is not None:
            given.append(Artifact(kinds.kind(identifier), D(value)))
    if birth_year is not None:
        given.append(Artifact(BIRTH_YEAR, birth_year))
    if spouse is not None:
        given.append(Artifact(kinds.kind(PARTNER), spouse))
    if partner_net_income is not None:
        given.append(Artifact(kinds.kind(PARTNER_NET_INCOME), D(partner_net_income)))
    if line_15 is not None:
        given.append(Artifact(kinds.kind(LINE_15_INPUT), line_15))
    if line_18 is not None:
        given.append(Artifact(kinds.kind(LINE_18_INPUT), D(line_18)))
    if spouse_claimed is not None:
        given.append(Artifact(kinds.kind(LINE_20_INPUT), spouse_claimed))
    return service(
        tmp_path, exports, real_form=real_form, federal=federal, declarations=declarations
    ).compute(TaxCalculationRequest(JurisdictionCode("CA-NT"), 2025, tuple(given)))


def sheet(
    tmp_path: Path,
    salary: str,
    *,
    t1_24400: str | None = None,
    t1_25000: str | None = None,
    t1_25600: str | None = None,
    birth_year: int | None = None,
    spouse: int | None = None,
    partner_net_income: str | None = None,
    line_15: int | None = None,
    line_18: str | None = None,
    spouse_claimed: int | None = None,
) -> Worksheet:
    (result,) = worksheets(
        tmp_path,
        salary,
        t1_24400=t1_24400,
        t1_25000=t1_25000,
        t1_25600=t1_25600,
        birth_year=birth_year,
        spouse=spouse,
        partner_net_income=partner_net_income,
        line_15=line_15,
        line_18=line_18,
        spouse_claimed=spouse_claimed,
    )[FORM_NAME]
    return result


def figure(result: Worksheet, identifier: str) -> Decimal:
    found = northwest_territories_kinds().kind(identifier)
    assert isinstance(found, AmountKind)
    return result.get(found).value


def assert_step(step: dict[str, Any], **expected: Any) -> None:
    """The step has every given key with exactly the given value (a title or a unit the ticket
    does not settle is left out of `expected`)."""
    assert {key: step.get(key) for key in expected} == expected
