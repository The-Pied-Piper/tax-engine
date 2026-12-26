"""`schedule_5_line_30400_partner_input.yaml`: what the part declares, as the form prints it.

Schedule 5 (CRA 5000-S5-25E) line 30400: "You did not have a spouse or common-law partner or, if you
did, you were not living with them, supporting them, or being supported by them". The answer is an
optional input of the form (blank is read as 1 by the claim check).
"""

from __future__ import annotations

from typing import Any

import yaml

from tax_engine.domain.kinds import CountKind
from tax_engine.registrations import artifact_kinds
from tests.federal_forms import FEDERAL_FORMS

PART = FEDERAL_FORMS / "schedule_5" / "schedule_5_line_30400_partner_input.yaml"
KIND = "ca/partner_lived_with_supported_or_supported_by"


def test_the_part_declares_the_form_line() -> None:
    part: Any = yaml.safe_load(PART.read_text(encoding="utf-8"))

    assert part["form"] == {"name": "ca/schedule_5"}
    assert part["inputs"] == [
        {
            "name": KIND,
            "title": "Living with, supporting, or being supported by your spouse or common-law "
            "partner",
            "reference": "30400",
            "required": False,
            "default": None,
            "basis": "Line 30400: You did not have a spouse or common-law partner or, if you did, "
            "you were not living with them, supporting them, or being supported by them",
        }
    ]


def test_the_form_exports_the_kind_and_it_is_a_registered_count_kind() -> None:
    form: Any = yaml.safe_load(
        (FEDERAL_FORMS / "schedule_5" / "schedule_5.yaml").read_text(encoding="utf-8")
    )

    assert KIND in form["form"]["exports"]
    assert isinstance(artifact_kinds().kind(KIND), CountKind)
