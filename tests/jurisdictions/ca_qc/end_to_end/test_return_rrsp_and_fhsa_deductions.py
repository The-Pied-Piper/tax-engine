"""The RRSP and FHSA deductions on the Quebec return, end to end: T1 lines 20800 and 20805 and TP-1
lines 214 and 215, which Revenu Quebec says equal them.

Quebec, 2025, the real manifest. Schedule 7 line 20 is T1 line 36 and line 20800, and Schedule 15
line 57 is line 37 and line 20805; line 23300 (5005-R line 54) adds them. TP-1 line 214 is line
20800 less the transfers (Schedule 7 line 15, which the guide has the filer enter on line 250) and
line 215 is line 20805, and line 254 adds both. One entry of each contribution therefore lowers the
federal net income (line 23600) and the Quebec net income (line 275) together.

Hand-computed. A $70,000 salary has a federal net income of 69,335.00 and a Quebec net income
(line 275) of 67,915.00. With 5,000 contributed to an RRSP from March to December and no limit
given, line 20800 is 5,000.00, so line 23600 is 64,335.00 and line 275 is 62,915.00. With 1,000 of
that 5,000 a transfer, Schedule 7 line 20 is still 5,000.00 (line 15 of 1,000.00 plus line 18 of
4,000.00), so line 23600 is 64,335.00, but line 214 is 4,000.00 and line 275 is 63,915.00. With
3,000 contributed to an FHSA and no history, line 20805 and line 215 are 3,000.00.
"""

from __future__ import annotations

from decimal import Decimal
from typing import Any

import pytest

from tax_engine import build_tax_computation
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tax_engine.registrations import artifact_kinds

D = Decimal
QUEBEC = JurisdictionCode("CA-QC")
RRSP = "ca/rrsp_contributions_march_to_december"
TRANSFERS = "ca/rrsp_transfers"
FHSA = "ca/fhsa_contributions_in_2025"


@pytest.mark.parametrize(
    ("given", "line_20800", "line_20805", "line_214", "line_215", "line_23600", "line_275"),
    [
        ({RRSP: "5000"}, "5000.00", "0.00", "5000.00", "0.00", "64335.00", "62915.00"),
        (
            {RRSP: "5000", TRANSFERS: "1000"},
            "5000.00",
            "0.00",
            "4000.00",
            "0.00",
            "64335.00",
            "63915.00",
        ),
        ({FHSA: "3000"}, "0.00", "3000.00", "0.00", "3000.00", "66335.00", "64915.00"),
        ({}, "0.00", "0.00", "0.00", "0.00", "69335.00", "67915.00"),
    ],
)
def test_the_deductions_reach_the_federal_and_the_quebec_net_income(
    given: dict[str, str],
    line_20800: str,
    line_20805: str,
    line_214: str,
    line_215: str,
    line_23600: str,
    line_275: str,
) -> None:
    kinds = artifact_kinds()
    artifacts: list[Artifact[Any]] = [Artifact(EMPLOYMENT_INCOME, D("70000"))]
    artifacts += [Artifact(kinds.kind(name), D(value)) for name, value in given.items()]
    sheets = build_tax_computation().compute(TaxCalculationRequest(QUEBEC, 2025, tuple(artifacts)))
    (schedule_7,) = sheets["ca/schedule_7"]
    (schedule_15,) = sheets["ca/schedule_15"]
    (t1,) = sheets["ca-qc/t1_taxable_income"]
    (tp1,) = sheets["ca-qc/tp1_net_income"]

    assert schedule_7.get(kinds.kind("ca/rrsp_deduction")).value == D(line_20800)
    assert schedule_15.get(kinds.kind("ca/fhsa_deduction")).value == D(line_20805)
    assert tp1.get(kinds.kind("ca-qc/tp1_line_214")).value == D(line_214)
    assert tp1.get(kinds.kind("ca-qc/tp1_line_215")).value == D(line_215)
    assert t1.get(kinds.kind("ca-qc/net_income")).value == D(line_23600)
    assert tp1.get(kinds.kind("ca-qc/tp1_net_income_line_275")).value == D(line_275)
