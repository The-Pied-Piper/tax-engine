"""Shared helpers of the Schedule K Part A line tests (lines 36 to 48).

Schedule K line 36 reads TP-1 line 275 from the TP-1 net income form. The tests run the real parts
of that form and the forms it reads (see `tp1_net_income_support.py`) on the salary, so the figure
is the one the chain gives; only the Schedule K part files under test change from one test module to
the next. Every optional input is left out unless a test gives it.
"""

from __future__ import annotations

from decimal import Decimal
from typing import Any, cast

from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.domain.kinds import AmountKind, CountKind
from tax_engine.domain.worksheet import Worksheet
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tax_engine.registrations import artifact_kinds
from tests.jurisdictions.ca_qc.conftest import TakeHomeService
from tests.jurisdictions.ca_qc.support import T1_BIRTH_YEAR_PARTS, quebec_kinds
from tests.jurisdictions.ca_qc.tp1_net_income_support import (
    HEADER,
    UPSTREAM_PARTS,
)

D = Decimal
FORM_NAME = "ca-qc/tp1_schedule_k"
SPOUSE_ANSWER = "ca/spouse_or_common_law_partner_on_december_31"
PARTNER_NET_INCOME = "ca/spouse_net_income_line_4"
SPOUSE_FLAG = "ca-qc/schedule_k_spouse_on_december_31"
# The part that counts the spouse answer, and the T1 birth year parts that hold the answer.
SPOUSE_PARTS = ("tp1_schedule_k_spouse.yaml", *T1_BIRTH_YEAR_PARTS)
NET_INCOME_PARTS = (
    "tp1_net_income.yaml",
    "tp1_net_income_line_201.yaml",
    "tp1_net_income_line_248.yaml",
    "tp1_net_income_line_254_inputs.yaml",
    "tp1_net_income_line_254.yaml",
    "tp1_net_income_line_214.yaml",
    "tp1_net_income_line_250.yaml",
    "tp1_net_income_line_215.yaml",
    "tp1_net_income_line_256.yaml",
    "tp1_net_income_line_260_input.yaml",
    "tp1_net_income_line_275.yaml",
    "tp1_net_income_line_276_input.yaml",
    "tp1_net_income_line_278_input.yaml",
    "tp1_net_income_line_279.yaml",
    "tp1_net_income_line_298_inputs.yaml",
    "tp1_net_income_line_298.yaml",
    "tp1_net_income_line_299.yaml",
)


def form_part(export: str | tuple[str, ...]) -> str:
    """A test form declaration of Schedule K exporting `export`, one kind or several."""
    exports = (export,) if isinstance(export, str) else export
    lines = "".join(f"    - {kind}\n" for kind in exports)
    return f"form:\n  name: {FORM_NAME}\n  required: true\n  exports:\n{lines}"


def schedule_k_sheet(
    take_home_service: TakeHomeService,
    salary: str,
    export: str | tuple[str, ...],
    parts: tuple[str, ...],
    *given: tuple[AmountKind | CountKind, str],
) -> Worksheet:
    """The Schedule K worksheet for a salary, over the upstream and net income parts and the
    Schedule K `parts`; every optional input is left out unless in `given`."""
    starting: list[Artifact[Any]] = [
        Artifact(EMPLOYMENT_INCOME, D(salary)),
    ]
    for kind, value in given:
        if isinstance(kind, CountKind):
            starting.append(Artifact(kind, int(value)))
        else:
            starting.append(Artifact(kind, D(value)))
    service = take_home_service(
        HEADER, form_part(export), *UPSTREAM_PARTS, *NET_INCOME_PARTS, *parts
    )
    (sheet,) = service.compute(
        TaxCalculationRequest(JurisdictionCode("CA-QC"), 2025, tuple(starting))
    )[FORM_NAME]
    return sheet


def partner(
    spouse: str, net_income: str | None = None
) -> tuple[tuple[AmountKind | CountKind, str], ...]:
    """The spouse answer (1 or 0) and, if given, the partner's net income (Schedule 5 line 4), as
    the `given` of `schedule_k_sheet`."""
    kinds = artifact_kinds()
    answers: list[tuple[AmountKind | CountKind, str]] = [
        (cast(CountKind, kinds.kind(SPOUSE_ANSWER)), spouse)
    ]
    if net_income is not None:
        answers.append((cast(AmountKind, kinds.kind(PARTNER_NET_INCOME)), net_income))
        if spouse == "1":
            answers.append(
                (
                    cast(AmountKind, kinds.kind("ca-qc/spouse_net_income_line_275")),
                    net_income,
                )
            )
    return tuple(answers)


def line_value(sheet: Worksheet, identifier: str) -> str:
    """The figure of the artifact `identifier` on the sheet, as text (a kind a test names by
    its identifier, so a kind that does not exist yet fails the test on the missing kind)."""
    return str(sheet.get(quebec_kinds().kind(identifier)).value)
