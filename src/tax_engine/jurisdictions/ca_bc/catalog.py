"""The British Columbia artifact catalog: British Columbia's own kinds, named from the British
Columbia forms.

Amounts are `Decimal`, non-negative unless the form prints no floor. Federal kinds come from
`tax_engine.jurisdictions.ca.catalog`; identifiers are stable.
"""

from __future__ import annotations

from tax_engine.domain.artifact import ArtifactCatalog
from tax_engine.domain.kinds import AmountKind, CountKind
from tax_engine.domain.registry import Namespace
from tax_engine.jurisdictions.ca_bc import NAMESPACE

CATALOG = ArtifactCatalog(Namespace(NAMESPACE))

BC428_TAXABLE_INCOME_LINE_1 = AmountKind.declare(
    CATALOG, "bc428_taxable_income_line_1", non_negative=True
)
"""Taxable income, BC428 line 1 "Enter your taxable income from line 26000 of your return": the
T1 taxable income, read directly by lines 3, 4, 10 and 11."""

BASIC_PERSONAL_AMOUNT = AmountKind.declare(CATALOG, "basic_personal_amount", non_negative=True)
"""Basic personal amount, BC428 line 16 (line 58040) "Basic personal amount Claim $12,932": the
amount claimed, the first part of the total of the British Columbia credit amounts."""

SPOUSE_AMOUNT_BASE = AmountKind.declare(CATALOG, "spouse_amount_base", non_negative=True)
"""Base amount, BC428 line 18 "Base amount 12,181.00": the printed figure the partner's net income
is taken off, claimed whole (`parameters/spouse_amount_base`)."""

SPOUSE_AMOUNT_MAXIMUM = AmountKind.declare(CATALOG, "spouse_amount_maximum", non_negative=True)
"""The printed maximum of line 20, BC428 line 20 "(maximum $11,073)"
(`parameters/spouse_amount_maximum`): claimed whole so the line can read it."""

BC428_SPOUSE_NET_INCOME_LINE_19 = AmountKind.declare(
    CATALOG, "bc428_spouse_net_income_line_19", non_negative=False
)
"""Spouse's or common-law partner's net income, BC428 line 19 "Your spouse's or common-law
partner's net income from line 23600 of their return": a copy of Schedule 5 line 4, the one input
for that figure. Signed because the form prints no floor; blank where no figure is given."""

BC428_SPOUSE_NET_INCOME_LINE_19_NOT_BELOW_ZERO = AmountKind.declare(
    CATALOG, "bc428_spouse_net_income_line_19_not_below_zero", non_negative=True
)
"""Net income of the spouse or common-law partner as line 23600 of their return prints it ("if
negative, enter 0"): `bc428_spouse_net_income_line_19` with a negative figure taken as 0; blank
where no figure is given, which is no claim. Not a line of the form."""

BC428_SPOUSE_AMOUNT_BEFORE_MAXIMUM_LINE_20 = AmountKind.declare(
    CATALOG, "bc428_spouse_amount_before_maximum_line_20", non_negative=True
)
"""BC428 line 20 "Line 18 minus line 19 (if negative, enter "0")" before the printed maximum:
line 18 less line 19, not below zero; blank where line 19 is blank."""

BC428_SPOUSE_AMOUNT_LINE_20 = AmountKind.declare(
    CATALOG, "bc428_spouse_amount_line_20", non_negative=True
)
"""Spouse or common-law partner amount, BC428 line 20 (line 58120) "Line 18 minus line 19 (if
negative, enter "0") (maximum $11,073)": the lesser of that difference and the printed maximum;
blank where no partner net income is given, which is no claim. A part of line 25."""

ELIGIBLE_DEPENDANT_AMOUNT_BASE = AmountKind.declare(
    CATALOG, "eligible_dependant_amount_base", non_negative=True
)
"""Base amount, BC428 line 21 "Base amount 12,181.00": the printed figure the dependant's net income
is taken off, claimed whole (`parameters/eligible_dependant_amount_base`)."""

ELIGIBLE_DEPENDANT_AMOUNT_MAXIMUM = AmountKind.declare(
    CATALOG, "eligible_dependant_amount_maximum", non_negative=True
)
"""The printed maximum of line 23, BC428 line 23 "(maximum $11,073)"
(`parameters/eligible_dependant_amount_maximum`): claimed whole so the line can read it."""

BC428_ELIGIBLE_DEPENDANT_NET_INCOME_LINE_22 = AmountKind.declare(
    CATALOG, "bc428_eligible_dependant_net_income_line_22", non_negative=False
)
"""Eligible dependant's net income, BC428 line 22 "Your eligible dependant's net income from line
23600 of their return": a copy of Schedule 5 line 30400 line 4, the one input for that figure.
Signed because the form prints no floor; blank where no figure is given."""

BC428_ELIGIBLE_DEPENDANT_NET_INCOME_LINE_22_NOT_BELOW_ZERO = AmountKind.declare(
    CATALOG, "bc428_eligible_dependant_net_income_line_22_not_below_zero", non_negative=True
)
"""Net income of the eligible dependant as line 23600 of their return prints it ("if negative, enter
0"): `bc428_eligible_dependant_net_income_line_22` with a negative figure taken as 0; blank where
no figure is given, which is no claim. Not a line of the form."""

BC428_ELIGIBLE_DEPENDANT_AMOUNT_BEFORE_MAXIMUM_LINE_23 = AmountKind.declare(
    CATALOG, "bc428_eligible_dependant_amount_before_maximum_line_23", non_negative=True
)
"""BC428 line 23 "Line 21 minus line 22 (if negative, enter "0")" before the printed maximum:
line 21 less line 22, not below zero; blank where line 22 is blank."""

BC428_ELIGIBLE_DEPENDANT_AMOUNT_LINE_23 = AmountKind.declare(
    CATALOG, "bc428_eligible_dependant_amount_line_23", non_negative=True
)
"""Amount for an eligible dependant, BC428 line 23 (line 58160) "Line 21 minus line 22 (if negative,
enter "0") (maximum $11,073)": the lesser of that difference and the printed maximum; blank where no
dependant net income is given, which is no claim. A part of line 25."""

BC428_SUBTOTAL_LINE_25 = AmountKind.declare(CATALOG, "bc428_subtotal_line_25", non_negative=True)
"""Subtotal of credit amounts, BC428 line 25 "Line 25: Add lines 16, 17, 20, 23 and 24.": the sum of
those lines, here the basic personal amount (line 16), the age amount (line 17), the spouse or
common-law partner amount (line 20) and the amount for an eligible dependant (line 23)."""

BC428_AGE_65_OR_OLDER = CountKind.declare(CATALOG, "bc428_age_65_or_older", non_negative=True)
"""Aged 65 or older at the end of the year, read from the T1's `ca/age_65_or_older` (worked out once
there from the year of birth) for BC428 line 17: 1 or 0, blank when the year is blank."""

WORKSHEET_BC428_AGE_AMOUNT_MAXIMUM_LINE_1 = AmountKind.declare(
    CATALOG, "worksheet_bc428_age_amount_maximum_line_1", non_negative=True
)
"""Worksheet BC428 age amount line 1 "Maximum amount 5,799.00"."""

WORKSHEET_BC428_AGE_AMOUNT_NET_INCOME_LINE_2 = AmountKind.declare(
    CATALOG, "worksheet_bc428_age_amount_net_income_line_2", non_negative=True
)
"""Worksheet BC428 age amount line 2 "Amount from line 23600 of your return"."""

WORKSHEET_BC428_AGE_AMOUNT_INCOME_THRESHOLD_LINE_3 = AmountKind.declare(
    CATALOG, "worksheet_bc428_age_amount_income_threshold_line_3", non_negative=True
)
"""Worksheet BC428 age amount line 3 "Income threshold 43,169.00"."""

WORKSHEET_BC428_AGE_AMOUNT_LINE_4 = AmountKind.declare(
    CATALOG, "worksheet_bc428_age_amount_line_4", non_negative=True
)
"""Worksheet BC428 age amount line 4 "Line 2 minus line 3 (if negative, enter \"0\")"."""

WORKSHEET_BC428_AGE_AMOUNT_LINE_6 = AmountKind.declare(
    CATALOG, "worksheet_bc428_age_amount_line_6", non_negative=True
)
"""Worksheet BC428 age amount line 6 "Line 4 multiplied by the percentage from line 5"."""

WORKSHEET_BC428_AGE_AMOUNT_LINE_7 = AmountKind.declare(
    CATALOG, "worksheet_bc428_age_amount_line_7", non_negative=True
)
"""Worksheet BC428 age amount line 7 "Line 1 minus line 6 (if negative, enter \"0\")": the amount
for BC428 line 17 when the filer was born in 1960 or earlier."""

BC428_AGE_AMOUNT_CLAIMED_LINE_17 = AmountKind.declare(
    CATALOG, "bc428_age_amount_claimed_line_17", non_negative=True
)
"""BC428 line 17: worksheet line 7 when born in 1960 or earlier, 0.00 otherwise, before the check
against the printed maximum."""

BC428_AGE_AMOUNT_LINE_17 = AmountKind.declare(
    CATALOG, "bc428_age_amount_line_17", non_negative=True
)
"""BC428 line 17 "Age amount (if you were born in 1960 or earlier) (use Worksheet BC428)
(maximum $5,799)": worksheet line 7 when born in 1960 or earlier, 0.00 otherwise."""

BC428_BRACKET_LOWER_BOUND_LINE_10 = AmountKind.declare(
    CATALOG, "bc428_bracket_lower_bound_line_10", non_negative=True
)
"""Lower bound of the column, BC428 line 10 "Line 10: 137,407.00": the printed lower bound of the
column of lines 9 to 15 that line 1 falls in, blank when line 1 is 137,407 or less."""

BC428_BRACKET_TAX_AT_START_LINE_14 = AmountKind.declare(
    CATALOG, "bc428_bracket_tax_at_start_line_14", non_negative=True
)
"""Tax at the start of the column, BC428 line 14 "Line 14: 10,801.15": the printed tax at the start
of the column of lines 9 to 15 that line 1 falls in, blank when line 1 is 137,407 or less."""

BC428_TAXABLE_INCOME_OVER_LOWER_BOUND_LINE_11 = AmountKind.declare(
    CATALOG, "bc428_taxable_income_over_lower_bound_line_11", non_negative=True
)
"""Taxable income over the lower bound, BC428 line 11 "Line 11: Line 9 minus line 10 (cannot be
negative)": line 1 minus the lower bound of line 10, not below 0; blank when line 1 is 137,407.00
or less, where line 10 is blank."""

BC428_BRACKET_RATE_LINE_12 = AmountKind.declare(
    CATALOG, "bc428_bracket_rate_line_12", non_negative=True
)
"""Rate, BC428 line 12 "Line 12: Rate 14.7%; 16.8%; 20.5%": the printed rate of the column of lines
9 to 15 that line 1 falls in, blank when line 1 is 137,407 or less."""

BC428_BRACKET_TAX_LINE_13 = AmountKind.declare(
    CATALOG, "bc428_bracket_tax_line_13", non_negative=True
)
"""Tax on the part over the lower bound, BC428 line 13 "Line 13: Line 11 multiplied by the
percentage from line 12 =": line 11 times the line 12 rate, rounded to the cent; blank when line 11
or line 12 is blank, that is when line 1 is 137,407 or less."""

BC428_TAX_ON_TAXABLE_INCOME_LINE_15 = AmountKind.declare(
    CATALOG, "bc428_tax_on_taxable_income_line_15", non_negative=True
)
"""British Columbia tax on taxable income, BC428 line 15 "Line 13 plus line 14 British Columbia tax
on taxable income =": line 13 plus line 14 of the column that line 1 falls in; blank when lines 13
and 14 are blank."""

BC428_BASE_AMOUNT_LINE_75 = AmountKind.declare(
    CATALOG, "bc428_base_amount_line_75", non_negative=True
)
"""Base amount, BC428 line 75 "Line 75: Base amount 25,020.00": the printed amount the British
Columbia tax reduction starts from."""

BC428_CPP_CONTRIBUTIONS_LINE_27 = AmountKind.declare(
    CATALOG, "bc428_cpp_contributions_line_27", non_negative=True
)
"""CPP or QPP contributions, BC428 line 27 and line 58240 "Amount from line 30800 of your return": a
copy of Schedule 8 line 25, the CPP base contributions on the return."""

BC428_BRITISH_COLUMBIA_TAX_LINE_91 = AmountKind.declare(
    CATALOG, "bc428_british_columbia_tax_line_91", non_negative=True
)
"""British Columbia tax, BC428 line 91 "Enter this amount on line 42800 of your return.": the
British Columbia tax, entered on T1 line 42800."""

