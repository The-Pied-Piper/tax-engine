"""The federal catalog: Form T2222, Northern Residents Deductions (2025).

The form `ca/t2222` runs once. Its starting figures are the days of lines 1 and 2 and the amounts of
line 4, line 14 and the box B total, plus the days of lines 6 and 7 and the amount of line 9 for
Zone B; the steps compute the other lines, and line 19 is sent to T1 line 25500.
"""

from __future__ import annotations

from tax_engine.domain.kinds import AmountKind, CountKind
from tax_engine.jurisdictions.ca.catalog.base import CATALOG

T2222_LINE_1_DAYS = CountKind.declare(CATALOG, "t2222_line_1_days", non_negative=True)
"""Days in the zone, T2222 line 1 "Enter the number of days you lived in a prescribed northern zone
in 2025. multiplied by $11.00": the days the filer enters, a starting count, left out as 365."""

T2222_LINE_1_DAYS_CHECKED = CountKind.declare(
    CATALOG, "t2222_line_1_days_checked", non_negative=True
)
"""The days of line 1 once checked against the days of the tax year: the same count, produced when
it is at most the days in the year. Not a line of the form; line 1 multiplies it by the amount per
day."""

T2222_LINE_2_DAYS = CountKind.declare(CATALOG, "t2222_line_2_days", non_negative=True)
"""Days for the additional residency amount, T2222 line 2 "Enter the number of days you qualify for
the additional residency amount in 2025. multiplied by $11.00": the days the filer enters, a
starting count, left out as 365 (TODO in t2222_inputs.yaml: 0 again for the full return). The
guide to the form says of the additional residency amount "Claim this amount for the days you used
to calculate your basic residency amount if you maintained and lived in a dwelling in the
prescribed zone during that time and you are the only person claiming the basic residency amount
for living in that same dwelling for that period", so these days may not exceed the days of line 1;
a count above them is refused, not capped."""

T2222_LINE_2_DAYS_CHECKED = CountKind.declare(
    CATALOG, "t2222_line_2_days_checked", non_negative=True
)
"""The days of line 2 once checked against the days of line 1: the same count, produced when it is
at most the days of line 1. Not a line of the form; line 2 multiplies it by the amount per day."""

T2222_LINE_6_DAYS = CountKind.declare(CATALOG, "t2222_line_6_days", non_negative=True)
"""Days in an intermediate zone, T2222 line 6 "Enter the number of days you lived in an intermediate
zone in 2025. multiplied by $5.50": the days the filer enters, a starting count, left out as 0 (no
Zone B)."""

T2222_LINE_6_DAYS_CHECKED = CountKind.declare(
    CATALOG, "t2222_line_6_days_checked", non_negative=True
)
"""The days of line 6 once checked against the days of the tax year: the same count, produced when
it is at most the days in the year. Not a line of the form; line 6 multiplies it by the amount per
day."""

T2222_LINE_7_DAYS = CountKind.declare(CATALOG, "t2222_line_7_days", non_negative=True)
"""Days for the additional residency amount in an intermediate zone, T2222 line 7 "Enter the number
of days you qualify for the additional residency amount in 2025. multiplied by $5.50": the days the
filer enters, a starting count, left out as 0. As for line 2, they may not exceed the days of
line 6; a count above them is refused, not capped."""

T2222_LINE_7_DAYS_CHECKED = CountKind.declare(
    CATALOG, "t2222_line_7_days_checked", non_negative=True
)
"""The days of line 7 once checked against the days of line 6: the same count, produced when it is
at most the days of line 6. Not a line of the form; line 7 multiplies it by the amount per day."""

T2222_LINE_9 = AmountKind.declare(CATALOG, "t2222_line_9", non_negative=True)
"""Special work site benefits, Zone B, T2222 line 9 "If you worked at a special work site, enter the
amount from box 31 of your T4 slip or box 124 of your T4A slip that represents the non-taxable
benefits for board and lodging at the special work site.": the amount the filer enters, a starting
amount, left blank and read as 0 by line 10."""

T2222_LINE_4 = AmountKind.declare(CATALOG, "t2222_line_4", non_negative=True)
"""Special work site benefits, T2222 line 4 "If you worked at a special work site, enter the amount
from box 31 of your T4 slip or box 124 of your T4A slip that represents the non-taxable benefits for
board and lodging at the special work site. The special work site must be located within 30
kilometres from the nearest point on the boundary of any population centre that has a population of
at least 40,000 individuals.": the amount the filer enters, a starting amount, left blank and read
as 0 by line 5."""

T2222_LINE_14 = AmountKind.declare(CATALOG, "t2222_line_14", non_negative=True)
"""Travel, T2222 line 14 "Amount A of Chart B": the amount the filer enters, a starting amount (the
trip charts are not built), left blank and read as 0 by line 16."""

