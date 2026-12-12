"""The `ca-qc` work premium datasets of a filer with a spouse (Schedule P, TP-1.D.P-V, 2025-12).

Each holds one figure Part E, section 1 "Individual with a spouse on December 31, 2025", column 1
"Work premium", prints beside the section 2 figure: line 66 (19,534), line 70 (3,600), line 74 (25%
with a designated child) and line 80 (19,534). The figures are pinned for 2025 as printed and for
2026 as shipped (provisional): the two thresholds are the couple reduction threshold of the Quebec
Finance parameters for 2026 (19,828, Table 3), the exempt amount is unchanged (3,600, section 3) and
the rate is carried forward.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path

import pytest

import tax_engine.jurisdictions.ca_qc as ca_qc_package
from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.credit import CREDIT, Credit
from tax_engine.domain.parameters.rate import RATE, Rate
from tax_engine.domain.parameters.rounding import RoundingMode, RoundTo
from tests.jurisdictions.ca_qc.support import quebec_packages, quebec_parameter_parsers

D = Decimal
SOURCE = YamlParameterSource(quebec_packages().roots(), quebec_parameter_parsers())
FORM = "Revenu Quebec TP-1.D-V (2025-12), Schedule P (TP-1.D.P-V), Part E"
FINANCE = (
    "Quebec Ministere des Finances, Parameters of the Personal Income Tax System for 2026 "
    "(Nov 2025), {where}, "
    "https://cdn-contenu.quebec.ca/cdn-contenu/adm/min/finances/publications-adm/parametres/AUTEN_IncomeTax2026.pdf"
)
CREDITS = [
    ("work_premium_income_ceiling_with_spouse", "19534", "19828", "Table 3"),
    ("work_premium_exempt_amount_with_spouse", "3600", "3600", "section 3"),
    ("work_premium_reduction_threshold_with_spouse", "19534", "19828", "Table 3"),
]
PARAMETERS = Path(ca_qc_package.__file__).parent / "parameters"


@pytest.mark.parametrize(("family", "printed", "provisional", "where"), CREDITS)
def test_the_credit_figures(family: str, printed: str, provisional: str, where: str) -> None:
    for year, amount, sources in (
        (2025, printed, (FORM,)),
        (2026, provisional, (FORM, FINANCE.format(where=where))),
    ):
        data = SOURCE.get(f"ca-qc/{family}", year, CREDIT)

        assert data.values == Credit(amount=D(amount))
        assert data.rounding == RoundTo(D("0.01"), RoundingMode.HALF_UP)
        assert data.sources == sources


def test_the_rate_with_a_designated_child_is_25_percent() -> None:
    for year in (2025, 2026):
        data = SOURCE.get("ca-qc/work_premium_rate_designated_child_with_spouse", year, RATE)

        assert data.values == Rate(D("0.25"))
        assert data.rounding == RoundTo(D("0.01"), RoundingMode.HALF_UP)
        assert data.sources == (FORM,)


@pytest.mark.parametrize("family", [family for family, *_ in CREDITS])
def test_each_2026_credit_file_is_provisional_and_states_its_derivation(family: str) -> None:
    lines = (PARAMETERS / family / "2026.yaml").read_text().splitlines()

    assert lines[0].startswith(
        "# Provisional: taken from Quebec Finance, Parameters of the Personal"
    )
    assert lines[1].startswith("# Derivation: figure as printed")