BC428_PENSION_INCOME_AMOUNT = AmountKind.declare(
    CATALOG, "bc428_pension_income_amount", non_negative=True
)
"""Pension income amount, BC428 line 36 "Line 36 and line 58360: Pension income amount (maximum
$1,000)": the amount the filer claims, a caller input that is read as blank when left out; the
line 36 step checks it against the printed maximum."""

BC428_PENSION_INCOME_AMOUNT_MAXIMUM = AmountKind.declare(
    CATALOG, "bc428_pension_income_amount_maximum", non_negative=True
)
"""Pension income amount maximum, printed on BC428 line 36 "(maximum $1,000)": the printed maximum,
from the `ca-bc/pension_income_amount_maximum` dataset; the bound line 36 cannot pass."""

BC428_PENSION_INCOME_AMOUNT_LINE_36 = AmountKind.declare(
    CATALOG, "bc428_pension_income_amount_line_36", non_negative=True
)
"""Pension income amount, BC428 line 36 "Line 36 and line 58360: Pension income amount (maximum
$1,000)": the entered amount, passed on unchanged when it is at most the printed maximum, blank when
left out; above the maximum it is refused, not capped."""

BC428_QUALIFYING_GIFTS_LINE_59 = AmountKind.declare(
    CATALOG, "bc428_qualifying_gifts_line_59", non_negative=True
)
"""Amount of qualifying gifts also claimed on line 57, BC428 line 59 "Line 59 and line 58980: Amount
of qualifying gifts also claimed on line 57 multiplied by 25%": the amount the filer also claims on
line 57, a caller input that is read as blank when left out."""

BC428_MINIMUM_TAX_CARRYOVER_AMOUNT = AmountKind.declare(
    CATALOG, "bc428_minimum_tax_carryover_amount", non_negative=True
)
"""Amount from line 40427 of the return, BC428 line 66 "Line 66 and line 61540: Amount from line
40427 of your return": the minimum tax carryover amount, a record total of the T1's export
(`ca/minimum_tax_carryover_line_40427`), 0 for a salary-only caller."""

BC428_MINIMUM_TAX_CARRYOVER_LINE_66 = AmountKind.declare(
    CATALOG, "bc428_minimum_tax_carryover_line_66", non_negative=True
)
"""British Columbia minimum tax carryover, BC428 line 66 and line 61540 "Amount from line 40427 of
your return multiplied by 34.9% =": calculated, the amount from line 40427 multiplied by 34.9%."""

BC428_DIVIDEND_TAX_CREDIT_LINE_65 = AmountKind.declare(
    CATALOG, "bc428_dividend_tax_credit_line_65", non_negative=True
)
"""British Columbia dividend tax credit, BC428 line 65 "Line 65 and line 61520: British Columbia
dividend tax credit (use Worksheet BC428)": computed from Worksheet BC428 (5010-D), the sum of its
line 1 and line 2 over the T1 lines 12000 and 12010. A caller who gives neither line has a credit of
0.00."""

BC428_DIVIDEND_TAX_CREDIT_WORKSHEET_LINE_A = AmountKind.declare(
    CATALOG, "bc428_dividend_tax_credit_worksheet_line_a", non_negative=True
)
"""British Columbia dividend tax credit worksheet, BC428 line 65 (Worksheet BC428, 5010-D), Line A
"Amount from line 12000 of your return": the T1 line 12000 total."""

BC428_DIVIDEND_TAX_CREDIT_WORKSHEET_LINE_B = AmountKind.declare(
    CATALOG, "bc428_dividend_tax_credit_worksheet_line_b", non_negative=True
)
"""British Columbia dividend tax credit worksheet, BC428 line 65 (Worksheet BC428, 5010-D), Line B
"Amount from line 12010 of your return": the T1 line 12010 total."""

BC428_DIVIDEND_TAX_CREDIT_WORKSHEET_LINE_1 = AmountKind.declare(
    CATALOG, "bc428_dividend_tax_credit_worksheet_line_1", non_negative=True
)
"""British Columbia dividend tax credit worksheet, BC428 line 65 (Worksheet BC428, 5010-D), Line 1
"Amount from line 12010 of your return Line B multiplied by 1.96% =": line B at the first printed
rate, rounded half-up to the cent."""

BC428_DIVIDEND_TAX_CREDIT_WORKSHEET_LINE_C = AmountKind.declare(
    CATALOG, "bc428_dividend_tax_credit_worksheet_line_c", non_negative=True
)
"""British Columbia dividend tax credit worksheet, BC428 line 65 (Worksheet BC428, 5010-D), Line C
"Amount A minus amount B": line A less line B."""

BC428_DIVIDEND_TAX_CREDIT_WORKSHEET_LINE_2 = AmountKind.declare(
    CATALOG, "bc428_dividend_tax_credit_worksheet_line_2", non_negative=True
)
"""British Columbia dividend tax credit worksheet, BC428 line 65 (Worksheet BC428, 5010-D), Line 2
"Amount A minus amount B Line C = multiplied by 12% =": line C at the second printed rate, rounded
half-up to the cent."""

BC428_PROVINCIAL_FOREIGN_TAX_CREDIT_LINE_71 = AmountKind.declare(
    CATALOG, "bc428_provincial_foreign_tax_credit_line_71", non_negative=True
)
"""British Columbia provincial foreign tax credit, BC428 line 71 "Line 71: Provincial foreign tax
credit (complete Form T2036)": a caller input that is read as blank when left out."""

BC428_POLITICAL_CONTRIBUTION_TAX_CREDIT_LINE_84 = AmountKind.declare(
    CATALOG, "bc428_political_contribution_tax_credit_line_84", non_negative=True
)
"""British Columbia political contribution tax credit, BC428 line 84 "Line 84: British Columbia
political contribution tax credit (use Worksheet BC428) (maximum $500)": the amount the filer
claims, a caller input that is read as blank when left out; the line 84 step checks it against the
printed maximum."""

BC428_POLITICAL_CONTRIBUTION_TAX_CREDIT_MAXIMUM = AmountKind.declare(
    CATALOG, "bc428_political_contribution_tax_credit_maximum", non_negative=True
)
"""British Columbia political contribution tax credit maximum, printed on BC428 line 84 "(maximum
$500)": the printed maximum, from the `ca-bc/political_contribution_tax_credit_maximum` dataset; the
bound line 84 cannot pass."""

BC428_BRITISH_COLUMBIA_POLITICAL_CONTRIBUTION_TAX_CREDIT_LINE_84 = AmountKind.declare(
    CATALOG, "bc428_british_columbia_political_contribution_tax_credit_line_84", non_negative=True
)
"""British Columbia political contribution tax credit, BC428 line 84 "Line 84: British Columbia
political contribution tax credit (use Worksheet BC428) (maximum $500)": the entered amount, passed
on unchanged when it is at most the printed maximum, blank when left out; above the maximum it is
refused, not capped."""

BC428_ESOP_CREDIT_LINE_86 = AmountKind.declare(
    CATALOG, "bc428_esop_credit_line_86", non_negative=True
)
"""ESOP tax credit amount, BC428 line 86 (line 60450) "Tax credit amount indicated on the
certificate": the amount as the filer gives it, an optional input; a blank input is read as
blank."""

BC428_EVCC_CREDIT_LINE_87 = AmountKind.declare(
    CATALOG, "bc428_evcc_credit_line_87", non_negative=True
)
"""EVCC tax credit amount, BC428 line 87 (line 60470) "Tax credit amount indicated on the
certificate": the amount as the filer gives it, an optional input; a blank input is read as
blank."""

BC428_ESOP_EVCC_CREDITS_SUM_LINE_88 = AmountKind.declare(
    CATALOG, "bc428_esop_evcc_credits_sum_line_88", non_negative=True
)
"""Line 86 plus line 87, BC428 line 88 "Line 86 plus line 87 (maximum $2,000)": the sum before the
printed maximum is applied; a blank line is read as 0."""

BC428_ESOP_EVCC_CREDITS_LINE_88 = AmountKind.declare(
    CATALOG, "bc428_esop_evcc_credits_line_88", non_negative=True
)
"""British Columbia total ESOP and EVCC credits, BC428 line 88 "Line 88: Line 86 plus line 87
(maximum $2,000)": line 86 plus line 87, the lesser of the sum and the printed maximum."""

BC428_MINING_FLOW_THROUGH_CREDIT_LINE_90 = AmountKind.declare(
    CATALOG, "bc428_mining_flow_through_credit_line_90", non_negative=True
)
"""British Columbia mining flow-through share tax credit, BC428 line 90 "Line 90 and line 68810:
British Columbia mining flow-through share tax credit (complete Form T1231)": a caller input that
is read as blank when left out."""

BC428_ADDITIONAL_MINIMUM_TAX_AMOUNT_LINE_69 = AmountKind.declare(
    CATALOG, "bc428_additional_minimum_tax_amount_line_69"
)
"""Amount from line 14 of Part 7 of Form T691, BC428 line 69 "Amount from line 14 of Part 7 of Form
T691 multiplied by 34.9% =": the amount from Form T691, box A of the line, a record total of the
T691's export (`ca/t691_additional_taxes_for_minimum_tax_carryover_line_14`),
0 for a caller with no minimum tax. The multiply is a separate step."""

BC428_ADDITIONAL_MINIMUM_TAX_LINE_69 = AmountKind.declare(
    CATALOG, "bc428_additional_minimum_tax_line_69", non_negative=True
)
"""British Columbia additional tax for minimum tax purposes, BC428 line 69 "Amount from line 14 of
Part 7 of Form T691 multiplied by 34.9% =": calculated, the Form T691 amount multiplied by 34.9%."""

WORKSHEET_BC428_DONATIONS_AMOUNT_LINE_1 = AmountKind.declare(
    CATALOG, "worksheet_bc428_donations_amount_line_1", non_negative=True
)
"""Worksheet BC428 donations and gifts Line 1 "Enter the amount from line 12 of your federal
Schedule 9."."""

WORKSHEET_BC428_DONATIONS_LIMIT_LINE_2 = AmountKind.declare(
    CATALOG, "worksheet_bc428_donations_limit_line_2", non_negative=True
)
"""Worksheet BC428 donations and gifts Line 2's printed $200 ("Enter whichever is less: amount from
line 1 or $200."), claimed whole."""

WORKSHEET_BC428_DONATIONS_LINE_2 = AmountKind.declare(
    CATALOG, "worksheet_bc428_donations_line_2", non_negative=True
)
"""Worksheet BC428 donations and gifts Line 2 "Enter whichever is less: amount from line 1 or
$200."."""

WORKSHEET_BC428_DONATIONS_LINE_3 = AmountKind.declare(
    CATALOG, "worksheet_bc428_donations_line_3", non_negative=True
)
"""Worksheet BC428 donations and gifts Line 3 "Line 1 minus line 2 ="."""

WORKSHEET_BC428_DONATIONS_INCOME_THRESHOLD_LINE_5 = AmountKind.declare(
    CATALOG, "worksheet_bc428_donations_income_threshold_line_5", non_negative=True
)
"""Worksheet BC428 donations and gifts Line 5 "Income threshold 259,829.00"."""

WORKSHEET_BC428_DONATIONS_LINE_6 = AmountKind.declare(
    CATALOG, "worksheet_bc428_donations_line_6", non_negative=True
)
"""Worksheet BC428 donations and gifts Line 6 "Line 4 minus line 5 (if negative enter \"0\") ="."""

WORKSHEET_BC428_DONATIONS_AMOUNT_B_LINE_7 = AmountKind.declare(
    CATALOG, "worksheet_bc428_donations_amount_b_line_7", non_negative=True
)
"""Worksheet BC428 donations and gifts Line 7 amount B, "Enter whichever is less: amount from line
3 or line 6."."""

WORKSHEET_BC428_DONATIONS_LINE_7 = AmountKind.declare(
    CATALOG, "worksheet_bc428_donations_line_7", non_negative=True
)
"""Worksheet BC428 donations and gifts Line 7, amount B "multiplied by 20.5% ="."""

WORKSHEET_BC428_DONATIONS_AMOUNT_C_LINE_8 = AmountKind.declare(
    CATALOG, "worksheet_bc428_donations_amount_c_line_8", non_negative=True
)
"""Worksheet BC428 donations and gifts Line 8 amount C, "Amount A minus amount B"."""

WORKSHEET_BC428_DONATIONS_LINE_8 = AmountKind.declare(
    CATALOG, "worksheet_bc428_donations_line_8", non_negative=True
)
"""Worksheet BC428 donations and gifts Line 8, amount C "multiplied by 16.8% ="."""

