"""The federal catalog: the federal part of the take-home marginal rate.

The form `ca/take_home_marginal_rates` runs once and works from the salary alone. No form prints
any of these figures, so none has a title or a line; each is a rate per further dollar of salary,
a fraction (0.2 for 20%), exact. A province's return reads the form's exports and adds its own
steps.
"""

from __future__ import annotations

from tax_engine.domain.kinds import AmountKind
from tax_engine.jurisdictions.ca.catalog.base import CATALOG

MARGINAL_SALARY = AmountKind.declare(CATALOG, "marginal_salary", non_negative=True)
"""Salary, T1 line 10100: the T1 employment income form's export totalled into the marginal rate
form's own artifact, the base of the contribution rates."""

MARGINAL_CPP_LINE_2 = AmountKind.declare(CATALOG, "marginal_cpp_line_2", non_negative=True)
"""Part 3 line 2 "Line 2: Enter whichever is less: amount from line D of Part 2 or line 1.":
Schedule 8's export totalled into the marginal rate form's own artifact, the figure the signed line
4 is built from."""

MARGINAL_CPP_LINE_5 = AmountKind.declare(CATALOG, "marginal_cpp_line_5", non_negative=True)
"""Part 3 line 5 "Line 5: Line 2 minus line 4 (if negative, enter "0")": Schedule 8's export
totalled into the marginal rate form's own artifact, the figure the signed line 7 is built from."""

MARGINAL_CPP_BASIC_EXEMPTION = AmountKind.declare(
    CATALOG, "marginal_cpp_basic_exemption", non_negative=True
)
"""Part 2 line E, the maximum basic exemption: Schedule 8's export totalled into the marginal rate
form's own artifact, the figure taken off line 5 to build the signed line 7."""

MARGINAL_CPP_MAXIMUM_PENSIONABLE_EARNINGS = AmountKind.declare(
    CATALOG, "marginal_cpp_maximum_pensionable_earnings", non_negative=True
)
"""Part 2 line B, the maximum pensionable earnings: Schedule 8's export totalled into the marginal
rate form's own artifact, the figure taken off line 2 to build the signed line 4."""

MARGINAL_CPP_LINE_7_SIGNED = AmountKind.declare(
    CATALOG, "marginal_cpp_line_7_signed", non_negative=False
)
"""Line 5 less the maximum basic exemption, Schedule 8 Part 3 line 7 "Line 5 minus line 6" before
its floor at zero and its maximum: a signed figure, negative below the exemption. The base and first
additional rates read it, not line 7, because line 7 is 0 both below the exemption and at it, which
hides that a further dollar at the exemption is the first of the band, and stops at its maximum, the
tier's upper bound, so it would look inside the band for every higher salary."""

MARGINAL_CPP_LINE_4_SIGNED = AmountKind.declare(
    CATALOG, "marginal_cpp_line_4_signed", non_negative=False
)
"""Line 2 less the maximum pensionable earnings, Schedule 8 Part 3 line 4 "Line 2 minus line 3"
before its floor at zero: a signed figure, negative below the maximum pensionable earnings. The
second additional rate reads it, not line 4, because line 4 is 0 both below that maximum and at it,
which hides that a further dollar at it is the first of the band."""

MARGINAL_NET_INCOME = AmountKind.declare(CATALOG, "marginal_net_income", non_negative=True)
"""Net income, T1 line 23600 as printed (floored at 0): the T1 taxable income form's export
totalled into the marginal rate form's own artifact, the base of the federal basic personal amount
band."""

MARGINAL_FEDERAL_BRACKET_COLUMN_RATE = AmountKind.declare(
    CATALOG, "marginal_federal_bracket_column_rate", non_negative=True
)
"""Federal bracket rate, T1 line 73 "Line 73: Rate" (each column prints "Line 73: Rate" with
14.5%, 20.5%, 26%, 29% or 33%): the printed rate of the column that line 70 falls in, read from the
T1 form's export into the marginal rate form."""

MARGINAL_BASIC_FEDERAL_TAX = AmountKind.declare(
    CATALOG, "marginal_basic_federal_tax", non_negative=True
)
"""Basic federal tax, T1 line 42900 "Basic federal tax": the T1 form's export totalled into the
marginal rate form's own artifact, the base of the federal gate."""

