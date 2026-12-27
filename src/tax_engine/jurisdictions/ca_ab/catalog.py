"""The Alberta artifact catalog: Alberta's own kinds, named from the Alberta forms.

Amounts are `Decimal`, non-negative unless the form prints no floor. Federal kinds come from
`tax_engine.jurisdictions.ca.catalog`; identifiers are stable.
"""

from __future__ import annotations

from tax_engine.domain.artifact import ArtifactCatalog
from tax_engine.domain.kinds import AmountKind, CountKind
from tax_engine.domain.registry import Namespace
from tax_engine.jurisdictions.ca_ab import NAMESPACE

CATALOG = ArtifactCatalog(Namespace(NAMESPACE))

AB428_TAXABLE_INCOME_LINE_1 = AmountKind.declare(
    CATALOG, "ab428_taxable_income_line_1", non_negative=True
)
"""Taxable income, AB428 line 1 "Enter your taxable income from line 26000 of your return": the
T1 taxable income, the base of the bracket columns read by lines 3 and 4."""

AB428_BRACKET_RATE_LINE_5 = AmountKind.declare(
    CATALOG, "ab428_bracket_rate_line_5", non_negative=True
)
"""Bracket column rate, AB428 line 5 (each column prints "Line 5: Rate" with 8%, 10% or 12%): the
printed rate of the column that line 1 falls in, blank when line 1 is outside the lines 2 to 8
table."""

BASIC_PERSONAL_AMOUNT = AmountKind.declare(CATALOG, "basic_personal_amount", non_negative=True)
"""Basic personal amount, AB428 line 16 (line 58040) "Basic personal amount Claim $22,323": the
amount claimed, the first part of the total of the Alberta credit amounts."""

SPOUSE_AMOUNT_BASE = AmountKind.declare(CATALOG, "spouse_amount_base", non_negative=True)
"""Base amount, AB428 line 18 "Base amount 22,323.00": the printed figure the partner's net income
is taken off, claimed whole (`parameters/spouse_amount_base`)."""

AB428_SPOUSE_NET_INCOME_LINE_19 = AmountKind.declare(
    CATALOG, "ab428_spouse_net_income_line_19", non_negative=False
)
"""Spouse's or common-law partner's net income, AB428 line 19 "Your spouse's or common-law
partner's net income from line 23600 of their return": a copy of Schedule 5 line 4, the one input
for that figure. Signed because the form prints no floor; blank where no figure is given."""

AB428_SPOUSE_NET_INCOME_LINE_19_NOT_BELOW_ZERO = AmountKind.declare(
    CATALOG, "ab428_spouse_net_income_line_19_not_below_zero", non_negative=True
)
"""Net income of the spouse or common-law partner as line 23600 of their return prints it ("if
negative, enter 0"): `ab428_spouse_net_income_line_19` with a negative figure taken as 0; blank
where no figure is given, which is no claim. Not a line of the form."""

AB428_SPOUSE_AMOUNT_LINE_20 = AmountKind.declare(
    CATALOG, "ab428_spouse_amount_line_20", non_negative=True
)
"""Spouse or common-law partner amount, AB428 line 20 (line 58120) "Line 18 minus line 19 (if
negative, enter "0")": line 18 less line 19, not below zero; blank where no partner net income is
given, which is no claim. A part of line 25."""

ELIGIBLE_DEPENDANT_AMOUNT_BASE = AmountKind.declare(
    CATALOG, "eligible_dependant_amount_base", non_negative=True
)
"""Base amount, AB428 line 21 "Base amount 22,323.00": the printed figure the dependant's net income
is taken off, claimed whole (`parameters/eligible_dependant_amount_base`)."""

AB428_ELIGIBLE_DEPENDANT_NET_INCOME_LINE_22 = AmountKind.declare(
    CATALOG, "ab428_eligible_dependant_net_income_line_22", non_negative=False
)
"""Eligible dependant's net income, AB428 line 22 "Your eligible dependant's net income from line
23600 of their return": a copy of Schedule 5 line 30400 line 4, the one input for that figure.
Signed because the form prints no floor; blank where no figure is given."""

AB428_ELIGIBLE_DEPENDANT_NET_INCOME_LINE_22_NOT_BELOW_ZERO = AmountKind.declare(
    CATALOG, "ab428_eligible_dependant_net_income_line_22_not_below_zero", non_negative=True
)
"""Net income of the eligible dependant as line 23600 of their return prints it ("if negative, enter
0"): `ab428_eligible_dependant_net_income_line_22` with a negative figure taken as 0; blank where
no figure is given, which is no claim. Not a line of the form."""

AB428_ELIGIBLE_DEPENDANT_AMOUNT_LINE_23 = AmountKind.declare(
    CATALOG, "ab428_eligible_dependant_amount_line_23", non_negative=True
)
"""Amount for an eligible dependant, AB428 line 23 (line 58160) "Line 21 minus line 22 (if negative,
enter "0")": line 21 less line 22, not below zero; blank where no dependant net income is given,
which is no claim. A part of line 25."""

AB428_SPOUSE_AMOUNT_CLAIMED = AmountKind.declare(
    CATALOG, "ab428_spouse_amount_claimed", non_negative=True
)
"""Spouse or common-law partner amount claimed, AB428 line 20 read as 0 where it is blank, which is
no claim. A figure no form prints, which the claim check reads (`ab428_line_20.yaml`)."""

AB428_ELIGIBLE_DEPENDANT_AMOUNT_CLAIMED = AmountKind.declare(
    CATALOG, "ab428_eligible_dependant_amount_claimed", non_negative=True
)
"""Amount for an eligible dependant claimed, AB428 line 23 read as 0 where it is blank, which is no
claim. A figure no form prints, which the claim check and the allowed amount read
(`ab428_line_23.yaml`)."""

AB428_LINE_23_SPOUSE_OR_COMMON_LAW_PARTNER = CountKind.declare(
    CATALOG, "ab428_line_23_spouse_or_common_law_partner", non_negative=True
)
"""Spouse or common-law partner on December 31, read from the T1's checked answer
(`ca/spouse_or_common_law_partner_on_december_31_checked`) for the rules of Schedule 5 line 30400
that AB428 line 23 follows: 1 or 0."""

AB428_LINE_23_PARTNER_LIVED_WITH_SUPPORTED_OR_SUPPORTED_BY = CountKind.declare(
    CATALOG, "ab428_line_23_partner_lived_with_supported_or_supported_by", non_negative=True
)
"""Living with, supporting or being supported by a partner, read from Schedule 5's answer
(`ca/partner_lived_with_supported_or_supported_by`) for AB428 line 23; blank when not given."""

AB428_LINE_23_PARTNER_LIVED_WITH_SUPPORTED_OR_SUPPORTED_BY_CHECKED = CountKind.declare(
    CATALOG,
    "ab428_line_23_partner_lived_with_supported_or_supported_by_checked",
    non_negative=True,
)
"""The answer of `ca-ab/ab428_line_23_partner_lived_with_supported_or_supported_by` after the check
that it is 0 or 1 (`ca/yes_or_no_count`), a blank read as 1, as Schedule 5 reads it."""

AB428_ELIGIBLE_DEPENDANT_CLAIM_ALLOWED = CountKind.declare(
    CATALOG, "ab428_eligible_dependant_claim_allowed", non_negative=True
)
"""Whether AB428 line 23 may be claimed beside line 20, from Schedule 5 line 30400 "If you did not
claim an amount on line 30300 of your return, you may be able to claim the amount for one eligible
dependant": 0 when an amount is claimed on line 20 and on line 23, else 1, a starting count (see
`ca-ab/ab428_eligible_dependant_claim_allowed_checked`)."""

