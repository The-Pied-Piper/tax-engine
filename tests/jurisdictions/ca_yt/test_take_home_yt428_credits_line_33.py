"""YT428 (2025) line 33, the amounts transferred from a spouse or common-law partner.

Form text (Form YT428, CRA 5011-c-25e.txt): "Line 33 and line 58640: Amounts transferred from your
spouse or common-law partner (attach Schedule YT(S2))". Schedule YT(S2) line 13 says to enter its
result on line 58640 of Form YT428. Another form's export is read only as a record list, so the one
step is core/record_total over `ca-yt/yt428_s2.yt428_s2_amounts_transferred_line_13`. This test
declares a schedule form of its own whose line 13 is an input and an export. Line 34 adding the
result is pinned by the line 34 module; the real schedule by the end-to-end test.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import Any

import yaml

import tax_engine.jurisdictions.ca_yt
from tax_engine.domain.kinds import AmountKind
from tax_engine.jurisdictions.ca_yt.catalog import (
    YT428_AMOUNTS_TRANSFERRED_FROM_SPOUSE_OR_PARTNER_LINE_33,
)
from tests.jurisdictions.ca_yt.conftest import TakeHomeService
from tests.jurisdictions.ca_yt.credits_support import (
    FEDERAL_PARTS,
    HEADER,
    S2,
    compute,
    form,
    value,
)
from tests.jurisdictions.ca_yt.support import yukon_kinds
from tests.kinds import non_negative

D = Decimal
YT_PARTS = Path(tax_engine.jurisdictions.ca_yt.__file__).parent / "manifests" / "2025"
IDENTIFIER = "ca-yt/yt428_amounts_transferred_from_spouse_or_partner_line_33"
PART_NAME = "yt428_credits_line_33.yaml"


def _sheet(take_home_service: TakeHomeService, given: dict[str, str] | None = None) -> Any:
    service = take_home_service(
        HEADER, form(IDENTIFIER), *FEDERAL_PARTS, PART_NAME, other_forms=(S2,)
    )
    return compute(service, "20000", given)


def test_line_33_is_the_total_of_the_s2_line_13_export(
    take_home_service: TakeHomeService,
) -> None:
    given = {"ca-yt/yt428_s2_amounts_transferred_line_13": "3501.25"}

    assert value(_sheet(take_home_service, given), IDENTIFIER) == D("3501.25")


def test_line_33_is_0_when_no_schedule_figures_are_given(
    take_home_service: TakeHomeService,
) -> None:
    assert value(_sheet(take_home_service), IDENTIFIER) == D("0")


def test_the_part_is_one_record_total_of_the_s2_export_titled_and_referenced() -> None:
    part = yaml.safe_load((YT_PARTS / PART_NAME).read_text(encoding="utf-8"))

    assert part["form"] == {"name": "ca-yt/yt428_credits"}
    assert part["capabilities"] == [
        {
            "name": "core/record_total",
            "title": "Amounts transferred from your spouse or common-law partner",
            "reference": "33",
            "unit": "ca/cad",
            "consumes": {"records": "ca-yt/yt428_s2.yt428_s2_amounts_transferred_line_13"},
            "produces": {"output": IDENTIFIER},
        }
    ]


def test_the_line_is_a_registered_non_negative_decimal_amount_kind() -> None:
    kind = yukon_kinds().kind(IDENTIFIER)

    assert kind is YT428_AMOUNTS_TRANSFERRED_FROM_SPOUSE_OR_PARTNER_LINE_33
    assert isinstance(kind, AmountKind)
    assert kind.value_type is Decimal
    assert non_negative(kind)
