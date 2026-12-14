"""Schedule ON(S11) (2025), computed from the real part files through the real engine.

Form text (Schedule ON(S11), CRA 5006-s11-25e.txt): "Line 1: Enter your unused Ontario tuition and
education amounts from your 2024 notice of assessment or reassessment."; "Enter the amount from line
26000 of your return on line 2 if it is $52,886 or less. If it is more than $52,886, enter the
result of the following calculation: Line 2: Amount from line 8 of your Form ON428 divided by 5.05%
="; "Line 3: Enter the amount from line 31 of your Form ON428."; "Line 4: Line 2 minus line 3 (if
negative, enter "0") ="; "Line 5: Enter whichever is less: amount from line 1 or line 4. Enter this
amount on line 58560 of your Form ON428."; "Line 8: Line 6 minus line 7 ... =" (line 6 is line 1,
line 7 is line 5). The test stands in for the T1 (line 26000) and for the first part of Form ON428
(lines 8 and 31) with forms that take those figures as inputs and export them.
"""

from __future__ import annotations

from decimal import Decimal

import pytest
import yaml

from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tests.jurisdictions.ca_on.conftest import ONTARIO_PARTS, TakeHomeService
from tests.kinds import bundled_kinds

D = Decimal
CODE = JurisdictionCode("CA-ON")
HEADER = """\
jurisdiction: CA-ON
version: 1
valid_from_tax_year: 2025
outputs: []
capabilities: []
"""
TAXABLE_INCOME = "ca/taxable_income"
LINE_8 = "ca-on/on428_tax_on_taxable_income_line_8"
LINE_31 = "ca-on/on428_credits_with_disability_line_31"
LINE_1 = "ca-on/on_s11_unused_amounts_line_1"
LINE_2 = "ca-on/on_s11_income_base_line_2"
LINE_4 = "ca-on/on_s11_income_base_less_credits_line_4"
LINE_5 = "ca-on/on_s11_amount_claimed_line_5"
LINE_8_S11 = "ca-on/on_s11_carry_forward_line_8"
PARTS = (
    "on_s11_line_1_input.yaml",
    "on_s11_line_2.yaml",
    "on_s11_line_3.yaml",
    "on_s11_line_4.yaml",
    "on_s11_line_5.yaml",
    "on_s11_line_8.yaml",
)
FORM = f"""\
form:
  name: ca-on/on_s11
  required: true
  exports:
    - {LINE_5}
    - {LINE_8_S11}
capabilities: []
"""
FIRST_PART = f"""\
form:
  name: ca-on/on428
  required: true
  exports:
    - {LINE_8}
    - {LINE_31}
inputs:
  - name: {LINE_8}
    required: true
  - name: {LINE_31}
    required: true
capabilities: []
"""
T1 = f"""\
form:
  name: ca/t1_deductions_from_net_income
  required: true
  exports:
    - {TAXABLE_INCOME}
inputs:
  - name: {TAXABLE_INCOME}
    required: true
capabilities: []
"""


def _schedule(
    take_home_service: TakeHomeService,
    taxable_income: str,
    line_8: str,
    line_31: str,
    line_1: str | None,
) -> dict[str, Decimal]:
    kinds = bundled_kinds()
    given = [
        Artifact(kinds.kind(TAXABLE_INCOME), D(taxable_income)),
        Artifact(kinds.kind(LINE_8), D(line_8)),
        Artifact(kinds.kind(LINE_31), D(line_31)),
    ]
    if line_1 is not None:
        given.append(Artifact(kinds.kind(LINE_1), D(line_1)))
    (sheet,) = take_home_service(HEADER, FORM, *PARTS, other_forms=(FIRST_PART, T1)).compute(
        TaxCalculationRequest(CODE, 2025, tuple(given))
    )["ca-on/on_s11"]
    result: dict[str, Decimal] = {}
    for name in (LINE_2, LINE_4, LINE_5, LINE_8_S11):
        value = sheet.get(kinds.kind(name)).value
        assert isinstance(value, Decimal)
        result[name] = value
    return result


@pytest.mark.parametrize(
    ("taxable_income", "line_8", "line_31", "line_1", "line_2", "line_4", "line_5", "line_8_out"),
    [
        # At the threshold line 2 is line 26000; line 4 is 52,886.00 - 13,891.75; the claim is the
        # whole 3,000.00 of line 1, so nothing is carried forward.
        ("52886", "2670.74", "13891.75", "3000.00", "52886.00", "38994.25", "3000.00", "0.00"),
        # The credits use up the income base: line 4 is 0 and nothing is claimed.
        ("10000", "505.00", "20000.00", "3000.00", "10000.00", "0.00", "0.00", "3000.00"),
        # Over the threshold line 2 is line 8 / 5.05%: 5,050.00 / 0.0505 = 100,000.00; line 4 is
        # 100,000.00 - 20,000.00 = 80,000.00; line 1 is the lesser, 4,000.00 is claimed in part.
        (
            "100000",
            "5050.00",
            "20000.00",
            "90000.00",
            "100000.00",
            "80000.00",
            "80000.00",
            "10000.00",
        ),
        # Line 1 left out is 0: nothing to claim or carry forward.
        ("40000", "1500.00", "13891.75", None, "40000.00", "26108.25", "0.00", "0.00"),
    ],
)
def test_the_schedule_lines(
    take_home_service: TakeHomeService,
    taxable_income: str,
    line_8: str,
    line_31: str,
    line_1: str | None,
    line_2: str,
    line_4: str,
    line_5: str,
    line_8_out: str,
) -> None:
    result = _schedule(take_home_service, taxable_income, line_8, line_31, line_1)

    assert result == {
        LINE_2: D(line_2),
        LINE_4: D(line_4),
        LINE_5: D(line_5),
        LINE_8_S11: D(line_8_out),
    }


def test_line_1_is_an_optional_input_read_as_0() -> None:
    part = yaml.safe_load((ONTARIO_PARTS / "on_s11_line_1_input.yaml").read_text(encoding="utf-8"))

    assert part["form"] == {"name": "ca-on/on_s11"}
    (line_1,) = part["inputs"]
    assert {key: line_1[key] for key in ("name", "reference", "required", "default")} == {
        "name": LINE_1,
        "reference": "1",
        "required": False,
        "default": "0",
    }