AB428_ELIGIBLE_DEPENDANT_CLAIM_ALLOWED_CHECKED = CountKind.declare(
    CATALOG, "ab428_eligible_dependant_claim_allowed_checked", non_negative=True
)
"""Whether AB428 line 23 may be claimed beside line 20, checked: the count of
`ca-ab/ab428_eligible_dependant_claim_allowed` when it is 1, the only value produced. A count of 0
is an input error, not capped, so the amounts of line 20 and line 23 are never credited together."""

AB428_ELIGIBLE_DEPENDANT_AMOUNT_ALLOWED = AmountKind.declare(
    CATALOG, "ab428_eligible_dependant_amount_allowed", non_negative=True
)
"""Amount for an eligible dependant claimed once the claim is checked: line 23 read as 0 where it
is blank, times the checked count of 1. A figure no form prints, which line 25 adds."""

AB428_CREDITS_SUBTOTAL_LINE_25 = AmountKind.declare(
    CATALOG, "ab428_credits_subtotal_line_25", non_negative=True
)
"""AB428 line 25 "Line 25: Add lines 16, 17, 20, 23, and 24.": the sum of those lines, here the
basic personal amount (line 16), the age amount (line 17), the spouse or common-law partner amount
(line 20) and the amount for an eligible dependant (line 23)."""

AB428_AGE_65_OR_OLDER = CountKind.declare(CATALOG, "ab428_age_65_or_older", non_negative=True)
"""Aged 65 or older at the end of the year, read from the T1's `ca/age_65_or_older` (worked out once
there from the year of birth) for AB428 line 17: 1 or 0, blank when the year is blank."""

WORKSHEET_AB428_AGE_AMOUNT_MAXIMUM_LINE_1 = AmountKind.declare(
    CATALOG, "worksheet_ab428_age_amount_maximum_line_1", non_negative=True
)
"""Worksheet AB428 age amount line 1 "Maximum amount 6,221.00"."""

WORKSHEET_AB428_AGE_AMOUNT_NET_INCOME_LINE_2 = AmountKind.declare(
    CATALOG, "worksheet_ab428_age_amount_net_income_line_2", non_negative=True
)
"""Worksheet AB428 age amount line 2 "Amount from line 23600 of your return"."""

WORKSHEET_AB428_AGE_AMOUNT_INCOME_THRESHOLD_LINE_3 = AmountKind.declare(
    CATALOG, "worksheet_ab428_age_amount_income_threshold_line_3", non_negative=True
)
"""Worksheet AB428 age amount line 3 "Income threshold 46,308.00"."""

WORKSHEET_AB428_AGE_AMOUNT_LINE_4 = AmountKind.declare(
    CATALOG, "worksheet_ab428_age_amount_line_4", non_negative=True
)
"""Worksheet AB428 age amount line 4 "Line 2 minus line 3 (if negative, enter \"0\")"."""

WORKSHEET_AB428_AGE_AMOUNT_LINE_6 = AmountKind.declare(
    CATALOG, "worksheet_ab428_age_amount_line_6", non_negative=True
)
"""Worksheet AB428 age amount line 6 "Line 4 multiplied by the percentage from line 5"."""

WORKSHEET_AB428_AGE_AMOUNT_LINE_7 = AmountKind.declare(
    CATALOG, "worksheet_ab428_age_amount_line_7", non_negative=True
)
"""Worksheet AB428 age amount line 7 "Line 1 minus line 6 (if negative, enter \"0\")": the amount
for AB428 line 17 when the filer was born in 1960 or earlier."""

AB428_AGE_AMOUNT_CLAIMED_LINE_17 = AmountKind.declare(
    CATALOG, "ab428_age_amount_claimed_line_17", non_negative=True
)
"""AB428 line 17: worksheet line 7 when born in 1960 or earlier, 0.00 otherwise, before the check
against the printed maximum."""

AB428_AGE_AMOUNT_LINE_17 = AmountKind.declare(
    CATALOG, "ab428_age_amount_line_17", non_negative=True
)
"""AB428 line 17 "Age amount (if you were born in 1960 or earlier) (use Worksheet AB428)
(maximum $6,221)": worksheet line 7 when born in 1960 or earlier, 0.00 otherwise."""

AB428_BRACKET_LOWER_BOUND_LINE_10 = AmountKind.declare(
    CATALOG, "ab428_bracket_lower_bound_line_10", non_negative=True
)
"""Lower bound of the column, AB428 line 10 "Line 10: 181,481.00": the printed lower bound of the
column of lines 9 to 15 that line 1 falls in, blank when line 1 is 181,481 or less."""

AB428_BRACKET_TAX_AT_START_LINE_14 = AmountKind.declare(
    CATALOG, "ab428_bracket_tax_at_start_line_14", non_negative=True
)
"""Tax at the start of the column, AB428 line 14 "Line 14: 17,553.04": the printed tax at the start
of the column of lines 9 to 15 that line 1 falls in, blank when line 1 is 181,481 or less."""

AB428_TAX_ON_TAXABLE_INCOME_LINE_8 = AmountKind.declare(
    CATALOG, "ab428_tax_on_taxable_income_line_8", non_negative=True
)
"""Alberta tax on taxable income, AB428 line 8 "Line 6 plus line 7 Alberta tax on taxable income =":
line 6 plus line 7 of the column that line 1 falls in, read by line 59 on the tax form."""

AB428_TAX_ON_TAXABLE_INCOME_LINE_15 = AmountKind.declare(
    CATALOG, "ab428_tax_on_taxable_income_line_15", non_negative=True
)
"""Alberta tax on taxable income, AB428 line 15 "Line 13 plus line 14 Alberta tax on taxable income
=": line 13 plus line 14 of the column that line 1 falls in, read by line 59 on the tax form."""

AB428_CPP_CONTRIBUTIONS_LINE_27 = AmountKind.declare(
    CATALOG, "ab428_cpp_contributions_line_27", non_negative=True
)
"""CPP or QPP contributions, AB428 line 27 and line 58240 "Amount from line 30800 of your return": a
copy of Schedule 8 line 25, the CPP base contributions on the return."""

AB428_STUDENT_LOAN_INTEREST_LINE_40 = AmountKind.declare(
    CATALOG, "ab428_student_loan_interest_line_40", non_negative=True
)
"""Interest paid on your student loans, AB428 line 40 (line 58520) "Interest paid on your student
loans (amount from line 31900 of your return)": a record total of the T1's export
(`ca/student_loan_interest_line_31900`), 0 for a salary-only caller."""

AB428_UNUSED_TUITION_LINE_41 = AmountKind.declare(
    CATALOG, "ab428_unused_tuition_line_41", non_negative=True
)
"""Unused tuition and education amounts, AB428 line 41 (line 58560) "Your unused tuition and
education amounts": the unused tuition and education amounts from Schedule AB(S11), an optional
input as the filer gives it; the line 41 part reads it and produces the rounded figure."""

AB428_UNUSED_TUITION_ROUNDED_LINE_41 = AmountKind.declare(
    CATALOG, "ab428_unused_tuition_rounded_line_41", non_negative=True
)
"""Unused tuition and education amounts, AB428 line 41 (line 58560) "Your unused tuition and
education amounts": the input rounded to the cent and read as 0 when blank, read by line 43 and by
line 2 of Worksheet AB428."""

