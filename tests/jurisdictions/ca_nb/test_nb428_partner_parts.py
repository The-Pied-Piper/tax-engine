"""The New Brunswick part files for the partner column and the reductions for a partner or an
eligible dependant: line 75, line 78, line 79 and the partner's four inputs (lines 71 and 73,
column 2). Figures are pinned end to end in
`end_to_end/test_return_low_income_reduction_partner.py`; this pins the construction of each part
and the kinds it declares.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca_nb
import tax_engine.jurisdictions.ca_nb.catalog as nb_catalog
from tax_engine.domain.kinds import AmountKind, CountKind
from tests.jurisdictions.ca_nb.support import new_brunswick_kinds
from tests.kinds import non_negative

NB_PARTS = Path(tax_engine.jurisdictions.ca_nb.__file__).parent / "manifests" / "2025"
FORM = {"name": "ca-nb/nb428"}


def _part(name: str) -> dict[str, Any]:
    part = yaml.safe_load((NB_PARTS / name).read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    return part


def test_line_75_adds_line_74_of_both_columns() -> None:
    part = _part("nb428_line_75.yaml")

    assert part["form"] == FORM
    assert part["capabilities"] == [
        {
            "name": "core/sum",
            "title": "Adjusted family income",
            "reference": "75",
            "unit": "ca/cad",
            "params": {"rounding": "ca-nb/cent_rounding"},
            "consumes": {
                "parts": [
                    "ca-nb/nb428_adjusted_family_income_line_74",
                    "ca-nb/nb428_spouse_adjusted_family_income_line_74",
                ]
            },
            "produces": {"output": "ca-nb/nb428_adjusted_family_income_line_75"},
        }
    ]


def test_line_78_is_the_printed_reduction_times_the_partner_answer() -> None:
    part = _part("nb428_line_78.yaml")

    assert part["form"] == FORM
    assert part["capabilities"] == [
        {
            "name": "core/first_record_count",
            "title": "Spouse or common-law partner on December 31",
            "consumes": {
                "records": "ca/t1_lines_copied_by_provinces."
                "spouse_or_common_law_partner_on_december_31_checked"
            },
            "produces": {"output": "ca-nb/nb428_spouse_or_common_law_partner_on_december_31"},
        },
        {
            "name": "core/credit_amount",
            "title": "Printed reduction for a spouse or common-law partner",
            "unit": "ca/cad",
            "params": {"amount": "ca-nb/low_income_reduction_spouse"},
            "produces": {"output": "ca-nb/low_income_reduction_spouse"},
        },
        {
            "name": "core/times_count",
            "title": "Reduction for spouse or common-law partner",
            "reference": "78",
            "unit": "ca/cad",
            "params": {"rounding": "ca-nb/cent_rounding"},
            "consumes": {
                "amount": "ca-nb/low_income_reduction_spouse",
                "count": "ca-nb/nb428_spouse_or_common_law_partner_on_december_31",
            },
            "produces": {"output": "ca-nb/nb428_low_income_reduction_spouse_line_78"},
        },
    ]


def test_line_79_is_the_printed_reduction_where_line_16_is_claimed_and_not_beside_line_78() -> None:
    part = _part("nb428_line_79.yaml")

    assert part["form"] == FORM
    assert part["capabilities"] == [
        {
            "name": "core/amount_by_band",
            "title": "Reduction for an eligible dependant, before the line 78 check",
            "unit": "ca/cad",
            "params": {"table": "ca-nb/low_income_reduction_dependant_gate"},
            "consumes": {"base": "ca-nb/nb428_eligible_dependant_amount_line_16"},
            "blank": {"base": "0"},
            "produces": {
                "output": "ca-nb/nb428_low_income_reduction_dependant_before_check_line_79"
            },
        },
        {
            "name": "core/subtract_not_below_zero",
            "title": "Most the reduction for an eligible dependant may be, less line 78",
            "unit": "ca/cad",
            "params": {"rounding": "ca-nb/cent_rounding"},
            "consumes": {
                "amount": "ca-nb/nb428_low_income_reduction_dependant_before_check_line_79",
                "less": "ca-nb/nb428_low_income_reduction_spouse_line_78",
            },
            "produces": {"output": "ca-nb/nb428_low_income_reduction_dependant_most_line_79"},
        },
        {
            "name": "core/at_most",
            "title": "Reduction for an eligible dependant claimed on line 30400",
            "reference": "79",
            "unit": "ca/cad",
            "consumes": {
                "amount": "ca-nb/nb428_low_income_reduction_dependant_before_check_line_79",
                "bound": "ca-nb/nb428_low_income_reduction_dependant_most_line_79",
            },
            "produces": {"output": "ca-nb/nb428_low_income_reduction_dependant_line_79"},
        },
    ]


@pytest.mark.parametrize(
    ("part_name", "line", "names", "kinds"),
    [
        (
            "nb428_line_71_column_2_inputs.yaml",
            "71",
            (
                "nb428_uccb_repayment_line_21300_column_2",
                "nb428_rdsp_income_repayment_line_23200_column_2",
            ),
            (
                nb_catalog.NB428_UCCB_REPAYMENT_LINE_21300_COLUMN_2,
                nb_catalog.NB428_RDSP_INCOME_REPAYMENT_LINE_23200_COLUMN_2,
            ),
        ),
        (
            "nb428_line_73_column_2_inputs.yaml",
            "73",
            ("nb428_uccb_income_line_11700_column_2", "nb428_rdsp_income_line_12500_column_2"),
            (
                nb_catalog.NB428_UCCB_INCOME_LINE_11700_COLUMN_2,
                nb_catalog.NB428_RDSP_INCOME_LINE_12500_COLUMN_2,
            ),
        ),
    ],
)
def test_the_partner_inputs_are_optional_whole_cent_amounts(
    part_name: str, line: str, names: tuple[str, str], kinds: tuple[AmountKind, AmountKind]
) -> None:
    part = _part(part_name)

    assert list(part) == ["form", "inputs"]
    assert part["form"] == FORM
    assert [(i["name"], i["reference"]) for i in part["inputs"]] == [
        (f"ca-nb/{name}", f"{line} (column 2)") for name in names
    ]
    for declared, kind in zip(part["inputs"], kinds, strict=True):
        assert declared["unit"] == "ca/cad"
        assert declared["required"] is False
        assert declared["default"] is None
        assert declared["whole_cents"] is True
        registered = new_brunswick_kinds().kind(declared["name"])
        assert registered is kind
        assert non_negative(kind)


@pytest.mark.parametrize(
    "identifier",
    [
        "ca-nb/nb428_adjusted_family_income_line_75",
        "ca-nb/nb428_low_income_reduction_spouse_line_78",
        "ca-nb/nb428_low_income_reduction_dependant_line_79",
        "ca-nb/nb428_income_under_limit",
    ],
)
def test_the_new_amount_kinds_are_registered_non_negative(identifier: str) -> None:
    kind = new_brunswick_kinds().kind(identifier)

    assert isinstance(kind, AmountKind)
    assert non_negative(kind)


def test_the_partner_family_income_of_line_72_is_signed_like_the_partner_net_income() -> None:
    kind = new_brunswick_kinds().kind("ca-nb/nb428_spouse_family_income_line_72")

    assert isinstance(kind, AmountKind)
    assert not non_negative(kind)


def test_the_partner_answer_and_the_conditions_count_are_counts() -> None:
    for identifier in (
        "ca-nb/nb428_spouse_or_common_law_partner_on_december_31",
        "ca-nb/nb428_low_income_reduction_family_conditions_count",
    ):
        assert isinstance(new_brunswick_kinds().kind(identifier), CountKind)
