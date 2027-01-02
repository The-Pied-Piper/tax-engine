"""The `ca-nl` 2027 datasets: each changed figure pinned once, the unchanged ones equal to 2026,
and every 2027 file marked provisional with a derivation.

The 2027 forms are not published. The figures are the Government of Canada's: T4127 (Jan 2027)
Table 8.1 (brackets), Table 8.2 (basic amount and the index rate 0.033) and the Newfoundland and
Labrador change notice. The other indexed amounts are the 2026 figure times 1.033, rounded to the
nearest dollar, a half going up (NL Income Tax Act, 2000 s.6.1(3)(c)). The age amount and its
income threshold instead index the unrounded prior year amount (s.6.1(2)), chained from s.9(2).
"""

from __future__ import annotations

from decimal import ROUND_HALF_UP, Decimal
from math import prod
from pathlib import Path
from typing import Any

import pytest

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.amount import AMOUNT, Amount
from tax_engine.domain.parameters.amount_by_band import AMOUNT_BY_BAND
from tax_engine.domain.parameters.brackets import BRACKETS
from tax_engine.domain.parameters.credit import CREDIT, Credit
from tax_engine.domain.parameters.kind import ParameterKind
from tax_engine.domain.parameters.rate import RATE, Rate
from tax_engine.domain.parameters.threshold_rate import THRESHOLD_RATE
from tax_engine.domain.registry import Namespace
from tests.jurisdictions.ca_nl.support import (
    newfoundland_packages,
    newfoundland_parameter_parsers,
    newfoundland_units,
)

D = Decimal
SOURCE = YamlParameterSource(
    newfoundland_packages().roots(), newfoundland_parameter_parsers(), newfoundland_units()
)
ROOT = newfoundland_packages().roots()[Namespace("ca-nl")] / "parameters"
T4127 = "https://www.canada.ca/en/revenue-agency/services/forms-publications/payroll/t4127-payroll-deductions-formulas/t4127-jan/t4127-jan-payroll-deductions-formulas-computer-programs.html"
INDEX_RATE = D("1.033")

# (family, 2026 figure): indexed by 1.033 and rounded to the nearest dollar, a half going up.
INDEXED = [
    ("disability_amount_self", "7549", "7798"),
    ("disability_self_base_amount", "7549.00", "7798.00"),
    ("disability_self_care_threshold", "3020.00", "3120.00"),
    ("disability_self_supplement_maximum", "3553.00", "3670.00"),
    ("eligible_dependant_amount_base", "10057.00", "10389.00"),
    ("eligible_dependant_amount_maximum", "9142.00", "9444.00"),
    ("low_income_threshold", "24191", "24989"),
    ("low_income_threshold_with_spouse_or_dependant", "40905", "42255"),
    ("spouse_amount_base", "10057.00", "10389.00"),
    ("spouse_amount_maximum", "9142.00", "9444.00"),
]


@pytest.mark.parametrize(("family", "old", "new"), INDEXED, ids=[i[0] for i in INDEXED])
def test_2027_indexed_amount_is_the_2026_amount_times_1_033_to_the_nearest_dollar(
    family: str, old: str, new: str
) -> None:
    old_value = SOURCE.get(f"ca-nl/{family}", 2026, CREDIT).values
    new_data = SOURCE.get(f"ca-nl/{family}", 2027, CREDIT)

    assert isinstance(old_value, Credit)
    assert old_value.amount == D(old)
    assert new_data.values == Credit(
        amount=D((old_value.amount * INDEX_RATE).quantize(D(1), ROUND_HALF_UP))
    )
    assert new_data.values == Credit(amount=D(new))
    assert new_data.tax_year == 2027
    assert T4127 in new_data.sources


# The yearly index factors, 2021 to 2027 (T4032-NL; T4127 Table 8.2 for 2024 and 2027).
FACTORS = [D(f) for f in ("1.004", "1.028", "1.059", "1.042", "1.023", "1.011", "1.033")]


@pytest.mark.parametrize(
    ("family", "base", "new"),
    [("age_income_threshold", "33226", "40429.00"), ("age_maximum", "6063", "7377.00")],
)
def test_2027_age_figure_indexes_the_unrounded_chain(family: str, base: str, new: str) -> None:
    data = SOURCE.get(f"ca-nl/{family}", 2027, CREDIT)

    assert data.values == Credit(amount=D(new))
    assert D(new) == prod(FACTORS, start=D(base)).quantize(D(1), ROUND_HALF_UP)
    assert T4127 in data.sources


