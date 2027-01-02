"""The Northwest Territories artifact catalog: its own kinds, named from NT428.

Amounts are `Decimal`, non-negative unless the form prints no floor. Federal kinds come from
`tax_engine.jurisdictions.ca.catalog`; identifiers are stable.
"""

from __future__ import annotations

from tax_engine.domain.artifact import ArtifactCatalog
from tax_engine.domain.kinds import AmountKind, CountKind
from tax_engine.domain.registry import Namespace
from tax_engine.jurisdictions.ca_nt import NAMESPACE

CATALOG = ArtifactCatalog(Namespace(NAMESPACE))


NT428_TAXABLE_INCOME_LINE_1 = AmountKind.declare(
    CATALOG, "nt428_taxable_income_line_1", non_negative=True
)
"""Taxable income, Form NT428 Line 1 "Enter your taxable income from line 26000 of your return": the
T1 taxable income, read directly by lines 3, 4, 5 and 7."""

NT428_BRACKET_LOWER_BOUND_LINE_3 = AmountKind.declare(
    CATALOG, "nt428_bracket_lower_bound_line_3", non_negative=True
)
"""Lower bound of the column, Form NT428 line 3 "Column 1: Line 1 is $51,964 or less / Line 3:
0.00" (51,964.00; 103,930.00; 168,967.00): the printed lower bound of the column of lines 2 to 8
that line 1 falls in."""

NT428_TAXABLE_INCOME_OVER_LOWER_BOUND_LINE_4 = AmountKind.declare(
    CATALOG, "nt428_taxable_income_over_lower_bound_line_4", non_negative=True
)
"""Taxable income over the lower bound, NT428 line 4 "Line 4: Line 2 minus line 3 (cannot be
negative)": line 1 minus line 3, not below zero."""

NT428_BRACKET_RATE_LINE_5 = AmountKind.declare(
    CATALOG, "nt428_bracket_rate_line_5", non_negative=True
)
"""Rate of the column, Form NT428 line 5 "Column 1: Line 1 is $51,964 or less / Line 5: Rate 5.9%"
(8.6%; 12.2%; 14.05%): the printed rate of the column of lines 2 to 8 that line 1 falls in."""

NT428_TAX_ON_EXCESS_LINE_6 = AmountKind.declare(
    CATALOG, "nt428_tax_on_excess_line_6", non_negative=True
)
"""Tax on the excess, NT428 line 6 "Line 6: Line 4 multiplied by the percentage from line 5": line 4
times the rate of line 5, rounded to the cent."""

NT428_BRACKET_TAX_AT_START_LINE_7 = AmountKind.declare(
    CATALOG, "nt428_bracket_tax_at_start_line_7", non_negative=True
)
"""Tax at the start of the column of lines 2 to 8 (the engine's description; the form prints no
title for line 7), Form NT428 line 7 "Column 1: Line 1 is $51,964 or less / Line 7: 0.00" (3,065.88;
7,534.95; 15,469.47): the figure printed on line 7 of the column that line 1 falls in."""

NT428_TAX_ON_TAXABLE_INCOME_LINE_8 = AmountKind.declare(
    CATALOG, "nt428_tax_on_taxable_income_line_8", non_negative=True
)
"""Northwest Territories tax on taxable income, NT428 line 8 "Line 8: Line 6 plus line 7 Northwest
Territories tax on taxable income": line 6 plus line 7, copied to line 52 and read by the lines
after it."""

WORKSHEET_NT428_AGE_AMOUNT_MAXIMUM_LINE_1 = AmountKind.declare(
    CATALOG, "worksheet_nt428_age_amount_maximum_line_1", non_negative=True
)
"""Worksheet NT428 age amount line 1 "Maximum amount 8,727.00"."""

WORKSHEET_NT428_AGE_AMOUNT_NET_INCOME_LINE_2 = AmountKind.declare(
    CATALOG, "worksheet_nt428_age_amount_net_income_line_2", non_negative=True
)
"""Worksheet NT428 age amount line 2 "Amount from line 23600 of your return"."""

WORKSHEET_NT428_AGE_AMOUNT_INCOME_THRESHOLD_LINE_3 = AmountKind.declare(
    CATALOG, "worksheet_nt428_age_amount_income_threshold_line_3", non_negative=True
)
"""Worksheet NT428 age amount line 3 "Income threshold 45,522.00"."""

WORKSHEET_NT428_AGE_AMOUNT_LINE_4 = AmountKind.declare(
    CATALOG, "worksheet_nt428_age_amount_line_4", non_negative=True
)
"""Worksheet NT428 age amount line 4 "Line 2 minus line 3 (if negative, enter \"0\")"."""

WORKSHEET_NT428_AGE_AMOUNT_LINE_6 = AmountKind.declare(
    CATALOG, "worksheet_nt428_age_amount_line_6", non_negative=True
)
"""Worksheet NT428 age amount line 6 "Line 4 multiplied by the percentage from line 5"."""

WORKSHEET_NT428_AGE_AMOUNT_LINE_7 = AmountKind.declare(
    CATALOG, "worksheet_nt428_age_amount_line_7", non_negative=True
)
"""Worksheet NT428 age amount line 7 "Line 1 minus line 6 (if negative, enter \"0\")": the amount
for NT428 line 10 when the filer was born in 1960 or earlier."""

NT428_AGE_AMOUNT_CLAIMED_LINE_10 = AmountKind.declare(
    CATALOG, "nt428_age_amount_claimed_line_10", non_negative=True
)
"""NT428 line 10: worksheet line 7 when born in 1960 or earlier, 0.00 otherwise, before the check
against the printed maximum."""

NT428_AGE_AMOUNT_LINE_10 = AmountKind.declare(
    CATALOG, "nt428_age_amount_line_10", non_negative=True
)
"""NT428 line 10 "Age amount (if you were born in 1960 or earlier) (use Worksheet NT428)
(maximum $8,727)": worksheet line 7 when born in 1960 or earlier, 0.00 otherwise."""

NT428_AGE_65_OR_OLDER = CountKind.declare(CATALOG, "nt428_age_65_or_older", non_negative=True)
"""Aged 65 or older at the end of the year, read from the T1's `ca/age_65_or_older` (worked out
once there from the year of birth) for the age lines of NT428: 1 or 0, blank when the year is
blank."""

BASIC_PERSONAL_AMOUNT = AmountKind.declare(CATALOG, "basic_personal_amount", non_negative=True)
"""Basic personal amount, NT428 line 9 "Line 9 and line 58040: Basic personal amount Claim $17,842":
the printed $17,842, claimed whole and not income-tested."""

SPOUSE_AMOUNT_BASE = AmountKind.declare(CATALOG, "spouse_amount_base", non_negative=True)
"""Base amount, NT428 line 11 "Base amount 17,842.00": the printed figure the partner's net income
is taken off, claimed whole (`parameters/spouse_amount_base`)."""

NT428_SPOUSE_NET_INCOME_LINE_12 = AmountKind.declare(
    CATALOG, "nt428_spouse_net_income_line_12", non_negative=False
)
"""Spouse's or common-law partner's net income, NT428 line 12 "Your spouse's or common-law
partner's net income from line 23600 of their return": a copy of Schedule 5 line 4, the one input
for that figure. Signed because the form prints no floor; blank where no figure is given."""

NT428_SPOUSE_NET_INCOME_LINE_12_NOT_BELOW_ZERO = AmountKind.declare(
    CATALOG, "nt428_spouse_net_income_line_12_not_below_zero", non_negative=True
)
"""Net income of the spouse or common-law partner as line 23600 of their return prints it ("if
negative, enter 0"): `nt428_spouse_net_income_line_12` with a negative figure taken as 0; blank
where no figure is given, which is no claim. Not a line of the form."""

NT428_SPOUSE_OR_COMMON_LAW_PARTNER_AMOUNT_LINE_13 = AmountKind.declare(
    CATALOG, "nt428_spouse_or_common_law_partner_amount_line_13", non_negative=True
)
"""Spouse or common-law partner amount, NT428 line 13 (line 58120) "Line 11 minus line 12 (if
negative, enter "0")": line 11 less line 12, not below zero; blank where no partner net income is
given, which is no claim. A part of line 18."""

ELIGIBLE_DEPENDANT_AMOUNT_BASE = AmountKind.declare(
    CATALOG, "eligible_dependant_amount_base", non_negative=True
)
"""Base amount, NT428 line 14 "Base amount 17,842.00": the printed figure the dependant's net income
is taken off, claimed whole (`parameters/eligible_dependant_amount_base`)."""

