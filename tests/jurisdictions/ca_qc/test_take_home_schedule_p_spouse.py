"""Quebec Schedule P (TP-1.D.P-V, 2025) spouse parts, as the real manifest wires them.

Form text: "Your spouse on December 31, 2025" (lines 30 to 49), "53: Amount from line 275 of
your spouse's return (spouse on December 31, 2025)", "54: Add lines 52 and 53", Part E section 1
"Individual with a spouse on December 31, 2025" and "89: Amount from line 87". The figures are
pinned end to end in `end_to_end/test_schedule_p_spouse.py`; this module pins the construction
of the parts (one capability per printed line, as `test_take_home_schedule_6_form.py` does for
Schedule 6) and the answers they refuse."""

from __future__ import annotations

from decimal import Decimal
from typing import Any

import pytest
import yaml

from tax_engine import build_tax_computation
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.errors import CapabilityContractError, InputAboveBoundError
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tax_engine.registrations import artifact_kinds
from tests.jurisdictions.ca_qc.conftest import QUEBEC_PARTS

SPOUSE = "ca/spouse_or_common_law_partner_on_december_31"
LINE_86 = "ca-qc/schedule_p_spouse_line_89_line_86"
FLAG = "ca-qc/schedule_p_spouse_on_december_31"
SHAPE_KEYS = ("name", "reference", "params", "consumes", "blank", "produces")


def _steps(name: str) -> list[dict[str, Any]]:
    part = yaml.safe_load((QUEBEC_PARTS / name).read_text(encoding="utf-8"))
    assert part["form"] == {"name": "ca-qc/schedule_p"}
    return [{key: step.get(key) for key in SHAPE_KEYS} for step in part["capabilities"]]


def _step(
    name: str, reference: str | None, consumes: dict[str, Any], output: str
) -> dict[str, Any]:
    return {
        "name": name,
        "reference": reference,
        "params": {"rounding": "ca-qc/cent_rounding"} if name != "core/lesser_of" else None,
        "consumes": consumes,
        "blank": None,
        "produces": {"output": output},
    }


def test_the_spouse_flag_is_the_t1s_checked_spouse_answer() -> None:
    (step,) = _steps("schedule_p_spouse.yaml")

    assert step["name"] == "core/first_record_count"
    assert step["consumes"] == {
        "records": "ca-qc/t1_birth_year.spouse_or_common_law_partner_on_december_31_checked"
    }
    assert step["produces"] == {"output": FLAG}


def test_line_53_is_the_partner_net_income_counted_only_with_a_spouse() -> None:
    total, floor, counting = _steps("schedule_p_line_53.yaml")
    entered = "ca-qc/schedule_p_spouse_net_income_entered_line_53"
    floored = "ca-qc/schedule_p_spouse_net_income_line_53_not_below_zero"
    counted = "ca-qc/schedule_p_spouse_net_income_line_53"

    assert total["name"] == "core/record_total"
    assert total["consumes"] == {"records": "ca-qc/schedule_b.spouse_line_275"}
    assert total["blank"] == {"records": {"ca-qc/spouse_line_275": "0"}}
    assert total["produces"] == {"output": entered}
    assert floor["name"] == "core/sum_not_below_zero"
    assert floor["consumes"] == {"parts": [entered]}
    assert floor["blank"] == {entered: "pass_on"}
    assert floor["produces"] == {"output": floored}
    assert counting == _step(
        "core/times_count", "53", {"amount": floored, "count": FLAG}, counted
    ) | {"produces": {"output": counted}}


