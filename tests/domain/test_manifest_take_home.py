"""A manifest's take-home declaration names forms, kinds and a salary the manifest has."""

from __future__ import annotations

import dataclasses
from typing import Any

import pytest

from tax_engine.domain.errors import InvalidManifestError
from tax_engine.domain.take_home import FigureReference, TakeHomeFigures
from tests.manifest_support import real_manifest

ON = real_manifest("CA-ON")


def _declared() -> TakeHomeFigures:
    declared = ON.take_home
    if declared is None:
        raise AssertionError("Ontario declares no take-home figures")
    return declared


DECLARED = _declared()


def _with(**changes: Any) -> TakeHomeFigures:
    return dataclasses.replace(DECLARED, **changes)


def test_the_ontario_declaration_is_the_figures_tax_service_reads() -> None:
    assert [name for name, _ in DECLARED.figures] == [
        "income_tax",
        "cpp_base",
        "cpp_enhanced",
        "cpp2",
        "ei",
    ]
    assert DECLARED.income_tax == FigureReference("ca/t1_tax_and_credits", "ca/total_payable")


@pytest.mark.parametrize(
    ("changes", "message"),
    [
        ({"income_tax": FigureReference("ca-on/nothing", "ca/total_payable")}, "no form"),
        ({"income_tax": FigureReference("ca/t1_tax_and_credits", "ca/nothing")}, "take_home"),
        ({"salary": "ca/nothing"}, "take_home"),
    ],
)
def test_a_declaration_naming_what_is_missing_is_refused(
    changes: dict[str, object], message: str
) -> None:
    with pytest.raises(InvalidManifestError, match=message):
        dataclasses.replace(ON, take_home=_with(**changes))


def test_a_deduction_named_twice_is_refused() -> None:
    ref = DECLARED.income_tax
    with pytest.raises(InvalidManifestError, match="named twice"):
        _with(deductions=(("ei", ref), ("ei", ref)))
    with pytest.raises(InvalidManifestError, match="named twice"):
        _with(deductions=(("income_tax", ref),))


def test_the_ontario_declaration_lists_its_return_benefits_and_no_other_benefits() -> None:
    assert [reference.kind for reference in DECLARED.return_benefits] == [
        "ca/ei_overpayment_line_45000",
        "ca/cwb_line_45300",
        "ca/provincial_credits_line_47900",
    ]
    assert DECLARED.other_benefits == ()


@pytest.mark.parametrize("key", ["return_benefits", "other_benefits"])
@pytest.mark.parametrize(
    ("reference", "message"),
    [
        (FigureReference("ca-on/nothing", "ca/cwb_line_45300"), "no form"),
        (FigureReference("ca/t1_tax_and_credits", "ca/nothing"), "take_home"),
    ],
)
def test_a_benefit_naming_what_is_missing_is_refused(
    key: str, reference: FigureReference, message: str
) -> None:
    with pytest.raises(InvalidManifestError, match=message):
        dataclasses.replace(ON, take_home=_with(**{key: (reference,)}))


def test_a_manifest_lists_every_input_of_its_forms_once() -> None:
    declared = [d.name for form in ON.forms for d in form.inputs]
    assert [d.name for d in ON.inputs] == list(dict.fromkeys(declared))
    assert "ca/employment_income" in declared
    assert "ca/birth_year" in declared


def test_an_input_is_read_as_listed_for_a_tax_year() -> None:
    mb = real_manifest("CA-MB")
    days = {d.name: d for d in mb.inputs}["ca-mb/mb479_days_at_address_line_24"]
    got = days.read(mb.kinds.kind(days.name), None, 2024)
    assert (got.name, got.title, got.reference, got.answer, got.optional) == (
        "ca-mb/mb479_days_at_address_line_24",
        "Number of days at address",
        "24",
        "amount",
        True,
    )
    assert got.minimum is None
    assert got.maximum == 366


@pytest.mark.parametrize(
    ("name", "want"),
    [
        ("ca/birth_year", "count"),
        ("ca/employment_income", "amount"),
    ],
)
def test_an_input_lists_the_kind_of_value_it_takes(name: str, want: str) -> None:
    declared = {d.name: d for d in ON.inputs}[name]
    assert declared.read(ON.kinds.kind(name), None, 2025).answer == want
