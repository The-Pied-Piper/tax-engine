"""The Nova Scotia artifact catalog: Nova Scotia's own kinds, named
from the Nova Scotia forms.

Amounts are `Decimal`, non-negative unless the form prints no floor. Federal kinds come from
`tax_engine.jurisdictions.ca.catalog`; identifiers are stable.
"""

from __future__ import annotations

from tax_engine.domain.artifact import ArtifactCatalog
from tax_engine.domain.kinds import AmountKind, CountKind
from tax_engine.domain.registry import Namespace
from tax_engine.jurisdictions.ca_ns import NAMESPACE

CATALOG = ArtifactCatalog(Namespace(NAMESPACE))

NS428_TAXABLE_INCOME_LINE_1 = AmountKind.declare(
    CATALOG, "ns428_taxable_income_line_1", non_negative=True
)
"""Taxable income, Form NS428 Line 1 "Enter your taxable income from line 26000 of your return": the
T1 taxable income, read directly by lines 3 and 4."""

NS428_TAX_ON_TAXABLE_INCOME_LINE_8 = AmountKind.declare(
    CATALOG, "ns428_tax_on_taxable_income_line_8", non_negative=True
)
"""Nova Scotia tax on taxable income, NS428 line 8 "Line 6 plus line 7 Nova Scotia tax on taxable
income =": line 6 plus line 7, copied to line 53 and read by the tax after credits."""

NS428_BRACKET_LOWER_BOUND_LINE_3 = AmountKind.declare(
    CATALOG, "ns428_bracket_lower_bound_line_3", non_negative=True
)
"""Lower bound of the column, Form NS428 line 3 "Column 1: Line 1 is $30,507 or less / Line 3: 0.00"
(30,507.00; 61,015.00; 95,883.00; 154,650.00): the printed lower bound of the column of lines 2 to
8 that line 1 falls in."""

NS428_TAXABLE_INCOME_OVER_LOWER_BOUND_LINE_4 = AmountKind.declare(
    CATALOG, "ns428_taxable_income_over_lower_bound_line_4", non_negative=True
)
"""Taxable income over the lower bound, NS428 line 4 "Line 4: Line 2 minus line 3 (cannot be
negative) =": line 1 minus line 3, not below zero."""

NS428_BRACKET_RATE_LINE_5 = AmountKind.declare(
    CATALOG, "ns428_bracket_rate_line_5", non_negative=True
)
"""Rate of the column, Form NS428 line 5 "Column 1: Line 1 is $30,507 or less / Line 5: Rate 8.79%"
(14.95%; 16.67%; 17.5%; 21%): the printed rate of the column of lines 2 to 8 that line 1 falls
in."""

NS428_TAX_ON_EXCESS_LINE_6 = AmountKind.declare(
    CATALOG, "ns428_tax_on_excess_line_6", non_negative=True
)
"""Tax on the excess, NS428 line 6 "Line 6: Line 4 multiplied by the percentage from line 5 =":
line 4 times the rate of line 5, rounded to the cent."""

NS428_BRACKET_TAX_AT_START_LINE_7 = AmountKind.declare(
    CATALOG, "ns428_bracket_tax_at_start_line_7", non_negative=True
)
"""Tax at the start of the column of lines 2 to 8 (the engine's description; the form prints no
title for line 7), Form NS428 line 7 "Column 1: Line 1 is $30,507 or less / Line 7: 0.00"
(2,681.57; 7,242.51; 13,055.01; 23,339.23): the figure printed on line 7 of the column that line 1
falls in."""

BASIC_PERSONAL_AMOUNT = AmountKind.declare(CATALOG, "basic_personal_amount", non_negative=True)
"""Basic personal amount, NS428 line 9 "Line 9 and line 58040: Basic personal amount Claim
$11,744": the printed $11,744, claimed whole and not income-tested."""

SPOUSE_AMOUNT_BASE = AmountKind.declare(CATALOG, "spouse_amount_base", non_negative=True)
"""Base amount, NS428 line 11 "Base amount 12,618.00": the printed figure the partner's net income
is taken off, claimed whole (`parameters/spouse_amount_base`)."""

SPOUSE_AMOUNT_INCOME_FLOOR = AmountKind.declare(
    CATALOG, "spouse_amount_income_floor", non_negative=True
)
"""The printed $874 of line 12, NS428 line 12 "Enter whichever is more: $874 or your spouse's or
common-law partner's net income" (`parameters/spouse_amount_income_floor`): claimed whole so the
line can read it."""

SPOUSE_AMOUNT_MAXIMUM = AmountKind.declare(CATALOG, "spouse_amount_maximum", non_negative=True)
"""The printed maximum of line 13, NS428 line 13 "(maximum $11,744)"
(`parameters/spouse_amount_maximum`): claimed whole so the line can read it."""

NS428_SPOUSE_NET_INCOME = AmountKind.declare(CATALOG, "ns428_spouse_net_income", non_negative=False)
"""Spouse's or common-law partner's net income, the figure line 12 compares with $874 and line 65
column 2 prints: a copy of Schedule 5 line 4, the one input for that figure, as printed on line 12
"your spouse's or common-law partner's net income from line 23600 of their return". Signed because
the form prints no floor on it; blank where no figure is given."""

NS428_SPOUSE_INCOME_LINE_12 = AmountKind.declare(
    CATALOG, "ns428_spouse_income_line_12", non_negative=True
)
"""NS428 line 12 "Enter whichever is more: $874 or your spouse's or common-law partner's net income
from line 23600 of their return.": the more of the two; blank where no partner net income is given,
which is no claim."""

NS428_SPOUSE_AMOUNT_BEFORE_MAXIMUM_LINE_13 = AmountKind.declare(
    CATALOG, "ns428_spouse_amount_before_maximum_line_13", non_negative=True
)
"""NS428 line 13 "Line 11 minus line 12 (if negative, enter "0")" before the printed maximum: line
11 less line 12, not below zero; blank where line 12 is blank."""

NS428_SPOUSE_AMOUNT_LINE_13 = AmountKind.declare(
    CATALOG, "ns428_spouse_amount_line_13", non_negative=True
)
"""Spouse or common-law partner amount, NS428 line 13 (line 58120) "Line 11 minus line 12 (if
negative, enter "0") (maximum $11,744)": the lesser of that difference and the printed maximum;
blank where no partner net income is given, which is no claim. A part of line 19."""

ELIGIBLE_DEPENDANT_AMOUNT_BASE = AmountKind.declare(
    CATALOG, "eligible_dependant_amount_base", non_negative=True
)
"""Base amount, NS428 line 14 "Base amount 12,618.00": the printed figure the dependant's net income
is taken off, claimed whole (`parameters/eligible_dependant_amount_base`)."""

ELIGIBLE_DEPENDANT_AMOUNT_INCOME_FLOOR = AmountKind.declare(
    CATALOG, "eligible_dependant_amount_income_floor", non_negative=True
)
"""The printed $874 of line 15, NS428 line 15 "Enter whichever is more: $874 or your dependant's net
income" (`parameters/eligible_dependant_amount_income_floor`): claimed whole so the line can read
it."""

ELIGIBLE_DEPENDANT_AMOUNT_MAXIMUM = AmountKind.declare(
    CATALOG, "eligible_dependant_amount_maximum", non_negative=True
)
"""The printed maximum of line 16, NS428 line 16 "(maximum $11,744)"
(`parameters/eligible_dependant_amount_maximum`): claimed whole so the line can read it."""

NS428_ELIGIBLE_DEPENDANT_NET_INCOME = AmountKind.declare(
    CATALOG, "ns428_eligible_dependant_net_income", non_negative=False
)
"""Eligible dependant's net income, the figure line 15 compares with $874: a copy of Schedule 5 line
30400 line 4, the one input for that figure, as printed on line 15 "your dependant's net income from
line 23600 of their return". Signed because the form prints no floor on it; blank where no figure is
given."""

NS428_ELIGIBLE_DEPENDANT_INCOME_LINE_15 = AmountKind.declare(
    CATALOG, "ns428_eligible_dependant_income_line_15", non_negative=True
)
"""NS428 line 15 "Enter whichever is more: $874 or your dependant's net income from line 23600 of
their return.": the more of the two; blank where no dependant net income is given, which is no
claim."""

NS428_ELIGIBLE_DEPENDANT_AMOUNT_BEFORE_MAXIMUM_LINE_16 = AmountKind.declare(
    CATALOG, "ns428_eligible_dependant_amount_before_maximum_line_16", non_negative=True
)
"""NS428 line 16 "Line 14 minus line 15 (if negative, enter "0")" before the printed maximum: line
14 less line 15, not below zero; blank where line 15 is blank."""

NS428_ELIGIBLE_DEPENDANT_AMOUNT_LINE_16 = AmountKind.declare(
    CATALOG, "ns428_eligible_dependant_amount_line_16", non_negative=True
)
"""Amount for an eligible dependant, NS428 line 16 (line 58160) "Line 14 minus line 15 (if negative,
enter "0") (maximum $11,744)": the lesser of that difference and the printed maximum; blank where no
dependant net income is given, which is no claim. A part of line 19."""

NS428_ELIGIBLE_DEPENDANT_AMOUNT_COPIED_LINE_16 = AmountKind.declare(
    CATALOG, "ns428_eligible_dependant_amount_copied_line_16", non_negative=True
)
"""Amount for an eligible dependant, NS428 line 16 (line 58160) as the credits of `ca-ns/ns428`
read it: the figure of the form `ca-ns/ns428_eligible_dependant`, copied as a record list; blank
where no dependant net income is given, which is no claim. A part of line 19 and of line 73."""

NS428_YOUNG_CHILDREN_MONTHS_UNDER_AGE = AmountKind.declare(
    CATALOG, "young_children_months_under_age", non_negative=True
)
"""Months under 6 of one child, the chart "Details of amount for young children" (CRA 5003-C, last
page) "Number of eligible months" before the dependant check: the months of the tax year that start
on or after the child's date of birth while the child is under 6 years of age (guide 5003-PC, line
58230). Not a line of the form."""