WORKSHEET_BC428_DONATIONS_LINE_10 = AmountKind.declare(
    CATALOG, "worksheet_bc428_donations_line_10", non_negative=True
)
"""Worksheet BC428 donations and gifts line 10 "Add lines 7 to 9. Enter this amount on line 58969
of your Form BC428": BC428 line 57 "Donations and gifts (use Worksheet BC428)" is a copy of it, 0.00
when Schedule 9 has no donations."""

WORKSHEET_BC428_DONATIONS_LINE_9 = AmountKind.declare(
    CATALOG, "worksheet_bc428_donations_line_9", non_negative=True
)
"""Worksheet BC428 donations and gifts Line 9 amount D, "Enter the amount from line 2." "multiplied
by 5.06% ="."""

BC428_EI_PREMIUMS_LINE_29 = AmountKind.declare(
    CATALOG, "bc428_ei_premiums_line_29", non_negative=True
)
"""EI premiums credit amount, BC428 line 29 (line 58300) "Amount from line 31200 of your return": a
copy of T2204 line 16, the EI premiums credit amount."""

BC428_MEDICAL_EXPENSES_LINE_46 = AmountKind.declare(
    CATALOG, "bc428_medical_expenses_line_46", non_negative=True
)
"""Medical expenses, BC428 line 46 (line 58689) "Amount from line 33099 of your return": a record
total of the T1's export (`ca/medical_expenses_line_33099`), 0 for a salary-only caller."""

BC428_NET_INCOME_LINE_47 = AmountKind.declare(
    CATALOG, "bc428_net_income_line_47", non_negative=True
)
"""Net income, BC428 line 47 "Amount from line 23600 of your return": the T1 net income, read from
the T1 taxable income form."""

BC428_MEDICAL_EXPENSES_RATE_AMOUNT_LINE_49 = AmountKind.declare(
    CATALOG, "bc428_medical_expenses_rate_amount_line_49", non_negative=True
)
"""Medical expenses threshold, BC428 line 49 "Line 47 multiplied by the percentage from line 48 =":
line 47 times the 3% of line 48."""

BC428_MEDICAL_EXPENSES_LIMITED_AMOUNT_LINE_50 = AmountKind.declare(
    CATALOG, "bc428_medical_expenses_limited_amount_line_50", non_negative=True
)
"""Medical expenses threshold, limited, BC428 line 50 "Enter whichever is less: $2,689 or the amount
from line 49.": the lesser of the printed ceiling and line 49."""

BC428_MEDICAL_EXPENSES_OVER_LIMIT_LINE_51 = AmountKind.declare(
    CATALOG, "bc428_medical_expenses_over_limit_line_51", non_negative=True
)
"""Medical expenses over the limit, BC428 line 51 "Line 46 minus line 50 (if negative, enter "0")
=": line 46 minus line 50, never below 0; a blank line 46 is read as 0."""

BC428_OTHER_DEPENDANTS_MEDICAL_EXPENSES_LINE_52 = AmountKind.declare(
    CATALOG, "bc428_other_dependants_medical_expenses_line_52", non_negative=True
)
"""Allowable amount of medical expenses for other dependants, BC428 line 52 (line 58729) "(use
Worksheet BC428)": the amount as the filer gives it, an optional input; a blank input is read as
blank."""

BC428_MEDICAL_EXPENSES_LINE_53 = AmountKind.declare(
    CATALOG, "bc428_medical_expenses_line_53", non_negative=True
)
"""Medical expenses, BC428 line 53 (line 58769) "Line 51 plus line 52 =": line 51 plus line 52 (a
blank line 52 is read as 0), a part of line 54."""

BC428_BRACKET_LOWER_BOUND_LINE_3 = AmountKind.declare(
    CATALOG, "bc428_bracket_lower_bound_line_3", non_negative=True
)
"""Lower bound of the column, BC428 line 3 "Line 3: 0.00" (49,279.00; 98,560.00; 113,158.00): the
printed lower bound of the column of lines 2 to 8 that line 1 falls in. It is blank when line 1 is
above 137,407, where lines 9 to 15 apply."""

BC428_BRACKET_TAX_AT_START_LINE_7 = AmountKind.declare(
    CATALOG, "bc428_bracket_tax_at_start_line_7", non_negative=True
)
"""Tax at the start of the column, BC428 line 7 "Line 7: 0.00" (2,493.52; 6,288.15; 7,820.94): the
printed tax at the start of the column of lines 2 to 8 that line 1 falls in. It is blank when line 1
is above 137,407, where lines 9 to 15 apply."""

BC428_TAXABLE_INCOME_OVER_LOWER_BOUND_LINE_4 = AmountKind.declare(
    CATALOG, "bc428_taxable_income_over_lower_bound_line_4", non_negative=True
)
"""Taxable income over the lower bound, BC428 line 4 "Line 4: Line 2 minus line 3 (cannot be
negative) =": line 1 minus line 3, not below zero; blank when line 3 is blank."""

BC428_BRACKET_RATE_LINE_5 = AmountKind.declare(
    CATALOG, "bc428_bracket_rate_line_5", non_negative=True
)
"""Rate of the column, BC428 line 5 "Line 5: Rate" (5.06%; 7.7%; 10.5%; 12.29%): the printed rate of
the column of lines 2 to 8 that line 1 falls in. It is blank when line 1 is above 137,407, where
lines 9 to 15 apply."""

BC428_BRACKET_TAX_LINE_6 = AmountKind.declare(
    CATALOG, "bc428_bracket_tax_line_6", non_negative=True
)
"""Tax on the part over the lower bound, BC428 line 6 "Line 6: Line 4 multiplied by the percentage
from line 5 =": line 4 times the line 5 rate, rounded to the cent; blank when line 4 or line 5 is
blank."""

BC428_TAX_ON_TAXABLE_INCOME_LINE_8 = AmountKind.declare(
    CATALOG, "bc428_tax_on_taxable_income_line_8", non_negative=True
)
"""British Columbia tax on taxable income, BC428 line 8 "Line 6 plus line 7 British Columbia tax on
taxable income =": line 6 plus line 7 of the column that line 1 falls in; blank when lines 6 and 7
are blank."""

BC428_CPP_EI_AND_OTHER_LINE_33 = AmountKind.declare(
    CATALOG, "bc428_cpp_ei_and_other_line_33", non_negative=True
)
"""BC428 line 33 "Add lines 27 to 32.": the sum of lines
27 and 29. Lines 28, 30, 31 and 32 are not built: a salary-only filer has none of them."""

BC428_SUBTOTAL_LINE_35 = AmountKind.declare(CATALOG, "bc428_subtotal_line_35", non_negative=True)
"""Subtotal, BC428 line 35 "Line 35: Add lines 26, 33 and 34.": the sum of line 26 (a copy of line
25), line 33 and line 34. Line 34 (adoption expenses) is not built: a salary-only filer has none."""

BC428_SUBTOTAL_LINE_37 = AmountKind.declare(CATALOG, "bc428_subtotal_line_37", non_negative=True)
"""Subtotal, BC428 line 37 "Line 37: Line 35 plus line 36 = ^": the sum of line 35 and line 36, the
pension income amount, an optional input read as 0 when the filer has none."""

BC428_SUBTOTAL_LINE_40 = AmountKind.declare(CATALOG, "bc428_subtotal_line_40", non_negative=True)
"""Subtotal, BC428 line 40 "Line 40: Add lines 37 to 39. = ^": the sum of line 37. Lines 38 and 39
are the disability amounts, not built: a salary-only filer has none."""

BC428_STUDENT_LOAN_INTEREST_LINE_41 = AmountKind.declare(
    CATALOG, "bc428_student_loan_interest_line_41", non_negative=True
)
"""Interest paid on your student loans, BC428 line 41 (line 58520) "Interest paid on your student
loans (amount from line 31900 of your return)": a record total of the T1's export
(`ca/student_loan_interest_line_31900`), 0 for a salary-only caller."""

BC428_AMOUNTS_TRANSFERRED_FROM_SPOUSE_LINE_44 = AmountKind.declare(
    CATALOG, "bc428_amounts_transferred_from_spouse_line_44", non_negative=True
)
"""Amounts transferred from your spouse or common-law partner, BC428 line 44 and line 58640 "Line 44
and line 58640: Amounts transferred from your spouse or common-law partner (attach Schedule
BC(S2))": a record total of Schedule BC(S2) line 12, 0 when no spouse figures are given."""

BC428_S2_PARTNER_AGE_65_OR_OLDER = CountKind.declare(
    CATALOG, "bc428_s2_partner_age_65_or_older", non_negative=True
)
"""The spouse or common-law partner aged 65 or older at the end of the year, read from the T1's
`ca/partner_age_65_or_older` (worked out once there from their year of birth) for Schedule BC(S2)
line 1, "Age amount (if your spouse or common-law partner was born in 1960 or earlier)": 1 or 0,
blank when their year is blank."""

BC428_S2_AGE_AMOUNT_LINE_1_INPUT = AmountKind.declare(
    CATALOG, "bc428_s2_age_amount_line_1_input", non_negative=True
)
"""Schedule BC(S2) line 1 and line 59020 "Enter the amount from line 58080 of their Form BC428": the
spouse's age amount as entered, an input read as 0 when left out; line 1 counts it only when they
were born in 1960 or earlier."""

BC428_S2_AGE_AMOUNT_LINE_1 = AmountKind.declare(
    CATALOG, "bc428_s2_age_amount_line_1", non_negative=True
)
"""Schedule BC(S2) line 1 and line 59020 "Age amount (if your spouse or common-law partner was born
in 1960 or earlier): Enter the amount from line 58080 of their Form BC428": the entered amount when
their year of birth shows 65 or older, 0 otherwise."""

BC428_S2_PENSION_INCOME_AMOUNT_LINE_2 = AmountKind.declare(
    CATALOG, "bc428_s2_pension_income_amount_line_2", non_negative=True
)
"""Schedule BC(S2) line 2 and line 59050 "Enter the amount from line 58360 of their Form BC428.
(maximum $1,000)": the spouse's pension income amount as entered, an input read as 0 when left out;
the line 2 step checks it against the printed maximum."""

BC428_S2_PENSION_INCOME_AMOUNT_MAXIMUM_LINE_2 = AmountKind.declare(
    CATALOG, "bc428_s2_pension_income_amount_maximum_line_2", non_negative=True
)
"""Schedule BC(S2) line 2 "(maximum $1,000)": the printed maximum, from the
`ca-bc/s2_pension_income_amount_maximum` dataset; the bound line 2 cannot pass."""

BC428_S2_PENSION_INCOME_AMOUNT_CHECKED_LINE_2 = AmountKind.declare(
    CATALOG, "bc428_s2_pension_income_amount_checked_line_2", non_negative=True
)
"""Schedule BC(S2) line 2 and line 59050 "Enter the amount from line 58360 of their Form BC428.
(maximum $1,000)": the entered amount, passed on unchanged when it is at most the printed maximum, 0
when left out; above the maximum it is refused, not capped."""

BC428_S2_DISABILITY_AMOUNT_LINE_3 = AmountKind.declare(
    CATALOG, "bc428_s2_disability_amount_line_3", non_negative=True
)
"""Schedule BC(S2) line 3 and line 59070 "Enter the amount from line 58440 of their Form BC428": the
spouse's disability amount, an input read as 0 when left out."""

BC428_S2_TUITION_AMOUNT_LINE_4 = AmountKind.declare(
    CATALOG, "bc428_s2_tuition_amount_line_4", non_negative=True
)
"""Schedule BC(S2) line 4 and line 59090 "Enter the provincial amount designated to you from their
forms T2202, TL11A, or TL11C": the tuition and education amounts, an input read as 0 when left
out."""

BC428_S2_TRANSFERABLE_AMOUNTS_LINE_5 = AmountKind.declare(
    CATALOG, "bc428_s2_transferable_amounts_line_5", non_negative=True
)
"""Schedule BC(S2) line 5 "Add lines 1 to 4.": the spouse's age amount, pension income amount (after
its maximum check), disability amount and tuition and education amounts."""

BC428_S2_TRANSFERABLE_AMOUNTS_CHECKED_LINE_5 = AmountKind.declare(
    CATALOG, "bc428_s2_transferable_amounts_checked_line_5", non_negative=True
)
"""Schedule BC(S2) line 5, passed on unchanged once their line 26000 or their Form BC428 line
8 or 15 is given: line 5 above 0 with both left out is refused. Not a line of the form."""

BC428_S2_SPOUSE_TAXABLE_INCOME_LINE_6_INPUT = AmountKind.declare(
    CATALOG, "bc428_s2_spouse_taxable_income_line_6_input", non_negative=True
)
"""Schedule BC(S2) line 6 "Enter the amount from line 26000 of their return on line 6 if it is
$49,279 or less": their taxable income, an input read as blank when left out."""

