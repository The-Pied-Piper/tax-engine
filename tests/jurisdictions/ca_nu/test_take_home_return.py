"""The Nunavut take-home return (2025): T1 line 167, "Refund or balance owing", real part.

Form text (T1 General for Nunavut residents, CRA 5014-R, line 167): "Line 167: Line 149 minus line
166 ... Refund or balance owing". The Nunavut return's first output is that line, read from the T1
tax and credits form: `return.yaml` mirrors the Saskatchewan part. Its first step is a
core/record_total over the T1 form's export
`ca/t1_refund_or_balance_owing.refund_or_balance_owing`, a
cross-form read (another form's export is read only as a record list), producing the return's own
`ca/refund_or_balance_owing`. Positive is a balance owing, negative a refund. The step has no
`form` key (the return is the default form) and no params. The steps after it read the figures of
the rates (`end_to_end/test_return_rates.py`); here they run over stand-ins.

The test composes the T1 employment income form and the real `return.yaml`. The header, the
declaration of the T1 tax and credits form (exporting `ca/refund_or_balance_owing`) and the step
producing that export are made up here, because the shared scaffold and the T1 form own them: the
stand-in step takes a given `ca/total_credits` off the salary, so the figure is positive at a
salary above the credits and negative below."""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from textwrap import dedent
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca_nu
from tax_engine.adapters.inbound.trace_english import EnglishTraceRenderer
from tax_engine.adapters.outbound.yaml_jurisdictions import YamlJurisdictionSource
from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.application.services.tax_computation import TaxComputationService
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.domain.registry import Namespace
from tax_engine.domain.worksheet import Worksheet
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tax_engine.jurisdictions.ca.catalog.refund import REFUND_OR_BALANCE_OWING, TOTAL_CREDITS
from tests.federal_forms import form_parts
from tests.jurisdictions.ca_nu.support import (
    nunavut_capabilities,
    nunavut_kinds,
    nunavut_packages,
    nunavut_parameter_parsers,
    nunavut_units,
)
from tests.take_home_stand_ins import (
    MARGINAL_RATES_FORM,
    MARGINAL_RATES_STEPS,
    STAND_INS,
)

D = Decimal
NU_PARTS = Path(tax_engine.jurisdictions.ca_nu.__file__).parent / "manifests" / "2025"
RETURN_PART = NU_PARTS / "return.yaml"

# The same two stand-ins plus the two exports a territory's return reads for the northern residents
# deduction slope (the federal bracket column rate and the federal gate, both gates of the salary)
# and the stand-in of the northern residents marginal rate form with its one export, also a gate of
# the salary (a made-up use of `ca/taxable_income`, the salary totalled into it). Used instead of
# MARGINAL_STAND_INS, never with it: they declare the same form.
MARGINAL_NORTHERN_RATES_FORM = MARGINAL_RATES_FORM.replace(
    "capabilities: []\n",
    "    - ca/marginal_federal_bracket_column_rate\n"
    "    - ca/marginal_federal_gate\n"
    "capabilities: []\n",
)
MARGINAL_NORTHERN_RATES_STEPS = MARGINAL_RATES_STEPS + "".join(
    f"""\
  - name: core/amount_by_band_rate
    unit: core/percent
    params:
      table: ca/marginal_rate_gate
    consumes:
      base: ca/marginal_salary
    produces:
      output: {output}
"""
    for output in ("ca/marginal_federal_bracket_column_rate", "ca/marginal_federal_gate")
)
NORTHERN_RESIDENTS_FORM = dedent("""\
    form:
      name: ca/take_home_marginal_rates_northern_residents
      required: true
      exports:
        - ca/marginal_northern_deduction_rate
    capabilities: []
    """)
NORTHERN_RESIDENTS_STEP = dedent("""\
    form:
      name: ca/take_home_marginal_rates_northern_residents
    capabilities:
      - name: core/record_total
        unit: ca/cad
        consumes:
          records: ca/t1_employment_income.employment_income_line_10100
        produces:
          output: ca/taxable_income
      - name: core/amount_by_band_rate
        unit: core/percent
        params:
          table: ca/marginal_rate_gate
        consumes:
          base: ca/taxable_income
        produces:
          output: ca/marginal_northern_deduction_rate
    """)
