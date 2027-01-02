"""What the NU479 (cost of living tax credit, lines 1 to 14, 2025) tests share: composing the real
parts over a test-local form declaration, the figures the form prints and its arithmetic in Decimal.

Each test composes the real Schedule 8, T1 and NU479 line parts and types in the salary and, where
a test needs them, the optional T1 lines 24400, 25000 and 25600. The form declaration is made up
here, exporting the lines read, unless a test passes the real `nu479.yaml`.

Form text (Form NU479, CRA 5014-TC, 2025, 5014-tc-25e.txt): "Line 1: Enter your net income from
line 23600 of your return.", "Line 2: Enter the total of amounts claimed on lines 24400 and 25000
of your return.", "Line 3: Line 1 minus line 2 (if negative, enter "0")", "Line 4 and line 62450:
Enter the amount claimed for foreign income from line 25600 of your return that is exempt under a
tax treaty.", "Line 5: Line 3 minus line 4 (if negative, enter "0") Adjusted net income", "Line 6:
Amount from line 5", "Line 7: Applicable rate 2%", "Line 8: Line 6 multiplied by the percentage
from line 7 Basic credit (maximum $1,500)", "Line 10: Base amount $60,000.00", "Line 11: Line 9
minus line 10 (if negative, enter "0")", "Line 12: Applicable rate 2%", "Line 13: Cost of living
supplement (maximum $255.12)" and "Line 14: Line 8 plus line 13 Total cost of living tax credit".
The single-parent test is the guide's (CRA 5014-PC, "Cost of living supplement for single
parents"), mapped to the Nunavut custody answer yes and either the T1's partner answer not yes or
the single at any time answer yes.
"""

from __future__ import annotations

from collections.abc import Iterator
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path
from textwrap import dedent
from typing import Any

import tax_engine.jurisdictions.ca_nu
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
from tests.federal_forms import FEDERAL_FORMS, form_part_names, form_parts
from tests.jurisdictions.ca_nu.support import (
    nunavut_capabilities,
    nunavut_kinds,
    nunavut_packages,
    nunavut_parameter_parsers,
    nunavut_units,
)

D = Decimal
CENT = D("0.01")
NU_PARTS = Path(tax_engine.jurisdictions.ca_nu.__file__).parent / "manifests" / "2025"
FORM_NAME = "ca-nu/nu479"
FORM_PART = NU_PARTS / "nu479.yaml"
RATE = "ca-nu/cost_of_living_credit_rate"
MAXIMUM = "ca-nu/cost_of_living_credit_maximum"
SUPPLEMENT_BASE = "ca-nu/cost_of_living_supplement_base_amount"
SUPPLEMENT_RATE = "ca-nu/cost_of_living_supplement_rate"
SUPPLEMENT_MAXIMUM = "ca-nu/cost_of_living_supplement_maximum"
SINGLE_PARENT_CONDITIONS = "ca-nu/single_parent_conditions"
CENT_ROUNDING = "ca-nu/cent_rounding"
LINE_1 = "ca-nu/nu479_net_income_line_1"
LINE_2 = "ca-nu/nu479_amounts_claimed_line_2"
LINE_3 = "ca-nu/nu479_net_income_less_amounts_claimed_line_3"
LINE_4 = "ca-nu/nu479_foreign_income_exempt_under_treaty_line_4"
LINE_5 = "ca-nu/nu479_adjusted_net_income_line_5"
LINE_8 = "ca-nu/nu479_basic_credit_line_8"
LINE_10 = "ca-nu/nu479_supplement_base_amount_line_10"
LINE_11 = "ca-nu/nu479_adjusted_net_income_over_base_line_11"
BEFORE_MAXIMUM = "ca-nu/nu479_supplement_before_maximum"
CLAIM = "ca-nu/nu479_supplement_claim"
CUSTODY = "ca-nu/nu479_custody_of_a_child_checked"
CUSTODY_COUNTED = "ca-nu/nu479_custody_of_a_child_counted"
PARTNER = "ca-nu/nu479_spouse_or_common_law_partner"
SINGLE_PARENT = "ca-nu/nu479_single_parent"
LINE_13 = "ca-nu/nu479_cost_of_living_supplement_line_13"
LINE_14 = "ca-nu/nu479_total_cost_of_living_credit_line_14"
ALL_LINES = (LINE_1, LINE_2, LINE_3, LINE_4, LINE_5, LINE_8, LINE_10, LINE_11, LINE_13, LINE_14)
CUSTODY_INPUT = "ca-nu/nu479_custody_of_a_child"
SINGLE_AT_ANY_TIME = "ca-nu/nu479_single_at_any_time"
SINGLE_AT_ANY_TIME_CHECKED = "ca-nu/nu479_single_at_any_time_checked"
T1_PARTNER = "ca/spouse_or_common_law_partner_on_december_31"
T1_LINE_24400 = "ca/t1_line_24400"
T1_LINE_25000 = "ca/t1_line_25000"
T1_LINE_25600 = "ca/t1_line_25600"
T1_PARTS = form_part_names(
    "t1_taxable_income", "t1_employment_income", "t1_lines_copied_by_provinces"
)