AB428_MEDICAL_EXPENSES_LINE_44 = AmountKind.declare(
    CATALOG, "ab428_medical_expenses_line_44", non_negative=True
)
"""Medical expenses, AB428 line 44 (line 58689) "Amount from line 33099 of your return": a record
total of the T1's export (`ca/medical_expenses_line_33099`), 0 for a salary-only caller."""

AB428_MEDICAL_EXPENSES_ROUNDED_LINE_44 = AmountKind.declare(
    CATALOG, "ab428_medical_expenses_rounded_line_44", non_negative=True
)
"""Medical expenses, AB428 line 44 (line 58689) "Amount from line 33099 of your return": the record
total of the T1 export (`AB428_MEDICAL_EXPENSES_LINE_44`) rounded to the cent, read by line 49."""

AB428_NET_INCOME_LINE_45 = AmountKind.declare(
    CATALOG, "ab428_net_income_line_45", non_negative=True
)
"""Net income, AB428 line 45 "Amount from line 23600 of your return": the T1 net income, read by
line 47 before it is multiplied by the line 46 rate."""

AB428_MEDICAL_EXPENSES_RATE_AMOUNT_LINE_47 = AmountKind.declare(
    CATALOG, "ab428_medical_expenses_rate_amount_line_47", non_negative=True
)
"""Net income multiplied by 3%, AB428 line 47 "Line 45 multiplied by the percentage from line 46":
line 45 times the printed line 46 rate, rounded half-up to the cent."""

AB428_MEDICAL_EXPENSES_LIMITED_AMOUNT_LINE_48 = AmountKind.declare(
    CATALOG, "ab428_medical_expenses_limited_amount_line_48", non_negative=True
)
"""Line 47 limited to $2,884, AB428 line 48 "Enter whichever is less: $2,884 or the amount from line
47": the lesser of the printed $2,884 and line 47."""

AB428_MEDICAL_EXPENSES_OVER_LIMIT_LINE_49 = AmountKind.declare(
    CATALOG, "ab428_medical_expenses_over_limit_line_49", non_negative=True
)
"""Medical expenses over the limit, AB428 line 49 "Line 44 minus line 48 (if negative, enter "0")":
line 44 less line 48, not below 0; a blank line 44 is read as 0."""

AB428_ALLOWABLE_MEDICAL_EXPENSES_FOR_OTHER_DEPENDANTS_LINE_50 = AmountKind.declare(
    CATALOG, "ab428_allowable_medical_expenses_for_other_dependants_line_50", non_negative=True
)
"""Allowable amount of medical expenses for other dependants, AB428 line 50 (line 58729) "Allowable
amount of medical expenses for other dependants (use Worksheet AB428)": the amount as the filer
gives it, an optional input; a blank input is read as blank."""

AB428_ALLOWABLE_MEDICAL_EXPENSES_FOR_OTHER_DEPENDANTS_ROUNDED_LINE_50 = AmountKind.declare(
    CATALOG,
    "ab428_allowable_medical_expenses_for_other_dependants_rounded_line_50",
    non_negative=True,
)
"""Allowable amount of medical expenses for other dependants, AB428 line 50 (line 58729): the
input rounded to the cent and read as 0 when blank, read by line 51."""

AB428_MEDICAL_EXPENSES_LINE_51 = AmountKind.declare(
    CATALOG, "ab428_medical_expenses_line_51", non_negative=True
)
"""Medical expenses, AB428 line 51 (line 58769) "Line 49 plus line 50 =": line 49 plus line 50,
line 50 being an optional input read as 0 when blank; read by line 52."""

AB428_CREDITS_TOTAL_LINE_52 = AmountKind.declare(
    CATALOG, "ab428_credits_total_line_52", non_negative=True
)
"""Credit amounts total, AB428 line 52 (line 58800) "Line 43 plus line 51 =": line 43 plus
line 51, read by line 1 of Worksheet AB428."""

AB428_CREDITS_AT_RATE_LINE_54 = AmountKind.declare(
    CATALOG, "ab428_credits_at_rate_line_54", non_negative=True
)
"""Credit amounts at the credit rate, AB428 line 54 (line 58840) "Line 52 multiplied by the
percentage from line 53 =": line 52 multiplied by the 8% of line 53, rounded half-up to the cent."""

AB428_DONATIONS_AMOUNT_LINE_55 = AmountKind.declare(
    CATALOG, "ab428_donations_amount_line_55", non_negative=True
)
"""Donations and gifts, AB428 line 55 "Amount from line 13 of your federal Schedule 9 multiplied by
60%": the Schedule 9 amount, a record total of Schedule 9's export
(`ca/schedule_9.donations_and_gifts_line_13`), 0 for a salary-only caller."""

AB428_DONATIONS_AMOUNT_ROUNDED_LINE_55 = AmountKind.declare(
    CATALOG, "ab428_donations_amount_rounded_line_55", non_negative=True
)
"""Donations and gifts, AB428 line 55: the Schedule 9 line 13 input rounded to the cent and read
as 0 when blank, read by the line 55 multiplication."""

AB428_DONATIONS_CREDIT_AT_FIRST_RATE_LINE_55 = AmountKind.declare(
    CATALOG, "ab428_donations_credit_at_first_rate_line_55", non_negative=True
)
"""Donations and gifts at 60%, AB428 line 55 "Amount from line 13 of your federal Schedule 9
multiplied by 60% =": the Schedule 9 amount times the printed 60%, rounded half-up to the cent."""

AB428_DONATIONS_AMOUNT_LINE_56 = AmountKind.declare(
    CATALOG, "ab428_donations_amount_line_56", non_negative=True
)
"""Donations and gifts, AB428 line 56 "Amount from line 14 of your federal Schedule 9 multiplied by
21%": the Schedule 9 amount, a record total of Schedule 9's export
(`ca/schedule_9.donations_and_gifts_line_14`), 0 for a salary-only caller."""

AB428_DONATIONS_AMOUNT_ROUNDED_LINE_56 = AmountKind.declare(
    CATALOG, "ab428_donations_amount_rounded_line_56", non_negative=True
)
"""Donations and gifts, AB428 line 56: the Schedule 9 line 14 input rounded to the cent and read
as 0 when blank, read by the line 56 multiplication."""

AB428_DONATIONS_CREDIT_AT_SECOND_RATE_LINE_56 = AmountKind.declare(
    CATALOG, "ab428_donations_credit_at_second_rate_line_56", non_negative=True
)
"""Donations and gifts at 21%, AB428 line 56 "Amount from line 14 of your federal Schedule 9
multiplied by 21% =": the Schedule 9 amount times the printed 21%, rounded half-up to the cent."""

AB428_DONATIONS_CREDIT_LINE_57 = AmountKind.declare(
    CATALOG, "ab428_donations_credit_line_57", non_negative=True
)
"""Donations and gifts credit, AB428 line 57 (line 58969) "Line 55 plus line 56 =": line 55 plus
line 56, read by line 58."""

AB428_NON_REFUNDABLE_CREDITS_LINE_58 = AmountKind.declare(
    CATALOG, "ab428_non_refundable_credits_line_58", non_negative=True
)
"""Alberta non-refundable tax credits, AB428 line 58 (line 61500) "Line 54 plus line 57 Enter this
amount on line 62. Alberta non-refundable tax credits =": line 54 plus line 57, read by line 62 on
the tax form."""