MARGINAL_NORTHERN_STAND_INS = [
    ("03u_marginal_rates_form.yaml", MARGINAL_NORTHERN_RATES_FORM),
    ("03v_marginal_rates.yaml", MARGINAL_NORTHERN_RATES_STEPS),
    ("03w_northern_residents_form.yaml", NORTHERN_RESIDENTS_FORM),
    ("03x_northern_residents.yaml", NORTHERN_RESIDENTS_STEP),
]

HEADER = dedent("""\
    jurisdiction: CA-NU
    version: 1
    valid_from_tax_year: 2025
    outputs:
      - ca/refund_or_balance_owing
      - ca-nu/average_tax_rate
      - ca-nu/marginal_tax_rate
    capabilities: []
    """)
REFUND_FORM = dedent("""\
    form:
      name: ca/t1_refund_or_balance_owing
      required: true
      exports:
        - ca/refund_or_balance_owing
    capabilities: []
    """)

NU428_FORM = dedent("""\
    form:
      name: ca-nu/nu428
      required: true
      exports:
        - ca-nu/nu428_bracket_rate_line_5
        - ca-nu/nu428_nunavut_tax_line_66
    capabilities: []
    """)
NU428_CREDITS_FORM = dedent("""\
    form:
      name: ca-nu/nu428_credits
      required: true
      exports:
        - ca-nu/worksheet_nu428_age_amount_line_4
        - ca-nu/nu428_age_amount_claimed_line_10
    capabilities: []
    """)
CREDITS_INPUT = dedent("""\
    form:
      name: ca/t1_refund_or_balance_owing
    inputs:
      - name: ca/total_credits
        title: "Total credits"
        reference: "48200"
        unit: ca/cad
        required: true
    """)
# The salary belongs to the T1 employment income form, so a stand-in step of another form reads
# it from that form's export of line 10100, as the return does. The stand-in T1 form totals it into
# `ca/total_income`, the NU428 one into `ca/other_employment_income`, a kind nothing else here
# produces. Both are made-up uses of those kinds, as the figures are.
# The stand-in for the T1 line 167 step: the salary less the given credits, signed.
T1_STEP = dedent("""\
    form:
      name: ca/t1_refund_or_balance_owing
    capabilities:
      - name: core/record_total
        unit: ca/cad
        consumes:
          records: ca/t1_employment_income.employment_income_line_10100
        produces:
          output: ca/total_payable_from_line_148_line_149
      - name: core/subtract
        unit: ca/cad
        params:
          rounding: ca/cent_rounding
        consumes:
          amount: ca/total_payable_from_line_148_line_149
          less: ca/total_credits
        produces:
          output: ca/refund_or_balance_owing
    """)
# Stand-ins for the NU428 figures the return reads (the line 5 rate and line 66): the rate is the
# gate of the salary (1, a rate is at most 1) and line 66 is the salary itself, made-up figures,
# because this test is about line 167 only; the rates are in `end_to_end/test_return_rates.py`.
NU428_STEPS = dedent("""\
    form:
      name: ca-nu/nu428
    capabilities:
      - name: core/record_total
        unit: ca/cad
        consumes:
          records: ca/t1_employment_income.employment_income_line_10100
        produces:
          output: ca/other_employment_income
      - name: core/amount_by_band_rate
        unit: core/percent
        params:
          table: ca-nu/marginal_rate_gate
        consumes:
          base: ca/other_employment_income
        produces:
          output: ca-nu/nu428_bracket_rate_line_5
      - name: core/record_total
        unit: ca/cad
        consumes:
          records: ca/t1_employment_income.employment_income_line_10100
        produces:
          output: ca-nu/nu428_nunavut_tax_line_66
    """)
# Stand-ins for the two NU428 age amount figures the return reads (worksheet line 4 and line 10
# before the printed maximum): the salary itself, made-up figures, as line 66 is.
NU428_CREDITS_STEPS = dedent("""\
    form:
      name: ca-nu/nu428_credits
    capabilities:
      - name: core/record_total
        unit: ca/cad
        consumes:
          records: ca/t1_employment_income.employment_income_line_10100
        produces:
          output: ca-nu/worksheet_nu428_age_amount_line_4
      - name: core/record_total
        unit: ca/cad
        consumes:
          records: ca/t1_employment_income.employment_income_line_10100
        produces:
          output: ca-nu/nu428_age_amount_claimed_line_10
    """)

