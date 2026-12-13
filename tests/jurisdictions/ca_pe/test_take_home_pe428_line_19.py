"""PE428 (2025) line 19, add lines 9, 10, 13 and 16 to 18, from the salary alone, real parts.

Form text (Form PE428, CRA 5002-c-25e.txt): "Line 19: Add lines 9, 10, 13, and 16 to 18. = ^". Line
9 is the basic personal amount (14,650.00). Lines 10, 13, 16 and 17 are optional lines or inputs a
salary-only filer leaves blank, so the sum reads each blank as 0 and line 19 is 14,650.00 at every
salary; line 18 (amount for young children) is 0.00 with no child listed, so it has no blank rule.
The form prints no label for line 19, so the step has no title.

The test builds the engine over the real parts of line 9, of the optional lines and of line 19 (and
the T1 employment income form that owns the salary), through the shared `take_home_service` fixture,
under a test-local header and form declaration. Figures hand-computed: 14,650.00 alone; two
children born 15 June 2025 (6 months) and 31 January 2025 (11 months) give line 18 17 x $100 =
1,700.00, so 14,650.00 + 1,700.00 = 16,350.00.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca_pe
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.application.services.tax_computation import TaxComputationService
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.domain.kinds import AmountKind
from tax_engine.domain.trace import SumLine
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tax_engine.jurisdictions.ca.catalog.personal_amounts import BIRTH_YEAR
from tax_engine.jurisdictions.ca_pe.catalog import PE428_CREDITS_SUBTOTAL_LINE_19
from tests.federal_forms import form_part_names
from tests.jurisdictions.ca_pe.conftest import TakeHomeService
from tests.jurisdictions.ca_pe.credits_support import (
    CHART_PARTS,
    FEDERAL_PARTS,
    HEADER,
    compute,
    form,
    value,
)
from tests.jurisdictions.ca_pe.support import prince_edward_island_kinds
from tests.kinds import non_negative

D = Decimal
PE_PARTS = Path(tax_engine.jurisdictions.ca_pe.__file__).parent / "manifests" / "2025"
IDENTIFIER = "ca-pe/pe428_credits_subtotal_line_19"
PART_NAME = "pe428_line_19.yaml"

LINES = [
    "ca-pe/basic_personal_amount",
    "ca-pe/pe428_age_amount_line_10",
    "ca-pe/pe428_spouse_or_common_law_partner_amount_line_13",
    "ca-pe/pe428_eligible_dependant_amount_line_16",
    "ca-pe/pe428_infirm_dependants_amount_line_17",
    "ca-pe/pe428_young_children_amount_line_18",
]
# Line 10 is worked out from the year of birth, line 13 from the partner's net income and line 16
# from the dependant's, so none is typed in as an amount.
OPTIONAL_LINES = LINES[4:5]
PARTNER = "ca/spouse_net_income_line_4"
SPOUSE = "ca/spouse_or_common_law_partner_on_december_31"
DEPENDANT = "ca/eligible_dependant_net_income_line_4"
PARTS = (
    *FEDERAL_PARTS,
    *form_part_names("schedule_5"),
    "pe428_line_9.yaml",
    "pe428_line_10_worksheet_lines_2_to_3.yaml",
    "pe428_line_10_worksheet_lines_4_to_7.yaml",
    "pe428_line_10.yaml",
    "pe428_line_11.yaml",
    "pe428_line_12.yaml",
    "pe428_line_13.yaml",
    "pe428_line_14.yaml",
    "pe428_line_15.yaml",
    "pe428_line_16.yaml",
    "pe428_line_17_input.yaml",
    *CHART_PARTS,
    PART_NAME,
)


def compute(service: TaxComputationService, salary: str, given: dict[str, str] | None) -> Any:
    """credits_support.compute, giving the spouse answer (a count) as an int."""
    kinds = prince_edward_island_kinds()
    inputs: list[Artifact[Any]] = [Artifact(EMPLOYMENT_INCOME, D(salary))]
    for identifier, amount in (given or {}).items():
        kind = kinds.kind(identifier)
        inputs.append(Artifact(kind, int(amount) if kind.value_type is int else D(amount)))
    worksheets = service.compute(
        TaxCalculationRequest(JurisdictionCode("CA-PE"), 2025, tuple(inputs))
    )
    (sheet,) = worksheets["ca-pe/pe428"]
    return sheet


def _sheet(
    take_home_service: TakeHomeService,
    salary: str,
    given: dict[str, str] | None = None,
    born: tuple[tuple[int, int, int], ...] = (),
) -> Any:
    service = take_home_service(HEADER, form(IDENTIFIER), *PARTS)
    return compute(service, salary, given, born)


@pytest.mark.parametrize("salary", ["20000", "30000", "70000", "200000"])
def test_line_19_is_line_9_alone_at_every_salary(
    take_home_service: TakeHomeService, salary: str
) -> None:
    assert value(_sheet(take_home_service, salary), IDENTIFIER) == D("14650.00")


@pytest.mark.parametrize("line", OPTIONAL_LINES)
def test_line_19_adds_each_optional_line_when_it_is_given(
    take_home_service: TakeHomeService, line: str
) -> None:
    sheet = _sheet(take_home_service, "20000", {line: "1234.56"})

    assert value(sheet, IDENTIFIER) == D("15884.56")


def test_line_19_adds_line_13_when_a_partner_net_income_is_given(
    take_home_service: TakeHomeService,
) -> None:
    sheet = _sheet(take_home_service, "20000", {PARTNER: "12000", SPOUSE: "1"})

    assert value(sheet, IDENTIFIER) == D("16337.00")


def test_line_19_adds_line_16_when_a_dependant_net_income_is_given(
    take_home_service: TakeHomeService,
) -> None:
    sheet = _sheet(take_home_service, "20000", {DEPENDANT: "12000"})

    assert value(sheet, IDENTIFIER) == D("16337.00")


def test_line_19_adds_the_amount_for_young_children_line_18_gives(
    take_home_service: TakeHomeService,
) -> None:
    # Born 15 June 2025: 1 July to 1 December, 6 months; born 31 January 2025: 1 February on, 11.
    # 17 months at $100 is 1,700.00 on line 18, so 14,650.00 + 1,700.00.
    sheet = _sheet(take_home_service, "20000", born=((2025, 6, 15), (2025, 1, 31)))

    assert value(sheet, IDENTIFIER) == D("16350.00")


def test_line_19_adds_every_line_together(take_home_service: TakeHomeService) -> None:
    given = {OPTIONAL_LINES[0]: "4000.40", PARTNER: "11687", SPOUSE: "1"}
    born = ((2025, 3, 15),)  # 9 months, 900.00

    # 14,650.00 + line 13 (13,687.00 less 11,687.00 is 2,000.00) + 4,000.40 + 900.00
    sheet = _sheet(take_home_service, "20000", given, born)

    assert value(sheet, IDENTIFIER) == D("21550.40")


def test_line_19_adds_line_10_for_a_filer_born_in_1960_or_earlier(
    take_home_service: TakeHomeService,
) -> None:
    service = take_home_service(HEADER, form(IDENTIFIER), *PARTS)
    request = TaxCalculationRequest(
        JurisdictionCode("CA-PE"),
        2025,
        (Artifact(EMPLOYMENT_INCOME, D("20000")), Artifact(BIRTH_YEAR, 1960)),
    )
    (sheet,) = service.compute(request)["ca-pe/pe428"]

    assert value(sheet, IDENTIFIER) == D("21160.00")


def test_the_trace_is_one_sum_of_the_six_lines_in_form_order_blanks_read_as_0(
    take_home_service: TakeHomeService,
) -> None:
    sheet = _sheet(take_home_service, "20000", {PARTNER: "13587", SPOUSE: "1"})
    kinds = prince_edward_island_kinds()

    (line,) = [
        t for t in sheet.trace if isinstance(t, SumLine) and t.output is kinds.kind(IDENTIFIER)
    ]
    assert [(kind.identifier, amount) for kind, amount in line.parts] == [
        (LINES[0], D("14650.00")),
        (LINES[1], D("0.00")),
        (LINES[2], D("100.00")),
        (LINES[3], D("0")),
        (LINES[4], D("0")),
        (LINES[5], D("0.00")),
    ]
    assert line.total == D("14750.00")


def _part() -> dict[str, Any]:
    part = yaml.safe_load((PE_PARTS / PART_NAME).read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": "ca-pe/pe428"}
    return part


def test_the_part_is_one_untitled_sum_step_over_lines_9_10_13_and_16_to_18() -> None:
    (step,) = _part()["capabilities"]

    assert list(step) == ["name", "reference", "unit", "params", "consumes", "blank", "produces"]
    assert step == {
        "name": "core/sum",
        "reference": "19",
        "unit": "ca/cad",
        "params": {"rounding": "ca-pe/cent_rounding"},
        "consumes": {"parts": LINES},
        "blank": dict.fromkeys(LINES[1:5], "0"),
        "produces": {"output": IDENTIFIER},
    }


def test_line_9_has_no_blank_mapping() -> None:
    (step,) = _part()["capabilities"]

    assert LINES[0] not in step["blank"]


def test_the_kind_is_a_registered_non_negative_decimal_amount_kind() -> None:
    kind = prince_edward_island_kinds().kind(IDENTIFIER)

    assert kind is PE428_CREDITS_SUBTOTAL_LINE_19
    assert isinstance(kind, AmountKind)
    assert kind.value_type is Decimal
    assert non_negative(kind)
