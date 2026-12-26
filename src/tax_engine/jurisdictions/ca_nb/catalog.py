"""The New Brunswick artifact catalog: New Brunswick's own kinds, named from its forms.

Amounts are `Decimal`, non-negative unless the form prints no floor. Federal kinds come from
`tax_engine.jurisdictions.ca.catalog`; identifiers are stable.
"""

from __future__ import annotations

from tax_engine.domain.artifact import ArtifactCatalog
from tax_engine.domain.kinds import AmountKind, CountKind
from tax_engine.domain.registry import Namespace
from tax_engine.jurisdictions.ca_nb import NAMESPACE

CATALOG = ArtifactCatalog(Namespace(NAMESPACE))

BASIC_PERSONAL_AMOUNT = AmountKind.declare(CATALOG, "basic_personal_amount", non_negative=True)
"""Basic personal amount, NB428 line 9 and line 58040 "Basic personal amount Claim $13,396": the
amount claimed, one of the credit amounts that the New Brunswick credits subtotal is built from."""

WORKSHEET_NB428_AGE_AMOUNT_MAXIMUM_LINE_1 = AmountKind.declare(
    CATALOG, "worksheet_nb428_age_amount_maximum_line_1", non_negative=True
)
"""Worksheet NB428 age amount line 1 "Maximum amount 6,037.00"."""

WORKSHEET_NB428_AGE_AMOUNT_NET_INCOME_LINE_2 = AmountKind.declare(
    CATALOG, "worksheet_nb428_age_amount_net_income_line_2", non_negative=True
)
"""Worksheet NB428 age amount line 2 "Amount from line 23600 of your return"."""

WORKSHEET_NB428_AGE_AMOUNT_INCOME_THRESHOLD_LINE_3 = AmountKind.declare(
    CATALOG, "worksheet_nb428_age_amount_income_threshold_line_3", non_negative=True
)
"""Worksheet NB428 age amount line 3 "Income threshold 44,945.00"."""

WORKSHEET_NB428_AGE_AMOUNT_LINE_4 = AmountKind.declare(
    CATALOG, "worksheet_nb428_age_amount_line_4", non_negative=True
)
"""Worksheet NB428 age amount line 4 "Line 2 minus line 3 (if negative, enter \"0\")"."""

WORKSHEET_NB428_AGE_AMOUNT_LINE_6 = AmountKind.declare(
    CATALOG, "worksheet_nb428_age_amount_line_6", non_negative=True
)
"""Worksheet NB428 age amount line 6 "Line 4 multiplied by the percentage from line 5"."""

WORKSHEET_NB428_AGE_AMOUNT_LINE_7 = AmountKind.declare(
    CATALOG, "worksheet_nb428_age_amount_line_7", non_negative=True
)
"""Worksheet NB428 age amount line 7 "Line 1 minus line 6 (if negative, enter \"0\")": the amount
for NB428 line 10 when the filer was born in 1960 or earlier."""

NB428_AGE_AMOUNT_CLAIMED_LINE_10 = AmountKind.declare(
    CATALOG, "nb428_age_amount_claimed_line_10", non_negative=True
)
"""NB428 line 10: worksheet line 7 when born in 1960 or earlier, 0.00 otherwise, before the check
against the printed maximum."""

NB428_AGE_AMOUNT_LINE_10 = AmountKind.declare(
    CATALOG, "nb428_age_amount_line_10", non_negative=True
)
"""NB428 line 10 "Age amount (if you were born in 1960 or earlier) (use Worksheet NB428)
(maximum $6,037)": worksheet line 7 when born in 1960 or earlier, 0.00 otherwise."""

SPOUSE_AMOUNT_BASE = AmountKind.declare(CATALOG, "spouse_amount_base", non_negative=True)
"""Base amount, NB428 line 11 "Base amount 11,550.00": the printed figure the partner's net income
is taken off, claimed whole (`parameters/spouse_amount_base`)."""

SPOUSE_AMOUNT_MAXIMUM = AmountKind.declare(CATALOG, "spouse_amount_maximum", non_negative=True)
"""The printed maximum of line 13, NB428 line 13 "(maximum $10,499)"
(`parameters/spouse_amount_maximum`): claimed whole so the line can read it."""

NB428_SPOUSE_NET_INCOME_LINE_12 = AmountKind.declare(
    CATALOG, "nb428_spouse_net_income_line_12", non_negative=False
)
"""Spouse's or common-law partner's net income, NB428 line 12 "Your spouse's or common-law
partner's net income from line 23600 of their return": a copy of Schedule 5 line 4, the one input
for that figure. Signed because the form prints no floor; blank where no figure is given. The
second part of the form reads it as line 70 column 2 (line 72)."""

NB428_SPOUSE_NET_INCOME_FROM_LINE_12_LINE_70 = AmountKind.declare(
    CATALOG, "nb428_spouse_net_income_from_line_12_line_70", non_negative=False
)
"""The partner's net income as NB428 line 70 column 2 takes it from line 12 (the form's second part
reads line 12 of its first part). Signed like line 12; blank where no figure is given."""

NB428_SPOUSE_NET_INCOME_LINE_12_NOT_BELOW_ZERO = AmountKind.declare(
    CATALOG, "nb428_spouse_net_income_line_12_not_below_zero", non_negative=True
)
"""Net income of the spouse or common-law partner as line 23600 of their return prints it ("if
negative, enter 0"): `nb428_spouse_net_income_line_12` with a negative figure taken as 0; blank
where no figure is given, which is no claim. Not a line of the form."""

NB428_SPOUSE_AMOUNT_BEFORE_MAXIMUM_LINE_13 = AmountKind.declare(
    CATALOG, "nb428_spouse_amount_before_maximum_line_13", non_negative=True
)
"""NB428 line 13 "Line 11 minus line 12 (if negative, enter "0")" before the printed maximum:
line 11 less line 12, not below zero; blank where line 12 is blank."""

NB428_SPOUSE_AMOUNT_LINE_13 = AmountKind.declare(
    CATALOG, "nb428_spouse_amount_line_13", non_negative=True
)
"""Spouse or common-law partner amount, NB428 line 13 (line 58120) "Line 11 minus line 12 (if
negative, enter "0") (maximum $10,499)": the lesser of that difference and the printed maximum;
blank where no partner net income is given, which is no claim. A part of line 18."""

ELIGIBLE_DEPENDANT_AMOUNT_BASE = AmountKind.declare(
    CATALOG, "eligible_dependant_amount_base", non_negative=True
)
"""Base amount, NB428 line 14 "Base amount 11,550.00": the printed figure the dependant's net income
is taken off, claimed whole (`parameters/eligible_dependant_amount_base`)."""

ELIGIBLE_DEPENDANT_AMOUNT_MAXIMUM = AmountKind.declare(
    CATALOG, "eligible_dependant_amount_maximum", non_negative=True
)
"""The printed maximum of line 16, NB428 line 16 "(maximum $10,499)"
(`parameters/eligible_dependant_amount_maximum`): claimed whole so the line can read it."""

NB428_ELIGIBLE_DEPENDANT_NET_INCOME_LINE_15 = AmountKind.declare(
    CATALOG, "nb428_eligible_dependant_net_income_line_15", non_negative=False
)
"""Eligible dependant's net income, NB428 line 15 "Your eligible dependant's net income from line
23600 of their return": a copy of Schedule 5 line 30400 line 4, the one input for that figure.
Signed because the form prints no floor; blank where no figure is given."""

NB428_ELIGIBLE_DEPENDANT_NET_INCOME_LINE_15_NOT_BELOW_ZERO = AmountKind.declare(
    CATALOG, "nb428_eligible_dependant_net_income_line_15_not_below_zero", non_negative=True
)
"""Net income of the eligible dependant as line 23600 of their return prints it ("if negative, enter
0"): `nb428_eligible_dependant_net_income_line_15` with a negative figure taken as 0; blank where
no figure is given, which is no claim. Not a line of the form."""

NB428_ELIGIBLE_DEPENDANT_AMOUNT_BEFORE_MAXIMUM_LINE_16 = AmountKind.declare(
    CATALOG, "nb428_eligible_dependant_amount_before_maximum_line_16", non_negative=True
)
"""NB428 line 16 "Line 14 minus line 15 (if negative, enter "0")" before the printed maximum:
line 14 less line 15, not below zero; blank where line 15 is blank."""

NB428_ELIGIBLE_DEPENDANT_AMOUNT_LINE_16 = AmountKind.declare(
    CATALOG, "nb428_eligible_dependant_amount_line_16", non_negative=True
)
"""Amount for an eligible dependant, NB428 line 16 (line 58160) "Line 14 minus line 15 (if negative,
enter "0") (maximum $10,499)": the lesser of that difference and the printed maximum; blank where
no dependant net income is given, which is no claim. A part of line 18."""

