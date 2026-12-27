"""The spouse's line 275 (TP-1 line 275: "Add lines 256 and 260. If the result is negative, enter
0") that Schedule B line 12, Schedule K line 37, Schedule P line 53 and the solidarity credit's
family income ask for. It is a figure of the spouse's own return, which the engine does not
compute, so it is an optional input of Schedule B (`ca-qc/spouse_net_income_line_275`), signed like
the partner's line 4 (the forms read a negative figure as 0), and not the figure Schedule 5 line 4
asks for (line 23600 of the spouse's federal return). A filer who had a spouse on December 31 must
give it; a request that leaves it blank is refused, naming the input, as Schedule 5 refuses a blank
line 4. For a filer without a spouse it is blank and the forms read it as 0."""

from __future__ import annotations

from decimal import Decimal
from typing import Any

import pytest
import yaml

from tax_engine.domain.artifact import Artifact
from tax_engine.domain.errors import BlankNotAllowedError, SubCentAmountError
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
FLOORED = "ca-qc/schedule_b_spouse_net_income_line_12_not_below_zero"
PARTS = ("schedule_b_line_10.yaml", "schedule_b_line_12.yaml", "schedule_b_line_14.yaml")


def _line_12(
    take_home_service: TakeHomeService,
    *,
    line_4: str,
    line_275: str | None,
    spouse: int,
    figure: str = LINE_12,
) -> Decimal:
    given: list[Artifact[Any]] = [
        Artifact(artifact_kinds().kind("ca/spouse_or_common_law_partner_on_december_31"), spouse),
        Artifact(artifact_kinds().kind("ca/spouse_net_income_line_4"), D(line_4)),
    ]
    if line_275 is not None:
        given.append(Artifact(quebec_kinds().kind("ca-qc/spouse_net_income_line_275"), D(line_275)))
    sheet = schedule_b_sheet(
        take_home_service, "70000", (LINE_12, FLOORED, "ca-qc/schedule_b_line_14"), PARTS, *given
    )
    value = sheet.get(quebec_kinds().kind(figure)).value
    assert isinstance(value, Decimal)
    return value


@pytest.mark.parametrize(
    ("line_4", "line_275", "expected"),
    [
        # A spouse with a salary of 10,000: line 23600 is 9,935 and line 275 is 9,335.
        ("9935", "9335", "9335.00"),
        ("9935", "9000.25", "9000.25"),
        # A given 0 is a figure, not a blank.
        ("9935", "0", "0.00"),
        # A partner's loss is on line 4 only; line 275 is 0 if negative.
        ("-500", "0", "0.00"),
    ],
)
def test_the_figure_the_filer_gives_is_line_12_whatever_line_4_is(
    take_home_service: TakeHomeService, line_4: str, line_275: str, expected: str
) -> None:
    assert _line_12(take_home_service, line_4=line_4, line_275=line_275, spouse=1) == D(expected)


def test_a_blank_line_275_with_a_spouse_is_refused_naming_the_input(
    take_home_service: TakeHomeService,
) -> None:
    with pytest.raises(BlankNotAllowedError, match="spouse_net_income_line_275"):
        _line_12(take_home_service, line_4="9935", line_275=None, spouse=1)


@pytest.mark.parametrize("line_275", ["9335", None])
def test_the_figure_counts_only_for_a_filer_with_a_spouse(
    take_home_service: TakeHomeService, line_275: str | None
) -> None:
    assert _line_12(take_home_service, line_4="9935", line_275=line_275, spouse=0) == D("0")


def test_a_line_275_with_a_fraction_of_a_cent_is_refused(
    take_home_service: TakeHomeService,
) -> None:
    with pytest.raises(
        SubCentAmountError, match="spouse_net_income_line_275 must be in whole cents"
    ):
        _line_12(take_home_service, line_4="9935", line_275="9335.005", spouse=1)


def test_the_spouse_flag_is_the_t1s_checked_spouse_answer() -> None:
    part: dict[str, Any] = yaml.safe_load(
        (QUEBEC_PARTS / "schedule_b_spouse.yaml").read_text(encoding="utf-8")
    )

    (step,) = part["capabilities"]
    assert step["name"] == "core/first_record_count"
    assert step["consumes"] == {
        "records": "ca-qc/t1_birth_year.spouse_or_common_law_partner_on_december_31_checked"
    }
    assert step["produces"] == {"output": "ca-qc/schedule_b_spouse_on_december_31"}


def test_a_negative_line_275_is_read_as_zero_by_line_12(
    take_home_service: TakeHomeService,
) -> None:
    assert _line_12(take_home_service, line_4="9935", line_275="-1", spouse=1, figure=FLOORED) == D(
        "0"
    )


def test_the_part_passes_the_input_on_for_a_spouse_and_reads_a_blank_as_the_count_decides() -> None:
    part: dict[str, Any] = yaml.safe_load((QUEBEC_PARTS / PART).read_text(encoding="utf-8"))

    assert part["form"] == {"name": "ca-qc/schedule_b"}
    (step,) = part["capabilities"]
    assert step == {
        "name": "core/amount_if_count",
        "title": "Amount from line 275 of your spouse's return",
        "unit": "ca/cad",
        "consumes": {
            "amount": "ca-qc/spouse_net_income_line_275",
            "count": "ca-qc/schedule_b_spouse_on_december_31",
        },
        "blank": {"amount": "compute"},
        "produces": {"output": "ca-qc/spouse_line_275"},
    }


def test_the_input_is_an_optional_whole_cents_signed_figure_of_schedule_b() -> None:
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
    assert not non_negative(kind)
    assert not non_negative(SPOUSE_LINE_275)
