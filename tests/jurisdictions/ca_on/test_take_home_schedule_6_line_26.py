"""Schedule 6 (5000-S6, 2025) line 26, the rate that line 27 applies to line 25: "Line 26: Rate
15%" (Nunavut 5014-S6: "If you had an eligible spouse or an eligible dependant, enter 8%. If not,
enter 4%.").

The part reads both printed rates as rates (`core/rate_figure`) and `core/choose_by_count` picks
the one for an eligible spouse or dependant when the filer had one. The federal form prints one
rate, so both datasets hold 15% and the line is 0.15 either way; the Nunavut figures are tested
end to end in `end_to_end/test_cwb_with_spouse_or_dependant.py`. The manifest parts are loaded from
the package; the header and the form's export are made up here.
"""

from __future__ import annotations

from decimal import Decimal
from textwrap import dedent

import pytest
import yaml

from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.jurisdictions.ca.catalog.canada_workers_benefit import CWB_REDUCTION_RATE_LINE_26
from tax_engine.jurisdictions.ca.catalog.other_inputs import PARENT_OF_A_CHILD
from tests.federal_forms import FEDERAL_FORMS, form_part_names
from tests.jurisdictions.ca_on.conftest import TakeHomeService

D = Decimal
PARTS = (
    *form_part_names("t1_lines_copied_by_provinces"),
    "schedule_6_line_38101_inputs.yaml",
    "schedule_6_line_38101.yaml",
    "schedule_6_partner_died_on_or_before_june_30_inputs.yaml",
    "schedule_6_partner_died_on_or_before_june_30.yaml",
    "schedule_6_eligible_spouse_conditions_inputs.yaml",
    "schedule_6_eligible_spouse_conditions.yaml",
    "schedule_6_eligible_spouse.yaml",
    "schedule_6_line_38100_inputs.yaml",
    "schedule_6_line_38100.yaml",
    "schedule_6_eligible_dependant_conditions_inputs.yaml",
    "schedule_6_eligible_dependant_conditions.yaml",
    "schedule_6_eligible_dependant.yaml",
    "schedule_6_eligible_spouse_or_dependant.yaml",
    "schedule_6_line_26.yaml",
)
HEADER = dedent("""\
    jurisdiction: CA-ON
    version: 1
    valid_from_tax_year: 2025
    outputs: []
    capabilities: []
    """)
FORM = dedent("""\
    form:
      name: ca/schedule_6
      required: true
      exports:
        - ca/cwb_reduction_rate_line_26
    """)


@pytest.mark.parametrize("parent", [None, 1])
def test_line_26_is_the_printed_15_percent_with_or_without_an_eligible_dependant(
    take_home_service: TakeHomeService, parent: int | None
) -> None:
    given = () if parent is None else (Artifact(PARENT_OF_A_CHILD, parent),)
    worksheets = take_home_service(HEADER, FORM, *PARTS).compute(
        TaxCalculationRequest(JurisdictionCode("CA-ON"), 2025, given)
    )
    (sheet,) = worksheets["ca/schedule_6"]
    assert sheet.get(CWB_REDUCTION_RATE_LINE_26).value == D("0.15")


def test_the_part_reads_both_rates_and_chooses_by_the_eligible_spouse_or_dependant_flag() -> None:
    path = FEDERAL_FORMS / "schedule_6" / "schedule_6_line_26.yaml"
    part = yaml.safe_load(path.read_text(encoding="utf-8"))

    assert part["form"] == {"name": "ca/schedule_6"}
    rate, family_rate, choice = part["capabilities"]
    assert rate["name"] == family_rate["name"] == "core/rate_figure"
    assert rate["params"] == {"rate": "ca/cwb_reduction_rate"}
    assert family_rate["params"] == {
        "rate": "ca/cwb_reduction_rate_with_eligible_spouse_or_dependant"
    }
    assert choice["name"] == "core/choose_by_count"
    assert choice["reference"] == "26"
    assert choice["consumes"] == {
        "count": "ca/cwb_eligible_spouse_or_dependant",
        "when_none": "ca/cwb_reduction_rate",
        "when_any": "ca/cwb_reduction_rate_with_eligible_spouse_or_dependant",
    }
    assert choice["produces"] == {"output": "ca/cwb_reduction_rate_line_26"}