BC428_S2_SPOUSE_TAX_LINE_6_INPUT = AmountKind.declare(
    CATALOG, "bc428_s2_spouse_tax_line_6_input", non_negative=True
)
"""Schedule BC(S2) line 6 "Amount from line 8 or line 15 (whichever applies) of their Form BC428
divided by 5.06%": their line 8 or 15, an input read as blank when left out."""

BC428_S2_SPOUSE_INCOME_LINE_6 = AmountKind.declare(
    CATALOG, "bc428_s2_spouse_income_line_6", non_negative=True
)
"""Schedule BC(S2) line 6 "Enter the amount from line 26000 of their return on line 6 if it is
$49,279 or less. If it is more than $49,279, enter the result of the following calculation: Amount
from line 8 or line 15 (whichever applies) of their Form BC428 divided by 5.06%": their taxable
income up to the threshold, above it their line 8 or 15 divided by the rate."""

BC428_S2_LINE_7_INPUT = AmountKind.declare(CATALOG, "bc428_s2_line_7_input", non_negative=True)
"""Schedule BC(S2) line 7 "Amount from line 58040 of their Form BC428": an input read as blank when
left out."""

BC428_S2_LINE_8_INPUT = AmountKind.declare(CATALOG, "bc428_s2_line_8_input", non_negative=True)
"""Schedule BC(S2) line 8 "Amount from line 33 of their Form BC428": an input read as blank when
left out."""

BC428_S2_LINE_9_INPUT = AmountKind.declare(CATALOG, "bc428_s2_line_9_input", non_negative=True)
"""Schedule BC(S2) line 9 "Amount from line 58560 of their Form BC428": an input read as blank when
left out."""

BC428_S2_LINE_7_CHECKED = AmountKind.declare(CATALOG, "bc428_s2_line_7_checked", non_negative=True)
"""Schedule BC(S2) line 7, passed on unchanged once given: left blank while line 5 is above 0 it is
refused, 0 when line 5 is 0. Not a line of the form."""

BC428_S2_LINE_8_CHECKED = AmountKind.declare(CATALOG, "bc428_s2_line_8_checked", non_negative=True)
"""Schedule BC(S2) line 8, passed on unchanged once given: left blank while line 5 is above 0 it is
refused, 0 when line 5 is 0. Not a line of the form."""

BC428_S2_LINE_9_CHECKED = AmountKind.declare(CATALOG, "bc428_s2_line_9_checked", non_negative=True)
"""Schedule BC(S2) line 9, passed on unchanged once given: left blank while line 5 is above 0 it is
refused, 0 when line 5 is 0. Not a line of the form."""

BC428_S2_DEDUCTIONS_LINE_10 = AmountKind.declare(
    CATALOG, "bc428_s2_deductions_line_10", non_negative=True
)
"""Schedule BC(S2) line 10 "Add lines 7 to 9.": the sum of lines 7, 8 and 9."""

BC428_S2_ADJUSTED_INCOME_LINE_11 = AmountKind.declare(
    CATALOG, "bc428_s2_adjusted_income_line_11", non_negative=True
)
"""Schedule BC(S2) line 11 and line 59120 "Line 6 minus line 10 (if negative, enter "0")": the
spouse's adjusted taxable income, not below zero."""

BC428_S2_UNUSED_AMOUNTS = AmountKind.declare(CATALOG, "bc428_s2_unused_amounts", non_negative=True)
"""Schedule BC(S2) line 12 "Line 5 minus line 11 (if negative, enter "0")": line 5 less line 11, not
below zero, before the separation rule. Not a line of the form."""

BC428_S2_NOT_SEPARATED_90_DAYS = CountKind.declare(
    CATALOG, "bc428_s2_not_separated_90_days", non_negative=True
)
"""Schedule BC(S2) "You can claim these amounts if you are eligible to claim the equivalent federal
amounts on your federal Schedule 2": the federal schedule's checked answer on separation for 90 days
or more including December 31, 1 when not separated and 0 when separated, which line 12 is counted
by. Not a line of the form."""

BC428_S2_AMOUNTS_TRANSFERRED_LINE_12 = AmountKind.declare(
    CATALOG, "bc428_s2_amounts_transferred_line_12", non_negative=True
)
"""Schedule BC(S2) line 12 "Line 5 minus line 11 (if negative, enter "0") Enter this amount on line
58640 of your Form BC428": the amounts transferred from the spouse, not below zero; the form's
export, read by BC428 line 44."""

BC428_SUBTOTAL_LINE_45 = AmountKind.declare(CATALOG, "bc428_subtotal_line_45", non_negative=True)
"""Subtotal, BC428 line 45 "Line 45: Add lines 40 to 44. = ^": the sum of line 40, the line 41
student loan interest and the line 44 amounts transferred from a spouse. Lines 42 and 43 are tuition
and tuition transferred from a child or grandchild, not built."""

BC428_TOTAL_LINE_54 = AmountKind.declare(CATALOG, "bc428_total_line_54", non_negative=True)
"""Total, BC428 line 54 and line 58800 "Line 45 plus line 53 = ^": line 45 plus line 53, the medical
expenses input read as 0 when blank."""

BC428_TAX_ON_SPLIT_INCOME_LINE_62 = AmountKind.declare(CATALOG, "bc428_tax_on_split_income_line_62")
"""British Columbia tax on split income, BC428 line 62 "Line 62 and line 61510: British Columbia tax
on split income (complete Form T1206)": the tax from Form T1206, an optional input that a
salary-only caller leaves out."""

BC428_AT_RATE_LINE_56 = AmountKind.declare(CATALOG, "bc428_at_rate_line_56", non_negative=True)
"""Credit amounts at the credit rate, BC428 line 56 (line 58840) "Line 54 multiplied by the
percentage from line 55 = ^": line 54 multiplied by the 5.06% of line 55, rounded half-up to the
cent."""

BC428_SUBTOTAL_LINE_58 = AmountKind.declare(CATALOG, "bc428_subtotal_line_58", non_negative=True)
"""Subtotal, BC428 line 58 "Line 56 plus line 57 = ^": line 56 plus line 57, the donations and gifts
input read as 0 when blank."""

BC428_FARMERS_FOOD_DONATION_CREDIT_LINE_59 = AmountKind.declare(
    CATALOG, "bc428_farmers_food_donation_credit_line_59", non_negative=True
)
"""Farmers' food donation credit amount, BC428 line 59 "Line 59 and line 58980: Amount of qualifying
gifts also claimed on line 57 multiplied by 25% = ^": the qualifying gifts times the 25% of the
dataset, rounded half-up to the cent; blank gifts are taken as 0."""

BC428_NON_REFUNDABLE_CREDITS_LINE_60 = AmountKind.declare(
    CATALOG, "bc428_non_refundable_credits_line_60", non_negative=True
)
"""Non-refundable tax credits, BC428 line 60 "Line 60 and line 61500: Line 58 plus line 59 Enter
this amount on line 64.": line 58 plus line 59."""

BC428_TOTAL_LINE_67 = AmountKind.declare(CATALOG, "bc428_total_line_67", non_negative=True)
"""Total, BC428 line 67 "Line 67: Add lines 64 to 66. = ^": line 64 (the non-refundable credits, a
copy of line 60) plus line 65 (the dividend tax credit, blank read as 0) plus line 66 (the minimum
tax carryover), rounded to the cent."""

BC428_TAX_AFTER_CREDITS_LINE_68 = AmountKind.declare(
    CATALOG, "bc428_tax_after_credits_line_68", non_negative=True
)
"""Tax after credits, BC428 line 68 "Line 68: Line 63 minus line 67 (if negative, enter "0") = ^":
line 63 (the tax with split income) minus line 67 (the total), not below 0, rounded to the cent."""

BC428_TAX_WITH_MINIMUM_TAX_LINE_70 = AmountKind.declare(
    CATALOG, "bc428_tax_with_minimum_tax_line_70", non_negative=True
)
"""Tax with the additional minimum tax, BC428 line 70 "Line 70: Line 68 plus line 69 = ^": line 68
(the tax after credits) plus line 69 (the additional minimum tax), rounded to the cent."""

BC428_TAX_AFTER_FOREIGN_CREDIT_LINE_72 = AmountKind.declare(
    CATALOG, "bc428_tax_after_foreign_credit_line_72", non_negative=True
)
"""Tax after the foreign tax credit, BC428 line 72 "Line 72: Line 70 minus line 71 (if negative,
enter "0") = ^": line 70 (the tax with the additional minimum tax) minus line 71 (the provincial
foreign tax credit, blank read as 0), not below 0, rounded to the cent."""

BC428_BRITISH_COLUMBIA_TAX_REDUCTION_LINE_79 = AmountKind.declare(
    CATALOG, "bc428_british_columbia_tax_reduction_line_79", non_negative=True
)
"""British Columbia tax reduction, BC428 line 79 "Line 79: Line 73 minus line 78 (if negative, enter
"0") British Columbia tax reduction = ^": line 73 (the basic reduction) minus line 78 (the
reduction clawback), not below 0, rounded to the cent."""

BC428_TAX_AFTER_REDUCTION_LINE_80 = AmountKind.declare(
    CATALOG, "bc428_tax_after_reduction_line_80", non_negative=True
)
"""Tax after the British Columbia tax reduction, BC428 line 80 "Line 80: Line 72 minus line 79 (if
negative, enter "0") = ^": line 72 (the tax after the foreign tax credit) minus line 79 (the British
Columbia tax reduction), not below 0, rounded to the cent."""

BC428_TAX_AFTER_LOGGING_CREDIT_LINE_82 = AmountKind.declare(
    CATALOG, "bc428_tax_after_logging_credit_line_82", non_negative=True
)
"""Tax after the logging tax credit, BC428 line 82 "Line 82: Line 80 minus line 81 (if negative,
enter "0") = ^": line 80 (the tax after the British Columbia tax reduction) minus line 81 (the
logging tax credit, read as 0 when blank), not below 0, rounded to the cent."""

BC428_TAX_AFTER_POLITICAL_CREDIT_LINE_85 = AmountKind.declare(
    CATALOG, "bc428_tax_after_political_credit_line_85", non_negative=True
)
"""Tax after the political contribution tax credit, BC428 line 85 "Line 85: Line 82 minus line 84
(if negative, enter "0") = ^": line 82 (the tax after the logging tax credit) minus line 84 (the
political contribution tax credit, read as 0 when blank), not below 0, rounded to the cent."""

BC428_TAX_AFTER_ESOP_EVCC_LINE_89 = AmountKind.declare(
    CATALOG, "bc428_tax_after_esop_evcc_line_89", non_negative=True
)
"""Tax after the ESOP and EVCC credits, BC428 line 89 "Line 89: Line 85 minus line 88 (if negative,
enter "0") = ^": line 85 (the tax after the political contribution tax credit) minus line 88 (the
total ESOP and EVCC credits, read as 0 when blank), not below 0, rounded to the cent."""

BC479_NET_INCOME_LINE_1 = AmountKind.declare(CATALOG, "bc479_net_income_line_1", non_negative=False)
"""Net income, BC479 line 1 "Net income from line 23600 of the return (or the amount you would have
entered if the instructions on line 23600 said "if negative, show in brackets")": the net income of
the T1 return before its floor, read from the signed T1 net income export (`ca/net_income_signed`,
not the floored `ca/net_income`). Column 1 only. The form asks for the amount with a negative shown
in brackets, so the kind is signed."""

BC479_SPOUSE_OR_COMMON_LAW_PARTNER = CountKind.declare(
    CATALOG, "bc479_spouse_or_common_law_partner", non_negative=True
)
"""Had a spouse or common-law partner on December 31, BC479 column 2: the T1's checked answer, 1 or
0, never blank. It gates the partner's column. Not a line of the form."""

BC479_SPOUSE_UCCB_RDSP_REPAYMENTS_ENTERED = AmountKind.declare(
    CATALOG, "bc479_spouse_uccb_rdsp_repayments_entered", non_negative=True
)
"""BC479 line 2, column 2: the partner's UCCB and RDSP income repayments as typed (the figure
Schedule 6 line 9, column 2, asks), read as 0 when left out. Not a line of the form."""

BC479_SPOUSE_UCCB_RDSP_REPAYMENTS_LINE_2_COLUMN_2 = AmountKind.declare(
    CATALOG, "bc479_spouse_uccb_rdsp_repayments_line_2_column_2", non_negative=True
)
"""UCCB and RDSP repayments, BC479 line 2 column 2 "Your spouse or common-law partner": the typed
figure for a filer with a partner on December 31, 0 for one without."""

