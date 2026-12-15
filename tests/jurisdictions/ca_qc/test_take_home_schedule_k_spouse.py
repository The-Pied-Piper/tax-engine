"""Revenu Quebec Schedule K (TP-1.D.K-V, 2025-12), Part A, the spouse answer the schedule prints
its spouse lines by: "If you had a spouse on December 31, 2025, enter $32,240; otherwise, enter
$19,890" (line 41), "Amount from line 275 of your spouse's return (spouse on December 31, 2025)"
(line 37). The answer is the T1 identification form's checked yes or no answer, the one Schedule P
already counts (`schedule_p_spouse.yaml`), so no new question is asked. It is not a line of the
form.
"""

from __future__ import annotations

from typing import Any

import pytest
import yaml

from tests.jurisdictions.ca_qc.conftest import QUEBEC_PARTS, TakeHomeService
from tests.jurisdictions.ca_qc.schedule_k_support import (
    SPOUSE_FLAG,
    SPOUSE_PARTS,
    line_value,
    partner,
    schedule_k_sheet,
)

PART = "tp1_schedule_k_spouse.yaml"


@pytest.mark.parametrize(("given", "expected"), [(partner("1"), "1"), ((), "0")])
def test_the_spouse_flag_is_1_for_a_yes_answer_and_0_when_the_answer_is_left_out(
    take_home_service: TakeHomeService, given: Any, expected: str
) -> None:
    sheet = schedule_k_sheet(take_home_service, "70000", SPOUSE_FLAG, SPOUSE_PARTS, *given)

    assert line_value(sheet, SPOUSE_FLAG) == expected


def test_the_part_is_one_first_record_count_of_the_checked_spouse_answer() -> None:
    part = yaml.safe_load((QUEBEC_PARTS / PART).read_text("utf-8"))

    assert part["form"] == {"name": "ca-qc/tp1_schedule_k"}
    (step,) = part["capabilities"]
    assert step["name"] == "core/first_record_count"
    assert step["consumes"] == {
        "records": "ca-qc/t1_birth_year.spouse_or_common_law_partner_on_december_31_checked"
    }
    assert step["produces"] == {"output": SPOUSE_FLAG}
    assert "reference" not in step
