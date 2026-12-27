"""The Saskatchewan artifact catalog: Saskatchewan's own kinds, named from the Saskatchewan forms.

Amounts are `Decimal`, non-negative unless the form prints no floor. Federal kinds come from
`tax_engine.jurisdictions.ca.catalog`; identifiers are stable.
"""

from __future__ import annotations

from tax_engine.domain.artifact import ArtifactCatalog
from tax_engine.domain.kinds import AmountKind, CountKind
from tax_engine.domain.registry import Namespace
from tax_engine.jurisdictions.ca_sk import NAMESPACE

CATALOG = ArtifactCatalog(Namespace(NAMESPACE))

SK428_TAXABLE_INCOME_LINE_1 = AmountKind.declare(
    CATALOG, "sk428_taxable_income_line_1", non_negative=True
)
"""Taxable income, Form SK428 Line 1 "Enter your taxable income from line 26000 of your return": the
T1 taxable income, read directly by lines 3 and 4."""

SK428_TAX_ON_TAXABLE_INCOME_LINE_8 = AmountKind.declare(
    CATALOG, "sk428_tax_on_taxable_income_line_8", non_negative=True
)
"""Saskatchewan tax on taxable income, SK428 line 8 "Line 6 plus line 7 Saskatchewan tax on taxable
income =": line 6 plus line 7, read by line 58 on the tax form."""

SK428_EI_PREMIUMS_LINE_24 = AmountKind.declare(
    CATALOG, "sk428_ei_premiums_line_24", non_negative=True
)
"""EI premiums credit amount, SK428 line 24 (line 58300) "Amount from line 31200 of your return": a
copy of T2204 line 16, the EI premiums credit amount."""

SK428_PENSION_INCOME_AMOUNT = AmountKind.declare(
    CATALOG, "sk428_pension_income_amount", non_negative=True
)
"""Pension income amount, SK428 line 33 "Line 33 and line 58360: Pension income amount (maximum
$1,000)": the amount the filer claims, a caller input that is read as 0 when it is left out;
the line 33 step checks it against the printed maximum."""

SK428_MEDICAL_EXPENSES_LINE_43 = AmountKind.declare(
    CATALOG, "sk428_medical_expenses_line_43", non_negative=True
)
"""Medical expenses, SK428 line 43 (line 58689) "Amount from line 33099 of your return": a
record total of the T1's export (`ca/medical_expenses_line_33099`), 0 for a salary-only caller."""

SK428_NET_INCOME_LINE_44 = AmountKind.declare(
    CATALOG, "sk428_net_income_line_44", non_negative=True
)
"""Net income, SK428 line 44 "Amount from line 23600 of your return": the T1 net income, read from
the T1 taxable income form."""

SK428_MEDICAL_EXPENSES_RATE_AMOUNT_LINE_46 = AmountKind.declare(
    CATALOG, "sk428_medical_expenses_rate_amount_line_46", non_negative=True
)
"""Medical expenses threshold, SK428 line 46 "Line 44 multiplied by the percentage from line 45 =":
line 44 times the 3% of line 45."""

SK428_MEDICAL_EXPENSES_LIMITED_AMOUNT_LINE_47 = AmountKind.declare(
    CATALOG, "sk428_medical_expenses_limited_amount_line_47", non_negative=True
)
"""Medical expenses threshold, limited, SK428 line 47 "Enter whichever is less: $2,681 or the amount
on line 46.": the lesser of the printed ceiling and line 46."""

SK428_MEDICAL_EXPENSES_OVER_LIMIT_LINE_48 = AmountKind.declare(
    CATALOG, "sk428_medical_expenses_over_limit_line_48", non_negative=True
)
"""Medical expenses over the limit, SK428 line 48 "Line 43 minus line 47 (if negative, enter "0")
=": line 43 minus line 47, never below 0; a blank line 43 is read as 0."""

SK428_OTHER_DEPENDANTS_MEDICAL_EXPENSES_LINE_49 = AmountKind.declare(
    CATALOG, "sk428_other_dependants_medical_expenses_line_49", non_negative=True
)
"""Allowable amount of medical expenses for other dependants, SK428 line 49 (line 58729) "from line
33199 of your return": a record total of the T1's export
(`ca/other_dependants_medical_expenses_line_33199`), 0 for a salary-only caller."""

SK428_MEDICAL_EXPENSES_LINE_50 = AmountKind.declare(
    CATALOG, "sk428_medical_expenses_line_50", non_negative=True
)
"""Medical expenses, SK428 line 50 (line 58769) "Line 48 plus line 49 =": line 48 plus line 49 (a
blank line 49 is read as 0)."""

SK428_DONATIONS_AMOUNT_LINE_54 = AmountKind.declare(
    CATALOG, "sk428_donations_amount_line_54", non_negative=True
)
"""Donations amount, SK428 line 54 box A "Amount from line 13 of your federal Schedule 9": the
amount, a record total of Schedule 9's export
(`ca/schedule_9.donations_and_gifts_line_13`), 0 for a salary-only caller."""

SK428_DONATIONS_CREDIT_AT_RATE_LINE_54 = AmountKind.declare(
    CATALOG, "sk428_donations_credit_at_rate_line_54", non_negative=True
)
"""Donations credit at 10.5%, SK428 line 54 box B "Amount from line 13 of your federal Schedule 9
multiplied by 10.5% =": the Schedule 9 amount times 10.5%; a blank amount is read as 0."""

SK428_DONATIONS_AMOUNT_LINE_55 = AmountKind.declare(
    CATALOG, "sk428_donations_amount_line_55", non_negative=True
)
"""Donations amount, SK428 line 55 box A "Amount from line 14 of your federal Schedule 9": the
amount, a record total of Schedule 9's export
(`ca/schedule_9.donations_and_gifts_line_14`), 0 for a salary-only caller."""

SK428_DONATIONS_CREDIT_AT_RATE_LINE_55 = AmountKind.declare(
    CATALOG, "sk428_donations_credit_at_rate_line_55", non_negative=True
)
"""Donations credit at 14.5%, SK428 line 55 box B "Amount from line 14 of your federal Schedule 9
multiplied by 14.5% =": the Schedule 9 amount times 14.5%; a blank amount is read as 0."""

SK428_DONATIONS_CREDIT_LINE_56 = AmountKind.declare(
    CATALOG, "sk428_donations_credit_line_56", non_negative=True
)
"""Donations and gifts credit, SK428 line 56 (58969) "Line 56 and 58969: Line 54 plus line 55 =":
line 54 plus line 55; line 57 reads it."""

SK428_NON_REFUNDABLE_CREDITS_LINE_57 = AmountKind.declare(
    CATALOG, "sk428_non_refundable_credits_line_57", non_negative=True
)
"""Saskatchewan non-refundable tax credits, SK428 line 57 "Line 57 and line 61500: Line 53 plus line
56 Enter this amount on line 63. Saskatchewan non-refundable tax credits =": line 53 plus line 56,
read by line 63 on the tax form."""

SK428_PROVINCIAL_FOREIGN_TAX_CREDIT_LINE_70 = AmountKind.declare(
    CATALOG, "sk428_provincial_foreign_tax_credit_line_70", non_negative=True
)
"""Provincial foreign tax credit, SK428 line 70 "Line 70: Provincial foreign tax credit (complete
Form T2036)": the credit from Form T2036, an optional input that a salary-only caller leaves out."""

