"""The header of the Alberta 2025 manifest: the return's identity, its output and its federal
imports (Schedule 6 reads the Alberta Canada workers benefit datasets, 5009-S6). It declares no
inputs itself; the salary input is declared by the federal T1 employment income form."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

import tax_engine.jurisdictions.ca_ab

MANIFEST = (
    Path(tax_engine.jurisdictions.ca_ab.__file__).parent / "manifests" / "2025" / "manifest.yaml"
)


def _header() -> dict[str, Any]:
    header = yaml.safe_load(MANIFEST.read_text(encoding="utf-8"))
    assert isinstance(header, dict)
    return header


def test_the_return_identity() -> None:
    header = _header()

    assert header["jurisdiction"] == "CA-AB"
    assert header["version"] == 1
    assert header["valid_from_tax_year"] == 2025
    assert header["title"] == "Return summary"


def test_the_return_exports_the_refund_and_the_average_and_marginal_rates_and_no_capabilities() -> (
    None
):
    header = _header()

    assert header["outputs"] == [
        "ca/refund_or_balance_owing",
        "ca-ab/average_tax_rate",
        "ca-ab/marginal_tax_rate",
    ]
    assert header["capabilities"] == []


def test_the_federal_forms_are_imported_in_order_and_schedule_6_reads_the_alberta_datasets() -> (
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
                "ca/cwb_base_amount": "ca-ab/cwb_base_amount",
                "ca/cwb_rate": "ca-ab/cwb_rate",
                "ca/cwb_maximum": "ca-ab/cwb_maximum",
                "ca/cwb_reduction_threshold": "ca-ab/cwb_reduction_threshold",
                "ca/cwb_maximum_with_eligible_spouse_or_dependant": (
                    "ca-ab/cwb_maximum_with_eligible_spouse_or_dependant"
                ),
                "ca/cwb_reduction_threshold_with_eligible_spouse_or_dependant": (
                    "ca-ab/cwb_reduction_threshold_with_eligible_spouse_or_dependant"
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
        "ca/take_home_average_rate",
        "ca/t691",
        "ca/take_home_marginal_rates",
    ]


def test_the_header_declares_no_inputs() -> None:
    assert "inputs" not in _header()
