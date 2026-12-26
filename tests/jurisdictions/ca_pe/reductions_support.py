"""Shared helpers for the tests of PE428 lines 77 to 79, the low-income reductions.

The lines are read through the real parts of lines 1 to 81 (`CHAIN_81`), with the exports the
composition needs so that no output is left unused.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import Any

import yaml

import tax_engine.jurisdictions.ca_pe
from tests.jurisdictions.ca_pe.conftest import TakeHomeService
from tests.jurisdictions.ca_pe.credits_support import CHAIN_81, HEADER, compute, form, value

PE_PARTS = Path(tax_engine.jurisdictions.ca_pe.__file__).parent / "manifests" / "2025"
PARTNER = {
    "ca/spouse_or_common_law_partner_on_december_31": "1",
    "ca/spouse_net_income_line_4": "0",
}
EXPORTS = (
    "ca-pe/pe428_tax_line_67",
    "ca-pe/pe428_net_income_line_68",
    "ca-pe/pe428_uccb_repayment_line_69",
    "ca-pe/pe428_family_income_line_70",
    "ca-pe/pe428_uccb_income_line_71",
    "ca-pe/pe428_adjusted_family_income_line_72",
    "ca-pe/pe428_adjusted_family_income_line_73",
    "ca-pe/low_income_reduction_basic",
    "ca-pe/pe428_low_income_reductions_total_line_81",
)


def reduction_line(
    take_home_service: TakeHomeService, identifier: str, given: dict[str, str]
) -> Decimal:
    """The amount of line `identifier` for a salary of 70,000 and the optional inputs in `given`."""
    service = take_home_service(HEADER, form(*EXPORTS, identifier), *CHAIN_81)
    return value(compute(service, "70000", given), identifier)


def part_capabilities(part: str) -> list[dict[str, Any]]:
    """The capabilities of the real manifest part `part`, as written."""
    capabilities = yaml.safe_load((PE_PARTS / part).read_text(encoding="utf-8"))["capabilities"]
    assert isinstance(capabilities, list)
    return capabilities