SK428_GRADUATE_TUITION_CREDIT_LINE_81 = AmountKind.declare(
    CATALOG, "sk428_graduate_tuition_credit_line_81", non_negative=True
)
"""Saskatchewan graduate tuition tax credit, SK428 line 81 (line 63640) "Line 81 and line 63640:
Saskatchewan graduate tuition tax credit (complete Form RC360)": the credit from Form RC360, an
optional input that a salary-only caller leaves out."""

SK428_SASKATCHEWAN_TAX_LINE_82 = AmountKind.declare(
    CATALOG, "sk428_saskatchewan_tax_line_82", non_negative=True
)
"""Saskatchewan tax, SK428 line 82 "Enter this amount on line 42800 of your return.": the
Saskatchewan tax, entered on T1 line 42800."""

BASIC_PERSONAL_AMOUNT = AmountKind.declare(CATALOG, "basic_personal_amount", non_negative=True)
"""Basic personal amount, SK428 line 9 and line 58040 "Basic personal amount Claim $19,491": the
amount claimed, one of the credit amounts that the Saskatchewan non-refundable credits total is
built from."""

SK428_CPP_CONTRIBUTIONS_LINE_22 = AmountKind.declare(
    CATALOG, "sk428_cpp_contributions_line_22", non_negative=True
)
"""CPP or QPP contributions, SK428 line 22 and line 58240 "Amount from line 30800 of your return": a
copy of Schedule 8 line 25, the CPP base contributions on the return."""

SK428_FARM_CAPITAL_GAINS_CREDIT_LINE_59 = AmountKind.declare(
    CATALOG, "sk428_farm_capital_gains_credit_line_59", non_negative=True
)
"""Saskatchewan farm and small business capital gains tax credit, SK428 line 59 (line 61499) "Line
59 and line 61499: Saskatchewan farm and small business capital gains tax credit (complete Form
T1237)": a caller input, read as blank when left out; line 60 reads it."""

SK428_TAX_ON_SPLIT_INCOME_LINE_61 = AmountKind.declare(CATALOG, "sk428_tax_on_split_income_line_61")
"""Saskatchewan tax on split income, SK428 line 61 (line 61510) "Line 61 and line 61510:
Saskatchewan tax on split income (complete Form T1206)": a caller input, read as blank when left
out."""

SK428_DIVIDEND_TAX_CREDIT_LINE_64 = AmountKind.declare(
    CATALOG, "sk428_dividend_tax_credit_line_64", non_negative=True
)
"""Saskatchewan dividend tax credit, SK428 line 64 (line 61520) "Line 64 and line 61520:
Saskatchewan dividend tax credit (use Worksheet SK428)": computed from Worksheet SK428 (5008-D), the
sum of its line 1 and line 2 over the T1 lines 12000 and 12010. A caller who gives neither line has
a credit of 0.00."""

SK428_DIVIDEND_TAX_CREDIT_WORKSHEET_LINE_A = AmountKind.declare(
    CATALOG, "sk428_dividend_tax_credit_worksheet_line_a", non_negative=True
)
"""Saskatchewan dividend tax credit worksheet, SK428 line 64 (Worksheet SK428, 5008-D), Line A
"Amount from line 12000 of your return": the T1 line 12000 total."""

SK428_DIVIDEND_TAX_CREDIT_WORKSHEET_LINE_B = AmountKind.declare(
    CATALOG, "sk428_dividend_tax_credit_worksheet_line_b", non_negative=True
)
"""Saskatchewan dividend tax credit worksheet, SK428 line 64 (Worksheet SK428, 5008-D), Line B
"Amount from line 12010 of your return": the T1 line 12010 total."""

SK428_DIVIDEND_TAX_CREDIT_WORKSHEET_LINE_1 = AmountKind.declare(
    CATALOG, "sk428_dividend_tax_credit_worksheet_line_1", non_negative=True
)
"""Saskatchewan dividend tax credit worksheet, SK428 line 64 (Worksheet SK428, 5008-D), Line 1
"Amount from line 12010 of your return Line B multiplied by 2.519% =": line B at the first printed
rate, rounded half-up to the cent."""

SK428_DIVIDEND_TAX_CREDIT_WORKSHEET_LINE_C = AmountKind.declare(
    CATALOG, "sk428_dividend_tax_credit_worksheet_line_c", non_negative=True
)
"""Saskatchewan dividend tax credit worksheet, SK428 line 64 (Worksheet SK428, 5008-D), Line C
"Amount A minus amount B": line A less line B."""

SK428_DIVIDEND_TAX_CREDIT_WORKSHEET_LINE_2 = AmountKind.declare(
    CATALOG, "sk428_dividend_tax_credit_worksheet_line_2", non_negative=True
)
"""Saskatchewan dividend tax credit worksheet, SK428 line 64 (Worksheet SK428, 5008-D), Line 2
"Amount A minus amount B Line C = multiplied by 11% =": line C at the second printed rate, rounded
half-up to the cent."""

SK428_MINIMUM_TAX_CARRYOVER_AMOUNT_LINE_65 = AmountKind.declare(
    CATALOG, "sk428_minimum_tax_carryover_amount_line_65", non_negative=True
)
"""Saskatchewan minimum tax carryover amount, SK428 line 65 (line 61540) "Amount from line 40427
of your return": the amount from line 40427 of the T1 return, box A of the line, a record total of
the T1's export (`ca/minimum_tax_carryover_line_40427`), 0 for a salary-only caller."""

SK428_MINIMUM_TAX_CARRYOVER_LINE_65 = AmountKind.declare(
    CATALOG, "sk428_minimum_tax_carryover_line_65", non_negative=True
)
"""Saskatchewan minimum tax carryover, SK428 line 65 "Amount from line 40427 of your return
multiplied by 50% =": calculated, box B of the line, the amount from line 40427 multiplied by
50%."""

SK428_MINIMUM_TAX_T691_AMOUNT_LINE_68 = AmountKind.declare(
    CATALOG, "sk428_minimum_tax_t691_amount_line_68"
)
"""Saskatchewan additional tax for minimum tax purposes, SK428 line 68 "Line 68: Form T691: Line 1
minus Line 2 of Part 7 multiplied by 50%": the amount from Form T691, box A of the line, a record
total of the T691's export (`ca/t691_line_1_minus_line_2_of_part_7`), 0 for a salary-only
caller. The 50% multiply is a separate step."""

SK428_POLITICAL_CONTRIBUTIONS_CREDIT_LINE_73 = AmountKind.declare(
    CATALOG, "sk428_political_contributions_credit_line_73", non_negative=True
)
"""Saskatchewan political contribution tax credit, SK428 line 73 "Line 73: Saskatchewan political
contribution tax credit (use Worksheet SK428) (maximum $650)": the credit from the worksheet, an
optional input that a salary-only caller leaves out; the line 73 step checks it against the printed
maximum."""

SK428_VENTURE_CAPITAL_CREDIT_SASKATCHEWAN_LINE_75 = AmountKind.declare(
    CATALOG, "sk428_venture_capital_credit_saskatchewan_line_75", non_negative=True
)
"""Venture capital tax credit, Saskatchewan corporations, SK428 line 75 "For investments in venture
capital corporations registered in Saskatchewan: Enter your tax credit from T2C Slip (Sask.).
(maximum $875)": the amount as the filer gives it, an optional input; a blank input is read as
blank."""

