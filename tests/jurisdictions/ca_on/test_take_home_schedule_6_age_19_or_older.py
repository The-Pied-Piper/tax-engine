"""Schedule 6 (5000-S6, 2025) opening condition "You were, at the end of the year, 19 years of
age or older, or you resided with your spouse or common-law partner or your child", as the real
manifest parts wire it: `schedule_6_resided_with_partner.yaml` and
`schedule_6_age_19_or_older.yaml`, loaded from the package. The behaviour is tested end to end in
`end_to_end/test_cwb_with_spouse_or_dependant.py` and through line 21 in
`test_take_home_schedule_6_line_21.py`.
"""

from __future__ import annotations

import yaml

from tests.federal_forms import FEDERAL_FORMS


def test_the_age_parts_read_the_year_and_work_out_the_age_test() -> None:
    resided_path = FEDERAL_FORMS / "schedule_6" / "schedule_6_resided_with_partner.yaml"
    age_path = FEDERAL_FORMS / "schedule_6" / "schedule_6_age_19_or_older.yaml"
    resided_part = yaml.safe_load(resided_path.read_text(encoding="utf-8"))
    age_part = yaml.safe_load(age_path.read_text(encoding="utf-8"))

    assert resided_part["form"] == age_part["form"] == {"name": "ca/schedule_6"}
    (resided,) = resided_part["capabilities"]
    year, flag = age_part["capabilities"]
    assert year["name"] == "core/first_record_count"
    assert year["consumes"] == {"records": "ca/t1_lines_copied_by_provinces.birth_year_checked"}
    assert year["produces"] == {"output": "ca/cwb_birth_year"}
    assert resided["name"] == "ca/count_by_conditions"
    assert resided["params"] == {"conditions": "ca/cwb_resided_with_partner_conditions"}
    assert resided["consumes"]["counts"] == [
        "ca/cwb_spouse_or_common_law_partner",
        "ca/cwb_partner_died_on_or_before_june_30_checked",
        "ca/cwb_partner_separate_and_apart_90_days_checked",
        "ca/cwb_partner_died_after_june_30_not_cohabiting_on_date_of_death_checked",
    ]
    assert resided["produces"] == {"output": "ca/cwb_resided_with_partner"}
    assert flag["name"] == "ca/count_by_conditions"
    assert flag["params"] == {"conditions": "ca/cwb_age_19_or_older_conditions"}
    assert flag["consumes"]["counts"] == [
        "ca/cwb_birth_year",
        "ca/cwb_resided_with_partner",
        "ca/cwb_eligible_dependant",
        "ca/cwb_resided_with_child_checked",
    ]
    assert flag["produces"] == {"output": "ca/cwb_age_19_or_older"}
