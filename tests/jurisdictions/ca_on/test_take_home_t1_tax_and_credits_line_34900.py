"""`t1_tax_and_credits_line_34900.yaml`: what the part declares, as the form prints it."""

from __future__ import annotations

from typing import Any

import yaml

from tests.federal_forms import FEDERAL_FORMS

PART = FEDERAL_FORMS / "t1_tax_and_credits" / "t1_tax_and_credits_line_34900.yaml"


def test_the_part_declares_the_form_line() -> None:
    part: Any = yaml.safe_load(PART.read_text(encoding="utf-8"))

    assert part["form"] == {"name": "ca/t1_tax_and_credits"}
    assert part["capabilities"] == [
        {
            "name": "core/record_total",
            "title": "Donations and gifts",
            "reference": "34900",
            "unit": "ca/cad",
            "consumes": {"records": "ca/schedule_9_allowable_donations.donations_and_gifts_credit"},
            "produces": {"output": "ca/donations_and_gifts_line_34900"},
        }
    ]
