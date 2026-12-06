"""A manifest's take-home declaration names forms, kinds and a salary the manifest has."""

from __future__ import annotations

import dataclasses
from typing import Any

import pytest

from tax_engine.domain.errors import InvalidManifestError
from tax_engine.domain.take_home import (
    Bound,
    FigureReference,
    TakeHomeFigures,
    TakeHomeInputReference,
)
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


def test_the_ontario_declaration_lists_the_birth_year_with_its_range() -> None:
    (birth_year,) = DECLARED.inputs
    assert birth_year.kind == "ca/birth_year"
    assert birth_year.minimum is not None and birth_year.maximum is not None
    assert birth_year.minimum.at(2025) == 1900
    assert birth_year.maximum.at(2025) == 2025


def test_a_dollar_input_declares_a_minimum_and_no_maximum() -> None:
    declared = real_manifest("CA-MB").take_home
    assert declared is not None
    rent = {i.kind: i for i in declared.inputs}["ca-mb/mb479_rent_paid_line_30"]
    assert rent.minimum is not None
    assert rent.minimum.at(2025) == 0
    assert rent.maximum is None


@pytest.mark.parametrize(
    ("kind", "message"),
    [
        ("ca/nothing", "take_home"),
        ("ca/total_payable", "not an input"),
    ],
)
def test_an_input_naming_an_unknown_or_a_non_input_kind_is_refused(kind: str, message: str) -> None:
    with pytest.raises(InvalidManifestError, match=message):
        dataclasses.replace(ON, take_home=_with(inputs=(TakeHomeInputReference(kind, None, None),)))


def test_an_input_named_twice_is_refused() -> None:
    entry = TakeHomeInputReference("ca/birth_year", Bound.of("1900"), Bound.of("tax_year"))
    with pytest.raises(InvalidManifestError, match="named twice"):
        _with(inputs=(entry, entry))


def test_a_required_input_listed_as_an_optional_answer_is_refused() -> None:
    salary = TakeHomeInputReference(DECLARED.salary, None, None)
    with pytest.raises(InvalidManifestError, match="must be optional"):
        dataclasses.replace(ON, take_home=_with(inputs=(salary,)))
