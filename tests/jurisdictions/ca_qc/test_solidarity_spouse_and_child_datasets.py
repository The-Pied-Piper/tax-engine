"""The `ca-qc` solidarity tax credit datasets for a partner and children, 2025 as printed and 2026
as shipped (provisional, carried forward unchanged).

Quebec Ministry of Finance, Dépenses fiscales 2025, fiche 110201, Table C.9, column "Juillet 2026
à juin 2027": "Composantes relatives à la TVQ: montant pour conjoint 363"; "Composantes relatives
au logement, montant de base pour frais de logement, pour un couple 906"; "supplément pour enfant:
enfant ne faisant pas l'objet d'une garde partagée 158; enfant faisant l'objet d'une garde
partagée 79". The fiche is a web page, so the figures are a listed check until a printed source is
found. Each amount is printed, so the dataset holds it as printed, claimed whole: the `credit`
kind. The 2026 files carry the 2025 figures forward (see `test_every_family_has_2026.py` for the
header lines).
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.credit import CREDIT, Credit
from tax_engine.domain.parameters.rounding import RoundingMode, RoundTo
from tests.jurisdictions.ca_qc.support import quebec_packages, quebec_parameter_parsers

D = Decimal
SOURCE = YamlParameterSource(quebec_packages().roots(), quebec_parameter_parsers())
SOURCE_PAGE = (
    "https://www.revenuquebec.ca/en/citizens/tax-credits/solidarity-tax-credit/"
    "calculation-of-the-credit/"
)
FIGURES = [
    ("solidarity_qst_spouse_amount", "363"),
    ("solidarity_housing_couple_amount", "906"),
    ("solidarity_housing_child_amount", "158"),
    ("solidarity_housing_shared_custody_child_amount", "79"),
]


@pytest.mark.parametrize(("family", "printed"), FIGURES)
def test_the_credit_figures(family: str, printed: str) -> None:
    for year in (2025, 2026):
        data = SOURCE.get(f"ca-qc/{family}", year, CREDIT)

        assert data.values == Credit(amount=D(printed))
        assert data.rounding == RoundTo(D("0.01"), RoundingMode.HALF_UP)
        assert data.sources == (SOURCE_PAGE,)