def test_the_spouse_column_mirrors_the_form_lines_30_to_49() -> None:
    for line in ("30", "32", "33", "34", "35", "42"):
        part = yaml.safe_load(
            (QUEBEC_PARTS / f"schedule_p_spouse_line_{line}_inputs.yaml").read_text(
                encoding="utf-8"
            )
        )
        (entry,) = part["inputs"]
        assert entry["name"] == f"ca-qc/schedule_p_spouse_line_{line}"
        assert (entry["reference"], entry["required"], entry["whole_cents"]) == (line, False, True)
    (total,) = _steps("schedule_p_spouse_line_38.yaml")
    assert total["name"] == "core/sum"
    assert total["reference"] == "38"
    assert total["consumes"] == {
        "parts": [f"ca-qc/schedule_p_spouse_line_{line}" for line in ("30", "32", "33", "34", "35")]
    }
    work_income, counting = _steps("schedule_p_line_49.yaml")
    assert work_income["name"] == "core/subtract"
    assert work_income["reference"] is None
    assert work_income["consumes"] == {
        "amount": "ca-qc/schedule_p_spouse_line_38",
        "less": "ca-qc/schedule_p_spouse_line_42",
    }
    assert counting["name"] == "core/times_count"
    assert counting["reference"] == "49"
    assert counting["consumes"] == {
        "amount": "ca-qc/schedule_p_spouse_work_income_entered_line_49",
        "count": FLAG,
    }


def test_the_part_e_section_1_lines_are_one_capability_each() -> None:
    parts = {
        "schedule_p_line_54.yaml": ("core/sum", "54"),
        "schedule_p_with_spouse_line_64.yaml": ("core/sum", "64 section 1"),
        "schedule_p_with_spouse_line_66.yaml": ("core/credit_amount", "66 section 1"),
        "schedule_p_with_spouse_line_68.yaml": ("core/lesser_of", "68 section 1"),
        "schedule_p_with_spouse_line_70.yaml": ("core/credit_amount", "70 section 1"),
        "schedule_p_with_spouse_line_72.yaml": ("core/subtract_not_below_zero", "72 section 1"),
        "schedule_p_with_spouse_line_76.yaml": ("core/multiply_by_rate", "76 section 1"),
        "schedule_p_with_spouse_line_80.yaml": ("core/credit_amount", "80 section 1"),
        "schedule_p_with_spouse_line_82.yaml": ("core/subtract_not_below_zero", "82 section 1"),
        "schedule_p_with_spouse_line_83.yaml": ("core/apply_rate", "83 section 1"),
        "schedule_p_with_spouse_line_84.yaml": ("core/subtract_not_below_zero", "84 section 1"),
        "schedule_p_with_spouse_line_87.yaml": ("core/subtract", "87 section 1"),
        "schedule_p_line_89.yaml": ("core/choose_by_count", "89"),
    }

    for part, (capability, reference) in parts.items():
        (step,) = _steps(part)
        assert (step["name"], step["reference"]) == (capability, reference), part


def test_line_74_chooses_25_percent_or_the_shared_11_6_percent_by_the_checked_answer() -> None:
    rate, choice = _steps("schedule_p_with_spouse_line_74.yaml")

    assert rate["params"] == {"rate": "ca-qc/work_premium_rate_designated_child_with_spouse"}
    assert choice["consumes"] == {
        "count": "ca-qc/schedule_p_designated_child_checked_line_50",
        "when_none": "ca-qc/schedule_p_work_premium_rate_no_designated_child",
        "when_any": "ca-qc/schedule_p_work_premium_rate_designated_child_with_spouse",
    }


def test_a_spouse_answer_above_1_is_refused() -> None:
    kinds = artifact_kinds()
    with pytest.raises(InputAboveBoundError):
        build_tax_computation().compute(
            TaxCalculationRequest(
                JurisdictionCode("CA-QC"),
                2025,
                (Artifact(EMPLOYMENT_INCOME, Decimal("20000")), Artifact(kinds.kind(SPOUSE), 2)),
            )
        )


def test_a_line_86_above_line_85_is_refused_because_a_credit_cannot_be_negative() -> None:
    kinds = artifact_kinds()
    with pytest.raises(
        CapabilityContractError, match="cannot be negative .*line 89 is work premium less line 86"
    ):
        build_tax_computation().compute(
            TaxCalculationRequest(
                JurisdictionCode("CA-QC"),
                2025,
                (
                    Artifact(EMPLOYMENT_INCOME, Decimal("20000")),
                    Artifact(kinds.kind(SPOUSE), 1),
                    Artifact(kinds.kind("ca/spouse_net_income_line_4"), Decimal(0)),
                    Artifact(kinds.kind("ca-qc/spouse_net_income_line_275"), Decimal(0)),
                    Artifact(kinds.kind(LINE_86), Decimal("5000")),
                ),
            )
        )