BC479_SPOUSE_INCOME_WITH_REPAYMENTS_LINE_3_COLUMN_2 = AmountKind.declare(
    CATALOG, "bc479_spouse_income_with_repayments_line_3_column_2", non_negative=False
)
"""BC479 line 3 column 2 "Line 1 plus line 2": the partner's net income plus the repayments, signed
as line 1 is."""

BC479_SPOUSE_UCCB_RDSP_INCOME_ENTERED = AmountKind.declare(
    CATALOG, "bc479_spouse_uccb_rdsp_income_entered", non_negative=True
)
"""BC479 line 4, column 2: the partner's UCCB and RDSP income as typed (the figure Schedule 6 line
11, column 2, asks), read as 0 when left out. Not a line of the form."""

BC479_SPOUSE_UCCB_RDSP_INCOME_LINE_4_COLUMN_2 = AmountKind.declare(
    CATALOG, "bc479_spouse_uccb_rdsp_income_line_4_column_2", non_negative=True
)
"""UCCB and RDSP income, BC479 line 4 column 2 "Your spouse or common-law partner": the typed figure
for a filer with a partner on December 31, 0 for one without."""

BC479_SPOUSE_NET_INCOME_LINE_1_COLUMN_2 = AmountKind.declare(
    CATALOG, "bc479_spouse_net_income_line_1_column_2", non_negative=False
)
"""Net income, BC479 line 1 column 2 "Your spouse or common-law partner": the partner's net income
from line 23600 of their return, the figure Schedule 5 line 4 asks for, read as 0 when left out. It
is signed because the form asks for a negative net income shown in brackets."""

BC479_ADJUSTED_NET_INCOME_LINE_5_COLUMN_2 = AmountKind.declare(
    CATALOG, "bc479_adjusted_net_income_line_5_column_2", non_negative=True
)
"""Adjusted net income, BC479 line 5 column 2 "Your spouse or common-law partner": the partner's
line 3 less line 4, floored at 0 as the form prints."""

BC428_NET_INCOME_LINE_74 = AmountKind.declare(
    CATALOG, "bc428_net_income_line_74", non_negative=True
)
"""Net income, BC428 line 74 "Enter your net income from line 23600 of your return": the T1 net
income, line 23600 after its floor."""

BC428_NET_INCOME_OVER_BASE_LINE_76 = AmountKind.declare(
    CATALOG, "bc428_net_income_over_base_line_76", non_negative=True
)
"""Net income over the base amount, BC428 line 76 "Line 76: Line 74 minus line 75 (if negative,
enter "0") =": line 74 less line 75, not below zero."""

BC428_REDUCTION_CLAWBACK_LINE_78 = AmountKind.declare(
    CATALOG, "bc428_reduction_clawback_line_78", non_negative=True
)
"""British Columbia tax reduction clawback, BC428 line 78 "Line 76 multiplied by the percentage from
line 77 =": line 76 times the printed rate of line 77."""

BC479_BRITISH_COLUMBIA_CREDITS_LINE_45 = AmountKind.declare(
    CATALOG, "bc479_british_columbia_credits_line_45", non_negative=True
)
"""British Columbia credits, BC479 line 45 "Enter this amount on line 47900 of your return.": the
British Columbia credits, entered on T1 line 47900."""

BC479_UCCB_RDSP_REPAYMENTS_LINE_2 = AmountKind.declare(
    CATALOG, "bc479_uccb_rdsp_repayments_line_2", non_negative=True
)
"""UCCB and RDSP repayments, BC479 line 2 "Total of the universal child care benefit (UCCB)
repayment (line 21300 of the return) and the registered disability savings plan (RDSP) income
repayment (included on line 23200 of the return)": the total of the two repayments, the sum of
the two T1 lines (read from the T1 form's exports), column 1 (you) only."""

BC479_UCCB_REPAYMENT_LINE_21300 = AmountKind.declare(
    CATALOG, "bc479_uccb_repayment_line_21300", non_negative=True
)
"""BC479 line 2, the part from T1 line 21300 (UCCB repayment): the T1's line, read as the form's
export."""

BC479_RDSP_INCOME_REPAYMENT_LINE_23200 = AmountKind.declare(
    CATALOG, "bc479_rdsp_income_repayment_line_23200", non_negative=True
)
"""BC479 line 2, the RDSP income repayment included on T1 line 23200: the T1's line, read as the
form's export."""

BC479_UCCB_INCOME_LINE_11700 = AmountKind.declare(
    CATALOG, "bc479_uccb_income_line_11700", non_negative=True
)
"""BC479 line 4, the part from T1 line 11700 (UCCB income): the T1's line, read as the form's
export."""

BC479_RDSP_INCOME_LINE_12500 = AmountKind.declare(
    CATALOG, "bc479_rdsp_income_line_12500", non_negative=True
)
"""BC479 line 4, the part from T1 line 12500 (RDSP income): the T1's line, read as the form's
export."""

BC479_INCOME_WITH_REPAYMENTS_LINE_3 = AmountKind.declare(
    CATALOG, "bc479_income_with_repayments_line_3", non_negative=False
)
"""Income with repayments, BC479 line 3 "Line 1 plus line 2": line 1 plus line 2, the UCCB and RDSP
repayments input read as 0 when blank. The result is signed, because line 1 is signed."""

BC479_ADJUSTED_NET_INCOME_LINE_5 = AmountKind.declare(
    CATALOG, "bc479_adjusted_net_income_line_5", non_negative=True
)
"""Adjusted net income, BC479 line 5 "Line 5: Line 3 minus line 4 (if negative, enter "0")": line 3
(the income with repayments) minus line 4 (the UCCB and RDSP income, read as 0 when blank), floored
at 0 as the form prints, rounded to the cent."""

BC479_ADJUSTED_FAMILY_NET_INCOME_LINE_6 = AmountKind.declare(
    CATALOG, "bc479_adjusted_family_net_income_line_6", non_negative=True
)
"""Adjusted family net income, BC479 line 6 "Line 6: Add the amounts from line 5 of columns 1 and
2.": the sum of line 5 of the two columns."""

BC479_THRESHOLD_WITHOUT_SPOUSE = AmountKind.declare(
    CATALOG, "bc479_threshold_without_spouse", non_negative=True
)
"""Threshold, BC479 line 7 "If not, enter $15,000.": the printed figure, from the
`ca-bc/sales_tax_credit_threshold` dataset."""

BC479_THRESHOLD_WITH_SPOUSE = AmountKind.declare(
    CATALOG, "bc479_threshold_with_spouse", non_negative=True
)
"""Threshold, BC479 line 7 "If you had a spouse or common-law partner on December 31, 2025, enter
$18,000.": the printed figure, from the `ca-bc/sales_tax_credit_threshold_spouse` dataset."""

BC479_THRESHOLD_LINE_7 = AmountKind.declare(CATALOG, "bc479_threshold_line_7", non_negative=True)
"""Threshold, BC479 line 7 "Line 7: If you had a spouse or common-law partner on December 31, 2025,
enter $18,000. If not, enter $15,000.": $18,000 with a spouse or common-law partner, else
$15,000."""

BC479_SPOUSE_CREDIT_CLAIM_LINE_10 = AmountKind.declare(
    CATALOG, "bc479_spouse_credit_claim_line_10", non_negative=True
)
"""Additional credit claim, BC479 line 10 "Claim $75": the printed figure, from the
`ca-bc/sales_tax_credit_spouse` dataset."""

BC479_SPOUSE_CREDIT_LINE_10 = AmountKind.declare(
    CATALOG, "bc479_spouse_credit_line_10", non_negative=True
)
"""Additional credit for your spouse or common-law partner, BC479 line 10 (line 60350): the claim
with a spouse or common-law partner on December 31, else 0.00; also 0.00 when a condition printed
in the guide bars it (`BC479_SPOUSE_CREDIT_NOT_BARRED`)."""

BC479_INCOME_FOR_SALES_TAX_CREDIT_LINE_8 = AmountKind.declare(
    CATALOG, "bc479_income_for_sales_tax_credit_line_8", non_negative=True
)
"""Income for the sales tax credit, BC479 line 8 "Line 8: Line 6 minus line 7 (if negative, enter
"0") Income for the sales tax credit = ^": line 6 (the adjusted family net income) minus line 7 (the
threshold), not below 0, rounded to the cent."""

BC479_INCOME_REDUCTION_LINE_12 = AmountKind.declare(
    CATALOG, "bc479_income_reduction_line_12", non_negative=True
)
"""Income reduction, BC479 line 12 "Line 12: Amount from line 8 ^ multiplied by 2% = ^": line 8
(the income for the sales tax credit) times the printed 2%, rounded to the cent."""

BC479_BASIC_SALES_TAX_CREDIT_LINE_9 = AmountKind.declare(
    CATALOG, "bc479_basic_sales_tax_credit_line_9", non_negative=True
)
"""Basic sales tax credit, BC479 line 9 (line 60330) "Basic sales tax credit Claim $75": the amount
claimed, the same at every income, or 0.00 for a filer under 19 at the end of the year (from the
year of birth, `ca/birth_year`; see `BC479_AGE_19_OR_OLDER`) or when a condition printed in the
guide bars the credit (`BC479_SALES_TAX_CREDIT_NOT_BARRED`)."""

BC479_BASIC_SALES_TAX_CREDIT_CLAIM_LINE_9 = AmountKind.declare(
    CATALOG, "bc479_basic_sales_tax_credit_claim_line_9", non_negative=True
)
"""Basic sales tax credit claim, BC479 line 9 "Claim $75": the printed figure, from the
`ca-bc/sales_tax_credit_basic` dataset."""

BC479_AGE_19_OR_OLDER = CountKind.declare(CATALOG, "bc479_age_19_or_older", non_negative=True)
"""Aged 19 or older at the end of the year as Form BC479 line 9 reads it: the T1's
`ca/age_19_or_older` (worked out once there from the year of birth), taken from the export of
`ca/t1_lines_copied_by_provinces` by `core/first_record_count`: 1 or 0, blank when the year is
blank. The BC guide 5010-PC: the sales tax credit is for a filer who was 19 or older, had a spouse
or common-law partner, or was a parent of a child."""

BC428_BRITISH_COLUMBIA_TAX_ON_TAXABLE_INCOME_LINE_61 = AmountKind.declare(
    CATALOG, "bc428_british_columbia_tax_on_taxable_income_line_61", non_negative=True
)
"""British Columbia tax on taxable income, BC428 line 61 "Line 61: British Columbia tax on taxable
income from line 8 or 15 ^": the amount of line 8 or of line 15, whichever the taxable income is
in; the other is blank."""

BC428_BASIC_REDUCTION_LINE_73 = AmountKind.declare(
    CATALOG, "bc428_basic_reduction_line_73", non_negative=True
)
"""Basic reduction, BC428 line 73 "Basic reduction Claim $562": the amount claimed, the British
Columbia basic tax reduction, claimed whole at every salary (line 79 phases it out)."""

BC428_TAX_WITH_SPLIT_INCOME_LINE_63 = AmountKind.declare(
    CATALOG, "bc428_tax_with_split_income_line_63"
)
"""Tax with split income, BC428 line 63 "Line 63: Line 61 plus line 62 = ^": line 61 plus line 62,
the tax on split income input read as 0 when blank. The form prints no floor for the line, so the
kind is signed."""

BC428_LOGGING_TAX_CREDIT_LINE_81 = AmountKind.declare(
    CATALOG, "bc428_logging_tax_credit_line_81", non_negative=True
)
"""British Columbia logging tax credit, BC428 line 81 "Line 81: British Columbia logging tax credit
from Form FIN 542S or Form FIN 542P": a caller input that is read as blank when left out."""

BC479_UCCB_RDSP_INCOME_LINE_4 = AmountKind.declare(
    CATALOG, "bc479_uccb_rdsp_income_line_4", non_negative=True
)
"""UCCB and RDSP income, BC479 line 4 "Total of the UCCB income (line 11700 of the return) and the
RDSP income (line 12500 of the return)": the total of the two incomes, a caller input that is read
as blank when left out, column 1 (you) only."""

BC479_HOME_RENOVATION_EXPENSES_LINE_14 = AmountKind.declare(
    CATALOG, "bc479_home_renovation_expenses_line_14", non_negative=True
)
"""Home renovation expenses, BC479 line 14 "Enter your home renovation expenses from line 5 of your
Schedule BC(S12). (maximum $10,000)": the amount from line 5 of Schedule BC(S12), a caller input
that is read as blank when left out; the line 14 check step checks it against the printed
maximum."""

BC479_HOME_RENOVATION_EXPENSES_MAXIMUM = AmountKind.declare(
    CATALOG, "bc479_home_renovation_expenses_maximum", non_negative=True
)
"""Home renovation expenses maximum, printed on BC479 line 14 "(maximum $10,000)": the printed
maximum, from the `ca-bc/home_renovation_expenses_maximum` dataset; the bound line 14 cannot
pass."""

