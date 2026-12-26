"""ON428 (2025) line 75 for a filer with a spouse or common-law partner, from the real parts.

Form ON428 (CRA 5006-C), printed above line 75: "If you had a spouse or common-law partner on
December 31, 2025, only the individual with the higher net income can claim the amounts on lines 75
and 76." Guide 5006-PC: "the spouse or common-law partner with the higher net income from line
23600 of their return". Both figures are line 23600 as the return prints it, never below 0: the
filer's net income and the partner's, the figure of line 12 (Schedule 5 line 4) floored at 0; the
filer claims unless the partner's net income is above theirs, and a partner whose net income is left
out is refused when children are given. The claim multiplies the number in box A.
"""

from __future__ import annotations

import yaml

from tests.jurisdictions.ca_on.conftest import ONTARIO_PARTS


def test_the_claim_is_a_partner_check_then_the_conditions_of_the_higher_net_income() -> None:
    part = yaml.safe_load((ONTARIO_PARTS / "on428_line_75_claim.yaml").read_text(encoding="utf-8"))

    assert part["form"] == {"name": "ca-on/on428_tax"}
    assert part["capabilities"] == [
        {
            "name": "core/record_total",
            "title": "Net income from line 23600 of your return",
            "unit": "ca/cad",
            "consumes": {"records": "ca/t1_taxable_income.net_income"},
            "produces": {"output": "ca-on/on428_line_75_net_income"},
        },
        {
            "name": "core/record_total",
            "title": "Spouse or common-law partner's net income from line 23600 of their return",
            "unit": "ca/cad",
            "consumes": {"records": "ca/schedule_5.spouse_net_income_line_4_if_spouse"},
            "blank": {"records": {"ca/spouse_net_income_line_4_if_spouse": "pass_on"}},
            "produces": {"output": "ca-on/on428_line_75_spouse_net_income"},
        },
        {
            "name": "core/sum_not_below_zero",
            "unit": "ca/cad",
            "params": {"rounding": "ca-on/cent_rounding"},
            "consumes": {"parts": ["ca-on/on428_line_75_spouse_net_income"]},
            "blank": {"ca-on/on428_line_75_spouse_net_income": "pass_on"},
            "produces": {"output": "ca-on/on428_line_75_spouse_net_income_not_below_zero"},
        },
        {
            "name": "core/first_record_count",
            "title": "Spouse or common-law partner on December 31",
            "consumes": {
                "records": "ca/t1_lines_copied_by_provinces."
                "spouse_or_common_law_partner_on_december_31_checked"
            },
            "produces": {"output": "ca-on/on428_line_75_spouse_or_common_law_partner"},
        },
        {
            "name": "ca/count_by_conditions",
            "title": "Partner's net income needed for the reduction for dependent children",
            "params": {"conditions": "ca-on/on428_line_75_partner_figure_needed_conditions"},
            "consumes": {
                "counts": [
                    "ca-on/on428_line_75_spouse_or_common_law_partner",
                    "ca-on/on428_dependent_children_number_line_75",
                ],
                "amounts": [],
            },
            "produces": {"output": "ca-on/on428_line_75_partner_figure_needed"},
        },
        {
            "name": "core/choose_by_count",
            "title": "Net income to compare with the filer's",
            "unit": "ca/cad",
            "consumes": {
                "count": "ca-on/on428_line_75_partner_figure_needed",
                "when_none": "ca-on/on428_line_75_net_income",
                "when_any": "ca-on/on428_line_75_spouse_net_income_not_below_zero",
            },
            "blank": {"when_any": "compute"},
            "produces": {"output": "ca-on/on428_line_75_compared_net_income"},
        },
        {
            "name": "ca/count_by_conditions",
            "title": "Individual with the higher net income may claim the reduction for "
            "dependent children",
            "params": {"conditions": "ca-on/on428_line_75_higher_net_income_conditions"},
            "consumes": {
                "counts": [],
                "amounts": [
                    "ca-on/on428_line_75_compared_net_income",
                    "ca-on/on428_line_75_net_income",
                ],
            },
            "produces": {"output": "ca-on/on428_line_75_higher_income_claim"},
        },
        {
            "name": "core/multiply_counts",
            "title": "Number of dependent children",
            "reference": "75 box A",
            "consumes": {
                "counts": [
                    "ca-on/on428_dependent_children_number_line_75",
                    "ca-on/on428_line_75_higher_income_claim",
                ]
            },
            "produces": {"output": "ca-on/on428_dependent_children_counted_line_75"},
        },
    ]
