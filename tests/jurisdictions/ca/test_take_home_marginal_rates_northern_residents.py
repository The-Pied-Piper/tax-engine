"""The federal form `ca/take_home_marginal_rates_northern_residents`: the northern residents
deduction in the take-home marginal rate.

Form T2222 line 13 "Enter whichever is less: amount from line 11 or line 12." is the deduction,
line 11 is line 5 plus Zone B (none here, so line 5) and line 12 is "Enter your net income from
line 23600 of your return. multiplied by 20%". Line 5 does not move with salary, so a further
dollar of salary changes the deduction only where line 12 is the lesser, by 20% of the part of the
dollar that stays in the net income (the federal marginal rate form's net income rate). The form
exports that slope as `ca/marginal_northern_deduction_rate`.

The shape tests pin the form's layout, its steps in order and that it holds no provincial fact. The
value tests compose the real Ontario return with `ca/t2222` and the form added (no province imports
them yet), 365 days and 365 additional days as the owner decided, and are worked by hand: line 5 is
8,030.00 (365 x $22) and the 20% limit meets it at net income 40,150.00, which is the salary
40,520.20 (the salary less the CPP first additional contribution, 1% of the salary less 3,500).

- Salary 30,000: net income 29,735.00, line 12 is 5,947.00, below line 5, so the limit applies:
  the slope is 20% x 0.99 = 0.198.
- Net income 40,149.00 (salary 40,519.19): line 12 is 8,029.80, 0.20 below line 5: 0.198.
- Net income 40,150.00 (salary 40,520.20) and 40,151.00 (salary 40,521.21): line 12 is not below
  line 5, the deduction is line 5 and does not grow: 0.
- Salary 70,000: 0. No days: line 11 is 0.00 and the deduction never grows: 0.
The last test runs the return twice a dollar apart and reads the change in line 13 itself.
"""

from __future__ import annotations

import re
from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest

from tax_engine.domain.manifest import Form
from tests.federal_forms import FEDERAL_FORMS
from tests.kinds import bundled_kinds
from tests.manifest_support import real_manifest
from tests.northern_marginal_support import FORM, northern_sheet, northern_worksheets
from tests.t2222_support import figure, t2222

D = Decimal
FOLDER = FEDERAL_FORMS / "take_home_marginal_rates_northern_residents"
EXACT = {"rounding": "ca/exact_rounding"}
GATE = "ca/marginal_rate_gate"
FEDERAL_FORM = "ca/take_home_marginal_rates"

Step = tuple[str, dict[str, str], dict[str, Any], dict[str, str], str]


def _steps(parts: tuple[Path, ...]) -> list[Step]:
    import yaml

    steps: list[Step] = []
    for part in parts:
        body = yaml.safe_load(part.read_text(encoding="utf-8"))
        assert body["form"]["name"] == FORM
        steps.extend(
            (
                step["name"],
                dict(step.get("params", {})),
                dict(step["consumes"]) if "consumes" in step else {},
                dict(step["produces"]),
                step["unit"],
            )
            for step in body["capabilities"]
        )
    return steps


def _form() -> Form:
    (form,) = (form for form in real_manifest("CA-ON").forms if form.name == FEDERAL_FORM)
    return form


def test_the_form_is_made_of_a_header_and_one_part() -> None:
    assert {path.name for path in FOLDER.glob("*.yaml")} == {
        "take_home_marginal_rates_northern_residents.yaml",
        "take_home_marginal_rates_northern_residents_deduction.yaml",
    }


def test_the_header_names_a_required_form_that_exports_the_deduction_rate() -> None:
    import yaml

    header = yaml.safe_load(
        (FOLDER / "take_home_marginal_rates_northern_residents.yaml").read_text(encoding="utf-8")
    )

    assert header["form"] == {
        "name": FORM,
        "required": True,
        "exports": ["ca/marginal_northern_deduction_rate"],
    }
    assert header["capabilities"] == []


def test_the_steps_read_line_11_and_line_12_and_the_net_income_rate_in_order() -> None:
    part = FOLDER / "take_home_marginal_rates_northern_residents_deduction.yaml"

    assert _steps((part,)) == [
        (
            "core/record_total",
            {},
            {"records": "ca/t2222.t2222_line_11"},
            {"output": "ca/marginal_t2222_line_11"},
            "ca/cad",
        ),
        (
            "core/record_total",
            {},
            {"records": "ca/t2222.t2222_line_12"},
            {"output": "ca/marginal_t2222_line_12"},
            "ca/cad",
        ),
        (
            "core/subtract_not_below_zero",
            EXACT,
            {"amount": "ca/marginal_t2222_line_11", "less": "ca/marginal_t2222_line_12"},
            {"output": "ca/marginal_t2222_cap_excess"},
            "ca/cad",
        ),
        (
            "core/amount_by_band_rate",
            {"table": GATE},
            {"base": "ca/marginal_t2222_cap_excess"},
            {"output": "ca/marginal_t2222_cap_gate"},
            "core/percent",
        ),
        (
            "core/rate_figure",
            {"rate": "ca/northern_residency_rate"},
            {},
            {"output": "ca/marginal_northern_residency_rate"},
            "core/percent",
        ),
        (
            "core/multiply_by_rate",
            EXACT,
            {
                "base": "ca/marginal_northern_residency_rate",
                "rate": "ca/marginal_t2222_cap_gate",
            },
            {"output": "ca/marginal_northern_limit_rate"},
            "core/percent",
        ),
        (
            "core/record_total",
            {},
            {"records": "ca/take_home_marginal_rates.marginal_net_income_rate"},
            {"output": "ca/marginal_northern_net_income_rate"},
            "core/percent",
        ),
        (
            "core/multiply_by_rate",
            EXACT,
            {
                "base": "ca/marginal_northern_limit_rate",
                "rate": "ca/marginal_northern_net_income_rate",
            },
            {"output": "ca/marginal_northern_deduction_rate"},
            "core/percent",
        ),
    ]