BC479_HOME_RENOVATION_EXPENSES_CHECKED = AmountKind.declare(
    CATALOG, "bc479_home_renovation_expenses_checked", non_negative=True
)
"""Home renovation expenses, BC479 line 14 "Enter your home renovation expenses from line 5 of your
Schedule BC(S12). (maximum $10,000)": the entered amount, passed on unchanged when it is at most
the printed maximum, blank when left out; above the maximum it is refused, not capped. Line 14
multiplies it by 10%."""

BC479_HOME_RENOVATION_CREDIT_LINE_14 = AmountKind.declare(
    CATALOG, "bc479_home_renovation_credit_line_14", non_negative=True
)
"""Home renovation credit, BC479 line 14 "Line 14: Enter your home renovation expenses from line 5
of your Schedule BC(S12). (maximum $10,000) Line 60480 ^ multiplied by 10% = ^": the checked line 14
expenses times the printed 10%, rounded to the cent. An amount above the printed $10,000 maximum is
rejected before this step, not multiplied."""

BC479_TRAINING_CREDIT_INDIVIDUALS_LINE_31 = AmountKind.declare(
    CATALOG, "bc479_training_credit_individuals_line_31", non_negative=True
)
"""Training tax credit (individuals), BC479 line 31 (line 60550) "(complete Form T1014)": the
amount as the filer gives it, an optional input; a blank input is read as blank."""

BC479_TRAINING_CREDIT_EMPLOYERS_LINE_32 = AmountKind.declare(
    CATALOG, "bc479_training_credit_employers_line_32", non_negative=True
)
"""Training tax credit (employers), BC479 line 32 (line 60560) "(complete Form T1014-1)": the
amount as the filer gives it, an optional input; a blank input is read as blank."""

BC479_SHIPBUILDING_CREDIT_LINE_33 = AmountKind.declare(
    CATALOG, "bc479_shipbuilding_credit_line_33", non_negative=True
)
"""Shipbuilding and ship repair industry tax credit, BC479 line 33 (line 60570): the amount as the
filer gives it, an optional input; a blank input is read as blank."""

BC479_TRAINING_CREDITS_LINE_34 = AmountKind.declare(
    CATALOG, "bc479_training_credits_line_34", non_negative=True
)
"""Training credits total, BC479 line 34 "Line 34: Add lines 31 to 33": the sum of lines 31 to 33
(the T1014, T1014-1 and shipbuilding credits); a blank line is read as 0."""

BC479_RENTERS_MONTHS_LINE_37 = CountKind.declare(
    CATALOG, "bc479_renters_months_line_37", non_negative=True
)
"""Months rent was paid, BC479 line 37 (line 60575) "Number of months rent was paid for all rental
units (total of column C from the table above)", as the caller gives it; blank when the caller paid
no rent, and the line 44 gate reads it as 0 months."""

BC479_RENTERS_MONTHS_ENOUGH = CountKind.declare(
    CATALOG, "bc479_renters_months_enough", non_negative=True
)
"""BC renter's tax credit, rent paid for at least six months (British Columbia Tax Information for
2025, CRA 5010-PC): 1 when the months of line 37 are at least six, 0 otherwise."""

BC479_RENTERS_MAXIMUM_LINE_38 = AmountKind.declare(
    CATALOG, "bc479_renters_maximum_line_38", non_negative=True
)
"""Renter's tax credit maximum amount, BC479 line 38 "Renter's tax credit maximum amount 400.00",
the printed figure."""

BC479_RENTERS_THRESHOLD_LINE_40 = AmountKind.declare(
    CATALOG, "bc479_renters_threshold_line_40", non_negative=True
)
"""Income threshold, BC479 line 40 "Income threshold 64,764.00", the printed figure."""

BC479_RENTERS_INCOME_OVER_THRESHOLD_LINE_41 = AmountKind.declare(
    CATALOG, "bc479_renters_income_over_threshold_line_41", non_negative=True
)
"""BC479 line 41 "Line 39 minus line 40 (if negative, enter "0")": the adjusted family net income
(line 39 is the carry of line 6) less the threshold, not below 0."""

BC479_RENTERS_REDUCTION_LINE_43 = AmountKind.declare(
    CATALOG, "bc479_renters_reduction_line_43", non_negative=True
)
"""BC479 line 43 "Line 41 multiplied by the percentage from line 42": line 41 times the printed
2%."""

BC479_RENTERS_CREDIT_BEFORE_MONTHS_CHECK = AmountKind.declare(
    CATALOG, "bc479_renters_credit_before_months_check", non_negative=True
)
"""BC479 line 44 "Line 38 minus line 43 (if negative, enter "0")", before the form's gate on line 37
(no rent paid) is applied."""

BC479_RENTERS_ZERO = AmountKind.declare(CATALOG, "bc479_renters_zero", non_negative=True)
"""The printed "0" of the renter's tax credit, the form's own figure when rent was not paid for six
months."""

BC479_RENTERS_CREDIT_CLAIM_LINE_44 = AmountKind.declare(
    CATALOG, "bc479_renters_credit_claim_line_44", non_negative=True
)
"""BC479 line 44 before the age test: "0" when line 37 is under six months (blank read as 0), else
"Line 38 minus line 43 (if negative, enter "0")"."""

BC479_CONFINED_TO_PRISON_OVER_SIX_MONTHS = CountKind.declare(
    CATALOG, "bc479_confined_to_prison_over_six_months", non_negative=True
)
"""BC479 sales tax credit and renter's tax credit (guide 5010-PC), "Sales tax credit": "You were
confined to a prison or a similar institution at the end of the year and you have been confined for
more than six months in total for the year that you are claiming the credit"; "British Columbia
renter's tax credit": "You were confined to a prison or similar institution at the end of the year
and you have been confined for more than six months in total for the year that you are claiming the
credit": the caller's optional answer, 1 for yes and 0 for no, a blank read as 0. It is not a line
of the form."""

BC479_CONFINED_TO_PRISON_OVER_SIX_MONTHS_CHECKED = CountKind.declare(
    CATALOG, "bc479_confined_to_prison_over_six_months_checked", non_negative=True
)
"""The answer of `ca-bc/bc479_confined_to_prison_over_six_months` after the check that it is 0 or 1
(`ca/yes_or_no_count`), a blank read as 0; 2 or more is refused, not capped."""

BC479_RETURN_OF_A_PERSON_WHO_DIED = CountKind.declare(
    CATALOG, "bc479_return_of_a_person_who_died", non_negative=True
)
"""BC479 sales tax credit and renter's tax credit (guide 5010-PC), "Sales tax credit" and "British
Columbia renter's tax credit", each: "Do not claim this credit on a return for a person who died in
2025": the caller's optional answer, 1 for yes and 0 for no, a blank read as 0. It is not a line
of the form."""

BC479_RETURN_OF_A_PERSON_WHO_DIED_CHECKED = CountKind.declare(
    CATALOG, "bc479_return_of_a_person_who_died_checked", non_negative=True
)
"""The answer of `ca-bc/bc479_return_of_a_person_who_died` after the check that it is 0 or 1
(`ca/yes_or_no_count`), a blank read as 0; 2 or more is refused, not capped."""

BC479_BANKRUPTCY_RETURN = CountKind.declare(CATALOG, "bc479_bankruptcy_return", non_negative=True)
"""BC479 sales tax credit and renter's tax credit (guide 5010-PC), "Sales tax credit": "The British
Columbia sales tax credit cannot be claimed on your pre-bankruptcy return or in-bankruptcy
return"; "British Columbia renter's tax credit": "The British Columbia renter's tax credit cannot
be claimed on your pre-bankruptcy or in-bankruptcy return": the caller's optional answer, 1 for
yes and 0 for no, a blank read as 0. It is not a line of the form."""

BC479_BANKRUPTCY_RETURN_CHECKED = CountKind.declare(
    CATALOG, "bc479_bankruptcy_return_checked", non_negative=True
)
"""The answer of `ca-bc/bc479_bankruptcy_return` after the check that it is 0 or 1
(`ca/yes_or_no_count`), a blank read as 0; 2 or more is refused, not capped."""

BC479_NOT_RESIDENT_ON_DECEMBER_31 = CountKind.declare(
    CATALOG, "bc479_not_resident_on_december_31", non_negative=True
)
"""BC479 sales tax credit and renter's tax credit (guide 5010-PC), "Sales tax credit": "You can
claim this credit if, on December 31, 2025, you were a resident of British Columbia"; "British
Columbia renter's tax credit": "You were a resident of British Columbia at the end of December
31 of the year for which you are claiming the credit": the caller's optional answer, 1 for yes
(not a resident) and 0 for no, a blank read as 0. It is not a line of the form."""

BC479_NOT_RESIDENT_ON_DECEMBER_31_CHECKED = CountKind.declare(
    CATALOG, "bc479_not_resident_on_december_31_checked", non_negative=True
)
"""The answer of `ca-bc/bc479_not_resident_on_december_31` after the check that it is 0 or 1
(`ca/yes_or_no_count`), a blank read as 0; 2 or more is refused, not capped."""

BC479_EXEMPT_FROM_INCOME_TAX = CountKind.declare(
    CATALOG, "bc479_exempt_from_income_tax", non_negative=True
)
"""BC479 sales tax credit (guide 5010-PC): "You were exempt from income tax at the end of the year":
the caller's optional answer, 1 for yes and 0 for no, a blank read as 0. It is not a line of the
form."""

BC479_EXEMPT_FROM_INCOME_TAX_CHECKED = CountKind.declare(
    CATALOG, "bc479_exempt_from_income_tax_checked", non_negative=True
)
"""The answer of `ca-bc/bc479_exempt_from_income_tax` after the check that it is 0 or 1
(`ca/yes_or_no_count`), a blank read as 0; 2 or more is refused, not capped."""

BC479_FOREIGN_COUNTRY_EMPLOYEE = CountKind.declare(
    CATALOG, "bc479_foreign_country_employee", non_negative=True
)
"""BC479 renter's tax credit (guide 5010-PC): "You were an employee of a foreign country or were a
family member or servant of the employee of a foreign country": the caller's optional answer, 1
for yes and 0 for no, a blank read as 0. It is not a line of the form."""

BC479_FOREIGN_COUNTRY_EMPLOYEE_CHECKED = CountKind.declare(
    CATALOG, "bc479_foreign_country_employee_checked", non_negative=True
)
"""The answer of `ca-bc/bc479_foreign_country_employee` after the check that it is 0 or 1
(`ca/yes_or_no_count`), a blank read as 0; 2 or more is refused, not capped."""

BC479_PARTNER_NOT_RESIDENT_ON_DECEMBER_31 = CountKind.declare(
    CATALOG, "bc479_partner_not_resident_on_december_31", non_negative=True
)
"""BC479 line 10 (guide 5010-PC, "Sales tax credit"): "If you are claiming the additional credit for
your spouse or common-law partner (line 10), your spouse or common-law partner must have been a
resident of British Columbia on December 31, 2025": the caller's optional answer, 1 for yes (the
partner was not a resident) and 0 for no, a blank read as 0. It bars line 10 only. It is not a line
of the form."""

BC479_PARTNER_NOT_RESIDENT_ON_DECEMBER_31_CHECKED = CountKind.declare(
    CATALOG, "bc479_partner_not_resident_on_december_31_checked", non_negative=True
)
"""The answer of `ca-bc/bc479_partner_not_resident_on_december_31` after the check that it is 0 or 1
(`ca/yes_or_no_count`), a blank read as 0; 2 or more is refused, not capped."""

BC479_PARTNER_CONFINED_TO_PRISON_OVER_SIX_MONTHS = CountKind.declare(
    CATALOG, "bc479_partner_confined_to_prison_over_six_months", non_negative=True
)
"""BC479 lines 9 and 10 (guide 5010-PC, "Sales tax credit"): "You or your spouse are not eligible
for this credit if any of the following conditions apply to either of you: ... You were confined
to a prison or a similar institution at the end of the year and you have been confined for more
than six months in total for the year that you are claiming the credit": the caller's optional
answer for the spouse or common-law partner, 1 for yes and 0 for no, a blank read as 0. It bars the
sales tax credit, and line 10 with it. It is not a line of the form."""

BC479_PARTNER_CONFINED_TO_PRISON_OVER_SIX_MONTHS_CHECKED = CountKind.declare(
    CATALOG, "bc479_partner_confined_to_prison_over_six_months_checked", non_negative=True
)
"""The answer of `ca-bc/bc479_partner_confined_to_prison_over_six_months` after the check that it is
0 or 1 (`ca/yes_or_no_count`), a blank read as 0; 2 or more is refused, not capped."""