SK428_VENTURE_CAPITAL_CREDIT_FEDERAL_LINE_76 = AmountKind.declare(
    CATALOG, "sk428_venture_capital_credit_federal_line_76", non_negative=True
)
"""Venture capital tax credit, federally registered corporations, SK428 line 76 "For investments in
venture capital corporations registered federally: Enter your tax credit from T2C Slip (Sask.).
(maximum $875)": the amount as the filer gives it, an optional input; a blank input is read as
blank."""

SK428_LABOUR_SPONSORED_CREDIT_LINE_77 = AmountKind.declare(
    CATALOG, "sk428_labour_sponsored_credit_line_77", non_negative=True
)
"""Labour-sponsored venture capital tax credit before the maximum check, SK428 line 77 (line 63557)
"Line 77 and line 63557: Line 75 plus line 76 (maximum $875)": line 75 plus line 76 (a blank line is
read as 0); the line 77 step checks it against the printed maximum."""

SK428_MINERAL_EXPLORATION_CREDIT_LINE_79 = AmountKind.declare(
    CATALOG, "sk428_mineral_exploration_credit_line_79", non_negative=True
)
"""Saskatchewan mineral exploration tax credit, SK428 line 79 "Line 79: Saskatchewan mineral
exploration tax credit (complete Form T1279)": a caller input, read as blank when left out."""

SPOUSE_AMOUNT_BASE = AmountKind.declare(CATALOG, "spouse_amount_base", non_negative=True)
"""Base amount, SK428 line 11 "Base amount 21,440.00": the printed figure the partner's net income
is taken off, claimed whole (`parameters/spouse_amount_base`)."""

SPOUSE_AMOUNT_MAXIMUM = AmountKind.declare(CATALOG, "spouse_amount_maximum", non_negative=True)
"""The printed maximum of line 13, SK428 line 13 "(maximum $19,491)"
(`parameters/spouse_amount_maximum`): claimed whole so the line can read it."""

SK428_SPOUSE_NET_INCOME_LINE_12 = AmountKind.declare(
    CATALOG, "sk428_spouse_net_income_line_12", non_negative=False
)
"""Spouse's or common-law partner's net income, SK428 line 12 "Your spouse's or common-law
partner's net income from line 23600 of their return": a copy of Schedule 5 line 4, the one input
for that figure. Signed because the form prints no floor; blank where no figure is given."""

SK428_SPOUSE_NET_INCOME_LINE_12_NOT_BELOW_ZERO = AmountKind.declare(
    CATALOG, "sk428_spouse_net_income_line_12_not_below_zero", non_negative=True
)
"""Net income of the spouse or common-law partner as line 23600 of their return prints it ("if
negative, enter 0"): `sk428_spouse_net_income_line_12` with a negative figure taken as 0; blank
where no figure is given, which is no claim. Not a line of the form."""

SK428_SPOUSE_AMOUNT_BEFORE_MAXIMUM_LINE_13 = AmountKind.declare(
    CATALOG, "sk428_spouse_amount_before_maximum_line_13", non_negative=True
)
"""SK428 line 13 "Line 11 minus line 12 (if negative, enter "0")" before the printed maximum:
line 11 less line 12, not below zero; blank where line 12 is blank."""

SK428_SPOUSE_AMOUNT_LINE_13 = AmountKind.declare(
    CATALOG, "sk428_spouse_amount_line_13", non_negative=True
)
"""Spouse or common-law partner amount, SK428 line 13 (line 58120) "Line 11 minus line 12 (if
negative, enter "0") (maximum $19,491)": the lesser of that difference and the printed maximum;
blank where no partner net income is given, which is no claim. A part of line 20."""

ELIGIBLE_DEPENDANT_AMOUNT_BASE = AmountKind.declare(
    CATALOG, "eligible_dependant_amount_base", non_negative=True
)
"""Base amount, SK428 line 14 "Base amount 21,440.00": the printed figure the dependant's net income
is taken off, claimed whole (`parameters/eligible_dependant_amount_base`)."""

ELIGIBLE_DEPENDANT_AMOUNT_MAXIMUM = AmountKind.declare(
    CATALOG, "eligible_dependant_amount_maximum", non_negative=True
)
"""The printed maximum of line 16, SK428 line 16 "(maximum $19,491)"
(`parameters/eligible_dependant_amount_maximum`): claimed whole so the line can read it."""

SK428_ELIGIBLE_DEPENDANT_NET_INCOME_LINE_15 = AmountKind.declare(
    CATALOG, "sk428_eligible_dependant_net_income_line_15", non_negative=False
)
"""Eligible dependant's net income, SK428 line 15 "Your eligible dependant's net income from line
23600 of their return": a copy of Schedule 5 line 30400 line 4, the one input for that figure.
Signed because the form prints no floor; blank where no figure is given."""

SK428_ELIGIBLE_DEPENDANT_NET_INCOME_LINE_15_NOT_BELOW_ZERO = AmountKind.declare(
    CATALOG, "sk428_eligible_dependant_net_income_line_15_not_below_zero", non_negative=True
)
"""Net income of the eligible dependant as line 23600 of their return prints it ("if negative, enter
0"): `sk428_eligible_dependant_net_income_line_15` with a negative figure taken as 0; blank where
no figure is given, which is no claim. Not a line of the form."""

SK428_ELIGIBLE_DEPENDANT_AMOUNT_BEFORE_MAXIMUM_LINE_16 = AmountKind.declare(
    CATALOG, "sk428_eligible_dependant_amount_before_maximum_line_16", non_negative=True
)
"""SK428 line 16 "Line 14 minus line 15 (if negative, enter "0")" before the printed maximum:
line 14 less line 15, not below zero; blank where line 15 is blank."""

SK428_ELIGIBLE_DEPENDANT_AMOUNT_LINE_16 = AmountKind.declare(
    CATALOG, "sk428_eligible_dependant_amount_line_16", non_negative=True
)
"""Amount for an eligible dependant, SK428 line 16 (line 58160) "Line 14 minus line 15 (if
negative, enter "0") (maximum $19,491)": the lesser of that difference and the printed maximum;
blank where no dependant net income is given, which is no claim. A part of line 20."""

SK428_LINE_16_SPOUSE_OR_COMMON_LAW_PARTNER = CountKind.declare(
    CATALOG, "sk428_line_16_spouse_or_common_law_partner", non_negative=True
)
"""Spouse or common-law partner on December 31, read from the T1's checked answer
(`ca/spouse_or_common_law_partner_on_december_31_checked`) for the rules of Schedule 5 line 30400
that SK428 line 16 follows: 1 or 0."""

SK428_LINE_16_PARTNER_LIVED_WITH_SUPPORTED_OR_SUPPORTED_BY = CountKind.declare(
    CATALOG, "sk428_line_16_partner_lived_with_supported_or_supported_by", non_negative=True
)
"""Living with, supporting or being supported by a partner, read from Schedule 5's answer
(`ca/partner_lived_with_supported_or_supported_by`) for SK428 line 16; blank when not given."""

SK428_LINE_16_PARTNER_LIVED_WITH_SUPPORTED_OR_SUPPORTED_BY_CHECKED = CountKind.declare(
    CATALOG,
    "sk428_line_16_partner_lived_with_supported_or_supported_by_checked",
    non_negative=True,
)
"""The answer of `ca-sk/sk428_line_16_partner_lived_with_supported_or_supported_by` after the check
that it is 0 or 1 (`ca/yes_or_no_count`), a blank read as 1, as Schedule 5 reads it."""

