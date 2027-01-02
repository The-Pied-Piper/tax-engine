"""The MB479 (2025) line 14 to 16 part files: each part's shape.

Form text (Form MB479, CRA 5007-TC, 5007-tc-25e.txt): line 14 "Number of disability claims ...
multiplied by $113 =", line 15 "Number of disabled dependants ... multiplied by $62 =" and line 16
"Number of dependent children ... multiplied by $26 =". See
`end_to_end/test_mb479_credits_14_to_16.py` for the figures through the engine. Each line is an
optional count input (box A), the printed amount (a dataset figure) and one product step (box B).
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca_mb
import tax_engine.jurisdictions.ca_mb.catalog as mb_catalog
from tax_engine.domain.artifact import ArtifactKind
from tax_engine.domain.kinds import AmountKind, CountKind
from tests.jurisdictions.ca_mb.support import manitoba_kinds
from tests.kinds import non_negative

MB_PARTS = Path(tax_engine.jurisdictions.ca_mb.__file__).parent / "manifests" / "2025"
FORM = {"name": "ca-mb/mb479"}
LINES = {
    "14": ("disability_claims_number", "disability_credit_amount_line_14", "disability_credit"),
    "15": (
        "disabled_dependants_number",
        "disabled_dependants_credit_amount_line_15",
        "disabled_dependants_credit",
    ),
    "16": (
        "dependent_children_number",
        "dependent_children_credit_amount_line_16",
        "dependent_children_credit",
    ),
}


def _load(name: str) -> dict[str, Any]:
    part = yaml.safe_load((MB_PARTS / name).read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    return part


PLAIN_TITLES = {
    "14": ("Number of disability claims", "disability_claims"),
    "15": ("Number of disabled dependants", "disabled_dependants"),
    "16": ("Number of dependent children", "dependent_children"),
}


@pytest.mark.parametrize("line", LINES)
def test_the_product_reads_box_a_less_the_dependants_the_guide_bars(line: str) -> None:
    number, amount, out = LINES[line]
    title, stem = PLAIN_TITLES[line]
    after_assistance = f"ca-mb/mb479_{stem}_after_social_assistance_line_{line}"
    counted = f"ca-mb/mb479_{stem}_counted_line_{line}"
    before = f"ca-mb/mb479_{out}_before_exclusions_line_{line}"

    after_bars = f"ca-mb/mb479_{stem}_after_bars_line_{line}"
    second_step: dict[str, Any] = {
        "name": "ca-mb/subtract_counts",
        "title": title,
        "reference": f"{line} box A",
        "consumes": {
            "count": after_assistance,
            "less": f"ca-mb/mb479_{stem}_confined_line_{line}",
        },
        "blank": {"less": "0"},
        "produces": {"output": counted},
    }
    box_a_steps = [second_step]
    if line != "14":  # Only the partner with the higher net income claims lines 15 and 16.
        del second_step["reference"]
        second_step["title"] = f"{title} less those confined"
        second_step["produces"] = {"output": after_bars}
        box_a_steps.append(
            {
                "name": "core/multiply_counts",
                "title": title,
                "reference": f"{line} box A",
                "consumes": {
                    "counts": [after_bars, "ca-mb/mb479_higher_income_claim_family_tax_benefit"]
                },
                "produces": {"output": counted},
            }
        )

    assert _load(f"mb479_line_{line}.yaml") == {
        "form": FORM,
        "capabilities": [
            {
                "name": "ca-mb/subtract_counts",
                "title": f"{title} less those on social assistance",
                "consumes": {
                    "count": f"ca-mb/mb479_{number}_line_{line}",
                    "less": f"ca-mb/mb479_{stem}_social_assistance_line_{line}",
                },
                "blank": {"less": "0"},
                "produces": {"output": after_assistance},
            },
            *box_a_steps,
            {
                "name": "core/times_count",
                "title": "Credit before the non-qualifying conditions",
                "unit": "ca/cad",
                "params": {"rounding": "ca-mb/cent_rounding"},
                "consumes": {
                    "amount": f"ca-mb/{amount}",
                    "count": counted,
                },
                "produces": {"output": before},
            },
            {
                "name": "core/times_count",
                "reference": f"{line} box B",
                "unit": "ca/cad",
                "params": {"rounding": "ca-mb/cent_rounding"},
                "consumes": {
                    "amount": before,
                    "count": "ca-mb/mb479_basic_credit_exclusions_count_line_7",
                },
                "produces": {"output": f"ca-mb/mb479_{out}_line_{line}"},
            },
        ],
    }


AMOUNT_TITLES = {
    "14": "Amount for each disability claim",
    "15": "Amount for each disabled dependant",
    "16": "Amount for each dependent child",
}


@pytest.mark.parametrize("line", LINES)
def test_the_printed_amount_is_one_credit_amount_step(line: str) -> None:
    _, amount, _ = LINES[line]

    assert _load(f"mb479_line_{line}_amount.yaml") == {
        "form": FORM,
        "capabilities": [
            {
                "name": "core/credit_amount",
                "title": AMOUNT_TITLES[line],
                "unit": "ca/cad",
                "params": {"amount": f"ca-mb/{amount}"},
                "produces": {"output": f"ca-mb/{amount}"},
            }
        ],
    }


@pytest.mark.parametrize("line", LINES)
def test_the_input_part_declares_only_the_optional_number_defaulting_to_0(line: str) -> None:
    number, _, _ = LINES[line]
    part = _load(f"mb479_line_{line}_inputs.yaml")

    assert list(part) == ["form", "inputs"]
    assert part["form"] == {"name": "ca-mb/mb479"}
    (declared,) = part["inputs"]
    assert declared["name"] == f"ca-mb/mb479_{number}_line_{line}"
    assert "reference" not in declared  # box A is the counted figure of the line's own part
    assert declared["required"] is False
    assert declared["default"] == "0"
    assert "unit" not in declared


@pytest.mark.parametrize("line", LINES)
def test_each_kind_is_a_registered_non_negative_kind(line: str) -> None:
    number, amount, out = LINES[line]
    # Box A counts people or claims, so its number is a whole-number count kind.
    declared: dict[str, tuple[ArtifactKind[Any], type[ArtifactKind[Any]]]] = {
        f"ca-mb/mb479_{number}_line_{line}": (
            getattr(mb_catalog, f"MB479_{number.upper()}_LINE_{line}"),
            CountKind,
        ),
        f"ca-mb/{amount}": (
            getattr(mb_catalog, f"MB479_{out.upper()}_AMOUNT_LINE_{line}"),
            AmountKind,
        ),
        f"ca-mb/mb479_{out}_line_{line}": (
            getattr(mb_catalog, f"MB479_{out.upper()}_LINE_{line}"),
            AmountKind,
        ),
    }

    for identifier, (constant, kind_class) in declared.items():
        kind = manitoba_kinds().kind(identifier)
        assert kind is constant
        assert isinstance(kind, kind_class)
        assert kind.value_type is (int if kind_class is CountKind else Decimal)
        assert non_negative(kind)