NS428_YOUNG_CHILDREN_DEPENDANT_AMOUNT_CLAIMED = AmountKind.declare(
    CATALOG, "young_children_dependant_amount_claimed", non_negative=True
)
"""Amount for an eligible dependant claimed on line 58160 (NS428 line 16), copied into one child's
column of the chart "Details of amount for young children" (last page): the figure of the form
`ca-ns/ns428_eligible_dependant`; blank where no dependant net income is given, which is no
claim. Not a line of the form."""

NS428_YOUNG_CHILD_NOT_ELIGIBLE_DEPENDANT = CountKind.declare(
    CATALOG, "young_child_not_eligible_dependant", non_negative=True
)
"""Child not claimed as the eligible dependant, the chart "Details of amount for young children"
(CRA 5003-C, last page) of one child: 0 when the child's year of birth is the "Year of birth" of the
dependant on Schedule 5 line 30400, and the amount claimed on line 58160 is above 0, else 1 (guide
5003-PC, line 58230: "No one has claimed the amount for an eligible dependant on line 58160 for the
child"). Not a line of the form."""

NS428_YOUNG_CHILDREN_ELIGIBLE_MONTHS = AmountKind.declare(
    CATALOG, "young_children_eligible_months", non_negative=True
)
"""Number of eligible months of one child, the chart "Details of amount for young children" (CRA
5003-C, last page) "Number of eligible months": the months of the tax year that start on or after
the child's date of birth while the child is under 6 years of age, less the child claimed as the
eligible dependant (`ca-ns/young_children_months_under_age` times
`ca-ns/young_child_not_eligible_dependant`), the export of the column form
`ca-ns/young_children_chart`."""

NS428_YOUNG_CHILDREN_MONTHS_LINE_58229 = AmountKind.declare(
    CATALOG, "ns428_young_children_months_line_58229", non_negative=True
)
"""Total number of eligible months, NS428 line 18 "Line 58229: Number of months" and the chart's
"Total number of eligible months for all children =": the months of each child's column added, 0
with no child listed, times 1 or 0 for the lower net income rule."""

NS428_YOUNG_CHILDREN_MONTHS_TOTAL = AmountKind.declare(
    CATALOG, "ns428_young_children_months_total", non_negative=True
)
"""Months of all children before the lower net income rule, the chart's "Total number of eligible
months for all children =": the months of each child's column added, 0 with no child listed. Line
58229 is this total times the claim (`ca-ns/ns428_young_children_lower_income_claim`)."""

NS428_YOUNG_CHILDREN_SPOUSE_OR_COMMON_LAW_PARTNER = CountKind.declare(
    CATALOG, "ns428_young_children_spouse_or_common_law_partner", non_negative=True
)
"""Spouse or common-law partner on December 31, read from the T1's checked answer
(`ca/spouse_or_common_law_partner_on_december_31_checked`) for the lower net income rule of NS428
line 18: 1 or 0."""

NS428_YOUNG_CHILDREN_PARTNER_FIGURE_NEEDED = CountKind.declare(
    CATALOG, "ns428_young_children_partner_figure_needed", non_negative=True
)
"""Whether the partner's net income is needed for the amount for young children (NS428 line 18): 1
when the filer had a spouse or common-law partner on December 31 and the chart counts a child,
else 0."""

NS428_YOUNG_CHILDREN_COMPARED_NET_INCOME = AmountKind.declare(
    CATALOG, "ns428_young_children_compared_net_income", non_negative=False
)
"""Net income to compare with the filer's for the lower net income rule of the amount for young
children (NS428 line 18): the spouse's or common-law partner's from line 23600 when the filer had
one on December 31, else the filer's own, which is never above itself. Signed; not a line of the
form."""

NS428_YOUNG_CHILDREN_LOWER_INCOME_CLAIM = CountKind.declare(
    CATALOG, "ns428_young_children_lower_income_claim", non_negative=True
)
"""Whether the filer may claim the amount for young children, guide 5003-PC line 58230 "only the
person with the lower net income (including zero income) can claim this amount": 0 when the filer
had a spouse or common-law partner on December 31 and a net income above the partner's, else 1."""

NS428_YOUNG_CHILDREN_AMOUNT_PER_MONTH_LINE_18 = AmountKind.declare(
    CATALOG, "young_children_amount_per_month_line_18", non_negative=True
)
"""Amount for each eligible month, NS428 line 18 "Number of months multiplied by $100 =": the
printed $100, from the `ca-ns/young_children_amount_per_month_line_18` dataset."""

NS428_YOUNG_CHILDREN_AMOUNT_LINE_18 = AmountKind.declare(
    CATALOG, "ns428_young_children_amount_line_18", non_negative=True
)
"""Amount for young children, NS428 line 18 and line 58230 "Amount for young children (complete the
chart on the last page of this form) Line 58229: Number of months multiplied by $100 =": the total
months times $100, rounded to the cent; 0.00 with no child listed. A part of line 19.

Not triggered: the guide's other conditions (the child living with the filer, no one else claiming
the child or the amount for an eligible dependant, no special allowance, the lower net income
spouse claiming) are the filer's answers, as the caller lists only the children claimed."""

NS428_CREDITS_SUBTOTAL_LINE_19 = AmountKind.declare(
    CATALOG, "ns428_credits_subtotal_line_19", non_negative=True
)
"""Nova Scotia credits subtotal, NS428 line 19 "Add lines 9 to 18.": the sum of the personal amounts
claimed: the basic personal amount, the age amount, the spouse or common-law partner amount, the
amount for an eligible dependant and the amount for young children."""

NS428_CPP_CONTRIBUTIONS_LINE_21 = AmountKind.declare(
    CATALOG, "ns428_cpp_contributions_line_21", non_negative=True
)
"""CPP or QPP contributions, NS428 line 21 and line 58240 "Amount from line 30800 of your return": a
copy of Schedule 8 line 25, the CPP base contributions on the return."""

NS428_QPP_CONTRIBUTIONS_LINE_22 = AmountKind.declare(
    CATALOG, "ns428_qpp_contributions_line_22", non_negative=True
)
"""Quebec Pension Plan contributions, NS428 line 22 "Amount from line 31000 of your return": a
record total of the T1's export (`ca/self_employment_cpp_qpp_contributions_line_31000`), 0 for a
salary-only caller."""

NS428_EI_PREMIUMS_LINE_23 = AmountKind.declare(
    CATALOG, "ns428_ei_premiums_line_23", non_negative=True
)
"""EI premiums credit amount, NS428 line 23 (line 58300) "Amount from line 31200 of your return": a
copy of T2204 line 16, the EI premiums credit amount."""

NS428_EI_PREMIUMS_LINE_24 = AmountKind.declare(
    CATALOG, "ns428_ei_premiums_line_24", non_negative=True
)
"""Employment insurance premiums, NS428 line 24 "Amount from line 31217 of your return": a record
total of the T1's export (`ca/ei_premiums_on_self_employment_line_31217`), 0 for a salary-only
caller."""

NS428_CPP_EI_AND_OTHER_LINE_25 = AmountKind.declare(
    CATALOG, "ns428_cpp_ei_and_other_line_25", non_negative=True
)
"""CPP or QPP, EI and other credit amounts, NS428 line 25 "Add lines 21 to 24.": the sum of the CPP
or QPP contributions, the QPP contributions and the EI premiums on lines 21 to 24."""

NS428_CREDITS_SUBTOTAL_LINE_26 = AmountKind.declare(
    CATALOG, "ns428_credits_subtotal_line_26", non_negative=True
)
"""Nova Scotia credits subtotal, NS428 line 26 "Line 20 plus line 25": line 20, a copy of line 19,
plus line 25, read by the next line of the credits."""

NS428_PENSION_INCOME_AMOUNT = AmountKind.declare(
    CATALOG, "ns428_pension_income_amount", non_negative=True
)
"""Pension income amount, NS428 line 27 "Line 27 and line 58360: Pension income amount (maximum
$1,173)": the amount the filer claims, a caller input that is read as 0 when it is left out; the
line 27 step checks it against the printed maximum."""

NS428_PENSION_INCOME_AMOUNT_MAXIMUM = AmountKind.declare(
    CATALOG, "ns428_pension_income_amount_maximum", non_negative=True
)
"""Pension income amount maximum, printed on NS428 line 27 "(maximum $1,173)": the printed maximum,
from the `ca-ns/pension_income_amount_maximum` dataset; the bound line 27 cannot pass."""

NS428_PENSION_INCOME_AMOUNT_CHECKED_LINE_27 = AmountKind.declare(
    CATALOG, "ns428_pension_income_amount_checked_line_27", non_negative=True
)
"""Pension income amount, NS428 line 27 "Line 27 and line 58360: Pension income amount (maximum
$1,173)": the entered amount, passed on unchanged when it is at most the printed maximum, read as 0
when left out; above the maximum it is refused, not capped."""

NS428_CREDITS_SUBTOTAL_LINE_29 = AmountKind.declare(
    CATALOG, "ns428_credits_subtotal_line_29", non_negative=True
)
"""Nova Scotia credits subtotal, NS428 line 29 "Add lines 26 to 28.": line 26 plus the checked
pension income amount of line 27, line 28 (the caregiver amount) not being built."""

NS428_CREDITS_SUBTOTAL_LINE_32 = AmountKind.declare(
    CATALOG, "ns428_credits_subtotal_line_32", non_negative=True
)
"""Nova Scotia credits subtotal, NS428 line 32 "Add lines 29 to 31.": line 29, lines 30 and 31 (the
disability amounts) not being built."""

NS428_STUDENT_LOAN_INTEREST_LINE_33 = AmountKind.declare(
    CATALOG, "ns428_student_loan_interest_line_33", non_negative=True
)
"""Interest paid on student loans, NS428 line 33 (line 58520) "Interest paid on your student loans
(amount from line 31900 of your return)": a record total of the T1's export
(`ca/student_loan_interest_line_31900`), 0 for a salary-only caller."""