MARGINAL_FEDERAL_GATE = AmountKind.declare(CATALOG, "marginal_federal_gate", non_negative=True)
"""Federal gate: 0 where the basic federal tax (T1 line 42900) is 0.00 and 1 where it is at least
one cent, from the `ca/marginal_rate_gate` dataset. A plain figure, not printed on the form."""

MARGINAL_CPP_ADDITIONAL_MAXIMUM_PENSIONABLE_EARNINGS = AmountKind.declare(
    CATALOG, "marginal_cpp_additional_maximum_pensionable_earnings", non_negative=True
)
"""Part 2 line D, the additional maximum pensionable earnings: Schedule 8's export totalled into the
marginal rate form's own artifact, the figure taken off line 2 to build the room under it."""

MARGINAL_CPP_LINE_5_ROOM = AmountKind.declare(
    CATALOG, "marginal_cpp_line_5_room", non_negative=True
)
"""Room left under the maximum pensionable earnings: Part 2 line B less Part 3 line 5. Line 5 is
line 2 limited to line B, so the room is 0 once the salary has reached line B (and for a filer with
no CPP months, whose line B is 0) and positive below it. Not printed on the form."""

MARGINAL_CPP_LINE_2_ROOM = AmountKind.declare(
    CATALOG, "marginal_cpp_line_2_room", non_negative=True
)
"""Room left under the additional maximum pensionable earnings: Part 2 line D less Part 3 line 2,
0 once the salary has reached line D and positive below it. Not printed on the form."""

MARGINAL_CPP_LINE_5_ROOM_GATE = AmountKind.declare(
    CATALOG, "marginal_cpp_line_5_room_gate", non_negative=True
)
"""Gate on the room under the maximum pensionable earnings: 0 where it is 0.00 and 1 where it is at
least one cent, from the `ca/marginal_rate_gate` dataset. The base and first additional
contributions stop growing when it is 0. A plain figure, not printed on the form."""

MARGINAL_CPP_LINE_2_ROOM_GATE = AmountKind.declare(
    CATALOG, "marginal_cpp_line_2_room_gate", non_negative=True
)
"""Gate on the room under the additional maximum pensionable earnings: 0 where it is 0.00 and 1
where it is at least one cent, from the `ca/marginal_rate_gate` dataset. The second additional
contribution stops growing when it is 0. A plain figure, not printed on the form."""

MARGINAL_CPP_BASE_TIER_RATE = AmountKind.declare(
    CATALOG, "marginal_cpp_base_tier_rate", non_negative=True
)
"""CPP base tier rate, Schedule 8 Part 3 line 11 "multiplied by 4.95%": 4.95% from the maximum basic
exemption (included) up to the maximum pensionable earnings (excluded), 0 outside it, from the
`ca/cpp_line_11_base_contribution` dataset the contribution reads, applied to the signed line 7,
before its room gate. Not printed on the form."""

MARGINAL_CPP_FIRST_ADDITIONAL_TIER_RATE = AmountKind.declare(
    CATALOG, "marginal_cpp_first_additional_tier_rate", non_negative=True
)
"""CPP first additional tier rate, Schedule 8 Part 3 line 12 "multiplied by 1%": 1% over the same
earnings as the base tier rate, 0 outside them, from the
`ca/cpp_line_12_first_additional_contribution` dataset the contribution reads, before its room gate.
Not printed on the form."""

MARGINAL_CPP_SECOND_ADDITIONAL_TIER_RATE = AmountKind.declare(
    CATALOG, "marginal_cpp_second_additional_tier_rate", non_negative=True
)
"""CPP second additional tier rate, Schedule 8 Part 3 line 22 "multiplied by 4%": 4% from the
maximum pensionable earnings (included) up to the additional maximum pensionable earnings
(excluded), 0 outside it, from the `ca/cpp_line_22_second_additional_contribution` dataset the
contribution reads, applied to the signed line 4, before its room gate. Not printed on the form."""

MARGINAL_CPP_BASE_RATE = AmountKind.declare(CATALOG, "marginal_cpp_base_rate", non_negative=True)
"""CPP base rate on a further dollar of salary, Schedule 8 Part 3 line 11 "multiplied by 4.95%":
the base tier rate while there is room under the maximum pensionable earnings, 0 once the
contribution has stopped growing (a filer with no CPP months has none). Not printed on the form."""

MARGINAL_CPP_FIRST_ADDITIONAL_RATE = AmountKind.declare(
    CATALOG, "marginal_cpp_first_additional_rate", non_negative=True
)
"""CPP first additional rate on a further dollar of salary, Schedule 8 Part 3 line 12 "multiplied
by 1%": the first additional tier rate while there is room under the maximum pensionable earnings,
0 once the contribution has stopped growing. Not printed on the form."""

