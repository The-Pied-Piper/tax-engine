"""The `ca-pe/reduction_for_eligible_dependant` credit and the
`ca-pe/reduction_for_eligible_dependant_claim_conditions` dataset, Form PE428 line 79
(5002-c-25e.txt): "Claim $350", and the guide (5002-PC): "Claim $350 if you claimed an amount for
an eligible dependant on line 58160 of your Form PE428 and you did not claim an amount on line 77."

The credit is the printed 350, rounded half-up to the cent. The condition has two parts, line 16
above 0 and the partner answer equal to 0; the count is 1 when it applies, else 0, and nothing is
rounded. 2026 carries the 2025 figures forward.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

import tax_engine.registrations
from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.kinds import AmountKind, CountKind
from tax_engine.domain.parameters.conditions import CONDITIONS
from tax_engine.domain.parameters.credit import CREDIT, Credit
from tax_engine.domain.parameters.rounding import NO_ROUNDING, RoundingMode, RoundTo
from tax_engine.jurisdictions.ca.capabilities.count_by_conditions import CountByConditions

D = Decimal
SOURCE = YamlParameterSource(
    tax_engine.registrations.JURISDICTIONS.roots(), tax_engine.registrations.parameter_parsers()
)
FORM = "https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/5002-c/5002-c-25e.txt"
GUIDE = "https://www.canada.ca/content/dam/cra-arc/formspubs/pub/5002-pc/5002-pc-25e.txt"
CREDIT_FAMILY = "ca-pe/reduction_for_eligible_dependant"
CONDITIONS_FAMILY = "ca-pe/reduction_for_eligible_dependant_claim_conditions"

# Made up for this test and not registered: the partner answer, line 16 and the count.
PARTNER = CountKind("ex/partner")
LINE_16 = AmountKind("ex/line_16")
CLAIMED = CountKind("ex/claimed")


@pytest.mark.parametrize("year", [2025, 2026])
def test_the_credit_is_350_rounded_half_up(year: int) -> None:
    data = SOURCE.get(CREDIT_FAMILY, year, CREDIT)

    assert data.values == Credit(amount=D("350"))
    assert data.rounding == RoundTo(D("0.01"), RoundingMode.HALF_UP)
    assert data.sources == (FORM,)


@pytest.mark.parametrize("year", [2025, 2026])
@pytest.mark.parametrize(
    ("partner", "line_16", "claimed"),
    [(0, "8687", 1), (0, "0", 0), (1, "8687", 0), (1, "0", 0)],
)
def test_the_dependant_is_claimed_only_with_line_16_and_no_partner(
    year: int, partner: int, line_16: str, claimed: int
) -> None:
    data = SOURCE.get(CONDITIONS_FAMILY, year, CONDITIONS)
    capability = CountByConditions(data, (PARTNER,), (LINE_16,), CLAIMED)

    result = capability.compute((Artifact(PARTNER, partner), Artifact(LINE_16, D(line_16))))

    assert result.outputs == (Artifact(CLAIMED, claimed),)
    assert data.rounding == NO_ROUNDING
    assert data.sources == (GUIDE,)