NS428_AMOUNTS_TRANSFERRED_FROM_SPOUSE_LINE_36 = AmountKind.declare(
    CATALOG, "ns428_amounts_transferred_from_spouse_line_36", non_negative=True
)
"""Amounts transferred from your spouse or common-law partner, NS428 line 36 and line 58640 "Line 36
and line 58640: Amounts transferred from your spouse or common-law partner (attach Schedule
NS(S2))": a record total of Schedule NS(S2) line 12, 0 when no spouse figures are given."""

NS428_S2_PARTNER_AGE_65_OR_OLDER = CountKind.declare(
    CATALOG, "ns428_s2_partner_age_65_or_older", non_negative=True
)
"""The spouse or common-law partner aged 65 or older at the end of the year, read from the T1's
`ca/partner_age_65_or_older` (worked out once there from their year of birth) for Schedule NS(S2)
line 1, "Age amount (if your spouse or common-law partner was born in 1960 or earlier)": 1 or 0,
blank when their year is blank."""

NS428_S2_AGE_AMOUNT_LINE_1_INPUT = AmountKind.declare(
    CATALOG, "ns428_s2_age_amount_line_1_input", non_negative=True
)
"""Schedule NS(S2) line 1 and line 59020 "Enter the amount from line 58080 of their Form NS428": the
spouse's age amount as entered, an input read as 0 when left out; line 1 counts it only when they
were born in 1960 or earlier."""

NS428_S2_AGE_AMOUNT_LINE_1 = AmountKind.declare(
    CATALOG, "ns428_s2_age_amount_line_1", non_negative=True
)
"""Schedule NS(S2) line 1 and line 59020 "Age amount (if your spouse or common-law partner was born
in 1960 or earlier): Enter the amount from line 58080 of their Form NS428": the entered amount when
their year of birth shows 65 or older, 0 otherwise."""

NS428_S2_PENSION_INCOME_AMOUNT_LINE_2 = AmountKind.declare(
    CATALOG, "ns428_s2_pension_income_amount_line_2", non_negative=True
)
"""Schedule NS(S2) line 2 and line 59050 "Enter the amount from line 58360 of their Form NS428.
(maximum $1,173)": the spouse's pension income amount as entered, an input read as 0 when left out;
the line 2 step checks it against the printed maximum."""

NS428_S2_PENSION_INCOME_AMOUNT_MAXIMUM_LINE_2 = AmountKind.declare(
    CATALOG, "ns428_s2_pension_income_amount_maximum_line_2", non_negative=True
)
"""Schedule NS(S2) line 2 "(maximum $1,173)": the printed maximum, from the
`ca-ns/s2_pension_income_amount_maximum` dataset; the bound line 2 cannot pass."""

NS428_S2_PENSION_INCOME_AMOUNT_CHECKED_LINE_2 = AmountKind.declare(
    CATALOG, "ns428_s2_pension_income_amount_checked_line_2", non_negative=True
)
"""Schedule NS(S2) line 2 and line 59050 "Enter the amount from line 58360 of their Form NS428.
(maximum $1,173)": the entered amount, passed on unchanged when it is at most the printed maximum, 0
when left out; above the maximum it is refused, not capped."""

NS428_S2_DISABILITY_AMOUNT_LINE_3 = AmountKind.declare(
    CATALOG, "ns428_s2_disability_amount_line_3", non_negative=True
)
"""Schedule NS(S2) line 3 and line 59070 "Enter the amount from line 58440 of their Form NS428": the
spouse's disability amount, an input read as 0 when left out."""

NS428_S2_TUITION_AMOUNT_LINE_4 = AmountKind.declare(
    CATALOG, "ns428_s2_tuition_amount_line_4", non_negative=True
)
"""Schedule NS(S2) line 4 and line 59090 "Enter the provincial amount designated to you from their
forms T2202, TL11A, or TL11C": the tuition and education amounts, an input read as 0 when left
out."""

NS428_S2_TRANSFERABLE_AMOUNTS_LINE_5 = AmountKind.declare(
    CATALOG, "ns428_s2_transferable_amounts_line_5", non_negative=True
)
"""Schedule NS(S2) line 5 "Add lines 1 to 4.": the spouse's age amount, pension income amount (after
its maximum check), disability amount and tuition and education amounts."""

NS428_S2_TRANSFERABLE_AMOUNTS_CHECKED_LINE_5 = AmountKind.declare(
    CATALOG, "ns428_s2_transferable_amounts_checked_line_5", non_negative=True
)
"""Schedule NS(S2) line 5, passed on unchanged once their line 26000 or their Form NS428 line 8 is
given: line 5 above 0 with both left out is refused. Not a line of the form."""

NS428_S2_SPOUSE_TAXABLE_INCOME_LINE_6_INPUT = AmountKind.declare(
    CATALOG, "ns428_s2_spouse_taxable_income_line_6_input", non_negative=True
)
"""Schedule NS(S2) line 6 "Enter the amount from line 26000 of their return on line 6 if it is
$30,507 or less": their taxable income, an input read as blank when left out."""

NS428_S2_SPOUSE_TAX_LINE_6_INPUT = AmountKind.declare(
    CATALOG, "ns428_s2_spouse_tax_line_6_input", non_negative=True
)
"""Schedule NS(S2) line 6 "Amount from line 8 of their Form NS428 divided by 8.79%": their line 8,
an input read as blank when left out."""

NS428_S2_SPOUSE_INCOME_LINE_6 = AmountKind.declare(
    CATALOG, "ns428_s2_spouse_income_line_6", non_negative=True
)
"""Schedule NS(S2) line 6 "Enter the amount from line 26000 of their return on line 6 if it is
$30,507 or less. If it is more than $30,507, enter the result of the following calculation: Amount
from line 8 of their Form NS428 divided by 8.79%": their taxable income up to the threshold, above
it their line 8 divided by the rate."""

NS428_S2_LINE_7_INPUT = AmountKind.declare(CATALOG, "ns428_s2_line_7_input", non_negative=True)
"""Schedule NS(S2) line 7 "Amount from line 58040 of their Form NS428": an input read as blank when
left out."""

NS428_S2_LINE_8_INPUT = AmountKind.declare(CATALOG, "ns428_s2_line_8_input", non_negative=True)
"""Schedule NS(S2) line 8 "Amount from line 25 of their Form NS428": an input read as blank when
left out."""

NS428_S2_LINE_9_INPUT = AmountKind.declare(CATALOG, "ns428_s2_line_9_input", non_negative=True)
"""Schedule NS(S2) line 9 "Amount from line 58560 of their Form NS428": an input read as blank when
left out."""

NS428_S2_LINE_7_CHECKED = AmountKind.declare(CATALOG, "ns428_s2_line_7_checked", non_negative=True)
"""Schedule NS(S2) line 7, passed on unchanged once given: left blank while line 5 is above 0 it is
refused, 0 when line 5 is 0. Not a line of the form."""

NS428_S2_LINE_8_CHECKED = AmountKind.declare(CATALOG, "ns428_s2_line_8_checked", non_negative=True)
"""Schedule NS(S2) line 8, passed on unchanged once given: left blank while line 5 is above 0 it is
refused, 0 when line 5 is 0. Not a line of the form."""

NS428_S2_LINE_9_CHECKED = AmountKind.declare(CATALOG, "ns428_s2_line_9_checked", non_negative=True)
"""Schedule NS(S2) line 9, passed on unchanged once given: left blank while line 5 is above 0 it is
refused, 0 when line 5 is 0. Not a line of the form."""

NS428_S2_DEDUCTIONS_LINE_10 = AmountKind.declare(
    CATALOG, "ns428_s2_deductions_line_10", non_negative=True
)
"""Schedule NS(S2) line 10 "Add lines 7 to 9.": the sum of lines 7, 8 and 9."""

NS428_S2_ADJUSTED_INCOME_LINE_11 = AmountKind.declare(
    CATALOG, "ns428_s2_adjusted_income_line_11", non_negative=True
)
"""Schedule NS(S2) line 11 and line 59120 "Line 6 minus line 10 (if negative, enter "0")": the
spouse's adjusted taxable income, not below zero."""

NS428_S2_UNUSED_AMOUNTS = AmountKind.declare(CATALOG, "ns428_s2_unused_amounts", non_negative=True)
"""Schedule NS(S2) line 12 "Line 5 minus line 11 (if negative, enter "0")": line 5 less line 11, not
below zero, before the separation rule. Not a line of the form."""

NS428_S2_NOT_SEPARATED_90_DAYS = CountKind.declare(
    CATALOG, "ns428_s2_not_separated_90_days", non_negative=True
)
"""Schedule NS(S2) "You can claim these amounts if you are eligible to claim the equivalent federal
amounts on your federal Schedule 2": the federal schedule's checked answer on separation for 90 days
or more including December 31, 1 when not separated and 0 when separated, which line 12 is counted
by. Not a line of the form."""

NS428_S2_AMOUNTS_TRANSFERRED_LINE_12 = AmountKind.declare(
    CATALOG, "ns428_s2_amounts_transferred_line_12", non_negative=True
)
"""Schedule NS(S2) line 12 "Line 5 minus line 11 (if negative, enter "0") Enter this amount on line
58640 of your Form NS428": the amounts transferred from the spouse, not below zero; the form's
export, read by NS428 line 36."""

NS428_CREDITS_SUBTOTAL_LINE_37 = AmountKind.declare(
    CATALOG, "ns428_credits_subtotal_line_37", non_negative=True
)
"""Nova Scotia credits subtotal, NS428 line 37 "Add lines 32 to 36.": line 32 plus line 33 and line
36, lines 34 and 35 (tuition and the child or grandchild transfer) not being built."""

NS428_MEDICAL_EXPENSES_LINE_38 = AmountKind.declare(
    CATALOG, "ns428_medical_expenses_line_38", non_negative=True
)
"""Medical expenses, NS428 line 38 (line 58689) "Amount from line 33099 of your return": a record
total of the T1's export (`ca/medical_expenses_line_33099`), 0 for a salary-only caller."""