AB428_TAX_ON_SPLIT_INCOME_LINE_60 = AmountKind.declare(CATALOG, "ab428_tax_on_split_income_line_60")
"""Alberta tax on split income, AB428 line 60 "Line 60 and line 61510: Alberta tax on split income
(complete Form T1206)": the tax from Form T1206, an optional input that a salary-only caller leaves
out."""

AB428_MINIMUM_TAX_CARRYOVER_AMOUNT_LINE_64 = AmountKind.declare(
    CATALOG, "ab428_minimum_tax_carryover_amount_line_64", non_negative=True
)
"""Alberta minimum tax carryover amount, AB428 line 64 and line 61540 "Amount from line 40427 of
your return": the amount from line 40427 of the T1 return, box A of the line, a record total of the
T1's export (`ca/minimum_tax_carryover_line_40427`), 0 for a salary-only caller; the 35% is applied
by the next step."""

AB428_MINIMUM_TAX_CARRYOVER_LINE_64 = AmountKind.declare(
    CATALOG, "ab428_minimum_tax_carryover_line_64", non_negative=True
)
"""Alberta minimum tax carryover, AB428 line 64 and line 61540 "Amount from line 40427 of your
return multiplied by 35% =": calculated, the amount from line 40427 multiplied by 35%."""

AB428_MINIMUM_TAX_T691_AMOUNT_LINE_67 = AmountKind.declare(
    CATALOG, "ab428_minimum_tax_t691_amount_line_67"
)
"""Alberta additional tax for minimum tax purposes, AB428 line 67 "Line 67: Form T691: line 1 minus
line 2 of Part 7 multiplied by 35%": the amount from Form T691, box A of the line, a record total of
the T691's export (`ca/t691_line_1_minus_line_2_of_part_7`), 0 for a salary-only caller. The
35% multiply is a separate step."""

AB428_ADDITIONAL_MINIMUM_TAX_LINE_67 = AmountKind.declare(
    CATALOG, "ab428_additional_minimum_tax_line_67"
)
"""Alberta additional tax for minimum tax purposes, AB428 line 67 "Line 67: Form T691: line 1 minus
line 2 of Part 7 multiplied by 35% =": the T691 amount multiplied by 35%, rounded half-up to the
cent."""

AB428_PROVINCIAL_FOREIGN_TAX_CREDIT_LINE_69 = AmountKind.declare(
    CATALOG, "ab428_provincial_foreign_tax_credit_line_69", non_negative=True
)
"""Provincial foreign tax credit, AB428 line 69 "Line 69: Provincial foreign tax credit (complete
Form T2036)": the credit from Form T2036, an optional input that a salary-only caller leaves out."""

AB428_POLITICAL_CONTRIBUTIONS_CREDIT_LINE_72 = AmountKind.declare(
    CATALOG, "ab428_political_contributions_credit_line_72", non_negative=True
)
"""Alberta political contributions tax credit, AB428 line 72 "Line 72: Alberta political
contributions tax credit (use Worksheet AB428) (maximum $1,000)": the credit from the worksheet, an
optional input that a salary-only caller leaves out, checked against its maximum by line 72."""

POLITICAL_CONTRIBUTIONS_TAX_CREDIT_MAXIMUM = AmountKind.declare(
    CATALOG, "political_contributions_tax_credit_maximum", non_negative=True
)
"""Political contributions tax credit maximum, "Line 72: Alberta political contributions tax credit
(use Worksheet AB428) (maximum $1,000)": the printed maximum the line 72 amount may not exceed, a
dataset figure."""

AB428_ALBERTA_POLITICAL_CONTRIBUTIONS_TAX_CREDIT_LINE_72 = AmountKind.declare(
    CATALOG, "ab428_alberta_political_contributions_tax_credit_line_72", non_negative=True
)
"""Alberta political contributions tax credit, AB428 line 72 "Alberta political contributions tax
credit (use Worksheet AB428) (maximum $1,000)": the amount entered, checked not to exceed the
maximum and passed on unchanged (left blank when the input is); line 73 reads it."""

AB428_ALBERTA_TAX_LINE_75 = AmountKind.declare(
    CATALOG, "ab428_alberta_tax_line_75", non_negative=True
)
"""Alberta tax, AB428 line 75 "Line 75: Line 73 minus line 74 (if negative, enter "0") Enter this
amount on line 42800 of your return. Alberta tax =": line 73 minus line 74, not below 0, entered on
T1 line 42800."""

WORKSHEET_AB428_SUPPLEMENTAL_CREDIT_LINE_9 = AmountKind.declare(
    CATALOG, "worksheet_ab428_supplemental_credit_line_9", non_negative=True
)
"""Alberta supplemental tax credit, Worksheet AB428 line 9 "Line 9: Line 7 multiplied by the
percentage from line 8 enter this amount on line 61545 of your Form AB428.": the credit entered on
line 61545 of Form AB428."""

WORKSHEET_AB428_LINE_6 = AmountKind.declare(CATALOG, "worksheet_ab428_line_6", non_negative=True)
"""Base amount, Worksheet AB428 line 6 "Line 6: Base amount 4,800.00": the base amount of the
Alberta supplemental tax credit."""

WORKSHEET_AB428_LINE_1 = AmountKind.declare(CATALOG, "worksheet_ab428_line_1", non_negative=True)
"""Amount from AB428 line 58800, Worksheet AB428 line 1 "Line 1: Amount from line 58800 of your Form
AB428": the total credits of Form AB428 line 52, read as the worksheet's first figure."""

WORKSHEET_AB428_LINE_2 = AmountKind.declare(CATALOG, "worksheet_ab428_line_2", non_negative=True)
"""Amount from AB428 line 58560, Worksheet AB428 line 2 "Line 2: Amount from line 58560 of your Form
AB428": the unused tuition amount of Form AB428 line 41, read as the worksheet's second figure."""

WORKSHEET_AB428_LINE_3 = AmountKind.declare(CATALOG, "worksheet_ab428_line_3")
"""Line 1 minus line 2, Worksheet AB428 line 3 "Line 3: Line 1 minus line 2": the total credits less
the unused tuition amount. The form prints no floor, so it is signed."""

WORKSHEET_AB428_LINE_5 = AmountKind.declare(CATALOG, "worksheet_ab428_line_5")
"""Line 3 times the line 4 rate, Worksheet AB428 line 5 "Line 5: Line 3 multiplied by the percentage
from line 4": line 3 multiplied by the 8% of line 4, rounded half-up to the cent. The form prints no
floor on line 3 or line 5 (the floor is on line 7), so it is signed like line 3."""

WORKSHEET_AB428_LINE_7 = AmountKind.declare(CATALOG, "worksheet_ab428_line_7", non_negative=True)
"""Line 5 less line 6, Worksheet AB428 line 7 "Line 7: Line 5 minus line 6 (if negative, enter
"0")": line 5 minus line 6, not below zero, rounded half-up to the cent."""

AB428_EI_PREMIUMS_LINE_29 = AmountKind.declare(
    CATALOG, "ab428_ei_premiums_line_29", non_negative=True
)
"""EI premiums credit amount, AB428 line 29 (line 58300) "Amount from line 31200 of your return": a
copy of T2204 line 16, the EI premiums credit amount."""

