"""Shared helpers of the Schedule B Part C tests (TP-1.D.B-V, 2025-12, page 2, lines 36 to 40,
"Medical expenses") and of TP-1 line 381, which copies line 40.

Part C is a split form of Schedule B with the same printed title: Schedule K reads Schedule B (its
line 37 is Schedule B's line 12), so a Part C that reads Schedule K's premium cannot sit in the
form `ca-qc/schedule_b` (a form cycle). Line 36 reads Schedule K (line 90 and the spouse's premium
payable) and line 37 reads Schedule B (line 14). The tests run the real parts of the whole chain on
the salary (see `tp1_credits_support.py`: the TP-1 net income chain, Schedule B, Schedule K) and
the Part C parts under test. The salary is $20,000 and $70,000 (line 275 is 18,635.00 and
67,915.00, the printed premium of 2025 is 0.00 and 755.00 for a single filer with no group plan and
no month checked: Schedule K line 90).
"""

from __future__ import annotations

from tests.jurisdictions.ca_qc.schedule_k_part_c_support import PART_A, PART_C
from tests.jurisdictions.ca_qc.schedule_k_part_d_support import PART_B, PART_B2, PART_D

FORM = "ca-qc/schedule_b_part_c"
DECLARATION = "schedule_b_part_c.yaml"
# The real Schedule K form (it exports line 90 and the spouse's premium payable) and its parts.
SCHEDULE_K_PARTS = ("tp1_schedule_k.yaml", *PART_A, *PART_B, *PART_B2, *PART_C, *PART_D)
# The Part C parts in form order; a form cannot hold an output nothing reads, so a test takes the
# parts up to the line it exports.
LINE_36_INPUT = "schedule_b_part_c_line_36_input.yaml"
LINE_36_PARTS = (*SCHEDULE_K_PARTS, LINE_36_INPUT, "schedule_b_part_c_line_36.yaml")
LINE_37_PARTS = ("schedule_b_part_c_line_37.yaml",)
LINE_39_PARTS = (*LINE_37_PARTS, "schedule_b_part_c_line_39.yaml")
LINE_40_PARTS = (*LINE_36_PARTS, *LINE_39_PARTS, "schedule_b_part_c_line_40.yaml")
# TP-1 line 381 copies line 40; the real Part C declaration exports line 40.
LINE_381_PARTS = (DECLARATION, *LINE_40_PARTS, "tp1_credits_line_381.yaml")

# The typed line 36 kind (an optional input, left out by a salary-only filer).
LINE_36_TYPED = "ca-qc/schedule_b_medical_expenses_line_36"
LINE_36 = "ca-qc/schedule_b_line_36"
LINE_37 = "ca-qc/schedule_b_line_37"
LINE_39 = "ca-qc/schedule_b_line_39"
LINE_40 = "ca-qc/schedule_b_line_40"
# The spouse's premium payable, Schedule K's new export (`tp1_schedule_k_line_97.yaml`).
SPOUSE_PREMIUM = "ca-qc/schedule_k_spouse_premium_payable"