NS428_NET_INCOME_LINE_39 = AmountKind.declare(
    CATALOG, "ns428_net_income_line_39", non_negative=True
)
"""Net income, NS428 line 39 "Amount from line 23600 of your return": a record total of the T1's
net income, line 23600 as the T1 floors it."""

NS428_MEDICAL_EXPENSES_RATE_AMOUNT_LINE_41 = AmountKind.declare(
    CATALOG, "ns428_medical_expenses_rate_amount_line_41", non_negative=True
)
"""Medical expenses threshold, NS428 line 41 "Line 39 multiplied by the percentage from line 40 =":
line 39 times the 3% of line 40."""

NS428_MEDICAL_EXPENSES_LIMITED_AMOUNT_LINE_42 = AmountKind.declare(
    CATALOG, "ns428_medical_expenses_limited_amount_line_42", non_negative=True
)
"""Medical expenses threshold, limited, NS428 line 42 "Enter whichever is less: $1,637 or the amount
on line 41.": the lesser of the printed ceiling and line 41."""

NS428_MEDICAL_EXPENSES_OVER_LIMIT_LINE_43 = AmountKind.declare(
    CATALOG, "ns428_medical_expenses_over_limit_line_43", non_negative=True
)
"""Medical expenses over the limit, NS428 line 43 "Line 38 minus line 42 (if negative, enter "0")
=": line 38 minus line 42, never below 0; a blank line 38 is read as 0."""

NS428_MEDICAL_EXPENSES_LINE_45 = AmountKind.declare(
    CATALOG, "ns428_medical_expenses_line_45", non_negative=True
)
"""Medical expenses, NS428 line 45 (line 58769) "Line 43 plus line 44 =": line 43, line 44 (the
allowable amount for other dependants) not being built."""

NS428_CREDITS_TOTAL_LINE_46 = AmountKind.declare(
    CATALOG, "ns428_credits_total_line_46", non_negative=True
)
"""Nova Scotia credits total, NS428 line 46 (line 58800) "Line 37 plus line 45 =": the credits
subtotal of line 37 plus the medical expense amount of line 45."""

NS428_CREDITS_AT_RATE_LINE_48 = AmountKind.declare(
    CATALOG, "ns428_credits_at_rate_line_48", non_negative=True
)
"""Nova Scotia credits at the credit rate, NS428 line 48 (line 58840) "Line 46 multiplied by the
percentage from line 47 =": line 46 multiplied by the 8.79% of line 47, rounded half-up to the
cent."""

NS428_DONATIONS_AMOUNT_LINE_49 = AmountKind.declare(
    CATALOG, "ns428_donations_amount_line_49", non_negative=True
)
"""Donations amount, NS428 line 49 box A "Amount from line 13 of your federal Schedule 9": the
amount, a record total of Schedule 9's export (`ca/schedule_9.donations_and_gifts_line_13`), 0 for a
salary-only caller."""

NS428_DONATIONS_CREDIT_AT_RATE_LINE_49 = AmountKind.declare(
    CATALOG, "ns428_donations_credit_at_rate_line_49", non_negative=True
)
"""Donations credit at 8.79%, NS428 line 49 box B "Amount from line 13 of your federal Schedule 9
multiplied by 8.79% =": the Schedule 9 amount times 8.79%; a blank amount is read as 0."""

NS428_DONATIONS_AMOUNT_LINE_50 = AmountKind.declare(
    CATALOG, "ns428_donations_amount_line_50", non_negative=True
)
"""Donations amount, NS428 line 50 box A "Amount from line 14 of your federal Schedule 9": the
amount, a record total of Schedule 9's export (`ca/schedule_9.donations_and_gifts_line_14`), 0 for a
salary-only caller."""

NS428_DONATIONS_CREDIT_AT_RATE_LINE_50 = AmountKind.declare(
    CATALOG, "ns428_donations_credit_at_rate_line_50", non_negative=True
)
"""Donations credit at 21%, NS428 line 50 box B "Amount from line 14 of your federal Schedule 9
multiplied by 21% =": the Schedule 9 amount times 21%; a blank amount is read as 0."""

NS428_DONATIONS_CREDIT_LINE_51 = AmountKind.declare(
    CATALOG, "ns428_donations_credit_line_51", non_negative=True
)
"""Donations and gifts credit, NS428 line 51 (58969) "Line 51 and 58969: Line 49 plus line 50 =":
line 49 plus line 50; line 52 reads it."""

NS428_NON_REFUNDABLE_CREDITS_LINE_52 = AmountKind.declare(
    CATALOG, "ns428_non_refundable_credits_line_52", non_negative=True
)
"""Nova Scotia non-refundable tax credits, NS428 line 52 (line 61500) "Line 48 plus line 51 Enter
this amount on line 56. Nova Scotia non-refundable tax credits =" (as CRA's PDF prints it; its text
version misprints the line): line 48 plus line 51, read by line 56."""

NS428_TAX_ON_SPLIT_INCOME_LINE_54 = AmountKind.declare(
    CATALOG, "ns428_tax_on_split_income_line_54", non_negative=True
)
"""Nova Scotia tax on split income, NS428 line 54 and line 61510 "Nova Scotia tax on split income
(complete Form T1206)": an optional input that a salary-only caller leaves out, read as blank."""

NS428_TAX_LINE_55 = AmountKind.declare(CATALOG, "ns428_tax_line_55", non_negative=True)
"""Nova Scotia tax, NS428 line 55 "Line 53 plus line 54": the tax on taxable income (line 53, a copy
of line 8) plus the tax on split income, a blank line 54 read as 0."""

NS428_DIVIDEND_TAX_CREDIT_LINE_57 = AmountKind.declare(
    CATALOG, "ns428_dividend_tax_credit_line_57", non_negative=True
)
"""Nova Scotia dividend tax credit, NS428 line 57 and line 61520 "Nova Scotia dividend tax credit
(use Worksheet NS428)": one optional input, as the filer gives it; Worksheet NS428 is not built."""

NS428_MINIMUM_TAX_CARRYOVER_AMOUNT_LINE_58 = AmountKind.declare(
    CATALOG, "ns428_minimum_tax_carryover_amount_line_58", non_negative=True
)
"""Nova Scotia minimum tax carryover amount, NS428 line 58 (line 61540) "Amount from line 40427 of
your return": the amount from line 40427 of the T1 return, a record total of the T1's export
(`ca/minimum_tax_carryover_line_40427`), 0 for a salary-only caller."""

NS428_MINIMUM_TAX_CARRYOVER_LINE_58 = AmountKind.declare(
    CATALOG, "ns428_minimum_tax_carryover_line_58", non_negative=True
)
"""Nova Scotia minimum tax carryover, NS428 line 58 "Amount from line 40427 of your return
multiplied by 57.5% =": the amount from line 40427 multiplied by 57.5%."""

NS428_CREDITS_SUBTOTAL_LINE_59 = AmountKind.declare(
    CATALOG, "ns428_credits_subtotal_line_59", non_negative=True
)
"""Nova Scotia credits subtotal, NS428 line 59 "Add lines 56 to 58.": line 56 (a copy of line 52)
plus the dividend tax credit (line 57, a blank read as 0) plus the minimum tax carryover (line
58)."""

NS428_TAX_LINE_60 = AmountKind.declare(CATALOG, "ns428_tax_line_60", non_negative=True)
"""Nova Scotia tax after the credits, NS428 line 60 "Line 55 minus line 59 (if negative, enter
"0")": line 55 less line 59, not below zero."""

NS428_MINIMUM_TAX_T691_AMOUNT_LINE_61 = AmountKind.declare(
    CATALOG, "ns428_minimum_tax_t691_amount_line_61", non_negative=True
)
"""Nova Scotia additional tax amount, NS428 line 61 "Amount from line 14 of Part 7 of Form T691":
the amount from Form T691, a record total of the T691's export
(`ca/t691_additional_taxes_for_minimum_tax_carryover_line_14`), 0 for a salary-only caller."""

NS428_MINIMUM_TAX_ADDITIONAL_LINE_61 = AmountKind.declare(
    CATALOG, "ns428_minimum_tax_additional_line_61", non_negative=True
)
"""Nova Scotia additional tax for minimum tax purposes, NS428 line 61 "Amount from line 14 of Part 7
of Form T691 multiplied by 57.5%": the amount from Form T691 multiplied by 57.5%."""

NS428_TAX_LINE_62 = AmountKind.declare(CATALOG, "ns428_tax_line_62", non_negative=True)
"""Nova Scotia tax, NS428 line 62 "Line 60 plus line 61": line 60 plus the additional tax for
minimum tax purposes."""

NS428_PROVINCIAL_FOREIGN_TAX_CREDIT_LINE_63 = AmountKind.declare(
    CATALOG, "ns428_provincial_foreign_tax_credit_line_63", non_negative=True
)
"""Provincial foreign tax credit, NS428 line 63 "Provincial foreign tax credit (complete Form
T2036)": an optional input that a salary-only caller leaves out, read as blank."""

NS428_TAX_AFTER_CREDITS_LINE_64 = AmountKind.declare(
    CATALOG, "ns428_tax_after_credits_line_64", non_negative=True
)
"""Nova Scotia tax after the foreign tax credit, NS428 line 64 "Line 62 minus line 63 (if negative,
enter "0")": line 62 less the provincial foreign tax credit, not below zero; line 77 reads it."""

NS428_NET_INCOME_LINE_65 = AmountKind.declare(
    CATALOG, "ns428_net_income_line_65", non_negative=False
)
"""Net income, NS428 line 65 column 1 "Net income from line 23600 of the return (or the amount you
would have entered if the instructions on line 23600 said "if negative, show in brackets")": a
record total of the T1's net income before its floor, so it can be negative. Column 2 (your spouse
or common-law partner) is `NS428_SPOUSE_NET_INCOME`, the total that line 12 already makes."""

