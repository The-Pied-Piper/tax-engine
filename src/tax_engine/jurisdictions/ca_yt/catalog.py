"""The Yukon artifact catalog: Yukon's own kinds, named from the Yukon forms.

Amounts are `Decimal`, non-negative unless the form prints no floor. Federal kinds come from
`tax_engine.jurisdictions.ca.catalog`; identifiers are stable.
"""

from __future__ import annotations

from tax_engine.domain.artifact import ArtifactCatalog
from tax_engine.domain.kinds import AmountKind, CountKind
from tax_engine.domain.registry import Namespace
from tax_engine.jurisdictions.ca_yt import NAMESPACE

CATALOG = ArtifactCatalog(Namespace(NAMESPACE))

YT428_BASIC_PERSONAL_AMOUNT_CLAIMED_LINE_9 = AmountKind.declare(
    CATALOG, "yt428_basic_personal_amount_claimed_line_9", non_negative=True
)
"""Basic personal amount claimed, YT428 line 9 and line 58040 "Basic personal amount (amount from
line 30000 of your return) (maximum $16,129)": the total of the records
`ca/t1_personal_amounts_copied_by_provinces.basic_personal_amount`, before the check against the
printed maximum."""

YT428_BASIC_PERSONAL_AMOUNT_MAXIMUM = AmountKind.declare(
    CATALOG, "yt428_basic_personal_amount_maximum", non_negative=True
)
"""Basic personal amount maximum, printed on YT428 line 9 "(maximum $16,129)": the printed maximum,
from the `ca-yt/basic_personal_amount_maximum` dataset; the bound line 9 cannot pass."""

YT428_BASIC_PERSONAL_AMOUNT_LINE_9 = AmountKind.declare(
    CATALOG, "yt428_basic_personal_amount_line_9", non_negative=True
)
"""Basic personal amount (amount from line 30000 of your return) (maximum $16,129), YT428 line 9
and line 58040: a copy of T1 line 30000, passed on unchanged when it is at most the printed
maximum; above the maximum it is refused, not capped."""


YT428_AGE_AMOUNT_CLAIMED_LINE_10 = AmountKind.declare(
    CATALOG, "yt428_age_amount_claimed_line_10", non_negative=True
)
"""Age amount claimed, YT428 line 10 and line 58080 "Age amount (amount from line 30100 of your
return) (maximum $9,028)": the total of the records
`ca/t1_personal_amounts_copied_by_provinces.age_amount`, before the check against the printed
maximum."""

YT428_AGE_AMOUNT_MAXIMUM = AmountKind.declare(
    CATALOG, "yt428_age_amount_maximum", non_negative=True
)
"""Age amount maximum, printed on YT428 line 10 "(maximum $9,028)": the printed maximum, from the
`ca-yt/age_amount_maximum` dataset; the bound line 10 cannot pass."""

YT428_AGE_AMOUNT_LINE_10 = AmountKind.declare(
    CATALOG, "yt428_age_amount_line_10", non_negative=True
)
"""Age amount (amount from line 30100 of your return) (maximum $9,028), YT428 line 10 and line
58080: a copy of T1 line 30100, passed on unchanged when it is at most the printed maximum; above
the maximum it is refused, not capped."""


YT428_SPOUSE_AMOUNT_CLAIMED_LINE_11 = AmountKind.declare(
    CATALOG, "yt428_spouse_amount_claimed_line_11", non_negative=True
)
"""The amount from line 30300 of the return, YT428 line 11 "Line 11 and line 58120: Spouse or
common-law partner amount (amount from line 30300 of your return)": Schedule 5 line 5, totalled into
this form's own artifact; blank where no partner net income is given. The step before line 11, not
a line of the form."""


YT428_SPOUSE_OR_COMMON_LAW_PARTNER_AMOUNT_LINE_11 = AmountKind.declare(
    CATALOG, "yt428_spouse_or_common_law_partner_amount_line_11", non_negative=True
)
"""Spouse or common-law partner amount (amount from line 30300 of your return), YT428 line 11 "Line
11 and line 58120: Spouse or common-law partner amount (amount from line 30300 of your return)":
a copy of the amount from line 30300 of the return, read as 0 where no partner net income is given,
which is no claim."""


YT428_ELIGIBLE_DEPENDANT_AMOUNT_LINE_12 = AmountKind.declare(
    CATALOG, "yt428_eligible_dependant_amount_line_12", non_negative=True
)
"""Amount for an eligible dependant (amount from line 30400 of your return), YT428 line 12 "Line 12
and line 58160: Amount for an eligible dependant (amount from line 30400 of your return)": a copy
of the amount claimed on line 30400 of the return, 0.00 where no dependant net income is given,
which is no claim."""


YT428_CAREGIVER_SPOUSE_OR_ELIGIBLE_DEPENDANT_AMOUNT_LINE_13 = AmountKind.declare(
    CATALOG, "yt428_caregiver_spouse_or_eligible_dependant_amount_line_13", non_negative=True
)
"""Caregiver amount for spouse or common-law partner, or eligible dependant age 18 or older (amount
from line 30425 of your return), YT428 line 13 "Line 13 and line 58170: Caregiver amount for
spouse or common-law partner, or eligible dependant age 18 or older (amount from line 30425 of
your return)": the amount as the filer gives it, an optional input; a blank input is read as
blank."""


YT428_CAREGIVER_INFIRM_DEPENDANTS_AMOUNT_LINE_14 = AmountKind.declare(
    CATALOG, "yt428_caregiver_infirm_dependants_amount_line_14", non_negative=True
)
"""Caregiver amount for infirm dependants age 18 or older (amount from line 30450 of your return),
YT428 line 14 "Line 14 and line 58180: Caregiver amount for infirm dependants age 18 or older
(amount from line 30450 of your return)": the amount as the filer gives it, an optional input; a
blank input is read as blank."""


YT428_CAREGIVER_INFIRM_CHILDREN_AMOUNT_LINE_15 = AmountKind.declare(
    CATALOG, "yt428_caregiver_infirm_children_amount_line_15", non_negative=True
)
"""Caregiver amount for infirm children under 18 years of age (amount from line 30500 of your
return), YT428 line 15 "Line 15 and line 58189: Caregiver amount for infirm children under 18
years of age (amount from line 30500 of your return)": the amount as the filer gives it, an
optional input; a blank input is read as blank."""


YT428_CREDITS_SUBTOTAL_LINE_16 = AmountKind.declare(
    CATALOG, "yt428_credits_subtotal_line_16", non_negative=True
)
"""YT428 line 16 "Add lines 9 to 15. =": the sum of the basic personal amount and the optional
lines 10 to 15, each blank read as 0."""


YT428_CPP_CONTRIBUTIONS_LINE_17 = AmountKind.declare(
    CATALOG, "yt428_cpp_contributions_line_17", non_negative=True
)
"""Amount from line 30800 of your return, YT428 line 17 and line 58240: a copy of T1 line
30800, read
as the total of the records `ca/schedule_8.schedule_8_cpp_base_contributions_on_return` (the
amount on the return)."""