NT428_ELIGIBLE_DEPENDANT_NET_INCOME_LINE_15 = AmountKind.declare(
    CATALOG, "nt428_eligible_dependant_net_income_line_15", non_negative=False
)
"""Eligible dependant's net income, NT428 line 15 "Your eligible dependant's net income from line
23600 of their return": a copy of Schedule 5 line 30400 line 4, the one input for that figure.
Signed because the form prints no floor; blank where no figure is given."""

NT428_ELIGIBLE_DEPENDANT_NET_INCOME_LINE_15_NOT_BELOW_ZERO = AmountKind.declare(
    CATALOG, "nt428_eligible_dependant_net_income_line_15_not_below_zero", non_negative=True
)
"""Net income of the eligible dependant as line 23600 of their return prints it ("if negative, enter
0"): `nt428_eligible_dependant_net_income_line_15` with a negative figure taken as 0; blank where
no figure is given, which is no claim. Not a line of the form."""

NT428_ELIGIBLE_DEPENDANT_AMOUNT_LINE_16 = AmountKind.declare(
    CATALOG, "nt428_eligible_dependant_amount_line_16", non_negative=True
)
"""Amount for an eligible dependant, NT428 line 16 (line 58160) "Line 14 minus line 15 (if negative,
enter "0")": line 14 less line 15, not below zero; blank where no dependant net income is given,
which is no claim. Checked against line 13 (`nt428_credits_line_16_claim_check.yaml`), then read by
line 18 as `nt428_eligible_dependant_amount_allowed`."""

NT428_LINE_16_SPOUSE_OR_COMMON_LAW_PARTNER = CountKind.declare(
    CATALOG, "nt428_line_16_spouse_or_common_law_partner", non_negative=True
)
"""Spouse or common-law partner on December 31, read from the T1's checked answer
(`ca/spouse_or_common_law_partner_on_december_31_checked`) for the rules of Schedule 5 line 30400
that NT428 line 16 follows: 1 or 0."""

NT428_LINE_16_PARTNER_LIVED_WITH_SUPPORTED_OR_SUPPORTED_BY = CountKind.declare(
    CATALOG, "nt428_line_16_partner_lived_with_supported_or_supported_by", non_negative=True
)
"""Living with, supporting or being supported by a partner, read from Schedule 5's answer
(`ca/partner_lived_with_supported_or_supported_by`) for NT428 line 16; blank when not given."""

NT428_LINE_16_PARTNER_LIVED_WITH_SUPPORTED_OR_SUPPORTED_BY_CHECKED = CountKind.declare(
    CATALOG,
    "nt428_line_16_partner_lived_with_supported_or_supported_by_checked",
    non_negative=True,
)
"""The answer of `ca-nt/nt428_line_16_partner_lived_with_supported_or_supported_by` after the check
that it is 0 or 1 (`ca/yes_or_no_count`), a blank read as 1, as Schedule 5 reads it."""

NT428_ELIGIBLE_DEPENDANT_CLAIM_ALLOWED = CountKind.declare(
    CATALOG, "nt428_eligible_dependant_claim_allowed", non_negative=True
)
"""Whether NT428 line 16 may be claimed beside line 13, from the rule of Schedule 5 line 30400 ("If
you did not claim an amount on line 30300 of your return, you may be able to claim the amount for
one eligible dependant", and its first condition on a partner lived with): 0 when an amount is
claimed on line 13 and on line 16, or when there was a partner, lived with, supported or supported
by, and an amount is claimed on line 16, else 1, a starting count (see
`ca-nt/nt428_eligible_dependant_claim_allowed_checked`)."""

NT428_ELIGIBLE_DEPENDANT_CLAIM_ALLOWED_CHECKED = CountKind.declare(
    CATALOG, "nt428_eligible_dependant_claim_allowed_checked", non_negative=True
)
"""Whether NT428 line 16 may be claimed beside line 13, checked: the count of
`ca-nt/nt428_eligible_dependant_claim_allowed` when it is 1, the only value produced. A count of 0
is an input error, not capped, so the amounts of line 13 and line 16 are never credited together."""

NT428_ELIGIBLE_DEPENDANT_AMOUNT_ALLOWED = AmountKind.declare(
    CATALOG, "nt428_eligible_dependant_amount_allowed", non_negative=True
)
"""Amount for an eligible dependant claimed once the claim is checked: line 16 times the checked
count of 1; blank where line 16 is blank. A figure no form prints, which line 18 adds."""

NT428_INFIRM_DEPENDANTS_AMOUNT_LINE_17 = AmountKind.declare(
    CATALOG, "nt428_infirm_dependants_amount_line_17", non_negative=True
)
"""Amount for infirm dependants age 18 or older (use Worksheet NT428), NT428 line 17 "Line 17 and
line 58200: Amount for infirm dependants age 18 or older (use Worksheet NT428)": the amount as
the filer gives it, an optional input; a blank input is read as blank."""

NT428_CREDITS_SUBTOTAL_LINE_18 = AmountKind.declare(
    CATALOG, "nt428_credits_subtotal_line_18", non_negative=True
)
"""Credits subtotal, NT428 line 18 "Line 18: Add lines 9, 10, 13, 16, and 17.": the basic personal
amount plus the age amount, the spouse or common-law partner amount (line 13), the amount for an
eligible dependant (line 16) and the optional line 17, each read as 0 when blank."""

NT428_CPP_CONTRIBUTIONS_LINE_19 = AmountKind.declare(
    CATALOG, "nt428_cpp_contributions_line_19", non_negative=True
)
"""CPP or QPP contributions, NT428 line 19 and line 58240 "Amount from line 30800 of your return": a
copy of Schedule 8 line 25, the CPP base contributions on the return."""

NT428_QPP_CONTRIBUTIONS_LINE_20 = AmountKind.declare(
    CATALOG, "nt428_qpp_contributions_line_20", non_negative=True
)
"""Amount from line 31000 of your return, NT428 line 20 and line 58280: a record total of the T1's
export (`ca/self_employment_cpp_qpp_contributions_line_31000`), 0 for a salary-only caller."""

NT428_EI_PREMIUMS_LINE_21 = AmountKind.declare(
    CATALOG, "nt428_ei_premiums_line_21", non_negative=True
)
"""Employment insurance premiums, NT428 line 21 and line 58300 "Amount from line 31200 of your
return": a copy of T2204 line 16, the EI premiums credit amount."""

NT428_EI_PREMIUMS_LINE_22 = AmountKind.declare(
    CATALOG, "nt428_ei_premiums_line_22", non_negative=True
)
"""Amount from line 31217 of your return, NT428 line 22 and line 58305: a record total of the T1's
export (`ca/ei_premiums_on_self_employment_line_31217`), 0 for a salary-only caller."""

NT428_CPP_EI_AND_OTHER_LINE_23 = AmountKind.declare(
    CATALOG, "nt428_cpp_ei_and_other_line_23", non_negative=True
)
"""CPP and EI amounts, NT428 line 23 "Line 23: Add lines 19 to 22.": the sum of the CPP or QPP
contributions, the self-employment contributions and the EI premiums on lines 19 to 22."""

NT428_CREDITS_SUBTOTAL_LINE_24 = AmountKind.declare(
    CATALOG, "nt428_credits_subtotal_line_24", non_negative=True
)
"""Northwest Territories credits subtotal, NT428 line 24 "Line 24: Line 18 plus line 23": line 18
plus line 23, the personal credits and the CPP and EI credits; line 25 is a copy of it."""

NT428_PENSION_INCOME_AMOUNT_CLAIMED_LINE_26 = AmountKind.declare(
    CATALOG, "nt428_pension_income_amount_claimed_line_26", non_negative=True
)
"""Pension income amount claimed, NT428 line 26 and line 58360 "Pension income amount (maximum
$1,000)": the amount as the filer gives it, an optional input; a blank input is read as blank, and
the line 26 step checks it against the printed maximum."""

NT428_PENSION_INCOME_AMOUNT_MAXIMUM = AmountKind.declare(
    CATALOG, "nt428_pension_income_amount_maximum", non_negative=True
)
"""Pension income amount maximum, printed on NT428 line 26 "(maximum $1,000)": the printed maximum,
from the `ca-nt/pension_income_amount_maximum` dataset; the bound line 26 cannot pass."""

NT428_PENSION_INCOME_AMOUNT_LINE_26 = AmountKind.declare(
    CATALOG, "nt428_pension_income_amount_line_26", non_negative=True
)
"""Pension income amount, NT428 line 26 and line 58360 "Pension income amount (maximum $1,000)": the
entered amount, passed on unchanged when it is at most the printed maximum, blank when left out;
above the maximum it is refused, not capped."""