NS428_UCCB_REPAYMENT_LINE_21300 = AmountKind.declare(
    CATALOG, "ns428_uccb_repayment_line_21300", non_negative=True
)
"""NS428 line 66, the part from T1 line 21300 (UCCB repayment): a record total of the T1's line."""

NS428_RDSP_INCOME_REPAYMENT_LINE_23200 = AmountKind.declare(
    CATALOG, "ns428_rdsp_income_repayment_line_23200", non_negative=True
)
"""NS428 line 66, the RDSP income repayment included on T1 line 23200: a record total of the T1's
line."""

NS428_UCCB_RDSP_REPAYMENTS_LINE_66 = AmountKind.declare(
    CATALOG, "ns428_uccb_rdsp_repayments_line_66", non_negative=True
)
"""UCCB and RDSP repayments, NS428 line 66 "Total of the universal child care benefit (UCCB)
repayment (line 21300 of the return) and the registered disability savings plan (RDSP) income
repayment (included on line 23200 of the return)": the sum of the two T1 lines, 0 for a salary-only
filer."""

NS428_FAMILY_INCOME_LINE_67 = AmountKind.declare(
    CATALOG, "ns428_family_income_line_67", non_negative=False
)
"""NS428 line 67 "Line 65 plus line 66": the net income plus the UCCB and RDSP repayments. Line 65
can be negative, so the kind is signed."""

NS428_UCCB_INCOME_LINE_11700 = AmountKind.declare(
    CATALOG, "ns428_uccb_income_line_11700", non_negative=True
)
"""NS428 line 68, the part from T1 line 11700 (UCCB income): a record total of the T1's line."""

NS428_RDSP_INCOME_LINE_12500 = AmountKind.declare(
    CATALOG, "ns428_rdsp_income_line_12500", non_negative=True
)
"""NS428 line 68, the part from T1 line 12500 (RDSP income): a record total of the T1's line."""

NS428_UCCB_RDSP_INCOME_LINE_68 = AmountKind.declare(
    CATALOG, "ns428_uccb_rdsp_income_line_68", non_negative=True
)
"""UCCB and RDSP income, NS428 line 68 "Total of the UCCB income (line 11700 of the return) and the
RDSP income (line 12500 of the return)": the sum of the two T1 lines, 0 for a salary-only filer."""

NS428_FAMILY_INCOME_LESS_UCCB_RDSP_LINE_69 = AmountKind.declare(
    CATALOG, "ns428_family_income_less_uccb_rdsp_line_69", non_negative=True
)
"""NS428 line 69 "Line 67 minus line 68 (if negative, enter "0")", column 1. Line 70 adds columns 1
and 2 (`NS428_ADJUSTED_FAMILY_INCOME_LINE_70`)."""

NS428_UCCB_REPAYMENT_LINE_21300_COLUMN_2 = AmountKind.declare(
    CATALOG, "ns428_uccb_repayment_line_21300_column_2", non_negative=True
)
"""NS428 line 66 column 2 "Your spouse or common-law partner", the part from line 21300 (UCCB
repayment): an optional input, as the partner's return is not ours.

Not triggered when it is left out: it is blank, and the column 2 total reads it as 0."""

NS428_RDSP_INCOME_REPAYMENT_LINE_23200_COLUMN_2 = AmountKind.declare(
    CATALOG, "ns428_rdsp_income_repayment_line_23200_column_2", non_negative=True
)
"""NS428 line 66 column 2 "Your spouse or common-law partner", the RDSP income repayment included
on line 23200: an optional input, as the partner's return is not ours.

Not triggered when it is left out: it is blank, and the column 2 total reads it as 0."""

NS428_SPOUSE_UCCB_RDSP_REPAYMENTS_LINE_66 = AmountKind.declare(
    CATALOG, "ns428_spouse_uccb_rdsp_repayments_line_66", non_negative=True
)
"""UCCB and RDSP repayments, NS428 line 66 column 2 "Your spouse or common-law partner" "Total of
the universal child care benefit (UCCB) repayment (line 21300 of the return) and the registered
disability savings plan (RDSP) income repayment (included on line 23200 of the return)": the sum of
the two partner inputs, each left out read as 0."""

NS428_SPOUSE_FAMILY_INCOME_LINE_67 = AmountKind.declare(
    CATALOG, "ns428_spouse_family_income_line_67", non_negative=False
)
"""NS428 line 67 column 2 "Your spouse or common-law partner" "Line 65 plus line 66": the partner's
net income plus the partner's UCCB and RDSP repayments. Signed like line 65; a missing partner
net income is read as 0."""

NS428_UCCB_INCOME_LINE_11700_COLUMN_2 = AmountKind.declare(
    CATALOG, "ns428_uccb_income_line_11700_column_2", non_negative=True
)
"""NS428 line 68 column 2 "Your spouse or common-law partner", the part from line 11700 (UCCB
income): an optional input, as the partner's return is not ours.

Not triggered when it is left out: it is blank, and the column 2 total reads it as 0."""

NS428_RDSP_INCOME_LINE_12500_COLUMN_2 = AmountKind.declare(
    CATALOG, "ns428_rdsp_income_line_12500_column_2", non_negative=True
)
"""NS428 line 68 column 2 "Your spouse or common-law partner", the part from line 12500 (RDSP
income): an optional input, as the partner's return is not ours.

Not triggered when it is left out: it is blank, and the column 2 total reads it as 0."""

NS428_SPOUSE_UCCB_RDSP_INCOME_LINE_68 = AmountKind.declare(
    CATALOG, "ns428_spouse_uccb_rdsp_income_line_68", non_negative=True
)
"""UCCB and RDSP income, NS428 line 68 column 2 "Your spouse or common-law partner" "Total of the
UCCB income (line 11700 of the return) and the RDSP income (line 12500 of the return)": the sum of
the two partner inputs, each left out read as 0."""

NS428_SPOUSE_FAMILY_INCOME_LESS_UCCB_RDSP_LINE_69 = AmountKind.declare(
    CATALOG, "ns428_spouse_family_income_less_uccb_rdsp_line_69", non_negative=True
)
"""NS428 line 69 column 2 "Your spouse or common-law partner" "Line 67 minus line 68 (if negative,
enter "0")".

Not triggered without a partner: it is 0, and line 70 adds it."""

NS428_ADJUSTED_FAMILY_INCOME_LINE_70 = AmountKind.declare(
    CATALOG, "ns428_adjusted_family_income_line_70", non_negative=True
)
"""Adjusted family income, NS428 line 70 "Add the amounts from line 69 of columns 1 and 2. Enter
this amount on line 79": line 69 of column 1 plus line 69 of column 2, which is 0 when no partner is
given. Line 79 is a copy of it and line 81 reads it."""

LOW_INCOME_REDUCTION_BASIC = AmountKind.declare(
    CATALOG, "low_income_reduction_basic", non_negative=True
)
"""Basic reduction, NS428 line 71 and line 61950 "Basic reduction Claim $300": the printed $300,
claimed whole."""

NS428_SPOUSE_OR_COMMON_LAW_PARTNER_ON_DECEMBER_31 = CountKind.declare(
    CATALOG, "ns428_spouse_or_common_law_partner_on_december_31", non_negative=True
)
"""Spouse or common-law partner on December 31, read from the T1's checked answer
(`ca/spouse_or_common_law_partner_on_december_31_checked`) for NS428 line 72: 1 or 0."""

LOW_INCOME_REDUCTION_SPOUSE = AmountKind.declare(
    CATALOG, "low_income_reduction_spouse", non_negative=True
)
"""Reduction for spouse or common-law partner, NS428 line 72 and line 61970 "Reduction for spouse or
common-law partner Claim $300": the printed $300, the amount claimed with a partner."""

NS428_LOW_INCOME_REDUCTION_SPOUSE_LINE_72 = AmountKind.declare(
    CATALOG, "ns428_low_income_reduction_spouse_line_72", non_negative=True
)
"""NS428 line 72 "Reduction for spouse or common-law partner Claim $300": the printed $300 where the
filer had a spouse or common-law partner on December 31, 0.00 where not."""

NS428_LOW_INCOME_REDUCTION_DEPENDANT_BEFORE_CHECK_LINE_73 = AmountKind.declare(
    CATALOG, "ns428_low_income_reduction_dependant_before_check_line_73", non_negative=True
)
"""The printed $300 of NS428 line 73 where an amount is claimed on line 58160 (line 16 above 0),
before the check against line 72; 0.00 where line 16 is 0.00 or blank, which is no claim."""

NS428_LOW_INCOME_REDUCTION_DEPENDANT_MOST_LINE_73 = AmountKind.declare(
    CATALOG, "ns428_low_income_reduction_dependant_most_line_73", non_negative=True
)
"""The most NS428 line 73 may be: the figure before the check less line 72, not below 0, so 0 where
line 72 is claimed. The form says the amount cannot be claimed if line 72 is."""

NS428_LOW_INCOME_REDUCTION_DEPENDANT_LINE_73 = AmountKind.declare(
    CATALOG, "ns428_low_income_reduction_dependant_line_73", non_negative=True
)
"""NS428 line 73 and line 61990 "Reduction for an eligible dependant claimed on line 58160 Claim
$300": the printed $300 where an amount is claimed on line 58160; 0.00 where none is."""

NS428_LOW_INCOME_REDUCTION_LINE_74_BEFORE_MAXIMUM = AmountKind.declare(
    CATALOG, "ns428_low_income_reduction_line_74_before_maximum", non_negative=True
)
"""NS428 line 74 "Add lines 71 to 73" before the printed maximum: lines 71, 72 and 73 added."""

NS428_LOW_INCOME_REDUCTION_LINE_74 = AmountKind.declare(
    CATALOG, "ns428_low_income_reduction_line_74", non_negative=True
)
"""NS428 line 74 "Add lines 71 to 73. (maximum $600)": lines 71 to 73 added, not more than the
printed $600."""

NS428_DEPENDENT_CHILDREN_NUMBER_LINE_75 = CountKind.declare(
    CATALOG, "ns428_dependent_children_number_line_75", non_negative=True
)
"""Number of dependent children, NS428 line 75 box A "Number of dependent children (do not include a
child claimed on line 73) Line 60999": the number as the filer gives it, an optional input; left
out, it is 0."""

