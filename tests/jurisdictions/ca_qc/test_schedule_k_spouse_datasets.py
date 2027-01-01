"""The `ca-qc` Schedule K datasets for a filer with a spouse, 2025 as printed and 2026 as shipped
(provisional, from Quebec Finance bulletin 2026-9; the 2026 header lines are pinned in
`test_schedule_k_brackets_2026.py`).

Revenu Quebec TP-1.D.K-V (2025-12), Schedule K, Part A: "If you had a spouse on December 31, 2025,
enter $32,240; otherwise, enter $19,890." (line 41); "If you had a spouse on December 31, 2025, and
you had a dependent child (see line 447 in the guide for the definition), enter $4,220. If you had
more than one dependent child, enter $8,120." (line 42); "If you did not have a spouse on December
31, 2025, but you had a dependent child ..." (line 44, which applies only without a spouse).

Part C, table "Individual with a spouse on December 31": column A for a line 48 of $5,000 or less
and column B above $5,000; line 78 "0,000 00" and "5,000 00", line 80 "3.93%" and "5.89%", line 82
"000 00" and "196 50".

Each printed amount is held as printed, claimed whole: the `credit` kind, rounded half-up to the
cent as the form's boxes are dollars and cents. The brackets hold each column's lower bound (line
78), rate (line 80) and printed constant (line 82), with no rounding rule, as the without-a-spouse
table. The no-spouse condition is one test, the spouse answer (the first count) equals 0.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.kinds import CountKind
from tax_engine.domain.parameters.brackets import BRACKETS
from tax_engine.domain.parameters.conditions import (
    CONDITIONS,
    Condition,
    ConditionList,
    ConditionPart,
    ConditionTest,
)
from tax_engine.domain.parameters.credit import CREDIT, Credit
from tax_engine.domain.parameters.rounding import NO_ROUNDING, RoundingMode, RoundTo
from tax_engine.jurisdictions.ca.capabilities.count_by_conditions import CountByConditions
from tests.jurisdictions.ca_qc.support import quebec_packages, quebec_parameter_parsers

D = Decimal
SOURCE = YamlParameterSource(quebec_packages().roots(), quebec_parameter_parsers())
PART_A = "Revenu Quebec TP-1.D.K-V (2025-12), Schedule K, Part A"
PART_C = "Revenu Quebec TP-1.D.K-V (2025-12), Schedule K, Part C"
BULLETIN = (
    "Ministere des Finances du Quebec, Bulletin d'information 2026-9 (10 December 2026), "
    "section 1.3.2, Table 1 and notes 46 and 47"
)
CREDITS = [
    ("schedule_k_line_41_with_spouse_amount", "32240", "33010"),
    ("schedule_k_line_42_one_child_amount", "4220", "4305"),
    ("schedule_k_line_42_more_than_one_child_amount", "8120", "8285"),
]
# Made up for this test and not registered: the spouse answer and the count it gives.
SPOUSE = CountKind("ex/spouse")
APPLIES = CountKind("ex/applies")


@pytest.mark.parametrize(("family", "printed", "bulletin"), CREDITS)
def test_the_credit_figures(family: str, printed: str, bulletin: str) -> None:
    for year, figure, sources in (
        (2025, printed, (PART_A,)),
        (2026, bulletin, (PART_A, BULLETIN)),
    ):
        data = SOURCE.get(f"ca-qc/{family}", year, CREDIT)

        assert data.values == Credit(amount=D(figure))
        assert data.rounding == RoundTo(D("0.01"), RoundingMode.HALF_UP)
        assert data.sources == sources


def test_the_brackets_with_a_spouse_are_the_two_columns_as_printed() -> None:
    for year, rates, constant, sources in (
        (2025, ("0.0393", "0.0589"), "196.50", (PART_C,)),
        (2026, ("0.0405", "0.0606"), "202.50", (PART_C, BULLETIN)),
    ):
        data = SOURCE.get("ca-qc/schedule_k_brackets_with_spouse", year, BRACKETS)

        assert [(b.lower, b.rate, b.tax_at_start) for b in data.values.brackets] == [
            (D("0"), D(rates[0]), D("0.00")),
            (D("5000"), D(rates[1]), D(constant)),
        ]
        assert data.values.up_to is None
        assert data.rounding == NO_ROUNDING
        assert data.values.tax_at_start_rounding == NO_ROUNDING
        assert data.sources == sources


def test_the_no_spouse_condition_is_a_spouse_answer_equal_to_0() -> None:
    for year in (2025, 2026):
        data = SOURCE.get("ca-qc/schedule_k_no_spouse_conditions", year, CONDITIONS)

        assert data.values == ConditionList(
            1,
            (
                Condition(
                    "No spouse on December 31",
                    (ConditionPart((ConditionTest("count", 1, "equal_to", D(0), None),)),),
                ),
            ),
        )
        assert data.sources == (PART_A,)
        assert data.rounding == NO_ROUNDING


@pytest.mark.parametrize(("answer", "count"), [(0, 1), (1, 0)])
def test_the_count_is_1_without_a_spouse_and_0_with_one(answer: int, count: int) -> None:
    data = SOURCE.get("ca-qc/schedule_k_no_spouse_conditions", 2025, CONDITIONS)
    capability = CountByConditions(data, (SPOUSE,), (), APPLIES)

    assert capability.compute((Artifact(SPOUSE, answer),)).outputs == (Artifact(APPLIES, count),)
