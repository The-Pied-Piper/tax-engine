"""The `ca-qc` Schedule K datasets of the spouse's months, 2025 and provisional 2026 (the 2026
files are carried forward from 2025).

Revenu Quebec TP-1.D.K-V (2025-12), Schedule K, Part B, section 2: "check YES for each applicable
situation and check the month(s) for which the situation(s) applied to your spouse (for at least
one day)". The agreement conditions read the ten checked answers of lines 64 to 73 and the months
before the check (box 76's months), as the filer's do for lines 50 to 59
(`test_schedule_k_months_and_situations_datasets.py`). Guide TP-1.G-V (2025-12): a checked line 73
enters 12 months ("Enter '12' on line 62 or 76"), but a spouse who died has box 73 and the months
following the death checked, so line 73 enters the 12 only when no month is checked.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest

import tax_engine.jurisdictions.ca_qc as ca_qc_package
from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.kinds import AmountKind, CountKind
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
AGREE_FAMILY = "ca-qc/schedule_k_spouse_months_and_situations_conditions"
WITHOUT_MONTHS_FAMILY = "ca-qc/schedule_k_spouse_other_situations_without_months_conditions"
PRINTED = (
    "check YES for each applicable situation and check the month(s) for which the situation(s) "
    "applied to your spouse (for at least one day)"
)
# Made up for this test and not registered: the answers, the months and the count they give.
ANSWERS = tuple(CountKind(f"ex/answer_{n}") for n in range(1, 11))
MONTHS_BEFORE = AmountKind("ex/months_before_check")
APPLIES = CountKind("ex/agree")


def _equal_to_0(reads: str, position: int) -> ConditionPart:
    return ConditionPart((ConditionTest(reads, position, "equal_to", D(0), None),))


AGREE = ConditionList(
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
WITHOUT_MONTHS = ConditionList(
    1,
    (
        Condition(
            "Line 73 checked and no month checked",
            (
                ConditionPart((ConditionTest("count", 1, "equal_to", D(1), None),)),
                ConditionPart((ConditionTest("amount", 1, "equal_to", D(0), None),)),
            ),
        ),
    ),
)


@pytest.mark.parametrize(
    ("family", "expected"), [(AGREE_FAMILY, AGREE), (WITHOUT_MONTHS_FAMILY, WITHOUT_MONTHS)]
)
@pytest.mark.parametrize("year", [2025, 2026])
def test_the_conditions_of_each_year(family: str, expected: ConditionList, year: int) -> None:
    data = SOURCE.get(family, year, CONDITIONS)

    assert data.values == expected
    assert data.rounding == NO_ROUNDING
    assert data.tax_year == year


@pytest.mark.parametrize(
    "family",
    [
        "schedule_k_spouse_months_and_situations_conditions",
        "schedule_k_spouse_other_situations_without_months_conditions",
    ],
)
def test_the_2026_files_are_provisional_and_state_their_derivation(family: str) -> None:
    head = (PARAMETERS / family / "2026.yaml").read_text().splitlines()

    assert head[0].startswith("# Provisional: taken from the 2025 form text")
    assert head[1].startswith("# Derivation: carried forward unchanged from the 2025 file")


@pytest.mark.parametrize(
    ("months", "yes", "count"),
    [(0, (), 1), (1, (1,), 1), (12, (10,), 1), (3, (), 0), (0, (1,), 0), (0, (10,), 0)],
    ids=["none", "one month one yes", "12 months line 73", "months with no yes",
         "line 64 with no months", "line 73 with no months"],
)  # fmt: skip
def test_the_agreement_count_is_1_only_when_the_months_and_the_yes_answers_agree(
    months: int, yes: tuple[int, ...], count: int
) -> None:
    capability = CountByConditions(
        SOURCE.get(AGREE_FAMILY, 2025, CONDITIONS), ANSWERS, (MONTHS_BEFORE,), APPLIES
    )
    given: tuple[Artifact[Any], ...] = (
        *(Artifact(kind, int(n in yes)) for n, kind in enumerate(ANSWERS, start=1)),
        Artifact(MONTHS_BEFORE, D(months)),
    )

    assert capability.compute(given).outputs == (Artifact(APPLIES, count),)


@pytest.mark.parametrize(
    ("line_73", "months", "count"), [(1, 0, 1), (1, 3, 0), (0, 0, 0), (0, 3, 0)]
)
def test_line_73_enters_the_12_months_only_when_it_is_checked_and_no_month_is(
    line_73: int, months: int, count: int
) -> None:
    capability = CountByConditions(
        SOURCE.get(WITHOUT_MONTHS_FAMILY, 2025, CONDITIONS), ANSWERS[:1], (MONTHS_BEFORE,), APPLIES
    )
    given: tuple[Artifact[Any], ...] = (
        Artifact(ANSWERS[0], line_73),
        Artifact(MONTHS_BEFORE, D(months)),
    )

    assert capability.compute(given).outputs == (Artifact(APPLIES, count),)
