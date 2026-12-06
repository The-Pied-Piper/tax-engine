"""A request for the inputs of a jurisdiction's take-home return."""

from __future__ import annotations

from dataclasses import dataclass

from tax_engine.domain.jurisdiction_code import JurisdictionCode


@dataclass(frozen=True, slots=True)
class TakeHomeInputsRequest:
    """The jurisdiction and tax year whose take-home inputs are asked for."""

    jurisdiction: JurisdictionCode
    tax_year: int