AB428_CPP_EI_AND_OTHER_LINE_32 = AmountKind.declare(
    CATALOG, "ab428_cpp_ei_and_other_line_32", non_negative=True
)
"""CPP, EI and other credit amounts subtotal, AB428 line 32 "Line 32: Add lines 27 to 31. = ^": the
sum of lines 27 and 29. Lines 28, 30 and 31 are not built: a salary-only filer has none of them."""

AB428_CREDITS_SUBTOTAL_LINE_33 = AmountKind.declare(
    CATALOG, "ab428_credits_subtotal_line_33", non_negative=True
)
"""Credits subtotal, AB428 line 33 "Line 33: Line 26 plus line 32 = ^": line 26 is "Amount from line
25 of the previous page", a copy of line 25, so the sum adds line 25 and line 32."""

AB428_DIVIDEND_TAX_CREDIT_LINE_63 = AmountKind.declare(
    CATALOG, "ab428_dividend_tax_credit_line_63", non_negative=True
)
"""Alberta dividend tax credit, AB428 line 63 (line 61520) "Alberta dividend tax credit (use
Worksheet AB428)": computed from Worksheet AB428 (5009-D), the sum of its line 1 and line 2 over the
T1 lines 12000 and 12010. A caller who gives neither line has a credit of 0.00."""

AB428_DIVIDEND_TAX_CREDIT_WORKSHEET_LINE_A = AmountKind.declare(
    CATALOG, "ab428_dividend_tax_credit_worksheet_line_a", non_negative=True
)
"""Alberta dividend tax credit worksheet, AB428 line 63 (Worksheet AB428, 5009-D), Line A "Amount
from line 12000 of your return": the T1 line 12000 total."""

AB428_DIVIDEND_TAX_CREDIT_WORKSHEET_LINE_B = AmountKind.declare(
    CATALOG, "ab428_dividend_tax_credit_worksheet_line_b", non_negative=True
)
"""Alberta dividend tax credit worksheet, AB428 line 63 (Worksheet AB428, 5009-D), Line B "Amount
from line 12010 of your return": the T1 line 12010 total."""

AB428_DIVIDEND_TAX_CREDIT_WORKSHEET_LINE_1 = AmountKind.declare(
    CATALOG, "ab428_dividend_tax_credit_worksheet_line_1", non_negative=True
)
"""Alberta dividend tax credit worksheet, AB428 line 63 (Worksheet AB428, 5009-D), Line 1 "Amount
from line 12010 of your return Line B multiplied by 2.18% =": line B at the first printed rate,
rounded half-up to the cent."""

AB428_DIVIDEND_TAX_CREDIT_WORKSHEET_LINE_C = AmountKind.declare(
    CATALOG, "ab428_dividend_tax_credit_worksheet_line_c", non_negative=True
)
"""Alberta dividend tax credit worksheet, AB428 line 63 (Worksheet AB428, 5009-D), Line C "Amount A
minus amount B": line A less line B."""

AB428_DIVIDEND_TAX_CREDIT_WORKSHEET_LINE_2 = AmountKind.declare(
    CATALOG, "ab428_dividend_tax_credit_worksheet_line_2", non_negative=True
)
"""Alberta dividend tax credit worksheet, AB428 line 63 (Worksheet AB428, 5009-D), Line 2 "Amount A
minus amount B Line C = multiplied by 8.12% =": line C at the second printed rate, rounded half-up
to the cent."""

AB428_PENSION_INCOME_AMOUNT = AmountKind.declare(
    CATALOG, "ab428_pension_income_amount", non_negative=True
)
"""Pension income amount, AB428 line 34 "Line 34 and line 58360: Pension income amount (maximum
$1,719)": the amount the filer claims, a caller input that is read as 0 when it is left out."""

PENSION_INCOME_AMOUNT_MAXIMUM = AmountKind.declare(
    CATALOG, "pension_income_amount_maximum", non_negative=True
)
"""Pension income amount maximum, "Line 34 and line 58360: Pension income amount (maximum $1,719)":
the printed maximum the line 34 claim may not exceed, a dataset figure."""

AB428_PENSION_INCOME_AMOUNT_LINE_34 = AmountKind.declare(
    CATALOG, "ab428_pension_income_amount_line_34", non_negative=True
)
"""Pension income amount, AB428 line 34 and line 58360 "Pension income amount (maximum $1,719)": the
claim, checked not to exceed the maximum and passed on unchanged; line 36 adds it."""

AB428_CREDITS_SUBTOTAL_LINE_36 = AmountKind.declare(
    CATALOG, "ab428_credits_subtotal_line_36", non_negative=True
)
"""Credits subtotal, AB428 line 36 "Line 36: Add lines 33 to 35. = ^": line 35 (caregiver amount) is
not built, so the sum adds line 33 and the line 34 pension income amount."""

AB428_CREDITS_SUBTOTAL_LINE_39 = AmountKind.declare(
    CATALOG, "ab428_credits_subtotal_line_39", non_negative=True
)
"""Credits subtotal, AB428 line 39 "Line 39: Add lines 36 to 38. = ^": lines 37 and 38 (the
disability amounts) are not built, so the sum reads line 36 alone."""

AB428_CREDITS_SUBTOTAL_LINE_43 = AmountKind.declare(
    CATALOG, "ab428_credits_subtotal_line_43", non_negative=True
)
"""Credits subtotal, AB428 line 43 "Line 43: Add lines 39 to 42. = ^": the sum of line 39, the
line 40 student loan interest, the line 41 unused tuition and education amounts and the line 42
amounts transferred from the spouse or common-law partner."""

AB428_BRACKET_LOWER_BOUND_LINE_3 = AmountKind.declare(
    CATALOG, "ab428_bracket_lower_bound_line_3", non_negative=True
)
"""Lower bound of the column, AB428 line 3 "Line 3: 0.00" (60,000.00; 151,234.00): the printed lower
bound of the column of lines 2 to 8 that line 1 falls in. It is blank when line 1 is above 181,481,
where lines 9 to 15 apply."""

AB428_TAXABLE_INCOME_OVER_LOWER_BOUND_LINE_4 = AmountKind.declare(
    CATALOG, "ab428_taxable_income_over_lower_bound_line_4", non_negative=True
)
"""Taxable income over the lower bound, AB428 line 4 "Line 4: Line 2 minus line 3 (cannot be
negative) =": line 1 minus line 3, not below zero; blank when line 3 is blank."""

AB428_TAX_ON_EXCESS_LINE_6 = AmountKind.declare(
    CATALOG, "ab428_tax_on_excess_line_6", non_negative=True
)
"""Tax on the excess over the lower bound, AB428 line 6 "Line 6: Line 4 multiplied by the
percentage from line 5 =": line 4 times the line 5 rate, rounded to the cent; blank when line 4 or
line 5 is blank."""

AB428_BRACKET_TAX_AT_START_LINE_7 = AmountKind.declare(
    CATALOG, "ab428_bracket_tax_at_start_line_7", non_negative=True
)
"""Tax at the start of the column, AB428 line 7 "Line 7: 0.00" (4,800.00; 13,923.40): the printed
tax at the start of the column of lines 2 to 8 that line 1 falls in. It is blank when line 1 is
above 181,481, where lines 9 to 15 apply."""

AB428_BRACKET_RATE_LINE_12 = AmountKind.declare(
    CATALOG, "ab428_bracket_rate_line_12", non_negative=True
)
"""Bracket column rate, AB428 line 12 (the columns print "Line 12: Rate" with 13%, 14% or 15%): the
printed rate of the column that line 1 falls in; blank when line 1 is 181,481.00 or less."""