SK428_ELIGIBLE_DEPENDANT_CLAIM_ALLOWED = CountKind.declare(
    CATALOG, "sk428_eligible_dependant_claim_allowed", non_negative=True
)
"""Whether SK428 line 16 may be claimed beside line 13, as federal Schedule 5 line 30400 does for
line 30300, and its first condition on a partner lived with: 0 when an amount is claimed on both
lines, or when there was a partner, lived with, supported or supported by, and an amount is claimed
on line 16, else 1, a starting count (see
`ca-sk/sk428_eligible_dependant_claim_allowed_checked`)."""

SK428_ELIGIBLE_DEPENDANT_CLAIM_ALLOWED_CHECKED = CountKind.declare(
    CATALOG, "sk428_eligible_dependant_claim_allowed_checked", non_negative=True
)
"""The count of `ca-sk/sk428_eligible_dependant_claim_allowed` when it is 1, the only value
produced; a count of 0 is an input error, not capped, so lines 13 and 16 are never credited
together."""

SK428_ELIGIBLE_DEPENDANT_AMOUNT_ALLOWED = AmountKind.declare(
    CATALOG, "sk428_eligible_dependant_amount_allowed", non_negative=True
)
"""Line 16 once the claim is checked: line 16 times the checked count of 1, blank where line 16 is
blank. A figure no form prints, which line 20 adds."""

SK428_CREDITS_SUBTOTAL_LINE_20 = AmountKind.declare(
    CATALOG, "sk428_credits_subtotal_line_20", non_negative=True
)
"""Saskatchewan credits subtotal, SK428 line 20 "Line 20: Add lines 9, 10, 13, and 16 to 19. =": the
sum of the personal amounts claimed: the basic personal amount, the age amount, the spouse or
common-law partner amount and the amount for an eligible dependant (each blank, read as 0, where
no partner or dependant net income is given) and the senior supplementary amount."""

SK428_AGE_65_OR_OLDER = CountKind.declare(CATALOG, "sk428_age_65_or_older", non_negative=True)
"""Aged 65 or older at the end of the year, read from the T1's `ca/age_65_or_older` (worked out
once there from the year of birth) for SK428 line 10 and line 19: 1 or 0, blank when the year is
blank."""

WORKSHEET_SK428_AGE_AMOUNT_MAXIMUM_LINE_1 = AmountKind.declare(
    CATALOG, "worksheet_sk428_age_amount_maximum_line_1", non_negative=True
)
"""Worksheet SK428 age amount line 1 "Maximum amount 5,785.00"."""

WORKSHEET_SK428_AGE_AMOUNT_NET_INCOME_LINE_2 = AmountKind.declare(
    CATALOG, "worksheet_sk428_age_amount_net_income_line_2", non_negative=True
)
"""Worksheet SK428 age amount line 2 "Amount from line 23600 of your return"."""

WORKSHEET_SK428_AGE_AMOUNT_INCOME_THRESHOLD_LINE_3 = AmountKind.declare(
    CATALOG, "worksheet_sk428_age_amount_income_threshold_line_3", non_negative=True
)
"""Worksheet SK428 age amount line 3 "Income threshold 43,066.00"."""

WORKSHEET_SK428_AGE_AMOUNT_LINE_4 = AmountKind.declare(
    CATALOG, "worksheet_sk428_age_amount_line_4", non_negative=True
)
"""Worksheet SK428 age amount line 4 "Line 2 minus line 3 (if negative, enter \"0\")"."""

WORKSHEET_SK428_AGE_AMOUNT_LINE_6 = AmountKind.declare(
    CATALOG, "worksheet_sk428_age_amount_line_6", non_negative=True
)
"""Worksheet SK428 age amount line 6 "Line 4 multiplied by the percentage from line 5"."""

WORKSHEET_SK428_AGE_AMOUNT_LINE_7 = AmountKind.declare(
    CATALOG, "worksheet_sk428_age_amount_line_7", non_negative=True
)
"""Worksheet SK428 age amount line 7 "Line 1 minus line 6 (if negative, enter \"0\")": the amount
for SK428 line 10 when the filer was born in 1960 or earlier."""

SK428_AGE_AMOUNT_CLAIMED_LINE_10 = AmountKind.declare(
    CATALOG, "sk428_age_amount_claimed_line_10", non_negative=True
)
"""SK428 line 10: worksheet line 7 when born in 1960 or earlier, 0.00 otherwise, before the check
against the printed maximum."""

SK428_AGE_AMOUNT_LINE_10 = AmountKind.declare(
    CATALOG, "sk428_age_amount_line_10", non_negative=True
)
"""SK428 line 10 "Age amount (if you were born in 1960 or earlier) (use Worksheet SK428)
(maximum $5,785)": worksheet line 7 when born in 1960 or earlier, 0.00 otherwise."""

SK428_DEPENDENT_CHILDREN_NUMBER_LINE_18 = CountKind.declare(
    CATALOG, "sk428_dependent_children_number_line_18", non_negative=True
)
"""Number of children, SK428 line 18 box A "Number of children Line 58209": the number as the filer
gives it, an optional input; left out, it is 0."""

SK428_DEPENDENT_CHILDREN_AMOUNT_PER_CHILD_LINE_18 = AmountKind.declare(
    CATALOG, "dependent_children_amount_line_18", non_negative=True
)
"""Amount for each dependent child, SK428 line 18 "multiplied by $7,704 =": the printed $7,704, from
the `ca-sk/dependent_children_amount_line_18` dataset. Not a line of the form."""

SK428_DEPENDENT_CHILDREN_AMOUNT_LINE_18 = AmountKind.declare(
    CATALOG, "sk428_dependent_children_amount_line_18", non_negative=True
)
"""SK428 line 18 box B "Amount for dependent children born in 2007 or later Number of children
Line 58209 multiplied by $7,704 =": the number in box A times $7,704, rounded to the cent; line 20
adds it."""

SK428_SENIOR_SUPPLEMENTARY_CLAIM = AmountKind.declare(
    CATALOG, "sk428_senior_supplementary_claim", non_negative=True
)
"""Senior supplementary amount claim, SK428 line 19 "Claim $2,028": the printed figure, from the
`ca-sk/senior_supplementary_amount` dataset. Not a line of the form."""

SK428_SENIOR_SUPPLEMENTARY_AMOUNT_LINE_19 = AmountKind.declare(
    CATALOG, "sk428_senior_supplementary_amount_line_19", non_negative=True
)
"""SK428 line 19 "Senior supplementary amount (if you were born in 1960 or earlier) Claim $2,028":
$2,028.00 when born in 1960 or earlier, 0.00 otherwise."""

SK428_CPP_EI_AND_OTHER_LINE_31 = AmountKind.declare(
    CATALOG, "sk428_cpp_ei_and_other_line_31", non_negative=True
)
"""CPP or QPP, EI and other credit amounts, SK428 line 31 "Line 31: Add lines 22 to 30.": the sum of
the CPP or QPP contributions on line 22 and the EI premiums on line 24, the other lines being blank
optional lines."""

SK428_MINIMUM_TAX_ADDITIONAL_LINE_68 = AmountKind.declare(
    CATALOG, "sk428_minimum_tax_additional_line_68"
)
"""Saskatchewan additional tax for minimum tax purposes, SK428 line 68 "Line 68: Form T691: Line 1
minus Line 2 of Part 7 multiplied by 50% =": 50% of the Form T691 amount."""