NB428_CREDITS_SUBTOTAL_LINE_18 = AmountKind.declare(
    CATALOG, "nb428_credits_subtotal_line_18", non_negative=True
)
"""New Brunswick credits subtotal, NB428 line 18 "Add lines 9, 10, 13, 16, and 17.": the sum of the
personal amounts claimed: the basic personal amount, the age amount, the spouse or common-law
partner amount and the amount for an eligible dependant (the last two blank where no partner or
dependant net income is given, each read as 0)."""

NB428_CPP_CONTRIBUTIONS_LINE_19 = AmountKind.declare(
    CATALOG, "nb428_cpp_contributions_line_19", non_negative=True
)
"""CPP or QPP contributions, NB428 line 19 and line 58240 "Amount from line 30800 of your return": a
copy of Schedule 8 line 25, the CPP base contributions on the return."""

NB428_EI_PREMIUMS_LINE_21 = AmountKind.declare(
    CATALOG, "nb428_ei_premiums_line_21", non_negative=True
)
"""EI premiums credit amount, NB428 line 21 (line 58300) "Amount from line 31200 of your return": a
copy of T2204 line 16, the EI premiums credit amount."""

NB428_CPP_EI_AND_OTHER_LINE_25 = AmountKind.declare(
    CATALOG, "nb428_cpp_ei_and_other_line_25", non_negative=True
)
"""CPP or QPP, EI and other credit amounts, NB428 line 25 "Add lines 19 to 24.": the sum of the CPP
or QPP contributions on line 19 and the EI premiums on line 21, the other lines being blank
optional lines."""

NB428_CREDITS_SUBTOTAL_LINE_26 = AmountKind.declare(
    CATALOG, "nb428_credits_subtotal_line_26", non_negative=True
)
"""New Brunswick credit amounts subtotal, NB428 line 26 "Line 26: Line 18 plus line 25": the
personal amounts plus the CPP or QPP and EI credit amounts, read by the lines that follow."""

NB428_TAXABLE_INCOME_LINE_1 = AmountKind.declare(
    CATALOG, "nb428_taxable_income_line_1", non_negative=True
)
"""Taxable income, Form NB428 Line 1 "Enter your taxable income from line 26000 of your return": the
T1 taxable income, read directly by lines 3, 4, 5 and 7."""

NB428_BRACKET_LOWER_BOUND_LINE_3 = AmountKind.declare(
    CATALOG, "nb428_bracket_lower_bound_line_3", non_negative=True
)
"""Lower bound of the column, Form NB428 line 3 "Column 1: Line 1 is $51,306 or less / Line 3: 0.00"
(51,306.00; 102,614.00; 190,060.00): the printed lower bound of the column of lines 2 to 8 that
line 1 falls in."""

NB428_TAXABLE_INCOME_OVER_LOWER_BOUND_LINE_4 = AmountKind.declare(
    CATALOG, "nb428_taxable_income_over_lower_bound_line_4", non_negative=True
)
"""Taxable income over the lower bound, NB428 line 4 "Line 4: Line 2 minus line 3 (cannot be
negative) =": line 1 minus line 3, not below zero."""

NB428_BRACKET_RATE_LINE_5 = AmountKind.declare(
    CATALOG, "nb428_bracket_rate_line_5", non_negative=True
)
"""Rate of the column, Form NB428 line 5 "Column 1: Line 1 is $51,306 or less / Line 5: Rate 9.4%"
(14%; 16%; 19.5%): the printed rate of the column of lines 2 to 8 that line 1 falls in."""

NB428_TAX_ON_EXCESS_LINE_6 = AmountKind.declare(
    CATALOG, "nb428_tax_on_excess_line_6", non_negative=True
)
"""Tax on the excess, NB428 line 6 "Line 6: Line 4 multiplied by the percentage from line 5 =":
line 4 times the rate of line 5, rounded to the cent."""

NB428_BRACKET_TAX_AT_START_LINE_7 = AmountKind.declare(
    CATALOG, "nb428_bracket_tax_at_start_line_7", non_negative=True
)
"""Tax at the start of the column of lines 2 to 8 (the engine's description; the form prints no
title for line 7), Form NB428 line 7 "Column 1: Line 1 is $51,306 or less / Line 7: 0.00" (4,822.76;
12,005.88; 25,997.24): the figure printed on line 7 of the column that line 1 falls in."""

NB428_TAX_ON_TAXABLE_INCOME_LINE_8 = AmountKind.declare(
    CATALOG, "nb428_tax_on_taxable_income_line_8", non_negative=True
)
"""New Brunswick tax on taxable income, NB428 line 8 "Line 8: Line 6 plus line 7 New Brunswick tax
on taxable income =": line 6 plus line 7, read by line 54 on the tax form."""

NB428_TAX_FROM_LINE_8_LINE_54 = AmountKind.declare(
    CATALOG, "nb428_tax_from_line_8_line_54", non_negative=True
)
"""New Brunswick tax on taxable income copied to NB428 line 54 "New Brunswick tax on taxable income
from line 8" (the form's second part reads line 8 of its first part)."""

NB428_CREDITS_SUBTOTAL_LINE_30 = AmountKind.declare(
    CATALOG, "nb428_credits_subtotal_line_30", non_negative=True
)
"""New Brunswick credits subtotal, NB428 line 30 "Add lines 27 to 29.": line 27 (a copy of line 26),
the pension and caregiver amounts being blank claims."""

NB428_CREDITS_SUBTOTAL_LINE_33 = AmountKind.declare(
    CATALOG, "nb428_credits_subtotal_line_33", non_negative=True
)
"""New Brunswick credits subtotal, NB428 line 33 "Add lines 30 to 32.": line 30, the disability
amounts being blank claims. The second part of the form reads it for line 38."""

NB428_CREDITS_FROM_LINE_33_LINE_38 = AmountKind.declare(
    CATALOG, "nb428_credits_from_line_33_line_38", non_negative=True
)
"""Line 33 as line 38 adds it: NB428 line 38 "Add lines 33 to 37." (the form's second part reads
line 33 of its first part)."""

NB428_STUDENT_LOAN_INTEREST_LINE_34 = AmountKind.declare(
    CATALOG, "nb428_student_loan_interest_line_34", non_negative=True
)
"""Interest paid on your student loans, NB428 line 34 and line 58520 "Interest paid on your student
loans (amount from line 31900 of your return)": a record total of the T1's export
(`ca/student_loan_interest_line_31900`), 0 when the caller has none."""

NB428_TUITION_AND_EDUCATION_AMOUNTS_LINE_35 = AmountKind.declare(
    CATALOG, "nb428_tuition_and_education_amounts_line_35", non_negative=True
)
"""Your tuition and education amounts, NB428 line 35 and line 58560 "Your tuition and education
amounts (attach Schedule NB(S11))": a record total of Schedule NB(S11) line 10."""

NB_S11_UNUSED_AMOUNTS_LINE_1 = AmountKind.declare(
    CATALOG, "nb_s11_unused_amounts_line_1", non_negative=True
)
"""Schedule NB(S11) line 1 "Enter your unused amounts from your 2024 notice of assessment or
reassessment": a caller input, read as 0 when it is left out."""

NB_S11_FEDERAL_TUITION_LINE_2 = AmountKind.declare(
    CATALOG, "nb_s11_federal_tuition_line_2", non_negative=True
)
"""Schedule NB(S11) line 2 and line 59140 "Enter the amount from line 8 of your federal Schedule
11": a caller input, read as 0 when it is left out, because the engine does not build the federal
Schedule 11."""

NB_S11_TOTAL_AVAILABLE_LINE_3 = AmountKind.declare(
    CATALOG, "nb_s11_total_available_line_3", non_negative=True
)
"""Schedule NB(S11) line 3 "Line 1 plus line 2": the total available tuition and education
amounts."""

NB_S11_TAXABLE_INCOME = AmountKind.declare(CATALOG, "nb_s11_taxable_income", non_negative=True)
"""Schedule NB(S11) line 4, the amount from line 26000 of the return (T1 taxable income), the figure
tested against the $51,306 threshold. Not a printed line of the schedule."""

NB_S11_NEW_BRUNSWICK_TAX_ON_TAXABLE_INCOME = AmountKind.declare(
    CATALOG, "nb_s11_new_brunswick_tax_on_taxable_income", non_negative=True
)
"""Schedule NB(S11) line 4, the "Amount from line 8 of your Form NB428" that is divided by 9.4% over
the threshold. Not a printed line of the schedule."""

NB_S11_INCOME_BASE_LINE_4 = AmountKind.declare(
    CATALOG, "nb_s11_income_base_line_4", non_negative=True
)
"""Schedule NB(S11) line 4: line 26000 if it is $51,306 or less, otherwise NB428 line 8 divided by
9.4%."""

