"""The `ca-mb/seniors_school_tax_rebate_conditions` dataset for 2025 and 2026: who can claim the
seniors school tax rebate (MB479 line 52).

Manitoba guide 5007-PC, "Individuals who qualify": "You (or your spouse or common-law partner)
were residents of Manitoba at the end of the year / You (or your spouse or common-law partner) were
65 years of age or older at the end of the year".

Two conditions on counts: count 1 (equal to 0 for not 65 or older) and count 2 (equal to 1 for not a
resident of Manitoba at the end of the year). The count is 0 when either applies and 1 when neither
does; nothing is rounded. The 2026 file is provisional, carried forward from 2025.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path

import pytest

import tax_engine.jurisdictions.ca_mb
from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.conditions import (
    CONDITIONS,
    Condition,
    ConditionList,
    ConditionPart,
    ConditionTest,
)
from tax_engine.domain.parameters.rounding import NO_ROUNDING
from tests.jurisdictions.ca_mb.support import manitoba_packages, manitoba_parameter_parsers

D = Decimal
SOURCE = YamlParameterSource(manitoba_packages().roots(), manitoba_parameter_parsers())
SOURCES = ("https://www.canada.ca/content/dam/cra-arc/formspubs/pub/5007-pc/5007-pc-25e.txt",)
PROVISIONAL = (
    "# Provisional: taken from the 2025 form text named in sources; to be confirmed against "
    "the 2026 form text when CRA publishes it."
)
DERIVATION = (
    "# Derivation: carried forward unchanged from the 2025 file; "
    "the 2026 guide is not yet published."
)
FAMILY = "ca-mb/seniors_school_tax_rebate_conditions"


@pytest.mark.parametrize("year", [2025, 2026])
def test_the_conditions_are_not_65_or_not_resident_give_0(year: int) -> None:
    data = SOURCE.get(FAMILY, year, CONDITIONS)

    assert data.rounding == NO_ROUNDING
    assert data.sources == SOURCES
    assert data.tax_year == year
    assert data.values == ConditionList(
        0,
        (
            Condition(
                "You were not 65 years of age or older at the end of the year",
                (ConditionPart((ConditionTest("count", 1, "equal_to", D(0), None),)),),
            ),
            Condition(
                "You were not a resident of Manitoba at the end of the year",
                (ConditionPart((ConditionTest("count", 2, "equal_to", D(1), None),)),),
            ),
        ),
    )


def test_the_2026_file_is_provisional_and_states_its_derivation() -> None:
    path = (
        Path(tax_engine.jurisdictions.ca_mb.__file__).parent
        / "parameters"
        / FAMILY.removeprefix("ca-mb/")
        / "2026.yaml"
    )

    assert path.read_text(encoding="utf-8").splitlines()[:2] == [PROVISIONAL, DERIVATION]
