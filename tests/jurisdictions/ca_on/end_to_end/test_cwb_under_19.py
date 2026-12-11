"""Schedule 6 (Canada workers benefit, 2025 and 2026) line 28 and T1 line 45300 for a filer under 19
at the end of the year: the real manifests composed end to end, the salary and the year of birth the
only inputs (the spouse and parent answers where the return takes them).

Schedule 6 (CRA 5000-S6, and 5005-S6 for Quebec), page 1: "Complete this schedule if you met all of
the following conditions: ... You were, at the end of the year, 19 years of age or older, or you
resided with your spouse or common-law partner or your child". A filer under 19 with no spouse and
no child does not complete the schedule, so line 21 is 0.00 and line 28 and T1 line 45300 are 0.00.
A filer 19 or older, or one who left the year of birth out, is unchanged; an under-19 filer who
answers that they have a spouse or are a parent is paid in full (Quebec takes no such answers). The
2026 cutoff is provisional (the 2026 form is not yet published).
"""

from __future__ import annotations

from decimal import Decimal
from typing import Any

import pytest

from tax_engine import build_tax_computation
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.jurisdictions.ca.catalog.canada_workers_benefit import CWB_BENEFIT_LINE_28
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tax_engine.jurisdictions.ca.catalog.other_inputs import PARENT_OF_A_CHILD
from tax_engine.jurisdictions.ca.catalog.personal_amounts import BIRTH_YEAR
from tax_engine.jurisdictions.ca_qc.catalog import CWB_BENEFIT_LINE_28 as QUEBEC_CWB_BENEFIT_LINE_28

D = Decimal
FULL = {("CA-ON", 2025): D("1633.00"), ("CA-ON", 2026): D("1665.00")}
# A parent takes the figure of line 21 for an eligible spouse or dependant.
FAMILY = {("CA-ON", 2025): D("2813.00"), ("CA-ON", 2026): D("2869.00")}


def _line_28(code: str, year: int, birth_year: int | None, parent: int | None = None) -> Decimal:
    artifacts: list[Artifact[Any]] = [Artifact(EMPLOYMENT_INCOME, D("20000"))]
    if birth_year is not None:
        artifacts.append(Artifact(BIRTH_YEAR, birth_year))
    if parent is not None:
        artifacts.append(Artifact(PARENT_OF_A_CHILD, parent))
    worksheets = build_tax_computation().compute(
        TaxCalculationRequest(JurisdictionCode(code), year, tuple(artifacts))
    )
    if code == "CA-QC":
        (quebec_sheet,) = worksheets["ca-qc/schedule_6"]
        return quebec_sheet.get(QUEBEC_CWB_BENEFIT_LINE_28).value
    (sheet,) = worksheets["ca/schedule_6"]
    return sheet.get(CWB_BENEFIT_LINE_28).value


@pytest.mark.parametrize("year", [2025, 2026])
def test_ontario_pays_from_19_and_when_the_year_is_left_out(year: int) -> None:
    full = FULL[("CA-ON", year)]
    assert _line_28("CA-ON", year, None) == full
    assert _line_28("CA-ON", year, 1980) == full
    assert _line_28("CA-ON", year, year - 19) == full


@pytest.mark.parametrize("year", [2025, 2026])
@pytest.mark.parametrize("age", [17, 18])
def test_ontario_pays_nothing_to_a_filer_aged_17_or_18_at_the_end_of_the_year(
    year: int, age: int
) -> None:
    assert _line_28("CA-ON", year, year - age) == D("0.00")


@pytest.mark.parametrize("year", [2025, 2026])
def test_ontario_pays_an_18_year_old_who_is_a_parent(year: int) -> None:
    assert _line_28("CA-ON", year, year - 18, parent=1) == FAMILY[("CA-ON", year)]
    assert _line_28("CA-ON", year, year - 18, parent=0) == D("0.00")


@pytest.mark.parametrize("year", [2025, 2026])
def test_quebec_pays_from_19_on_its_own_schedule_6_and_nothing_below(year: int) -> None:
    full = _line_28("CA-QC", year, None)
    assert full > 0
    assert _line_28("CA-QC", year, year - 19) == full
    assert _line_28("CA-QC", year, year - 18) == D("0.00")