YT428_QPP_CONTRIBUTIONS_LINE_18 = AmountKind.declare(
    CATALOG, "yt428_qpp_contributions_line_18", non_negative=True
)
"""Amount from line 31000 of your return, YT428 line 18 and line 58280: a copy of T1 line
31000, read
as the total of the records
`ca/t1_lines_copied_by_provinces.self_employment_cpp_qpp_contributions_line_31000` (0 for a
salary-only caller)."""


YT428_EI_PREMIUMS_LINE_19 = AmountKind.declare(
    CATALOG, "yt428_ei_premiums_line_19", non_negative=True
)
"""Amount from line 31200 of your return, YT428 line 19 and line 58300: a copy of T1 line
31200, read
as the total of the records `ca/t2204.t2204_line_16` (the amount on the return)."""


YT428_EI_PREMIUMS_ON_SELF_EMPLOYMENT_LINE_20 = AmountKind.declare(
    CATALOG, "yt428_ei_premiums_on_self_employment_line_20", non_negative=True
)
"""Amount from line 31217 of your return, YT428 line 20 and line 58305: a copy of T1 line
31217, read
as the total of the records
`ca/t1_lines_copied_by_provinces.ei_premiums_on_self_employment_line_31217` (0 for a salary-only
caller)."""


YT428_CANADA_EMPLOYMENT_AMOUNT_LINE_21 = AmountKind.declare(
    CATALOG, "yt428_canada_employment_amount_line_21", non_negative=True
)
"""Canada employment amount, YT428 line 21 and line 58310: a copy of T1 line 31260, read as the
total of the records
`ca/t1_personal_amounts_copied_by_provinces.canada_employment_amount`."""


YT428_CHILDRENS_ARTS_AMOUNT_LINE_22 = AmountKind.declare(
    CATALOG, "yt428_childrens_arts_amount_line_22", non_negative=True
)
"""Children's arts amount, YT428 line 22 "Line 22 and line 58326: Children's arts amount":
the amount
as the filer gives it, an optional input; a blank input is read as blank."""


YT428_ADOPTION_EXPENSES_LINE_23 = AmountKind.declare(
    CATALOG, "yt428_adoption_expenses_line_23", non_negative=True
)
"""Adoption expenses, YT428 line 23 "Line 23 and line 58330: Adoption expenses": the amount as the
filer gives it, an optional input; a blank input is read as blank."""


YT428_CREDITS_SUBTOTAL_LINE_24 = AmountKind.declare(
    CATALOG, "yt428_credits_subtotal_line_24", non_negative=True
)
"""YT428 line 24 "Add lines 17 to 23. =": the sum of lines 17 to 23, the blank lines 22 and 23
read as 0."""


YT428_PENSION_INCOME_AMOUNT_CLAIMED_LINE_25 = AmountKind.declare(
    CATALOG, "yt428_pension_income_amount_claimed_line_25", non_negative=True
)
"""Pension income amount claimed, YT428 line 25 and line 58360 "Pension income amount (amount from
line 31400 of your return) (maximum $2,000)": the amount as the filer gives it, an optional input;
a blank input is read as blank, and the line 25 step checks it against the printed maximum."""

YT428_PENSION_INCOME_AMOUNT_MAXIMUM = AmountKind.declare(
    CATALOG, "yt428_pension_income_amount_maximum", non_negative=True
)
"""Pension income amount maximum, printed on YT428 line 25 "(maximum $2,000)": the printed maximum,
from the `ca-yt/pension_income_amount_maximum` dataset; the bound line 25 cannot pass."""

YT428_PENSION_INCOME_AMOUNT_LINE_25 = AmountKind.declare(
    CATALOG, "yt428_pension_income_amount_line_25", non_negative=True
)
"""Pension income amount, YT428 line 25 and line 58360 "Pension income amount (amount from line
31400 of your return) (maximum $2,000)": the entered amount, passed on unchanged when it is at most
the printed maximum, blank when left out; above the maximum it is refused, not capped."""

YT428_DISABILITY_AMOUNT_FOR_SELF_LINE_26 = AmountKind.declare(
    CATALOG, "yt428_disability_amount_for_self_line_26", non_negative=True
)
"""Disability amount for self (amount from line 31600 of your return), YT428 line 26 "Line 26 and
line 58440: Disability amount for self (amount from line 31600 of your return)": the amount as the
filer gives it, an optional input; a blank input is read as blank."""


YT428_DISABILITY_AMOUNT_TRANSFERRED_FROM_A_DEPENDANT_LINE_27 = AmountKind.declare(
    CATALOG, "yt428_disability_amount_transferred_from_a_dependant_line_27", non_negative=True
)
"""Disability amount transferred from a dependant (amount from line 31800 of your return),
YT428 line
27 "Line 27 and line 58480: Disability amount transferred from a dependant (amount from line 31800
of your return)": the amount as the filer gives it, an optional input; a blank input is read as
blank."""


YT428_CREDITS_SUBTOTAL_LINE_28 = AmountKind.declare(
    CATALOG, "yt428_credits_subtotal_line_28", non_negative=True
)
"""YT428 line 28 "Add lines 16, and 24 to 27. =": the sum of lines 16, 24 and the optional lines
25 to 27, each blank read as 0; the figure line 29 copies."""

YT428_STUDENT_LOAN_INTEREST_LINE_30 = AmountKind.declare(
    CATALOG, "yt428_student_loan_interest_line_30", non_negative=True
)
"""Interest paid on your student loans, YT428 line 30 and line 58520 "Interest paid on your
student loans (amount from line 31900 of your return)": a record total of the T1's export
(`ca/student_loan_interest_line_31900`), 0 for a salary-only caller."""

YT428_TUITION_EDUCATION_AND_TEXTBOOK_AMOUNTS_LINE_31 = AmountKind.declare(
    CATALOG, "yt428_tuition_education_and_textbook_amounts_line_31", non_negative=True
)
"""Tuition, education, and textbook amounts, YT428 line 31 and line 58560 "Your tuition,
education, and textbook amounts (attach Schedule YT(S11))": the amount as the filer gives it,
an optional input; a blank input is read as blank."""

YT428_TUITION_AMOUNT_TRANSFERRED_FROM_CHILD_OR_GRANDCHILD_LINE_32 = AmountKind.declare(
    CATALOG, "yt428_tuition_amount_transferred_from_child_or_grandchild_line_32", non_negative=True
)
"""Tuition amount transferred from a child or grandchild, YT428 line 32 and line 58600: the amount
as the filer gives it, an optional input; a blank input is read as blank."""

YT428_AMOUNTS_TRANSFERRED_FROM_SPOUSE_OR_PARTNER_LINE_33 = AmountKind.declare(
    CATALOG, "yt428_amounts_transferred_from_spouse_or_partner_line_33", non_negative=True
)
"""Amounts transferred from your spouse or common-law partner, YT428 line 33 and line 58640
"(attach Schedule YT(S2))": a record total of Schedule YT(S2) line 13, 0 when no spouse figures
are given."""

YT428_S2_PARTNER_AGE_65_OR_OLDER = CountKind.declare(
    CATALOG, "yt428_s2_partner_age_65_or_older", non_negative=True
)
"""The spouse or common-law partner aged 65 or older at the end of the year, read from the T1's
`ca/partner_age_65_or_older` (worked out once there from their year of birth) for Schedule YT(S2)
line 1, "Age amount (if your spouse or common-law partner was born in 1960 or earlier)": 1 or 0,
blank when their year is blank."""

