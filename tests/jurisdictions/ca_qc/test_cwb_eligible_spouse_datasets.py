"""The `ca-qc` Canada workers benefit datasets for an eligible spouse (5005-S6, 2025 edition).

Each holds one printed figure of a line that prints one per family status. The figures are pinned
for 2025 as printed and for 2026 as shipped (provisional: the base amount and the rate carried
forward unchanged; the reduction thresholds the 2025 amount x 1.02 to the nearest dollar, halves
up; the maximums the line 19 rate x (Quebec's work premium reduction threshold for a couple - the
line 17 base amount), to the cent).

CRA 5005-S6 (2025), "Line 17: If you had an eligible spouse or you had both an eligible spouse and
an eligible dependant, enter $3,600. ..."; "Line 19: ... If you had both an eligible spouse and an
eligible dependant, enter 23.9%. ..."; "Line 21: ... If you had an eligible spouse but did not have
an eligible dependant, enter $5,943.38. ... If you had both an eligible spouse and an eligible
dependant, enter $3,808.23."; "Line 24: ... If you had an eligible spouse but did not have an
eligible dependant, enter $21,787.19. ... If you had both an eligible spouse and an eligible
dependant, enter $22,007.75."
"""

from __future__ import annotations

from decimal import ROUND_HALF_UP, Decimal

import pytest

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.credit import CREDIT, Credit
from tax_engine.domain.parameters.rate import RATE, Rate
from tax_engine.domain.parameters.rounding import RoundingMode, RoundTo
from tests.jurisdictions.ca_qc.support import quebec_packages, quebec_parameter_parsers

D = Decimal
SOURCE = YamlParameterSource(quebec_packages().roots(), quebec_parameter_parsers())
CRA_FORM_TEXT = "https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/5005-s6/5005-s6-25e.txt"
QUEBEC_2026_PARAMETERS = (
    "Quebec Ministere des Finances, Parameters of the Personal Income Tax System "
    "for 2026 (Nov 2025), Table 3, "
    "https://cdn-contenu.quebec.ca/cdn-contenu/adm/min/finances/"
    "publications-adm/parametres/AUTEN_IncomeTax2026.pdf"
)
CREDITS = [
    ("cwb_base_amount_with_eligible_spouse", "3600", "3600"),
    ("cwb_maximum_with_eligible_spouse", "5943.38", "6053.04"),
    ("cwb_maximum_with_eligible_spouse_and_dependant", "3808.23", "3878.49"),
    ("cwb_reduction_threshold_with_eligible_spouse", "21787.19", "22223"),
    ("cwb_reduction_threshold_with_eligible_spouse_and_dependant", "22007.75", "22448"),
]


@pytest.mark.parametrize(("family", "printed", "provisional"), CREDITS)
def test_the_credit_figures(family: str, printed: str, provisional: str) -> None:
    for year, amount in ((2025, printed), (2026, provisional)):
        data = SOURCE.get(f"ca-qc/{family}", year, CREDIT)

        assert data.values == Credit(amount=D(amount))
        assert data.rounding == RoundTo(D("0.01"), RoundingMode.HALF_UP)
        expected: tuple[str, ...] = (CRA_FORM_TEXT,)
        if year == 2026 and family.startswith("cwb_maximum"):
            expected = (CRA_FORM_TEXT, QUEBEC_2026_PARAMETERS)
        assert data.sources == expected


@pytest.mark.parametrize(
    ("family", "rate"),
    [
        ("cwb_maximum_with_eligible_spouse", "0.373"),
        ("cwb_maximum_with_eligible_spouse_and_dependant", "0.239"),
    ],
)
def test_the_2026_maximum_is_the_rate_on_the_couple_threshold_less_the_base(
    family: str, rate: str
) -> None:
    derived = D(rate) * (D("19828") - D("3600"))

    assert SOURCE.get(f"ca-qc/{family}", 2026, CREDIT).values == Credit(
        amount=derived.quantize(D("0.01"), rounding=ROUND_HALF_UP)
    )


def test_the_rate_with_an_eligible_spouse_and_dependant_is_23_9_percent() -> None:
    for year in (2025, 2026):
        data = SOURCE.get("ca-qc/cwb_rate_with_eligible_spouse_and_dependant", year, RATE)

        assert data.values == Rate(D("0.239"))
        assert data.rounding == RoundTo(D("0.01"), RoundingMode.HALF_UP)
        assert data.sources == (CRA_FORM_TEXT,)
