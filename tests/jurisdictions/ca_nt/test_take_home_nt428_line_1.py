"""NT428 (2025) line 1, taxable income, from the salary alone, real parts.

Form text (Form NT428, CRA 5012-C, confirmed 2026-12-01 from the text version, compared with the
PDF): "Enter your taxable income from line 26000 of your return." Line 1 is a calculation, not an
input: its one step is a core/record_total over the T1 export that gives taxable income
(`ca/t1_deductions_from_net_income.taxable_income`), as Prince Edward Island's line 1 is. The form
prints no
label for the line, so the step has no title. Line 2 in each column is a copy of line 1 and has no
step.

The expected figures are computed in `nt428_support` (the salary less the enhanced CPP deduction, 1%
of the earnings from $3,500 to $71,300 plus 4% from $71,300 to $81,200, each rounded half-up to the
cent) and the ticket's hand figures are asserted too (not a CRA example): 20,000 gives 19,835.00;
30,000 gives 29,735.00; 70,000 gives 69,335.00; 200,000 gives 198,926.00 (less the CPP2 of 396.00).
The salaries 55,224.24, 110,487.00 and 178,955.00 give taxable incomes of exactly the column bounds
51,964.00, 103,930.00 and 168,967.00.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca_nt.catalog as nt_catalog
from tax_engine.domain.kinds import AmountKind
from tax_engine.domain.worksheet import Worksheet
from tests.jurisdictions.ca_nt import nt428_support as s
from tests.jurisdictions.ca_nt.support import northwest_territories_kinds
from tests.kinds import non_negative

D = Decimal
LINES = (1,)
EXPORTS = (s.LINE_1,)


def _sheet(tmp_path: Path, salary: str) -> Worksheet:
    return s.sheet(tmp_path, salary, LINES, EXPORTS)


def _part() -> Any:
    part = yaml.safe_load(s.part_path(1).read_text(encoding="utf-8"))
    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": s.FORM_NAME}
    return part["capabilities"]


@pytest.mark.parametrize(("salary", "expected"), s.CASES)
def test_line_1_is_the_t1_taxable_income(tmp_path: Path, salary: str, expected: str) -> None:
    assert s.taxable_income(D(salary)) == D(expected)
    value = _sheet(tmp_path, salary).get(s.kind(s.LINE_1)).value

    assert value == D(expected)
    assert isinstance(value, Decimal)


def test_the_part_is_one_untitled_record_total_step_over_the_t1_taxable_income() -> None:
    (step,) = _part()

    assert step == {
        "name": "core/record_total",
        "reference": "1",
        "unit": "ca/cad",
        "consumes": {"records": "ca/t1_deductions_from_net_income.taxable_income"},
        "produces": {"output": s.LINE_1},
    }


def test_line_1_is_a_registered_non_negative_decimal_amount_kind() -> None:
    kinds = northwest_territories_kinds()

    assert s.LINE_1 in kinds.identifiers()
    kind = kinds.kind(s.LINE_1)
    assert isinstance(kind, AmountKind)
    assert kind.value_type is Decimal
    assert non_negative(kind)
    assert kind is nt_catalog.NT428_TAXABLE_INCOME_LINE_1