NB_S11_CREDITS_LINE_5 = AmountKind.declare(CATALOG, "nb_s11_credits_line_5", non_negative=True)
"""Schedule NB(S11) line 5 "Enter the amount from line 33 of your Form NB428"."""

NB_S11_INCOME_BASE_LESS_CREDITS_LINE_6 = AmountKind.declare(
    CATALOG, "nb_s11_income_base_less_credits_line_6", non_negative=True
)
"""Schedule NB(S11) line 6 "Line 4 minus line 5 (if negative, enter "0")"."""

NB_S11_UNUSED_AMOUNTS_CLAIMED_LINE_7 = AmountKind.declare(
    CATALOG, "nb_s11_unused_amounts_claimed_line_7", non_negative=True
)
"""Schedule NB(S11) line 7, the unused tuition and education amounts claimed for 2025: the lesser of
line 1 and line 6."""

NB_S11_REMAINDER_LINE_8 = AmountKind.declare(CATALOG, "nb_s11_remainder_line_8", non_negative=True)
"""Schedule NB(S11) line 8 "Line 6 minus line 7"."""

NB_S11_TUITION_AMOUNT_LINE_9 = AmountKind.declare(
    CATALOG, "nb_s11_tuition_amount_line_9", non_negative=True
)
"""Schedule NB(S11) line 9, the 2025 tuition amount: the lesser of line 2 and line 8."""

NB_S11_AMOUNT_CLAIMED_LINE_10 = AmountKind.declare(
    CATALOG, "nb_s11_amount_claimed_line_10", non_negative=True
)
"""Schedule NB(S11) line 10 "Line 7 plus line 9", your New Brunswick tuition and education amounts
claimed for 2025, entered on NB428 line 58560 (line 35)."""

NB_S11_TOTAL_UNUSED_LINE_13 = AmountKind.declare(
    CATALOG, "nb_s11_total_unused_line_13", non_negative=True
)
"""Schedule NB(S11) line 13 "Line 11 minus line 12", the total unused amount (line 11 is line 3 and
line 12 is line 10)."""

NB_S11_TRANSFERABLE_MAXIMUM_LINE_14 = AmountKind.declare(
    CATALOG, "nb_s11_transferable_maximum_line_14", non_negative=True
)
"""Schedule NB(S11) line 14 "Amount from line 2 of the previous page (maximum $5,000)": line 2, held
to the printed maximum from the `ca-nb/unused_tuition_transfer_maximum` dataset."""

NB_S11_AVAILABLE_TO_TRANSFER_LINE_16 = AmountKind.declare(
    CATALOG, "nb_s11_available_to_transfer_line_16", non_negative=True
)
"""Schedule NB(S11) line 16 "Line 14 minus line 15 (if negative, enter "0")", the unused provincial
tuition amount available to transfer (line 15 is line 9)."""

NB_S11_AMOUNT_TRANSFERRED_LINE_17 = AmountKind.declare(
    CATALOG, "nb_s11_amount_transferred_line_17", non_negative=True
)
"""Schedule NB(S11) line 17 and line 59200, the provincial amount transferred to a designated
individual as the Tuition and Enrolment Certificate shows it: a caller input, read as 0 when it is
left out."""

NB_S11_TRANSFER_TO_PARENT_OR_GRANDPARENT_LINE_17 = CountKind.declare(
    CATALOG, "nb_s11_transfer_to_parent_or_grandparent_line_17", non_negative=True
)
"""Schedule NB(S11) back, Note: the answer, 1 for yes and 0 for no, that the amount is
transferred to the filer's (or their spouse's or common-law partner's) parent or grandparent.
The Tuition and Enrolment Certificate names the designated individual, so it is a caller
input, read as 0 when left out. Not a line of the form."""

NB_S11_TRANSFER_TO_PARENT_OR_GRANDPARENT_CHECKED = CountKind.declare(
    CATALOG, "nb_s11_transfer_to_parent_or_grandparent_checked", non_negative=True
)
"""The answer on the transfer to a parent or grandparent, checked to be 0 or 1 (a blank read as
0). Not a line of the form."""

NB_S11_SPOUSE_CLAIMS_YOU_LINE_17 = CountKind.declare(
    CATALOG, "nb_s11_spouse_claims_you_line_17", non_negative=True
)
"""Schedule NB(S11) back, Note: the answer, 1 for yes and 0 for no, that the filer's spouse or
common- law partner is claiming an amount for them on line 58120 or line 58640 of their Form
NB428. The engine computes one return, so it is a caller input, read as 0 when left out. Not a
line of the form."""

NB_S11_SPOUSE_CLAIMS_YOU_CHECKED = CountKind.declare(
    CATALOG, "nb_s11_spouse_claims_you_checked", non_negative=True
)
"""The answer on the spouse's claim, checked to be 0 or 1 (a blank read as 0). Not a line of the
form."""

NB_S11_TRANSFER_ALLOWED = CountKind.declare(CATALOG, "nb_s11_transfer_allowed", non_negative=True)
"""Schedule NB(S11) back, Note "If your spouse or common-law partner is claiming an amount for
you on line 58120 or line 58640 of their Form NB428, you cannot transfer your unused
provincial tuition amount to your (or your spouse's or common-law partner's) parent or
grandparent": 0 when both answers are yes, else 1 (`ca/count_by_conditions`). Not a line of
the form."""

NB_S11_TRANSFERABLE_AFTER_NOTE = AmountKind.declare(
    CATALOG, "nb_s11_transferable_after_note", non_negative=True
)
"""Line 16 times the count above: the most that line 17 may be, 0 when the Note bars the
transfer. Not a line of the form."""

NB_S11_AMOUNT_TRANSFERRED_CHECKED_LINE_17 = AmountKind.declare(
    CATALOG, "nb_s11_amount_transferred_checked_line_17", non_negative=True
)
"""Schedule NB(S11) line 17, the amount transferred: the entered amount, passed on unchanged when it
is at most line 16; above line 16 it is refused, not capped."""

NB_S11_CARRY_FORWARD_LINE_18 = AmountKind.declare(
    CATALOG, "nb_s11_carry_forward_line_18", non_negative=True
)
"""Schedule NB(S11) line 18 "Line 13 minus line 17", the unused provincial tuition and education
amounts available to carry forward to a future year."""

NB428_TUITION_AMOUNTS_TRANSFERRED_FROM_CHILD_OR_GRANDCHILD_LINE_36 = AmountKind.declare(
    CATALOG,
    "nb428_tuition_amounts_transferred_from_child_or_grandchild_line_36",
    non_negative=True,
)
"""Tuition amounts transferred from a child or grandchild, NB428 line 36 and line 58600: the amount
as the filer gives it, an optional input; a blank input is read as blank."""

NB428_AMOUNTS_TRANSFERRED_FROM_SPOUSE_LINE_37 = AmountKind.declare(
    CATALOG, "nb428_amounts_transferred_from_spouse_line_37", non_negative=True
)
"""Amounts transferred from your spouse or common-law partner, NB428 line 37 and line 58640 "Line 37
and line 58640: Amounts transferred from your spouse or common-law partner (attach Schedule
NB(S2))": a record total of Schedule NB(S2) line 12, 0 when no spouse figures are given."""

NB428_S2_PARTNER_AGE_65_OR_OLDER = CountKind.declare(
    CATALOG, "nb428_s2_partner_age_65_or_older", non_negative=True
)
"""The spouse or common-law partner aged 65 or older at the end of the year, read from the T1's
`ca/partner_age_65_or_older` (worked out once there from their year of birth) for Schedule NB(S2)
line 1, "Age amount (if your spouse or common-law partner was born in 1960 or earlier)": 1 or 0,
blank when their year is blank."""

NB428_S2_AGE_AMOUNT_LINE_1_INPUT = AmountKind.declare(
    CATALOG, "nb428_s2_age_amount_line_1_input", non_negative=True
)
"""Schedule NB(S2) line 1 and line 59020 "Enter the amount from line 58080 of their Form NB428": the
spouse's age amount as entered, an input read as 0 when left out; line 1 counts it only when they
were born in 1960 or earlier."""

NB428_S2_AGE_AMOUNT_LINE_1 = AmountKind.declare(
    CATALOG, "nb428_s2_age_amount_line_1", non_negative=True
)
"""Schedule NB(S2) line 1 and line 59020 "Age amount (if your spouse or common-law partner was born
in 1960 or earlier): Enter the amount from line 58080 of their Form NB428": the entered amount when
their year of birth shows 65 or older, 0 otherwise."""

