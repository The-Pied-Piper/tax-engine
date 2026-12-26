"""The solidarity credit's family income: TP-1 line 275, "Net income", plus the partner's.

Source: Revenu Quebec "Calculation of the Credit" (a web page) and Schedule D: the credit for July
2026 to June 2027 is reduced from "line 275 of your return plus, if you had a spouse, line 275 of
your spouse's return". Line 275 is the export of the TP-1 net income form, which another form reads
as a record list, so the first step is `core/record_total` over
`ca-qc/tp1_net_income.tp1_net_income_line_275`. The partner's income is the spouse's line 275
Schedule B owns (`ca-qc/schedule_b.spouse_line_275`, a blank
read as 0). TP-1 line 275 is floored per
person on its own return, so the partner's figure goes through `core/sum_not_below_zero` alone (a
loss adds 0) to its own kind. The partner's income is added only when the filer had a spouse on
December 31 (`ca-qc/solidarity_family_income_spouse`, not line 40): `core/times_count` of the
floored figure by that count gives the claimed figure, and the last step is a plain `core/sum` of
line 275 and the claimed figure, with no floor on the total. The tests run the real net income
lines on the salary: line 275 is 18,635.00 / 67,915.00 / 197,506.00 at a salary of 20,000 / 70,000 /
200,000 (hand-computed from the printed lines, not an official example)."""

from __future__ import annotations

from decimal import Decimal
from typing import Any

import pytest
import yaml

from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.domain.kinds import AmountKind
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tax_engine.jurisdictions.ca_qc.catalog import (
    SOLIDARITY_FAMILY_INCOME,
    SOLIDARITY_SPOUSE_NET_INCOME,
    SOLIDARITY_SPOUSE_NET_INCOME_CLAIMED,
    SOLIDARITY_SPOUSE_NET_INCOME_LINE_275,
)
from tax_engine.registrations import artifact_kinds
from tests.jurisdictions.ca_qc.conftest import QUEBEC_PARTS, TakeHomeService
from tests.jurisdictions.ca_qc.solidarity_maximum_support import (
    AMOUNTS_PART,
    ANSWERS_PART,
    FORM,
    MAXIMUM_PART,
    SPOUSE_ANSWER,
    form_part,
)
from tests.jurisdictions.ca_qc.support import quebec_kinds
from tests.jurisdictions.ca_qc.tp1_net_income_support import (
    HEADER,
    UPSTREAM_PARTS,
)
from tests.kinds import non_negative