NT428_CAREGIVER_AMOUNT_LINE_27 = AmountKind.declare(
    CATALOG, "nt428_caregiver_amount_line_27", non_negative=True
)
"""Caregiver amount, NT428 line 27 and line 58400 "Caregiver amount (use Worksheet NT428)": the
amount as the filer gives it, an optional input; a blank input is read as blank."""

NT428_CREDITS_SUBTOTAL_LINE_28 = AmountKind.declare(
    CATALOG, "nt428_credits_subtotal_line_28", non_negative=True
)
"""Northwest Territories credits subtotal, NT428 line 28 "Line 28: Add lines 25 to
27. = ^": line 24 (line 25 copies it) plus the optional lines 26 and 27 read as 0 when blank."""

NT428_DISABILITY_AMOUNT_FOR_SELF_CLAIMED_LINE_29 = CountKind.declare(
    CATALOG, "nt428_disability_amount_for_self_claimed_line_29", non_negative=True
)
"""Disability amount for self claimed, NT428 line 29 and line 58440 "Disability amount for self
(claim $14,469, or if you were under 18 years of age, use Worksheet NT428)": the eligibility claim,
1 when the disability tax credit is approved and the amount is claimed, read as blank when left
out."""

NT428_DISABILITY_AMOUNT_FOR_SELF_CLAIMED_CHECKED_LINE_29 = CountKind.declare(
    CATALOG, "nt428_disability_amount_for_self_claimed_checked_line_29", non_negative=True
)
"""Disability amount for self claim, checked, NT428 line 29: the claim with a blank read as 0,
refused above 1 so the amount cannot be claimed twice."""

DISABILITY_AMOUNT_SELF = AmountKind.declare(CATALOG, "disability_amount_self", non_negative=True)
"""Disability amount for self, NT428 line 29 "Disability amount for self (claim $14,469, or if you
were under 18 years of age, use Worksheet NT428)": the printed $14,469, the amount claimed when the
disability tax credit is approved."""

NT428_DISABILITY_AMOUNT_FOR_SELF_LINE_29 = AmountKind.declare(
    CATALOG, "nt428_disability_amount_for_self_line_29", non_negative=True
)
"""Disability amount for self, NT428 line 29 and line 58440: the printed $14,469 when the claim is
1, 0 when the claim is blank or 0. The under-18 alternative, Worksheet NT428, is not built."""

NT428_DISABILITY_AMOUNT_TRANSFERRED_LINE_30 = AmountKind.declare(
    CATALOG, "nt428_disability_amount_transferred_line_30", non_negative=True
)
"""Disability amount transferred from a dependant, NT428 line 30 and line 58480 "Disability
amount transferred from a dependant (use Worksheet NT428)": the amount as the filer gives it,
an optional input; a blank input is read as blank."""

NT428_CREDITS_SUBTOTAL_LINE_31 = AmountKind.declare(
    CATALOG, "nt428_credits_subtotal_line_31", non_negative=True
)
"""Northwest Territories credits subtotal, NT428 line 31 "Line 31: Add lines 28 to
30. = ^": line 28 plus the optional lines 29 and 30 read as 0 when blank."""

NT428_STUDENT_LOAN_INTEREST_LINE_32 = AmountKind.declare(
    CATALOG, "nt428_student_loan_interest_line_32", non_negative=True
)
"""Interest paid on your student loans, NT428 line 32 and line 58520 "Interest paid on your
student loans (amount from line 31900 of your return)": a record total of the T1's export
(`ca/student_loan_interest_line_31900`), 0 for a salary-only caller."""

NT428_TUITION_AND_EDUCATION_AMOUNTS_LINE_33 = AmountKind.declare(
    CATALOG, "nt428_tuition_and_education_amounts_line_33", non_negative=True
)
"""Tuition and education amounts, NT428 line 33 and line 58560 "Your tuition and
education amounts (attach Schedule NT(S11))": the amount as the filer gives it,
an optional input; a blank input is read as blank."""

NT428_TUITION_AND_EDUCATION_AMOUNTS_TRANSFERRED_LINE_34 = AmountKind.declare(
    CATALOG, "nt428_tuition_and_education_amounts_transferred_line_34", non_negative=True
)
"""Tuition and education amounts transferred from a child or grandchild, NT428 line 34
and line 58600: the amount as the filer gives it, an optional input; a blank input is read as
blank."""

NT428_AMOUNTS_TRANSFERRED_FROM_SPOUSE_LINE_35 = AmountKind.declare(
    CATALOG, "nt428_amounts_transferred_from_spouse_or_partner_line_35", non_negative=True
)
"""Amounts transferred from your spouse or common-law partner, NT428 line 35 and line 58640
"(attach Schedule NT(S2))": a record total of Schedule NT(S2) line 12, 0 when no spouse figures are
given."""

NT428_S2_PARTNER_AGE_65_OR_OLDER = CountKind.declare(
    CATALOG, "nt428_s2_partner_age_65_or_older", non_negative=True
)
"""The spouse or common-law partner aged 65 or older at the end of the year, read from the T1's
`ca/partner_age_65_or_older` (worked out once there from their year of birth) for Schedule NT(S2)
line 1, "Age amount (if your spouse or common-law partner was born in 1960 or earlier)": 1 or 0,
blank when their year is blank."""

NT428_S2_AGE_AMOUNT_LINE_1_INPUT = AmountKind.declare(
    CATALOG, "nt428_s2_age_amount_line_1_input", non_negative=True
)
"""Schedule NT(S2) line 1 and line 59020 "Enter the amount from line 58080 of their Form NT428": the
spouse's age amount as entered, an input read as 0 when left out; line 1 counts it only when they
were born in 1960 or earlier."""

NT428_S2_AGE_AMOUNT_LINE_1 = AmountKind.declare(
    CATALOG, "nt428_s2_age_amount_line_1", non_negative=True
)
"""Schedule NT(S2) line 1 and line 59020 "Age amount (if your spouse or common-law partner was born
in 1960 or earlier): Enter the amount from line 58080 of their Form NT428": the entered amount when
their year of birth shows 65 or older, 0 otherwise."""

NT428_S2_PENSION_INCOME_AMOUNT_LINE_2 = AmountKind.declare(
    CATALOG, "nt428_s2_pension_income_amount_line_2", non_negative=True
)
"""Schedule NT(S2) line 2 and line 59050 "Enter the amount from line 58360 of their Form NT428.
(maximum $1,000)": the spouse's pension income amount as entered, an input read as 0 when left out;
the line 2 step checks it against the printed maximum."""

NT428_S2_PENSION_INCOME_AMOUNT_MAXIMUM_LINE_2 = AmountKind.declare(
    CATALOG, "nt428_s2_pension_income_amount_maximum_line_2", non_negative=True
)
"""Schedule NT(S2) line 2 "(maximum $1,000)": the printed maximum, from the
`ca-nt/s2_pension_income_amount_maximum` dataset; the bound line 2 cannot pass."""

NT428_S2_PENSION_INCOME_AMOUNT_CHECKED_LINE_2 = AmountKind.declare(
    CATALOG, "nt428_s2_pension_income_amount_checked_line_2", non_negative=True
)
"""Schedule NT(S2) line 2 and line 59050 "Enter the amount from line 58360 of their Form NT428.
(maximum $1,000)": the entered amount, passed on unchanged when it is at most the printed maximum, 0
when left out; above the maximum it is refused, not capped."""

NT428_S2_DISABILITY_AMOUNT_LINE_3 = AmountKind.declare(
    CATALOG, "nt428_s2_disability_amount_line_3", non_negative=True
)
"""Schedule NT(S2) line 3 and line 59070 "Enter the amount from line 58440 of their Form NT428": the
spouse's disability amount, an input read as 0 when left out."""

NT428_S2_TUITION_AMOUNT_LINE_4 = AmountKind.declare(
    CATALOG, "nt428_s2_tuition_amount_line_4", non_negative=True
)
"""Schedule NT(S2) line 4 and line 59090 "Enter the territorial amount designated to you from their
forms T2202, TL11A, or TL11C": the tuition and education amounts, an input read as 0 when left
out."""

NT428_S2_TRANSFERABLE_AMOUNTS_LINE_5 = AmountKind.declare(
    CATALOG, "nt428_s2_transferable_amounts_line_5", non_negative=True
)
"""Schedule NT(S2) line 5 "Add lines 1 to 4.": the spouse's age amount, pension income amount (after
its maximum check), disability amount and tuition and education amounts."""