NB428_S2_PENSION_INCOME_AMOUNT_LINE_2 = AmountKind.declare(
    CATALOG, "nb428_s2_pension_income_amount_line_2", non_negative=True
)
"""Schedule NB(S2) line 2 and line 59050 "Enter the amount from line 58360 of their Form NB428.
(maximum $1,000)": the spouse's pension income amount as entered, an input read as 0 when left out;
the line 2 step checks it against the printed maximum."""

NB428_S2_PENSION_INCOME_AMOUNT_MAXIMUM_LINE_2 = AmountKind.declare(
    CATALOG, "nb428_s2_pension_income_amount_maximum_line_2", non_negative=True
)
"""Schedule NB(S2) line 2 "(maximum $1,000)": the printed maximum, from the
`ca-nb/s2_pension_income_amount_maximum` dataset; the bound line 2 cannot pass."""

NB428_S2_PENSION_INCOME_AMOUNT_CHECKED_LINE_2 = AmountKind.declare(
    CATALOG, "nb428_s2_pension_income_amount_checked_line_2", non_negative=True
)
"""Schedule NB(S2) line 2 and line 59050 "Enter the amount from line 58360 of their Form NB428.
(maximum $1,000)": the entered amount, passed on unchanged when it is at most the printed maximum, 0
when left out; above the maximum it is refused, not capped."""

NB428_S2_DISABILITY_AMOUNT_LINE_3 = AmountKind.declare(
    CATALOG, "nb428_s2_disability_amount_line_3", non_negative=True
)
"""Schedule NB(S2) line 3 and line 59070 "Enter the amount from line 58440 of their Form NB428": the
spouse's disability amount, an input read as 0 when left out."""

NB428_S2_TUITION_AMOUNT_LINE_4 = AmountKind.declare(
    CATALOG, "nb428_s2_tuition_amount_line_4", non_negative=True
)
"""Schedule NB(S2) line 4 and line 59090 "Enter the provincial amount designated to you from their
forms T2202, TL11A, or TL11C": the tuition and education amounts, an input read as 0 when left
out."""

NB428_S2_TRANSFERABLE_AMOUNTS_LINE_5 = AmountKind.declare(
    CATALOG, "nb428_s2_transferable_amounts_line_5", non_negative=True
)
"""Schedule NB(S2) line 5 "Add lines 1 to 4.": the spouse's age amount, pension income amount (after
its maximum check), disability amount and tuition and education amounts."""

NB428_S2_TRANSFERABLE_AMOUNTS_CHECKED_LINE_5 = AmountKind.declare(
    CATALOG, "nb428_s2_transferable_amounts_checked_line_5", non_negative=True
)
"""Schedule NB(S2) line 5, passed on unchanged once their line 26000 or their Form NB428 line 8 is
given: line 5 above 0 with both left out is refused. Not a line of the form."""

NB428_S2_SPOUSE_TAXABLE_INCOME_LINE_6_INPUT = AmountKind.declare(
    CATALOG, "nb428_s2_spouse_taxable_income_line_6_input", non_negative=True
)
"""Schedule NB(S2) line 6 "Enter the amount from line 26000 of their return on line 6 if it is
$51,306 or less": their taxable income, an input read as blank when left out."""

NB428_S2_SPOUSE_TAX_LINE_6_INPUT = AmountKind.declare(
    CATALOG, "nb428_s2_spouse_tax_line_6_input", non_negative=True
)
"""Schedule NB(S2) line 6 "Amount from line 8 of their Form NB428 divided by 9.4%": their line 8,
an input read as blank when left out."""

NB428_S2_SPOUSE_INCOME_LINE_6 = AmountKind.declare(
    CATALOG, "nb428_s2_spouse_income_line_6", non_negative=True
)
"""Schedule NB(S2) line 6 "Enter the amount from line 26000 of their return on line 6 if it is
$51,306 or less. If it is more than $51,306, enter the result of the following calculation: Amount
from line 8 of their Form NB428 divided by 9.4%": their taxable income up to the threshold, above
it their line 8 divided by the rate."""

NB428_S2_LINE_7_INPUT = AmountKind.declare(CATALOG, "nb428_s2_line_7_input", non_negative=True)
"""Schedule NB(S2) line 7 "Amount from line 58040 of their Form NB428": an input read as blank when
left out."""

NB428_S2_LINE_8_INPUT = AmountKind.declare(CATALOG, "nb428_s2_line_8_input", non_negative=True)
"""Schedule NB(S2) line 8 "Amount from line 25 of their Form NB428": an input read as blank when
left out."""

NB428_S2_LINE_9_INPUT = AmountKind.declare(CATALOG, "nb428_s2_line_9_input", non_negative=True)
"""Schedule NB(S2) line 9 "Amount from line 58560 of their Form NB428": an input read as blank when
left out."""

NB428_S2_LINE_7_CHECKED = AmountKind.declare(CATALOG, "nb428_s2_line_7_checked", non_negative=True)
"""Schedule NB(S2) line 7, passed on unchanged once given: left blank while line 5 is above 0 it is
refused, 0 when line 5 is 0. Not a line of the form."""

NB428_S2_LINE_8_CHECKED = AmountKind.declare(CATALOG, "nb428_s2_line_8_checked", non_negative=True)
"""Schedule NB(S2) line 8, passed on unchanged once given: left blank while line 5 is above 0 it is
refused, 0 when line 5 is 0. Not a line of the form."""

NB428_S2_LINE_9_CHECKED = AmountKind.declare(CATALOG, "nb428_s2_line_9_checked", non_negative=True)
"""Schedule NB(S2) line 9, passed on unchanged once given: left blank while line 5 is above 0 it is
refused, 0 when line 5 is 0. Not a line of the form."""

NB428_S2_DEDUCTIONS_LINE_10 = AmountKind.declare(
    CATALOG, "nb428_s2_deductions_line_10", non_negative=True
)
"""Schedule NB(S2) line 10 "Add lines 7 to 9.": the sum of lines 7, 8 and 9."""

NB428_S2_ADJUSTED_INCOME_LINE_11 = AmountKind.declare(
    CATALOG, "nb428_s2_adjusted_income_line_11", non_negative=True
)
"""Schedule NB(S2) line 11 and line 59120 "Line 6 minus line 10 (if negative, enter "0")": the
spouse's adjusted taxable income, not below zero."""

NB428_S2_UNUSED_AMOUNTS = AmountKind.declare(CATALOG, "nb428_s2_unused_amounts", non_negative=True)
"""Schedule NB(S2) line 12 "Line 5 minus line 11 (if negative, enter "0")": line 5 less line 11, not
below zero, before the separation rule. Not a line of the form."""

NB428_S2_NOT_SEPARATED_90_DAYS = CountKind.declare(
    CATALOG, "nb428_s2_not_separated_90_days", non_negative=True
)
"""Schedule NB(S2) "You can claim these amounts if you are eligible to claim the equivalent federal
amounts on your federal Schedule 2": the federal schedule's checked answer on separation for 90 days
or more including December 31, 1 when not separated and 0 when separated, which line 12 is counted
by. Not a line of the form."""

NB428_S2_AMOUNTS_TRANSFERRED_LINE_12 = AmountKind.declare(
    CATALOG, "nb428_s2_amounts_transferred_line_12", non_negative=True
)
"""Schedule NB(S2) line 12 "Line 5 minus line 11 (if negative, enter "0") Enter this amount on line
58640 of your Form NB428": the amounts transferred from the spouse, not below zero; the form's
export, read by NB428 line 37."""

NB428_CREDITS_SUBTOTAL_LINE_38 = AmountKind.declare(
    CATALOG, "nb428_credits_subtotal_line_38", non_negative=True
)
"""New Brunswick credits subtotal, NB428 line 38 "Add lines 33 to 37."."""

NB428_MEDICAL_EXPENSES_LINE_46 = AmountKind.declare(
    CATALOG, "nb428_medical_expenses_line_46", non_negative=True
)
"""Medical expenses, NB428 line 46 and line 58769 "Line 44 plus line 45": the amount as the filer
gives it, an optional input; a blank input is read as blank."""

NB428_CREDITS_TOTAL_LINE_47 = AmountKind.declare(
    CATALOG, "nb428_credits_total_line_47", non_negative=True
)
"""New Brunswick credits total, NB428 line 47 and line 58800 "Line 38 plus line 46": the credits
subtotal plus the medical expenses."""

NB428_CREDITS_AT_RATE_LINE_49 = AmountKind.declare(
    CATALOG, "nb428_credits_at_rate_line_49", non_negative=True
)
"""Credits at the credit rate, NB428 line 49 and line 58840 "Line 47 multiplied by the percentage
from line 48": line 47 times 9.4%."""

NB428_DONATIONS_AMOUNT_LINE_50 = AmountKind.declare(
    CATALOG, "nb428_donations_amount_line_50", non_negative=True
)
"""Donations amount, NB428 line 50 box A "Amount from line 13 of your federal Schedule 9": a record
total of Schedule 9's export (`ca/schedule_9.donations_and_gifts_line_13`), 0 for a salary-only
caller."""

