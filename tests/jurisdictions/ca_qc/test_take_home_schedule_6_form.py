"""Quebec's own Schedule 6 (5005-S6, 2025) as a form part set, `ca-qc/schedule_6`: its declaration
and the parts that differ from the shared federal `ca/schedule_6`.

Quebec prints the form with four columns, so lines 19, 21 and 24 are `core/choose_by_count` steps
over the checked answer of line 38100 between the two printed figures that apply to a filer without
a spouse (each read through its own dataset: `core/rate_figure` for the rate, `core/credit_amount`
for the amounts), and line 20 multiplies by the chosen rate (`core/multiply_by_rate`, rounded
half-up to the cent). Lines 17 and 26 print the same figure for a filer with a dependant and no
spouse, so they stay the existing datasets. Line 14 (secondary earner exemption) needs an eligible
spouse and is left out with the spouse lines (owner ruling, 19 Nov 2026), so its optional input is
not declared. The figures that the lines produce are pinned in `end_to_end/test_schedule_6.py`.
"""

from __future__ import annotations

from typing import Any

import pytest
import yaml

from tests.jurisdictions.ca_qc.conftest import QUEBEC_PARTS

FORM = "ca-qc/schedule_6"
CHECKED = "ca-qc/cwb_eligible_dependant_checked_line_38100"
SHAPE_KEYS = ("name", "reference", "params", "consumes", "produces")


def _part(name: str) -> dict[str, Any]:
    part = yaml.safe_load((QUEBEC_PARTS / name).read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    assert part["form"]["name"] == FORM
    return part


def _steps(name: str) -> list[dict[str, Any]]:
    return [{key: step.get(key) for key in SHAPE_KEYS} for step in _part(name)["capabilities"]]


def test_the_form_declaration_exports_line_28() -> None:
    form = _part("schedule_6.yaml")["form"]

    assert form["required"] is True
    assert form["exports"] == ["ca-qc/cwb_benefit_line_28"]


def test_line_14_has_no_part_and_declares_no_input() -> None:
    assert (QUEBEC_PARTS / "schedule_6.yaml").is_file()
    assert not (QUEBEC_PARTS / "schedule_6_line_14_inputs.yaml").exists()
    declared = {
        entry["name"]
        for path in QUEBEC_PARTS.glob("schedule_6*.yaml")
        for entry in yaml.safe_load(path.read_text(encoding="utf-8")).get("inputs", [])
    }
    assert "ca-qc/cwb_secondary_earner_exemption" not in declared


def test_line_19_chooses_37_3_percent_or_20_percent() -> None:
    assert _steps("schedule_6_line_19.yaml") == [
        {
            "name": "core/rate_figure",
            "reference": None,
            "params": {"rate": "ca-qc/cwb_rate"},
            "consumes": None,
            "produces": {"output": "ca-qc/cwb_rate"},
        },
        {
            "name": "core/rate_figure",
            "reference": None,
            "params": {"rate": "ca-qc/cwb_rate_with_eligible_dependant"},
            "consumes": None,
            "produces": {"output": "ca-qc/cwb_rate_with_eligible_dependant"},
        },
        {
            "name": "core/choose_by_count",
            "reference": "19",
            "params": None,
            "consumes": {
                "count": CHECKED,
                "when_none": "ca-qc/cwb_rate",
                "when_any": "ca-qc/cwb_rate_with_eligible_dependant",
            },
            "produces": {"output": "ca-qc/cwb_rate_line_19"},
        },
    ]


def test_line_20_multiplies_line_18_by_line_19() -> None:
    assert _steps("schedule_6_line_20.yaml") == [
        {
            "name": "core/multiply_by_rate",
            "reference": "20",
            "params": {"rounding": "ca-qc/cent_rounding"},
            "consumes": {
                "base": "ca-qc/cwb_working_income_over_base_amount",
                "rate": "ca-qc/cwb_rate_line_19",
            },
            "produces": {"output": "ca-qc/cwb_working_income_rate_line_20"},
        }
    ]


@pytest.mark.parametrize(
    ("part", "line", "family", "kind"),
    [
        (
            "schedule_6_line_24.yaml",
            "24",
            "cwb_reduction_threshold",
            "cwb_reduction_threshold_line_24",
        ),
    ],
)
def test_lines_21_and_24_choose_the_printed_amount_by_the_answer(
    part: str, line: str, family: str, kind: str
) -> None:
    assert _steps(part) == [
        {
            "name": "core/credit_amount",
            "reference": None,
            "params": {"amount": f"ca-qc/{family}"},
            "consumes": None,
            "produces": {"output": f"ca-qc/{family}"},
        },
        {
            "name": "core/credit_amount",
            "reference": None,
            "params": {"amount": f"ca-qc/{family}_with_eligible_dependant"},
            "consumes": None,
            "produces": {"output": f"ca-qc/{family}_with_eligible_dependant"},
        },
        {
            "name": "core/choose_by_count",
            "reference": line,
            "params": None,
            "consumes": {
                "count": CHECKED,
                "when_none": f"ca-qc/{family}",
                "when_any": f"ca-qc/{family}_with_eligible_dependant",
            },
            "produces": {"output": f"ca-qc/{kind}"},
        },
    ]


def test_line_21_chooses_the_printed_maximum_then_applies_the_age_19_test() -> None:
    assert _steps("schedule_6_line_21.yaml") == [
        {
            "name": "core/first_record_count",
            "reference": None,
            "params": None,
            "consumes": {"records": "ca/t1_lines_copied_by_provinces.age_19_or_older"},
            "produces": {"output": "ca-qc/cwb_age_19_or_older"},
        },
        {
            "name": "core/credit_amount",
            "reference": None,
            "params": {"amount": "ca-qc/cwb_maximum"},
            "consumes": None,
            "produces": {"output": "ca-qc/cwb_maximum"},
        },
        {
            "name": "core/credit_amount",
            "reference": None,
            "params": {"amount": "ca-qc/cwb_maximum_with_eligible_dependant"},
            "consumes": None,
            "produces": {"output": "ca-qc/cwb_maximum_with_eligible_dependant"},
        },
        {
            "name": "core/choose_by_count",
            "reference": None,
            "params": None,
            "consumes": {
                "count": CHECKED,
                "when_none": "ca-qc/cwb_maximum",
                "when_any": "ca-qc/cwb_maximum_with_eligible_dependant",
            },
            "produces": {"output": "ca-qc/cwb_maximum_claim"},
        },
        {
            "name": "core/times_count",
            "reference": "21",
            "params": {"rounding": "ca-qc/cent_rounding"},
            "consumes": {
                "amount": "ca-qc/cwb_maximum_claim",
                "count": "ca-qc/cwb_age_19_or_older",
            },
            "produces": {"output": "ca-qc/cwb_maximum_line_21"},
        },
    ]