SK428_BRACKET_LOWER_BOUND_LINE_3 = AmountKind.declare(
    CATALOG, "sk428_bracket_lower_bound_line_3", non_negative=True
)
"""Lower bound of the column, Form SK428 line 3 "Column 1: Line 1 is $53,463 or less / Line 3: 0.00"
(53,463.00; 152,750.00): the printed lower bound of the column of lines 2 to 8 that line 1 falls
in."""

SK428_CREDITS_SUBTOTAL_LINE_32 = AmountKind.declare(
    CATALOG, "sk428_credits_subtotal_line_32", non_negative=True
)
"""Saskatchewan credit amounts subtotal, SK428 line 32 "Line 32: Line 21 plus line 31 =": line 21,
a copy of line 20, plus line 31, read by line 35."""

SK428_BRACKET_RATE_LINE_5 = AmountKind.declare(
    CATALOG, "sk428_bracket_rate_line_5", non_negative=True
)
"""Rate of the column, Form SK428 line 5 "Column 1: Line 1 is $53,463 or less / Line 5: Rate 10.5%"
(12.5%; 14.5%): the printed rate of the column of lines 2 to 8 that line 1 falls in."""

SK428_TAXABLE_INCOME_OVER_LOWER_BOUND_LINE_4 = AmountKind.declare(
    CATALOG, "sk428_taxable_income_over_lower_bound_line_4", non_negative=True
)
"""Taxable income over the lower bound, SK428 line 4 "Line 4: Line 2 minus line 3 (cannot be
negative) =": line 1 minus line 3, not below zero."""

SK428_BRACKET_TAX_AT_START_LINE_7 = AmountKind.declare(
    CATALOG, "sk428_bracket_tax_at_start_line_7", non_negative=True
)
"""Tax at the start of the column of lines 2 to 8 (the engine's description; the form prints no
title for line 7), Form SK428 line 7 "Column 1: Line 1 is $53,463 or less / Line 7: 0.00" (5,613.62;
18,024.49): the figure printed on line 7 of the column that line 1 falls in."""

SK428_CREDITS_SUBTOTAL_LINE_35 = AmountKind.declare(
    CATALOG, "sk428_credits_subtotal_line_35", non_negative=True
)
"""Saskatchewan credits subtotal, SK428 line 35 "Line 35: Add lines 32 to 34. =": line 32 plus
the pension income amount on line 33 after the line 33 step has checked it, line 34 (the caregiver
amount) not being built."""

SK428_TAX_ON_EXCESS_LINE_6 = AmountKind.declare(
    CATALOG, "sk428_tax_on_excess_line_6", non_negative=True
)
"""Tax on the excess, SK428 line 6 "Line 6: Line 4 multiplied by the percentage from line 5 =":
line 4 times the rate of line 5, rounded to the cent."""

SK428_CREDITS_SUBTOTAL_LINE_38 = AmountKind.declare(
    CATALOG, "sk428_credits_subtotal_line_38", non_negative=True
)
"""Saskatchewan credits subtotal, SK428 line 38 "Line 38: Add lines 35 to 37. =": line 35, lines 36
and 37 (the disability amounts) not being built."""

SK428_AMOUNTS_TRANSFERRED_FROM_SPOUSE_LINE_41 = AmountKind.declare(
    CATALOG, "sk428_amounts_transferred_from_spouse_line_41", non_negative=True
)
"""Amounts transferred from your spouse or common-law partner, SK428 line 41 and line 58640 "Line 41
and line 58640: Amounts transferred from your spouse or common-law partner (attach Schedule
SK(S2))": a record total of Schedule SK(S2) line 13, 0 when no spouse figures are given."""

SK428_S2_PARTNER_AGE_65_OR_OLDER = CountKind.declare(
    CATALOG, "sk428_s2_partner_age_65_or_older", non_negative=True
)
"""The spouse or common-law partner aged 65 or older at the end of the year, read from the T1's
`ca/partner_age_65_or_older` (worked out once there from their year of birth) for Schedule SK(S2)
line 2, "Age amount (if your spouse or common-law partner was born in 1960 or earlier)": 1 or 0,
blank when their year is blank."""

SK428_S2_DEPENDENT_CHILDREN_AMOUNT_LINE_1 = AmountKind.declare(
    CATALOG, "sk428_s2_dependent_children_amount_line_1", non_negative=True
)
"""Schedule SK(S2) line 1 and line 59010 "Enter the amount from line 58210 of their Form SK428": the
spouse's amount for dependent children born in 2007 or later as entered, an input read as 0 when
left out."""

SK428_S2_AGE_AMOUNT_LINE_2_INPUT = AmountKind.declare(
    CATALOG, "sk428_s2_age_amount_line_2_input", non_negative=True
)
"""Schedule SK(S2) line 2 and line 59020 "Enter the amount from line 58080 of their Form SK428": the
spouse's age amount as entered, an input read as 0 when left out; line 2 counts it only when they
were born in 1960 or earlier."""

SK428_S2_AGE_AMOUNT_LINE_2 = AmountKind.declare(
    CATALOG, "sk428_s2_age_amount_line_2", non_negative=True
)
"""Schedule SK(S2) line 2 and line 59020 "Age amount (if your spouse or common-law partner was born
in 1960 or earlier): Enter the amount from line 58080 of their Form SK428": the entered amount when
their year of birth shows 65 or older, 0 otherwise."""

SK428_S2_SENIOR_SUPPLEMENTARY_AMOUNT_LINE_3 = AmountKind.declare(
    CATALOG, "sk428_s2_senior_supplementary_amount_line_3", non_negative=True
)
"""Schedule SK(S2) line 3 and line 59030 "Senior supplementary amount: Enter the amount from line
58220 of their Form SK428": the spouse's senior supplementary amount, an input read as 0 when left
out."""

SK428_S2_PENSION_INCOME_AMOUNT_LINE_4 = AmountKind.declare(
    CATALOG, "sk428_s2_pension_income_amount_line_4", non_negative=True
)
"""Schedule SK(S2) line 4 and line 59050 "Enter the amount from line 58360 of their Form SK428.
(maximum $1,000)": the spouse's pension income amount as entered, an input read as 0 when left out;
the line 4 step checks it against the printed maximum."""

SK428_S2_PENSION_INCOME_AMOUNT_MAXIMUM_LINE_4 = AmountKind.declare(
    CATALOG, "sk428_s2_pension_income_amount_maximum_line_4", non_negative=True
)
"""Schedule SK(S2) line 4 "(maximum $1,000)": the printed maximum, from the
`ca-sk/s2_pension_income_amount_maximum` dataset; the bound line 4 cannot pass."""

SK428_S2_PENSION_INCOME_AMOUNT_CHECKED_LINE_4 = AmountKind.declare(
    CATALOG, "sk428_s2_pension_income_amount_checked_line_4", non_negative=True
)
"""Schedule SK(S2) line 4 and line 59050 "Enter the amount from line 58360 of their Form SK428.
(maximum $1,000)": the entered amount, passed on unchanged when it is at most the printed maximum, 0
when left out; above the maximum it is refused, not capped."""

SK428_S2_DISABILITY_AMOUNT_LINE_5 = AmountKind.declare(
    CATALOG, "sk428_s2_disability_amount_line_5", non_negative=True
)
"""Schedule SK(S2) line 5 and line 59070 "Enter the amount from line 58440 of their Form SK428": the
spouse's disability amount, an input read as 0 when left out."""