NB428_DONATIONS_CREDIT_AT_RATE_LINE_50 = AmountKind.declare(
    CATALOG, "nb428_donations_credit_at_rate_line_50", non_negative=True
)
"""Donations credit at 9.4%, NB428 line 50 box B "Amount from line 13 of your federal Schedule 9
multiplied by 9.4% =": the Schedule 9 amount times 9.4%; a blank amount is read as 0."""

NB428_DONATIONS_AMOUNT_LINE_51 = AmountKind.declare(
    CATALOG, "nb428_donations_amount_line_51", non_negative=True
)
"""Donations amount, NB428 line 51 box A "Amount from line 14 of your federal Schedule 9": a record
total of Schedule 9's export (`ca/schedule_9.donations_and_gifts_line_14`), 0 for a salary-only
caller."""

NB428_DONATIONS_CREDIT_AT_RATE_LINE_51 = AmountKind.declare(
    CATALOG, "nb428_donations_credit_at_rate_line_51", non_negative=True
)
"""Donations credit at 17.95%, NB428 line 51 box B "Amount from line 14 of your federal Schedule 9
multiplied by 17.95% =": the Schedule 9 amount times 17.95%; a blank amount is read as 0."""

NB428_DONATIONS_CREDIT_LINE_52 = AmountKind.declare(
    CATALOG, "nb428_donations_credit_line_52", non_negative=True
)
"""Donations and gifts credit, NB428 line 52 and line 58969 "Line 50 plus line 51": line 50 plus
line 51."""

NB428_NON_REFUNDABLE_CREDITS_LINE_53 = AmountKind.declare(
    CATALOG, "nb428_non_refundable_credits_line_53", non_negative=True
)
"""New Brunswick non-refundable tax credits, NB428 line 53 and line 61500 "Line 49 plus line 52":
the credits at the printed rate plus the donations credit; line 57 reads it."""

NB428_TAX_ON_SPLIT_INCOME_LINE_55 = AmountKind.declare(
    CATALOG, "nb428_tax_on_split_income_line_55", non_negative=True
)
"""NB428 line 55 and line 61510 "New Brunswick tax on split income (complete Form T1206)": the
amount as the filer gives it, an optional input; a blank input is read as blank."""

NB428_TAX_BEFORE_CREDITS_LINE_56 = AmountKind.declare(
    CATALOG, "nb428_tax_before_credits_line_56", non_negative=True
)
"""NB428 line 56 "Line 54 plus line 55": the tax on taxable income plus the tax on split income,
line 54 being a copy of line 8."""

NB428_TAX_AFTER_NON_REFUNDABLE_CREDITS_LINE_58 = AmountKind.declare(
    CATALOG, "nb428_tax_after_non_refundable_credits_line_58", non_negative=True
)
"""NB428 line 58 "Line 56 minus line 57 (if negative, enter "0")": line 56 less the non-refundable
credits of line 53, not below zero."""

NB428_DIVIDEND_TAX_CREDIT_LINE_60 = AmountKind.declare(
    CATALOG, "nb428_dividend_tax_credit_line_60", non_negative=True
)
"""NB428 line 60 and line 61520 "New Brunswick dividend tax credit (use Worksheet NB428)": the
amount as the filer gives it, an optional input; a blank input is read as blank."""

NB428_MINIMUM_TAX_CARRYOVER_LINE_61 = AmountKind.declare(
    CATALOG, "nb428_minimum_tax_carryover_line_61", non_negative=True
)
"""NB428 line 61 and line 61540 "Amount from line 40427 of your return multiplied by 57%": the
amount as the filer gives it, an optional input; a blank input is read as blank."""

NB428_DIVIDEND_CREDIT_AND_CARRYOVER_LINE_62 = AmountKind.declare(
    CATALOG, "nb428_dividend_credit_and_carryover_line_62", non_negative=True
)
"""NB428 line 62 "Line 60 plus line 61": the dividend tax credit plus the minimum tax carryover."""

NB428_TAX_LINE_63 = AmountKind.declare(CATALOG, "nb428_tax_line_63", non_negative=True)
"""NB428 line 63 "Line 59 minus line 62 (if negative, enter "0")": line 59, a copy of line 58,
less line 62, not below zero."""

NB428_ADDITIONAL_TAX_MINIMUM_TAX_LINE_64 = AmountKind.declare(
    CATALOG, "nb428_additional_tax_minimum_tax_line_64", non_negative=True
)
"""NB428 line 64 "Form T691: line 1 minus line 2 of Part 7 multiplied by 57%": the amount as the
filer gives it, an optional input; a blank input is read as blank."""

NB428_TAX_WITH_MINIMUM_TAX_LINE_65 = AmountKind.declare(
    CATALOG, "nb428_tax_with_minimum_tax_line_65", non_negative=True
)
"""NB428 line 65 "Line 63 plus line 64": the tax after the dividend credit plus the additional tax
for minimum tax purposes."""

NB428_PROVINCIAL_FOREIGN_TAX_CREDIT_LINE_66 = AmountKind.declare(
    CATALOG, "nb428_provincial_foreign_tax_credit_line_66", non_negative=True
)
"""NB428 line 66 "Provincial foreign tax credit (complete Form T2036)": the amount as the filer
gives it, an optional input; a blank input is read as blank."""

NB428_TAX_LINE_67 = AmountKind.declare(CATALOG, "nb428_tax_line_67", non_negative=True)
"""NB428 line 67 "Line 65 minus line 66 (if negative, enter "0")": line 65 less the provincial
foreign tax credit, not below zero; line 69 reads it."""

NB428_NET_INCOME_LINE_70 = AmountKind.declare(
    CATALOG, "nb428_net_income_line_70", non_negative=False
)
"""Net income, NB428 line 70 "Net income from line 23600 of the return (or the amount you would have
entered if the instructions on line 23600 said "if negative, show in brackets")": the T1 net income
before its floor, so it can be negative; read for the adjusted family income and for the low-income
reduction's printed eligibility test. Column 1 (you);
column 2 (your spouse or common-law partner) is `NB428_SPOUSE_NET_INCOME_LINE_12`, the total that
line 12 already makes."""

NB428_UCCB_REPAYMENT_LINE_21300 = AmountKind.declare(
    CATALOG, "nb428_uccb_repayment_line_21300", non_negative=True
)
"""UCCB repayment, line 21300 of the return, one of the two figures NB428 line 71 totals."""

NB428_RDSP_INCOME_REPAYMENT_LINE_23200 = AmountKind.declare(
    CATALOG, "nb428_rdsp_income_repayment_line_23200", non_negative=True
)
"""RDSP income repayment included on line 23200 of the return, the other figure NB428 line 71
totals."""

NB428_UCCB_RDSP_REPAYMENTS_LINE_71 = AmountKind.declare(
    CATALOG, "nb428_uccb_rdsp_repayments_line_71", non_negative=True
)
"""NB428 line 71 "UCCB repayment (line 21300) and RDSP income repayment (in line 23200)": the two
repayments added."""

NB428_FAMILY_INCOME_LINE_72 = AmountKind.declare(
    CATALOG, "nb428_family_income_line_72", non_negative=False
)
"""NB428 line 72 "Line 70 plus line 71", column 1: the net income plus the UCCB and RDSP
repayments. Signed, as line 70 is; line 74 is where the form floors it."""

NB428_UCCB_REPAYMENT_LINE_21300_COLUMN_2 = AmountKind.declare(
    CATALOG, "nb428_uccb_repayment_line_21300_column_2", non_negative=True
)
"""NB428 line 71 column 2 "Your spouse or common-law partner", the part from line 21300 (UCCB
repayment): an optional input, as the partner's return is not ours.

Not triggered when it is left out: it is blank, and the column 2 total reads it as 0."""

NB428_RDSP_INCOME_REPAYMENT_LINE_23200_COLUMN_2 = AmountKind.declare(
    CATALOG, "nb428_rdsp_income_repayment_line_23200_column_2", non_negative=True
)
"""NB428 line 71 column 2 "Your spouse or common-law partner", the RDSP income repayment included
on line 23200: an optional input, as the partner's return is not ours.

Not triggered when it is left out: it is blank, and the column 2 total reads it as 0."""

NB428_SPOUSE_UCCB_RDSP_REPAYMENTS_LINE_71 = AmountKind.declare(
    CATALOG, "nb428_spouse_uccb_rdsp_repayments_line_71", non_negative=True
)
"""NB428 line 71 column 2 "Your spouse or common-law partner" "UCCB repayment (line 21300) and RDSP
income repayment (in line 23200)": the sum of the two partner inputs, each left out read as 0."""