BC479_PARTNER_EXEMPT_FROM_INCOME_TAX = CountKind.declare(
    CATALOG, "bc479_partner_exempt_from_income_tax", non_negative=True
)
"""BC479 lines 9 and 10 (guide 5010-PC, "Sales tax credit"): "You or your spouse are not eligible
for this credit if any of the following conditions apply to either of you: ... You were exempt
from income tax at the end of the year": the caller's optional answer for the spouse or
common-law partner, 1 for yes and 0 for no, a blank read as 0. It bars the sales tax credit, and
line 10 with it. It is not a line of the form."""

BC479_PARTNER_EXEMPT_FROM_INCOME_TAX_CHECKED = CountKind.declare(
    CATALOG, "bc479_partner_exempt_from_income_tax_checked", non_negative=True
)
"""The answer of `ca-bc/bc479_partner_exempt_from_income_tax` after the check that it is 0 or 1
(`ca/yes_or_no_count`), a blank read as 0; 2 or more is refused, not capped."""

BC479_PARTNER_INCARCERATED = CountKind.declare(
    CATALOG, "bc479_partner_incarcerated", non_negative=True
)
"""BC479 line 10 (guide 5010-PC, "Sales tax credit"): "You had a spouse or common-law partner on
December 31, 2025, who was not a resident of British Columbia, was incarcerated, or was exempted
from income tax, and your adjusted family net income was $21,750 or more": the caller's optional
answer for a partner who was incarcerated, in the bullet's own words, 1 for yes and 0 for no, a
blank read as 0. It bars line 10 only when line 6 is $21,750 or more. It is not a line of the
form."""

BC479_PARTNER_INCARCERATED_CHECKED = CountKind.declare(
    CATALOG, "bc479_partner_incarcerated_checked", non_negative=True
)
"""The answer of `ca-bc/bc479_partner_incarcerated` after the check that it is 0 or 1
(`ca/yes_or_no_count`), a blank read as 0; 2 or more is refused, not capped."""

BC479_PARTNER_EXEMPTED_FROM_INCOME_TAX = CountKind.declare(
    CATALOG, "bc479_partner_exempted_from_income_tax", non_negative=True
)
"""BC479 line 10 (guide 5010-PC, "Sales tax credit"): "You had a spouse or common-law partner on
December 31, 2025, who was not a resident of British Columbia, was incarcerated, or was exempted
from income tax, and your adjusted family net income was $21,750 or more": the caller's optional
answer for a partner who was exempted from income tax, in the bullet's own words, 1 for yes and 0
for no, a blank read as 0. It bars line 10 only when line 6 is $21,750 or more. It is not a
line of the form."""

BC479_PARTNER_EXEMPTED_FROM_INCOME_TAX_CHECKED = CountKind.declare(
    CATALOG, "bc479_partner_exempted_from_income_tax_checked", non_negative=True
)
"""The answer of `ca-bc/bc479_partner_exempted_from_income_tax` after the check that it is 0 or 1
(`ca/yes_or_no_count`), a blank read as 0; 2 or more is refused, not capped."""

BC479_PARTNER_CLAIMING_SALES_TAX_CREDIT = CountKind.declare(
    CATALOG, "bc479_partner_claiming_sales_tax_credit", non_negative=True
)
"""BC479 lines 9 and 10 (guide 5010-PC, "Sales tax credit"): "If you had an eligible spouse or
common-law partner on December 31, 2025, you and your spouse or common-law partner need to decide
who will claim the sales tax credit for the both of you": the caller's optional answer "your
spouse or common-law partner is claiming the credit for both of you", 1 for yes and 0 for no, a
blank read as 0. It is not a line of the form."""

BC479_PARTNER_CLAIMING_SALES_TAX_CREDIT_CHECKED = CountKind.declare(
    CATALOG, "bc479_partner_claiming_sales_tax_credit_checked", non_negative=True
)
"""The answer of `ca-bc/bc479_partner_claiming_sales_tax_credit` after the check that it is 0 or 1
(`ca/yes_or_no_count`), a blank read as 0; 2 or more is refused, not capped."""

BC479_PARTNER_CLAIMING_RENTERS_CREDIT = CountKind.declare(
    CATALOG, "bc479_partner_claiming_renters_credit", non_negative=True
)
"""BC479 line 44 (guide 5010-PC, "British Columbia renter's tax credit"): "If you have a spouse or
common-law partner, only one credit can be claimed per couple even if both rent their own homes":
the caller's optional answer "your spouse or common-law partner is claiming the credit for both of
you", 1 for yes and 0 for no, a blank read as 0. It is not a line of the form."""

BC479_PARTNER_CLAIMING_RENTERS_CREDIT_CHECKED = CountKind.declare(
    CATALOG, "bc479_partner_claiming_renters_credit_checked", non_negative=True
)
"""The answer of `ca-bc/bc479_partner_claiming_renters_credit` after the check that it is 0 or 1
(`ca/yes_or_no_count`), a blank read as 0; 2 or more is refused, not capped."""

BC479_SALES_TAX_CREDIT_NOT_BARRED = CountKind.declare(
    CATALOG, "bc479_sales_tax_credit_not_barred", non_negative=True
)
"""BC479 sales tax credit (lines 9 and 10) not barred: 0 when any of the guide's printed conditions
applies (confined, a person who died, bankruptcy, not a resident on December 31, exempt from
income tax, the partner confined or exempt, the partner claiming the credit for both), else 1,
from the `ca-bc/sales_tax_credit_exclusions` dataset. Not a line of the form."""

BC479_RENTERS_CREDIT_NOT_BARRED = CountKind.declare(
    CATALOG, "bc479_renters_credit_not_barred", non_negative=True
)
"""BC479 renter's tax credit (line 44) not barred: 0 when any of the guide's printed conditions
applies (confined, a person who died, bankruptcy, not a resident on December 31, employee of a
foreign country, the partner claiming the credit for both), else 1, from the
`ca-bc/renters_credit_exclusions` dataset. Not a line of the form."""

BC479_SPOUSE_CREDIT_NOT_BARRED = CountKind.declare(
    CATALOG, "bc479_spouse_credit_not_barred", non_negative=True
)
"""BC479 line 10 not barred: 0 when the credit is barred for line 9
(`ca-bc/bc479_sales_tax_credit_not_barred` is 0) or the spouse or common-law partner was not a
resident of British Columbia on December 31, or was incarcerated or exempted from income tax with
line 6 at $21,750 or more (the partner bullet), else 1, from the `ca-bc/spouse_credit_exclusions`
dataset. Not a line of the form."""

BC479_BASIC_SALES_TAX_CREDIT_BEFORE_EXCLUSIONS_LINE_9 = AmountKind.declare(
    CATALOG, "bc479_basic_sales_tax_credit_before_exclusions_line_9", non_negative=True
)
"""BC479 line 9 before the printed conditions that bar the credit: the claim times the aged 19 or
older flag."""

BC479_SPOUSE_CREDIT_BEFORE_EXCLUSIONS_LINE_10 = AmountKind.declare(
    CATALOG, "bc479_spouse_credit_before_exclusions_line_10", non_negative=True
)
"""BC479 line 10 before the printed conditions that bar the credit: the claim times the partner
answer."""

BC479_RENTERS_CREDIT_BEFORE_EXCLUSIONS_LINE_44 = AmountKind.declare(
    CATALOG, "bc479_renters_credit_before_exclusions_line_44", non_negative=True
)
"""BC479 line 44 before the printed conditions that bar the credit: the claim times the aged 19 or
older flag."""

BC479_RENTERS_AGE_19_OR_OLDER = CountKind.declare(
    CATALOG, "bc479_renters_age_19_or_older", non_negative=True
)
"""Aged 19 or older at the end of the year as the renter's tax credit reads it: the T1's
`ca/age_19_or_older`, taken from the export of `ca/t1_lines_copied_by_provinces` by
`core/first_record_count`: 1 or 0, blank when the year is blank. The BC guide 5010-PC: the credit is
for a filer who was 19 or older, married or in a common-law partnership, or a parent of a child."""

BC479_RENTERS_CREDIT_LINE_44 = AmountKind.declare(
    CATALOG, "bc479_renters_credit_line_44", non_negative=True
)
"""British Columbia renter's tax credit, BC479 line 44 (line 60576): "0" when line 37 is under six
months (blank read as 0), the filer was under 19 at the end of the year or a condition printed in
the guide bars the credit (`BC479_RENTERS_CREDIT_NOT_BARRED`), else "Line 38 minus line 43 (if
negative, enter "0")"."""

BC479_CREDIT_BEFORE_REDUCTION_LINE_11 = AmountKind.declare(
    CATALOG, "bc479_credit_before_reduction_line_11", non_negative=True
)
"""Credit before the income reduction, BC479 line 11 "Line 11: Line 9 plus line 10 = ^": the basic
sales tax credit (line 9) plus the spouse or common-law partner additional credit (line 10)."""

BC479_SALES_TAX_CREDIT_LINE_13 = AmountKind.declare(
    CATALOG, "bc479_sales_tax_credit_line_13", non_negative=True
)
"""Sales tax credit, BC479 line 13 "Line 13: Line 11 minus line 12 (if negative, enter "0") Sales
tax credit = ^": line 11 (the credit before the income reduction) minus line 12 (the income
reduction), not below 0, rounded to the cent."""

BC479_PAGE_1_TOTAL_LINE_15 = AmountKind.declare(
    CATALOG, "bc479_page_1_total_line_15", non_negative=True
)
"""Page 1 total, BC479 line 15 "Line 15: Line 13 plus line 14 = ^": the sales tax credit (line 13)
plus the home renovation credit (line 14), rounded to the cent. Line 16 carries it to the next
page with no step of its own."""

BC479_VENTURE_CAPITAL_UNUSED_CREDIT_LINE_17 = AmountKind.declare(
    CATALOG, "bc479_venture_capital_unused_credit_line_17", non_negative=True
)
"""Unused venture capital tax credit, BC479 line 17 "Enter your unused venture capital tax credit
from your most recent notice of assessment or reassessment": the amount as the filer gives it,
an optional input; a blank input is read as blank."""

BC479_VENTURE_CAPITAL_CREDIT_LINE_18 = AmountKind.declare(
    CATALOG, "bc479_venture_capital_credit_line_18", non_negative=True
)
"""Venture capital tax credit amount, BC479 line 18 (line 60489) "Tax credit amount": the amount as
the filer gives it, an optional input; a blank input is read as blank."""

BC479_VENTURE_CAPITAL_CREDIT_SUM_LINE_20 = AmountKind.declare(
    CATALOG, "bc479_venture_capital_credit_sum_line_20", non_negative=True
)
"""Line 17 plus line 18, BC479 line 20 "Add lines 17 and 18. (maximum $120,000)": the sum before
the printed maximum is applied; a blank line is read as 0."""

BC479_VENTURE_CAPITAL_CREDIT_LINE_20 = AmountKind.declare(
    CATALOG, "bc479_venture_capital_credit_line_20", non_negative=True
)
"""Venture capital tax credit, BC479 line 20 "Add lines 17 and 18. (maximum $120,000)": line 17 plus
line 18, the lesser of the sum and the printed maximum."""

BC479_VENTURE_CAPITAL_CREDIT_LINE_21 = AmountKind.declare(
    CATALOG, "bc479_venture_capital_credit_line_21", non_negative=True
)
"""Venture capital tax credit amount, BC479 line 21 (line 60490) "Tax credit amount": the amount as
the filer gives it, an optional input; a blank input is read as blank."""

BC479_VENTURE_CAPITAL_CREDIT_LINE_23 = AmountKind.declare(
    CATALOG, "bc479_venture_capital_credit_line_23", non_negative=True
)
"""Venture capital tax credit amount, BC479 line 23 (line 60495) "Tax credit amount": the amount as
the filer gives it, an optional input; a blank input is read as blank."""

BC479_VENTURE_CAPITAL_CREDIT_SUM_LINE_25 = AmountKind.declare(
    CATALOG, "bc479_venture_capital_credit_sum_line_25", non_negative=True
)
"""Line 20 plus lines 21 and 23, BC479 line 25 "Add lines 20, 21, and 23. (maximum $300,000)": the
sum before the printed maximum is applied; a blank line is read as 0."""

BC479_VENTURE_CAPITAL_CREDIT_LINE_25 = AmountKind.declare(
    CATALOG, "bc479_venture_capital_credit_line_25", non_negative=True
)
"""British Columbia venture capital tax credit, BC479 line 25 "Add lines 20, 21, and 23. (maximum
$300,000)": the sum of those lines, the lesser of the sum and the printed maximum."""

