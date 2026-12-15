"""The `ca-qc` Schedule K datasets for the spouse's premium (Part B, section 2 and Part C lines 94,
95 and 97), 2025 as printed; the 2026 files are carried forward unchanged and provisional, which
`test_every_family_has_2026.py` pins (header lines and equality with 2025).

Revenu Quebec TP-1.D.K-V (2025-12), Schedule K, Part C: "If you wish to pay your spouse's premium,
complete lines 91 through 97". The ticket's build plan gives the spouse's figures as copies of the
filer's own: the months of boxes 74 and 75 as those of boxes 60 and 61 (a yes is 6 months of the
half, a no is 0), the monthly amounts as the 62.00 and 63.83 of the line 88 rows, and the maximum of
line 94 as the 755.00 of line 87. The printed wording of lines 94 and 95 is to be confirmed.

Each printed amount is held as printed, claimed whole: the `credit` kind, rounded half-up to the
cent as the form's boxes are dollars and cents. The condition for line 97 is one condition with two
parts, all of which hold: the choice to pay the spouse's premium (the first count) equals 1 and the
spouse answer (the second count) equals 1; the count is 1 when it applies and 0 when it does not.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.kinds import CountKind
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
from tax_engine.jurisdictions.ca.parameter_shapes.amount_by_count import (
    AMOUNT_BY_COUNT,
    AmountByCount,
)
from tests.jurisdictions.ca_qc.support import (
    quebec_packages,
    quebec_parameter_parsers,
    quebec_units,
)

D = Decimal
SOURCE = YamlParameterSource(quebec_packages().roots(), quebec_parameter_parsers(), quebec_units())
FORM = "Revenu Quebec TP-1.D.K-V (2025-12)"
PART_C = "Revenu Quebec TP-1.D.K-V (2025-12), Schedule K, Part C"
CENT = RoundTo(D("0.01"), RoundingMode.HALF_UP)
CREDITS = [
    ("schedule_k_monthly_amount_box_74", "62.00"),
    ("schedule_k_monthly_amount_box_75", "63.83"),
    ("schedule_k_line_94_maximum", "755"),
]
# Made up for this test and not registered: the choice, the spouse answer and the count they give.
CHOICE = CountKind("ex/choice")
SPOUSE = CountKind("ex/spouse")
APPLIES = CountKind("ex/applies")


@pytest.mark.parametrize(("family", "printed"), CREDITS)
def test_the_credit_figures(family: str, printed: str) -> None:
    data = SOURCE.get(f"ca-qc/{family}", 2025, CREDIT)

    assert data.values == Credit(amount=D(printed))
    assert data.rounding == CENT
    assert data.sources == (PART_C,)


@pytest.mark.parametrize("family", ["schedule_k_months_box_74", "schedule_k_months_box_75"])
def test_the_months_are_6_for_a_yes_and_0_for_a_no(family: str) -> None:
    data = SOURCE.get(f"ca-qc/{family}", 2025, AMOUNT_BY_COUNT)

    assert data.values == AmountByCount(((0, D("0")), (1, D("6"))))
    assert data.rounding == CENT
    assert FORM in data.sources


def test_the_pays_spouse_premium_condition_is_a_choice_of_1_and_a_spouse_answer_of_1() -> None:
    data = SOURCE.get("ca-qc/schedule_k_pays_spouse_premium_conditions", 2025, CONDITIONS)

    assert data.values == ConditionList(
        1,
        (
            Condition(
                "Chose to pay the spouse's premium and had a spouse on December 31",
                (
                    ConditionPart((ConditionTest("count", 1, "equal_to", D(1), None),)),
                    ConditionPart((ConditionTest("count", 2, "equal_to", D(1), None),)),
                ),
            ),
        ),
    )
    assert data.sources == (PART_C,)
    assert data.rounding == NO_ROUNDING


@pytest.mark.parametrize(
    ("choice", "spouse", "count"), [(1, 1, 1), (1, 0, 0), (0, 1, 0), (0, 0, 0)]
)
def test_the_count_is_1_only_for_a_choice_to_pay_and_a_spouse(
    choice: int, spouse: int, count: int
) -> None:
    data = SOURCE.get("ca-qc/schedule_k_pays_spouse_premium_conditions", 2025, CONDITIONS)
    capability = CountByConditions(data, (CHOICE, SPOUSE), (), APPLIES)

    result = capability.compute((Artifact(CHOICE, choice), Artifact(SPOUSE, spouse)))

    assert result.outputs == (Artifact(APPLIES, count),)