YT428_S2_AGE_AMOUNT_LINE_1_INPUT = AmountKind.declare(
    CATALOG, "yt428_s2_age_amount_line_1_input", non_negative=True
)
"""Schedule YT(S2) line 1 and line 59020 "Enter the amount from line 58080 of their Form YT428": the
spouse's age amount as entered, an input read as 0 when left out; line 1 counts it only when they
were born in 1960 or earlier."""

YT428_S2_AGE_AMOUNT_LINE_1 = AmountKind.declare(
    CATALOG, "yt428_s2_age_amount_line_1", non_negative=True
)
"""Schedule YT(S2) line 1 and line 59020 "Age amount (if your spouse or common-law partner was born
in 1960 or earlier): Enter the amount from line 58080 of their Form YT428": the entered amount when
their year of birth shows 65 or older, 0 otherwise."""

YT428_S2_INFIRM_CHILDREN_AMOUNT_LINE_2 = AmountKind.declare(
    CATALOG, "yt428_s2_infirm_children_amount_line_2", non_negative=True
)
"""Schedule YT(S2) line 2 and line 59040 "Caregiver amount for infirm children under 18 years of
age: Enter the amount from line 58189 of their Form YT428": the spouse's amount, an input read as 0
when left out."""

YT428_S2_PENSION_INCOME_AMOUNT_LINE_3 = AmountKind.declare(
    CATALOG, "yt428_s2_pension_income_amount_line_3", non_negative=True
)
"""Schedule YT(S2) line 3 and line 59050 "Enter the amount from line 58360 of their Form YT428.
(maximum $2,000)": the spouse's pension income amount as entered, an input read as 0 when left out;
the line 3 step checks it against the printed maximum."""

YT428_S2_PENSION_INCOME_AMOUNT_MAXIMUM_LINE_3 = AmountKind.declare(
    CATALOG, "yt428_s2_pension_income_amount_maximum_line_3", non_negative=True
)
"""Schedule YT(S2) line 3 "(maximum $2,000)": the printed maximum, from the
`ca-yt/s2_pension_income_amount_maximum` dataset; the bound line 3 cannot pass."""

YT428_S2_PENSION_INCOME_AMOUNT_CHECKED_LINE_3 = AmountKind.declare(
    CATALOG, "yt428_s2_pension_income_amount_checked_line_3", non_negative=True
)
"""Schedule YT(S2) line 3 and line 59050 "Enter the amount from line 58360 of their Form YT428.
(maximum $2,000)": the entered amount, passed on unchanged when it is at most the printed maximum, 0
when left out; above the maximum it is refused, not capped."""

YT428_S2_DISABILITY_AMOUNT_LINE_4 = AmountKind.declare(
    CATALOG, "yt428_s2_disability_amount_line_4", non_negative=True
)
"""Schedule YT(S2) line 4 and line 59070 "Enter the amount from line 58440 of their Form YT428": the
spouse's disability amount, an input read as 0 when left out."""

YT428_S2_TUITION_AMOUNT_LINE_5 = AmountKind.declare(
    CATALOG, "yt428_s2_tuition_amount_line_5", non_negative=True
)
"""Schedule YT(S2) line 5 and line 59090 "Enter the territorial amount designated to you from their
forms T2202, TL11A, or TL11C": the tuition amount, an input read as 0 when left out."""

YT428_S2_TRANSFERABLE_AMOUNTS_LINE_6 = AmountKind.declare(
    CATALOG, "yt428_s2_transferable_amounts_line_6", non_negative=True
)
"""Schedule YT(S2) line 6 "Add lines 1 to 5.": the spouse's age amount, infirm children amount,
pension income amount (after its maximum check), disability amount and tuition amount."""

YT428_S2_TRANSFERABLE_AMOUNTS_CHECKED_LINE_6 = AmountKind.declare(
    CATALOG, "yt428_s2_transferable_amounts_checked_line_6", non_negative=True
)
"""Schedule YT(S2) line 6, passed on unchanged once their line 26000 or their Form YT428 line 8 is
given: line 6 above 0 with both left out is refused. Not a line of the form."""

YT428_S2_SPOUSE_TAXABLE_INCOME_LINE_7_INPUT = AmountKind.declare(
    CATALOG, "yt428_s2_spouse_taxable_income_line_7_input", non_negative=True
)
"""Schedule YT(S2) line 7 "Enter the amount from line 26000 of their return on line 7 if it is
$57,375 or less": their taxable income, an input read as blank when left out."""

YT428_S2_SPOUSE_TAX_LINE_7_INPUT = AmountKind.declare(
    CATALOG, "yt428_s2_spouse_tax_line_7_input", non_negative=True
)
"""Schedule YT(S2) line 7 "Amount from line 8 of their Form YT428 divided by 6.4%": their line 8, an
input read as blank when left out."""

YT428_S2_SPOUSE_INCOME_LINE_7 = AmountKind.declare(
    CATALOG, "yt428_s2_spouse_income_line_7", non_negative=True
)
"""Schedule YT(S2) line 7 "Enter the amount from line 26000 of their return on line 7 if it is
$57,375 or less. If it is more than $57,375, enter the result of the following calculation: Amount
from line 8 of their Form YT428 divided by 6.4%": their taxable income up to the threshold, above it
their line 8 divided by the rate."""

YT428_S2_LINE_8_INPUT = AmountKind.declare(CATALOG, "yt428_s2_line_8_input", non_negative=True)
"""Schedule YT(S2) line 8 "Amount from line 58040 of their Form YT428": an input read as blank when
left out."""

YT428_S2_LINE_9_INPUT = AmountKind.declare(CATALOG, "yt428_s2_line_9_input", non_negative=True)
"""Schedule YT(S2) line 9 "Amount from line 24 of their Form YT428": an input read as blank when
left out."""

YT428_S2_LINE_10_INPUT = AmountKind.declare(CATALOG, "yt428_s2_line_10_input", non_negative=True)
"""Schedule YT(S2) line 10 "Amount from line 58560 of their Form YT428": an input read as blank when
left out."""

YT428_S2_LINE_8_CHECKED = AmountKind.declare(CATALOG, "yt428_s2_line_8_checked", non_negative=True)
"""Schedule YT(S2) line 8, passed on unchanged once given: left blank while line 6 is above 0 it is
refused, 0 when line 6 is 0. Not a line of the form."""

YT428_S2_LINE_9_CHECKED = AmountKind.declare(CATALOG, "yt428_s2_line_9_checked", non_negative=True)
"""Schedule YT(S2) line 9, passed on unchanged once given: left blank while line 6 is above 0 it is
refused, 0 when line 6 is 0. Not a line of the form."""

YT428_S2_LINE_10_CHECKED = AmountKind.declare(
    CATALOG, "yt428_s2_line_10_checked", non_negative=True
)
"""Schedule YT(S2) line 10, passed on unchanged once given: left blank while line 6 is above 0 it is
refused, 0 when line 6 is 0. Not a line of the form."""

