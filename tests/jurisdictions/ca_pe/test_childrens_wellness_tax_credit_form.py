"""The children's wellness tax credit column form (CRA 5002-PC page 5): form, input list and claim
parts, from the real parts."""

from __future__ import annotations

from decimal import Decimal

from tests.jurisdictions.ca_pe.childrens_wellness_support import (
    CLAIM,
    COLUMN_FORM,
    FEES_PAID,
    PRINTED_BASIS,
    part,
)

D = Decimal


def test_the_column_form_runs_once_for_each_child_and_exports_the_claim() -> None:
    form = part("childrens_wellness_tax_credit.yaml")["form"]

    assert form["name"] == COLUMN_FORM
    assert form["required"] is True
    assert form["instances"] == COLUMN_FORM
    assert form["min_instances"] == 0
    assert form["exports"] == [CLAIM]
    (field,) = form["fields"]
    assert field["name"] == FEES_PAID
    assert field["unit"] == "ca/cad"
    assert field["required"] is True


def test_the_input_part_is_an_optional_list_of_children_defaulting_to_none() -> None:
    inputs = part("childrens_wellness_tax_credit_inputs.yaml")

    assert list(inputs) == ["form", "inputs"]
    assert inputs["form"] == {"name": COLUMN_FORM}
    (declared,) = inputs["inputs"]
    assert declared["name"] == COLUMN_FORM
    assert declared["required"] is False
    assert declared["default"] == []
    assert declared["basis"] == PRINTED_BASIS
