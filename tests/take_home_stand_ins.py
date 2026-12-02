"""Stand-in for the federal form a province's return summary reads the take-home average rate from.

The return summary part tests compose a temporary manifest of made-up forms and the real
`return.yaml`. The return reads the export `ca/average_tax_rate` of the form
`ca/take_home_average_rate`, so the stand-in form declares that export and one step for it: the
salary itself, a made-up figure, because the part tests are about other lines.
"""

from __future__ import annotations

from textwrap import dedent

AVERAGE_RATE_FORM = dedent("""\
    form:
      name: ca/take_home_average_rate
      required: true
      exports:
        - ca/average_tax_rate
    capabilities: []
    """)
AVERAGE_RATE_STEP = dedent("""\
    form:
      name: ca/take_home_average_rate
    capabilities:
      - name: core/record_total
        unit: core/percent
        consumes:
          records: ca/t1_employment_income.employment_income_line_10100
        produces:
          output: ca/average_tax_rate
    """)

# File name and text of each stand-in, the form first, in the order a manifest folder reads them.
STAND_INS = [
    ("03s_average_rate_form.yaml", AVERAGE_RATE_FORM),
    ("03t_average_rate.yaml", AVERAGE_RATE_STEP),
]

MARGINAL_RATES_FORM = dedent("""\
    form:
      name: ca/take_home_marginal_rates
      required: true
      exports:
        - ca/marginal_net_income_rate
        - ca/marginal_credit_contribution_rate
        - ca/marginal_federal_rate
        - ca/marginal_contribution_rate
    capabilities: []
    """)


MARGINAL_RATES_STEPS = dedent("""\
    form:
      name: ca/take_home_marginal_rates
    capabilities:
      - name: core/record_total
        unit: ca/cad
        consumes:
          records: ca/t1_employment_income.employment_income_line_10100
        produces:
          output: ca/marginal_salary
      - name: core/amount_by_band_rate
        unit: core/percent
        params:
          table: ca/marginal_rate_gate
        consumes:
          base: ca/marginal_salary
        produces:
          output: ca/marginal_net_income_rate
      - name: core/amount_by_band_rate
        unit: core/percent
        params:
          table: ca/marginal_rate_gate
        consumes:
          base: ca/marginal_salary
        produces:
          output: ca/marginal_credit_contribution_rate
      - name: core/amount_by_band_rate
        unit: core/percent
        params:
          table: ca/marginal_rate_gate
        consumes:
          base: ca/marginal_salary
        produces:
          output: ca/marginal_federal_rate
      - name: core/amount_by_band_rate
        unit: core/percent
        params:
          table: ca/marginal_rate_gate
        consumes:
          base: ca/marginal_salary
        produces:
          output: ca/marginal_contribution_rate
    """)

# The form and its steps, for the return-part tests whose return also reads the four exports of the
# federal marginal rate form. Each export is a rate, so it is a gate of the salary (1), not the
# salary itself.
MARGINAL_STAND_INS = [
    ("03u_marginal_rates_form.yaml", MARGINAL_RATES_FORM),
    ("03v_marginal_rates.yaml", MARGINAL_RATES_STEPS),
]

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