AB428_ALBERTA_TAX_ON_TAXABLE_INCOME_LINE_59 = AmountKind.declare(
    CATALOG, "ab428_alberta_tax_on_taxable_income_line_59", non_negative=True
)
"""Alberta tax on taxable income, AB428 line 59 "Line 59: Alberta tax on taxable income from line 8
or line 15 ^": the amount of line 8 or of line 15, whichever the taxable income is in; the other is
blank."""

AB428_TAX_LINE_61 = AmountKind.declare(CATALOG, "ab428_tax_line_61")
"""AB428 line 61 "Line 61: Line 59 plus line 60 = ^" (Form AB428, CRA 5009-c): line 59 plus line 60,
which a salary-only caller leaves blank and the step reads as 0. The form prints no floor for the
line, so the kind is signed."""

AB428_CREDITS_FROM_LINE_58_LINE_62 = AmountKind.declare(
    CATALOG, "ab428_credits_from_line_58_line_62", non_negative=True
)
"""Alberta non-refundable tax credits from line 58, AB428 line 62 "Line 62: Alberta non-refundable
tax credits from line 58 ^": the total of the credits form's line 58, which says to enter it
here."""

AB428_SUPPLEMENTAL_TAX_CREDIT_LINE_74 = AmountKind.declare(
    CATALOG, "ab428_supplemental_tax_credit_line_74", non_negative=True
)
"""Alberta supplemental tax credit, AB428 line 74 "Line 74 and line 61545: Alberta supplemental tax
credit (use Worksheet AB428)": the amount of the worksheet's line 9, which says to enter it on line
61545 of the form."""

AB428_TAXABLE_INCOME_OVER_LOWER_BOUND_LINE_11 = AmountKind.declare(
    CATALOG, "ab428_taxable_income_over_lower_bound_line_11", non_negative=True
)
"""Taxable income over the lower bound, AB428 line 11 "Line 11: Line 9 minus line 10 (cannot be
negative)": line 1 minus the lower bound of line 10, not below 0; blank when line 1 is 181,481.00
or less, where line 10 is blank."""

AB428_TAX_ON_EXCESS_LINE_13 = AmountKind.declare(
    CATALOG, "ab428_tax_on_excess_line_13", non_negative=True
)
"""Tax on the excess over the lower bound, AB428 line 13 "Line 13: Line 11 multiplied by the
percentage from line 12 =": line 11 times the line 12 rate, rounded to the cent; blank when line 11
or line 12 is blank."""

AB428_CREDITS_SUBTOTAL_LINE_65 = AmountKind.declare(
    CATALOG, "ab428_credits_subtotal_line_65", non_negative=True
)
"""Alberta credits subtotal, AB428 line 65 "Line 65: Add lines 62 to 64. = ^": line 62 (the
non-refundable credits) plus line 63 (the dividend tax credit, blank read as 0) plus line 64 (the
minimum tax carryover), rounded to the cent."""

AB428_TAX_AFTER_CREDITS_LINE_66 = AmountKind.declare(
    CATALOG, "ab428_tax_after_credits_line_66", non_negative=True
)
"""Alberta tax after credits, AB428 line 66 "Line 66: Line 61 minus line 65 (if negative, enter "0")
= ^": line 61 (the Alberta tax) minus line 65 (the credits subtotal), not below 0, rounded to the
cent."""

AB428_TAX_LINE_68 = AmountKind.declare(CATALOG, "ab428_tax_line_68")
"""AB428 line 68 "Line 68: Line 66 plus line 67 = ^": line 66 (the tax after credits) plus line 67
(the additional minimum tax), rounded to the cent; signed, as the form prints no floor."""

AB428_TAX_LINE_70 = AmountKind.declare(CATALOG, "ab428_tax_line_70", non_negative=True)
"""AB428 line 70 "Line 70: Line 68 minus line 69 (if negative, enter "0") = ^": line 68 (the tax)
minus line 69 (the provincial foreign tax credit, read as 0 when blank), floored at 0 as the form
prints, rounded to the cent."""

AB428_TAX_LINE_73 = AmountKind.declare(CATALOG, "ab428_tax_line_73", non_negative=True)
"""AB428 line 73 "Line 73: Line 70 minus line 72 (if negative, enter "0") = ^": line 70 (the tax)
minus line 72 (the Alberta political contributions tax credit, read as 0 when blank), floored at 0
as the form prints, rounded to the cent."""

AVERAGE_TAX_RATE = AmountKind.declare(CATALOG, "average_tax_rate", non_negative=True)
"""Average tax rate on the take-home basis, the Alberta return summary's own figure (no form prints
it): the income tax, CPP (Schedule 8 lines 25 and 28), EI (T2204 line 16) together divided by the
salary (`ca/return_employment_income`), as a fraction, so 0.1598 is 15.98%. Paid credits are not
in it. It is 0 when the salary is 0."""

ALBERTA_BRACKET_RATE_LINE_5_RETURN = AmountKind.declare(
    CATALOG, "alberta_bracket_rate_line_5_return", non_negative=True
)
"""Alberta bracket rate, AB428 line 5 "Line 5: Rate": the printed rate of the table 1 column that
line 1 falls in (taxable income up to 181,481 for 2025, 185,111 for 2026), read from AB428 into the
return summary, 0 where the line is blank."""

ALBERTA_BRACKET_RATE_LINE_12_RETURN = AmountKind.declare(
    CATALOG, "alberta_bracket_rate_line_12_return", non_negative=True
)
"""Alberta bracket rate, AB428 line 12 "Line 12: Rate": the printed rate of the table 2 column that
line 1 falls in (taxable income above 181,481 for 2025, 185,111 for 2026), read from AB428 into the
return summary, 0 where the line is blank."""

ALBERTA_BRACKET_RATE_RETURN = AmountKind.declare(
    CATALOG, "alberta_bracket_rate_return", non_negative=True
)
"""Alberta bracket rate: AB428 line 5 plus line 12, of which one is always blank, so the rate of the
bracket the taxable income falls in. Not printed on the form."""

ALBERTA_TAX_AFTER_CREDITS_RETURN = AmountKind.declare(CATALOG, "alberta_tax_after_credits_return")
"""Alberta tax after the credits, AB428 line 68 "Line 66 plus line 67": the one
amount of AB428's export totalled into the return summary's own artifact, the base of the Alberta
rate gate. Signed, as the form prints no floor."""

ALBERTA_RATE_GATE = AmountKind.declare(CATALOG, "alberta_rate_gate", non_negative=True)
"""Alberta rate gate: 0 where the Alberta tax after the credits (AB428 line 68) is 0.00 and 1 where
it is at least one cent, from the `ca-ab/marginal_rate_gate` dataset. A plain figure, not printed on
the form."""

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
30800) plus the EI rate (T1 line 31200), the two contributions that earn a non-refundable credit.
The federal form's export `ca/take_home_marginal_rates.marginal_credit_contribution_rate`, totalled
into the return summary's own artifact. Not printed on the form."""

MARGINAL_FEDERAL_RATE = AmountKind.declare(CATALOG, "marginal_federal_rate", non_negative=True)
"""Federal marginal rate on the take-home basis: the federal rate on a further dollar of salary
after the credits, where the basic federal tax (T1 line 42900) is above zero, and 0 where it is
not, a fraction (0.2 for 20%). The federal form's export
`ca/take_home_marginal_rates.marginal_federal_rate`, totalled into the return summary's own
artifact. Not printed on the form."""