BC479_MINING_EXPLORATION_CREDIT_LINE_26 = AmountKind.declare(
    CATALOG, "bc479_mining_exploration_credit_line_26", non_negative=True
)
"""British Columbia mining exploration tax credit, BC479 line 26 "Enter the amount from line 23 of
your Form T88": the credit taken from Form T88, a caller input that is read as blank when left
out."""

BC479_CLEAN_BUILDINGS_CREDIT_LINE_30 = AmountKind.declare(
    CATALOG, "bc479_clean_buildings_credit_line_30", non_negative=True
)
"""Total allowable credit, BC479 line 30 "Line 30: Total allowable credit: Line 28 plus line 29
= ^": lines 28 and 29 are not built, so the total is a caller input that is read as blank when
left out."""

BC479_PAGE_2_TOTAL_LINE_35 = AmountKind.declare(
    CATALOG, "bc479_page_2_total_line_35", non_negative=True
)
"""Page 2 total, BC479 line 35 "Line 35: Add lines 16, 25, 26, 30 and 34. = ^": the page 1 total
(line 15, carried by line 16) plus the venture capital, mining exploration, clean buildings and
training credits, each blank one read as 0, rounded to the cent."""

AVERAGE_TAX_RATE = AmountKind.declare(CATALOG, "average_tax_rate", non_negative=True)
"""Average tax rate on the take-home basis, the British Columbia return
summary's own figure (no form
prints it): the income tax, CPP (Schedule 8 lines 25 and 28), EI (T2204 line 16) together divided
by the salary (`ca/return_employment_income`), as a fraction, so 0.1598 is 15.98%. Paid credits
are not in it. It is 0 when the salary is 0."""

BRITISH_COLUMBIA_BRACKET_RATE_LINE_5_RETURN = AmountKind.declare(
    CATALOG, "british_columbia_bracket_rate_line_5_return", non_negative=True
)
"""British Columbia bracket rate, BC428 line 5 "Line 5: Rate": the printed rate of the table 1
column that line 1 falls in (taxable income up to 137,407), read from BC428 into the return
summary, 0 where the line is blank."""

BRITISH_COLUMBIA_BRACKET_RATE_LINE_12_RETURN = AmountKind.declare(
    CATALOG, "british_columbia_bracket_rate_line_12_return", non_negative=True
)
"""British Columbia bracket rate, BC428 line 12 "Line 12: Rate": the printed rate of the table 2
column that line 1 falls in (taxable income above 137,407), read from BC428 into the return
summary, 0 where the line is blank."""

BRITISH_COLUMBIA_BRACKET_RATE_RETURN = AmountKind.declare(
    CATALOG, "british_columbia_bracket_rate_return", non_negative=True
)
"""British Columbia bracket rate: BC428 line 5 plus line 12, of which one is always blank, so the
rate of the bracket the taxable income falls in. Not printed on the form."""

BRITISH_COLUMBIA_TAX_AFTER_REDUCTION_RETURN = AmountKind.declare(
    CATALOG, "british_columbia_tax_after_reduction_return", non_negative=True
)
"""British Columbia tax after the tax reduction, BC428 line 80 "Line 72 minus line 79 (if negative,
enter "0")": the one amount of BC428's export totalled into the return summary's own artifact, the
base of the British Columbia rate gate."""

BRITISH_COLUMBIA_RATE_GATE = AmountKind.declare(
    CATALOG, "british_columbia_rate_gate", non_negative=True
)
"""British Columbia rate gate: 0 where the British Columbia tax after the tax reduction (BC428 line
80) is 0.00 and 1 where it is at least one cent, from the `ca-bc/marginal_rate_gate` dataset. A
plain figure, not printed on the form."""

BRITISH_COLUMBIA_TAX_REDUCTION_RETURN = AmountKind.declare(
    CATALOG, "british_columbia_tax_reduction_return", non_negative=True
)
"""British Columbia tax reduction, BC428 line 79: the one amount of BC428's export totalled into the
return summary's own artifact, the base of the reduction gate."""

BRITISH_COLUMBIA_REDUCTION_GATE = AmountKind.declare(
    CATALOG, "british_columbia_reduction_gate", non_negative=True
)
"""British Columbia reduction gate: 0 where the British Columbia tax reduction (BC428 line 79) is
0.00 and 1 where it is at least one cent, from the `ca-bc/marginal_rate_gate` dataset: the
reduction's slope counts only up to the net income where the reduction reaches zero (40,807). A
plain figure, not printed on the form."""

BRITISH_COLUMBIA_REDUCTION_CLAWBACK_RETURN = AmountKind.declare(
    CATALOG, "british_columbia_reduction_clawback_return", non_negative=True
)
"""British Columbia tax reduction clawback, BC428 line 78 "Line 76 multiplied by the percentage from
line 77": the one amount of BC428's export totalled into the return summary's own artifact, the
base of the reduction slope."""

BRITISH_COLUMBIA_REDUCTION_SLOPE = AmountKind.declare(
    CATALOG, "british_columbia_reduction_slope", non_negative=True
)
"""British Columbia reduction slope: 0 where the tax reduction clawback (BC428 line 78) is 0.00 and
the printed 3.56% of line 77 where it is at least one cent, from the `ca-bc/reduction_slope`
dataset, with no rounding: the reduction falls by this much for each further dollar of net income
above 25,020. Not printed on the form."""

BRITISH_COLUMBIA_REDUCTION_PHASE_OUT_RATE = AmountKind.declare(
    CATALOG, "british_columbia_reduction_phase_out_rate", non_negative=True
)
"""British Columbia reduction phase-out rate: the reduction gate (BC428 line 79 above zero) times
the reduction slope (line 78 above zero): 3.56% inside the range where the tax reduction falls with
income, 0 outside it, per further dollar of net income. Exact. Not printed on the form."""

MARGINAL_BRITISH_COLUMBIA_REDUCTION_RATE = AmountKind.declare(
    CATALOG, "marginal_british_columbia_reduction_rate", non_negative=True
)
"""British Columbia reduction rate on a further dollar of salary: the reduction phase-out rate times
the part of the dollar left in the net income (T1 line 23600), since line 76 follows the net
income. Exact. Not printed on the form."""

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

MARGINAL_BRITISH_COLUMBIA_CREDIT_RATE = AmountKind.declare(
    CATALOG, "marginal_british_columbia_credit_rate", non_negative=True
)
"""British Columbia non-refundable tax credit rate as a figure, BC428 line 55 "Rate 5.06%": the
`ca-bc/credit_rate` dataset's rate, read as a plain figure for the marginal rate. Not printed on
the form as a line of its own."""

MARGINAL_BRITISH_COLUMBIA_CONTRIBUTION_CREDIT_RATE = AmountKind.declare(
    CATALOG, "marginal_british_columbia_contribution_credit_rate", non_negative=True
)
"""British Columbia credit rate on the CPP base and EI of a further dollar of salary: the
credit-earning contribution rate times the British Columbia credit rate, the British Columbia tax
the contributions take off. An exact product, not printed on the form."""

MARGINAL_BRITISH_COLUMBIA_BRACKET_RATE = AmountKind.declare(
    CATALOG, "marginal_british_columbia_bracket_rate", non_negative=True
)
"""British Columbia bracket rate on a further dollar of salary: the bracket rate (BC428 line 5 or
line 12) times the part left in the taxable income. An exact product, not printed on the form."""

MARGINAL_BRITISH_COLUMBIA_RATE_AFTER_CREDITS = AmountKind.declare(
    CATALOG, "marginal_british_columbia_rate_after_credits", non_negative=True
)
"""British Columbia rate on a further dollar of salary after the CPP base and EI credits, before
the tax reduction. An exact difference, floored at zero, not printed on the form."""

MARGINAL_BRITISH_COLUMBIA_AGE_RATE = AmountKind.declare(
    CATALOG, "marginal_british_columbia_age_rate", non_negative=True
)
"""Age amount reduction rate, Worksheet BC428 "Line 58080 - Age amount" line 5 "Applicable rate
15%": the `ca-bc/age_rate` dataset as it is, the fall of the age amount per dollar of net income
over the threshold. A rate, with the cent rounding of the worksheet's line 6 box left off."""

MARGINAL_BRITISH_COLUMBIA_AGE_REDUCTION_RATE_OVER_THRESHOLD = AmountKind.declare(
    CATALOG, "marginal_british_columbia_age_reduction_rate_over_threshold", non_negative=True
)
"""The age amount reduction rate where the net income is over the age threshold, 0 at or under it.
An exact product, not printed on the form."""

MARGINAL_BRITISH_COLUMBIA_AGE_REDUCTION_RATE = AmountKind.declare(
    CATALOG, "marginal_british_columbia_age_reduction_rate", non_negative=True
)
"""Fall of the British Columbia age amount (BC428 line 17) on a further dollar of net income: the
reduction rate where net income is over the threshold and an age amount is still claimed, 0
otherwise. An exact product, not printed on the form."""

MARGINAL_BRITISH_COLUMBIA_AGE_PHASE_DOWN_NET_INCOME_RATE = AmountKind.declare(
    CATALOG, "marginal_british_columbia_age_phase_down_net_income_rate", non_negative=True
)
"""Fall of the British Columbia age amount on a further dollar of salary: its fall per dollar of net
income times the part of the dollar left in the net income. An exact product, not printed on the
form."""

MARGINAL_BRITISH_COLUMBIA_AGE_CREDIT_RATE = AmountKind.declare(
    CATALOG, "marginal_british_columbia_age_credit_rate", non_negative=True
)
"""British Columbia tax a further dollar of salary adds through the age amount: the fall of the age
amount times the British Columbia credit rate (BC428 line 55). An exact product, not printed on the
form."""

BRITISH_COLUMBIA_AGE_INCOME_OVER_THRESHOLD_RETURN = AmountKind.declare(
    CATALOG, "british_columbia_age_income_over_threshold_return", non_negative=True
)
"""Worksheet BC428 "Line 58080 - Age amount" line 4 "Line 2 minus line 3 (if negative, enter 0)":
BC428's export totalled into the return summary's own artifact, the net income over the age
threshold, the base of the age threshold gate."""

BRITISH_COLUMBIA_AGE_AMOUNT_CLAIMED_RETURN = AmountKind.declare(
    CATALOG, "british_columbia_age_amount_claimed_return", non_negative=True
)
"""The age amount the filer claims before the printed maximum check (BC428 line 17 before the check
against Worksheet BC428 line 1; 0 for a filer under 65 or with no birth year): BC428's export
totalled into the return summary's own artifact, the base of the age amount gate."""

BRITISH_COLUMBIA_AGE_THRESHOLD_GATE = AmountKind.declare(
    CATALOG, "british_columbia_age_threshold_gate", non_negative=True
)
"""British Columbia age threshold gate: 0 where the net income over the age threshold is 0.00 and 1
where it is at least one cent, from the `ca-bc/marginal_rate_gate` dataset: the age amount is
falling only over its threshold. A plain figure, not printed on the form."""

BRITISH_COLUMBIA_AGE_AMOUNT_GATE = AmountKind.declare(
    CATALOG, "british_columbia_age_amount_gate", non_negative=True
)
"""British Columbia age amount gate: 0 where the age amount claimed is 0.00 (a filer under 65, no
birth year, or an amount already reduced to nothing) and 1 where it is at least one cent, from the
`ca-bc/marginal_rate_gate` dataset. A plain figure, not printed on the form."""

BRITISH_COLUMBIA_BRACKET_RATE_WITH_REDUCTION = AmountKind.declare(
    CATALOG, "british_columbia_bracket_rate_with_reduction", non_negative=True
)
"""British Columbia rate on a further dollar of salary with the tax reduction and the age amount:
the rate after the credits plus the reduction phase-out rate (the reduction falls as net income
rises, which is more tax) plus the age amount credit rate (the age amount falls the same way).
Exact. Not printed on the form."""

BRITISH_COLUMBIA_MARGINAL_RATE = AmountKind.declare(
    CATALOG, "british_columbia_marginal_rate", non_negative=True
)
"""British Columbia marginal rate on the take-home basis: the rate with the credits and the tax
reduction where the British Columbia tax after the tax reduction (BC428 line 80) is above zero, and
0 where it is not. Not printed on the form."""

MARGINAL_TAX_RATE = AmountKind.declare(CATALOG, "marginal_tax_rate", non_negative=True)
"""Marginal tax rate on the take-home basis: the change in the T1 line 43500 income tax, the CPP
and the EI (T2204 line 16) per further dollar of salary, the sum of the federal marginal rate, the
British Columbia marginal rate and the contribution rate (British Columbia has no surtax or health
premium), on the return summary. Calculated from the forms' rates, not printed on the form."""