NS428_DEPENDENT_CHILDREN_AMOUNT_LINE_75 = AmountKind.declare(
    CATALOG, "dependent_children_amount_line_75", non_negative=True
)
"""Amount for each dependent child, NS428 line 75 "multiplied by $165 =": the printed $165, from the
`ca-ns/dependent_children_amount_line_75` dataset."""

NS428_DEPENDENT_CHILDREN_REDUCTION_LINE_75 = AmountKind.declare(
    CATALOG, "ns428_dependent_children_reduction_line_75", non_negative=True
)
"""Reduction for dependent children, NS428 line 75 box B "Number of dependent children Line 60999
multiplied by $165 =": the number in box A times $165, rounded to the cent; line 76 adds it."""

NS428_LOW_INCOME_REDUCTION_LINE_76 = AmountKind.declare(
    CATALOG, "ns428_low_income_reduction_line_76", non_negative=True
)
"""NS428 line 76 "Line 74 plus line 75": the reduction of line 74 plus the reduction for dependent
children. Line 78 is a copy of it and has no step; the age gate reads it."""

NS428_AGE_19_OR_OLDER = CountKind.declare(CATALOG, "ns428_age_19_or_older", non_negative=True)
"""Aged 19 or older, or with a spouse or common-law partner, or a parent, for the low-income tax
reduction (NS428 lines 65 to 85): the T1's `ca/age_19_or_older` flag, 1 or 0; blank when the year
of birth is blank, and the reduction is then claimed in full. Not a line of the form."""

NS428_LOW_INCOME_REDUCTION_CAN_CLAIM = CountKind.declare(
    CATALOG, "ns428_low_income_reduction_can_claim", non_negative=True
)
"""1 when the filer can claim the low-income tax reduction (aged 19 or older, or with a spouse or
common-law partner, or a parent: the guide 5003-PC's conditions), else 0, from the
`ca-ns/low_income_reduction_conditions` dataset. Not a line of the form."""

NS428_SPOUSE_CLAIMING_REDUCTION = CountKind.declare(
    CATALOG, "ns428_spouse_claiming_reduction", non_negative=True
)
"""Spouse or common-law partner claiming the low-income tax reduction, NS428 lines 65 to 85, guide
5003-PC "If you had a spouse or common-law partner on December 31, 2025, you and your spouse or
common-law partner need to decide who will claim the low-income tax reduction": the filer's answer,
1 for yes (the partner is claiming it) and 0 for no, an optional input; read as blank when left
out."""

NS428_SPOUSE_CLAIMING_REDUCTION_CHECKED = CountKind.declare(
    CATALOG, "ns428_spouse_claiming_reduction_checked", non_negative=True
)
"""Spouse or common-law partner claiming the low-income tax reduction, checked, NS428 lines 65 to
85: the answer with a blank read as 0, refused above 1."""

NS428_CONFINED_TO_INSTITUTION_LINE_78 = CountKind.declare(
    CATALOG, "ns428_confined_to_institution_line_78", non_negative=True
)
"""Confined to a prison or a similar institution, NS428 lines 65 to 85, guide 5003-PC "You cannot
claim the tax reduction if, on December 31, 2025, you were confined to a prison or a similar
institution for a total of more than six months during 2025": the filer's answer, 1 for yes and 0
for no, an optional input; read as blank when left out."""

NS428_CONFINED_TO_INSTITUTION_LINE_78_CHECKED = CountKind.declare(
    CATALOG, "ns428_confined_to_institution_line_78_checked", non_negative=True
)
"""Confined to a prison or a similar institution, checked, NS428 lines 65 to 85: the answer with a
blank read as 0, refused above 1."""

NS428_LOW_INCOME_REDUCTION_EXCLUSIONS_COUNT = CountKind.declare(
    CATALOG, "ns428_low_income_reduction_exclusions_count", non_negative=True
)
"""Low-income tax reduction multiplier, NS428 lines 65 to 85: 0 when the partner is claiming the
reduction, the filer was confined to a prison or cannot claim it, else 1, from the
`ca-ns/low_income_reduction_exclusions` dataset. Not a line of the form."""

NS428_LOW_INCOME_REDUCTION_CLAIMABLE = AmountKind.declare(
    CATALOG, "ns428_low_income_reduction_claimable", non_negative=True
)
"""Line 76 for a filer who can claim the low-income tax reduction, whose partner is not claiming it
and who was not confined to a prison, else 0.00. Not a line of the form (line 78 is a plain copy of
line 76); line 84 reads it."""

LOW_INCOME_REDUCTION_BASE_AMOUNT = AmountKind.declare(
    CATALOG, "low_income_reduction_base_amount", non_negative=True
)
"""Base amount, NS428 line 80 "Base amount 15,000.00": the printed figure."""

NS428_LINE_81 = AmountKind.declare(CATALOG, "ns428_line_81", non_negative=True)
"""NS428 line 81 "Line 79 minus line 80 (if negative, enter "0")": the adjusted family income less
the base amount, not below 0."""

NS428_LINE_83 = AmountKind.declare(CATALOG, "ns428_line_83", non_negative=True)
"""NS428 line 83 "Line 81 multiplied by the percentage from line 82": line 81 times the printed 5%,
rounded to the cent."""

NS428_LOW_INCOME_REDUCTION_LINE_84 = AmountKind.declare(
    CATALOG, "ns428_low_income_reduction_line_84", non_negative=True
)
"""Nova Scotia low-income tax reduction, NS428 line 84 "Line 78 minus line 83 (if negative, enter
"0")"."""

NS428_TAX_LINE_85 = AmountKind.declare(CATALOG, "ns428_tax_line_85", non_negative=True)
"""NS428 line 85 "Line 77 minus line 84 (if negative, enter "0")": the tax after the foreign tax
credit (line 64) less the low-income tax reduction, not below 0."""

NS428_POLITICAL_CONTRIBUTIONS_LINE_86 = AmountKind.declare(
    CATALOG, "ns428_political_contributions_line_86", non_negative=True
)
"""NS428 line 86 "Total political contributions made in 2025 ... multiplied by 75% (maximum $750)":
the amount as the filer gives it, an optional input; a blank input is read as 0 by the step that
reads it."""

NS428_POLITICAL_CONTRIBUTION_CREDIT_MAXIMUM = AmountKind.declare(
    CATALOG, "ns428_political_contribution_credit_maximum", non_negative=True
)
"""Political contribution tax credit maximum, printed on NS428 line 86 "(maximum $750)": the
printed maximum, from the `ca-ns/political_contribution_credit_maximum` dataset; the bound line
86 cannot pass."""

NS428_POLITICAL_CONTRIBUTIONS_CREDIT_AT_RATE_LINE_86 = AmountKind.declare(
    CATALOG, "ns428_political_contributions_credit_at_rate_line_86", non_negative=True
)
"""NS428 line 86: the political contributions times the printed 75%, before the maximum check."""

NS428_POLITICAL_CONTRIBUTIONS_CREDIT_LINE_86 = AmountKind.declare(
    CATALOG, "ns428_political_contributions_credit_line_86", non_negative=True
)
"""Nova Scotia political contribution tax credit, NS428 line 86 "Total political contributions made
in 2025 ... multiplied by 75% (maximum $750)": the contributions times 75%, passed on unchanged
when at most the printed maximum; above it is refused, not capped."""

NS428_TAX_LINE_87 = AmountKind.declare(CATALOG, "ns428_tax_line_87", non_negative=True)
"""NS428 line 87 "Line 85 minus line 86 (if negative, enter \"0\")"."""

NS428_FOOD_BANK_DONATIONS_LINE_88 = AmountKind.declare(
    CATALOG, "ns428_food_bank_donations_line_88", non_negative=True
)
"""NS428 line 88 "Food bank tax credit for farmers ... multiplied by 25%": the amount as the filer
gives it, an optional input; a blank input is read as 0 by the step that reads it."""

NS428_FOOD_BANK_CREDIT_LINE_88 = AmountKind.declare(
    CATALOG, "ns428_food_bank_credit_line_88", non_negative=True
)
"""Food bank tax credit for farmers, NS428 line 88 "Food bank tax credit for farmers ... multiplied
by 25%": the entered amount times the printed 25%."""

NS428_TAX_LINE_89 = AmountKind.declare(CATALOG, "ns428_tax_line_89", non_negative=True)
"""NS428 line 89 "Line 87 minus line 88 (if negative, enter \"0\")"."""

NS428_LABOUR_SPONSORED_SHARES_COST_LINE_90 = AmountKind.declare(
    CATALOG, "ns428_labour_sponsored_shares_cost_line_90", non_negative=True
)
"""NS428 line 90 "Labour-sponsored venture capital tax credit: Cost of shares from Form NSLSV ...
multiplied by 20% (maximum $2,000)": the amount as the filer gives it, an optional input; a
blank input is read as 0 by the step that reads it."""

NS428_LABOUR_SPONSORED_CREDIT_MAXIMUM = AmountKind.declare(
    CATALOG, "ns428_labour_sponsored_credit_maximum", non_negative=True
)
"""Labour-sponsored venture capital tax credit maximum, printed on NS428 line 90 "(maximum
$2,000)": the printed maximum, from the `ca-ns/labour_sponsored_credit_maximum` dataset; the
bound line 90 cannot pass."""

NS428_LABOUR_SPONSORED_CREDIT_AT_RATE_LINE_90 = AmountKind.declare(
    CATALOG, "ns428_labour_sponsored_credit_at_rate_line_90", non_negative=True
)
"""NS428 line 90: the cost of shares times the printed 20%, before the maximum check."""

NS428_LABOUR_SPONSORED_CREDIT_LINE_90 = AmountKind.declare(
    CATALOG, "ns428_labour_sponsored_credit_line_90", non_negative=True
)
"""Labour-sponsored venture capital tax credit, NS428 line 90: the cost of shares times 20%, passed
on unchanged when at most the printed maximum; above it is refused, not capped."""