SK428_S2_TRANSFERABLE_AMOUNTS_LINE_6 = AmountKind.declare(
    CATALOG, "sk428_s2_transferable_amounts_line_6", non_negative=True
)
"""Schedule SK(S2) line 6 "Add lines 1 to 5.": the spouse's amount for dependent children, age
amount, senior supplementary amount, pension income amount (after its maximum check) and disability
amount."""

SK428_S2_TRANSFERABLE_AMOUNTS_CHECKED_LINE_6 = AmountKind.declare(
    CATALOG, "sk428_s2_transferable_amounts_checked_line_6", non_negative=True
)
"""Schedule SK(S2) line 6, passed on unchanged once their line 26000 or their Form SK428 line 8 is
given: line 6 above 0 with both left out is refused. Not a line of the form."""

SK428_S2_SPOUSE_TAXABLE_INCOME_LINE_7_INPUT = AmountKind.declare(
    CATALOG, "sk428_s2_spouse_taxable_income_line_7_input", non_negative=True
)
"""Schedule SK(S2) line 7 "Enter the amount from line 26000 of their return on line 7 if it is
$53,463 or less": their taxable income, an input read as blank when left out."""

SK428_S2_SPOUSE_TAX_LINE_7_INPUT = AmountKind.declare(
    CATALOG, "sk428_s2_spouse_tax_line_7_input", non_negative=True
)
"""Schedule SK(S2) line 7 "Amount from line 8 of their Form SK428 divided by 10.5%": their line 8,
an input read as blank when left out."""

SK428_S2_SPOUSE_INCOME_LINE_7 = AmountKind.declare(
    CATALOG, "sk428_s2_spouse_income_line_7", non_negative=True
)
"""Schedule SK(S2) line 7 "Enter the amount from line 26000 of their return on line 7 if it is
$53,463 or less. If it is more than $53,463, enter the result of the following calculation: Amount
from line 8 of their Form SK428 divided by 10.5%": their taxable income up to the threshold, above
it their line 8 divided by the rate."""

SK428_S2_LINE_8_INPUT = AmountKind.declare(CATALOG, "sk428_s2_line_8_input", non_negative=True)
"""Schedule SK(S2) line 8 "Amount from line 58040 of their Form SK428": an input read as blank when
left out."""

SK428_S2_LINE_9_INPUT = AmountKind.declare(CATALOG, "sk428_s2_line_9_input", non_negative=True)
"""Schedule SK(S2) line 9 "Amount from line 31 of their Form SK428": an input read as blank when
left out."""

SK428_S2_LINE_10_INPUT = AmountKind.declare(CATALOG, "sk428_s2_line_10_input", non_negative=True)
"""Schedule SK(S2) line 10 "Amount from line 58560 of their Form SK428": an input read as blank
when left out."""

SK428_S2_LINE_8_CHECKED = AmountKind.declare(CATALOG, "sk428_s2_line_8_checked", non_negative=True)
"""Schedule SK(S2) line 8, passed on unchanged once given: left blank while line 6 is above 0 it is
refused, 0 when line 6 is 0. Not a line of the form."""

SK428_S2_LINE_9_CHECKED = AmountKind.declare(CATALOG, "sk428_s2_line_9_checked", non_negative=True)
"""Schedule SK(S2) line 9, passed on unchanged once given: left blank while line 6 is above 0 it is
refused, 0 when line 6 is 0. Not a line of the form."""

SK428_S2_LINE_10_CHECKED = AmountKind.declare(
    CATALOG, "sk428_s2_line_10_checked", non_negative=True
)
"""Schedule SK(S2) line 10, passed on unchanged once given: left blank while line 6 is above 0 it is
refused, 0 when line 6 is 0. Not a line of the form."""

SK428_S2_DEDUCTIONS_LINE_11 = AmountKind.declare(
    CATALOG, "sk428_s2_deductions_line_11", non_negative=True
)
"""Schedule SK(S2) line 11 "Add lines 8 to 10.": the sum of lines 8, 9 and 10."""

SK428_S2_ADJUSTED_INCOME_LINE_12 = AmountKind.declare(
    CATALOG, "sk428_s2_adjusted_income_line_12", non_negative=True
)
"""Schedule SK(S2) line 12 and line 59120 "Line 7 minus line 11 (if negative, enter "0")": the
spouse's adjusted taxable income, not below zero."""

SK428_S2_UNUSED_AMOUNTS = AmountKind.declare(CATALOG, "sk428_s2_unused_amounts", non_negative=True)
"""Schedule SK(S2) line 13 "Line 6 minus line 12 (if negative, enter "0")": line 6 less line 12, not
below zero, before the separation rule. Not a line of the form."""

SK428_S2_NOT_SEPARATED_90_DAYS = CountKind.declare(
    CATALOG, "sk428_s2_not_separated_90_days", non_negative=True
)
"""Schedule SK(S2) "You can claim these amounts if you are eligible to claim the equivalent federal
amounts on your federal Schedule 2": the federal schedule's checked answer on separation for 90 days
or more including December 31, 1 when not separated and 0 when separated, which line 13 is counted
by. Not a line of the form."""

SK428_S2_AMOUNTS_TRANSFERRED_LINE_13 = AmountKind.declare(
    CATALOG, "sk428_s2_amounts_transferred_line_13", non_negative=True
)
"""Schedule SK(S2) line 13 "Line 6 minus line 12 (if negative, enter "0") Enter this amount on line
58640 of your Form SK428": the amounts transferred from the spouse, not below zero; the form's
export, read by SK428 line 41."""

SK428_CREDITS_SUBTOTAL_LINE_42 = AmountKind.declare(
    CATALOG, "sk428_credits_subtotal_line_42", non_negative=True
)
"""Saskatchewan credits subtotal, SK428 line 42 "Line 42: Add lines 38 to 41. =": line 38 plus
line 41, lines 39 and 40 (student loan interest, unused tuition and education amounts) not being
built."""

SK428_PENSION_INCOME_AMOUNT_MAXIMUM = AmountKind.declare(
    CATALOG, "sk428_pension_income_amount_maximum", non_negative=True
)
"""Pension income amount maximum, printed on SK428 line 33 "(maximum $1,000)": the printed maximum,
from the `ca-sk/pension_income_amount_maximum` dataset; the bound line 33 cannot pass."""

SK428_PENSION_INCOME_AMOUNT_CHECKED_LINE_33 = AmountKind.declare(
    CATALOG, "sk428_pension_income_amount_checked_line_33", non_negative=True
)
"""Pension income amount, SK428 line 33 "Line 33 and line 58360: Pension income amount (maximum
$1,000)": the entered amount, passed on unchanged when it is at most the printed maximum, read as 0
when left out; above the maximum it is refused, not capped."""

SK428_TAX_ON_TAXABLE_INCOME_LINE_58 = AmountKind.declare(
    CATALOG, "sk428_tax_on_taxable_income_line_58", non_negative=True
)
"""Saskatchewan tax on taxable income from line 8, SK428 line 58 "Line 58: Saskatchewan tax on
taxable income from line 8 ^" ("Enter the amount from line 8 on line 58 and continue at line 9."):
the amount of line 8, read from the credits form."""

SK428_CREDITS_TOTAL_LINE_51 = AmountKind.declare(
    CATALOG, "sk428_credits_total_line_51", non_negative=True
)
"""Saskatchewan credits total, SK428 line 51 (line 58800) "Line 42 plus line 50 =": the credits
subtotal of line 42 plus the medical expense amount of line 50."""