MARGINAL_CPP_SECOND_ADDITIONAL_RATE = AmountKind.declare(
    CATALOG, "marginal_cpp_second_additional_rate", non_negative=True
)
"""CPP second additional rate on a further dollar of salary, Schedule 8 Part 3 line 22 "multiplied
by 4%": the second additional tier rate while there is room under the additional maximum
pensionable earnings, 0 once the contribution has stopped growing. Not printed on the form."""

MARGINAL_EI_LINE_1 = AmountKind.declare(CATALOG, "marginal_ei_line_1", non_negative=True)
"""Total EI insurable earnings, T2204 line 1: the form's export totalled into the marginal rate
form's own artifact, which the premium rate reads."""

MARGINAL_EI_LINE_7 = AmountKind.declare(CATALOG, "marginal_ei_line_7", non_negative=True)
"""T2204 line 7 "Amount from line 3 - $2,000 = (if negative, enter "0")": the form's export totalled
into the marginal rate form's own artifact."""

MARGINAL_EI_LINE_10 = AmountKind.declare(CATALOG, "marginal_ei_line_10", non_negative=True)
"""Required premiums, T2204 line 10: the form's export totalled into the marginal rate form's own
artifact. The take-home filer's premiums deducted (line 9) are the same figure, so line 16 is the
lesser of line 7 and this one."""

MARGINAL_EI_PREMIUM_RATE = AmountKind.declare(
    CATALOG, "marginal_ei_premium_rate", non_negative=True
)
"""Premium rate on a further dollar of insurable earnings, T2204 line 10 "Amount from line 1 x
1.64%": the rate of the `ca/ei_premium` dataset the premium reads, 0 outside its band. Not printed
on the form."""

MARGINAL_EI_LINE_7_RATE = AmountKind.declare(CATALOG, "marginal_ei_line_7_rate", non_negative=True)
"""Rate of a further dollar of T2204 line 7: 1 from the $2,000 exemption (included, the dollar at
$2,000 is the first that line 7 counts) up to the maximum insurable earnings (excluded), 0 outside
it, from the `ca/marginal_ei_line_7_tier` dataset applied to line 1. Line 7 only decides line 16
where it is the lesser, far below its own maximum. Not printed on the form."""

MARGINAL_EI_RATE = AmountKind.declare(CATALOG, "marginal_ei_rate", non_negative=True)
"""EI rate on a further dollar of salary, T2204 line 16 "Enter whichever amount is the least: line
7, line 9 or line 12": the rate of line 7 or of line 10, whichever of the two is the least. Not
printed on the form."""

MARGINAL_SALARY_GATE = AmountKind.declare(CATALOG, "marginal_salary_gate", non_negative=True)
"""Salary gate: 0 where the salary (T1 line 10100) is 0.00 and 1 where it is at least one cent,
from the `ca/marginal_rate_gate` dataset. The whole of a further dollar of salary, before the CPP
deductions. A plain figure, not printed on the form."""

MARGINAL_NET_INCOME_RATE_BEFORE_CPP2 = AmountKind.declare(
    CATALOG, "marginal_net_income_rate_before_cpp2", non_negative=True
)
"""Part of a further dollar of salary left in the net income after the CPP first additional
contribution, T1 line 22215 "Deduction for CPP or QPP enhanced contributions on employment
income": 1 less the CPP first additional rate. An exact difference, not printed on the form."""

MARGINAL_NET_INCOME_RATE = AmountKind.declare(
    CATALOG, "marginal_net_income_rate", non_negative=True
)
"""Net income rate: the part of a further dollar of salary left in the net income (T1 line 23600)
and the taxable income, 1 less the CPP first additional rate and the CPP second additional rate,
which T1 line 22215 takes off the income. An exact difference, not printed on the form. An
export of the form, read by a province's return."""

MARGINAL_CREDIT_CONTRIBUTION_RATE = AmountKind.declare(
    CATALOG, "marginal_credit_contribution_rate", non_negative=True
)
"""Credit-earning contribution rate on a further dollar of salary: the CPP base rate (T1 line
30800) plus the EI rate (T1 line 31200), the two contributions that earn a non-refundable credit,
which a province's return multiplies by its own credit rate. An exact sum, not printed on the form.
An export of the form."""

