"""The header of the Nunavut 2025 manifest: the return's identity, its outputs and take-home block
and its federal imports (Schedule 6 reads the Nunavut figures of 5014-S6). It declares no inputs."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

import tax_engine.jurisdictions.ca_nu

MANIFEST = (
    Path(tax_engine.jurisdictions.ca_nu.__file__).parent / "manifests" / "2025" / "manifest.yaml"
)


def _header() -> dict[str, Any]:
    header = yaml.safe_load(MANIFEST.read_text(encoding="utf-8"))
    assert isinstance(header, dict)
    return header


def test_the_return_identity() -> None:
    header = _header()

    assert header["jurisdiction"] == "CA-NU"
    assert header["version"] == 1
    assert header["valid_from_tax_year"] == 2025
    assert header["title"] == "Return summary"


def test_the_return_exports_line_167_and_the_two_rates_and_has_no_capabilities_of_its_own() -> None:
    header = _header()

    assert header["outputs"] == [
        "ca/refund_or_balance_owing",
        "ca-nu/average_tax_rate",
        "ca-nu/marginal_tax_rate",
    ]
    assert header["capabilities"] == []


def test_the_take_home_block_reads_t1_line_43500_cpp_ei_the_return_rates_and_the_savings() -> None:
    assert _header()["take_home"] == {
        "salary": "ca/employment_income",
        "income_tax": {"form": "ca/t1_tax_and_credits", "kind": "ca/total_payable"},
        "deductions": {
            "cpp_base": {
                "form": "ca/schedule_8",
                "kind": "ca/schedule_8_cpp_base_contributions_on_return",
            },
            "cpp_enhanced": {"form": "ca/schedule_8", "kind": "ca/cpp_part_3_line_12"},
            "cpp2": {"form": "ca/schedule_8", "kind": "ca/cpp_part_3_line_22"},
            "ei": {"form": "ca/t2204", "kind": "ca/t2204_line_16"},
        },
        "average_tax_rate": {"form": "ca-nu/return", "kind": "ca-nu/average_tax_rate"},
        "marginal_tax_rate": {"form": "ca-nu/return", "kind": "ca-nu/marginal_tax_rate"},
        "return_benefits": [
            {"form": "ca/t1_tax_and_credits", "kind": "ca/cwb_line_45300"},
            {
                "form": "ca/federal_worksheet_line_45200",
                "kind": "ca/refundable_medical_expense_supplement",
            },
            {"form": "ca/t1_tax_and_credits", "kind": "ca/provincial_credits_line_47900"},
        ],
        "savings": [
            {"form": "ca/schedule_7", "kind": "ca/rrsp_contributions"},
            {"form": "ca/schedule_15", "kind": "ca/fhsa_contributions_in_2025"},
        ],
    }


def test_the_federal_forms_are_imported_in_order_and_schedule_6_reads_the_nunavut_datasets() -> (
    None
):
    assert _header()["imports"] == [
        "ca/t1_employment_income",
        "ca/t1_taxable_income",
        "ca/t1_deductions_from_net_income",
        "ca/t1_tax_and_credits",
        "ca/t1_refund_or_balance_owing",
        "ca/t1_lines_copied_by_provinces",
        "ca/t1_personal_amounts_copied_by_provinces",
        "ca/schedule_2",
        "ca/schedule_5",
        {
            "form": "ca/schedule_6",
            "datasets": {
                "ca/cwb_base_amount": "ca-nu/cwb_base_amount",
                "ca/cwb_rate": "ca-nu/cwb_rate",
                "ca/cwb_maximum": "ca-nu/cwb_maximum",
                "ca/cwb_reduction_threshold": "ca-nu/cwb_reduction_threshold",
                "ca/cwb_reduction_rate": "ca-nu/cwb_reduction_rate",
                "ca/cwb_maximum_with_eligible_spouse_or_dependant": (
                    "ca-nu/cwb_maximum_with_eligible_spouse_or_dependant"
                ),
                "ca/cwb_reduction_threshold_with_eligible_spouse_or_dependant": (
                    "ca-nu/cwb_reduction_threshold_with_eligible_spouse_or_dependant"
                ),
                "ca/cwb_reduction_rate_with_eligible_spouse_or_dependant": (
                    "ca-nu/cwb_reduction_rate_with_eligible_spouse_or_dependant"
                ),
            },
        },
        "ca/schedule_7",
        "ca/schedule_15",
        "ca/schedule_8",
        "ca/schedule_9",
        "ca/schedule_9_allowable_donations",
        "ca/t2204",
        "ca/federal_worksheet_line_45200",
        "ca/t691",
        "ca/t2222",
        "ca/take_home_average_rate",
        "ca/take_home_marginal_rates",
        "ca/take_home_marginal_rates_northern_residents",
    ]


def test_the_header_declares_no_inputs() -> None:
    assert "inputs" not in _header()


def test_every_manifest_part_file_loads() -> None:
    parts = sorted(MANIFEST.parent.glob("*.yaml"))

    assert MANIFEST in parts
    for part in parts:
        assert isinstance(yaml.safe_load(part.read_text(encoding="utf-8")), dict)