YT428_S2_DEDUCTIONS_LINE_11 = AmountKind.declare(
    CATALOG, "yt428_s2_deductions_line_11", non_negative=True
)
"""Schedule YT(S2) line 11 "Add lines 8 to 10.": the sum of lines 8, 9 and 10."""

YT428_S2_ADJUSTED_INCOME_LINE_12 = AmountKind.declare(
    CATALOG, "yt428_s2_adjusted_income_line_12", non_negative=True
)
"""Schedule YT(S2) line 12 and line 59120 "Line 7 minus line 11 (if negative, enter "0")": the
spouse's adjusted taxable income, not below zero."""

YT428_S2_UNUSED_AMOUNTS = AmountKind.declare(CATALOG, "yt428_s2_unused_amounts", non_negative=True)
"""Schedule YT(S2) line 6 less line 12, not below zero, before the form's sentence on a filer
separated for 90 days or more. Not a line of the form."""

YT428_S2_NOT_SEPARATED_90_DAYS = CountKind.declare(
    CATALOG, "yt428_s2_not_separated_90_days", non_negative=True
)
"""Not separated for 90 days or more including December 31, read from federal Schedule 2's checked
answer (`ca/spouse_not_separated_90_days_checked`) for the form's sentence "You can claim these
amounts if you are eligible to claim the equivalent federal amounts on your federal Schedule 2": 1
or 0. Not a line of the form."""

YT428_S2_AMOUNTS_TRANSFERRED_LINE_13 = AmountKind.declare(
    CATALOG, "yt428_s2_amounts_transferred_line_13", non_negative=True
)
"""Schedule YT(S2) line 13 "Line 6 minus line 12 (if negative, enter "0") Enter this amount on line
58640 of your Form YT428. Territorial amounts transferred from your spouse or common-law partner":
the amounts transferred from the spouse, not below zero, and 0 for a filer separated for 90 days or
more; the form's export, read by YT428 line 33."""

YT428_CREDITS_SUBTOTAL_LINE_34 = AmountKind.declare(
    CATALOG, "yt428_credits_subtotal_line_34", non_negative=True
)
"""Yukon credits subtotal, YT428 line 34 "Line 34: Add lines 29 to 33. = ^": line 28 (line 29 copies
it) plus the student loan interest and the optional lines 31 to 33 read as 0 when blank."""

YT428_MEDICAL_EXPENSES_LINE_35 = AmountKind.declare(
    CATALOG, "yt428_medical_expenses_line_35", non_negative=True
)
"""Medical expenses, YT428 line 35 and line 58689 "Amount from line 33099 of your return": a
record total of the T1's export (`ca/medical_expenses_line_33099`), 0 for a salary-only
caller."""

YT428_NET_INCOME_LINE_36 = AmountKind.declare(
    CATALOG, "yt428_net_income_line_36", non_negative=True
)
"""Net income, YT428 line 36 "Amount from line 23600 of your return": a record total of the T1's
net income (`ca/t1_taxable_income.net_income`, floored at 0)."""

YT428_MEDICAL_EXPENSES_RATE_AMOUNT_LINE_38 = AmountKind.declare(
    CATALOG, "yt428_medical_expenses_rate_amount_line_38", non_negative=True
)
"""Net income multiplied by 3%, YT428 line 38 "Line 36 multiplied by the percentage from line
37": line 36 times the printed line 37 rate, rounded half-up to the cent."""

YT428_MEDICAL_EXPENSES_LIMITED_AMOUNT_LINE_39 = AmountKind.declare(
    CATALOG, "yt428_medical_expenses_limited_amount_line_39", non_negative=True
)
"""Line 38 limited to $2,834, YT428 line 39 "Enter whichever is less: $2,834 or the amount on
line 38": the lesser of the printed $2,834 and line 38."""

YT428_MEDICAL_EXPENSES_OVER_LIMIT_LINE_40 = AmountKind.declare(
    CATALOG, "yt428_medical_expenses_over_limit_line_40", non_negative=True
)
"""Medical expenses over the limit, YT428 line 40 "Line 35 minus line 39 (if negative, enter
"0")": line 35 less line 39, not below zero."""

YT428_OTHER_DEPENDANTS_MEDICAL_EXPENSES_LINE_41 = AmountKind.declare(
    CATALOG, "yt428_other_dependants_medical_expenses_line_41", non_negative=True
)
"""Allowable medical expenses for other dependants, YT428 line 41 and line 58729 "Allowable
amount of medical expenses for other dependants (amount from line 33199 of your return)": a record
total of the T1's export (`ca/other_dependants_medical_expenses_line_33199`), 0 for a salary-
only caller."""

YT428_MEDICAL_EXPENSES_ALLOWABLE_LINE_42 = AmountKind.declare(
    CATALOG, "yt428_medical_expenses_allowable_line_42", non_negative=True
)
"""Allowable medical expenses, YT428 line 42 and line 58769 "Line 40 plus line 41 = ^": line 40
plus line 41."""

YT428_CREDITS_TOTAL_LINE_43 = AmountKind.declare(
    CATALOG, "yt428_credits_total_line_43", non_negative=True
)
"""Credits total, YT428 line 43 and line 58800 "Line 34 plus line 42 = ^": the credits subtotal
plus the allowable medical expenses."""

YT428_CREDITS_AT_RATE_LINE_45 = AmountKind.declare(
    CATALOG, "yt428_credits_at_rate_line_45", non_negative=True
)
"""Credits at 6.4%, YT428 line 45 and line 58840 "Line 43 multiplied by the percentage from line 44
= ^": line 43 times the printed line 44 rate, rounded half-up to the cent."""

YT428_DONATIONS_AMOUNT_LINE_46 = AmountKind.declare(
    CATALOG, "yt428_donations_amount_line_46", non_negative=True
)
"""Donations amount, YT428 line 46 box A "Amount from line 13 of your federal Schedule 9": a
record total of Schedule 9's export (`ca/schedule_9.donations_and_gifts_line_13`), 0 for a
salary-only caller."""

YT428_DONATIONS_CREDIT_AT_RATE_LINE_46 = AmountKind.declare(
    CATALOG, "yt428_donations_credit_at_rate_line_46", non_negative=True
)
"""Donations credit at 6.4%, YT428 line 46 box B "Amount from line 13 of your federal Schedule 9
multiplied by 6.4% = ^": the Schedule 9 amount times 6.4%; a blank amount is read as 0."""

YT428_DONATIONS_AMOUNT_LINE_47 = AmountKind.declare(
    CATALOG, "yt428_donations_amount_line_47", non_negative=True
)
"""Donations amount, YT428 line 47 box A "Amount from line 14 of your federal Schedule 9": a
record total of Schedule 9's export (`ca/schedule_9.donations_and_gifts_line_14`), 0 for a
salary-only caller."""

YT428_DONATIONS_CREDIT_AT_RATE_LINE_47 = AmountKind.declare(
    CATALOG, "yt428_donations_credit_at_rate_line_47", non_negative=True
)
"""Donations credit at 12.8%, YT428 line 47 box B "Amount from line 14 of your federal Schedule 9
multiplied by 12.8% = ^": the Schedule 9 amount times 12.8%; a blank amount is read as 0."""

