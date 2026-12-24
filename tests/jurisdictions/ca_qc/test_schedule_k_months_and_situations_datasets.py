"""The `ca-qc` Schedule K datasets of the check that the situations and months agree, 2025 and
provisional 2026 (the 2026 files are carried forward from 2025).

Revenu Quebec TP-1.D.K-V (2025-12), Schedule K, Part B, section 1: "check YES for each applicable
situation and check the month(s) for which the situation(s) applied to you (for at least one day)".
The conditions read ten counts (the checked answers of lines 50 to 59, in line order) and one
amount (the months before the check, box 62's months). The count is 1 when one condition applies:
no month and no yes (every count equal to 0 and the months equal to 0), or months (more than 0) and
at least one yes (one part with ten tests, any of which holds). The minimum is the whole figure 1
that the count must reach.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca_qc as ca_qc_package
from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.kinds import AmountKind, CountKind
from tax_engine.domain.parameters.amount import AMOUNT, Amount
from tax_engine.domain.parameters.conditions import (
    CONDITIONS,
    Condition,
    ConditionList,
    ConditionPart,
    ConditionTest,
)
from tax_engine.domain.parameters.rounding import NO_ROUNDING
from tax_engine.jurisdictions.ca.capabilities.count_by_conditions import CountByConditions
from tests.jurisdictions.ca_qc.support import (
    quebec_packages,
    quebec_parameter_parsers,
    quebec_units,
)

D = Decimal
SOURCE = YamlParameterSource(quebec_packages().roots(), quebec_parameter_parsers(), quebec_units())
PARAMETERS = Path(ca_qc_package.__file__).parent / "parameters"
CONDITIONS_FAMILY = "ca-qc/schedule_k_months_and_situations_conditions"
MINIMUM_FAMILY = "ca-qc/schedule_k_months_and_situations_minimum"
PRINTED = (
    "check YES for each applicable situation and check the month(s) for which the situation(s) "
    "applied to you (for at least one day)"
)
FORM = "Revenu Quebec TP-1.D.K-V (2025-12)"
PART_B = f"{FORM}, Schedule K, Part B, section 1"
PROVISIONAL_HEADER = (
    "# Provisional: taken from the 2025 form text named in sources; to be "
    "confirmed against the 2026 form text when Revenu Quebec publishes it."
)
DERIVATION_HEADER = (
    "# Derivation: carried forward unchanged from the 2025 file; "
    + "the 2026 form is not yet published."
)
# Made up for this test and not registered: the ten answers, the months and the count they give.
ANSWERS = tuple(CountKind(f"ex/answer_{n}") for n in range(1, 11))
MONTHS_BEFORE = AmountKind("ex/months_before_check")
APPLIES = CountKind("ex/agree")


def _equal_to_0(reads: str, position: int) -> ConditionPart:
    return ConditionPart((ConditionTest(reads, position, "equal_to", D(0), None),))


EXPECTED = ConditionList(
    1,
    (
        Condition(
            PRINTED,
            (_equal_to_0("amount", 1), *(_equal_to_0("count", n) for n in range(1, 11))),
        ),
        Condition(
            PRINTED,
            (
                ConditionPart((ConditionTest("amount", 1, "more_than", D(0), None),)),
                ConditionPart(
                    tuple(ConditionTest("count", n, "equal_to", D(1), None) for n in range(1, 11))
                ),
            ),
        ),
    ),
)


@pytest.mark.parametrize("year", [2025, 2026])
def test_the_conditions_are_no_month_and_no_yes_or_months_and_a_yes(year: int) -> None:
    data = SOURCE.get(CONDITIONS_FAMILY, year, CONDITIONS)

    assert data.values == EXPECTED
    assert data.sources == (PART_B,)
    assert data.rounding == NO_ROUNDING
    assert data.tax_year == year


@pytest.mark.parametrize("year", [2025, 2026])
def test_the_minimum_is_the_whole_figure_1(year: int) -> None:
    data = SOURCE.get(MINIMUM_FAMILY, year, AMOUNT)

    assert data.values == Amount(D("1"))
    assert data.sources == (PART_B,)
    assert data.rounding == NO_ROUNDING
    assert data.tax_year == year


@pytest.mark.parametrize("family", ["conditions", "minimum"])
def test_the_2026_files_are_provisional_and_state_their_derivation(family: str) -> None:
    lines = (PARAMETERS / f"schedule_k_months_and_situations_{family}" / "2026.yaml").read_text()
    head = lines.splitlines()

    assert head[0] == PROVISIONAL_HEADER
    assert head[1] == DERIVATION_HEADER


def test_the_2025_conditions_file_names_the_family_and_the_printed_text() -> None:
    path = PARAMETERS / "schedule_k_months_and_situations_conditions" / "2025.yaml"
    declared: dict[str, Any] = yaml.safe_load(path.read_text())

    assert declared["family"] == CONDITIONS_FAMILY
    assert declared["kind"] == "conditions"
    assert declared["count_when_any_applies"] == "1"
    assert [condition["text"] for condition in declared["conditions"]] == [PRINTED, PRINTED]


@pytest.mark.parametrize(
    ("months", "yes", "count"),
    [
        (0, (), 1),
        (1, (1,), 1),
        (12, (10,), 1),
        (6, (1, 4, 7), 1),
        (3, (), 0),
        (0, (1,), 0),
        (0, (5,), 0),
        (0, (10,), 0),
    ],
    ids=[
        "none", "one month one yes", "12 months line 59", "months and three yes",
        "months with no yes", "line 50 with no months", "line 54 with no months",
        "line 59 with no months",
    ],
)  # fmt: skip
def test_the_count_is_1_only_when_the_months_and_the_yes_answers_agree(
    months: int, yes: tuple[int, ...], count: int
) -> None:
    data = SOURCE.get(CONDITIONS_FAMILY, 2025, CONDITIONS)
    capability = CountByConditions(data, ANSWERS, (MONTHS_BEFORE,), APPLIES)
    given: tuple[Artifact[Any], ...] = (
        *(Artifact(kind, int(n in yes)) for n, kind in enumerate(ANSWERS, start=1)),
        Artifact(MONTHS_BEFORE, D(months)),
    )

    assert capability.compute(given).outputs == (Artifact(APPLIES, count),)
