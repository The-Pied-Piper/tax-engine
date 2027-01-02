"""MB479 (2025) lines 15 and 16, the credits for a disabled dependant and a dependent child, are
claimed only by the partner with the higher net income, as on Schedule MB428-A.

Guide 5007-PC, Form MB479, lines 15 and 16: "You can claim this credit for a dependant if you are
entitled to claim the family tax benefit for that dependant on your Schedule MB428-A and no one
else has claimed the family tax benefit for that dependant." At a salary of 10,000 in 2025 the
filer's net income is 9,935.00; one disabled dependant is 62.00 and two children are 52.00.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca_mb
import tax_engine.jurisdictions.ca_mb.catalog as mb
from tax_engine import build_tax_computation
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.jurisdictions.ca.catalog.income import (
    EMPLOYMENT_INCOME,
    RDSP_INCOME_REPAYMENT,
)
from tax_engine.jurisdictions.ca.catalog.other_inputs import (
    SPOUSE_OR_COMMON_LAW_PARTNER_ON_DECEMBER_31,
)
from tax_engine.jurisdictions.ca.catalog.personal_amounts import SPOUSE_NET_INCOME_LINE_4

D = Decimal
MB_PARTS = Path(tax_engine.jurisdictions.ca_mb.__file__).parent / "manifests" / "2025"


def _figure(name: str) -> str:
    return f"ca-mb/mb479_{name}_family_tax_benefit"


def test_the_part_is_the_net_incomes_the_partner_condition_and_the_claim() -> None:
    part = yaml.safe_load(
        (MB_PARTS / "mb479_lines_15_and_16_higher_net_income.yaml").read_text(encoding="utf-8")
    )

    assert part == {
        "form": {"name": "ca-mb/mb479"},
        "capabilities": [
            {
                "name": "core/record_total",
                "title": "Net income from line 23600 of your return",
                "unit": "ca/cad",
                "consumes": {"records": "ca/t1_taxable_income.net_income"},
                "produces": {"output": _figure("net_income")},
            },
            {
                "name": "core/record_total",
                "title": "Spouse or common-law partner's net income from line 23600 of "
                "their return",
                "unit": "ca/cad",
                "consumes": {"records": "ca/schedule_5.spouse_net_income_line_4_if_spouse"},
                "blank": {"records": {"ca/spouse_net_income_line_4_if_spouse": "pass_on"}},
                "produces": {"output": _figure("spouse_net_income")},
            },
            {
                "name": "core/first_record_count",
                "title": "Spouse or common-law partner on December 31",
                "consumes": {
                    "records": "ca/t1_lines_copied_by_provinces."
                    "spouse_or_common_law_partner_on_december_31_checked"
                },
                "produces": {"output": _figure("spouse_or_common_law_partner")},
            },
            {
                "name": "ca/count_by_conditions",
                "title": "Partner's net income needed for the credits for dependants",
                "params": {"conditions": "ca-mb/dependant_credit_partner_figure_needed_conditions"},
                "consumes": {
                    "counts": [
                        _figure("spouse_or_common_law_partner"),
                        "ca-mb/mb479_disabled_dependants_after_bars_line_15",
                        "ca-mb/mb479_dependent_children_after_bars_line_16",
                    ],
                    "amounts": [],
                },
                "produces": {"output": _figure("partner_figure_needed")},
            },
            {
                "name": "core/choose_by_count",
                "title": "Net income to compare with the filer's",
                "unit": "ca/cad",
                "consumes": {
                    "count": _figure("partner_figure_needed"),
                    "when_none": _figure("net_income"),
                    "when_any": _figure("spouse_net_income"),
                },
                "blank": {"when_any": "compute"},
                "produces": {"output": _figure("compared_net_income")},
            },
            {
                "name": "ca/count_by_conditions",
                "title": "Individual with the higher net income may claim the credits for "
                "dependants",
                "params": {"conditions": "ca-mb/family_tax_benefit_higher_net_income_conditions"},
                "consumes": {
                    "counts": [],
                    "amounts": [_figure("compared_net_income"), _figure("net_income")],
                },
                "produces": {"output": _figure("higher_income_claim")},
            },
        ],
    }


@pytest.mark.parametrize(
    ("partner_net_income", "line_15", "line_16"),
    [
        (None, "62.00", "52.00"),  # no partner
        ("9934", "62.00", "52.00"),
        ("9935", "62.00", "52.00"),  # equal net incomes: this return claims
        ("9936", "0.00", "0.00"),
        ("100000", "0.00", "0.00"),
    ],
)
def test_only_the_partner_with_the_higher_net_income_claims(
    partner_net_income: str | None, line_15: str, line_16: str
) -> None:
    given: list[Artifact[Any]] = [
        Artifact(EMPLOYMENT_INCOME, D("10000")),
        Artifact(mb.MB479_DISABLED_DEPENDANTS_NUMBER_LINE_15, 1),
        Artifact(mb.MB479_DEPENDENT_CHILDREN_NUMBER_LINE_16, 2),
    ]
    if partner_net_income is not None:
        given += [
            Artifact(SPOUSE_OR_COMMON_LAW_PARTNER_ON_DECEMBER_31, 1),
            Artifact(SPOUSE_NET_INCOME_LINE_4, D(partner_net_income)),
        ]

    (sheet,) = build_tax_computation().compute(
        TaxCalculationRequest(JurisdictionCode("CA-MB"), 2025, tuple(given))
    )["ca-mb/mb479"]

    assert sheet.get(mb.MB479_DISABLED_DEPENDANTS_CREDIT_LINE_15).value == D(line_15)
    assert sheet.get(mb.MB479_DEPENDENT_CHILDREN_CREDIT_LINE_16).value == D(line_16)


def test_a_net_income_below_zero_is_the_zero_of_line_23600_and_ties_a_partner_at_zero() -> None:
    given: tuple[Artifact[Any], ...] = (
        Artifact(EMPLOYMENT_INCOME, D("1000")),
        Artifact(RDSP_INCOME_REPAYMENT, D("5000")),
        Artifact(mb.MB479_DEPENDENT_CHILDREN_NUMBER_LINE_16, 2),
        Artifact(SPOUSE_OR_COMMON_LAW_PARTNER_ON_DECEMBER_31, 1),
        Artifact(SPOUSE_NET_INCOME_LINE_4, D("0")),
    )

    (sheet,) = build_tax_computation().compute(
        TaxCalculationRequest(JurisdictionCode("CA-MB"), 2025, given)
    )["ca-mb/mb479"]

    assert sheet.get(mb.MB479_DEPENDENT_CHILDREN_CREDIT_LINE_16).value == D("52.00")