D = Decimal
PART = "solidarity_credit_family_income.yaml"
IDENTIFIER = "ca-qc/solidarity_family_income"
NET_INCOME_PARTS = (
    "tp1_net_income.yaml",
    "tp1_net_income_line_201.yaml",
    "tp1_net_income_line_248.yaml",
    "tp1_net_income_line_254_inputs.yaml",
    "tp1_net_income_line_254.yaml",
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
# The maximum part still produces `ca-qc/solidarity_spouse`, which the spouse amounts read.
SOLIDARITY_PARTS = (AMOUNTS_PART, ANSWERS_PART, MAXIMUM_PART, PART)
FORM_PART = form_part(IDENTIFIER, (MAXIMUM_PART, PART))


@pytest.mark.parametrize(
    ("salary", "partner", "had_spouse", "line_40", "expected"),
    [
        ("20000", None, 1, 1, "18635.00"),
        ("70000", "5000.50", 1, 1, "72915.50"),
        ("200000", "-500", 1, 1, "197506.00"),
        ("20000", "-30000", 1, 1, "18635.00"),
        ("70000", "10000", 0, 0, "67915.00"),
        ("70000", "10000", 1, 1, "77915.00"),
        # A spouse who did not live with the filer still counts (Schedule D Part B).
        ("70000", "10000", 1, 0, "77915.00"),
        # Line 40 alone does not add the partner's income.
        ("70000", "10000", 0, 1, "67915.00"),
    ],
)
def test_family_income_is_line_275_plus_the_partner_net_income_when_had_a_spouse_on_december_31(
    take_home_service: TakeHomeService,
    salary: str,
    partner: str | None,
    had_spouse: int,
    line_40: int,
    expected: str,
) -> None:
    service = take_home_service(
        HEADER, FORM_PART, *UPSTREAM_PARTS, *NET_INCOME_PARTS, *SOLIDARITY_PARTS
    )
    starting: list[Artifact[Any]] = [
        Artifact(EMPLOYMENT_INCOME, D(salary)),
        Artifact(quebec_kinds().kind(SPOUSE_ANSWER), line_40),
        Artifact(quebec_kinds().kind("ca/spouse_or_common_law_partner_on_december_31"), had_spouse),
    ]
    if partner is None and had_spouse:
        partner = "0"
    if partner is not None:
        starting.append(Artifact(artifact_kinds().kind("ca/spouse_net_income_line_4"), D(partner)))
        starting.append(
            Artifact(
                artifact_kinds().kind("ca-qc/spouse_net_income_line_275"), max(D(partner), D(0))
            )
        )

    (sheet,) = service.compute(
        TaxCalculationRequest(JurisdictionCode("CA-QC"), 2025, tuple(starting))
    )[FORM]

    assert str(sheet.get(SOLIDARITY_FAMILY_INCOME).value) == expected


def _part() -> dict[str, Any]:
    part = yaml.safe_load((QUEBEC_PARTS / PART).read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    return part


def test_the_part_names_the_form_and_the_steps_total_floor_the_partner_claim_it_and_add() -> None:
    part = _part()

    assert part["form"] == {"name": FORM}
    assert part["capabilities"] == [
        {
            "name": "core/first_record_count",
            "title": "Had a spouse on December 31",
            "consumes": {
                "records": "ca-qc/t1_birth_year.spouse_or_common_law_partner_on_december_31_checked"
            },
            "produces": {"output": "ca-qc/solidarity_family_income_spouse"},
        },
        {
            "name": "core/record_total",
            "unit": "ca/cad",
            "consumes": {"records": "ca-qc/tp1_net_income.tp1_net_income_line_275"},
            "produces": {"output": "ca-qc/solidarity_net_income_line_275"},
        },
        {
            "name": "core/record_total",
            "unit": "ca/cad",
            "consumes": {"records": "ca-qc/schedule_b.spouse_line_275"},
            "blank": {"records": {"ca-qc/spouse_line_275": "0"}},
            "produces": {"output": "ca-qc/solidarity_spouse_net_income"},
        },
        {
            "name": "core/sum_not_below_zero",
            "unit": "ca/cad",
            "params": {"rounding": "ca-qc/cent_rounding"},
            "consumes": {"parts": ["ca-qc/solidarity_spouse_net_income"]},
            "produces": {"output": "ca-qc/solidarity_spouse_net_income_line_275"},
        },
        {
            "name": "core/times_count",
            "unit": "ca/cad",
            "params": {"rounding": "ca-qc/cent_rounding"},
            "consumes": {
                "amount": "ca-qc/solidarity_spouse_net_income_line_275",
                "count": "ca-qc/solidarity_family_income_spouse",
            },
            "produces": {"output": "ca-qc/solidarity_spouse_net_income_claimed"},
        },
        {
            "name": "core/sum",
            "unit": "ca/cad",
            "params": {"rounding": "ca-qc/cent_rounding"},
            "consumes": {
                "parts": [
                    "ca-qc/solidarity_net_income_line_275",
                    "ca-qc/solidarity_spouse_net_income_claimed",
                ]
            },
            "produces": {"output": IDENTIFIER},
        },
    ]


def test_the_output_kind_is_a_registered_non_negative_amount() -> None:
    assert quebec_kinds().kind(IDENTIFIER) is SOLIDARITY_FAMILY_INCOME
    assert isinstance(SOLIDARITY_FAMILY_INCOME, AmountKind)
    assert non_negative(SOLIDARITY_FAMILY_INCOME)


def test_the_partner_net_income_kind_is_a_registered_signed_amount() -> None:
    assert quebec_kinds().kind("ca-qc/solidarity_spouse_net_income") is SOLIDARITY_SPOUSE_NET_INCOME
    assert isinstance(SOLIDARITY_SPOUSE_NET_INCOME, AmountKind)
    assert not non_negative(SOLIDARITY_SPOUSE_NET_INCOME)


def test_the_floored_partner_kind_is_a_registered_non_negative_amount() -> None:
    identifier = "ca-qc/solidarity_spouse_net_income_line_275"
    assert quebec_kinds().kind(identifier) is SOLIDARITY_SPOUSE_NET_INCOME_LINE_275
    assert isinstance(SOLIDARITY_SPOUSE_NET_INCOME_LINE_275, AmountKind)
    assert non_negative(SOLIDARITY_SPOUSE_NET_INCOME_LINE_275)


def test_the_claimed_partner_kind_is_a_registered_non_negative_amount() -> None:
    identifier = "ca-qc/solidarity_spouse_net_income_claimed"
    assert quebec_kinds().kind(identifier) is SOLIDARITY_SPOUSE_NET_INCOME_CLAIMED
    assert isinstance(SOLIDARITY_SPOUSE_NET_INCOME_CLAIMED, AmountKind)
    assert non_negative(SOLIDARITY_SPOUSE_NET_INCOME_CLAIMED)