NS428_TAX_LINE_91 = AmountKind.declare(CATALOG, "ns428_tax_line_91", non_negative=True)
"""NS428 line 91 "Line 89 minus line 90 (if negative, enter \"0\")"."""

NS428_EQUITY_TAX_CREDIT_LINE_92 = AmountKind.declare(
    CATALOG, "ns428_equity_tax_credit_line_92", non_negative=True
)
"""NS428 line 92 "Equity tax credit (complete Form T1285)": the amount as the filer gives it, an
optional input; a blank input is read as 0 by the step that reads it."""

NS428_TAX_LINE_93 = AmountKind.declare(CATALOG, "ns428_tax_line_93", non_negative=True)
"""NS428 line 93 "Line 91 minus line 92 (if negative, enter \"0\")"."""

NS428_INNOVATION_EQUITY_TAX_CREDIT_LINE_94 = AmountKind.declare(
    CATALOG, "ns428_innovation_equity_tax_credit_line_94", non_negative=True
)
"""NS428 line 94 "Innovation equity tax credit (complete Form T225)": the amount as the filer gives
it, an optional input; a blank input is read as 0 by the step that reads it."""

NS428_TAX_LINE_95 = AmountKind.declare(CATALOG, "ns428_tax_line_95", non_negative=True)
"""NS428 line 95 "Line 93 minus line 94 (if negative, enter \"0\")"."""

NS428_VENTURE_CAPITAL_TAX_CREDIT_LINE_96 = AmountKind.declare(
    CATALOG, "ns428_venture_capital_tax_credit_line_96", non_negative=True
)
"""NS428 line 96 "Venture capital tax credit (complete Form T224)": the amount as the filer gives
it, an optional input; a blank input is read as 0 by the step that reads it."""

NS428_TAX_LINE_97 = AmountKind.declare(CATALOG, "ns428_tax_line_97", non_negative=True)
"""NS428 line 97 "Line 95 minus line 96 (if negative, enter \"0\")"."""

NS428_AGE_65_OR_OLDER = CountKind.declare(CATALOG, "ns428_age_65_or_older", non_negative=True)
"""Aged 65 or older at the end of the year, read from the T1's `ca/age_65_or_older` (worked out
once there from the year of birth) for NS428 line 10 and line 98: 1 or 0, blank when the year is
blank."""

WORKSHEET_NS428_AGE_AMOUNT_MAXIMUM_LINE_1 = AmountKind.declare(
    CATALOG, "worksheet_ns428_age_amount_maximum_line_1", non_negative=True
)
"""Worksheet NS428 age amount line 1 "Maximum amount 5,734.00"."""

WORKSHEET_NS428_AGE_AMOUNT_NET_INCOME_LINE_2 = AmountKind.declare(
    CATALOG, "worksheet_ns428_age_amount_net_income_line_2", non_negative=True
)
"""Worksheet NS428 age amount line 2 "Amount from line 23600 of your return"."""

WORKSHEET_NS428_AGE_AMOUNT_INCOME_THRESHOLD_LINE_3 = AmountKind.declare(
    CATALOG, "worksheet_ns428_age_amount_income_threshold_line_3", non_negative=True
)
"""Worksheet NS428 age amount line 3 "Income threshold 30,828.00"."""

WORKSHEET_NS428_AGE_AMOUNT_LINE_4 = AmountKind.declare(
    CATALOG, "worksheet_ns428_age_amount_line_4", non_negative=True
)
"""Worksheet NS428 age amount line 4 "Line 2 minus line 3 (if negative, enter \"0\")"."""

WORKSHEET_NS428_AGE_AMOUNT_LINE_6 = AmountKind.declare(
    CATALOG, "worksheet_ns428_age_amount_line_6", non_negative=True
)
"""Worksheet NS428 age amount line 6 "Line 4 multiplied by the percentage from line 5"."""

WORKSHEET_NS428_AGE_AMOUNT_LINE_7 = AmountKind.declare(
    CATALOG, "worksheet_ns428_age_amount_line_7", non_negative=True
)
"""Worksheet NS428 age amount line 7 "Line 1 minus line 6 (if negative, enter \"0\")": the amount
for NS428 line 10 when the filer was born in 1960 or earlier."""

NS428_AGE_AMOUNT_CLAIMED_LINE_10 = AmountKind.declare(
    CATALOG, "ns428_age_amount_claimed_line_10", non_negative=True
)
"""NS428 line 10: worksheet line 7 when born in 1960 or earlier, 0.00 otherwise, before the check
against the printed maximum."""

NS428_AGE_AMOUNT_LINE_10 = AmountKind.declare(
    CATALOG, "ns428_age_amount_line_10", non_negative=True
)
"""NS428 line 10 "Age amount (if you were born in 1960 or earlier) (use Worksheet NS428)
(maximum $5,734)": worksheet line 7 when born in 1960 or earlier, 0.00 otherwise."""

NS428_AGE_TAX_CREDIT_INCOME_LIMIT = AmountKind.declare(
    CATALOG, "ns428_age_tax_credit_income_limit", non_negative=True
)
"""Taxable income limit of the age tax credit, NS428 line 98 "(... your taxable income is less than
$24,000)": the printed limit, from the `ca-ns/age_tax_credit_income_limit` dataset."""

NS428_INCOME_UNDER_AGE_TAX_CREDIT_LIMIT = AmountKind.declare(
    CATALOG, "ns428_income_under_age_tax_credit_limit", non_negative=True
)
"""The age tax credit income limit less taxable income (line 1), not below 0: above 0 exactly when
taxable income is less than the limit. Not a line of the form."""

NS428_AGE_TAX_CREDIT_ELIGIBILITY_GATE = AmountKind.declare(
    CATALOG, "ns428_age_tax_credit_eligibility_gate", non_negative=True
)
"""Switch of the age tax credit's income test, 0 or 1, from the
`ca-ns/age_tax_credit_eligibility_gate` dataset. Not a CRA figure."""

NS428_AGE_TAX_CREDIT_CLAIM = AmountKind.declare(
    CATALOG, "ns428_age_tax_credit_claim", non_negative=True
)
"""Age tax credit claim, NS428 line 98 "Claim $1,000": the printed figure, from the
`ca-ns/age_tax_credit` dataset."""

NS428_AGE_TAX_CREDIT_IF_BORN_IN_1960_OR_EARLIER = AmountKind.declare(
    CATALOG, "ns428_age_tax_credit_if_born_in_1960_or_earlier", non_negative=True
)
"""The age tax credit claim when the filer was born in 1960 or earlier, 0.00 otherwise, before the
income test. Not a line of the form."""

NS428_AGE_TAX_CREDIT_LINE_98 = AmountKind.declare(
    CATALOG, "ns428_age_tax_credit_line_98", non_negative=True
)
"""Age tax credit, NS428 line 98 "Age tax credit (if you were born in 1960 or earlier and your
taxable income is less than $24,000) Claim $1,000": $1,000.00 when both conditions are met, 0.00
otherwise."""

NS428_NOVA_SCOTIA_TAX_LINE_99 = AmountKind.declare(
    CATALOG, "ns428_nova_scotia_tax_line_99", non_negative=True
)
"""Nova Scotia tax, NS428 line 99 "Line 97 minus line 98 (if negative, enter \"0\") Enter this
amount on line 42800 of your return. Nova Scotia tax": line 97 less line 98 (the age tax credit),
not below 0."""

AVERAGE_TAX_RATE = AmountKind.declare(CATALOG, "average_tax_rate", non_negative=True)
"""Average tax rate on the take-home basis, the Nova Scotia return summary's own figure (no form
prints it): the income tax, CPP (Schedule 8 lines 25 and 28), EI (T2204 line 16) together divided
by the salary (`ca/return_employment_income`), as a fraction, so 0.1598 is 15.98%. Paid
credits are not in it. It is 0 when the salary is 0."""

NOVA_SCOTIA_BRACKET_RATE_RETURN = AmountKind.declare(
    CATALOG, "nova_scotia_bracket_rate_return", non_negative=True
)
"""Nova Scotia bracket rate, NS428 line 5 "Rate": the printed rate of the column that line 1 falls
in (8.79% to 21%), read from NS428 into the return summary. Always present."""


MARGINAL_NET_INCOME_RATE = AmountKind.declare(
    CATALOG, "marginal_net_income_rate", non_negative=True
)
"""Part of a further dollar of salary left in the net income (T1 line 23600) and the taxable
income: 1 less the CPP first additional rate and the CPP second additional rate, which T1 line
22215 takes off the income. The federal form's export
`ca/take_home_marginal_rates.marginal_net_income_rate`, totalled into the return summary's own
artifact. Not printed on the form."""

MARGINAL_CREDIT_CONTRIBUTION_RATE = AmountKind.declare(
    CATALOG, "marginal_credit_contribution_rate", non_negative=True
)
"""Credit-earning contribution rate on a further dollar of salary: the CPP base rate (T1 line
30800) plus the EI rate (T1 line 31200). The federal form's export
`ca/take_home_marginal_rates.marginal_credit_contribution_rate`, totalled into the return
summary's own artifact. Not printed on the form."""

MARGINAL_FEDERAL_RATE = AmountKind.declare(CATALOG, "marginal_federal_rate", non_negative=True)
"""Federal marginal rate on the take-home basis: the federal rate on a further dollar of salary
after the credits, where the basic federal tax (T1 line 42900) is above zero, and 0 where it is
not. The federal form's export `ca/take_home_marginal_rates.marginal_federal_rate`, totalled into
the return summary's own artifact. Not printed on the form."""

MARGINAL_CONTRIBUTION_RATE = AmountKind.declare(
    CATALOG, "marginal_contribution_rate", non_negative=True
)
"""Contribution rate on a further dollar of salary: the CPP base, first additional and second
additional rates plus the EI rate (T2204 line 16). The federal form's export
`ca/take_home_marginal_rates.marginal_contribution_rate`, totalled into the return summary's own
artifact. Not printed on the form."""