YT428_DONATIONS_AND_GIFTS_CREDIT_LINE_48 = AmountKind.declare(
    CATALOG, "yt428_donations_and_gifts_credit_line_48", non_negative=True
)
"""Donations and gifts credit, YT428 line 48 and line 58969 "Line 46 plus line 47 = ^": line 46
plus line 47."""

YT428_NON_REFUNDABLE_CREDITS_LINE_49 = AmountKind.declare(
    CATALOG, "yt428_non_refundable_credits_line_49", non_negative=True
)
"""Yukon non-refundable tax credits, YT428 line 49 and line 61500 "Line 45 plus line 48 Enter
this amount on line 53": line 45 plus line 48, exported for line 53."""


YT428_TAXABLE_INCOME_LINE_1 = AmountKind.declare(
    CATALOG, "yt428_taxable_income_line_1", non_negative=True
)
"""Taxable income, Form YT428 Line 1 "Enter your taxable income from line 26000 of your return": the
T1 taxable income, read directly by lines 3, 4, 5 and 7."""


YT428_BRACKET_LOWER_BOUND_LINE_3 = AmountKind.declare(
    CATALOG, "yt428_bracket_lower_bound_line_3", non_negative=True
)
"""Lower bound of the column, Form YT428 line 3 "Column 1: Line 1 is $57,375 or less / Line 3:
0.00" (57,375.00; 114,750.00; 177,882.00; 500,000.00): the printed lower bound of the column of
lines 2 to 8 that line 1 falls in."""


YT428_TAXABLE_INCOME_OVER_LOWER_BOUND_LINE_4 = AmountKind.declare(
    CATALOG, "yt428_taxable_income_over_lower_bound_line_4", non_negative=True
)
"""Taxable income over the lower bound, YT428 line 4 "Line 4: Line 2 minus line 3 (cannot be
negative)": line 1 minus line 3, not below zero."""


YT428_BRACKET_RATE_LINE_5 = AmountKind.declare(
    CATALOG, "yt428_bracket_rate_line_5", non_negative=True
)
"""Rate of the column, Form YT428 line 5 "Column 1: Line 1 is $57,375 or less / Line 5: Rate 6.4%"
(9%; 10.9%; 12.8%; 15%): the printed rate of the column of lines 2 to 8 that line 1 falls in."""


YT428_TAX_ON_EXCESS_LINE_6 = AmountKind.declare(
    CATALOG, "yt428_tax_on_excess_line_6", non_negative=True
)
"""Tax on the excess, YT428 line 6 "Line 6: Line 4 multiplied by the percentage from line 5": line 4
times the rate of line 5, rounded to the cent."""


YT428_BRACKET_TAX_AT_START_LINE_7 = AmountKind.declare(
    CATALOG, "yt428_bracket_tax_at_start_line_7", non_negative=True
)
"""Tax at the start of the column of lines 2 to 8 (the engine's description; the form prints no
title for line 7), Form YT428 line 7 "Column 1: Line 1 is $57,375 or less / Line 7: 0.00" (3,672.00;
8,835.75; 15,717.14; 56,948.24): the figure printed on line 7 of the column that line 1 falls in."""


YT428_TAX_ON_TAXABLE_INCOME_LINE_8 = AmountKind.declare(
    CATALOG, "yt428_tax_on_taxable_income_line_8", non_negative=True
)
"""Yukon tax on taxable income, YT428 line 8 "Line 8: Line 6 plus line 7 Yukon
tax on taxable income": line 6 plus line 7, copied to line 50 and read by the lines after it."""

YT428_TAX_ON_SPLIT_INCOME_LINE_51 = AmountKind.declare(
    CATALOG, "yt428_tax_on_split_income_line_51", non_negative=True
)
"""Yukon tax on split income, YT428 line 51 and line 61510 "Line 51 and line 61510: Yukon tax on
split income (complete Form T1206)": the amount as the filer gives it, an optional input; a blank
input is read as blank, and the sum that reads it reads it as 0."""


YT428_TAX_LINE_52 = AmountKind.declare(CATALOG, "yt428_tax_line_52", non_negative=True)
"""Yukon tax before credits, YT428 line 52 "Line 52: Line 50 plus line 51 =": the tax on taxable
income (line 50, a copy of line 8) plus the tax on split income."""


YT428_NON_REFUNDABLE_CREDITS_LINE_53 = AmountKind.declare(
    CATALOG, "yt428_non_refundable_credits_line_53", non_negative=True
)
"""Yukon non-refundable tax credits from line 49, YT428 line 53 "Line 53: Yukon non-refundable tax
credits from line 49": a copy of line 49, read across the forms as the total of the credits form's
line 49 export."""


YT428_DIVIDEND_TAX_CREDIT_LINE_54 = AmountKind.declare(
    CATALOG, "yt428_dividend_tax_credit_line_54", non_negative=True
)
"""Yukon dividend tax credit, YT428 line 54 and line 61520 "Line 54 and line 61520: Yukon dividend
tax credit (use Worksheet YT428)": the amount as the filer gives it, an optional input; a blank
input is read as blank, and the sum that reads it reads it as 0."""


YT428_MINIMUM_TAX_CARRYOVER_AMOUNT_LINE_55 = AmountKind.declare(
    CATALOG, "yt428_minimum_tax_carryover_amount_line_55", non_negative=True
)
"""Yukon minimum tax carryover amount, YT428 line 55 and line 61540 "Amount from line 40427 of your
return": the amount from line 40427 of the T1 return, box A of the line, a record total of the T1's
export (`ca/minimum_tax_carryover_line_40427`), 0 for a salary-only caller; the 44.14% is applied by
the next step."""


YT428_MINIMUM_TAX_CARRYOVER_LINE_55 = AmountKind.declare(
    CATALOG, "yt428_minimum_tax_carryover_line_55", non_negative=True
)
"""Yukon minimum tax carryover, YT428 line 55 and line 61540 "Amount from line 40427 of your return
multiplied by 44.14% =": calculated, the amount from line 40427 multiplied by 44.14%."""


YT428_CREDITS_TOTAL_LINE_56 = AmountKind.declare(
    CATALOG, "yt428_credits_total_line_56", non_negative=True
)
"""Yukon credits total, YT428 line 56 "Line 56: Add lines 53 to 55. =": the non-refundable credits
(line 53) plus the dividend tax credit and the minimum tax carryover."""


YT428_TAX_LINE_57 = AmountKind.declare(CATALOG, "yt428_tax_line_57", non_negative=True)
"""Yukon tax after the credits, YT428 line 57 "Line 57: Line 52 minus line 56 (if negative, enter
"0") =": the tax before credits less the credits, not below 0."""


YT428_T691_AMOUNT_LINE_58 = AmountKind.declare(
    CATALOG, "yt428_t691_amount_line_58", non_negative=True
)
"""Form T691 amount, YT428 line 58 "Line 58: Amount from line 14 of Part 7 of Form T691 multiplied
by 43.9% =": the amount from line 14 of Part 7 of Form T691, a record total of the T691's export
(`ca/t691_additional_taxes_for_minimum_tax_carryover_line_14`), 0 for a salary-only caller; the
43.9% is applied by the next step."""


