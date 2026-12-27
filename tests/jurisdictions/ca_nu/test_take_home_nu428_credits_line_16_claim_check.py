"""`nu428_credits_line_16_claim_check.yaml`: what the part declares, as Schedule 5 line 30400 is.

Guide 5014-PC (line 58160): the amount is claimed "if the rules are met for claiming the amount on
line 30400 of your return", which Schedule 5 allows only when no amount was claimed on line 30300,
the spouse amount of line 13 (line 58120). The behaviour is tested with line 16
(`test_take_home_nu428_credits_line_16.py`) and end to end
(`end_to_end/test_return_nunavut_eligible_dependant_amount.py`).
"""

from __future__ import annotations

from tests.jurisdictions.ca_nu.test_take_home_nu428_credits_line_18_chart import _part


def test_the_part_is_the_five_steps_of_the_schedule_5_check_on_lines_13_and_16() -> None:
    part = _part("nu428_credits_line_16_claim_check.yaml")

    assert part["form"] == {"name": "ca-nu/nu428_credits"}
    assert part["capabilities"] == [
        {
            "name": "core/first_record_count",
            "title": "Spouse or common-law partner on December 31",
            "consumes": {
                "records": "ca/t1_lines_copied_by_provinces."
                "spouse_or_common_law_partner_on_december_31_checked"
            },
            "produces": {"output": "ca-nu/nu428_line_16_spouse_or_common_law_partner"},
        },
        {
            "name": "core/first_record_count",
            "title": "Living with, supporting, or being supported by your spouse or "
            "common-law partner",
            "consumes": {"records": "ca/schedule_5.partner_lived_with_supported_or_supported_by"},
            "blank": {"records": {"ca/partner_lived_with_supported_or_supported_by": "pass_on"}},
            "produces": {
                "output": "ca-nu/nu428_line_16_partner_lived_with_supported_or_supported_by"
            },
        },
        {
            "name": "ca/yes_or_no_count",
            "title": "Living with, supporting, or being supported by your spouse or "
            "common-law partner, checked",
            "consumes": {
                "count": "ca-nu/nu428_line_16_partner_lived_with_supported_or_supported_by"
            },
            "blank": {"count": "1"},
            "produces": {
                "output": "ca-nu/nu428_line_16_partner_lived_with_supported_or_supported_by_checked"
            },
        },
        {
            "name": "ca/count_by_conditions",
            "title": "Whether line 16 may be claimed beside line 13",
            "params": {"conditions": "ca-nu/nu428_line_16_conditions"},
            "consumes": {
                "counts": [
                    "ca-nu/nu428_line_16_spouse_or_common_law_partner",
                    "ca-nu/nu428_line_16_partner_lived_with_supported_or_supported_by_checked",
                ],
                "amounts": [
                    "ca-nu/nu428_spouse_or_common_law_partner_amount_line_13",
                    "ca-nu/nu428_eligible_dependant_amount_copied_line_16",
                ],
            },
            "blank": {"amounts": "0"},
            "produces": {"output": "ca-nu/nu428_eligible_dependant_claim_allowed"},
        },
        {
            "name": "core/count_at_least_figure",
            "title": "Line 16 may be claimed beside line 13",
            "params": {"minimum": "ca-nu/nu428_line_16_claim_allowed_minimum"},
            "consumes": {"count": "ca-nu/nu428_eligible_dependant_claim_allowed"},
            "produces": {"output": "ca-nu/nu428_eligible_dependant_claim_allowed_checked"},
        },
        {
            "name": "core/times_count",
            "title": "Amount for an eligible dependant allowed",
            "unit": "ca/cad",
            "params": {"rounding": "ca-nu/cent_rounding"},
            "consumes": {
                "amount": "ca-nu/nu428_eligible_dependant_amount_copied_line_16",
                "count": "ca-nu/nu428_eligible_dependant_claim_allowed_checked",
            },
            "blank": {"amount": "pass_on"},
            "produces": {"output": "ca-nu/nu428_eligible_dependant_amount_allowed"},
        },
    ]


# The partner's net income is above the federal base (no federal spouse amount) and below 19,274.
