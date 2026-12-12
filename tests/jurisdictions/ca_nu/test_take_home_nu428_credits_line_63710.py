"""NU428 (2025) line 63710, the number of children, from the real parts.

Form text (Form NU428, CRA 5014-c-25e.txt): "Line 18 and line 58230: Amount for young children less
than 6 years of age (complete the chart on the last page) Line 63710: Number of children multiplied
by $1,200 =". One `core/record_total` over the 1 or 0 of each child's column of the chart
(nu428_credits_line_18_chart_counted.yaml); with no child listed it is 0.
"""

from __future__ import annotations

from decimal import Decimal

import pytest
import yaml

import tax_engine.jurisdictions.ca_nu.catalog as nu_catalog
from tax_engine.domain.kinds import AmountKind
from tests.jurisdictions.ca_nu.conftest import NUNAVUT_PARTS, TakeHomeService
from tests.jurisdictions.ca_nu.credits_support import (
    CHART_PARTS,
    FEDERAL_PARTS,
    HEADER,
    compute,
    form,
    value,
)
from tests.jurisdictions.ca_nu.support import nunavut_kinds
from tests.kinds import non_negative

D = Decimal
LINE_63710 = "ca-nu/nu428_young_children_number_line_63710"


def test_the_part_is_one_record_total_of_the_counts() -> None:
    part = yaml.safe_load((NUNAVUT_PARTS / "nu428_credits_line_63710.yaml").read_text("utf-8"))

    assert part == {
        "form": {"name": "ca-nu/nu428_credits"},
        "capabilities": [
            {
                "name": "core/record_total",
                "title": "Number of children",
                "reference": "63710",
                "consumes": {"records": "ca-nu/young_children_chart.young_child_counted"},
                "produces": {"output": LINE_63710},
            }
        ],
    }


@pytest.mark.parametrize(
    ("born", "total"),
    [
        ((), "0"),
        (((2025, 3, 15),), "1"),
        # Counted: 2025-03-15, 2019-01-02 (5 on 1 January) and 2024-02-29; not 2019-01-01 (6).
        (((2025, 3, 15), (2019, 1, 2), (2019, 1, 1), (2024, 2, 29)), "3"),
    ],
)
def test_line_63710_adds_the_children_who_count(
    take_home_service: TakeHomeService, born: tuple[tuple[int, int, int], ...], total: str
) -> None:
    service = take_home_service(
        HEADER,
        form(LINE_63710, "ca-nu/nu428_young_children_amount_line_18"),
        *FEDERAL_PARTS,
        *CHART_PARTS,
    )

    assert value(compute(service, "20000", born=born), LINE_63710) == D(total)


def test_the_kind_is_a_registered_non_negative_amount_kind() -> None:
    kind = nunavut_kinds().kind(LINE_63710)

    assert kind is nu_catalog.NU428_YOUNG_CHILDREN_NUMBER_LINE_63710
    assert isinstance(kind, AmountKind)
    assert non_negative(kind)