YT428_ADDITIONAL_TAX_MINIMUM_TAX_LINE_58 = AmountKind.declare(
    CATALOG, "yt428_additional_tax_minimum_tax_line_58", non_negative=True
)
"""Yukon additional tax for minimum tax purposes, YT428 line 58 "Amount from line 14 of Part 7 of
Form T691 multiplied by 43.9% =": calculated, the Form T691 amount multiplied by 43.9%."""


YT428_TAX_LINE_59 = AmountKind.declare(CATALOG, "yt428_tax_line_59", non_negative=True)
"""Yukon tax with the additional minimum tax, YT428 line 59 "Line 59: Line 57 plus line 58 =": line
57 plus the additional tax for minimum tax purposes."""


YT428_TERRITORIAL_FOREIGN_TAX_CREDIT_LINE_61 = AmountKind.declare(
    CATALOG, "yt428_territorial_foreign_tax_credit_line_61", non_negative=True
)
"""Territorial foreign tax credit, YT428 line 61 "Line 61: Territorial foreign tax credit (complete
Form T2036)": the amount as the filer gives it, an optional input; a blank input is read as blank,
and the subtraction that reads it reads it as 0."""


YT428_TAX_LINE_62 = AmountKind.declare(CATALOG, "yt428_tax_line_62", non_negative=True)
"""Yukon tax after the territorial foreign tax credit, YT428 line 62 "Line 62: Line 60 minus line 61
(if negative, enter "0") =": line 59 (line 60 is a copy of it) less the territorial foreign tax
credit, not below 0."""


YT428_BUSINESS_INVESTMENT_TAX_CREDIT_LINE_63 = AmountKind.declare(
    CATALOG, "yt428_business_investment_tax_credit_line_63", non_negative=True
)
"""Business investment tax credit from the certificate, YT428 line 63 and line 63810 "Line 63 and
line 63810: Enter the tax credit amount from your Certificate YBITC-1.": the amount as the filer
gives it, an optional input; a blank input is read as blank, and the sum that reads it reads it as
0."""


YT428_UNUSED_BUSINESS_INVESTMENT_TAX_CREDIT_LINE_64 = AmountKind.declare(
    CATALOG, "yt428_unused_business_investment_tax_credit_line_64", non_negative=True
)
"""Unused business investment tax credit, YT428 line 64 "Line 64: Unused business investment tax
credit from your most recent notice of assessment or reassessment": the amount as the filer gives
it, an optional input; a blank input is read as blank, and the sum that reads it reads it as 0."""


YT428_BUSINESS_INVESTMENT_TAX_CREDIT_TOTAL_LINE_65 = AmountKind.declare(
    CATALOG, "yt428_business_investment_tax_credit_total_line_65", non_negative=True
)
"""Business investment tax credit available, YT428 line 65 "Line 65: Line 63 plus line 64 =": the
credit from the certificate plus the unused credit, each blank read as 0."""


YT428_BUSINESS_INVESTMENT_TAX_CREDIT_MAXIMUM = AmountKind.declare(
    CATALOG, "yt428_business_investment_tax_credit_maximum", non_negative=True
)
"""Business investment tax credit maximum, printed on YT428 line 67 "(maximum $25,000)": the printed
maximum, from the `ca-yt/business_investment_tax_credit_maximum` dataset; the bound line 67 cannot
pass."""


YT428_BUSINESS_INVESTMENT_TAX_CREDIT_LINE_67 = AmountKind.declare(
    CATALOG, "yt428_business_investment_tax_credit_line_67", non_negative=True
)
"""Business investment tax credit, YT428 line 67 "Line 67: Enter whichever is less: amount from line
65 or line 66. Business investment tax credit (maximum $25,000)": the lesser of line 65, line 66
(a copy of line 62) and the printed maximum."""


YT428_TAX_LINE_74 = AmountKind.declare(CATALOG, "yt428_tax_line_74", non_negative=True)
"""Yukon tax after the business investment tax credit, YT428 line 74 "Line 74: Line 62 minus line 67
=": line 62 less the business investment tax credit, which is at most line 62."""


YT428_FIRST_NATIONS_INCOME_TAX_CREDIT_LINE_75 = AmountKind.declare(
    CATALOG, "yt428_first_nations_income_tax_credit_line_75", non_negative=True
)
"""Yukon First Nations income tax credit, YT428 line 75 and line 63860 "Line 75 and line 63860:
Yukon First Nations income tax credit (complete Form YT432)": the amount as the filer gives it, an
optional input; a blank input is read as blank, and the subtraction that reads it reads it as 0."""


YT428_TAX_LINE_76 = AmountKind.declare(CATALOG, "yt428_tax_line_76")
"""Yukon tax after the First Nations income tax credit, YT428 line 76 "Line 76: Line 74 minus line
75 =": line 74 less the credit. No floor is printed, so it may be negative; line 79 floors it."""


YT428_POLITICAL_CONTRIBUTION_TAX_CREDIT_CLAIMED_LINE_78 = AmountKind.declare(
    CATALOG, "yt428_political_contribution_tax_credit_claimed_line_78", non_negative=True
)
"""Political contribution tax credit claimed, YT428 line 78 "Line 78: Yukon political contribution
tax credit (use Worksheet YT428) (maximum $650)": the amount as the filer gives it, an optional
input; a blank input is read as blank, and the line 78 step checks it against the printed
maximum."""


YT428_POLITICAL_CONTRIBUTION_TAX_CREDIT_MAXIMUM = AmountKind.declare(
    CATALOG, "yt428_political_contribution_tax_credit_maximum", non_negative=True
)
"""Political contribution tax credit maximum, printed on YT428 line 78 "(maximum $650)": the printed
maximum, from the `ca-yt/political_contribution_tax_credit_maximum` dataset; the bound line 78
cannot pass."""


YT428_POLITICAL_CONTRIBUTION_TAX_CREDIT_LINE_78 = AmountKind.declare(
    CATALOG, "yt428_political_contribution_tax_credit_line_78", non_negative=True
)
"""Yukon political contribution tax credit, YT428 line 78 "Line 78: Yukon political contribution tax
credit (use Worksheet YT428) (maximum $650)": the entered amount, passed on unchanged when it is at
most the printed maximum, blank when left out; above the maximum it is refused, not capped."""


YT428_YUKON_TAX_LINE_79 = AmountKind.declare(CATALOG, "yt428_yukon_tax_line_79", non_negative=True)
"""Yukon tax, YT428 line 79 "Line 79: Line 76 minus line 78 (if negative, enter "0") Enter this
amount on line 42800 of your return. Yukon tax =": line 76 less the political contribution tax
credit, not below 0; the tax entered on T1 line 42800."""

AVERAGE_TAX_RATE = AmountKind.declare(CATALOG, "average_tax_rate", non_negative=True)
"""Average tax rate on the take-home basis, the Yukon return
summary's own figure
(no form prints it): the income tax, CPP (Schedule 8 lines 25 and 28), EI (T2204 line 16) together
divided by the salary (`ca/return_employment_income`), as a fraction, so 0.1598 is 15.98%. Paid
credits are not in it. It is 0 when the salary is 0."""

