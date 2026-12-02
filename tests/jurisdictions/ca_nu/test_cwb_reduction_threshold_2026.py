"""The 2026 `ca-nu/cwb_reduction_threshold` dataset.

Provisional until the 2026 Nunavut Schedule 6 appears: the figure is the 2025 Schedule 6 (5014-S6,
Nunavut edition) figure carried forward; the dataset header says so and the file carries a
replacement note."""

from __future__ import annotations

from decimal import Decimal

from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.domain.parameters.credit import CREDIT, Credit
from tax_engine.domain.parameters.rounding import RoundingMode, RoundTo
from tax_engine.domain.registry import Namespace
from tests.jurisdictions.ca_nu.support import nunavut_packages, nunavut_parameter_parsers

D = Decimal
# Nunavut is not in `registrations.JURISDICTIONS` yet, so the source is built over its own packages.
SOURCE = YamlParameterSource(nunavut_packages().roots(), nunavut_parameter_parsers())
FAMILY = "ca-nu/cwb_reduction_threshold"
PROVISIONAL_HEADER = (
    "# Provisional: taken from the 2025 form text named in sources (Nunavut Schedule 6, 5014-S6); "
    "to be confirmed against the 2026 form text when CRA publishes it."
)
DERIVATION_HEADER = (
    "# Derivation: carried forward unchanged from the 2025 file; "
    "the 2026 form is not yet published."
)
CRA_FORM_TEXT = "https://www.canada.ca/content/dam/cra-arc/formspubs/pbg/5014-s6/5014-s6-25e.txt"


def test_2026_cwb_reduction_threshold_is_26832() -> None:
    data = SOURCE.get(FAMILY, 2026, CREDIT)

    assert data.values == Credit(amount=D("26832"))


def test_2026_cwb_reduction_threshold_rounds_half_up_to_the_cent() -> None:
    data = SOURCE.get(FAMILY, 2026, CREDIT)

    assert data.rounding == RoundTo(D("0.01"), RoundingMode.HALF_UP)


def test_2026_cwb_reduction_threshold_cites_schedule_6() -> None:
    data = SOURCE.get(FAMILY, 2026, CREDIT)

    assert data.sources == (CRA_FORM_TEXT,)


def _file_text() -> str:
    root = nunavut_packages().roots()[Namespace("ca-nu")]
    return (root / "parameters" / "cwb_reduction_threshold" / "2026.yaml").read_text()


def test_the_2026_file_is_provisional_and_states_its_derivation() -> None:
    lines = _file_text().splitlines()

    assert lines[0] == PROVISIONAL_HEADER
    assert lines[1] == DERIVATION_HEADER


def test_the_2026_file_carries_a_replacement_note_after_the_derivation() -> None:
    assert any("MUST BE REPLACED" in line for line in _file_text().splitlines()[2:])