SK428_TAX_LINE_60 = AmountKind.declare(CATALOG, "sk428_tax_line_60")
"""Saskatchewan tax after line 59, SK428 line 60 "Line 60: Line 58 minus line 59 =": line 58 less
the farm and small business capital gains tax credit of line 59, read as 0 when left out. The form
prints no floor, so the amount is signed."""

SK428_CREDITS_AT_RATE_LINE_53 = AmountKind.declare(
    CATALOG, "sk428_credits_at_rate_line_53", non_negative=True
)
"""Saskatchewan credits at the credit rate, SK428 line 53 (line 58840) "Line 51 multiplied by the
percentage from line 52 = ^": line 51 multiplied by the 10.5% of line 52, rounded half-up to the
cent."""

SK428_TAX_LINE_62 = AmountKind.declare(CATALOG, "sk428_tax_line_62")
"""Saskatchewan tax after line 61, SK428 line 62 "Line 62: Line 60 plus line 61 =": line 60 plus the
tax on split income of line 61, read as 0 when left out. The form prints no floor, so the amount is
signed."""

SK428_CREDITS_FROM_LINE_57_LINE_63 = AmountKind.declare(
    CATALOG, "sk428_credits_from_line_57_line_63", non_negative=True
)
"""Saskatchewan non-refundable tax credits from line 57, SK428 line 63 "Line 63: Saskatchewan
non-refundable tax credits from line 57" (Form SK428, CRA 5008-c-25e): the amount of line 57, read
from the credits form."""

SK428_CREDITS_SUBTOTAL_LINE_66 = AmountKind.declare(
    CATALOG, "sk428_credits_subtotal_line_66", non_negative=True
)
"""Saskatchewan credits subtotal, SK428 line 66 "Line 66: Add lines 63 to 65. =": line 63 (the
credits from line 57) plus line 64 (the dividend tax credit, blank read as 0) plus line 65 (the
minimum tax carryover), rounded to the cent."""

SK428_TAX_AFTER_CREDITS_LINE_67 = AmountKind.declare(
    CATALOG, "sk428_tax_after_credits_line_67", non_negative=True
)
"""Saskatchewan tax after credits, SK428 line 67 "Line 67: Line 62 minus line 66 (if negative, enter
"0") =": line 62 less line 66, never below zero."""

SK428_TAX_LINE_69 = AmountKind.declare(CATALOG, "sk428_tax_line_69")
"""Saskatchewan tax, SK428 line 69 "Line 69: Line 67 plus line 68 = ^": line 67 plus line 68,
rounded to the cent. The form prints no floor, so the amount is signed."""

SK428_TAX_LINE_71 = AmountKind.declare(CATALOG, "sk428_tax_line_71", non_negative=True)
"""Saskatchewan tax after the foreign tax credit, SK428 line 71 "Line 71: Line 69 minus line 70 (if
negative, enter "0") = ^": line 69 less the provincial foreign tax credit of line 70 (blank read as
0), never below zero."""

SK428_TAX_LINE_74 = AmountKind.declare(CATALOG, "sk428_tax_line_74", non_negative=True)
"""Saskatchewan tax after the political contribution tax credit, SK428 line 74 "Line 74: Line 71
minus line 73 (if negative, enter "0") = ^": line 71 less the credit of line 73 (blank read as 0),
never below zero."""

SK428_POLITICAL_CONTRIBUTION_CREDIT_MAXIMUM = AmountKind.declare(
    CATALOG, "sk428_political_contribution_credit_maximum", non_negative=True
)
"""Political contribution tax credit maximum, printed on SK428 line 73 "(maximum $650)": the
printed maximum, from the `ca-sk/political_contribution_credit_maximum` dataset; the bound line 73
cannot pass."""

SK428_POLITICAL_CONTRIBUTIONS_CREDIT_CHECKED_LINE_73 = AmountKind.declare(
    CATALOG, "sk428_political_contributions_credit_checked_line_73", non_negative=True
)
"""Saskatchewan political contribution tax credit, SK428 line 73 "Line 73: Saskatchewan political
contribution tax credit (use Worksheet SK428) (maximum $650)": the entered amount, passed on
unchanged when it is at most the printed maximum, blank when left out; above the maximum it is
refused, not capped."""

SK428_TAX_LINE_78 = AmountKind.declare(CATALOG, "sk428_tax_line_78", non_negative=True)
"""Saskatchewan tax after the labour-sponsored venture capital credit, SK428 line 78 "Line 78: Line
74 minus line 77 (if negative, enter "0") = ^": line 74 less the credit of line 77, never below
zero."""

SK428_LABOUR_SPONSORED_CREDIT_MAXIMUM = AmountKind.declare(
    CATALOG, "sk428_labour_sponsored_credit_maximum", non_negative=True
)
"""Labour-sponsored venture capital tax credit maximum, printed on SK428 line 77 "(maximum $875)":
the printed maximum, from the `ca-sk/labour_sponsored_credit_maximum` dataset; the bound line 77
cannot pass."""

SK428_LABOUR_SPONSORED_CREDIT_CHECKED_LINE_77 = AmountKind.declare(
    CATALOG, "sk428_labour_sponsored_credit_checked_line_77", non_negative=True
)
"""Labour-sponsored venture capital tax credit, SK428 line 77 "Line 77 and line 63557: Line 75 plus
line 76 (maximum $875)": line 75 plus line 76, passed on unchanged when it is at most the printed
maximum; above the maximum it is refused, not capped."""

SK428_TAX_LINE_80 = AmountKind.declare(CATALOG, "sk428_tax_line_80", non_negative=True)
"""Saskatchewan tax after the mineral exploration tax credit, SK428 line 80 "Line 80: Line 78
minus line 79 (if negative, enter "0") = ^": line 78 less the credit of line 79 (blank read as 0),
never below zero."""

AVERAGE_TAX_RATE = AmountKind.declare(CATALOG, "average_tax_rate", non_negative=True)
"""Average tax rate on the take-home basis, the Saskatchewan return summary's own figure (no form
prints it): the income tax, CPP (Schedule 8 lines 25 and 28), EI (T2204 line 16) together divided
by the salary (`ca/return_employment_income`), as a fraction, so 0.1598 is 15.98%. Paid credits
are not in it. It is 0 when the salary is 0."""

SASKATCHEWAN_BRACKET_RATE_RETURN = AmountKind.declare(
    CATALOG, "saskatchewan_bracket_rate_return", non_negative=True
)
"""Saskatchewan bracket rate, SK428 line 5 "Line 5: Rate": the printed rate of the column that
line 1 falls in (10.5%, 12.5% or 14.5%), read from SK428 into the return summary."""

SASKATCHEWAN_TAX_AFTER_CREDITS_RETURN = AmountKind.declare(
    CATALOG, "saskatchewan_tax_after_credits_return", non_negative=True
)
"""Saskatchewan tax after the credits, SK428 line 67 "Line 67: Line 62 minus line 66 (if negative,
enter "0") =": the one amount of SK428's export totalled into the return summary's own artifact,
the base of the Saskatchewan rate gate."""

SASKATCHEWAN_RATE_GATE = AmountKind.declare(CATALOG, "saskatchewan_rate_gate", non_negative=True)
"""Saskatchewan rate gate: 0 where the Saskatchewan tax after the credits (SK428 line 67) is 0.00
and 1 where it is at least one cent, from the `ca-sk/marginal_rate_gate` dataset. A plain figure,
not printed on the form."""