MARGINAL_FEDERAL_CREDIT_RATE = AmountKind.declare(
    CATALOG, "marginal_federal_credit_rate", non_negative=True
)
"""Federal non-refundable tax credit rate, T1 line 114: the `ca/credit_rate` dataset as it is, with
none of the cent rounding the credit box applies. A rate, not printed on the form."""

MARGINAL_FEDERAL_CONTRIBUTION_CREDIT_RATE = AmountKind.declare(
    CATALOG, "marginal_federal_contribution_credit_rate", non_negative=True
)
"""Federal credit rate on the CPP base and EI of a further dollar of salary: the credit-earning
contribution rate times the federal credit rate (T1 line 114 "Federal non-refundable tax credit
rate"), the federal tax the contributions take off. An exact product, not printed on the form."""

MARGINAL_FEDERAL_BRACKET_RATE = AmountKind.declare(
    CATALOG, "marginal_federal_bracket_rate", non_negative=True
)
"""Federal bracket rate on a further dollar of salary, T1 line 73 "Line 73: Rate" times the part
left in the net income. An exact product, not printed on the form."""

MARGINAL_PHASE_DOWN_NET_INCOME_RATE = AmountKind.declare(
    CATALOG, "marginal_phase_down_net_income_rate", non_negative=True
)
"""Fall of the federal basic personal amount on a further dollar of salary: its fall per dollar of
net income times the part of the dollar left in the net income. An exact product, not printed on
the form."""

MARGINAL_FEDERAL_BPA_REDUCTION_RATE = AmountKind.declare(
    CATALOG, "marginal_federal_bpa_reduction_rate", non_negative=True
)
"""Fall of the federal basic personal amount (T1 line 77) on a further dollar of net income: the
Federal Worksheet's supplement over its range, from the `ca/basic_personal_amount` dataset the
amount reads, where the net income (T1 line 23600) is inside the phase-down, 0 outside it. Rounded
as the `ca/marginal_rate_rounding` dataset says, not printed on the form."""

MARGINAL_FEDERAL_BPA_CREDIT_RATE = AmountKind.declare(
    CATALOG, "marginal_federal_bpa_credit_rate", non_negative=True
)
"""Federal tax a further dollar of salary adds through the basic personal amount: the fall of the
basic personal amount times the federal credit rate. An exact product, not printed on the form."""

MARGINAL_AGE_INCOME_OVER_THRESHOLD = AmountKind.declare(
    CATALOG, "marginal_age_income_over_threshold", non_negative=True
)
"""Federal Worksheet 5000-D1 "Line 30100 - Age amount" line 4 "Line 2 minus line 3 (if negative,
enter 0)": the T1 form's export totalled into the marginal rate form's own artifact, the net
income over the age threshold, the base of the age threshold gate."""

MARGINAL_AGE_AMOUNT_CLAIMED = AmountKind.declare(
    CATALOG, "marginal_age_amount_claimed", non_negative=True
)
"""The age amount the filer claims before the printed maximum check (Federal Worksheet 5000-D1 line
7 times the aged 65 or older count; 0 for a filer under 65 or with no birth year): the T1 form's
export totalled into the marginal rate form's own artifact, the base of the age amount gate."""

MARGINAL_AGE_THRESHOLD_GATE = AmountKind.declare(
    CATALOG, "marginal_age_threshold_gate", non_negative=True
)
"""Age threshold gate: 0 where the net income over the age threshold is 0.00 and 1 where it is at
least one cent, from the `ca/marginal_rate_gate` dataset: the age amount is falling only over
its threshold. A plain figure, not printed on the form."""

MARGINAL_AGE_AMOUNT_GATE = AmountKind.declare(
    CATALOG, "marginal_age_amount_gate", non_negative=True
)
"""Age amount gate: 0 where the age amount claimed is 0.00 (a filer under 65, no birth year, or an
amount already reduced to nothing) and 1 where it is at least one cent, from the
`ca/marginal_rate_gate` dataset. A plain figure, not printed on the form."""

MARGINAL_AGE_RATE = AmountKind.declare(CATALOG, "marginal_age_rate", non_negative=True)
"""Age amount reduction rate, Federal Worksheet 5000-D1 "Line 30100 - Age amount" line 5
"Applicable rate 15%": the `ca/age_rate` dataset as it is, the fall of the age amount per dollar
of net income over the threshold. A rate, with the cent rounding of the worksheet's line 6 box
left off."""

