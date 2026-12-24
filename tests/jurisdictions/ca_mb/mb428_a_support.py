"""What the Manitoba tests that compose Schedule MB428-A (2025) share: its real parts, the three
MB479 counts its lines 7 to 9 read, and the made-up declarations of the forms it reads across.

Schedule MB428-A reads MB428 lines 13 and 16 on the first part of the credits form
(`ca-mb/mb428_credits`, lines 1 to 40), and the counts of MB479 lines 14, 15 and 16 from the MB479
form's exports. Line 41, on the second part (`ca-mb/mb428_credits_part_2`, lines 41 to 57), reads
the schedule's line 12 back.
"""

from __future__ import annotations

from textwrap import dedent

from tests.jurisdictions.ca_mb.support import MB479_COUNTS_STUB

SCHEDULE_PARTS = (
    "mb428_a_line_1.yaml",
    "mb428_a_line_2.yaml",
    "mb428_a_line_3.yaml",
    "mb428_a_line_4.yaml",
    "mb428_a_line_5.yaml",
    "mb428_a_line_6.yaml",
    "mb428_a_line_7.yaml",
    "mb428_a_line_8.yaml",
    "mb428_a_line_9.yaml",
    "mb428_a_line_10.yaml",
    "mb428_a_line_11.yaml",
    "mb428_a_line_11_product.yaml",
    "mb428_a_line_12.yaml",
    # The inputs the schedule's lines 7 to 9 read from MB479.
    "mb479_line_14_inputs.yaml",
    "mb479_line_15_inputs.yaml",
    "mb479_line_16_inputs.yaml",
)

MB479_COUNTS_FORM = MB479_COUNTS_STUB.read_text(encoding="utf-8")

# The first part of the MB428 credits form, test-local, for a test that composes the real lines 11
# to 16 and 36 of it: it exports the lines the schedule and line 42 read.
CREDITS_PART_1_FORM = dedent("""\
    form:
      name: ca-mb/mb428_credits
      required: true
      exports:
        - ca-mb/mb428_spouse_amount_line_13
        - ca-mb/mb428_eligible_dependant_amount_line_16
        - ca-mb/mb428_credits_subtotal_line_36
        - ca-mb/mb428_amounts_transferred_from_spouse_line_40
    capabilities: []
    """)

# Schedule MB(S2), test-local, for a test that composes line 40 of the credits form or lines 5 and 6
# of Schedule MB428-A without the schedule: it takes the lines they read across the forms as inputs
# of 0.
MB428_S2_FORM = dedent("""\
    form:
      name: ca-mb/mb428_s2
      required: true
      exports:
        - ca-mb/mb428_s2_age_amount_line_1
        - ca-mb/mb428_s2_disability_amount_line_3
        - ca-mb/mb428_s2_tuition_amount_line_4
        - ca-mb/mb428_s2_adjusted_income_line_11
        - ca-mb/mb428_s2_amounts_transferred_line_12
    inputs:
      - name: ca-mb/mb428_s2_age_amount_line_1
        title: "Age amount"
        reference: "1"
        unit: ca/cad
        required: false
        default: "0"
        basis: "Line 1 and line 59020"
      - name: ca-mb/mb428_s2_disability_amount_line_3
        title: "Disability amount"
        reference: "3"
        unit: ca/cad
        required: false
        default: "0"
        basis: "Line 3 and line 59070"
      - name: ca-mb/mb428_s2_tuition_amount_line_4
        title: "Tuition and education amounts"
        reference: "4"
        unit: ca/cad
        required: false
        default: "0"
        basis: "Line 4 and line 59090"
      - name: ca-mb/mb428_s2_adjusted_income_line_11
        title: "Spouse's or common-law partner's adjusted taxable income"
        reference: "11"
        unit: ca/cad
        required: false
        default: "0"
        basis: "Line 11 and line 59120"
      - name: ca-mb/mb428_s2_amounts_transferred_line_12
        title: "Provincial amounts transferred from your spouse or common-law partner"
        reference: "12"
        unit: ca/cad
        required: false
        default: "0"
        basis: "Line 12: Line 5 minus line 11 (if negative, enter \\"0\\")"
    """)