NB428_SPOUSE_FAMILY_INCOME_LINE_72 = AmountKind.declare(
    CATALOG, "nb428_spouse_family_income_line_72", non_negative=False
)
"""NB428 line 72 column 2 "Your spouse or common-law partner" "Line 70 plus line 71": the partner's
net income plus the partner's UCCB and RDSP repayments. Signed like the partner's net income; a
missing partner net income is read as 0."""

NB428_UCCB_INCOME_LINE_11700 = AmountKind.declare(
    CATALOG, "nb428_uccb_income_line_11700", non_negative=True
)
"""UCCB income, line 11700 of the return, one of the two figures NB428 line 73 totals."""

NB428_RDSP_INCOME_LINE_12500 = AmountKind.declare(
    CATALOG, "nb428_rdsp_income_line_12500", non_negative=True
)
"""RDSP income, line 12500 of the return, the other figure NB428 line 73 totals."""

NB428_UCCB_RDSP_INCOME_LINE_73 = AmountKind.declare(
    CATALOG, "nb428_uccb_rdsp_income_line_73", non_negative=True
)
"""NB428 line 73 "UCCB income (line 11700) and RDSP income (line 12500)", column 1: the two incomes
added."""

NB428_UCCB_INCOME_LINE_11700_COLUMN_2 = AmountKind.declare(
    CATALOG, "nb428_uccb_income_line_11700_column_2", non_negative=True
)
"""NB428 line 73 column 2 "Your spouse or common-law partner", the part from line 11700 (UCCB
income): an optional input, as the partner's return is not ours.

Not triggered when it is left out: it is blank, and the column 2 total reads it as 0."""

NB428_RDSP_INCOME_LINE_12500_COLUMN_2 = AmountKind.declare(
    CATALOG, "nb428_rdsp_income_line_12500_column_2", non_negative=True
)
"""NB428 line 73 column 2 "Your spouse or common-law partner", the part from line 12500 (RDSP
income): an optional input, as the partner's return is not ours.

Not triggered when it is left out: it is blank, and the column 2 total reads it as 0."""

NB428_SPOUSE_UCCB_RDSP_INCOME_LINE_73 = AmountKind.declare(
    CATALOG, "nb428_spouse_uccb_rdsp_income_line_73", non_negative=True
)
"""NB428 line 73 column 2 "Your spouse or common-law partner" "UCCB income (line 11700) and RDSP
income (line 12500)": the sum of the two partner inputs, each left out read as 0."""

NB428_ADJUSTED_FAMILY_INCOME_LINE_74 = AmountKind.declare(
    CATALOG, "nb428_adjusted_family_income_line_74", non_negative=True
)
"""NB428 line 74 "Line 72 minus line 73 (if negative, enter "0")", column 1. Line 75 adds columns 1
and 2 (`NB428_ADJUSTED_FAMILY_INCOME_LINE_75`)."""

NB428_SPOUSE_ADJUSTED_FAMILY_INCOME_LINE_74 = AmountKind.declare(
    CATALOG, "nb428_spouse_adjusted_family_income_line_74", non_negative=True
)
"""NB428 line 74 column 2 "Your spouse or common-law partner" "Line 72 minus line 73 (if negative,
enter "0")".

Not triggered without a partner: it is 0, and line 75 adds it."""

NB428_ADJUSTED_FAMILY_INCOME_LINE_75 = AmountKind.declare(
    CATALOG, "nb428_adjusted_family_income_line_75", non_negative=True
)
"""Adjusted family income, NB428 line 75 "Add the amounts from line 74 of columns 1 and 2, if any.
Enter this amount on line 81": line 74 of column 1 plus line 74 of column 2, which is 0 when no
partner is given. Line 81 is a copy of it and line 83 reads it."""

LOW_INCOME_REDUCTION_BASIC = AmountKind.declare(
    CATALOG, "low_income_reduction_basic", non_negative=True
)
"""Basic reduction, NB428 line 77 and line 61570 "Basic reduction Claim $802": the printed $802,
claimed whole and not income-tested."""

NB428_SPOUSE_OR_COMMON_LAW_PARTNER_ON_DECEMBER_31 = CountKind.declare(
    CATALOG, "nb428_spouse_or_common_law_partner_on_december_31", non_negative=True
)
"""Spouse or common-law partner on December 31, read from the T1's checked answer
(`ca/spouse_or_common_law_partner_on_december_31_checked`) for NB428 line 78: 1 or 0."""

LOW_INCOME_REDUCTION_SPOUSE = AmountKind.declare(
    CATALOG, "low_income_reduction_spouse", non_negative=True
)
"""Reduction for spouse or common-law partner, NB428 line 78 and line 61580 "Reduction for spouse or
common-law partner Claim $802": the printed $802, the amount claimed with a partner."""

NB428_LOW_INCOME_REDUCTION_SPOUSE_LINE_78 = AmountKind.declare(
    CATALOG, "nb428_low_income_reduction_spouse_line_78", non_negative=True
)
"""NB428 line 78 "Reduction for spouse or common-law partner Claim $802": the printed $802 where the
filer had a spouse or common-law partner on December 31, 0.00 where not."""

NB428_ELIGIBLE_DEPENDANT_AMOUNT_LINE_30400 = AmountKind.declare(
    CATALOG, "nb428_eligible_dependant_amount_line_30400", non_negative=True
)
"""The amount for an eligible dependant claimed on line 30400 of the return, which NB428 line 79
tests: a copy of the Schedule 5 amount allowed, 0.00 where nothing is claimed."""

NB428_LOW_INCOME_REDUCTION_DEPENDANT_BEFORE_CHECK_LINE_79 = AmountKind.declare(
    CATALOG, "nb428_low_income_reduction_dependant_before_check_line_79", non_negative=True
)
"""The printed $802 of NB428 line 79 where an amount is claimed for an eligible dependant on line
30400 of the return, before the check against line 78; 0.00 where none is claimed."""

NB428_LOW_INCOME_REDUCTION_DEPENDANT_MOST_LINE_79 = AmountKind.declare(
    CATALOG, "nb428_low_income_reduction_dependant_most_line_79", non_negative=True
)
"""The most NB428 line 79 may be: the figure before the check less line 78, not below 0, so 0 where
line 78 is claimed. The guide says the amount cannot be claimed if line 78 is."""

NB428_LOW_INCOME_REDUCTION_DEPENDANT_LINE_79 = AmountKind.declare(
    CATALOG, "nb428_low_income_reduction_dependant_line_79", non_negative=True
)
"""NB428 line 79 and line 61590 "Reduction for an eligible dependant claimed on line 30400 of your
return Claim $802": the printed $802 where an amount is claimed for an eligible dependant; 0.00
where none is."""

NB428_LOW_INCOME_REDUCTION_LINE_80_BEFORE_MAXIMUM = AmountKind.declare(
    CATALOG, "nb428_low_income_reduction_line_80_before_maximum", non_negative=True
)
"""NB428 line 80 "Add lines 77 to 79" before the printed maximum: lines 77, 78 and 79 added."""

NB428_LOW_INCOME_REDUCTION_LINE_80 = AmountKind.declare(
    CATALOG, "nb428_low_income_reduction_line_80", non_negative=True
)
"""NB428 line 80 "Add lines 77 to 79 (maximum $1,604)": lines 77 to 79 added, not more than the
printed $1,604."""

LOW_INCOME_REDUCTION_BASE_AMOUNT = AmountKind.declare(
    CATALOG, "low_income_reduction_base_amount", non_negative=True
)
"""Base amount, NB428 line 82 "Base amount 21,920.00": the printed figure, the same at every
salary."""

NB428_LINE_83 = AmountKind.declare(CATALOG, "nb428_line_83", non_negative=True)
"""NB428 line 83 "Line 81 minus line 82 (if negative, enter "0")": the adjusted family income over
the base amount, line 81 being a copy of line 75."""

NB428_LINE_85 = AmountKind.declare(CATALOG, "nb428_line_85", non_negative=True)
"""NB428 line 85 "Line 83 multiplied by the percentage from line 84": line 83 at the printed 3%."""

NB428_LINE_86_BEFORE_ELIGIBILITY_TEST = AmountKind.declare(
    CATALOG, "nb428_line_86_before_eligibility_test", non_negative=True
)
"""NB428 line 86 "Line 80 minus line 85 (if negative, enter "0")", before the printed eligibility
test sets it to 0. Not printed as a line of its own."""

LOW_INCOME_REDUCTION_SINGLE_INCOME_LIMIT = AmountKind.declare(
    CATALOG, "low_income_reduction_single_income_limit", non_negative=True
)
"""Single income limit, the NB428 eligibility test "You are single and your net income from line
23600 of your return is less than $48,653": the printed figure."""