NT428_S2_TRANSFERABLE_AMOUNTS_CHECKED_LINE_5 = AmountKind.declare(
    CATALOG, "nt428_s2_transferable_amounts_checked_line_5", non_negative=True
)
"""Schedule NT(S2) line 5, passed on unchanged once their line 26000 or their Form NT428 line 8 is
given: line 5 above 0 with both left out is refused. Not a line of the form."""

NT428_S2_SPOUSE_TAXABLE_INCOME_LINE_6_INPUT = AmountKind.declare(
    CATALOG, "nt428_s2_spouse_taxable_income_line_6_input", non_negative=True
)
"""Schedule NT(S2) line 6 "Enter the amount from line 26000 of their return on line 6 if it is
$51,964 or less": their taxable income, an input read as blank when left out."""

NT428_S2_SPOUSE_TAX_LINE_6_INPUT = AmountKind.declare(
    CATALOG, "nt428_s2_spouse_tax_line_6_input", non_negative=True
)
"""Schedule NT(S2) line 6 "Amount from line 8 of their Form NT428 divided by 5.9%": their line 8,
an input read as blank when left out."""

NT428_S2_SPOUSE_INCOME_LINE_6 = AmountKind.declare(
    CATALOG, "nt428_s2_spouse_income_line_6", non_negative=True
)
"""Schedule NT(S2) line 6 "Enter the amount from line 26000 of their return on line 6 if it is
$51,964 or less. If it is more than $51,964, enter the result of the following calculation: Amount
from line 8 of their Form NT428 divided by 5.9%": their taxable income up to the threshold, above
it their line 8 divided by the rate."""

NT428_S2_LINE_7_INPUT = AmountKind.declare(CATALOG, "nt428_s2_line_7_input", non_negative=True)
"""Schedule NT(S2) line 7 "Amount from line 58040 of their Form NT428": an input read as blank when
left out."""

NT428_S2_LINE_8_INPUT = AmountKind.declare(CATALOG, "nt428_s2_line_8_input", non_negative=True)
"""Schedule NT(S2) line 8 "Amount from line 23 of their Form NT428": an input read as blank when
left out."""

NT428_S2_LINE_9_INPUT = AmountKind.declare(CATALOG, "nt428_s2_line_9_input", non_negative=True)
"""Schedule NT(S2) line 9 "Amount from line 58560 of their Form NT428": an input read as blank when
left out."""

NT428_S2_LINE_7_CHECKED = AmountKind.declare(CATALOG, "nt428_s2_line_7_checked", non_negative=True)
"""Schedule NT(S2) line 7, passed on unchanged once given: left blank while line 5 is above 0 it is
refused, 0 when line 5 is 0. Not a line of the form."""

NT428_S2_LINE_8_CHECKED = AmountKind.declare(CATALOG, "nt428_s2_line_8_checked", non_negative=True)
"""Schedule NT(S2) line 8, passed on unchanged once given: left blank while line 5 is above 0 it is
refused, 0 when line 5 is 0. Not a line of the form."""

NT428_S2_LINE_9_CHECKED = AmountKind.declare(CATALOG, "nt428_s2_line_9_checked", non_negative=True)
"""Schedule NT(S2) line 9, passed on unchanged once given: left blank while line 5 is above 0 it is
refused, 0 when line 5 is 0. Not a line of the form."""

NT428_S2_DEDUCTIONS_LINE_10 = AmountKind.declare(
    CATALOG, "nt428_s2_deductions_line_10", non_negative=True
)
"""Schedule NT(S2) line 10 "Add lines 7 to 9.": the sum of lines 7, 8 and 9."""

NT428_S2_ADJUSTED_INCOME_LINE_11 = AmountKind.declare(
    CATALOG, "nt428_s2_adjusted_income_line_11", non_negative=True
)
"""Schedule NT(S2) line 11 and line 59120 "Line 6 minus line 10 (if negative, enter "0")": the
spouse's adjusted taxable income, not below zero."""

NT428_S2_UNUSED_AMOUNTS = AmountKind.declare(CATALOG, "nt428_s2_unused_amounts", non_negative=True)
"""Schedule NT(S2) line 12 "Line 5 minus line 11 (if negative, enter "0")": line 5 less line 11, not
below zero, before the separation rule. Not a line of the form."""

NT428_S2_NOT_SEPARATED_90_DAYS = CountKind.declare(
    CATALOG, "nt428_s2_not_separated_90_days", non_negative=True
)
"""Schedule NT(S2) "You can claim these amounts if you are eligible to claim the equivalent federal
amounts on your federal Schedule 2": the federal schedule's checked answer on separation for 90 days
or more including December 31, 1 when not separated and 0 when separated, which line 12 is counted
by. Not a line of the form."""

NT428_S2_AMOUNTS_TRANSFERRED_LINE_12 = AmountKind.declare(
    CATALOG, "nt428_s2_amounts_transferred_line_12", non_negative=True
)
"""Schedule NT(S2) line 12 "Line 5 minus line 11 (if negative, enter "0") Enter this amount on line
58640 of your Form NT428": the amounts transferred from the spouse, not below zero; the form's
export, read by NT428 line 35."""

NT428_CREDITS_SUBTOTAL_LINE_36 = AmountKind.declare(
    CATALOG, "nt428_credits_subtotal_line_36", non_negative=True
)
"""Northwest Territories credits subtotal, NT428 line 36 "Line 36: Add lines 31 to
35. = ^": line 31 plus the student loan interest, the optional lines 33 and 34 read as 0 when
blank, and line 35 (the amounts transferred from a spouse)."""

NT428_MEDICAL_EXPENSES_LINE_37 = AmountKind.declare(
    CATALOG, "nt428_medical_expenses_line_37", non_negative=True
)
"""Medical expenses, NT428 line 37 and line 58689 "Amount from line 33099 of your return": a
record total of the T1's export (`ca/medical_expenses_line_33099`), 0 for a salary-only
caller."""

NT428_NET_INCOME_LINE_38 = AmountKind.declare(
    CATALOG, "nt428_net_income_line_38", non_negative=True
)
"""Net income, NT428 line 38 "Amount from line 23600 of your return": a record total of the T1's
net income (`ca/t1_taxable_income.net_income`, floored at 0)."""

NT428_MEDICAL_EXPENSES_RATE_AMOUNT_LINE_40 = AmountKind.declare(
    CATALOG, "nt428_medical_expenses_rate_amount_line_40", non_negative=True
)
"""Net income multiplied by 3%, NT428 line 40 "Line 38 multiplied by the percentage from line
39": line 38 times the printed line 39 rate, rounded half-up to the cent."""

NT428_MEDICAL_EXPENSES_LIMITED_AMOUNT_LINE_41 = AmountKind.declare(
    CATALOG, "nt428_medical_expenses_limited_amount_line_41", non_negative=True
)
"""Line 40 limited to $2,834, NT428 line 41 "Enter whichever is less: $2,834 or the amount on
line 40": the lesser of the printed $2,834 and line 40."""

NT428_MEDICAL_EXPENSES_OVER_LIMIT_LINE_42 = AmountKind.declare(
    CATALOG, "nt428_medical_expenses_over_limit_line_42", non_negative=True
)
"""Medical expenses over the limit, NT428 line 42 "Line 37 minus line 41 (if negative, enter
"0")": line 37 less line 41, not below zero."""

NT428_OTHER_DEPENDANTS_MEDICAL_EXPENSES_LINE_43 = AmountKind.declare(
    CATALOG, "nt428_other_dependants_medical_expenses_line_43", non_negative=True
)
"""Allowable medical expenses for other dependants, NT428 line 43 and line 58729 "Allowable
amount of medical expenses for other dependants (use Worksheet NT428)": the amount as
the filer gives it, an optional input; a blank input is read as blank."""

NT428_MEDICAL_EXPENSES_ALLOWABLE_LINE_44 = AmountKind.declare(
    CATALOG, "nt428_medical_expenses_allowable_line_44", non_negative=True
)
"""Allowable medical expenses, NT428 line 44 and line 58769 "Line 42 plus line 43 = ^": line 42
plus line 43."""

NT428_CREDITS_TOTAL_LINE_45 = AmountKind.declare(
    CATALOG, "nt428_credits_total_line_45", non_negative=True
)
"""Credits total, NT428 line 45 and line 58800 "Line 36 plus line 44 = ^": the credits subtotal
plus the allowable medical expenses."""