HEADER = dedent("""\
    jurisdiction: CA-NU
    version: 1
    valid_from_tax_year: 2025
    outputs: []
    capabilities: []
    """)

# (salary, T1 line 23600): the salary less the enhanced CPP deduction (T1 line 22215).
NET_INCOMES = [
    ("20000", "19835.00"),
    ("30000", "29735.00"),
    ("74000", "73214.00"),
    ("78000", "77054.00"),
    ("90000", "88926.00"),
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


def basic_credit(adjusted_net_income: Decimal) -> Decimal:
    """Line 8: 2% of line 6 (line 5), rounded half-up to the cent, then at most $1,500."""
    return min(cent(adjusted_net_income * D("0.02")), D("1500"))


def supplement(adjusted_net_income: Decimal, single_parent: bool) -> Decimal:
    """Line 13: 2% of line 11 (line 5 less 60,000, not below 0), at most 255.12, rounded half-up
    to the cent, for a single parent; 0.00 otherwise."""
    over = max(adjusted_net_income - D("60000"), D(0))
    return min(cent(over * D("0.02")), D("255.12")) if single_parent else D("0.00")


def line_parts() -> list[Path]:
    """Every NU479 line part (`nu479_line_*.yaml`), whatever the implementer splits them into."""
    return sorted(NU_PARTS.glob("nu479_line_*.yaml"))


def steps(*, reference: str | None = None, name: str | None = None) -> list[dict[str, Any]]:
    """The capability selections of the NU479 line parts with this printed `reference` (or this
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
    yield from form_parts("schedule_8")
    yield from form_parts("schedule_5")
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
    roots = {**nunavut_packages().roots(), Namespace("ca-nu"): tmp_path}
    return TaxComputationService(
        YamlJurisdictionSource(roots, nunavut_kinds(), nunavut_units()),
        YamlParameterSource(
            nunavut_packages().roots(), nunavut_parameter_parsers(), nunavut_units()
        ),
        nunavut_capabilities(),
    )


def worksheets(
    tmp_path: Path,
    salary: str,
    *,
    t1_24400: str | None = None,
    t1_25000: str | None = None,
    t1_25600: str | None = None,
    custody: int | None = None,
    partner: int | None = None,
    single: int | None = None,
    exports: tuple[str, ...] = ALL_LINES,
    real_form: bool = False,
    federal: tuple[str, ...] = (),
    declarations: tuple[str, ...] = (),
) -> dict[str, tuple[Worksheet, ...]]:
    kinds = nunavut_kinds()
    given: list[Artifact[Any]] = [Artifact(EMPLOYMENT_INCOME, D(salary))]
    for identifier, value in (
        (T1_LINE_24400, t1_24400),
        (T1_LINE_25000, t1_25000),
        (T1_LINE_25600, t1_25600),
    ):
        if value is not None:
            given.append(Artifact(kinds.kind(identifier), D(value)))
    for identifier, answer in ((CUSTODY_INPUT, custody), (T1_PARTNER, partner)):
        if answer is not None:
            given.append(Artifact(kinds.kind(identifier), answer))
    # Schedule 5 needs a partner's net income once there is a partner.
    if partner == 1:
        given.append(Artifact(kinds.kind("ca/spouse_net_income_line_4"), D("30000")))
    if single is not None:
        given.append(Artifact(kinds.kind(SINGLE_AT_ANY_TIME), single))
    return service(
        tmp_path, exports, real_form=real_form, federal=federal, declarations=declarations
    ).compute(TaxCalculationRequest(JurisdictionCode("CA-NU"), 2025, tuple(given)))


def sheet(
    tmp_path: Path,
    salary: str,
    *,
    t1_24400: str | None = None,
    t1_25000: str | None = None,
    t1_25600: str | None = None,
    custody: int | None = None,
    partner: int | None = None,
    single: int | None = None,
    exports: tuple[str, ...] = ALL_LINES,
) -> Worksheet:
    (result,) = worksheets(
        tmp_path,
        salary,
        t1_24400=t1_24400,
        t1_25000=t1_25000,
        t1_25600=t1_25600,
        custody=custody,
        partner=partner,
        single=single,
        exports=exports,
    )[FORM_NAME]
    return result


def figure(result: Worksheet, identifier: str) -> Decimal:
    found = nunavut_kinds().kind(identifier)
    assert isinstance(found, AmountKind)
    return result.get(found).value