YUKON_BRACKET_RATE_RETURN = AmountKind.declare(
    CATALOG, "yukon_bracket_rate_return", non_negative=True
)
"""Yukon bracket rate, YT428 line 5 "Line 5: Rate": the printed rate of the column
of the five that line 1 falls in, read from YT428 into the return summary. Not printed on the form
as its own figure."""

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

MARGINAL_YUKON_CREDIT_RATE = AmountKind.declare(
    CATALOG, "marginal_yukon_credit_rate", non_negative=True
)
"""The YT428 credit rate (the printed "Yukon non-refundable tax credit rate"): the
`ca-yt/credit_rate` dataset as it is, with none of the cent rounding the credit box applies. A
rate, not printed as its own figure."""

MARGINAL_YUKON_CONTRIBUTION_CREDIT_RATE = AmountKind.declare(
    CATALOG, "marginal_yukon_contribution_credit_rate", non_negative=True
)
"""Yukon credit rate on the CPP base and EI of a further dollar of salary: the
credit-earning contribution rate times the credit rate, the provincial tax the contributions take
off. An exact product, not printed on the form."""

MARGINAL_YUKON_BRACKET_RATE = AmountKind.declare(
    CATALOG, "marginal_yukon_bracket_rate", non_negative=True
)
"""Yukon bracket rate on a further dollar of salary: the bracket rate of YT428
line 5 times the part left in the net income. An exact product, not printed on the
form."""

MARGINAL_YUKON_RATE_AFTER_CREDITS = AmountKind.declare(
    CATALOG, "marginal_yukon_rate_after_credits", non_negative=True
)
"""Yukon rate on a further dollar of salary after the CPP base and EI credits,
before the age amount fall. An exact difference, floored at
zero, not printed on the form."""

MARGINAL_AGE_INCOME_OVER_THRESHOLD = AmountKind.declare(
    CATALOG, "marginal_age_income_over_threshold", non_negative=True
)
"""Federal Worksheet 5000-D1 "Line 30100 - Age amount" line 4 "Line 2 minus line 3 (if negative,
enter 0)": the T1 personal amounts export `ca/age_income_over_threshold` totalled into the return
summary's own artifact, the net income over the age threshold, the base of the age threshold
gate."""

MARGINAL_AGE_AMOUNT_CLAIMED = AmountKind.declare(
    CATALOG, "marginal_age_amount_claimed", non_negative=True
)
"""The T1 age amount before the printed maximum check (worksheet line 7 times the aged 65 or older
count; 0 for a filer under 65 or with no birth year), which YT428 line 10 copies: the T1 personal
amounts export `ca/age_amount_claimed` totalled into the return summary's own artifact, the base of
the age amount gate."""

MARGINAL_AGE_THRESHOLD_GATE = AmountKind.declare(
    CATALOG, "marginal_age_threshold_gate", non_negative=True
)
"""Age threshold gate: 0 where the net income over the age threshold is 0.00 and 1 where it is at
least one cent, from the `ca-yt/marginal_rate_gate` dataset: the age amount is falling only over
its threshold. A plain figure, not printed on the form."""

MARGINAL_AGE_AMOUNT_GATE = AmountKind.declare(
    CATALOG, "marginal_age_amount_gate", non_negative=True
)
"""Age amount gate: 0 where the age amount claimed is 0.00 (a filer under 65, no birth year, or an
amount already reduced to nothing) and 1 where it is at least one cent, from the
`ca-yt/marginal_rate_gate` dataset. A plain figure, not printed on the form."""

MARGINAL_NET_INCOME = AmountKind.declare(CATALOG, "marginal_net_income")
"""Net income, T1 line 23600 (signed): the T1 taxable income form's export totalled into the return
summary's own artifact, the base of the basic personal amount's fall. Not printed on the form as its
own figure."""

MARGINAL_YUKON_BPA_REDUCTION_RATE = AmountKind.declare(
    CATALOG, "marginal_yukon_bpa_reduction_rate", non_negative=True
)
"""Fall of the basic personal amount (YT428 line 9, a copy of T1 line 30000, Federal Worksheet
5000-D1) per dollar of net income: the supplement over the range while the net income is over the
threshold and at most the end of the range, otherwise 0. The `ca/basic_personal_amount` taper as
the federal marginal rate form reads it. Not printed on the form."""

MARGINAL_YUKON_PHASE_DOWN_NET_INCOME_RATE = AmountKind.declare(
    CATALOG, "marginal_yukon_phase_down_net_income_rate", non_negative=True
)
"""Fall of the basic personal amount on a further dollar of salary: its fall per dollar of net
income times the part of the dollar left in the net income. An exact product, not printed on the
form."""

MARGINAL_YUKON_BPA_CREDIT_RATE = AmountKind.declare(
    CATALOG, "marginal_yukon_bpa_credit_rate", non_negative=True
)
"""Yukon tax a further dollar of salary adds through the fall of the basic personal amount: the fall
times the credit rate (YT428 line 44). An exact product, not printed on the form."""

MARGINAL_AGE_RATE = AmountKind.declare(CATALOG, "marginal_age_rate", non_negative=True)
"""Age amount reduction rate, Federal Worksheet 5000-D1 "Line 30100 - Age amount" line 5
"Applicable rate 15%": the `ca/age_rate` dataset as it is, the fall of the age amount per dollar of
net income over the threshold. A rate, with the cent rounding of the worksheet's line 6 box left
off."""

MARGINAL_AGE_REDUCTION_RATE_OVER_THRESHOLD = AmountKind.declare(
    CATALOG, "marginal_age_reduction_rate_over_threshold", non_negative=True
)
"""The age amount reduction rate where the net income is over the age threshold, 0 at or under it.
An exact product, not printed on the form."""

MARGINAL_AGE_REDUCTION_RATE = AmountKind.declare(
    CATALOG, "marginal_age_reduction_rate", non_negative=True
)
"""Fall of the age amount (T1 line 30100, copied on YT428 line 10) on a further dollar of net
income: the reduction rate where net income is over the threshold and an age amount is still
claimed, 0 otherwise. An exact product, not printed on the form."""

MARGINAL_AGE_PHASE_DOWN_NET_INCOME_RATE = AmountKind.declare(
    CATALOG, "marginal_age_phase_down_net_income_rate", non_negative=True
)
"""Fall of the age amount on a further dollar of salary: its fall per dollar of net income times
the part of the dollar left in the net income. An exact product, not printed on the form."""

MARGINAL_YUKON_AGE_CREDIT_RATE = AmountKind.declare(
    CATALOG, "marginal_yukon_age_credit_rate", non_negative=True
)
"""Yukon tax a further dollar of salary adds through the age amount: the fall of the
age amount times the credit rate (YT428 line 44). An exact product, not printed on the form."""

MARGINAL_SPOUSE_AMOUNT_CLAIMED = AmountKind.declare(
    CATALOG, "marginal_spouse_amount_claimed", non_negative=True
)
"""The spouse or common-law partner amount (Schedule 5 line 5, read as 0 where blank), which YT428
line 11 copies: the Schedule 5 export `ca/spouse_amount_claimed` totalled into the return summary's
own artifact, the base of the spouse amount gate."""