NT428_CREDITS_AT_RATE_LINE_47 = AmountKind.declare(
    CATALOG, "nt428_credits_at_rate_line_47", non_negative=True
)
"""Credits at 5.9%, NT428 line 47 and line 58840 "Line 45 multiplied by the percentage from line 46
= ^": line 45 times the printed line 46 rate, rounded half-up to the cent."""

NT428_DONATIONS_AMOUNT_LINE_48 = AmountKind.declare(
    CATALOG, "nt428_donations_amount_line_48", non_negative=True
)
"""Donations amount, NT428 line 48 box A "Amount from line 13 of your federal Schedule 9": a
record total of Schedule 9's export (`ca/schedule_9.donations_and_gifts_line_13`), 0 for a
salary-only caller."""

NT428_DONATIONS_CREDIT_AT_RATE_LINE_48 = AmountKind.declare(
    CATALOG, "nt428_donations_credit_at_rate_line_48", non_negative=True
)
"""Donations credit at 5.9%, NT428 line 48 box B "Amount from line 13 of your federal Schedule 9
multiplied by 5.9% = ^": the Schedule 9 amount times 5.9%; a blank amount is read as 0."""

NT428_DONATIONS_AMOUNT_LINE_49 = AmountKind.declare(
    CATALOG, "nt428_donations_amount_line_49", non_negative=True
)
"""Donations amount, NT428 line 49 box A "Amount from line 14 of your federal Schedule 9": a
record total of Schedule 9's export (`ca/schedule_9.donations_and_gifts_line_14`), 0 for a
salary-only caller."""

NT428_DONATIONS_CREDIT_AT_RATE_LINE_49 = AmountKind.declare(
    CATALOG, "nt428_donations_credit_at_rate_line_49", non_negative=True
)
"""Donations credit at 14.05%, NT428 line 49 box B "Amount from line 14 of your federal Schedule 9
multiplied by 14.05% = ^": the Schedule 9 amount times 14.05%; a blank amount is read as 0."""

NT428_DONATIONS_AND_GIFTS_CREDIT_LINE_50 = AmountKind.declare(
    CATALOG, "nt428_donations_and_gifts_credit_line_50", non_negative=True
)
"""Donations and gifts credit, NT428 line 50 and line 58969 "Line 48 plus line 49 = ^": line 48
plus line 49."""

NT428_NON_REFUNDABLE_CREDITS_LINE_51 = AmountKind.declare(
    CATALOG, "nt428_non_refundable_credits_line_51", non_negative=True
)
"""Northwest Territories non-refundable tax credits, NT428 line 51 and line 61500 "Line 47 plus line
50 Enter this amount on line 55": line 47 plus line 50, exported for line 55."""

NT428_TAX_ON_SPLIT_INCOME_LINE_53 = AmountKind.declare(
    CATALOG, "nt428_tax_on_split_income_line_53", non_negative=True
)
"""Northwest Territories tax on split income, NT428 line 53 and line 61510 "Line 53 and line 61510:
Northwest Territories tax on split income (complete Form T1206)": the amount as the filer gives it,
an optional input; a blank input is read as blank, and the sum that reads it reads it as 0."""

NT428_TAX_LINE_54 = AmountKind.declare(CATALOG, "nt428_tax_line_54", non_negative=True)
"""Northwest Territories tax before credits, NT428 line 54 "Line 54: Line 52 plus line 53 =": the
tax on taxable income (line 52, a copy of line 8) plus the tax on split income."""

NT428_NON_REFUNDABLE_CREDITS_LINE_55 = AmountKind.declare(
    CATALOG, "nt428_non_refundable_credits_line_55", non_negative=True
)
"""Northwest Territories non-refundable tax credits from line 51, NT428 line 55 "Line 55: Northwest
Territories non-refundable tax credits from line 51": a copy of line 51, read across the forms as
the total of the credits form's line 51 export."""

NT428_DIVIDEND_TAX_CREDIT_LINE_56 = AmountKind.declare(
    CATALOG, "nt428_dividend_tax_credit_line_56", non_negative=True
)
"""Northwest Territories dividend tax credit, NT428 line 56 and line 61520 "Line 56 and line 61520:
Northwest Territories dividend tax credit (use Worksheet NT428)": the amount as the filer gives it,
an optional input; a blank input is read as blank, and the sum that reads it reads it as 0."""

NT428_MINIMUM_TAX_CARRYOVER_LINE_57 = AmountKind.declare(
    CATALOG, "nt428_minimum_tax_carryover_line_57", non_negative=True
)
"""Northwest Territories minimum tax carryover, NT428 line 57 and line 61540 "Line 57 and line
61540: Amount from line 40427 of your return multiplied by 45% =": the amount as the filer gives it,
an optional input; a blank input is read as blank, and the sum that reads it reads it as 0."""

NT428_CREDITS_TOTAL_LINE_58 = AmountKind.declare(
    CATALOG, "nt428_credits_total_line_58", non_negative=True
)
"""Northwest Territories credits total, NT428 line 58 "Line 58: Add lines 55 to 57. =": the
non-refundable credits (line 55) plus the dividend tax credit and the minimum tax carryover."""

NT428_TAX_LINE_59 = AmountKind.declare(CATALOG, "nt428_tax_line_59", non_negative=True)
"""Northwest Territories tax after the credits, NT428 line 59 "Line 59: Line 54 minus line 58 (if
negative, enter "0") =": the tax before credits less the credits, not below 0."""

NT428_ADDITIONAL_TAX_MINIMUM_TAX_LINE_60 = AmountKind.declare(
    CATALOG, "nt428_additional_tax_minimum_tax_line_60", non_negative=True
)
"""Northwest Territories additional tax for minimum tax purposes, NT428 line 60 "Line 60: Amount
from Line 14 of Part 7 of Form T691 multiplied by 45% =": the amount as the filer gives it, an
optional input; a blank input is read as blank, and the sum that reads it reads it as 0."""

NT428_TAX_LINE_61 = AmountKind.declare(CATALOG, "nt428_tax_line_61", non_negative=True)
"""Northwest Territories tax with the additional minimum tax, NT428 line 61 "Line 61: Line 59 plus
line 60 =": line 59 plus the additional tax for minimum tax purposes."""

NT428_TERRITORIAL_FOREIGN_TAX_CREDIT_LINE_62 = AmountKind.declare(
    CATALOG, "nt428_territorial_foreign_tax_credit_line_62", non_negative=True
)
"""Territorial foreign tax credit, NT428 line 62 "Line 62: Territorial foreign tax credit (complete
Form T2036)": the amount as the filer gives it, an optional input; a blank input is read as blank,
and the subtraction that reads it reads it as 0."""

NT428_TAX_LINE_63 = AmountKind.declare(CATALOG, "nt428_tax_line_63", non_negative=True)
"""Northwest Territories tax after the territorial foreign tax credit, NT428 line 63 "Line 63: Line
61 minus line 62 (if negative, enter "0") =": line 61 less the territorial foreign tax credit, not
below 0."""

NT428_POLITICAL_CONTRIBUTION_TAX_CREDIT_CLAIMED_LINE_65 = AmountKind.declare(
    CATALOG, "nt428_political_contribution_tax_credit_claimed_line_65", non_negative=True
)
"""Political contribution tax credit claimed, NT428 line 65 "Northwest Territories political
contribution tax credit (use Worksheet NT428) (maximum $500)": the amount as the filer gives it, an
optional input; a blank input is read as blank, and the line 65 step checks it against the printed
maximum."""

NT428_POLITICAL_CONTRIBUTION_TAX_CREDIT_MAXIMUM = AmountKind.declare(
    CATALOG, "nt428_political_contribution_tax_credit_maximum", non_negative=True
)
"""Political contribution tax credit maximum, printed on NT428 line 65 "(maximum $500)": the printed
maximum, from the `ca-nt/political_contribution_tax_credit_maximum` dataset; the bound line 65
cannot pass."""

NT428_POLITICAL_CONTRIBUTION_TAX_CREDIT_LINE_65 = AmountKind.declare(
    CATALOG, "nt428_political_contribution_tax_credit_line_65", non_negative=True
)
"""Political contribution tax credit, NT428 line 65 "Line 65: Northwest Territories political
contribution tax credit (use Worksheet NT428) (maximum $500)": the entered amount, passed on
unchanged when it is at most the printed maximum, blank when left out; above the maximum it is
refused, not capped."""

NT428_NORTHWEST_TERRITORIES_TAX_LINE_66 = AmountKind.declare(
    CATALOG, "nt428_northwest_territories_tax_line_66", non_negative=True
)
"""Northwest Territories tax, NT428 line 66 "Line 66: Line 63 minus line 65 (if negative, enter "0")
Enter this amount on line 42800 of your return. Northwest Territories tax =": line 63 less the
political contribution tax credit, not below 0; the tax entered on T1 line 42800."""

