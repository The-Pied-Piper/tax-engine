"""The rules of take-home pay: reading a figure, one unit, and the plain sums."""

from __future__ import annotations

from decimal import Decimal

import pytest

from tax_engine import build_tax_computation
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact, ArtifactKind
from tax_engine.domain.errors import InvalidManifestError
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.domain.take_home import (
    FigureReference,
    FigureValue,
    Totals,
    answer_type,
    rate_unit,
    shared_unit,
)
from tax_engine.domain.unit import Unit
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tests.manifest_support import real_manifest

D = Decimal
CAD = Unit("ca/cad")
PERCENT = Unit("core/percent")


def test_totals_are_plain_sums() -> None:
    got = Totals.of(D("70000"), [("income_tax", D("11497.09")), ("ei", D("1077.48"))])
    assert str(got.salary) == "70000.00"
    assert got == Totals(
        salary=D("70000.00"),
        income_tax=D("11497.09"),
        total_deductions=D("12574.57"),
        total_savings=D("0"),
        take_home=D("57425.43"),
    )


def test_savings_come_off_the_take_home_and_not_off_the_total_deductions() -> None:
    got = Totals.of(
        D("70000"),
        [("income_tax", D("11497.09")), ("ei", D("1077.48"))],
        [D("5000.00"), D("0.00"), D("8000.00")],
    )
    assert got.total_deductions == D("12574.57")
    assert got.income_tax == D("11497.09")
    assert got.total_savings == D("13000.00")
    assert got.take_home == D("44425.43")


def test_totals_with_no_income_tax_figure_have_none() -> None:
    assert Totals.of(D("100"), [("ei", D("1"))]).income_tax == D("0.00")


def test_figures_in_one_unit_share_it() -> None:
    assert shared_unit("x", [FigureValue(D(1), CAD), FigureValue(D(2), CAD)]) == CAD


@pytest.mark.parametrize(
    "values",
    [
        [FigureValue(D(1), CAD), FigureValue(D(2), PERCENT)],
        [FigureValue(D(1), None)],
        [FigureValue(D(1), CAD), FigureValue(D(2), None)],
        [],
    ],
)
def test_figures_that_do_not_share_one_unit_are_refused(values: list[FigureValue]) -> None:
    with pytest.raises(InvalidManifestError, match="CA-ON 2025: the figures do not share one unit"):
        shared_unit("CA-ON 2025", values)


def test_a_rate_without_a_unit_is_refused() -> None:
    assert rate_unit("x", FigureValue(D("0.1"), PERCENT)) == PERCENT
    with pytest.raises(InvalidManifestError, match="the rate has no unit"):
        rate_unit("x", FigureValue(D("0.1"), None))


def test_a_figure_is_read_off_the_one_worksheet_of_its_form() -> None:
    manifest = real_manifest("CA-ON")
    sheets = build_tax_computation().compute(
        TaxCalculationRequest(
            JurisdictionCode("CA-ON"), 2025, (Artifact(EMPLOYMENT_INCOME, D(70000)),)
        )
    )
    declared = manifest.take_home
    assert declared is not None
    got = declared.income_tax.read(sheets, manifest.kinds)
    assert got.amount.quantize(D("0.01")) == D("11497.09")
    assert got.unit == CAD
    with pytest.raises(InvalidManifestError, match="not one"):
        FigureReference("ca/t1_tax_and_credits", "ca/total_payable").read(
            {"ca/t1_tax_and_credits": ()}, manifest.kinds
        )


def test_a_benefit_is_read_with_its_title_line_and_unit() -> None:
    manifest = real_manifest("CA-ON")
    sheets = build_tax_computation().compute(
        TaxCalculationRequest(
            JurisdictionCode("CA-ON"), 2025, (Artifact(EMPLOYMENT_INCOME, D(20000)),)
        )
    )
    got = FigureReference("ca/t1_tax_and_credits", "ca/cwb_line_45300").read_benefit(
        sheets, manifest.kinds
    )
    assert got.title == "Canada workers benefit (CWB)"
    assert got.reference == "45300"
    assert got.amount == D("1633.00")
    assert got.unit == CAD


def test_a_benefit_line_left_blank_is_listed_as_zero() -> None:
    manifest = real_manifest("CA-ON")
    sheets = build_tax_computation().compute(
        TaxCalculationRequest(
            JurisdictionCode("CA-ON"), 2025, (Artifact(EMPLOYMENT_INCOME, D(20000)),)
        )
    )
    got = FigureReference("ca/t1_tax_and_credits", "ca/provincial_credits_line_47900").read_benefit(
        sheets, manifest.kinds
    )
    assert str(got.amount) == "0.00"
    assert got.unit == CAD


def test_a_benefit_the_form_gives_no_title_is_refused() -> None:
    manifest = real_manifest("CA-ON")
    sheets = build_tax_computation().compute(
        TaxCalculationRequest(
            JurisdictionCode("CA-ON"), 2025, (Artifact(EMPLOYMENT_INCOME, D(20000)),)
        )
    )
    with pytest.raises(InvalidManifestError, match="has no title"):
        FigureReference("ca-on/return", "ca-on/average_tax_rate").read_benefit(
            sheets, manifest.kinds
        )


def test_an_input_is_read_as_listed() -> None:
    mb = real_manifest("CA-MB")
    days = {d.name: d for d in mb.inputs}["ca-mb/mb479_days_at_address_line_24"]
    got = days.read(mb.kinds, mb.units_by_name)
    assert (got.name, got.title, got.reference, got.answer, got.unit, got.optional) == (
        "ca-mb/mb479_days_at_address_line_24",
        "Number of days at address",
        "24",
        "amount",
        None,
        True,
    )


@pytest.mark.parametrize(
    ("name", "want"),
    [
        ("ca/birth_year", "count"),
        ("ca/employment_income", "amount"),
    ],
)
def test_an_input_lists_the_kind_of_value_it_takes(name: str, want: str) -> None:
    manifest = real_manifest("CA-ON")
    declared = {d.name: d for d in manifest.inputs}[name]
    assert declared.read(manifest.kinds, manifest.units_by_name).answer == want


def test_a_kind_an_input_cannot_take_is_refused() -> None:
    with pytest.raises(InvalidManifestError, match="not a kind an input can take"):
        answer_type(ArtifactKind("ex/odd", str))
