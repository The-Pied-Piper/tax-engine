"""The children's wellness tax credit claim step (CRA 5002-PC page 5, "up to $1,000 per child"): the
real part, and each child's claim from the real parts."""

from __future__ import annotations

from decimal import Decimal

from tests.jurisdictions.ca_pe.childrens_wellness_support import (
    CLAIM,
    COLUMN_FORM,
    FEES_PAID,
    MAXIMUM,
    amount,
    part,
    sheets,
)

D = Decimal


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
