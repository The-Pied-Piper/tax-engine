"""PE428 (2025) line 78, the age reduction for a spouse or common-law partner.

Form text (Form PE428, CRA 5002-C, 5002-c-25e.txt): "Line 78 and line 63400: Age reduction for
spouse or common-law partner (if they were born in 1960 or earlier) Claim $250". Line 78 is
250.00 when the partner was born in 1960 or earlier and 0.00 otherwise, including when no year of
birth is given.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca_pe
from tax_engine.domain.kinds import AmountKind
from tax_engine.jurisdictions.ca_pe import catalog
from tests.jurisdictions.ca_pe.conftest import TakeHomeService
from tests.jurisdictions.ca_pe.credits_support import CHAIN_81, HEADER, compute, form, value
from tests.jurisdictions.ca_pe.support import prince_edward_island_kinds
from tests.kinds import non_negative

D = Decimal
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


def _line(take_home_service: TakeHomeService, identifier: str, given: dict[str, str]) -> Decimal:
    service = take_home_service(HEADER, form(*EXPORTS, identifier), *CHAIN_81)
    return value(compute(service, "70000", given), identifier)


def _capabilities(part: str) -> list[dict[str, Any]]:
    capabilities = yaml.safe_load((PE_PARTS / part).read_text(encoding="utf-8"))["capabilities"]
    assert isinstance(capabilities, list)
    return capabilities


LINE = "ca-pe/pe428_age_reduction_for_spouse_or_common_law_partner_line_78"
CLAIM = "ca-pe/pe428_age_reduction_for_spouse_or_common_law_partner_claim"
COUNT = "ca-pe/pe428_partner_age_65_or_older"


@pytest.mark.parametrize(
    ("year", "amount"), [("1960", "250.00"), ("1950", "250.00"), ("1961", "0.00"), (None, "0.00")]
)
def test_line_78(take_home_service: TakeHomeService, year: str | None, amount: str) -> None:
    given = PARTNER if year is None else {**PARTNER, "ca/partner_birth_year": year}

    assert _line(take_home_service, LINE, given) == D(amount)


def test_the_part_reads_the_partner_age_flag_then_the_printed_claim_times_it() -> None:
    assert _capabilities("pe428_line_78.yaml") == [
        {
            "name": "core/first_record_count",
            "title": "Spouse or common-law partner aged 65 or older at the end of the year",
            "consumes": {"records": "ca/t1_lines_copied_by_provinces.partner_age_65_or_older"},
            "blank": {"records": {"ca/partner_age_65_or_older": "pass_on"}},
            "produces": {"output": COUNT},
        },
        {
            "name": "core/credit_amount",
            "title": "Age reduction for spouse or common-law partner claim",
            "unit": "ca/cad",
            "params": {"amount": "ca-pe/age_reduction_for_spouse_or_common_law_partner"},
            "produces": {"output": CLAIM},
        },
        {
            "name": "core/times_count",
            "title": "Age reduction for spouse or common-law partner",
            "reference": "78",
            "unit": "ca/cad",
            "params": {"rounding": "ca-pe/cent_rounding"},
            "consumes": {"amount": CLAIM, "count": COUNT},
            "blank": {"count": "0"},
            "produces": {"output": LINE},
        },
    ]


def test_the_kind_is_a_registered_non_negative_amount_kind() -> None:
    kind = prince_edward_island_kinds().kind(LINE)

    assert kind is catalog.PE428_AGE_REDUCTION_FOR_SPOUSE_OR_COMMON_LAW_PARTNER_LINE_78
    assert isinstance(kind, AmountKind)
    assert non_negative(kind)
