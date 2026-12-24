"""Schedule K (2025) boxes 74 and 75, the spouse's months checked in each half, as the real parts
wire them.

Form text (Revenu Quebec TP-1.D.K-V (2025-12), Schedule K, Part B, section 2): "Number of months
checked from January to June 74 + from July to December 75". Each box adds the spouse's month
figures of its half (`core/sum`, each month 1 when checked and 0 when not) as boxes 60 and 61 do for
the filer. The months are hand-counted, not printed.

The real parts of the spouse's month checks and boxes 74 and 75 are composed under a test-local
header and form declaration over the Quebec package list of `support.py`.
"""

from __future__ import annotations

from decimal import Decimal
from textwrap import dedent

import pytest
import yaml

from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tests.jurisdictions.ca_qc.conftest import QUEBEC_PARTS, TakeHomeService
from tests.jurisdictions.ca_qc.schedule_k_part_b_support import MONTHS
from tests.jurisdictions.ca_qc.support import quebec_kinds

D = Decimal
FORM = "ca-qc/tp1_schedule_k"
BOX_74 = "ca-qc/schedule_k_spouse_months_january_to_june_box_74"
BOX_75 = "ca-qc/schedule_k_spouse_months_july_to_december_box_75"
PARTS = (
    "tp1_schedule_k_spouse_months_input.yaml",
    *(f"tp1_schedule_k_spouse_month_{month}.yaml" for month in MONTHS),
    *(f"tp1_schedule_k_spouse_month_{month}_months.yaml" for month in MONTHS),
    "tp1_schedule_k_box_74.yaml",
    "tp1_schedule_k_box_75.yaml",
)
HEADER = dedent("""\
    jurisdiction: CA-QC
    version: 1
    valid_from_tax_year: 2025
    outputs: []
    capabilities: []
    """)
FORM_PART = dedent(f"""\
    form:
      name: {FORM}
      required: true
      exports:
        - {BOX_74}
        - {BOX_75}
    capabilities: []
    """)


def _boxes(take_home_service: TakeHomeService, checked: tuple[str, ...]) -> tuple[Decimal, Decimal]:
    given = tuple(
        Artifact(quebec_kinds().kind(f"ca-qc/schedule_k_spouse_month_{m}"), 1) for m in checked
    )
    worksheets = take_home_service(HEADER, FORM_PART, *PARTS).compute(
        TaxCalculationRequest(JurisdictionCode("CA-QC"), 2025, given)
    )
    (sheet,) = worksheets[FORM]
    kinds = quebec_kinds()
    return sheet.get(kinds.kind(BOX_74)).value, sheet.get(kinds.kind(BOX_75)).value


@pytest.mark.parametrize(
    ("checked", "box_74", "box_75"),
    [
        ((), "0.00", "0.00"),
        (("january", "june"), "2.00", "0.00"),
        (("july", "december"), "0.00", "2.00"),
        (("march", "may", "october"), "2.00", "1.00"),
        (MONTHS, "6.00", "6.00"),
    ],
    ids=["none", "January and June", "July and December", "both halves", "all twelve"],
)
def test_each_box_counts_the_months_checked_in_its_half(
    take_home_service: TakeHomeService, checked: tuple[str, ...], box_74: str, box_75: str
) -> None:
    assert _boxes(take_home_service, checked) == (D(box_74), D(box_75))


@pytest.mark.parametrize(
    ("name", "reference", "months", "output"),
    [
        ("tp1_schedule_k_box_74.yaml", "74", MONTHS[:6], BOX_74),
        ("tp1_schedule_k_box_75.yaml", "75", MONTHS[6:], BOX_75),
    ],
)
def test_each_part_is_one_sum_of_the_six_month_figures_of_its_half(
    name: str, reference: str, months: tuple[str, ...], output: str
) -> None:
    part = yaml.safe_load((QUEBEC_PARTS / name).read_text(encoding="utf-8"))

    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": FORM}
    (step,) = part["capabilities"]
    assert step["name"] == "core/sum"
    assert step["reference"] == reference
    assert step["unit"] == "core/months"
    assert step["consumes"] == {
        "parts": [f"ca-qc/schedule_k_spouse_month_{m}_months" for m in months]
    }
    assert step["produces"] == {"output": output}
