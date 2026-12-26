"""The spouse's line 275 (TP-1 line 275: "Add lines 256 and 260. If the result is negative, enter
0") that Schedule B line 12, Schedule K line 37, Schedule P line 53 and the solidarity credit's
family income ask for. It is an optional input of Schedule B (`ca-qc/spouse_net_income_line_275`).
Left out, it is worked out from the partner's net income Schedule 5 line 4 asks for (line 23600 of
the spouse's federal return), less the spouse's deduction for workers (the Work Chart 201 rate of 6%
of the spouse's working income, not above $1,420), 0 if negative. A spouse with a salary of $10,000
has a line 23600 of 9,935 and a line 275 of 9,335."""

from __future__ import annotations

from decimal import Decimal
from typing import Any

import pytest
import yaml

from tax_engine.domain.artifact import Artifact
from tax_engine.domain.kinds import AmountKind
from tax_engine.jurisdictions.ca_qc.catalog import SPOUSE_LINE_275, SPOUSE_NET_INCOME_LINE_275
from tax_engine.registrations import artifact_kinds
from tests.jurisdictions.ca_qc.conftest import QUEBEC_PARTS, TakeHomeService
from tests.jurisdictions.ca_qc.schedule_b_support import schedule_b_sheet
from tests.jurisdictions.ca_qc.support import quebec_kinds
from tests.kinds import non_negative

D = Decimal
PART = "schedule_b_spouse_line_275.yaml"
LINE_12 = "ca-qc/schedule_b_spouse_net_income_line_12"
PARTS = ("schedule_b_line_10.yaml", "schedule_b_line_12.yaml", "schedule_b_line_14.yaml")


def _line_275(
    take_home_service: TakeHomeService,
    *,
    partner: str | None = None,
    working_income: str | None = None,
    typed: str | None = None,
    spouse: int = 1,
) -> Decimal:
    given: list[Artifact[Any]] = [
        Artifact(artifact_kinds().kind("ca/spouse_or_common_law_partner_on_december_31"), spouse)
    ]
    if partner is not None:
        given.append(Artifact(artifact_kinds().kind("ca/spouse_net_income_line_4"), D(partner)))
    if working_income is not None:
        given.append(
            Artifact(quebec_kinds().kind("ca-qc/cwb_spouse_working_income"), D(working_income))
        )
    if typed is not None:
        given.append(Artifact(quebec_kinds().kind("ca-qc/spouse_net_income_line_275"), D(typed)))
    sheet = schedule_b_sheet(
        take_home_service, "70000", (LINE_12, "ca-qc/schedule_b_line_14"), PARTS, *given
    )
    value = sheet.get(quebec_kinds().kind(LINE_12)).value
    assert isinstance(value, Decimal)
    return value


@pytest.mark.parametrize(
    ("partner", "working_income", "expected"),
    [
        # A salary of 10,000: line 23600 is 9,935 and the deduction for workers is 6%, 600.
        ("9935", "10000", "9335.00"),
        # The deduction does not pass the Work Chart 201 maximum of 1,420.
        ("50000", "50000", "48580.00"),
        # No working income: no deduction, the partner's net income is line 275.
        ("9935", None, "9935.00"),
        # Line 275 is 0 if negative, as on the spouse's return.
        ("-500", None, "0.00"),
        ("100", "10000", "0.00"),
    ],
)
def test_left_out_it_is_the_partner_net_income_less_the_deduction_for_workers_and_never_below_zero(
    take_home_service: TakeHomeService,
    partner: str | None,
    working_income: str | None,
    expected: str,
) -> None:
    value = _line_275(take_home_service, partner=partner, working_income=working_income)

    assert value == D(expected)


def test_a_figure_the_filer_gives_is_taken_as_it_is_whatever_the_partner_net_income_is(
    take_home_service: TakeHomeService,
) -> None:
    value = _line_275(take_home_service, partner="9935", working_income="10000", typed="9000.25")

    assert value == D("9000.25")


def test_a_given_zero_is_a_figure_not_a_blank(take_home_service: TakeHomeService) -> None:
    value = _line_275(take_home_service, partner="9935", working_income="10000", typed="0")

    assert value == D("0")


def test_the_figure_counts_only_for_a_filer_with_a_spouse(
    take_home_service: TakeHomeService,
) -> None:
    value = _line_275(
        take_home_service, partner="9935", working_income="10000", typed="9335", spouse=0
    )

    assert value == D("0")


def test_the_part_works_the_figure_out_in_printed_order_and_takes_the_given_figure_first() -> None:
    part: dict[str, Any] = yaml.safe_load((QUEBEC_PARTS / PART).read_text(encoding="utf-8"))

    assert part["form"] == {"name": "ca-qc/schedule_b"}
    names = [step["name"] for step in part["capabilities"]]
    assert names == [
        "core/record_total",
        "core/record_total",
        "core/apply_rate",
        "core/capped_amount",
        "core/subtract_not_below_zero",
        "ca-qc/given_or_fallback",
    ]
    last = part["capabilities"][-1]
    assert last["consumes"] == {
        "given": "ca-qc/spouse_net_income_line_275",
        "fallback": "ca-qc/spouse_net_income_line_275_computed",
    }
    assert last["blank"] == {"given": "compute"}
    assert last["produces"] == {"output": "ca-qc/spouse_line_275"}


def test_the_input_is_an_optional_whole_cents_figure_of_schedule_b_that_is_never_below_zero() -> (
    None
):
    part: dict[str, Any] = yaml.safe_load(
        (QUEBEC_PARTS / "schedule_b_line_12_input.yaml").read_text(encoding="utf-8")
    )

    assert part["form"] == {"name": "ca-qc/schedule_b"}
    (entry,) = part["inputs"]
    assert entry["name"] == "ca-qc/spouse_net_income_line_275"
    assert (entry["required"], entry["default"], entry["whole_cents"]) == (False, None, True)
    kind = quebec_kinds().kind("ca-qc/spouse_net_income_line_275")
    assert kind is SPOUSE_NET_INCOME_LINE_275
    assert isinstance(kind, AmountKind)
    assert non_negative(kind)
    assert non_negative(SPOUSE_LINE_275)
