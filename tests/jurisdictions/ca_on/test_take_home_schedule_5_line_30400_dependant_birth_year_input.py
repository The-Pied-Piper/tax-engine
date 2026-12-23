"""`schedule_5_line_30400_dependant_birth_year_input.yaml`: what the part declares, as the form
prints it.

Schedule 5 (CRA 5000-S5-25E) line 30400, block "Information about your dependant": "First and last
name; Line 55295: Social insurance number (SIN); Address; Year of birth; Relationship to you; Does
this dependant have a mental or physical infirmity?". The year of birth is an optional input of
the form (blank: no dependant named), exported for the provincial forms that copy the claim.
"""

from __future__ import annotations

from typing import Any

import yaml

from tax_engine.domain.kinds import CountKind
from tax_engine.registrations import artifact_kinds
from tests.federal_forms import FEDERAL_FORMS

PART = FEDERAL_FORMS / "schedule_5" / "schedule_5_line_30400_dependant_birth_year_input.yaml"
KIND = "ca/eligible_dependant_birth_year"


def test_the_part_declares_the_form_line() -> None:
    part: Any = yaml.safe_load(PART.read_text(encoding="utf-8"))

    assert part["form"] == {"name": "ca/schedule_5"}
    assert part["inputs"] == [
        {
            "name": KIND,
            "title": "Year of birth",
            "reference": "30400",
            "required": False,
            "default": None,
            "basis": "Line 30400, Information about your dependant: Year of birth",
        }
    ]


def test_the_form_exports_the_kind_and_it_is_a_registered_count_kind() -> None:
    form: Any = yaml.safe_load(
        (FEDERAL_FORMS / "schedule_5" / "schedule_5.yaml").read_text(encoding="utf-8")
    )

    assert KIND in form["form"]["exports"]
    assert isinstance(artifact_kinds().kind(KIND), CountKind)
