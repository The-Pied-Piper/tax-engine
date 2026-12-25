"""ON428 (2025) line 75, the dependent children reduction (box B).

Form text (Form ON428, CRA 5006-C): "Reduction for dependent children born in 2007 or later: Line
75 and line 60969: Number of dependent children multiplied by $544 =".

Box A is the number claimed (its steps are in the claim test) and the printed $544 is the amount
step. Core/times_count gives box B; the hand figures (1 child 544.00, 2 children 1,088.00, none
0.00) are in the end-to-end test.
"""

from __future__ import annotations

import yaml

from tests.jurisdictions.ca_on.conftest import ONTARIO_PARTS

LINE_75_COUNT = "ca-on/on428_dependent_children_counted_line_75"
LINE_75_AMOUNT = "ca-on/dependent_children_amount_line_75"
LINE_75 = "ca-on/on428_dependent_children_reduction_line_75"


def test_the_part_is_one_times_count_step() -> None:
    part = yaml.safe_load((ONTARIO_PARTS / "on428_line_75.yaml").read_text(encoding="utf-8"))

    assert part["capabilities"] == [
        {
            "name": "core/times_count",
            "reference": "75 box B",
            "unit": "ca/cad",
            "params": {"rounding": "ca-on/cent_rounding"},
            "consumes": {"amount": LINE_75_AMOUNT, "count": LINE_75_COUNT},
            "produces": {"output": LINE_75},
        }
    ]
