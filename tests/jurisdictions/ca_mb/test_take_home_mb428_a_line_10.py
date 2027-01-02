"""Schedule MB428-A (2025), line 10, the sum of lines 1 to 9, as the Manitoba take-home manifest
parts wire it.

Form text (CRA 5007-a-25e.txt): "Line 10: Add lines 1 to 9. = ^". Lines 1 to 9 are
summed: the basic amount (2,065.00), the spouse or common-law partner amount (2,065.00 when MB428
line 13 is above 0, else 0.00), the eligible dependant amount (2,065.00 when MB428 line 16 is above
0, else 0.00), the age amount for self (2,065.00 when the T1's year of birth says born in 1960 or
earlier, else 0.00) and 2,752.00 for each of the MB479 counts of lines 14, 15 and 16. Lines 5 and
6 are 0.00 here (they have their own test). Each line is never blank, so a request that gives none
of the optional answers has 2,065.00.

The manifest parts are loaded from the package. The header and the form's export are made up here,
because the shared scaffold owns them, and MB428 lines 13 and 16 are the optional inputs of a
stand-in for the first part of the credits form. Manitoba is not yet listed in the registrations,
so the service is built here over the Manitoba package list of `support.py`.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from textwrap import dedent
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca_mb
from tax_engine.adapters.outbound.yaml_jurisdictions import YamlJurisdictionSource
from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.application.services.tax_computation import TaxComputationService
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.domain.registry import Namespace
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tax_engine.jurisdictions.ca.catalog.personal_amounts import BIRTH_YEAR
from tax_engine.jurisdictions.ca_mb.catalog import (
    MB428_A_LINE_10,
    MB428_ELIGIBLE_DEPENDANT_AMOUNT_LINE_16,
    MB428_S2_AGE_AMOUNT_LINE_1,
    MB428_SPOUSE_AMOUNT_LINE_13,
    MB479_DEPENDENT_CHILDREN_NUMBER_LINE_16,
    MB479_DISABILITY_CLAIMS_NUMBER_LINE_14,
    MB479_DISABLED_DEPENDANTS_NUMBER_LINE_15,
)
from tests.federal_forms import form_parts
from tests.jurisdictions.ca_mb.mb428_a_support import MB479_COUNTS_FORM
from tests.jurisdictions.ca_mb.support import (
    MB428_LINES_13_AND_16_STUB,
    MB428_S2_LINES_STUB,
    manitoba_capabilities,
    manitoba_kinds,
    manitoba_packages,
    manitoba_parameter_parsers,
    manitoba_units,
)

D = Decimal
PARTS_PATH = Path(tax_engine.jurisdictions.ca_mb.__file__).parent / "manifests" / "2025"
LINE_PART = PARTS_PATH / "mb428_a_line_10.yaml"
LINES = (
    "mb428_a_line_1.yaml",
    "mb428_a_line_2.yaml",
    "mb428_a_line_3.yaml",
    "mb428_a_line_4.yaml",
    "mb428_a_line_5.yaml",
    "mb428_a_line_6.yaml",
    "mb428_a_line_7.yaml",
    "mb428_a_line_8.yaml",
    "mb428_a_line_9.yaml",
    "mb479_line_14_inputs.yaml",
    "mb479_line_15_inputs.yaml",
    "mb479_line_16_inputs.yaml",
)

HEADER = dedent("""\
    jurisdiction: CA-MB
    version: 1
    valid_from_tax_year: 2025
    outputs: []
    capabilities: []
    """)
FORM = dedent("""\
    form:
      name: ca-mb/mb428_a
      required: true
      exports:
        - ca-mb/mb428_a_line_10
    capabilities: []
    """)


def _service(tmp_path: Path) -> TaxComputationService:
    folder = tmp_path / "manifests" / "2025"
    folder.mkdir(parents=True)
    (folder / "00_header.yaml").write_text(HEADER, encoding="utf-8")
    (folder / "01_form.yaml").write_text(FORM, encoding="utf-8")
    (folder / "01_mb479_counts_form.yaml").write_text(MB479_COUNTS_FORM, encoding="utf-8")
    parts = [
        MB428_LINES_13_AND_16_STUB,
        MB428_S2_LINES_STUB,
        *(PARTS_PATH / name for name in LINES),
        LINE_PART,
        # Line 9 reads the filer's and the partner's net income, so the T1 and Schedule 5.
        *form_parts(
            "t1_lines_copied_by_provinces",
            "schedule_5",
            "schedule_8",
            "t1_taxable_income",
            "t1_employment_income",
        ),
    ]
    for number, part in enumerate(dict.fromkeys(parts), start=2):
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


def line_10(tmp_path: Path, *given: Artifact[Any]) -> Decimal:
    worksheets = _service(tmp_path).compute(
        TaxCalculationRequest(
            JurisdictionCode("CA-MB"), 2025, (Artifact(EMPLOYMENT_INCOME, D("0")), *given)
        )
    )
    (sheet,) = worksheets["ca-mb/mb428_a"]
    return sheet.get(MB428_A_LINE_10).value


def test_the_part_is_one_sum_of_lines_1_to_9() -> None:
    part = yaml.safe_load(LINE_PART.read_text(encoding="utf-8"))

    assert part == {
        "form": {"name": "ca-mb/mb428_a"},
        "capabilities": [
            {
                "name": "core/sum",
                "reference": "10",
                "unit": "ca/cad",
                "params": {"rounding": "ca-mb/cent_rounding"},
                "consumes": {
                    "parts": [
                        "ca-mb/mb428_a_basic_amount_line_1",
                        "ca-mb/mb428_a_spouse_amount_line_2",
                        "ca-mb/mb428_a_eligible_dependant_amount_line_3",
                        "ca-mb/mb428_a_age_amount_line_4",
                        "ca-mb/mb428_a_partner_age_amount_line_5",
                        "ca-mb/mb428_a_partner_disability_amount_line_6",
                        "ca-mb/mb428_a_disability_amount_line_7",
                        "ca-mb/mb428_a_disabled_dependants_amount_line_8",
                        "ca-mb/mb428_a_dependent_children_amount_line_9",
                    ]
                },
                "produces": {"output": "ca-mb/mb428_a_line_10"},
            }
        ],
    }


def test_line_10_is_line_1_alone_when_no_optional_answer_is_given(tmp_path: Path) -> None:
    assert line_10(tmp_path) == D("2065.00")


@pytest.mark.parametrize(
    ("given", "expected"),
    [
        # Each optional line alone, from distinct non-zero answers.
        (Artifact(MB428_SPOUSE_AMOUNT_LINE_13, D("5000.00")), "4130.00"),
        (Artifact(MB428_ELIGIBLE_DEPENDANT_AMOUNT_LINE_16, D("7000.00")), "4130.00"),
        (Artifact(BIRTH_YEAR, 1958), "4130.00"),
        (Artifact(MB428_S2_AGE_AMOUNT_LINE_1, D("100.00")), "4130.00"),
        (Artifact(MB479_DISABILITY_CLAIMS_NUMBER_LINE_14, 1), "4817.00"),
        (Artifact(MB479_DISABLED_DEPENDANTS_NUMBER_LINE_15, 2), "7569.00"),
        (Artifact(MB479_DEPENDENT_CHILDREN_NUMBER_LINE_16, 3), "10321.00"),
    ],
    ids=[
        "spouse",
        "dependant",
        "age",
        "partner-age",
        "disability",
        "disabled-dependants",
        "children",
    ],
)
def test_line_10_adds_each_optional_line_to_the_basic_amount(
    tmp_path: Path, given: Artifact[Any], expected: str
) -> None:
    assert line_10(tmp_path, given) == D(expected)
