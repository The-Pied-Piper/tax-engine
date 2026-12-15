"""Schedule K (2025) Part B, section 1: the Yes boxes of lines 51 to 59 and the twelve month checks.

Form text (Revenu Quebec TP-1.D.K-V (2025-12), Part B, section 1): "Did any of the following apply
in 2025? If so, check YES for each applicable situation and check the month(s) for which the
situation(s) applied to you (for at least one day). Do not check the same month more than once."
The form prints one Yes box per situation, lines 50 to 59, and one shared "Month(s)" column,
January to December. Each Yes box and each month is a count, 1 for checked and 0 for not, optional
with the default 0, and checked through `ca/yes_or_no_count` (line 50 is tested with its own part).
The real parts are read as files and the kinds from the Quebec registry.
"""

from __future__ import annotations

from decimal import Decimal
from typing import Any

import pytest
import yaml

from tax_engine.domain.kinds import AmountKind, CountKind
from tests.jurisdictions.ca_qc.conftest import QUEBEC_PARTS
from tests.jurisdictions.ca_qc.schedule_k_part_b_support import MONTHS
from tests.jurisdictions.ca_qc.schedule_k_support import FORM_NAME
from tests.jurisdictions.ca_qc.support import quebec_kinds
from tests.kinds import non_negative

# (line, slug, short name of the check step, printed situation).
SITUATIONS = (
    (
        "51", "mess_claim_slip", "MESS claim slip",
        "You held a valid claim slip issued by the Ministère de l’Emploi et de la Solidarité "
        "sociale (MESS)",
    ),
    (
        "52", "last_resort_assistance", "Last-resort assistance",
        "You received last-resort financial assistance or payments under the Aim for Employment "
        "Program or the Basic Income Program",
    ),
    ("53", "under_18_not_married", "Under 18 and not married", "You were under 18 and not married"),
    (
        "54", "full_time_student", "Full-time student",
        "You were at least 18 but under 26, attended an educational institution on a full-time "
        "basis and, at the time, did not have a spouse (see line 447 in the guide)",
    ),
    (
        "55", "registered_indian_or_inuk", "Registered Indian or Inuk",
        "You were an Indian registered with Indigenous Services Canada (ISC) or were recognized "
        "as an Inuk by that department",
    ),
    (
        "56", "james_bay_beneficiary", "James Bay beneficiary",
        "You were a beneficiary under the James Bay and Northern Québec Agreement or the "
        "Northeastern Québec Agreement",
    ),
    (
        "57", "chsld_resident", "CHSLD resident",
        "You were in a residential and long-term care centre (CHSLD)",
    ),
    (
        "58", "functional_impairment", "Functional impairment",
        "You had a functional impairment that occurred before you turned 18 "
        "(see line 447 in the guide)",
    ),
    (
        "59", "other_situations", "Other situations",
        "One of the situations described under “Other situations” at line 447 in the guide "
        "applied to you",
    ),
)  # fmt: skip


def _part(name: str) -> dict[str, Any]:
    part = yaml.safe_load((QUEBEC_PARTS / name).read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    return part


def _check_step(title: str, source: str, output: str) -> dict[str, Any]:
    return {
        "name": "ca/yes_or_no_count",
        "title": title,
        "consumes": {"count": source},
        "blank": {"count": "pass_on"},
        "produces": {"output": output},
    }


CHECKS = [
    (
        f"tp1_schedule_k_line_{line}.yaml",
        _check_step(
            f"{name}, checked",
            f"ca-qc/schedule_k_{slug}_line_{line}",
            f"ca-qc/schedule_k_{slug}_checked_line_{line}",
        ),
    )
    for line, slug, name, _ in SITUATIONS
] + [
    (
        f"tp1_schedule_k_month_{month}.yaml",
        _check_step(
            f"{month.capitalize()}, checked",
            f"ca-qc/schedule_k_month_{month}",
            f"ca-qc/schedule_k_month_{month}_checked",
        ),
    )
    for month in MONTHS
]
MONTH_FIGURES = [
    (
        f"tp1_schedule_k_month_{month}_months.yaml",
        {
            "name": "ca/amount_by_count",
            "title": month.capitalize(),
            "unit": "core/months",
            "params": {"table": "ca-qc/schedule_k_month_months"},
            "consumes": {"count": f"ca-qc/schedule_k_month_{month}_checked"},
            "produces": {"output": f"ca-qc/schedule_k_month_{month}_months"},
        },
    )
    for month in MONTHS
]


@pytest.mark.parametrize(
    ("file", "step"),
    [*CHECKS, *MONTH_FIGURES],
    ids=[file for file, _ in [*CHECKS, *MONTH_FIGURES]],
)
def test_each_check_or_months_part_is_one_step(file: str, step: dict[str, Any]) -> None:
    part = _part(file)

    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": FORM_NAME}
    assert part["capabilities"] == [step]


def test_the_situation_input_part_declares_lines_51_to_59_as_optional_with_the_default_0() -> None:
    part = _part("tp1_schedule_k_lines_51_to_59_input.yaml")

    assert list(part) == ["form", "inputs"]
    assert part["form"] == {"name": FORM_NAME}
    assert part["inputs"] == [
        {
            "name": f"ca-qc/schedule_k_{slug}_line_{line}",
            "title": printed.replace(" (see line 447 in the guide)", ""),
            "reference": line,
            "required": False,
            "default": "0",
            "basis": printed,
        }
        for line, slug, _, printed in SITUATIONS
    ]


def test_the_month_input_part_declares_the_twelve_months_as_optional_with_the_default_0() -> None:
    part = _part("tp1_schedule_k_months_input.yaml")

    assert list(part) == ["form", "inputs"]
    assert part["form"] == {"name": FORM_NAME}
    assert part["inputs"] == [
        {
            "name": f"ca-qc/schedule_k_month_{month}",
            "title": month.capitalize(),
            "required": False,
            "default": "0",
            "basis": f"Month(s): {month.capitalize()}",
        }
        for month in MONTHS
    ]


SITUATION_KINDS = [
    f"ca-qc/schedule_k_{slug}_{checked}line_{line}"
    for line, slug, _, _ in SITUATIONS
    for checked in ("", "checked_")
]
MONTH_KINDS = [
    f"ca-qc/schedule_k_month_{m}{checked}" for m in MONTHS for checked in ("", "_checked")
]
MONTH_FIGURE_KINDS = [f"ca-qc/schedule_k_month_{m}_months" for m in MONTHS]


@pytest.mark.parametrize("identifier", [*SITUATION_KINDS, *MONTH_KINDS])
def test_the_kinds_are_registered_non_negative_counts(identifier: str) -> None:
    kind = quebec_kinds().kind(identifier)

    assert isinstance(kind, CountKind)
    assert kind.value_type is int
    assert non_negative(kind)


@pytest.mark.parametrize("identifier", MONTH_FIGURE_KINDS)
def test_the_month_figures_are_registered_non_negative_decimal_amounts(identifier: str) -> None:
    kind = quebec_kinds().kind(identifier)

    assert isinstance(kind, AmountKind)
    assert kind.value_type is Decimal
    assert non_negative(kind)
