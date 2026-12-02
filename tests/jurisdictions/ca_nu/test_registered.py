"""Nunavut is listed in `tax_engine.registrations.JURISDICTIONS`; the engine starts on it.

The real Nunavut 2025 manifest composes over the registries that `tax_engine.registrations`
builds, not the Nunavut package list of `support.py`; every resolvable year of every listed
jurisdiction is composed by `tests/application/services/test_every_resolvable_year.py`. The sanity
figures are the ones the Form NU428 line 66 tests pin; the full Nunavut return is tested in
`end_to_end/`.
"""

from __future__ import annotations

from decimal import Decimal

import pytest

from tax_engine import build_tax_computation
from tax_engine.adapters.outbound.yaml_jurisdictions import YamlJurisdictionSource
from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.application.services.tax_computation import TaxComputationService
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.domain.kinds import AmountKind
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tax_engine.registrations import (
    JURISDICTIONS,
    artifact_kinds,
    capabilities,
    parameter_parsers,
    units,
)

D = Decimal
NUNAVUT = JurisdictionCode("CA-NU")
LINE_66 = "ca-nu/nu428_nunavut_tax_line_66"


def test_saskatchewan_is_listed() -> None:
    assert NUNAVUT in JURISDICTIONS.jurisdiction_codes()


def test_the_saskatchewan_manifest_composes_over_the_registered_registries() -> None:
    registered_units = units()
    service = TaxComputationService(
        YamlJurisdictionSource(JURISDICTIONS.roots(), artifact_kinds(), registered_units),
        YamlParameterSource(JURISDICTIONS.roots(), parameter_parsers(), registered_units),
        capabilities(),
    )

    assert service.compose(NUNAVUT, 2025) is not None


@pytest.mark.parametrize(
    ("salary", "expected"),
    [("20000", "0.00"), ("70000", "1704.41"), ("200000", "12728.25")],
)
def test_the_started_engine_computes_sk428_line_66(salary: str, expected: str) -> None:
    kinds = artifact_kinds()
    worksheets = build_tax_computation().compute(
        TaxCalculationRequest(NUNAVUT, 2025, (Artifact(EMPLOYMENT_INCOME, D(salary)),))
    )

    (sheet,) = worksheets["ca-nu/nu428"]
    line_66 = kinds.kind(LINE_66)
    assert isinstance(line_66, AmountKind)
    assert sheet.get(line_66).value == D(expected)
