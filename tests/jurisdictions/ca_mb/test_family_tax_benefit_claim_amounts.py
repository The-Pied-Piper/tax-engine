"""The Schedule MB428-A (5007-a-25e.txt) datasets of lines 2, 3, 7, 8 and 9, 2025 and 2026.

Line 2 and line 3 print "Claim $2,065" and lines 7, 8 and 9 print "multiplied by $2,752": each
printed figure is held as printed, claimed whole (the `credit` kind), rounded half-up to the cent,
the project's choice, as the form states no rounding rule. Lines 2 and 3 are claimed when the
MB428 line they read (line 58120 and line 58160) is above 0 (the ticket's build plan): the
`conditions` datasets, the one amount above 0, count 1 when it applies and 0 when it does not,
nothing rounded. The 2026 files carry the 2025 figures forward and say so, provisionally.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.conditions import (
    CONDITIONS,
    Condition,
    ConditionList,
    ConditionPart,
    ConditionTest,
)
from tax_engine.domain.parameters.credit import CREDIT, Credit
from tax_engine.domain.parameters.rounding import NO_ROUNDING, RoundingMode, RoundTo
from tax_engine.domain.registry import Namespace
from tests.jurisdictions.ca_mb.support import manitoba_packages, manitoba_parameter_parsers

D = Decimal
SOURCE = YamlParameterSource(manitoba_packages().roots(), manitoba_parameter_parsers())
CRA_FORM_TEXT = "https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/5007-a/5007-a-25e.txt"
CLAIMS = {
    "ca-mb/family_tax_benefit_spouse_amount_line_2": "2065",
    "ca-mb/family_tax_benefit_eligible_dependant_amount_line_3": "2065",
    "ca-mb/family_tax_benefit_disability_amount_line_7": "2752",
    "ca-mb/family_tax_benefit_disabled_dependants_amount_line_8": "2752",
    "ca-mb/family_tax_benefit_dependent_children_amount_line_9": "2752",
}
CONDITION_TEXTS = {
    "ca-mb/family_tax_benefit_spouse_amount_conditions": (
        "Amount for dependent spouse or common-law partner claimed on line 58120 of your Form MB428"
    ),
    "ca-mb/family_tax_benefit_eligible_dependant_amount_conditions": (
        "Amount for an eligible dependant claimed on line 58160 of your Form MB428"
    ),
}
FAMILIES = (*CLAIMS, *CONDITION_TEXTS)


@pytest.mark.parametrize("year", [2025, 2026])
@pytest.mark.parametrize(("family", "amount"), CLAIMS.items())
def test_each_claim_is_the_printed_figure_rounded_half_up_to_the_cent(
    family: str, amount: str, year: int
) -> None:
    data = SOURCE.get(family, year, CREDIT)

    assert data.values == Credit(amount=D(amount))
    assert data.rounding == RoundTo(D("0.01"), RoundingMode.HALF_UP)
    assert data.sources == (CRA_FORM_TEXT,)


@pytest.mark.parametrize("year", [2025, 2026])
@pytest.mark.parametrize(("family", "text"), CONDITION_TEXTS.items())
def test_lines_2_and_3_are_claimed_when_the_mb428_amount_is_above_zero(
    family: str, text: str, year: int
) -> None:
    data = SOURCE.get(family, year, CONDITIONS)

    assert data.values == ConditionList(
        1,
        (
            Condition(
                text, (ConditionPart((ConditionTest("amount", 1, "more_than", D(0), None),)),)
            ),
        ),
    )
    assert data.values.count_when_none_applies == 0
    assert data.rounding == NO_ROUNDING
    assert data.sources == (CRA_FORM_TEXT,)


@pytest.mark.parametrize("family", FAMILIES)
def test_the_2026_file_is_provisional_and_carried_forward_unchanged(family: str) -> None:
    root = manitoba_packages().roots()[Namespace("ca-mb")]
    text = (root / "parameters" / family.removeprefix("ca-mb/") / "2026.yaml").read_text()

    assert (
        "# Provisional: taken from the 2025 form text named in sources; to be confirmed against "
        "the 2026 form text when CRA publishes it.\n"
        "# Derivation: carried forward unchanged from the 2025 file; the 2026 form is not yet "
        "published.\n"
    ) in text