def test_the_export_is_an_amount_kind_that_cannot_be_negative() -> None:
    kind = bundled_kinds().kind("ca/marginal_northern_deduction_rate")

    assert kind.value_type is Decimal
    assert getattr(kind, "non_negative", False)


def test_the_federal_marginal_rate_form_exports_the_bracket_rate_and_federal_gate() -> None:
    assert {"ca/marginal_federal_bracket_column_rate", "ca/marginal_federal_gate"} <= set(
        _form().exports
    )


def test_the_form_names_no_province() -> None:
    texts = [path.read_text(encoding="utf-8") for path in sorted(FOLDER.glob("*.yaml"))]

    assert texts
    assert not [text for text in texts if re.search(r"\bca-[a-z]{2}\b", text)]


@pytest.mark.parametrize(
    ("salary", "line_12", "excess", "gate", "rate"),
    [
        ("30000", "5947.00", "2083.00", "1", "0.198"),
        ("40519.19", "8029.80", "0.20", "1", "0.198"),
        ("40520.20", "8030.00", "0.00", "0", "0"),
        ("40521.21", "8030.20", "0.00", "0", "0"),
        ("70000", "13867.00", "0.00", "0", "0"),
    ],
)
def test_the_limit_binds_below_net_income_40150_and_the_slope_is_0_198_there(
    tmp_path: Path, salary: str, line_12: str, excess: str, gate: str, rate: str
) -> None:
    sheets = northern_worksheets(tmp_path, salary)
    sheet = northern_sheet(sheets)

    assert figure(sheet, "ca/marginal_t2222_line_11") == D("8030.00")
    assert figure(sheet, "ca/marginal_t2222_line_12") == D(line_12)
    assert figure(sheet, "ca/marginal_t2222_cap_excess") == D(excess)
    assert figure(sheet, "ca/marginal_t2222_cap_gate") == D(gate)
    assert figure(sheet, "ca/marginal_northern_residency_rate") == D("0.2")
    assert figure(sheet, "ca/marginal_northern_deduction_rate") == D(rate)


def test_the_slope_takes_the_part_of_a_dollar_left_in_the_net_income(tmp_path: Path) -> None:
    # Salary 30,000: the CPP first additional rate (1%) leaves 0.99 of a dollar in the net income.
    sheet = northern_sheet(northern_worksheets(tmp_path, "30000"))

    assert figure(sheet, "ca/marginal_northern_net_income_rate") == D("0.99")
    assert figure(sheet, "ca/marginal_northern_limit_rate") == D("0.2")
    assert figure(sheet, "ca/marginal_northern_deduction_rate") == D("0.198")


def test_a_filer_with_no_days_has_no_slope_at_any_salary(tmp_path: Path) -> None:
    # No days: line 11 is 0.00, line 12 is not below it, so the limit never applies.
    sheet = northern_sheet(northern_worksheets(tmp_path, "30000", 0, 0))

    assert figure(sheet, "ca/marginal_t2222_line_11") == D("0.00")
    assert figure(sheet, "ca/marginal_northern_deduction_rate") == D("0")


@pytest.mark.parametrize("salary", ["20000", "30000", "40000", "40520.20", "45000"])
def test_the_slope_is_the_change_in_the_residency_deduction_per_further_dollar(
    tmp_path: Path, salary: str
) -> None:
    # A double run $100 apart (line 12 rounds to the cent, so a dollar is too small a step): the
    # change in T2222 line 13 per dollar is the slope the form reports at the lower salary, wherever
    # the limit applies and where it does not.
    step = D("100")
    low = northern_worksheets(tmp_path / "low", salary)
    high = northern_worksheets(tmp_path / "high", str(D(salary) + step))
    slope = figure(northern_sheet(low), "ca/marginal_northern_deduction_rate")

    change = figure(t2222(high), "ca/t2222_line_13") - figure(t2222(low), "ca/t2222_line_13")

    assert change / step == pytest.approx(slope, abs=D("0.0000001"))