MARGINAL_CONTRIBUTION_RATE = AmountKind.declare(
    CATALOG, "marginal_contribution_rate", non_negative=True
)
"""Contribution rate on a further dollar of salary: the CPP base, first additional and second
additional rates plus the EI rate of T2204 line 16. The federal form's export
`ca/take_home_marginal_rates.marginal_contribution_rate`, totalled into the return summary's own
artifact. Not printed on the form."""

MARGINAL_ALBERTA_CREDIT_RATE = AmountKind.declare(
    CATALOG, "marginal_alberta_credit_rate", non_negative=True
)
"""Alberta non-refundable tax credit rate, AB428 line 53: the `ca-ab/credit_rate` dataset as it is,
with none of the cent rounding the credit box applies. A rate, not printed as its own figure."""

MARGINAL_ALBERTA_CONTRIBUTION_CREDIT_RATE = AmountKind.declare(
    CATALOG, "marginal_alberta_contribution_credit_rate", non_negative=True
)
"""Alberta credit rate on the CPP base and EI of a further dollar of salary: the credit-earning
contribution rate times the Alberta credit rate (AB428 line 53), the Alberta tax the contributions
take off. An exact product, not printed on the form."""

MARGINAL_ALBERTA_BRACKET_RATE = AmountKind.declare(
    CATALOG, "marginal_alberta_bracket_rate", non_negative=True
)
"""Alberta bracket rate on a further dollar of salary, AB428 line 5 or line 12 rate times the part
left in the taxable income. An exact product, not printed on the form."""

MARGINAL_AGE_INCOME_OVER_THRESHOLD = AmountKind.declare(
    CATALOG, "marginal_age_income_over_threshold", non_negative=True
)
"""Worksheet AB428 "Line 58080 - Age amount" line 4 "Line 2 minus line 3 (if negative, enter 0)":
AB428's export totalled into the return summary's own artifact, the net income over the age
threshold, the base of the age threshold gate."""

MARGINAL_AGE_AMOUNT_CLAIMED = AmountKind.declare(
    CATALOG, "marginal_age_amount_claimed", non_negative=True
)
"""The age amount claimed before the printed maximum check (AB428 line 17, worksheet line 7 times
the aged 65 or older count; 0 for a filer under 65 or with no birth year): AB428's export totalled
into the return summary's own artifact, the base of the age amount gate."""

MARGINAL_AGE_THRESHOLD_GATE = AmountKind.declare(
    CATALOG, "marginal_age_threshold_gate", non_negative=True
)
"""Age threshold gate: 0 where the net income over the age threshold is 0.00 and 1 where it is at
least one cent, from the `ca-ab/marginal_rate_gate` dataset: the age amount is falling only over
its threshold. A plain figure, not printed on the form."""

MARGINAL_AGE_AMOUNT_GATE = AmountKind.declare(
    CATALOG, "marginal_age_amount_gate", non_negative=True
)
"""Age amount gate: 0 where the age amount claimed is 0.00 (a filer under 65, no birth year, or an
amount already reduced to nothing) and 1 where it is at least one cent, from the
`ca-ab/marginal_rate_gate` dataset. A plain figure, not printed on the form."""

MARGINAL_AGE_RATE = AmountKind.declare(CATALOG, "marginal_age_rate", non_negative=True)
"""Age amount reduction rate, Worksheet AB428 "Line 58080 - Age amount" line 5 "Applicable rate
15%": the `ca-ab/age_rate` dataset as it is, the fall of the age amount per dollar of net income
over the threshold. A rate, with the cent rounding of the worksheet's line 6 box left off."""

MARGINAL_AGE_REDUCTION_RATE_OVER_THRESHOLD = AmountKind.declare(
    CATALOG, "marginal_age_reduction_rate_over_threshold", non_negative=True
)
"""The age amount reduction rate where the net income is over the age threshold, 0 at or under it.
An exact product, not printed on the form."""

MARGINAL_AGE_REDUCTION_RATE = AmountKind.declare(
    CATALOG, "marginal_age_reduction_rate", non_negative=True
)
"""Fall of the age amount (AB428 line 17) on a further dollar of net income: the reduction rate
where net income is over the threshold and an age amount is still claimed, 0 otherwise. An exact
product, not printed on the form."""

MARGINAL_AGE_PHASE_DOWN_NET_INCOME_RATE = AmountKind.declare(
    CATALOG, "marginal_age_phase_down_net_income_rate", non_negative=True
)
"""Fall of the age amount on a further dollar of salary: its fall per dollar of net income times
the part of the dollar left in the net income. An exact product, not printed on the form."""

MARGINAL_ALBERTA_AGE_CREDIT_RATE = AmountKind.declare(
    CATALOG, "marginal_alberta_age_credit_rate", non_negative=True
)
"""Alberta tax a further dollar of salary adds through the age amount: the fall of the age amount
times the Alberta credit rate (AB428 line 53). An exact product, not printed on the form."""

MARGINAL_ALBERTA_RATE_BEFORE_CREDITS = AmountKind.declare(
    CATALOG, "marginal_alberta_rate_before_credits", non_negative=True
)
"""Alberta rate on a further dollar of salary before the CPP base and EI credits: the bracket rate
times the part left in the taxable income plus the Alberta tax the fall of the age amount adds. An
exact sum, not printed on the form."""

MARGINAL_ALBERTA_RATE_AFTER_CREDITS = AmountKind.declare(
    CATALOG, "marginal_alberta_rate_after_credits", non_negative=True
)
"""Alberta rate on a further dollar of salary after the CPP base and EI credits, before the gate.
An exact difference, floored at zero, not printed on the form."""

ALBERTA_MARGINAL_RATE = AmountKind.declare(CATALOG, "alberta_marginal_rate", non_negative=True)
"""Alberta marginal rate on the take-home basis: the Alberta rate on a further dollar of salary
after the CPP base and EI credits, where the Alberta tax after the credits (AB428 line 68) is above
zero, and 0 where it is not. Not printed on the form."""

MARGINAL_TAX_RATE = AmountKind.declare(CATALOG, "marginal_tax_rate", non_negative=True)
"""Marginal tax rate on the take-home basis: the change in the T1 line 43500 income tax, the CPP and
the EI (T2204 line 16) per further dollar of salary, the sum of the federal marginal rate, the
Alberta marginal rate and the contribution rate, on the return summary. Calculated from the forms'
rates, not printed on the form."""

SCHEDULE_AB_S2_AGE_AMOUNT_LINE_1_INPUT = AmountKind.declare(
    CATALOG, "schedule_ab_s2_age_amount_line_1_input", non_negative=True
)
"""Age amount, Schedule AB(S2) line 1 and line 59020 "Enter the amount from line 58080 of their
Form AB428": the spouse's or common-law partner's figure, an optional input read as 0 when left
out."""

SCHEDULE_AB_S2_AGE_AMOUNT_LINE_1 = AmountKind.declare(
    CATALOG, "schedule_ab_s2_age_amount_line_1", non_negative=True
)
"""Age amount, Schedule AB(S2) line 1 and line 59020 "Enter the amount from line 58080 of their
Form AB428": the input rounded to the cent; line 4 adds it."""

