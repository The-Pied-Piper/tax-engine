"""Fixtures for the Nunavut tests."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path
from typing import Protocol

import pytest

import tax_engine.jurisdictions.ca
import tax_engine.jurisdictions.ca_nu
from tax_engine.adapters.outbound.yaml_jurisdictions import YamlJurisdictionSource
from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.application.services.tax_computation import TaxComputationService
from tax_engine.domain.registry import Namespace
from tests.federal_forms import FEDERAL_FORMS
from tests.jurisdictions.ca_nu.support import (
    nunavut_capabilities,
    nunavut_kinds,
    nunavut_packages,
    nunavut_parameter_parsers,
    nunavut_units,
)

NUNAVUT_PARTS = Path(tax_engine.jurisdictions.ca_nu.__file__).parent / "manifests" / "2025"


class TakeHomeFolders:
    """The part files of the Nunavut take-home return: Nunavut's own,
    and the federal forms it imports from the `ca` package. `rglob` searches both."""

    def rglob(self, pattern: str) -> Iterator[Path]:
        yield from NUNAVUT_PARTS.rglob(pattern)
        yield from FEDERAL_FORMS.rglob(pattern)


TAKE_HOME = TakeHomeFolders()


class TakeHomeService(Protocol):
    """Builds the engine over a temporary Nunavut manifest made of a test header, a
    form declaration and real part files of the take-home folder."""

    def __call__(self, header: str, form: str, *parts: str) -> TaxComputationService: ...


@pytest.fixture
def take_home_service(tmp_path: Path) -> TakeHomeService:
    """A builder of services over a temporary Nunavut take-home manifest.

    The builder writes `header` and `form` to the temporary folder, copies each named part file
    (for example "nu428_credits_line_9.yaml") from the package's manifest folder, or from the
    federal forms, beside them, and points the Nunavut namespace at that folder. The
    two texts sort ahead of the parts, because the folder is composed in file-name order.
    The service is built over the Nunavut package list of `support.py`, not the
    registered engine.
    """

    def build(header: str, form: str, *parts: str) -> TaxComputationService:
        folder = tmp_path / "manifests" / "2025"
        folder.mkdir(parents=True)
        (folder / "00_header.yaml").write_text(header, encoding="utf-8")
        (folder / "01_form.yaml").write_text(form, encoding="utf-8")
        for number, part in enumerate(dict.fromkeys(parts), start=2):
            found = next(TAKE_HOME.rglob(part))
            (folder / f"{number:02d}_{part}").write_text(
                found.read_text(encoding="utf-8"), encoding="utf-8"
            )
        roots = {**nunavut_packages().roots(), Namespace("ca-nu"): tmp_path}
        return TaxComputationService(
            YamlJurisdictionSource(roots, nunavut_kinds(), nunavut_units()),
            YamlParameterSource(
                nunavut_packages().roots(),
                nunavut_parameter_parsers(),
                nunavut_units(),
            ),
            nunavut_capabilities(),
        )

    return build