def test_2027_medical_dollar_limit_is_the_2026_amount_indexed() -> None:
    old = SOURCE.get("ca-nl/medical_expense_dollar_limit", 2026, AMOUNT).values
    new = SOURCE.get("ca-nl/medical_expense_dollar_limit", 2027, AMOUNT).values

    assert old == Amount(D("2437"))
    assert new == Amount(D("2517"))
    assert (D("2437") * INDEX_RATE).quantize(D(1), ROUND_HALF_UP) == D("2517")


def test_2027_basic_personal_amount_is_the_printed_15495() -> None:
    data = SOURCE.get("ca-nl/basic_personal_amount", 2027, CREDIT)

    assert data.values == Credit(amount=D("15495"))
    assert D("15000") * INDEX_RATE == D("15495.000")
    assert T4127 in data.sources


def test_2027_brackets_are_the_t4127_table_8_1_thresholds_with_cumulative_tax() -> None:
    low = SOURCE.get("ca-nl/brackets_lines_2_to_8", 2027, BRACKETS).values
    high = SOURCE.get("ca-nl/brackets_lines_9_to_15", 2027, BRACKETS).values

    assert [(b.lower, b.rate, b.tax_at_start) for b in (*low.brackets, *high.brackets)] == [
        (D("0"), D("0.087"), D("0")),
        (D("46152"), D("0.145"), D("4015.22")),
        (D("92303"), D("0.158"), D("10707.12")),
        (D("164792"), D("0.178"), D("22160.38")),
        (D("230710"), D("0.198"), D("33893.79")),
        (D("294734"), D("0.208"), D("46570.54")),
        (D("589469"), D("0.213"), D("107875.42")),
        (D("1178938"), D("0.218"), D("233432.31")),
    ]
    assert low.up_to == high.brackets[0].lower


def test_2027_s2_spouse_limit_is_the_first_bracket_threshold() -> None:
    values = SOURCE.get("ca-nl/s2_spouse_income_limit", 2027, THRESHOLD_RATE).values

    assert (values.threshold, values.rate.value) == (D("46152"), D("0.087"))


# Each carries its 2026 figure unchanged: nothing is published, or the figure is not indexed.
CARRIED: list[tuple[str, ParameterKind[Any]]] = [
    ("age_rate", RATE),
    ("low_income_reduction_basic", CREDIT),
    ("low_income_reduction_spouse", CREDIT),
    ("low_income_reduction_dependant_gate", AMOUNT_BY_BAND),
    ("pension_income_amount_maximum", CREDIT),
    ("political_contribution_tax_credit_maximum", CREDIT),
    ("s2_pension_income_amount_maximum", CREDIT),
    ("venture_capital_credit_lifetime_maximum", CREDIT),
]


@pytest.mark.parametrize(("family", "kind"), CARRIED, ids=[c[0] for c in CARRIED])
def test_2027_equals_2026_where_nothing_is_published(family: str, kind: ParameterKind[Any]) -> None:
    old = SOURCE.get(f"ca-nl/{family}", 2026, kind)
    new = SOURCE.get(f"ca-nl/{family}", 2027, kind)

    assert new.values == old.values
    assert new.rounding == old.rounding


@pytest.mark.parametrize("path", sorted(ROOT.glob("*/2027.yaml")), ids=lambda p: p.parent.name)
def test_2027_file_opens_with_the_provisional_and_derivation_lines(path: Path) -> None:
    lines = path.read_text().splitlines()

    assert lines[0].startswith("# Provisional: ")
    assert lines[1].startswith("# Derivation: ")


def test_every_2026_family_has_a_2027_file() -> None:
    assert sorted(p.parent.name for p in ROOT.glob("*/2027.yaml")) == sorted(
        p.parent.name for p in ROOT.glob("*/2026.yaml")
    )


def test_2027_minimum_tax_rate_is_the_act_quotient_rounded_to_a_tenth_of_a_percent() -> None:
    # Income Tax Act, 2000 s. 2 (f): 8.7 / 14 = 62.14...%, rounded to the nearest one tenth.
    data = SOURCE.get("ca-nl/minimum_tax_rate", 2027, RATE)

    assert data.values == Rate(D("0.621"))
    assert (D("0.087") / D("0.14")).quantize(D("0.001")) == data.values.value