SCHEDULE_AB_S2_PENSION_INCOME_AMOUNT_LINE_2_INPUT = AmountKind.declare(
    CATALOG, "schedule_ab_s2_pension_income_amount_line_2_input", non_negative=True
)
"""Pension income amount, Schedule AB(S2) line 2 and line 59050 "Enter the amount from line 58360
of their Form AB428. (maximum $1,719)": the spouse's or common-law partner's figure, an optional
input read as 0 when left out."""

SCHEDULE_AB_S2_PENSION_INCOME_AMOUNT_MAXIMUM = AmountKind.declare(
    CATALOG, "schedule_ab_s2_pension_income_amount_maximum", non_negative=True
)
"""Pension income amount maximum, Schedule AB(S2) line 2 "(maximum $1,719)": the printed maximum
line 2 may not exceed, a dataset figure."""

SCHEDULE_AB_S2_PENSION_INCOME_AMOUNT_LINE_2 = AmountKind.declare(
    CATALOG, "schedule_ab_s2_pension_income_amount_line_2", non_negative=True
)
"""Pension income amount, Schedule AB(S2) line 2 and line 59050 "(maximum $1,719)": the input,
checked not to exceed the maximum and passed on unchanged; line 4 adds it."""

SCHEDULE_AB_S2_DISABILITY_AMOUNT_LINE_3_INPUT = AmountKind.declare(
    CATALOG, "schedule_ab_s2_disability_amount_line_3_input", non_negative=True
)
"""Disability amount, Schedule AB(S2) line 3 and line 59070 "Enter the amount from line 58440 of
their Form AB428": the spouse's or common-law partner's figure, an optional input read as 0 when
left out."""

SCHEDULE_AB_S2_DISABILITY_AMOUNT_LINE_3 = AmountKind.declare(
    CATALOG, "schedule_ab_s2_disability_amount_line_3", non_negative=True
)
"""Disability amount, Schedule AB(S2) line 3 and line 59070 "Enter the amount from line 58440 of
their Form AB428": the input rounded to the cent; line 4 adds it."""

SCHEDULE_AB_S2_AMOUNTS_LINE_4 = AmountKind.declare(
    CATALOG, "schedule_ab_s2_amounts_line_4", non_negative=True
)
"""Amounts, Schedule AB(S2) line 4 "Line 4: Add lines 1 to 3. = ^": the sum of the age, pension
income and disability amounts."""

SCHEDULE_AB_S2_TAXABLE_INCOME_LINE_5_INPUT = AmountKind.declare(
    CATALOG, "schedule_ab_s2_taxable_income_line_5_input", non_negative=True
)
"""Taxable income, Schedule AB(S2) line 5 "Enter the amount from line 26000 of their return on line
5 if it is $60,000 or less": the spouse's or common-law partner's taxable income, an optional
input read as 0 when left out."""

SCHEDULE_AB_S2_AB428_TAX_LINE_5_INPUT = AmountKind.declare(
    CATALOG, "schedule_ab_s2_ab428_tax_line_5_input", non_negative=True
)
"""Their AB428 tax, Schedule AB(S2) line 5 "Amount from line 8 or line 15 (whichever applies) of
their Form AB428": the figure divided by 8% when their taxable income is over $60,000, an
optional input read as 0 when left out."""

SCHEDULE_AB_S2_TAXABLE_INCOME_LINE_5 = AmountKind.declare(
    CATALOG, "schedule_ab_s2_taxable_income_line_5", non_negative=True
)
"""Spouse's or common-law partner's taxable income, Schedule AB(S2) line 5 "divided by 8% = ^":
their taxable income at or below $60,000, otherwise their AB428 tax divided by 8%."""

SCHEDULE_AB_S2_AMOUNT_LINE_6_INPUT = AmountKind.declare(
    CATALOG, "schedule_ab_s2_amount_line_6_input", non_negative=True
)
"""Amount, Schedule AB(S2) line 6 "Line 6: Amount from line 58040 of their Form AB428": the
spouse's or common-law partner's figure, an optional input read as 0 when left out."""

SCHEDULE_AB_S2_AMOUNT_LINE_6 = AmountKind.declare(
    CATALOG, "schedule_ab_s2_amount_line_6", non_negative=True
)
"""Amount, Schedule AB(S2) line 6 "Line 6: Amount from line 58040 of their Form AB428": the input
rounded to the cent; line 9 adds it."""

SCHEDULE_AB_S2_AMOUNT_LINE_7_INPUT = AmountKind.declare(
    CATALOG, "schedule_ab_s2_amount_line_7_input", non_negative=True
)
"""Amount, Schedule AB(S2) line 7 "Line 7: Amount from line 32 of their Form AB428": the spouse's
or common-law partner's figure, an optional input read as 0 when left out."""

SCHEDULE_AB_S2_AMOUNT_LINE_7 = AmountKind.declare(
    CATALOG, "schedule_ab_s2_amount_line_7", non_negative=True
)
"""Amount, Schedule AB(S2) line 7 "Line 7: Amount from line 32 of their Form AB428": the input
rounded to the cent; line 9 adds it."""

SCHEDULE_AB_S2_AMOUNT_LINE_8_INPUT = AmountKind.declare(
    CATALOG, "schedule_ab_s2_amount_line_8_input", non_negative=True
)
"""Amount, Schedule AB(S2) line 8 "Line 8: Amount from line 58560 of their Form AB428": the
spouse's or common-law partner's figure, an optional input read as 0 when left out."""

SCHEDULE_AB_S2_AMOUNT_LINE_8 = AmountKind.declare(
    CATALOG, "schedule_ab_s2_amount_line_8", non_negative=True
)
"""Amount, Schedule AB(S2) line 8 "Line 8: Amount from line 58560 of their Form AB428": the input
rounded to the cent; line 9 adds it."""

SCHEDULE_AB_S2_AMOUNTS_LINE_9 = AmountKind.declare(
    CATALOG, "schedule_ab_s2_amounts_line_9", non_negative=True
)
"""Amounts, Schedule AB(S2) line 9 "Line 9: Add lines 6 to 8. = ^": the sum of lines 6 to 8."""

SCHEDULE_AB_S2_ADJUSTED_TAXABLE_INCOME_LINE_10 = AmountKind.declare(
    CATALOG, "schedule_ab_s2_adjusted_taxable_income_line_10", non_negative=True
)
"""Adjusted taxable income, Schedule AB(S2) line 10 and line 59120 "Line 5 minus line 9 (if
negative, enter "0")": the spouse's or common-law partner's adjusted taxable income, not below
0."""

SCHEDULE_AB_S2_AMOUNTS_TRANSFERRED_LINE_11 = AmountKind.declare(
    CATALOG, "schedule_ab_s2_amounts_transferred_line_11", non_negative=True
)
"""Provincial amounts transferred, Schedule AB(S2) line 11 "Line 4 minus line 10 (if negative,
enter "0") Enter this amount on line 58640 of your Form AB428": line 4 less line 10, not below
0; AB428 line 42 reads it."""

AB428_AMOUNTS_TRANSFERRED_LINE_42 = AmountKind.declare(
    CATALOG, "ab428_amounts_transferred_line_42", non_negative=True
)
"""Amounts transferred from your spouse or common-law partner, AB428 line 42 and line 58640
"Amounts transferred from your spouse or common-law partner (attach Schedule AB(S2))": a record
total of the Schedule AB(S2) export (line 11), 0 without spouse figures; line 43 adds it."""