AVERAGE_TAX_RATE = AmountKind.declare(CATALOG, "average_tax_rate", non_negative=True)
"""Average tax rate on the take-home basis, the Northwest Territories return
summary's own figure
(no form prints it): the income tax, CPP (Schedule 8 lines 25 and 28), EI (T2204 line 16) together
divided by the salary (`ca/return_employment_income`), as a fraction, so 0.1598 is 15.98%. Paid
credits are not in it. It is 0 when the salary is 0."""

NORTHWEST_TERRITORIES_BRACKET_RATE_RETURN = AmountKind.declare(
    CATALOG, "northwest_territories_bracket_rate_return", non_negative=True
)
"""Northwest Territories bracket rate, NT428 line 5 "Line 5: Rate": the printed rate of the column
of the four that line 1 falls in, read from NT428 into the return summary. Not printed on the form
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

MARGINAL_NORTHWEST_TERRITORIES_CREDIT_RATE = AmountKind.declare(
    CATALOG, "marginal_northwest_territories_credit_rate", non_negative=True
)
"""The NT428 credit rate (the printed "Northwest Territories non-refundable tax credit rate"): the
`ca-nt/credit_rate` dataset as it is, with none of the cent rounding the credit box applies. A
rate, not printed as its own figure."""

MARGINAL_NORTHWEST_TERRITORIES_CONTRIBUTION_CREDIT_RATE = AmountKind.declare(
    CATALOG, "marginal_northwest_territories_contribution_credit_rate", non_negative=True
)
"""Northwest Territories credit rate on the CPP base and EI of a further dollar of salary: the
credit-earning contribution rate times the credit rate, the provincial tax the contributions take
off. An exact product, not printed on the form."""

MARGINAL_NORTHWEST_TERRITORIES_BRACKET_RATE = AmountKind.declare(
    CATALOG, "marginal_northwest_territories_bracket_rate", non_negative=True
)
"""Northwest Territories bracket rate on a further dollar of salary: the bracket rate of NT428
line 5 times the part left in the net income. An exact product, not printed on the
form."""

MARGINAL_NORTHWEST_TERRITORIES_RATE_AFTER_CREDITS = AmountKind.declare(
    CATALOG, "marginal_northwest_territories_rate_after_credits", non_negative=True
)
"""Northwest Territories rate on a further dollar of salary after the CPP base and EI credits,
before the age amount fall. An exact difference, floored at
zero, not printed on the form."""

MARGINAL_AGE_INCOME_OVER_THRESHOLD = AmountKind.declare(
    CATALOG, "marginal_age_income_over_threshold", non_negative=True
)
"""Worksheet NT428 "Line 58080 - Age amount" line 4 "Line 2 minus line 3 (if negative, enter 0)":
the NT428 form's export totalled into the return summary's own artifact, the net income over the
age threshold, the base of the age threshold gate."""

MARGINAL_AGE_AMOUNT_CLAIMED = AmountKind.declare(
    CATALOG, "marginal_age_amount_claimed", non_negative=True
)
"""NT428 line 10 before the printed maximum check (worksheet line 7 times the aged 65 or older
count; 0 for a filer under 65 or with no birth year): the NT428 form's export totalled into the
return summary's own artifact, the base of the age amount gate."""

MARGINAL_AGE_THRESHOLD_GATE = AmountKind.declare(
    CATALOG, "marginal_age_threshold_gate", non_negative=True
)
"""Age threshold gate: 0 where the net income over the age threshold is 0.00 and 1 where it is at
least one cent, from the `ca-nt/marginal_rate_gate` dataset: the age amount is falling only over
its threshold. A plain figure, not printed on the form."""

MARGINAL_AGE_AMOUNT_GATE = AmountKind.declare(
    CATALOG, "marginal_age_amount_gate", non_negative=True
)
"""Age amount gate: 0 where the age amount claimed is 0.00 (a filer under 65, no birth year, or an
amount already reduced to nothing) and 1 where it is at least one cent, from the
`ca-nt/marginal_rate_gate` dataset. A plain figure, not printed on the form."""

MARGINAL_AGE_RATE = AmountKind.declare(CATALOG, "marginal_age_rate", non_negative=True)
"""Age amount reduction rate, Worksheet NT428 "Line 58080 - Age amount" line 5 "Applicable rate
15%": the `ca-nt/age_rate` dataset as it is, the fall of the age amount per dollar of net income
over the threshold. A rate, with the cent rounding of the worksheet's line 6 box left off."""

MARGINAL_AGE_REDUCTION_RATE_OVER_THRESHOLD = AmountKind.declare(
    CATALOG, "marginal_age_reduction_rate_over_threshold", non_negative=True
)
"""The age amount reduction rate where the net income is over the age threshold, 0 at or under it.
An exact product, not printed on the form."""

MARGINAL_AGE_REDUCTION_RATE = AmountKind.declare(
    CATALOG, "marginal_age_reduction_rate", non_negative=True
)
"""Fall of the age amount (NT428 line 10) on a further dollar of net income: the reduction rate
where net income is over the threshold and an age amount is still claimed, 0 otherwise. An exact
product, not printed on the form."""

MARGINAL_AGE_PHASE_DOWN_NET_INCOME_RATE = AmountKind.declare(
    CATALOG, "marginal_age_phase_down_net_income_rate", non_negative=True
)
"""Fall of the age amount on a further dollar of salary: its fall per dollar of net income times
the part of the dollar left in the net income. An exact product, not printed on the form."""

MARGINAL_NORTHWEST_TERRITORIES_AGE_CREDIT_RATE = AmountKind.declare(
    CATALOG, "marginal_northwest_territories_age_credit_rate", non_negative=True
)
"""Northwest Territories tax a further dollar of salary adds through the age amount: the fall of the
age amount times the credit rate (NT428 line 49). An exact product, not printed on the form."""

MARGINAL_NORTHWEST_TERRITORIES_RATE_BEFORE_GATE = AmountKind.declare(
    CATALOG, "marginal_northwest_territories_rate_before_gate", non_negative=True
)
"""Northwest Territories rate on a further dollar of salary after the credits plus the age amount
fall, before the line 66 gate. An exact sum, not printed
on the form."""

NORTHWEST_TERRITORIES_TAX_RETURN = AmountKind.declare(
    CATALOG, "northwest_territories_tax_return", non_negative=True
)
"""NT428 line 66 "Line 63 minus line 65 (if negative, enter "0")", the tax that goes to T1 line
42800, read into the return summary. The base of the Northwest Territories rate gate."""

NORTHWEST_TERRITORIES_RATE_GATE = AmountKind.declare(
    CATALOG, "northwest_territories_rate_gate", non_negative=True
)
"""Northwest Territories rate gate: 0 where the Northwest Territories tax (NT428 line
66) is 0.00 and 1 where it is at least one cent, from the
`ca-nt/marginal_rate_gate` dataset. A plain figure, not printed on the form."""

NORTHWEST_TERRITORIES_MARGINAL_RATE = AmountKind.declare(
    CATALOG, "northwest_territories_marginal_rate", non_negative=True
)
"""Northwest Territories marginal rate on the take-home basis: the bracket rate after the CPP
base and EI credits, plus the age amount fall, counted where the Northwest Territories tax
(NT428 line 66) is above zero and 0 where it is not. Not printed on the form."""

MARGINAL_TAX_RATE = AmountKind.declare(CATALOG, "marginal_tax_rate", non_negative=True)
"""Marginal tax rate on the take-home basis: the change in income tax, CPP, CPP2 and EI on a further
dollar of salary, with no credit paid on filing: the sum of the federal marginal rate, the
Northwest Territories marginal rate (which has no surtax or health premium) and the
contribution rate, on the return summary. Not printed on the form."""

MARGINAL_NORTHERN_DEDUCTION_RATE = AmountKind.declare(
    CATALOG, "marginal_northern_deduction_rate", non_negative=True
)
"""Part of a further dollar of salary that the northern residents deduction (T2222, T1 line 25500)
takes off the taxable income: the federal form's export
`ca/take_home_marginal_rates_northern_residents.marginal_northern_deduction_rate`, totalled into the
return summary's own artifact. Not printed on the form."""

MARGINAL_NORTHWEST_TERRITORIES_NORTHERN_DEDUCTION_RATE = AmountKind.declare(
    CATALOG, "marginal_northwest_territories_northern_deduction_rate", non_negative=True
)
"""Northwest Territories tax that the northern residents deduction takes off a further dollar of
salary: the bracket rate of NT428 line 5 times the deduction rate. An exact product, not printed on
the form."""