NB428_INCOME_UNDER_SINGLE_LIMIT = AmountKind.declare(
    CATALOG, "nb428_income_under_single_limit", non_negative=True
)
"""The single income limit less the net income of line 70, not below 0: above 0 exactly when the
net income is under the limit. Not printed on the form."""

LOW_INCOME_REDUCTION_FAMILY_INCOME_LIMIT = AmountKind.declare(
    CATALOG, "low_income_reduction_family_income_limit", non_negative=True
)
"""Family income limit, the NB428 eligibility test "You have an eligible dependant or spouse or
common-law partner and your adjusted family income ... is less than $75,387": the printed
figure."""

NB428_INCOME_UNDER_FAMILY_LIMIT = AmountKind.declare(
    CATALOG, "nb428_income_under_family_limit", non_negative=True
)
"""The family income limit less the adjusted family income of line 75, not below 0: above 0 exactly
when the adjusted family income is under the limit. Not printed on the form."""

NB428_LOW_INCOME_REDUCTION_FAMILY_CONDITIONS_COUNT = CountKind.declare(
    CATALOG, "nb428_low_income_reduction_family_conditions_count", non_negative=True
)
"""Conditions count for the NB428 eligibility test "You have an eligible dependant or spouse or
common-law partner": 1 when an amount is claimed on line 78 or line 79, else 0."""

NB428_INCOME_UNDER_LIMIT = AmountKind.declare(
    CATALOG, "nb428_income_under_limit", non_negative=True
)
"""The income under the limit that applies: the figure under the family income limit where a spouse
or an eligible dependant is claimed, else the figure under the single income limit. Not printed on
the form."""

NB428_LINE_86_ELIGIBILITY_GATE = AmountKind.declare(
    CATALOG, "nb428_line_86_eligibility_gate", non_negative=True
)
"""1 where the printed eligibility test is met (the income under the limit that applies is above
0), else 0, from the `ca-nb/low_income_reduction_eligibility_gate` dataset. A plain figure, not
printed."""

NB428_LINE_86 = AmountKind.declare(CATALOG, "nb428_line_86", non_negative=True)
"""NB428 line 86 "Line 80 minus line 85 (if negative, enter "0")", New Brunswick low-income tax
reduction: 0 where the eligibility test is not met."""

NB428_TAX_LINE_87 = AmountKind.declare(CATALOG, "nb428_tax_line_87", non_negative=True)
"""NB428 line 87 "Line 76 minus line 86 (if negative, enter "0")": the New Brunswick tax after the
low-income tax reduction, line 76 being line 69, which is line 67 (line 68 is not modelled)."""

NB428_POLITICAL_CONTRIBUTION_CREDIT_LINE_92 = AmountKind.declare(
    CATALOG, "nb428_political_contribution_credit_line_92", non_negative=True
)
"""NB428 line 92 "New Brunswick political contribution tax credit (use Worksheet NB428) (maximum
$500)": the amount as the filer enters it, one optional input; the worksheet is not built."""

NB428_TAX_LINE_93 = AmountKind.declare(CATALOG, "nb428_tax_line_93", non_negative=True)
"""NB428 line 93 "Line 87 minus line 92 (if negative, enter "0")": the New Brunswick tax after the
political contribution tax credit."""

NB428_LABOUR_SPONSORED_CREDIT_LINE_94 = AmountKind.declare(
    CATALOG, "nb428_labour_sponsored_credit_line_94", non_negative=True
)
"""NB428 line 94 "Labour-sponsored venture capital fund tax credit from NB-LSVC-1 certificate(s)
(maximum $2,000)": the amount as the filer enters it, one optional input."""

NB428_TAX_LINE_95 = AmountKind.declare(CATALOG, "nb428_tax_line_95", non_negative=True)
"""NB428 line 95 "Line 93 minus line 94 (if negative, enter "0")": the New Brunswick tax after the
labour-sponsored venture capital fund tax credit."""

NB428_SMALL_BUSINESS_INVESTOR_CREDIT_LINE_96 = AmountKind.declare(
    CATALOG, "nb428_small_business_investor_credit_line_96", non_negative=True
)
"""NB428 line 96 "Small business investor tax credit (complete Form T1258) (maximum $125,000)": the
amount as the filer enters it, one optional input; Form T1258 is not built."""

NB428_NEW_BRUNSWICK_TAX_LINE_97 = AmountKind.declare(
    CATALOG, "nb428_new_brunswick_tax_line_97", non_negative=True
)
"""NB428 line 97 "Line 95 minus line 96 (if negative, enter "0")": the New Brunswick tax, entered on
line 42800 of the return."""

NB428_POLITICAL_CONTRIBUTION_CREDIT_MAXIMUM = AmountKind.declare(
    CATALOG, "nb428_political_contribution_credit_maximum", non_negative=True
)
"""NB428 line 92 maximum, printed "(maximum $500)": the printed maximum, from the
`ca-nb/political_contribution_credit_maximum` dataset; the bound line 92 cannot pass."""

NB428_POLITICAL_CONTRIBUTION_CREDIT_CHECKED_LINE_92 = AmountKind.declare(
    CATALOG, "nb428_political_contribution_credit_checked_line_92", non_negative=True
)
"""NB428 line 92, political contribution tax credit: the entered amount, passed on unchanged
when it is at most the printed maximum, blank when left out; above the maximum it is refused,
not capped."""

NB428_LABOUR_SPONSORED_CREDIT_MAXIMUM = AmountKind.declare(
    CATALOG, "nb428_labour_sponsored_credit_maximum", non_negative=True
)
"""NB428 line 94 maximum, printed "(maximum $2,000)": the printed maximum, from the
`ca-nb/labour_sponsored_credit_maximum` dataset; the bound line 94 cannot pass."""

NB428_LABOUR_SPONSORED_CREDIT_CHECKED_LINE_94 = AmountKind.declare(
    CATALOG, "nb428_labour_sponsored_credit_checked_line_94", non_negative=True
)
"""NB428 line 94, labour-sponsored venture capital fund tax credit: the entered amount, passed on
unchanged when it is at most the printed maximum, blank when left out; above the maximum it is
refused, not capped."""

NB428_SMALL_BUSINESS_INVESTOR_CREDIT_MAXIMUM = AmountKind.declare(
    CATALOG, "nb428_small_business_investor_credit_maximum", non_negative=True
)
"""NB428 line 96 maximum, printed "(maximum $125,000)": the printed maximum, from the
`ca-nb/small_business_investor_credit_maximum` dataset; the bound line 96 cannot pass."""

NB428_SMALL_BUSINESS_INVESTOR_CREDIT_CHECKED_LINE_96 = AmountKind.declare(
    CATALOG, "nb428_small_business_investor_credit_checked_line_96", non_negative=True
)
"""NB428 line 96, small business investor tax credit: the entered amount, passed on unchanged
when it is at most the printed maximum, blank when left out; above the maximum it is refused,
not capped."""

AVERAGE_TAX_RATE = AmountKind.declare(CATALOG, "average_tax_rate", non_negative=True)
"""Average tax rate on the take-home basis, the New Brunswick return summary's own figure (no form
prints it): the income tax, CPP (Schedule 8 lines 25 and 28) and EI (T2204 line 16) together divided
by the salary (`ca/return_employment_income`), as a fraction, so 0.1598 is 15.98%. Paid credits are
not in it. It is 0 when the salary is 0."""

NEW_BRUNSWICK_BRACKET_RATE_RETURN = AmountKind.declare(
    CATALOG, "new_brunswick_bracket_rate_return", non_negative=True
)
"""New Brunswick bracket rate, NB428 line 5 "Line 5: Rate": the printed rate of the column that line
1 falls in, read from NB428 into the return summary."""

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

MARGINAL_NEW_BRUNSWICK_CREDIT_RATE = AmountKind.declare(
    CATALOG, "marginal_new_brunswick_credit_rate", non_negative=True
)
"""New Brunswick non-refundable tax credit rate, NB428 line 48 "New Brunswick non-refundable tax
credit rate 9.4%": the `ca-nb/credit_rate` dataset as it is, with none of the cent rounding the
credit box applies. A rate, not printed as its own figure."""

MARGINAL_NEW_BRUNSWICK_CONTRIBUTION_CREDIT_RATE = AmountKind.declare(
    CATALOG, "marginal_new_brunswick_contribution_credit_rate", non_negative=True
)
"""New Brunswick credit rate on the CPP base and EI of a further dollar of salary: the
credit-earning contribution rate times the credit rate, the provincial tax the contributions take
off. An exact product, not printed on the form."""

MARGINAL_NEW_BRUNSWICK_BRACKET_RATE = AmountKind.declare(
    CATALOG, "marginal_new_brunswick_bracket_rate", non_negative=True
)
"""New Brunswick bracket rate on a further dollar of salary: the bracket rate of NB428 line 5 times
the part left in the net income. An exact product, not printed on the form."""

