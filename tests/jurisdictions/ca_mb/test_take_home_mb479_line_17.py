"""MB479 (2025) line 17, total credits, from the salary alone, real parts.

Form text (Form MB479, CRA 5007-TC, 5007-tc-25e.txt): "Line 17 and line 61050: Add lines 7, 8, and
12 to 16. Total credits". Line 17 is one core/sum over the line 7 basic credit (195.00), line 8 (the
age credit for self, 113.00 when the T1's year of birth says born in 1960 or earlier, else 0.00,
never blank), line 13 (eligible dependant), line 12 (the sum of lines 9 to 11: line 9 is built from
the T1's spouse answer, lines 10 and 11 are inputs) and the product boxes of lines 14, 15 and 16. A
salary-only filer leaves lines 10 and 11 blank: each blank input is read as 0
and its step prints its own "left blank, taken as 0" row; line 8, line 12 and lines 14 to 16 are
0.00, so the total is the basic credit alone.

The test composes the real T1 lines copied by provinces form (the year of birth), the real line 7
part, the real line 8 part, the real line 17 inputs part, the real parts of lines 12 and 14 to 16
and the real line 17 part, and types in only the salary (and, in some tests, the credit
boxes). The MB479 form declaration is made up here, exporting only line 17.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from textwrap import dedent
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca_mb
import tax_engine.jurisdictions.ca_mb.catalog as mb_catalog
from tax_engine.adapters.inbound.trace_english import EnglishTraceRenderer
from tax_engine.adapters.outbound.yaml_jurisdictions import YamlJurisdictionSource
from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.application.services.tax_computation import TaxComputationService
from tax_engine.domain.artifact import Artifact, ArtifactKind
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.domain.kinds import AmountKind
from tax_engine.domain.registry import Namespace
from tax_engine.domain.worksheet import Worksheet
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tax_engine.jurisdictions.ca.catalog.other_inputs import (
    SPOUSE_OR_COMMON_LAW_PARTNER_ON_DECEMBER_31,
)
from tax_engine.jurisdictions.ca.catalog.personal_amounts import (
    BIRTH_YEAR,
    SPOUSE_NET_INCOME_LINE_4,
)
from tax_engine.jurisdictions.ca_mb.catalog import (
    MB479_DEPENDENT_CHILDREN_NUMBER_LINE_16,
    MB479_DISABILITY_CLAIMS_NUMBER_LINE_14,
    MB479_DISABLED_DEPENDANTS_NUMBER_LINE_15,
)
from tests.federal_forms import form_parts
from tests.jurisdictions.ca_mb.support import (
    MB428_LINE_16_STUB,
    manitoba_capabilities,
    manitoba_kinds,
    manitoba_packages,
    manitoba_parameter_parsers,
    manitoba_units,
)
from tests.kinds import non_negative

D = Decimal
MB_PARTS = Path(tax_engine.jurisdictions.ca_mb.__file__).parent / "manifests" / "2025"
LINE_PART = MB_PARTS / "mb479_line_17.yaml"
PARTS = (
    # Lines 15 and 16 read the filer's and the partner's net income, so the T1 and Schedule 5.
    *form_parts(
        "t1_lines_copied_by_provinces",
        "schedule_5",
        "schedule_8",
        "t1_taxable_income",
        "t1_employment_income",
    ),
    # Line 7 reads line 26 and the aged-16 flag, so the lines 20 to 28 parts it needs come first.
    MB_PARTS / "mb479_lines_20_21_24_inputs.yaml",
    MB_PARTS / "mb479_line_22.yaml",
    MB_PARTS / "mb479_line_23.yaml",
    MB_PARTS / "mb479_line_24.yaml",
    MB_PARTS / "mb479_line_25.yaml",
    MB_PARTS / "mb479_line_26.yaml",
    MB_PARTS / "mb479_line_28.yaml",
    MB_PARTS / "mb479_line_7_inputs.yaml",
    MB_PARTS / "mb479_line_7.yaml",
    MB_PARTS / "mb479_line_8.yaml",
    MB_PARTS / "mb479_line_13_dependants_inputs.yaml",
    MB_PARTS / "mb479_line_14_dependants_inputs.yaml",
    MB_PARTS / "mb479_line_15_dependants_inputs.yaml",
    MB_PARTS / "mb479_line_16_dependants_inputs.yaml",
    MB_PARTS / "mb479_line_13.yaml",
    MB428_LINE_16_STUB,
    MB_PARTS / "mb479_line_9_inputs.yaml",
    MB_PARTS / "mb479_line_9.yaml",
    MB_PARTS / "mb479_line_12_inputs.yaml",
    MB_PARTS / "mb479_line_10.yaml",
    MB_PARTS / "mb479_line_11.yaml",
    MB_PARTS / "mb479_line_12.yaml",
    *(
        MB_PARTS / f"mb479_line_{n}{suffix}.yaml"
        for n in ("14", "15", "16")
        for suffix in ("_inputs", "_amount", "")
    ),
    MB_PARTS / "mb479_lines_15_and_16_higher_net_income.yaml",
    LINE_PART,
)
FORM_NAME = "ca-mb/mb479"
KIND = "ca-mb/mb479_total_credits_line_17"
BASIC = "ca-mb/mb479_basic_credit_line_7"
INPUTS: tuple[ArtifactKind[Any], ...] = (
    SPOUSE_OR_COMMON_LAW_PARTNER_ON_DECEMBER_31,
    MB479_DISABILITY_CLAIMS_NUMBER_LINE_14,
    MB479_DISABLED_DEPENDANTS_NUMBER_LINE_15,
    MB479_DEPENDENT_CHILDREN_NUMBER_LINE_16,
)
SPOUSE_CREDITS = "ca-mb/mb479_spouse_credits_line_12"
AGE_CREDIT = "ca-mb/mb479_age_credit_line_8"
DEPENDANT_CREDIT = "ca-mb/mb479_eligible_dependant_credit_line_13"
LINE_16 = "ca-mb/mb428_eligible_dependant_amount_line_16"
BOX_14 = "ca-mb/mb479_disability_claims_number_line_14"
BOX_15 = "ca-mb/mb479_disabled_dependants_number_line_15"
BOX_16 = "ca-mb/mb479_dependent_children_number_line_16"
PRODUCT_NAMES = [
    "ca-mb/mb479_disability_credit_line_14",
    "ca-mb/mb479_disabled_dependants_credit_line_15",
    "ca-mb/mb479_dependent_children_credit_line_16",
]

HEADER = dedent("""\
    jurisdiction: CA-MB
    version: 1
    valid_from_tax_year: 2025
    outputs: []
    capabilities: []
    """)
FORM = dedent("""\
    form:
      name: ca-mb/mb479
      required: true
      exports:
        - ca-mb/mb479_total_credits_line_17
        - ca-mb/mb479_homeowners_affordability_credit_line_28
    """)

SALARIES = ["10000", "200000"]
# One value per input, in INPUTS order, each alone: the credit it adds to the basic 195.00. The
# first is the T1's yes answer (line 9, 195.00); the last three are counts (2 disability claims is
# 226.00, 2 disabled dependants 124.00, 2 children 52.00).
ALONE = [
    ("1", "390.00"),
    ("2", "421.00"),
    ("2", "319.00"),
    ("2", "247.00"),
]


def _service(tmp_path: Path) -> TaxComputationService:
    folder = tmp_path / "manifests" / "2025"
    folder.mkdir(parents=True)
    (folder / "00_header.yaml").write_text(HEADER, encoding="utf-8")
    (folder / "01_form.yaml").write_text(FORM, encoding="utf-8")
    for number, part in enumerate(dict.fromkeys(PARTS), start=2):
        (folder / f"{number:02d}_{part.name}").write_text(
            part.read_text(encoding="utf-8"), encoding="utf-8"
        )
    roots = {**manitoba_packages().roots(), Namespace("ca-mb"): tmp_path}
    return TaxComputationService(
        YamlJurisdictionSource(roots, manitoba_kinds(), manitoba_units()),
        YamlParameterSource(
            manitoba_packages().roots(), manitoba_parameter_parsers(), manitoba_units()
        ),
        manitoba_capabilities(),
    )


def _sheet(tmp_path: Path, *artifacts: Artifact[Any]) -> Worksheet:
    # Schedule 5 needs a partner's net income; 0 leaves the higher one with this filer.
    if any(each.kind is SPOUSE_OR_COMMON_LAW_PARTNER_ON_DECEMBER_31 for each in artifacts):
        artifacts = (*artifacts, Artifact(SPOUSE_NET_INCOME_LINE_4, D("0")))
    worksheets = _service(tmp_path).compute(
        TaxCalculationRequest(
            JurisdictionCode("CA-MB"), 2025, (Artifact(EMPLOYMENT_INCOME, D("0")), *artifacts)
        )
    )
    (sheet,) = worksheets[FORM_NAME]
    return sheet


def _total(sheet: Worksheet) -> Decimal:
    value: Decimal = sheet.get(manitoba_kinds().kind(KIND)).value
    return value


@pytest.mark.parametrize("salary", SALARIES)
def test_line_17_is_the_basic_credit_when_every_input_is_blank(tmp_path: Path, salary: str) -> None:
    sheet = _sheet(tmp_path)

    assert _total(sheet) == D("195.00")


@pytest.mark.parametrize(("index", "case"), list(enumerate(ALONE)))
def test_line_17_adds_each_input_alone_to_the_basic_credit(
    tmp_path: Path, index: int, case: tuple[str, str]
) -> None:
    value, expected = case
    sheet = _sheet(
        tmp_path,
        Artifact(INPUTS[index], INPUTS[index].value_type(value)),
    )

    assert _total(sheet) == D(expected)


# Each answer about dependants who received social assistance or were confined, with the box A
# figure it comes off, and the credit left: 195.00 (line 7) plus the line's claim after the answer.
@pytest.mark.parametrize(
    ("box", "box_value", "answer", "answer_value", "expected"),
    [
        (LINE_16, "9134", "dependant_social_assistance_line_13", "1", "195.00"),
        (LINE_16, "9134", "dependant_confined_line_13", "1", "195.00"),
        (BOX_14, "3", "disability_claims_social_assistance_line_14", "1", "421.00"),
        (BOX_14, "3", "disability_claims_confined_line_14", "3", "195.00"),
        (BOX_15, "2", "disabled_dependants_social_assistance_line_15", "1", "257.00"),
        (BOX_15, "2", "disabled_dependants_confined_line_15", "2", "195.00"),
        (BOX_16, "4", "dependent_children_social_assistance_line_16", "1", "273.00"),
        (BOX_16, "4", "dependent_children_confined_line_16", "2", "247.00"),
    ],
)
def test_line_17_leaves_out_the_dependants_the_guide_bars(
    tmp_path: Path, box: str, box_value: str, answer: str, answer_value: str, expected: str
) -> None:
    kinds = manitoba_kinds()
    box_kind = kinds.kind(box)
    answer_kind = kinds.kind(f"ca-mb/mb479_{answer}")
    sheet = _sheet(
        tmp_path,
        Artifact(box_kind, box_kind.value_type(box_value)),
        Artifact(answer_kind, answer_kind.value_type(answer_value)),
    )

    assert _total(sheet) == D(expected)


def test_line_17_adds_all_four_inputs_and_the_basic_credit(tmp_path: Path) -> None:
    values = [kind.value_type(value) for kind, (value, _) in zip(INPUTS, ALONE, strict=True)]
    sheet = _sheet(
        tmp_path,
        *(Artifact(kind, value) for kind, value in zip(INPUTS, values, strict=True)),
    )

    # 195.00 + 195 + 2 x 113 + 2 x 62 + 2 x 26
    assert _total(sheet) == D("792.00")


@pytest.mark.parametrize(
    ("year", "expected"), [(1925, "308.00"), (1960, "308.00"), (1961, "195.00")]
)
def test_line_17_adds_the_age_credit_of_a_filer_born_in_1960_or_earlier(
    tmp_path: Path, year: int, expected: str
) -> None:
    sheet = _sheet(tmp_path, Artifact(BIRTH_YEAR, year))

    assert D(sheet.get(manitoba_kinds().kind(AGE_CREDIT)).value) == D(expected) - D("195.00")
    assert _total(sheet) == D(expected)


def test_blank_inputs_print_one_left_blank_row_each(tmp_path: Path) -> None:
    sheet = _sheet(tmp_path)

    rows = EnglishTraceRenderer().render_all(sheet.trace)

    # Three inputs of line 17, line 16 of MB428 read as 0.00 by line 13, and three more of the
    # lines 22 and 28 parts that line 7 now needs (line 20 and line 21 in the line 22 sum, line 21
    # in the line 28 subtraction), the six answers of line 7's non-qualifying conditions, and the
    # spouse confined answer of line 9, and the eight answers of lines 13 to 16 about dependants on
    # social assistance or confined.
    assert sum("left blank, taken as 0" in row.lower() for row in rows) == 22


@pytest.mark.parametrize(
    ("line_16", "credit"), [("9134", "195.00"), ("0.01", "195.00"), ("0", "0.00")]
)
def test_line_13_is_the_printed_claim_when_mb428_line_16_is_above_0(
    tmp_path: Path, line_16: str, credit: str
) -> None:
    sheet = _sheet(tmp_path, Artifact(manitoba_kinds().kind(LINE_16), D(line_16)))

    assert D(sheet.get(manitoba_kinds().kind(DEPENDANT_CREDIT)).value) == D(credit)
    assert _total(sheet) == D("195.00") + D(credit)


def test_line_13_is_0_when_the_spouse_basic_credit_of_line_9_is_claimed(tmp_path: Path) -> None:
    sheet = _sheet(
        tmp_path,
        Artifact(manitoba_kinds().kind(LINE_16), D("9134")),
        Artifact(SPOUSE_OR_COMMON_LAW_PARTNER_ON_DECEMBER_31, 1),
    )

    assert D(sheet.get(manitoba_kinds().kind(DEPENDANT_CREDIT)).value) == D("0.00")
    assert _total(sheet) == D("390.00")


def test_line_13_is_0_when_a_non_qualifying_condition_of_line_7_applies(tmp_path: Path) -> None:
    sheet = _sheet(
        tmp_path,
        Artifact(manitoba_kinds().kind(LINE_16), D("9134")),
        Artifact(manitoba_kinds().kind("ca-mb/mb479_claimed_as_dependant_line_7"), 1),
    )

    assert D(sheet.get(manitoba_kinds().kind(DEPENDANT_CREDIT)).value) == D("0.00")
    assert _total(sheet) == D("0.00")


def test_a_given_input_prints_no_left_blank_row_of_its_own(tmp_path: Path) -> None:
    sheet = _sheet(tmp_path, Artifact(manitoba_kinds().kind(LINE_16), D("9134")))

    rows = EnglishTraceRenderer().render_all(sheet.trace)

    assert sum("left blank, taken as 0" in row.lower() for row in rows) == 21


def _part() -> dict[str, Any]:
    part = yaml.safe_load(LINE_PART.read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    return part


def test_the_part_names_the_form_and_has_one_total_credits_sum_step() -> None:
    part = _part()

    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": FORM_NAME}
    (step,) = part["capabilities"]
    assert list(step) == [
        "name",
        "title",
        "reference",
        "unit",
        "params",
        "consumes",
        "produces",
    ]
    assert step == {
        "name": "core/sum",
        "title": "Total credits",
        "reference": "17",
        "unit": "ca/cad",
        "params": {"rounding": "ca-mb/cent_rounding"},
        "consumes": {
            "parts": [BASIC, AGE_CREDIT, SPOUSE_CREDITS, DEPENDANT_CREDIT, *PRODUCT_NAMES]
        },
        "produces": {"output": KIND},
    }


def test_line_17_is_a_registered_non_negative_amount_kind() -> None:
    kinds = manitoba_kinds()

    assert KIND in kinds.identifiers()
    kind = kinds.kind(KIND)
    assert isinstance(kind, AmountKind)
    assert kind.value_type is Decimal
    assert non_negative(kind)
    assert kind is mb_catalog.MB479_TOTAL_CREDITS_LINE_17