MARGINAL_NORTHWEST_TERRITORIES_BRACKET_RATE_AFTER_DEDUCTION = AmountKind.declare(
    CATALOG, "marginal_northwest_territories_bracket_rate_after_deduction", non_negative=True
)
"""Northwest Territories bracket rate on a further dollar of salary after the northern residents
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

NT479_NET_INCOME_LINE_1 = AmountKind.declare(CATALOG, "nt479_net_income_line_1", non_negative=True)
"""Net income, Form NT479 Line 1 "Amount from line 23600 of your return": the T1 net income."""

NT479_AMOUNT_CLAIMED_LINE_24400 = AmountKind.declare(
    CATALOG, "nt479_amount_claimed_line_24400", non_negative=True
)
"""Amount claimed on line 24400 of the return, Form NT479 Line 2 "Enter the total of amounts claimed
on line 24400 and line 25000 of your return": the optional T1 line 24400, 0 when blank. A part of
line 2, not a printed line."""

NT479_AMOUNT_CLAIMED_LINE_25000 = AmountKind.declare(
    CATALOG, "nt479_amount_claimed_line_25000", non_negative=True
)
"""Amount claimed on line 25000 of the return, Form NT479 Line 2 "Enter the total of amounts claimed
on line 24400 and line 25000 of your return": the optional T1 line 25000, 0 when blank. A part of
line 2, not a printed line."""

NT479_AMOUNTS_CLAIMED_LINE_2 = AmountKind.declare(
    CATALOG, "nt479_amounts_claimed_line_2", non_negative=True
)
"""Amounts claimed, Form NT479 Line 2 "Enter the total of amounts claimed on line 24400 and line
25000 of your return": the two optional T1 deductions added, 0 when both are blank."""

NT479_NET_INCOME_LESS_AMOUNTS_CLAIMED_LINE_3 = AmountKind.declare(
    CATALOG, "nt479_net_income_less_amounts_claimed_line_3", non_negative=True
)
"""Net income less amounts claimed, Form NT479 Line 3 "Line 1 minus line 2 (if negative, enter
"0")": line 1 less line 2, floored at 0."""

NT479_FOREIGN_INCOME_EXEMPT_UNDER_TREATY_LINE_4 = AmountKind.declare(
    CATALOG, "nt479_foreign_income_exempt_under_treaty_line_4", non_negative=True
)
"""Foreign income exempt under a tax treaty, Form NT479 Line 4 "Line 4 and line 62450: Amount
claimed for foreign income from line 25600 of your return that is exempt under a tax treaty": the
optional T1 line 25600, 0 when blank."""

NT479_ADJUSTED_NET_INCOME_LINE_5 = AmountKind.declare(
    CATALOG, "nt479_adjusted_net_income_line_5", non_negative=True
)
"""Adjusted net income, Form NT479 Line 5 "Line 3 minus line 4 (if negative, enter "0") Adjusted net
income": line 3 less line 4, floored at 0. Line 6 (a copy) reads it, and the credit is worked out
from the column it falls in."""

NT479_BRACKET_LOWER_BOUND_LINE_7 = AmountKind.declare(
    CATALOG, "nt479_bracket_lower_bound_line_7", non_negative=True
)
"""Lower bound of the column, Form NT479 line 7 "Line 7: 0.00" (12,000.00; 48,000.00): the figure
printed on line 7 of the column of lines 6 to 12 that line 5 falls in."""

NT479_ADJUSTED_NET_INCOME_OVER_LOWER_BOUND_LINE_8 = AmountKind.declare(
    CATALOG, "nt479_adjusted_net_income_over_lower_bound_line_8", non_negative=True
)
"""Adjusted net income over the lower bound, Form NT479 line 8 "Line 6 minus line 7 (cannot be
negative)": line 5 less line 7, floored at 0."""

NT479_BRACKET_RATE_LINE_9 = AmountKind.declare(
    CATALOG, "nt479_bracket_rate_line_9", non_negative=True
)
"""Rate of the column, Form NT479 line 9 "Line 9: Rate 2.6%" (1.25%; 1%): the printed rate of the
column of lines 6 to 12 that line 5 falls in."""

NT479_CREDIT_ON_EXCESS_LINE_10 = AmountKind.declare(
    CATALOG, "nt479_credit_on_excess_line_10", non_negative=True
)
"""Credit on the excess, Form NT479 line 10 "Line 8 multiplied by the percentage from line 9": line
8 times the rate of line 9, rounded half-up to the cent."""

NT479_BRACKET_CREDIT_AT_START_LINE_11 = AmountKind.declare(
    CATALOG, "nt479_bracket_credit_at_start_line_11", non_negative=True
)
"""Credit at the start of the column (the engine's description; the form prints no title for line
11), Form NT479 line 11 "Line 11: 0.00" (312.00; 762.00): the figure printed on line 11 of the
column that line 5 falls in."""

NT479_CREDIT_LINE_12 = AmountKind.declare(CATALOG, "nt479_credit_line_12", non_negative=True)
"""Credit, Form NT479 line 12 "Line 10 plus line 11": the credit on the excess plus the figure at
the start of the column, before the maximum."""

NT479_BASIC_CREDIT_LINE_13 = AmountKind.declare(
    CATALOG, "nt479_basic_credit_line_13", non_negative=True
)
"""Basic credit for self, Form NT479 line 13 "Line 13 and line 62460: Enter the amount from line 12
or $942, whichever applies. Basic credit for self (maximum $942)": line 12, at most $942."""

NT479_BASIC_SUPPLEMENT_FOR_SELF_LINE_14 = AmountKind.declare(
    CATALOG, "nt479_basic_supplement_for_self_line_14", non_negative=True
)
"""Basic supplement for self, Form NT479 line 14 "Line 14: Basic supplement for self 350.00": the
printed figure, from the `ca-nt/cost_of_living_supplement_self` dataset."""

NT479_SPOUSE_OR_COMMON_LAW_PARTNER_LINE_15 = CountKind.declare(
    CATALOG, "nt479_spouse_or_common_law_partner_line_15", non_negative=True
)
"""Had a spouse or common-law partner, Form NT479 line 15 "Line 15 and line 62470: If you had a
spouse or common-law partner on December 31, 2025, enter $350. If not, enter "0"": the filer's
answer, 1 for yes and 0 for no, an optional input. Left out, the T1's shared partner answer is
used; 0 says there was no partner on December 31."""

NT479_SPOUSE_OR_COMMON_LAW_PARTNER_CHECKED_LINE_15 = CountKind.declare(
    CATALOG, "nt479_spouse_or_common_law_partner_checked_line_15", non_negative=True
)
"""Had a spouse or common-law partner, checked, Form NT479 line 15: the answer with a blank read as
1, refused above 1 so the amount cannot be claimed twice."""

NT479_PARTNER_ANSWER = CountKind.declare(CATALOG, "nt479_partner_answer", non_negative=True)
"""Shared partner answer, Form NT479 line 15 "If you had a spouse or common-law partner on December
31, 2025": 1 or 0 from the T1's checked answer, also 1 for a partner who died during the year. Not a
printed line."""

NT479_SPOUSE_OR_COMMON_LAW_PARTNER = CountKind.declare(
    CATALOG, "nt479_spouse_or_common_law_partner", non_negative=True
)
"""Had a spouse or common-law partner, Form NT479 line 15 "If you had a spouse or common-law partner
on December 31, 2025": the shared answer times the checked line 15 answer, 1 or 0. Not a printed
line."""

NT479_SUPPLEMENT_FOR_SPOUSE_CLAIM_LINE_15 = AmountKind.declare(
    CATALOG, "nt479_supplement_for_spouse_claim_line_15", non_negative=True
)
"""Supplement for spouse claim, Form NT479 line 15 "enter $350": the printed figure, from the
`ca-nt/cost_of_living_supplement_spouse` dataset. Not a printed line."""

NT479_SUPPLEMENT_FOR_SPOUSE_LINE_15 = AmountKind.declare(
    CATALOG, "nt479_supplement_for_spouse_line_15", non_negative=True
)
"""Supplement for spouse or common-law partner, Form NT479 line 15 "If you had a spouse or
common-law partner on December 31, 2025, enter $350. If not, enter "0"": the printed 350 with a
spouse or common-law partner, 0.00 otherwise."""