MARGINAL_AGE_REDUCTION_RATE_OVER_THRESHOLD = AmountKind.declare(
    CATALOG, "marginal_age_reduction_rate_over_threshold", non_negative=True
)
"""The age amount reduction rate where the net income is over the age threshold, 0 at or under it.
An exact product, not printed on the form."""

MARGINAL_AGE_REDUCTION_RATE = AmountKind.declare(
    CATALOG, "marginal_age_reduction_rate", non_negative=True
)
"""Fall of the federal age amount (T1 line 78) on a further dollar of net income: the reduction
rate where net income is over the threshold and an age amount is still claimed, 0 otherwise. An
exact product, not printed on the form."""

MARGINAL_AGE_PHASE_DOWN_NET_INCOME_RATE = AmountKind.declare(
    CATALOG, "marginal_age_phase_down_net_income_rate", non_negative=True
)
"""Fall of the federal age amount on a further dollar of salary: its fall per dollar of net income
times the part of the dollar left in the net income. An exact product, not printed on the form."""

MARGINAL_FEDERAL_AGE_CREDIT_RATE = AmountKind.declare(
    CATALOG, "marginal_federal_age_credit_rate", non_negative=True
)
"""Federal tax a further dollar of salary adds through the age amount: the fall of the age amount
times the federal credit rate (T1 line 114). An exact product, not printed on the form."""

MARGINAL_SPOUSE_AMOUNT_LINE_30300 = AmountKind.declare(
    CATALOG, "marginal_spouse_amount_line_30300", non_negative=True
)
"""The spouse or common-law partner amount the filer claims (Schedule 5 line 5, line 30300, read as
0 where it is blank): the Schedule 5 form's export totalled into the marginal rate form's own
artifact, blank for a return with no Schedule 5."""

MARGINAL_SPOUSE_AMOUNT = AmountKind.declare(CATALOG, "marginal_spouse_amount", non_negative=True)
"""The spouse or common-law partner amount the filer claims, read as 0 where it is blank: the base
of the spouse amount gate."""

MARGINAL_SPOUSE_AMOUNT_GATE = AmountKind.declare(
    CATALOG, "marginal_spouse_amount_gate", non_negative=True
)
"""Spouse amount gate: 0 where the spouse or common-law partner amount claimed is 0.00 (no partner
net income, or an amount already reduced to nothing) and 1 where it is at least one cent, from the
`ca/marginal_rate_gate` dataset. A plain figure, not printed on the form."""

MARGINAL_FEDERAL_SPOUSE_CREDIT_RATE = AmountKind.declare(
    CATALOG, "marginal_federal_spouse_credit_rate", non_negative=True
)
"""Federal tax a further dollar of salary adds through the spouse or common-law partner amount: the
fall of the basic personal amount times the federal credit rate (T1 line 114), while the amount is
still claimed. An exact product, not printed on the form."""

MARGINAL_ELIGIBLE_DEPENDANT_AMOUNT_LINE_30400 = AmountKind.declare(
    CATALOG, "marginal_eligible_dependant_amount_line_30400", non_negative=True
)
"""The amount for an eligible dependant the filer claims (Schedule 5 line 5, line 30400, read as 0
where it is blank): the Schedule 5 form's export totalled into the marginal rate form's own
artifact, blank for a return with no Schedule 5."""

MARGINAL_ELIGIBLE_DEPENDANT_AMOUNT = AmountKind.declare(
    CATALOG, "marginal_eligible_dependant_amount", non_negative=True
)
"""The amount for an eligible dependant the filer claims, read as 0 where it is blank: the base of
the eligible dependant amount gate."""

MARGINAL_ELIGIBLE_DEPENDANT_AMOUNT_GATE = AmountKind.declare(
    CATALOG, "marginal_eligible_dependant_amount_gate", non_negative=True
)
"""Eligible dependant amount gate: 0 where the amount for an eligible dependant claimed is 0.00 (no
dependant net income, or an amount already reduced to nothing) and 1 where it is at least one cent,
from the `ca/marginal_rate_gate` dataset. A plain figure, not printed on the form."""

MARGINAL_FEDERAL_ELIGIBLE_DEPENDANT_CREDIT_RATE = AmountKind.declare(
    CATALOG, "marginal_federal_eligible_dependant_credit_rate", non_negative=True
)
"""Federal tax a further dollar of salary adds through the amount for an eligible dependant: the
fall of the basic personal amount times the federal credit rate (T1 line 114), while the amount is
still claimed. An exact product, not printed on the form."""

