"""Schedule 6 (5005-S6, 2025) opening condition "You were, at the end of the year, 19 years of
age or older, or you resided with your spouse or common-law partner or your child", as the real
Quebec manifest parts wire it: `schedule_6_resided_with_partner.yaml` and
`schedule_6_age_19_or_older.yaml`. The behaviour is tested end to end in
`end_to_end/test_schedule_6_under_19.py`.
"""

from __future__ import annotations

import yaml

from tests.jurisdictions.ca_qc.conftest import QUEBEC_PARTS


def test_the_age_parts_read_the_year_and_work_out_the_age_test() -> None:
    resided_part = yaml.safe_load(
        (QUEBEC_PARTS / "schedule_6_resided_with_partner.yaml").read_text(encoding="utf-8")
    )
    age_part = yaml.safe_load(
        (QUEBEC_PARTS / "schedule_6_age_19_or_older.yaml").read_text(encoding="utf-8")
    )

    assert resided_part["form"] == age_part["form"] == {"name": "ca-qc/schedule_6"}
    (resided,) = resided_part["capabilities"]
    year, parent, flag = age_part["capabilities"]
    assert year["name"] == "core/first_record_count"
    assert year["consumes"] == {"records": "ca/t1_lines_copied_by_provinces.birth_year_checked"}
    assert year["produces"] == {"output": "ca-qc/cwb_birth_year"}
    assert parent["name"] == "core/first_record_count"
    assert parent["consumes"] == {
        "records": "ca/t1_lines_copied_by_provinces.parent_of_a_child_checked"
    }
    assert parent["produces"] == {"output": "ca-qc/cwb_parent_of_a_child"}
    assert resided["name"] == "ca/count_by_conditions"
    assert resided["params"] == {"conditions": "ca-qc/cwb_resided_with_partner_conditions"}
    assert resided["consumes"]["counts"] == [
        "ca-qc/cwb_spouse_or_common_law_partner",
        "ca-qc/cwb_partner_died_on_or_before_june_30_checked",
        "ca-qc/cwb_partner_separate_and_apart_90_days_checked",
        "ca-qc/cwb_partner_died_after_june_30_not_cohabiting_on_date_of_death_checked",
    ]
    assert resided["produces"] == {"output": "ca-qc/cwb_resided_with_partner"}
    assert flag["name"] == "ca/count_by_conditions"
    assert flag["params"] == {"conditions": "ca-qc/cwb_age_19_or_older_conditions"}
    assert flag["consumes"]["counts"] == [
        "ca-qc/cwb_birth_year",
        "ca-qc/cwb_resided_with_partner",
        "ca-qc/cwb_parent_of_a_child",
    ]
    assert flag["produces"] == {"output": "ca-qc/cwb_age_19_or_older"}
