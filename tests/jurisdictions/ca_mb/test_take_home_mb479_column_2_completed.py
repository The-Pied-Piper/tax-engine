"""Whether column 2 of Form MB479 (2025) lines 1 to 5 is completed, as a part.

The figures are pinned by `test_take_home_mb479_column_2_values.py`, which composes this real part;
this module pins the part's own steps and count kinds.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca_mb
import tax_engine.jurisdictions.ca_mb.catalog as mb_catalog
from tax_engine.domain.kinds import CountKind
from tests.jurisdictions.ca_mb.support import manitoba_kinds
from tests.kinds import non_negative

PART = Path(tax_engine.jurisdictions.ca_mb.__file__).parent / (
    "manifests/2025/mb479_column_2_completed.yaml"
)
DIED_CHECKED = "ca-mb/mb479_spouse_died_column_2_checked"
MEDICAL_CHECKED = "ca-mb/mb479_separate_residences_medical_line_60890_checked"
COMPLETED = "ca-mb/mb479_column_2_completed_count"


def _check(title: str, count: str, output: str) -> dict[str, Any]:
    return {
        "name": "ca/yes_or_no_count",
        "title": title,
        "consumes": {"count": count},
        "blank": {"count": "0"},
        "produces": {"output": output},
    }


def test_the_part_is_the_two_checks_and_the_conditions() -> None:
    part: dict[str, Any] = yaml.safe_load(PART.read_text(encoding="utf-8"))

    assert part["form"] == {"name": "ca-mb/mb479"}
    assert part["capabilities"] == [
        _check(
            "Spouse or common-law partner died in the year",
            "ca-mb/mb479_spouse_died_column_2",
            DIED_CHECKED,
        ),
        _check(
            "Separate principal residences for medical reasons at the end of the year",
            "ca-mb/mb479_separate_residences_medical_line_60890",
            MEDICAL_CHECKED,
        ),
        {
            "name": "ca/count_by_conditions",
            "title": "Multiplier that is 0 when column 2 of lines 1 to 5 is not completed",
            "params": {"conditions": "ca-mb/family_income_column_2_exclusions"},
            "consumes": {
                "counts": [
                    DIED_CHECKED,
                    MEDICAL_CHECKED,
                    "ca-mb/mb479_spouse_or_common_law_partner",
                ],
                "amounts": [],
            },
            "produces": {"output": COMPLETED},
        },
    ]


@pytest.mark.parametrize(
    ("identifier", "declared"),
    [
        (DIED_CHECKED, mb_catalog.MB479_SPOUSE_DIED_COLUMN_2_CHECKED),
        (MEDICAL_CHECKED, mb_catalog.MB479_SEPARATE_RESIDENCES_MEDICAL_LINE_60890_CHECKED),
        (COMPLETED, mb_catalog.MB479_COLUMN_2_COMPLETED_COUNT),
    ],
)
def test_the_count_kinds_are_registered_non_negative_counts(
    identifier: str, declared: CountKind
) -> None:
    kind = manitoba_kinds().kind(identifier)

    assert kind is declared
    assert isinstance(kind, CountKind)
    assert non_negative(kind)