MARGINAL_FEDERAL_RATE_BEFORE_CREDITS = AmountKind.declare(
    CATALOG, "marginal_federal_rate_before_credits", non_negative=True
)
"""Federal rate on a further dollar of salary before the CPP base and EI credits: the bracket rate
part plus the basic personal amount part. An exact sum, not printed on the form."""

MARGINAL_FEDERAL_RATE_AFTER_CREDITS = AmountKind.declare(
    CATALOG, "marginal_federal_rate_after_credits", non_negative=True
)
"""Federal rate on a further dollar of salary after the CPP base and EI credits, before the
federal gate. An exact difference, floored at zero, not printed on the form."""

MARGINAL_FEDERAL_RATE = AmountKind.declare(CATALOG, "marginal_federal_rate", non_negative=True)
"""Federal marginal rate on the take-home basis: the federal rate on a further dollar of salary
after the credits, where the basic federal tax (T1 line 42900) is above zero, and 0 where it is
not, a fraction (0.2 for 20%). Not printed on the form. An export of the form."""

MARGINAL_CONTRIBUTION_RATE = AmountKind.declare(
    CATALOG, "marginal_contribution_rate", non_negative=True
)
"""Contribution rate on a further dollar of salary: the CPP base, first additional and second
additional rates plus the EI rate of T2204 line 16. An exact sum, not printed on the form. An
export of the form."""

MARGINAL_T2222_LINE_11 = AmountKind.declare(CATALOG, "marginal_t2222_line_11", non_negative=True)
"""Line 11 of Form T2222, "Line 5 plus line 10": the form's export
totalled into the northern residents marginal rate form's own artifact, the most the residency
deduction can be before the 20% limit."""

MARGINAL_T2222_LINE_12 = AmountKind.declare(CATALOG, "marginal_t2222_line_12", non_negative=True)
"""Line 12 of Form T2222, "Enter your net income from line 23600 of your return. multiplied by
20%": the form's export totalled into the northern residents marginal rate form's own artifact,
the 20% limit on the residency deduction."""

MARGINAL_T2222_CAP_EXCESS = AmountKind.declare(
    CATALOG, "marginal_t2222_cap_excess", non_negative=True
)
"""Line 11 less line 12 of Form T2222, 0 where line 12 is at least line 11. Positive exactly where
line 13 ("Enter whichever is less: amount from line 11 or line 12") is line 12, the 20% limit.
Not printed on the form."""

MARGINAL_T2222_CAP_GATE = AmountKind.declare(CATALOG, "marginal_t2222_cap_gate", non_negative=True)
"""Gate on the 20% limit: 0 where line 11 less line 12 is 0.00 (the deduction is line 11 and does
not grow with net income) and 1 where it is at least one cent (the deduction is line 12 and grows
with net income), from the `ca/marginal_rate_gate` dataset. A plain figure, not printed on the
form."""

MARGINAL_NORTHERN_RESIDENCY_RATE = AmountKind.declare(
    CATALOG, "marginal_northern_residency_rate", non_negative=True
)
"""Form T2222 line 12 "multiplied by 20%": the 20%, a fraction (0.2), from the
`ca/northern_residency_rate` dataset line 12 reads."""

MARGINAL_NORTHERN_NET_INCOME_RATE = AmountKind.declare(
    CATALOG, "marginal_northern_net_income_rate", non_negative=True
)
"""Net income rate of a further dollar of salary: the federal marginal rate form's export
`ca/take_home_marginal_rates.marginal_net_income_rate` totalled into the northern residents
marginal rate form's own artifact, the part of a dollar that stays in the net income."""

MARGINAL_NORTHERN_LIMIT_RATE = AmountKind.declare(
    CATALOG, "marginal_northern_limit_rate", non_negative=True
)
"""Rate of line 12 on a further dollar of net income where the 20% limit applies: the 20% times the
limit gate, 0 where line 13 is line 11. An exact product, not printed on the form."""

MARGINAL_NORTHERN_DEDUCTION_RATE = AmountKind.declare(
    CATALOG, "marginal_northern_deduction_rate", non_negative=True
)
"""Northern residents deduction (T1 line 25500, Form T2222 line 19) taken off the taxable income
by a further dollar of salary: the limit rate times the net income rate, a fraction (0.2 for 20%).
Not printed on the form. An export of the northern residents marginal rate form."""