T2222_BOX_B_TOTAL = AmountKind.declare(CATALOG, "t2222_box_b_total", non_negative=True)
"""Total from box B, T2222 line 15 "Enter the total from box B. Line 67560 multiplied by 50%": the
amount the filer enters, a starting amount (the trip charts are not built), left blank and read as 0
by line 15."""

T2222_LINE_1 = AmountKind.declare(CATALOG, "t2222_line_1", non_negative=True)
"""Basic residency amount, T2222 line 1 "Enter the number of days you lived in a prescribed northern
zone in 2025. multiplied by $11.00": the days of line 1 times the amount per day."""

T2222_LINE_2 = AmountKind.declare(CATALOG, "t2222_line_2", non_negative=True)
"""Additional residency amount, T2222 line 2 "Enter the number of days you qualify for the
additional residency amount in 2025. multiplied by $11.00": the days of line 2 times the amount per
day."""

T2222_LINE_3 = AmountKind.declare(CATALOG, "t2222_line_3", non_negative=True)
"""Line 3 of Form T2222, "Line 1 plus line 2": the basic and the additional residency amounts
added."""

T2222_LINE_5 = AmountKind.declare(CATALOG, "t2222_line_5", non_negative=True)
"""Line 5 of Form T2222, "Line 3 minus line 4 (if negative, enter "0")": line 3 less the special
work site benefits of line 4, read as 0 when line 4 is blank."""

T2222_LINE_6 = AmountKind.declare(CATALOG, "t2222_line_6", non_negative=True)
"""Basic residency amount, intermediate zone, T2222 line 6 "Enter the number of days you lived in an
intermediate zone in 2025. multiplied by $5.50": the days of line 6 times the amount per day."""

T2222_LINE_7 = AmountKind.declare(CATALOG, "t2222_line_7", non_negative=True)
"""Additional residency amount, intermediate zone, T2222 line 7 "Enter the number of days you
qualify for the additional residency amount in 2025. multiplied by $5.50": the days of line 7 times
the amount per day."""

T2222_LINE_8 = AmountKind.declare(CATALOG, "t2222_line_8", non_negative=True)
"""Line 8 of Form T2222, "Line 6 plus line 7": the basic and the additional residency amounts of the
intermediate zone added."""

T2222_LINE_10 = AmountKind.declare(CATALOG, "t2222_line_10", non_negative=True)
"""Line 10 of Form T2222, "Line 8 minus line 9 (if negative, enter "0")": line 8 less the special
work site benefits of line 9, read as 0 when line 9 is blank."""

T2222_LINE_11 = AmountKind.declare(CATALOG, "t2222_line_11", non_negative=True)
"""Line 11 of Form T2222, "Line 5 plus line 10": the Zone A and Zone B amounts added, the most the
residency deduction can be before the 20% limit of line 12."""

T2222_NET_INCOME_LINE_23600 = AmountKind.declare(
    CATALOG, "t2222_net_income_line_23600", non_negative=True
)
"""Net income, T2222 line 12 "Enter your net income from line 23600 of your return.": a copy of T1
line 23600, read by line 12."""

T2222_LINE_12 = AmountKind.declare(CATALOG, "t2222_line_12", non_negative=True)
"""Line 12 of Form T2222, "Enter your net income from line 23600 of your return. multiplied by 20%":
net income times 20%, the most the residency deduction can be."""

T2222_LINE_13 = AmountKind.declare(CATALOG, "t2222_line_13", non_negative=True)
"""Residency deduction, T2222 line 13 "Enter whichever is less: amount from line 11 or line 12.":
the lesser of line 11 and line 12. Line 17 ("Enter the amount from
line 13 in Step 2") is this amount."""

T2222_LINE_15 = AmountKind.declare(CATALOG, "t2222_line_15", non_negative=True)
"""Line 15 of Form T2222, "Enter the total from box B. Line 67560 multiplied by 50%": the box B
total times 50%."""

T2222_LINE_16 = AmountKind.declare(CATALOG, "t2222_line_16", non_negative=True)
"""Travel deduction, T2222 line 16 "Line 14 plus line 15": the two travel amounts added, each read
as 0 when blank. Line 18 ("Enter the amount from line 16 in Step 3") is this amount."""

T2222_LINE_19 = AmountKind.declare(CATALOG, "t2222_line_19", non_negative=True)
"""Northern residents deductions, T2222 line 19 "Line 17 plus line 18 Enter this amount on line
25500 of your return.": the residency deduction (line 13, as line 17) plus the travel deduction
(line 16, as line 18), exported to T1 line 25500."""
