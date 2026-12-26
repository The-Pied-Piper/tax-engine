"""Fixtures for the Northwest Territories tests."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path
from typing import Protocol

import pytest

import tax_engine.jurisdictions.ca
import tax_engine.jurisdictions.ca_nt
from tax_engine.adapters.outbound.yaml_jurisdictions import YamlJurisdictionSource
from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.application.services.tax_computation import TaxComputationService
from tax_engine.domain.registry import Namespace
from tests.federal_forms import FEDERAL_FORMS
from tests.jurisdictions.ca_nt.credits_support import NT428_S2_FORM
from tests.jurisdictions.ca_nt.support import (
    northwest_territories_capabilities,
    northwest_territories_kinds,
    northwest_territories_packages,
    northwest_territories_parameter_parsers,
    northwest_territories_units,
)

NT_PARTS = Path(tax_engine.jurisdictions.ca_nt.__file__).parent / "manifests" / "2025"


class TakeHomeFolders:
    """The part files of the Northwest Territories take-home return: Northwest Territories's own,
    and the federal forms it imports from the `ca` package. `rglob` searches both."""

    def rglob(self, pattern: str) -> Iterator[Path]:
        yield from NT_PARTS.rglob(pattern)
        yield from FEDERAL_FORMS.rglob(pattern)


TAKE_HOME = TakeHomeFolders()


class TakeHomeService(Protocol):
    """Builds the engine over a temporary Northwest Territories manifest made of a test header, a
    form declaration and real part files of the take-home folder."""

    def __call__(self, header: str, form: str, *parts: str) -> TaxComputationService: ...


@pytest.fixture
def take_home_service(tmp_path: Path) -> TakeHomeService:
    """A builder of services over a temporary Northwest Territories take-home manifest.

    The builder writes `header` and `form` to the temporary folder, copies each named part file
    (for example "nt428_credits_line_9.yaml") from the package's manifest folder, or from the
    federal forms, beside them, and points the Northwest Territories namespace at that folder. The
    two texts sort ahead of the parts, because the folder is composed in file-name order.
    The service is built over the Northwest Territories package list of `support.py`, not the
    registered engine.
    """

    def build(header: str, form: str, *parts: str) -> TaxComputationService:
        folder = tmp_path / "manifests" / "2025"
        folder.mkdir(parents=True)
        (folder / "00_header.yaml").write_text(header, encoding="utf-8")
        (folder / "01_form.yaml").write_text(form, encoding="utf-8")
        if "nt428_credits_line_35.yaml" in parts:
            (folder / "01_s2_form.yaml").write_text(NT428_S2_FORM, encoding="utf-8")
        for number, part in enumerate(dict.fromkeys(parts), start=2):
            found = next(TAKE_HOME.rglob(part))
            (folder / f"{number:02d}_{part}").write_text(
                found.read_text(encoding="utf-8"), encoding="utf-8"
            )
        roots = {**northwest_territories_packages().roots(), Namespace("ca-nt"): tmp_path}
        return TaxComputationService(
            YamlJurisdictionSource(
                roots, northwest_territories_kinds(), northwest_territories_units()
            ),
            YamlParameterSource(
                northwest_territories_packages().roots(),
                northwest_territories_parameter_parsers(),
                northwest_territories_units(),
            ),
            northwest_territories_capabilities(),
        )

    return build
