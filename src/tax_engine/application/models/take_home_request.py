"""A request for the take-home pay of a salary."""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass, field
from decimal import Decimal
from types import MappingProxyType

from tax_engine.domain.jurisdiction_code import JurisdictionCode


@dataclass(frozen=True, slots=True)
class TakeHomeRequest:
    """The jurisdiction, tax year and salary to answer for; rates and trace only when asked.

    `inputs` are the answers beside the salary, each the name of an optional input of the
    jurisdiction's forms and its value; none is exactly a salary-only request. A name that is not
    an input of the return, or a value of another type than the input's, is refused by the engine.
    """

    jurisdiction: JurisdictionCode
    tax_year: int
    salary: Decimal
    include_rates: bool = False
    include_trace: bool = False
    inputs: Mapping[str, int | Decimal] = field(default_factory=dict)

    def __post_init__(self) -> None:
        object.__setattr__(self, "inputs", MappingProxyType(dict(self.inputs)))

    def __hash__(self) -> int:
        """Hash by value, like the frozen dataclass it is; the read-only mapping is unhashable."""
        return hash(
            (
                self.jurisdiction,
                self.tax_year,
                self.salary,
                self.include_rates,
                self.include_trace,
                tuple(sorted(self.inputs.items())),
            )
        )
