"""The children's wellness tax credit column form (CRA 5002-PC page 5): form, input list and claim
parts, from the real parts."""

from __future__ import annotations

from decimal import Decimal

from tests.jurisdictions.ca_pe.childrens_wellness_support import (
    CLAIM,
    COLUMN_FORM,
    FEES_PAID,
    MAXIMUM,
    PRINTED_BASIS,
    amount,
    part,
    sheets,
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


def test_the_claim_is_the_fees_capped_at_the_dataset_maximum() -> None:
    assert part("childrens_wellness_tax_credit_claim.yaml") == {
        "form": {"name": COLUMN_FORM},
        "capabilities": [
            {
                "name": "core/capped_amount",
                "unit": "ca/cad",
                "params": {"cap": MAXIMUM},
                "consumes": {"base": FEES_PAID},
                "produces": {"output": CLAIM},
            }
        ],
    }


def test_each_child_claims_the_lesser_of_the_fees_and_the_maximum() -> None:
    columns = sheets("1500.00", "400.00", "1000.00")[COLUMN_FORM]

    assert [amount(sheet, CLAIM) for sheet in columns] == [D("1000.00"), D("400.00"), D("1000.00")]