# salary, credits, line 167: a balance owing, a refund and zero.
CASES = [
    ("70000", "11497.09", "58502.91"),
    ("10000", "10000.00", "0.00"),
]


def _service(tmp_path: Path) -> TaxComputationService:
    """The engine over a temporary Nunavut manifest of a test header, the T1 and NU428 form
    declarations, the stand-in steps and the real salary, T1 employment income and return parts."""
    folder = tmp_path / "manifests" / "2025"
    folder.mkdir(parents=True)
    texts = [
        ("00_header.yaml", HEADER),
        ("01a_refund_form.yaml", REFUND_FORM),
        ("02_credits_input.yaml", CREDITS_INPUT),
        ("03_t1_step.yaml", T1_STEP),
        ("03a_nu428_form.yaml", NU428_FORM),
        ("03b_nu428_steps.yaml", NU428_STEPS),
        ("03c_nu428_credits_form.yaml", NU428_CREDITS_FORM),
        ("03d_nu428_credits_steps.yaml", NU428_CREDITS_STEPS),
        *(
            (f"04_{part.name}", part.read_text(encoding="utf-8"))
            for part in form_parts("t1_employment_income")
        ),
        *STAND_INS,
        *MARGINAL_NORTHERN_STAND_INS,
        ("05_return.yaml", RETURN_PART.read_text(encoding="utf-8")),
    ]
    for name, text in texts:
        (folder / name).write_text(text, encoding="utf-8")
    roots = {**nunavut_packages().roots(), Namespace("ca-nu"): tmp_path}
    return TaxComputationService(
        YamlJurisdictionSource(roots, nunavut_kinds(), nunavut_units()),
        YamlParameterSource(
            nunavut_packages().roots(), nunavut_parameter_parsers(), nunavut_units()
        ),
        nunavut_capabilities(),
    )


def _sheet(tmp_path: Path, salary: str, credits: str) -> Worksheet:
    given = [Artifact(EMPLOYMENT_INCOME, D(salary)), Artifact(TOTAL_CREDITS, D(credits))]
    worksheets = _service(tmp_path).compute(
        TaxCalculationRequest(JurisdictionCode("CA-NU"), 2025, tuple(given))
    )
    (sheet,) = worksheets["ca-nu/return"]
    return sheet


@pytest.mark.parametrize(("salary", "credits", "expected"), CASES)
def test_the_return_totals_line_167_at_each_salary(
    tmp_path: Path, salary: str, credits: str, expected: str
) -> None:
    sheet = _sheet(tmp_path, salary, credits)

    assert sheet.get(REFUND_OR_BALANCE_OWING).value == D(expected)


def test_the_trace_has_a_row_for_line_167(tmp_path: Path) -> None:
    rows = EnglishTraceRenderer().render_all(_sheet(tmp_path, "20000", "21474.91").trace)

    assert any("Refund or balance owing" in row and "-1474.91" in row for row in rows)


def test_the_sheet_carries_the_printed_title_and_reference(tmp_path: Path) -> None:
    sheet = _sheet(tmp_path, "70000", "11497.09")
    label = REFUND_OR_BALANCE_OWING.label

    assert sheet.title(label) == "Refund or balance owing"
    assert sheet.reference(label) == "167"


def _part() -> dict[str, Any]:
    part = yaml.safe_load(RETURN_PART.read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    return part


def test_the_first_step_is_the_line_167_record_total() -> None:
    part = _part()

    assert list(part) == ["capabilities"]
    step = part["capabilities"][0]
    assert list(step) == ["name", "title", "reference", "unit", "consumes", "produces"]
    assert step["name"] == "core/record_total"
    assert step["title"] == "Refund or balance owing"
    assert step["reference"] == "167"
    assert step["unit"] == "ca/cad"
    assert step["consumes"] == {"records": "ca/t1_refund_or_balance_owing.refund_or_balance_owing"}
    assert step["produces"] == {"output": "ca/refund_or_balance_owing"}


def test_the_return_has_steps_beyond_line_167_for_the_two_rates() -> None:
    outputs = [step["produces"]["output"] for step in _part()["capabilities"]]

    assert outputs[0] == "ca/refund_or_balance_owing"
    assert "ca-nu/average_tax_rate" in outputs
    assert outputs[-1] == "ca-nu/marginal_tax_rate"


def test_the_return_part_has_no_form_key() -> None:
    assert "form" not in _part()