MARGINAL_NET_INCOME_RATE = AmountKind.declare(
    CATALOG, "marginal_net_income_rate", non_negative=True
)
"""Part of a further dollar of salary left in the net income (T1 line 23600) and the taxable
income: 1 less the CPP first additional rate and the CPP second additional rate, which T1 line
22215 takes off the income. The federal form's export `ca/take_home_marginal_rates.marginal_net_
income_rate`, totalled into the return summary's own artifact. Not printed on the form."""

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
not, a fraction (0.2 for 20%). The federal form's export `ca/take_home_marginal_rates.marginal_
federal_rate`, totalled into the return summary's own artifact. Not printed on the form."""

MARGINAL_CONTRIBUTION_RATE = AmountKind.declare(
    CATALOG, "marginal_contribution_rate", non_negative=True
)
"""Contribution rate on a further dollar of salary: the CPP base, first additional and second
additional rates plus the EI rate of T2204 line 16. The federal form's export
`ca/take_home_marginal_rates.marginal_contribution_rate`, totalled into the return summary's own
artifact. Not printed on the form."""

MARGINAL_SASKATCHEWAN_CREDIT_RATE = AmountKind.declare(
    CATALOG, "marginal_saskatchewan_credit_rate", non_negative=True
)
"""Saskatchewan non-refundable tax credit rate, SK428 line 52: the `ca-sk/credit_rate` dataset as
it is, with none of the cent rounding the credit box applies. A rate, not printed as its own
figure."""

MARGINAL_SASKATCHEWAN_CONTRIBUTION_CREDIT_RATE = AmountKind.declare(
    CATALOG, "marginal_saskatchewan_contribution_credit_rate", non_negative=True
)
"""Saskatchewan credit rate on the CPP base and EI of a further dollar of salary: the
credit-earning contribution rate times the Saskatchewan credit rate (SK428 line 52 "Saskatchewan
non-refundable tax credit rate"), the Saskatchewan tax the contributions take off. An exact
product, not printed on the form."""

MARGINAL_SASKATCHEWAN_BRACKET_RATE = AmountKind.declare(
    CATALOG, "marginal_saskatchewan_bracket_rate", non_negative=True
)
"""Saskatchewan bracket rate on a further dollar of salary, SK428 line 5 "Line 5: Rate" times the
part left in the taxable income. An exact product, not printed on the form."""

MARGINAL_AGE_INCOME_OVER_THRESHOLD = AmountKind.declare(
    CATALOG, "marginal_age_income_over_threshold", non_negative=True
)
"""Worksheet SK428 "Line 58080 - Age amount" line 4 "Line 2 minus line 3 (if negative, enter 0)":
SK428's export totalled into the return summary's own artifact, the net income over the age
threshold, the base of the age threshold gate."""

MARGINAL_AGE_AMOUNT_CLAIMED = AmountKind.declare(
    CATALOG, "marginal_age_amount_claimed", non_negative=True
)
"""The age amount the filer claims before the printed maximum check (Worksheet SK428 line 7 times
the aged 65 or older count; 0 for a filer born in 1961 or later or with no year of birth): SK428's
export totalled into the return summary's own artifact, the base of the age amount gate."""

MARGINAL_AGE_THRESHOLD_GATE = AmountKind.declare(
    CATALOG, "marginal_age_threshold_gate", non_negative=True
)
"""Age threshold gate: 0 where the net income over the age threshold is 0.00 and 1 where it is at
least one cent, from the `ca-sk/marginal_rate_gate` dataset: the age amount is falling only over
its threshold. A plain figure, not printed on the form."""

MARGINAL_AGE_AMOUNT_GATE = AmountKind.declare(
    CATALOG, "marginal_age_amount_gate", non_negative=True
)
"""Age amount gate: 0 where the age amount claimed is 0.00 (a filer born in 1961 or later, no year
of birth, or an amount already reduced to nothing) and 1 where it is at least one cent, from the
`ca-sk/marginal_rate_gate` dataset. A plain figure, not printed on the form."""

MARGINAL_AGE_RATE = AmountKind.declare(CATALOG, "marginal_age_rate", non_negative=True)
"""Age amount reduction rate, Worksheet SK428 "Line 58080 - Age amount" line 5 "Applicable rate
15%": the `ca-sk/age_rate` dataset as it is, the fall of the age amount per dollar of net income
over the threshold. A rate, with the cent rounding of the worksheet's line 6 box left off."""

MARGINAL_AGE_REDUCTION_RATE_OVER_THRESHOLD = AmountKind.declare(
    CATALOG, "marginal_age_reduction_rate_over_threshold", non_negative=True
)
"""The age amount reduction rate where the net income is over the age threshold, 0 at or under it.
An exact product, not printed on the form."""

MARGINAL_AGE_REDUCTION_RATE = AmountKind.declare(
    CATALOG, "marginal_age_reduction_rate", non_negative=True
)
"""Fall of the age amount (SK428 line 10) on a further dollar of net income: the reduction rate
where net income is over the threshold and an age amount is still claimed, 0 otherwise. An exact
product, not printed on the form."""

MARGINAL_AGE_PHASE_DOWN_NET_INCOME_RATE = AmountKind.declare(
    CATALOG, "marginal_age_phase_down_net_income_rate", non_negative=True
)
"""Fall of the age amount on a further dollar of salary: its fall per dollar of net income times
the part of the dollar left in the net income. An exact product, not printed on the form."""

MARGINAL_SASKATCHEWAN_AGE_CREDIT_RATE = AmountKind.declare(
    CATALOG, "marginal_saskatchewan_age_credit_rate", non_negative=True
)
"""Saskatchewan tax a further dollar of salary adds through the age amount: the fall of the age
amount times the Saskatchewan credit rate (SK428 line 52 "Saskatchewan non-refundable tax credit
rate"). An exact product, not printed on the form."""

MARGINAL_SASKATCHEWAN_RATE_BEFORE_CREDITS = AmountKind.declare(
    CATALOG, "marginal_saskatchewan_rate_before_credits", non_negative=True
)
"""Saskatchewan rate on a further dollar of salary before the CPP base and EI credits: the bracket
rate plus the tax the fall of the age amount adds. An exact sum, not printed on the form."""

MARGINAL_SASKATCHEWAN_RATE_AFTER_CREDITS = AmountKind.declare(
    CATALOG, "marginal_saskatchewan_rate_after_credits", non_negative=True
)
"""Saskatchewan rate on a further dollar of salary after the CPP base and EI credits, before the
gate: the rate before the credits less the contributions' credit rate. An exact difference,
floored at zero, not printed on the form."""

SASKATCHEWAN_MARGINAL_RATE = AmountKind.declare(
    CATALOG, "saskatchewan_marginal_rate", non_negative=True
)
"""Saskatchewan marginal rate on the take-home basis: the Saskatchewan rate on a further dollar of
salary after the credits, where the Saskatchewan tax after the credits (SK428 line 67) is above
zero, and 0 where it is not. Saskatchewan has no tax reduction. Not printed on the form."""

MARGINAL_TAX_RATE = AmountKind.declare(CATALOG, "marginal_tax_rate", non_negative=True)
"""Marginal tax rate on the take-home basis: the change in the T1 line 43500 income tax, the CPP
and the EI (T2204 line 16) per further dollar of salary, the sum of the federal marginal rate, the
Saskatchewan marginal rate and the contribution rate (SK428 and T4127 print no surtax or health
premium), on the return summary. Calculated from the forms' rates, not printed on the form."""