MARGINAL_SPOUSE_AMOUNT_GATE = AmountKind.declare(
    CATALOG, "marginal_spouse_amount_gate", non_negative=True
)
"""Spouse amount gate: 0 where the spouse amount claimed is 0.00 (no partner net income, or an
amount already reduced to nothing) and 1 where it is at least one cent, from the
`ca-yt/marginal_rate_gate` dataset. A plain figure, not printed on the form."""

MARGINAL_YUKON_SPOUSE_CREDIT_RATE = AmountKind.declare(
    CATALOG, "marginal_yukon_spouse_credit_rate", non_negative=True
)
"""Yukon tax a further dollar of salary adds through the spouse or common-law partner amount: the
amount is the basic personal amount less the partner's net income, so it falls with the basic
personal amount (YT428 line 9), and each dollar of that fall is tax at the credit rate (YT428 line
44). An exact product, not printed on the form."""

MARGINAL_ELIGIBLE_DEPENDANT_AMOUNT_CLAIMED = AmountKind.declare(
    CATALOG, "marginal_eligible_dependant_amount_claimed", non_negative=True
)
"""The amount for an eligible dependant (line 30400 of the return, Schedule 5 line 5 read as 0
where blank), which YT428 line 12 copies: the Schedule 5 export
`ca/eligible_dependant_amount_allowed` totalled into the return summary's own artifact, the base of
the eligible dependant amount gate."""

MARGINAL_ELIGIBLE_DEPENDANT_AMOUNT_GATE = AmountKind.declare(
    CATALOG, "marginal_eligible_dependant_amount_gate", non_negative=True
)
"""Eligible dependant amount gate: 0 where the amount claimed is 0.00 (no dependant net income, or
an amount already reduced to nothing) and 1 where it is at least one cent, from the
`ca-yt/marginal_rate_gate` dataset. A plain figure, not printed on the form."""

MARGINAL_YUKON_ELIGIBLE_DEPENDANT_CREDIT_RATE = AmountKind.declare(
    CATALOG, "marginal_yukon_eligible_dependant_credit_rate", non_negative=True
)
"""Yukon tax a further dollar of salary adds through the amount for an eligible dependant: the
amount is the basic personal amount less the dependant's net income, so it falls with the basic
personal amount (YT428 line 9), and each dollar of that fall is tax at the credit rate (YT428 line
44). An exact product, not printed on the form."""

MARGINAL_YUKON_RATE_BEFORE_GATE = AmountKind.declare(
    CATALOG, "marginal_yukon_rate_before_gate", non_negative=True
)
"""Yukon rate on a further dollar of salary after the CPP base and EI credits plus the falls of the
basic personal amount and the age amount, before the line 79 gate. An exact sum, not printed
on the form."""

YUKON_TAX_RETURN = AmountKind.declare(CATALOG, "yukon_tax_return", non_negative=True)
"""YT428 line 79 "Line 76 minus line 78 (if negative, enter "0")", the tax that goes to T1 line
42800, read into the return summary. The base of the Yukon rate gate."""

YUKON_RATE_GATE = AmountKind.declare(CATALOG, "yukon_rate_gate", non_negative=True)
"""Yukon rate gate: 0 where the Yukon tax (YT428 line 79) is 0.00 and 1 where it is at least one
cent, from the `ca-yt/marginal_rate_gate` dataset. A plain figure, not printed on the form."""

YUKON_MARGINAL_RATE = AmountKind.declare(CATALOG, "yukon_marginal_rate", non_negative=True)
"""Yukon marginal rate on the take-home basis: the bracket rate after the CPP base and EI credits,
plus the falls of the basic personal amount and the age amount, counted where the Yukon tax (YT428
line 79) is above zero and 0 where it is not. Not printed on the form."""

MARGINAL_TAX_RATE = AmountKind.declare(CATALOG, "marginal_tax_rate", non_negative=True)
"""Marginal tax rate on the take-home basis: the change in income tax, CPP, CPP2 and EI on a further
dollar of salary, with no credit paid on filing: the sum of the federal marginal rate, the
Yukon marginal rate (which has no surtax, health premium or low-income reduction) and the
contribution rate, on the return summary. Not printed on the form."""

MARGINAL_NORTHERN_DEDUCTION_RATE = AmountKind.declare(
    CATALOG, "marginal_northern_deduction_rate", non_negative=True
)
"""Part of a further dollar of salary that the northern residents deduction (T2222, T1 line 25500)
takes off the taxable income: the federal form's export
`ca/take_home_marginal_rates_northern_residents.marginal_northern_deduction_rate`, totalled into the
return summary's own artifact. Not printed on the form."""

MARGINAL_YUKON_NORTHERN_DEDUCTION_RATE = AmountKind.declare(
    CATALOG, "marginal_yukon_northern_deduction_rate", non_negative=True
)
"""Yukon tax that the northern residents deduction takes off a further dollar of
salary: the bracket rate of YT428 line 5 times the deduction rate. An exact product, not printed on
the form."""

MARGINAL_YUKON_BRACKET_RATE_AFTER_DEDUCTION = AmountKind.declare(
    CATALOG, "marginal_yukon_bracket_rate_after_deduction", non_negative=True
)
"""Yukon bracket rate on a further dollar of salary after the northern residents
deduction, before the CPP base and EI credits. An exact difference, not printed on the form."""

MARGINAL_FEDERAL_BRACKET_COLUMN_RATE = AmountKind.declare(
    CATALOG, "marginal_federal_bracket_column_rate", non_negative=True
)
"""Federal bracket rate, T1 line 73 "Line 73: Rate", read from the federal marginal rate form's
export into the return summary. Not printed on the form as its own figure."""

MARGINAL_FEDERAL_GATE = AmountKind.declare(CATALOG, "marginal_federal_gate", non_negative=True)
"""Federal gate: 0 where the basic federal tax (T1 line 42900) is 0.00 and 1 where it is at least
one cent, the federal marginal rate form's export read into the return summary. A plain figure,
not printed on the form."""

MARGINAL_FEDERAL_NORTHERN_DEDUCTION_RATE_BEFORE_GATE = AmountKind.declare(
    CATALOG, "marginal_federal_northern_deduction_rate_before_gate", non_negative=True
)
"""Federal tax that the northern residents deduction takes off a further dollar of salary before
the federal gate: the federal bracket rate times the deduction rate. An exact product, not printed
on the form."""

MARGINAL_FEDERAL_NORTHERN_DEDUCTION_RATE = AmountKind.declare(
    CATALOG, "marginal_federal_northern_deduction_rate", non_negative=True
)
"""Federal tax that the northern residents deduction takes off a further dollar of salary, counted
only where the basic federal tax is above zero. An exact product, not printed on the form."""

MARGINAL_FEDERAL_RATE_AFTER_DEDUCTION = AmountKind.declare(
    CATALOG, "marginal_federal_rate_after_deduction", non_negative=True
)
"""Federal marginal rate after the northern residents deduction: the federal form's marginal rate
less the tax the deduction takes off. An exact difference, not printed on the form."""
