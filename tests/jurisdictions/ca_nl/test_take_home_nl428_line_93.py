"""NL428 (2025) line 93 and the partner's column 2 of lines 88 to 92: the parts and their kinds.

Form text (Form NL428, CRA 5001-C, 5001-c-25e.txt): "Line 93: Add the amounts from line 92 of
columns 1 and 2. Enter this amount on line 99. Adjusted family income"; lines 88 to 92 each print
"Column 1 You" and "Column 2 Your spouse or common-law partner". The figures are in
`end_to_end/test_return_nl428_adjusted_family_income.py`.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca_nl
import tax_engine.jurisdictions.ca_nl.catalog as nl_catalog
from tax_engine.domain.kinds import AmountKind
from tests.jurisdictions.ca_nl.support import newfoundland_kinds
from tests.kinds import non_negative

NL_PARTS = Path(tax_engine.jurisdictions.ca_nl.__file__).parent / "manifests" / "2025"
LINE_92 = "ca-nl/nl428_family_income_less_uccb_rdsp_line_92"
LINE_92_C2 = "ca-nl/nl428_spouse_family_income_less_uccb_rdsp_line_92"
LINE_93 = "ca-nl/nl428_adjusted_family_income_line_93"


def _part(name: str) -> Any:
    return yaml.safe_load((NL_PARTS / name).read_text(encoding="utf-8"))


def test_line_93_is_one_titled_sum_of_line_92_of_both_columns() -> None:
    assert _part("nl428_line_93.yaml") == {
        "form": {"name": "ca-nl/nl428"},
        "capabilities": [
            {
                "name": "core/sum",
                "title": "Adjusted family income",
                "reference": "93",
                "unit": "ca/cad",
                "params": {"rounding": "ca-nl/cent_rounding"},
                "consumes": {"parts": [LINE_92, LINE_92_C2]},
                "produces": {"output": LINE_93},
            }
        ],
    }


def test_line_101_reads_line_93() -> None:
    (step,) = _part("nl428_line_101.yaml")["capabilities"]

    assert step["consumes"]["amount"] == LINE_93


@pytest.mark.parametrize(
    ("part", "names"),
    [
        (
            "nl428_line_89_column_2_inputs.yaml",
            [
                "ca-nl/nl428_uccb_repayment_line_21300_column_2",
                "ca-nl/nl428_rdsp_income_repayment_line_23200_column_2",
            ],
        ),
        (
            "nl428_line_91_column_2_inputs.yaml",
            [
                "ca-nl/nl428_uccb_income_line_11700_column_2",
                "ca-nl/nl428_rdsp_income_line_12500_column_2",
            ],
        ),
    ],
)
def test_the_partner_inputs_are_optional_whole_cent_amounts_with_no_default(
    part: str, names: list[str]
) -> None:
    parsed = _part(part)

    assert list(parsed) == ["form", "inputs"]
    assert parsed["form"] == {"name": "ca-nl/nl428"}
    assert [entry["name"] for entry in parsed["inputs"]] == names
    for entry in parsed["inputs"]:
        assert entry["required"] is False
        assert entry["default"] is None
        assert entry["whole_cents"] is True
        assert entry["unit"] == "ca/cad"


@pytest.mark.parametrize(
    ("identifier", "constant", "signed"),
    [
        (
            "ca-nl/nl428_spouse_net_income_line_88",
            nl_catalog.NL428_SPOUSE_NET_INCOME_LINE_88,
            True,
        ),
        (
            "ca-nl/nl428_uccb_repayment_line_21300_column_2",
            nl_catalog.NL428_UCCB_REPAYMENT_LINE_21300_COLUMN_2,
            False,
        ),
        (
            "ca-nl/nl428_rdsp_income_repayment_line_23200_column_2",
            nl_catalog.NL428_RDSP_INCOME_REPAYMENT_LINE_23200_COLUMN_2,
            False,
        ),
        (
            "ca-nl/nl428_spouse_uccb_rdsp_repayments_line_89",
            nl_catalog.NL428_SPOUSE_UCCB_RDSP_REPAYMENTS_LINE_89,
            False,
        ),
        (
            "ca-nl/nl428_spouse_family_income_line_90",
            nl_catalog.NL428_SPOUSE_FAMILY_INCOME_LINE_90,
            True,
        ),
        (
            "ca-nl/nl428_uccb_income_line_11700_column_2",
            nl_catalog.NL428_UCCB_INCOME_LINE_11700_COLUMN_2,
            False,
        ),
        (
            "ca-nl/nl428_rdsp_income_line_12500_column_2",
            nl_catalog.NL428_RDSP_INCOME_LINE_12500_COLUMN_2,
            False,
        ),
        (
            "ca-nl/nl428_spouse_uccb_rdsp_income_line_91",
            nl_catalog.NL428_SPOUSE_UCCB_RDSP_INCOME_LINE_91,
            False,
        ),
        (LINE_92_C2, nl_catalog.NL428_SPOUSE_FAMILY_INCOME_LESS_UCCB_RDSP_LINE_92, False),
        (LINE_93, nl_catalog.NL428_ADJUSTED_FAMILY_INCOME_LINE_93, False),
    ],
)
def test_the_kinds_are_the_registered_amount_kinds(
    identifier: str, constant: AmountKind, signed: bool
) -> None:
    kind = newfoundland_kinds().kind(identifier)

    assert kind is constant
    assert isinstance(kind, AmountKind)
    assert non_negative(kind) is not signed
