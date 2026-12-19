"""Schedule MB428-A (2025) lines 5 and 6, the age and disability amounts for a spouse or common-law
partner.

Form text (CRA 5007-a-25e.txt): "Line 5 and line 60700: Age amount for spouse or common-law partner
who was born in 1960 or earlier Claim $2,065" and "Line 6 and line 60710: Disability amount for
spouse or common-law partner Claim $2,752". Guide 5007-pc, page 9: line 5 is claimed "if you claimed
a transfer of your spouse's or common-law partner's age amount on line 1 of your Schedule MB(S2) and
the amount on line 1 is more than the amount on line 11 of that schedule"; line 6 "if you claimed a
transfer of your spouse's or common-law partner's disability amount on line 3 of your Schedule
MB(S2) and the amount on line 12 is more than the amount on line 4 of that schedule" (taken as
printed). The real parts are composed beside a stand-in for Schedule MB(S2) that gives the lines the
parts read as optional inputs. The figures are hand-computed.
"""

from __future__ import annotations

from pathlib import Path

import pytest
import yaml

from tests.jurisdictions.ca_mb.mb428_medical_support import MB_PARTS, compute_line
from tests.jurisdictions.ca_mb.support import MB428_S2_LINES_STUB

S2 = "ca-mb/mb428_s2_"


def _line(tmp_path: Path, line: str, name: str, given: dict[str, str]) -> str:
    value = compute_line(
        tmp_path,
        f"mb428_a_line_{line}.yaml",
        {},
        f"ca-mb/mb428_a_partner_{name}_amount_line_{line}",
        extra_parts=(MB428_S2_LINES_STUB,),
        part_inputs={f"{S2}{key}": amount for key, amount in given.items()},
        form_name="ca-mb/mb428_a",
    )
    return str(value)


@pytest.mark.parametrize(
    ("given", "expected"),
    [
        ({"age_amount_line_1": "1000.00", "adjusted_income_line_11": "999.99"}, "2065.00"),
        ({"age_amount_line_1": "1000.00", "adjusted_income_line_11": "1000.00"}, "0.00"),
        ({"age_amount_line_1": "1000.00", "adjusted_income_line_11": "5000.00"}, "0.00"),
        ({"age_amount_line_1": "0.00", "adjusted_income_line_11": "0.00"}, "0.00"),
        ({}, "0.00"),
    ],
)
def test_line_5_is_the_printed_claim_when_line_1_of_the_schedule_exceeds_its_line_11(
    tmp_path: Path, given: dict[str, str], expected: str
) -> None:
    assert _line(tmp_path, "5", "age", given) == expected


@pytest.mark.parametrize(
    ("given", "expected"),
    [
        (
            {
                "disability_amount_line_3": "1.00",
                "amounts_transferred_line_12": "500.00",
                "tuition_amount_line_4": "499.99",
            },
            "2752.00",
        ),
        (
            {
                "disability_amount_line_3": "1.00",
                "amounts_transferred_line_12": "500.00",
                "tuition_amount_line_4": "500.00",
            },
            "0.00",
        ),
        (
            {
                "disability_amount_line_3": "0.00",
                "amounts_transferred_line_12": "500.00",
                "tuition_amount_line_4": "0.00",
            },
            "0.00",
        ),
        ({"disability_amount_line_3": "1.00"}, "0.00"),
        ({}, "0.00"),
    ],
)
def test_line_6_is_the_printed_claim_when_line_3_is_claimed_and_line_12_exceeds_line_4(
    tmp_path: Path, given: dict[str, str], expected: str
) -> None:
    assert _line(tmp_path, "6", "disability", given) == expected


# Line, the steps its part holds in order (capability, what it produces), the printed reference of
# the last one.
PARTS = {
    "5": [
        ("core/record_total", "mb428_a_partner_age_amount_transferred_line_1"),
        ("core/record_total", "mb428_a_partner_adjusted_income_line_11"),
        ("ca/count_by_conditions", "mb428_a_partner_age_amount_can_claim"),
        ("core/credit_amount", "mb428_a_partner_age_amount_claim_line_5"),
        ("core/times_count", "mb428_a_partner_age_amount_line_5"),
    ],
    "6": [
        ("core/record_total", "mb428_a_partner_disability_amount_transferred_line_3"),
        ("core/record_total", "mb428_a_partner_amounts_transferred_line_12"),
        ("core/record_total", "mb428_a_partner_tuition_amount_line_4"),
        ("ca/count_by_conditions", "mb428_a_partner_disability_amount_can_claim"),
        ("core/credit_amount", "mb428_a_partner_disability_amount_claim_line_6"),
        ("core/times_count", "mb428_a_partner_disability_amount_line_6"),
    ],
}


@pytest.mark.parametrize("line", PARTS)
def test_the_part_is_the_copies_the_conditions_the_claim_and_the_product(line: str) -> None:
    part = yaml.safe_load((MB_PARTS / f"mb428_a_line_{line}.yaml").read_text(encoding="utf-8"))

    assert part["form"] == {"name": "ca-mb/mb428_a"}
    assert [(c["name"], c["produces"]["output"]) for c in part["capabilities"]] == [
        (name, f"ca-mb/{output}") for name, output in PARTS[line]
    ]
    last = part["capabilities"][-1]
    assert last["reference"] == line
    assert last["params"] == {"rounding": "ca-mb/cent_rounding"}