NT479_SUPPLEMENT_LINE_16 = AmountKind.declare(
    CATALOG, "nt479_supplement_line_16", non_negative=True
)
"""Supplement, Form NT479 line 16 "Line 14 plus line 15": the basic supplement for self plus the
supplement for a spouse or common-law partner."""

NT479_SPOUSE_BASIC_CREDIT_ENTERED = AmountKind.declare(
    CATALOG, "nt479_spouse_basic_credit_entered", non_negative=True
)
"""Basic credit for self from the spouse's Form NT479 as the filer enters it, Form NT479 line 18
"Line 18 and line 62480: If you had a spouse or common-law partner on December 31, 2025, enter
the basic credit for self from their Form NT479. If not, enter "0"": an optional input, read as
blank when left out. Not a printed line."""

NT479_SPOUSE_BASIC_CREDIT_ENTERED_IF_SPOUSE = AmountKind.declare(
    CATALOG, "nt479_spouse_basic_credit_entered_if_spouse", non_negative=True
)
"""Entered basic credit with a partner, Form NT479 line 18 "enter the basic credit for self from
their Form NT479": the figure entered for a filer with a spouse or common-law partner, 0.00
without one, blank when none is entered. Not a printed line."""

NT479_PARTNER_NET_INCOME = AmountKind.declare(CATALOG, "nt479_partner_net_income")
"""Partner's net income, Form NT479 line 18 "enter the basic credit for self from their Form NT479":
Schedule 5's figure, signed, 0 when blank. Not a printed line."""

NT479_PARTNER_ADJUSTED_NET_INCOME = AmountKind.declare(
    CATALOG, "nt479_partner_adjusted_net_income", non_negative=True
)
"""Partner's adjusted net income, Form NT479 line 18 "enter the basic credit for self from their
Form NT479": their net income, not below zero (their line 5). Not a printed line."""

NT479_PARTNER_BRACKET_LOWER_BOUND = AmountKind.declare(
    CATALOG, "nt479_partner_bracket_lower_bound", non_negative=True
)
"""Partner's lower bound, Form NT479 line 18 "enter the basic credit for self from their Form
NT479": their line 7. Not a printed line."""

NT479_PARTNER_ADJUSTED_NET_INCOME_OVER_LOWER_BOUND = AmountKind.declare(
    CATALOG, "nt479_partner_adjusted_net_income_over_lower_bound", non_negative=True
)
"""Partner's excess, Form NT479 line 18 "enter the basic credit for self from their Form NT479":
their line 8. Not a printed line."""

NT479_PARTNER_BRACKET_RATE = AmountKind.declare(
    CATALOG, "nt479_partner_bracket_rate", non_negative=True
)
"""Partner's rate, Form NT479 line 18 "enter the basic credit for self from their Form NT479": their
line 9. Not a printed line."""

NT479_PARTNER_CREDIT_ON_EXCESS = AmountKind.declare(
    CATALOG, "nt479_partner_credit_on_excess", non_negative=True
)
"""Partner's credit on the excess, Form NT479 line 18 "enter the basic credit for self from their
Form NT479": their line 10. Not a printed line."""

NT479_PARTNER_BRACKET_CREDIT_AT_START = AmountKind.declare(
    CATALOG, "nt479_partner_bracket_credit_at_start", non_negative=True
)
"""Partner's credit at the start of the column, Form NT479 line 18 "enter the basic credit for self
from their Form NT479": their line 11. Not a printed line."""

NT479_PARTNER_CREDIT = AmountKind.declare(CATALOG, "nt479_partner_credit", non_negative=True)
"""Partner's credit, Form NT479 line 18 "enter the basic credit for self from their Form NT479":
their line 12. Not a printed line."""

NT479_PARTNER_BASIC_CREDIT = AmountKind.declare(
    CATALOG, "nt479_partner_basic_credit", non_negative=True
)
"""Partner's basic credit for self, Form NT479 line 18 "enter the basic credit for self from their
Form NT479": their line 13, at most $942, worked out from their net income. Not a printed line."""

NT479_PARTNER_BASIC_CREDIT_IF_SPOUSE = AmountKind.declare(
    CATALOG, "nt479_partner_basic_credit_if_spouse", non_negative=True
)
"""Partner's basic credit with a partner on December 31, Form NT479 line 18 "enter the basic credit
for self from their Form NT479": the worked-out figure, 0.00 without one. Not a printed line."""

NT479_SPOUSE_BASIC_CREDIT_LINE_18 = AmountKind.declare(
    CATALOG, "nt479_spouse_basic_credit_line_18", non_negative=True
)
"""Basic credit for self from the spouse's Form NT479, Form NT479 line 18 "If you had a spouse or
common-law partner on December 31, 2025, enter the basic credit for self from their Form NT479.
If not, enter "0"": the figure worked out from the partner's net income, or a lower one the filer
enters; 0.00 without a partner."""

NT479_BASIC_CREDITS_LINE_19 = AmountKind.declare(
    CATALOG, "nt479_basic_credits_line_19", non_negative=True
)
"""Basic credits, Form NT479 line 19 "Line 17 plus line 18": the basic credit for self (line 17 is a
copy of line 13) plus the spouse's (line 18)."""

NT479_SUPPLEMENT_BEFORE_CONDITIONS = AmountKind.declare(
    CATALOG, "nt479_supplement_before_conditions", non_negative=True
)
"""Supplement before the conditions, Form NT479 line 20 "Line 16 minus line 19 (if negative,
enter "0")": line 16 less line 19, floored at 0, before the under 18
and spouse claimed conditions. Not a printed line."""

NT479_SPOUSE_CLAIMED_SUPPLEMENT = CountKind.declare(
    CATALOG, "nt479_spouse_claimed_supplement", non_negative=True
)
"""Spouse or common-law partner claimed the supplement, Form NT479 line 20 "If you had a spouse or
common-law partner on December 31, 2025, only one of you can claim the cost of living tax credit
supplement for your family. If your spouse or common-law partner claimed the supplement for your
family, enter "0" on line 20 and continue on line 21": the filer's answer, 1 for yes and 0 for no,
an optional input; read as blank when left out."""

NT479_SPOUSE_CLAIMED_SUPPLEMENT_CHECKED = CountKind.declare(
    CATALOG, "nt479_spouse_claimed_supplement_checked", non_negative=True
)
"""Spouse or common-law partner claimed the supplement, checked, Form NT479 line 20: the answer with
a blank read as 0, refused above 1."""

NT479_SUPPLEMENT_CONDITIONS_COUNT_LINE_20 = CountKind.declare(
    CATALOG, "nt479_supplement_conditions_count_line_20", non_negative=True
)
"""Line 20 multiplier, Form NT479 line 20: 0 when the filer was under 18 or the spouse or
common-law partner claimed the supplement for the family, else 1, from the
`ca-nt/nt479_line_20_conditions` dataset. Not a printed line."""

NT479_AGE_18_OR_OLDER = CountKind.declare(CATALOG, "nt479_age_18_or_older", non_negative=True)
"""Aged 18 or older at the end of the year as Form NT479 line 20 reads it ("If you were under 18
years of age on December 31, 2025, enter "0" on line 20"): the T1's `ca/age_18_or_older` (worked out
once there from the year of birth), taken from the export of `ca/t1_lines_copied_by_provinces` by
`core/first_record_count`: 1 or 0, blank when the year is blank."""

NT479_COST_OF_LIVING_SUPPLEMENT_LINE_20 = AmountKind.declare(
    CATALOG, "nt479_cost_of_living_supplement_line_20", non_negative=True
)
"""Cost of living tax credit supplement, Form NT479 line 20 "Line 20 and line 62490: Line 16 minus
line 19 (if negative, enter "0") Cost of living tax credit supplement": line 16 less line 19, 0 for
a filer under 18 and 0 when the spouse or common-law partner claimed the supplement for the
family."""

NT479_BASIC_CREDIT_PLUS_SUPPLEMENT = AmountKind.declare(
    CATALOG, "nt479_basic_credit_plus_supplement", non_negative=True
)
"""Basic credit plus supplement, Form NT479 line 21 "Line 13 plus line 20": the sum before the
printed maximum. Not a printed line."""

NT479_NORTHWEST_TERRITORIES_CREDIT_LINE_21 = AmountKind.declare(
    CATALOG, "nt479_northwest_territories_credit_line_21", non_negative=True
)
"""Northwest Territories credit, Form NT479 line 21 "Line 21 and line 62510: Line 13 plus line 20
Enter this amount on line 47900 of your return. Northwest Territories credit (maximum $942)": the
basic credit plus the supplement, at most $942. Supplied for T1 line 47900."""