MARGINAL_NEW_BRUNSWICK_RATE_AFTER_CREDITS = AmountKind.declare(
    CATALOG, "marginal_new_brunswick_rate_after_credits", non_negative=True
)
"""New Brunswick rate on a further dollar of salary after the CPP base and EI credits, before the
low-income tax reduction. An exact difference, floored at zero, not printed on the form."""

INCOME_OVER_BASE_AMOUNT_RETURN = AmountKind.declare(
    CATALOG, "income_over_base_amount_return", non_negative=True
)
"""NB428 line 83 "Line 81 minus line 82 (if negative, enter "0")", the adjusted family income over
the base amount, read into the return summary. The base of the line 83 gate."""

LOW_INCOME_TAX_REDUCTION_RETURN = AmountKind.declare(
    CATALOG, "low_income_tax_reduction_return", non_negative=True
)
"""NB428 line 86, the New Brunswick low-income tax reduction, read into the return summary. The
base of the line 86 gate."""

INCOME_OVER_BASE_AMOUNT_GATE = AmountKind.declare(
    CATALOG, "income_over_base_amount_gate", non_negative=True
)
"""0 where NB428 line 83 is 0.00 and 1 where it is at least one cent, from the
`ca-nb/marginal_rate_gate` dataset. A plain figure, not printed on the form."""

LOW_INCOME_TAX_REDUCTION_GATE = AmountKind.declare(
    CATALOG, "low_income_tax_reduction_gate", non_negative=True
)
"""0 where NB428 line 86 is 0.00 and 1 where it is at least one cent, from the
`ca-nb/marginal_rate_gate` dataset. A plain figure, not printed on the form."""

LOW_INCOME_REDUCTION_PHASE_OUT_GATE = AmountKind.declare(
    CATALOG, "low_income_reduction_phase_out_gate", non_negative=True
)
"""1 while the low-income tax reduction is being phased out (NB428 lines 83 and 86 both above
zero), otherwise 0. The product of the two gates, not printed on the form."""

LOW_INCOME_REDUCTION_RATE_FIGURE = AmountKind.declare(
    CATALOG, "low_income_reduction_rate_figure", non_negative=True
)
"""NB428 line 84, the printed percentage 3%: the `ca-nb/low_income_reduction_rate` dataset as it is.
A rate, not printed as its own figure."""

MARGINAL_LOW_INCOME_REDUCTION_RATE = AmountKind.declare(
    CATALOG, "marginal_low_income_reduction_rate", non_negative=True
)
"""Rate at which a further dollar of net income takes off the low-income tax reduction (NB428
line 84 and line 85): 3% while the reduction is being phased out, 0 elsewhere. Not printed on the
form."""

MARGINAL_LOW_INCOME_PHASE_OUT_RATE = AmountKind.declare(
    CATALOG, "marginal_low_income_phase_out_rate", non_negative=True
)
"""The low-income reduction rate on a further dollar of salary: the reduction rate times the part
left in the net income. An exact product, not printed on the form."""

MARGINAL_AGE_INCOME_OVER_THRESHOLD = AmountKind.declare(
    CATALOG, "marginal_age_income_over_threshold", non_negative=True
)
"""Worksheet NB428 "Line 58080 - Age amount" line 4 "Line 2 minus line 3 (if negative, enter 0)":
the NB428 form's export totalled into the return summary's own artifact, the net income over the
age threshold, the base of the age threshold gate."""

MARGINAL_AGE_AMOUNT_CLAIMED = AmountKind.declare(
    CATALOG, "marginal_age_amount_claimed", non_negative=True
)
"""NB428 line 10 before the printed maximum check (worksheet line 7 times the aged 65 or older
count; 0 for a filer under 65 or with no birth year): the NB428 form's export totalled into the
return summary's own artifact, the base of the age amount gate."""

MARGINAL_AGE_THRESHOLD_GATE = AmountKind.declare(
    CATALOG, "marginal_age_threshold_gate", non_negative=True
)
"""Age threshold gate: 0 where the net income over the age threshold is 0.00 and 1 where it is at
least one cent, from the `ca-nb/marginal_rate_gate` dataset: the age amount is falling only over
its threshold. A plain figure, not printed on the form."""

MARGINAL_AGE_AMOUNT_GATE = AmountKind.declare(
    CATALOG, "marginal_age_amount_gate", non_negative=True
)
"""Age amount gate: 0 where the age amount claimed is 0.00 (a filer under 65, no birth year, or an
amount already reduced to nothing) and 1 where it is at least one cent, from the
`ca-nb/marginal_rate_gate` dataset. A plain figure, not printed on the form."""

MARGINAL_AGE_RATE = AmountKind.declare(CATALOG, "marginal_age_rate", non_negative=True)
"""Age amount reduction rate, Worksheet NB428 "Line 58080 - Age amount" line 5 "Applicable rate
15%": the `ca-nb/age_rate` dataset as it is, the fall of the age amount per dollar of net income
over the threshold. A rate, with the cent rounding of the worksheet's line 6 box left off."""

MARGINAL_AGE_REDUCTION_RATE_OVER_THRESHOLD = AmountKind.declare(
    CATALOG, "marginal_age_reduction_rate_over_threshold", non_negative=True
)
"""The age amount reduction rate where the net income is over the age threshold, 0 at or under it.
An exact product, not printed on the form."""

MARGINAL_AGE_REDUCTION_RATE = AmountKind.declare(
    CATALOG, "marginal_age_reduction_rate", non_negative=True
)
"""Fall of the age amount (NB428 line 10) on a further dollar of net income: the reduction rate
where net income is over the threshold and an age amount is still claimed, 0 otherwise. An exact
product, not printed on the form."""

MARGINAL_AGE_PHASE_DOWN_NET_INCOME_RATE = AmountKind.declare(
    CATALOG, "marginal_age_phase_down_net_income_rate", non_negative=True
)
"""Fall of the age amount on a further dollar of salary: its fall per dollar of net income times
the part of the dollar left in the net income. An exact product, not printed on the form."""

MARGINAL_NEW_BRUNSWICK_AGE_CREDIT_RATE = AmountKind.declare(
    CATALOG, "marginal_new_brunswick_age_credit_rate", non_negative=True
)
"""New Brunswick tax a further dollar of salary adds through the age amount: the fall of the age
amount times the New Brunswick credit rate (NB428 line 48). An exact product, not printed on the
form."""

MARGINAL_NEW_BRUNSWICK_RATE_WITH_REDUCTION = AmountKind.declare(
    CATALOG, "marginal_new_brunswick_rate_with_reduction", non_negative=True
)
"""New Brunswick rate on a further dollar of salary after the credits plus the low-income reduction
phase-out and the fall of the age amount, before the line 97 gate. An exact sum, not printed on the
form."""

NEW_BRUNSWICK_TAX_RETURN = AmountKind.declare(
    CATALOG, "new_brunswick_tax_return", non_negative=True
)
"""NB428 line 97 "Line 95 minus line 96 (if negative, enter "0")", the tax that goes to T1 line
42800, read into the return summary. The base of the New Brunswick rate gate."""

NEW_BRUNSWICK_RATE_GATE = AmountKind.declare(CATALOG, "new_brunswick_rate_gate", non_negative=True)
"""New Brunswick rate gate: 0 where the New Brunswick tax (NB428 line 97) is 0.00 and 1 where it is
at least one cent, from the `ca-nb/marginal_rate_gate` dataset. A plain figure, not printed on the
form."""

NEW_BRUNSWICK_MARGINAL_RATE = AmountKind.declare(
    CATALOG, "new_brunswick_marginal_rate", non_negative=True
)
"""New Brunswick marginal rate on the take-home basis: the bracket rate after the CPP base and EI
credits, plus the low-income tax reduction phase-out and the fall of the age amount, counted where
the New Brunswick tax (NB428 line 97) is above zero and 0 where it is not. Not printed on the
form."""

MARGINAL_TAX_RATE = AmountKind.declare(CATALOG, "marginal_tax_rate", non_negative=True)
"""Marginal tax rate on the take-home basis: the change in income tax, CPP, CPP2 and EI on a further
dollar of salary, with no credit paid on filing: the sum of the federal marginal rate, the New
Brunswick marginal rate (which has no surtax or health premium) and the contribution rate, on the
return summary. Not printed on the form."""

NB428_AGE_65_OR_OLDER = CountKind.declare(CATALOG, "nb428_age_65_or_older", non_negative=True)
"""Aged 65 or older at the end of the year, read from the T1's `ca/age_65_or_older` (worked out
once there from the year of birth) for the age lines of NB428: 1 or 0, blank when the year is
blank."""