MARGINAL_NOVA_SCOTIA_CREDIT_RATE = AmountKind.declare(
    CATALOG, "marginal_nova_scotia_credit_rate", non_negative=True
)
"""Nova Scotia non-refundable tax credit rate, NS428 line 47 "Nova Scotia non-refundable tax credit
rate 8.79%": the `ca-ns/credit_rate` dataset as it is, with none of the cent rounding the credit
box applies. A rate, not printed as its own figure."""

MARGINAL_NOVA_SCOTIA_CONTRIBUTION_CREDIT_RATE = AmountKind.declare(
    CATALOG, "marginal_nova_scotia_contribution_credit_rate", non_negative=True
)
"""Nova Scotia credit rate on the CPP base and EI of a further dollar of salary: the
credit-earning contribution rate times the credit rate, the provincial tax the contributions take
off. An exact product, not printed on the form."""

MARGINAL_NOVA_SCOTIA_BRACKET_RATE = AmountKind.declare(
    CATALOG, "marginal_nova_scotia_bracket_rate", non_negative=True
)
"""Nova Scotia bracket rate on a further dollar of salary: the bracket rate of NS428
line 5 times the part left in the net income. An exact product, not printed on the
form."""

MARGINAL_AGE_INCOME_OVER_THRESHOLD = AmountKind.declare(
    CATALOG, "marginal_age_income_over_threshold", non_negative=True
)
"""Worksheet NS428 "Line 58080 - Age amount" line 4 "Line 2 minus line 3 (if negative, enter 0)":
the NS428 form's export totalled into the return summary's own artifact, the net income over the
age threshold, the base of the age threshold gate."""

MARGINAL_AGE_AMOUNT_CLAIMED = AmountKind.declare(
    CATALOG, "marginal_age_amount_claimed", non_negative=True
)
"""The age amount the filer claims before the printed maximum check (NS428 line 10 before the
check: worksheet line 7 times the aged 65 or older count; 0 for a filer under 65 or with no birth
year): the NS428 form's export totalled into the return summary's own artifact, the base of the age
amount gate."""

MARGINAL_AGE_THRESHOLD_GATE = AmountKind.declare(
    CATALOG, "marginal_age_threshold_gate", non_negative=True
)
"""Age threshold gate: 0 where the net income over the age threshold is 0.00 and 1 where it is at
least one cent, from the `ca-ns/marginal_rate_gate` dataset: the age amount is falling only over
its threshold. A plain figure, not printed on the form."""

MARGINAL_AGE_AMOUNT_GATE = AmountKind.declare(
    CATALOG, "marginal_age_amount_gate", non_negative=True
)
"""Age amount gate: 0 where the age amount claimed is 0.00 (a filer under 65, no birth year, or an
amount already reduced to nothing) and 1 where it is at least one cent, from the
`ca-ns/marginal_rate_gate` dataset. A plain figure, not printed on the form."""

MARGINAL_AGE_RATE = AmountKind.declare(CATALOG, "marginal_age_rate", non_negative=True)
"""Age amount reduction rate, Worksheet NS428 "Line 58080 - Age amount" line 5 "Applicable rate
15%": the `ca-ns/age_rate` dataset as it is, the fall of the age amount per dollar of net income
over the threshold. A rate, with the cent rounding of the worksheet's line 6 box left off."""

MARGINAL_AGE_REDUCTION_RATE_OVER_THRESHOLD = AmountKind.declare(
    CATALOG, "marginal_age_reduction_rate_over_threshold", non_negative=True
)
"""The age amount reduction rate where the net income is over the age threshold, 0 at or under it.
An exact product, not printed on the form."""

MARGINAL_AGE_REDUCTION_RATE = AmountKind.declare(
    CATALOG, "marginal_age_reduction_rate", non_negative=True
)
"""Fall of the Nova Scotia age amount (NS428 line 10) on a further dollar of net income: the
reduction rate where net income is over the threshold and an age amount is still claimed, 0
otherwise. An exact product, not printed on the form."""

MARGINAL_AGE_PHASE_DOWN_NET_INCOME_RATE = AmountKind.declare(
    CATALOG, "marginal_age_phase_down_net_income_rate", non_negative=True
)
"""Fall of the Nova Scotia age amount on a further dollar of salary: its fall per dollar of net
income times the part of the dollar left in the net income. An exact product, not printed on the
form."""

MARGINAL_NOVA_SCOTIA_AGE_CREDIT_RATE = AmountKind.declare(
    CATALOG, "marginal_nova_scotia_age_credit_rate", non_negative=True
)
"""Nova Scotia tax a further dollar of salary adds through the age amount: the fall of the age
amount times the Nova Scotia credit rate (NS428 line 47). An exact product, not printed on the
form."""

MARGINAL_NOVA_SCOTIA_RATE_BEFORE_CREDITS = AmountKind.declare(
    CATALOG, "marginal_nova_scotia_rate_before_credits", non_negative=True
)
"""Nova Scotia rate on a further dollar of salary before the CPP base and EI credits: the bracket
rate plus the tax the fall of the age amount adds. An exact sum, not printed on the form."""

MARGINAL_NOVA_SCOTIA_RATE_AFTER_CREDITS = AmountKind.declare(
    CATALOG, "marginal_nova_scotia_rate_after_credits", non_negative=True
)
"""Nova Scotia rate on a further dollar of salary after the CPP base and EI credits,
before the low-income tax reduction: the rate before credits less the credit rate on the
contributions. An exact difference, floored at zero, not printed on the form."""

INCOME_OVER_LOW_INCOME_THRESHOLD_RETURN = AmountKind.declare(
    CATALOG, "income_over_low_income_threshold_return", non_negative=True
)
"""NS428 line 81 "Line 79 minus line 80 (if negative, enter "0")", the income over the
base amount of the low-income tax reduction, read into the return summary. The base of the
line 81 gate."""

LOW_INCOME_TAX_REDUCTION_RETURN = AmountKind.declare(
    CATALOG, "low_income_tax_reduction_return", non_negative=True
)
"""NS428 line 84, the Nova Scotia low-income tax reduction, read into the return
summary. The base of the line 84 gate."""

INCOME_OVER_LOW_INCOME_THRESHOLD_GATE = AmountKind.declare(
    CATALOG, "income_over_low_income_threshold_gate", non_negative=True
)
"""0 where NS428 line 81 is 0.00 and 1 where it is at least one cent, from the
`ca-ns/marginal_rate_gate` dataset. A plain figure, not printed on the form."""

LOW_INCOME_TAX_REDUCTION_GATE = AmountKind.declare(
    CATALOG, "low_income_tax_reduction_gate", non_negative=True
)
"""0 where NS428 line 84 is 0.00 and 1 where it is at least one cent, from the
`ca-ns/marginal_rate_gate` dataset. A plain figure, not printed on the form."""

LOW_INCOME_REDUCTION_PHASE_OUT_GATE = AmountKind.declare(
    CATALOG, "low_income_reduction_phase_out_gate", non_negative=True
)
"""1 while the low-income tax reduction is being phased out (NS428 lines 81 and 84 both above
zero), otherwise 0. The product of the two gates, not printed on the form."""

LOW_INCOME_REDUCTION_RATE_FIGURE = AmountKind.declare(
    CATALOG, "low_income_reduction_rate_figure", non_negative=True
)
"""NS428 line 82 "Applicable rate 5%": the `ca-ns/low_income_reduction_rate` dataset as it is. A
rate, not printed as its own figure."""

MARGINAL_LOW_INCOME_REDUCTION_RATE = AmountKind.declare(
    CATALOG, "marginal_low_income_reduction_rate", non_negative=True
)
"""Rate at which a further dollar of net income takes off the low-income tax reduction (NS428
line 82 and line 83): 5% while the reduction is being phased out, 0 elsewhere. Not printed on
the form."""

MARGINAL_LOW_INCOME_PHASE_OUT_RATE = AmountKind.declare(
    CATALOG, "marginal_low_income_phase_out_rate", non_negative=True
)
"""The low-income reduction rate on a further dollar of salary: the reduction rate times the part
left in the net income. An exact product, not printed on the form."""

MARGINAL_NOVA_SCOTIA_RATE_WITH_REDUCTION = AmountKind.declare(
    CATALOG, "marginal_nova_scotia_rate_with_reduction", non_negative=True
)
"""Nova Scotia rate on a further dollar of salary after the credits plus the
low-income reduction phase-out, before the line 99 gate. An exact sum, not printed on the form."""

NOVA_SCOTIA_TAX_RETURN = AmountKind.declare(CATALOG, "nova_scotia_tax_return", non_negative=True)
"""NS428 line 99 "Line 97 minus line 98 (if negative, enter "0")", the tax that goes to T1 line
42800, read into the return summary. The base of the Nova Scotia rate gate."""

NOVA_SCOTIA_RATE_GATE = AmountKind.declare(CATALOG, "nova_scotia_rate_gate", non_negative=True)
"""Nova Scotia rate gate: 0 where the Nova Scotia tax (NS428 line
99) is 0.00 and 1 where it is at least one cent, from the
`ca-ns/marginal_rate_gate` dataset. A plain figure, not printed on the form."""

NOVA_SCOTIA_MARGINAL_RATE = AmountKind.declare(
    CATALOG, "nova_scotia_marginal_rate", non_negative=True
)
"""Nova Scotia marginal rate on the take-home basis: the bracket rate after the CPP
base and EI credits, plus the low-income tax reduction phase-out, counted where the Nova Scotia
tax (NS428 line 99) is above zero and 0 where it is not. Not printed on the form."""

MARGINAL_TAX_RATE = AmountKind.declare(CATALOG, "marginal_tax_rate", non_negative=True)
"""Marginal tax rate on the take-home basis: the change in income tax, CPP, CPP2 and EI on a further
dollar of salary, with no credit paid on filing: the sum of the federal marginal rate, the
Nova Scotia marginal rate (which has no surtax or health premium) and the
contribution rate, on the return summary. Not printed on the form."""
