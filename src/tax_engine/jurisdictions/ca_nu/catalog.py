"""The Nunavut artifact catalog: Nunavut's own kinds, named from the Nunavut forms.

Amounts are `Decimal`, non-negative unless the form prints no floor. Federal kinds come from
`tax_engine.jurisdictions.ca.catalog`; identifiers are stable.
"""

from __future__ import annotations

from tax_engine.domain.artifact import ArtifactCatalog
from tax_engine.domain.kinds import AmountKind, CountKind
from tax_engine.domain.registry import Namespace
from tax_engine.jurisdictions.ca_nu import NAMESPACE

CATALOG = ArtifactCatalog(Namespace(NAMESPACE))

NU428_TAXABLE_INCOME_LINE_1 = AmountKind.declare(
    CATALOG, "nu428_taxable_income_line_1", non_negative=True
)
"""Taxable income, Form NU428 Line 1 "Enter your taxable income from line 26000 of your return": the
T1 taxable income, read directly by lines 3, 4, 5 and 7."""

NU479_NET_INCOME_LINE_1 = AmountKind.declare(CATALOG, "nu479_net_income_line_1", non_negative=True)
"""Net income, Form NU479 Line 1 "Enter your net income from line 23600 of your return": the T1 net
income."""

NU479_AMOUNT_CLAIMED_LINE_24400 = AmountKind.declare(
    CATALOG, "nu479_amount_claimed_line_24400", non_negative=True
)
"""Amount claimed on line 24400 of the return, Form NU479 Line 2 "Enter the total of amounts claimed
on lines 24400 and 25000 of your return": the optional T1 line 24400, 0 when blank. A part of line
2, not a printed line."""

NU479_AMOUNT_CLAIMED_LINE_25000 = AmountKind.declare(
    CATALOG, "nu479_amount_claimed_line_25000", non_negative=True
)
"""Amount claimed on line 25000 of the return, Form NU479 Line 2 "Enter the total of amounts claimed
on lines 24400 and 25000 of your return": the optional T1 line 25000, 0 when blank. A part of line
2, not a printed line."""

NU479_AMOUNTS_CLAIMED_LINE_2 = AmountKind.declare(
    CATALOG, "nu479_amounts_claimed_line_2", non_negative=True
)
"""Amounts claimed, Form NU479 Line 2 "Enter the total of amounts claimed on lines 24400 and 25000
of your return": the two optional T1 deductions added, 0 when both are blank."""

NU479_NET_INCOME_LESS_AMOUNTS_CLAIMED_LINE_3 = AmountKind.declare(
    CATALOG, "nu479_net_income_less_amounts_claimed_line_3", non_negative=True
)
"""Net income less amounts claimed, Form NU479 Line 3 "Line 1 minus line 2 (if negative, enter
"0")": line 1 less line 2, floored at 0."""

NU479_FOREIGN_INCOME_EXEMPT_UNDER_TREATY_LINE_4 = AmountKind.declare(
    CATALOG, "nu479_foreign_income_exempt_under_treaty_line_4", non_negative=True
)
"""Foreign income exempt under a tax treaty, Form NU479 Line 4 "Enter the amount claimed for foreign
income from line 25600 of your return that is exempt under a tax treaty": the optional T1 line
25600, 0 when blank."""

NU479_ADJUSTED_NET_INCOME_LINE_5 = AmountKind.declare(
    CATALOG, "nu479_adjusted_net_income_line_5", non_negative=True
)
"""Adjusted net income, Form NU479 Line 5 "Line 3 minus line 4 (if negative, enter "0") Adjusted net
income": line 3 less line 4, floored at 0. Line 6 (a copy) reads it, and the credit is a rate of
it."""

NU479_BASIC_CREDIT_BEFORE_MAXIMUM = AmountKind.declare(
    CATALOG, "nu479_basic_credit_before_maximum", non_negative=True
)
"""Basic credit before the maximum, Form NU479 Line 8 "Line 6 multiplied by the percentage from line
7 Basic credit (maximum $1,500)": 2% of the adjusted net income, before the printed maximum is
applied. Not a printed line."""

NU479_BASIC_CREDIT_LINE_8 = AmountKind.declare(
    CATALOG, "nu479_basic_credit_line_8", non_negative=True
)
"""Basic credit, Form NU479 Line 8 "Line 6 multiplied by the percentage from line 7 Basic credit
(maximum $1,500)": 2% of the adjusted net income, at most $1,500. Supplied for T1 line 47900.

Not built: lines 15 to 28 (the political contribution credit, always 0 for a salary-only filer).
This is the basic credit only; line 14 adds the supplement."""

NU479_SUPPLEMENT_BASE_AMOUNT_LINE_10 = AmountKind.declare(
    CATALOG, "nu479_supplement_base_amount_line_10", non_negative=True
)
"""Base amount, Form NU479 Line 10 "Base amount $60,000.00": the printed figure, from the
`ca-nu/cost_of_living_supplement_base_amount` dataset."""

NU479_ADJUSTED_NET_INCOME_OVER_BASE_LINE_11 = AmountKind.declare(
    CATALOG, "nu479_adjusted_net_income_over_base_line_11", non_negative=True
)
"""Adjusted net income over the base amount, Form NU479 Line 11 "Line 9 minus line 10 (if negative,
enter "0")": line 5 less line 10, floored at 0."""

NU479_CUSTODY_OF_A_CHILD = CountKind.declare(CATALOG, "nu479_custody_of_a_child", non_negative=True)
"""Custody of a child, guide 5014-PC (Form NU479 line 13, "Cost of living supplement for single
parents") "You have custody of a child, for at least 50% of the time, who is under 18 years of age,
or who is 18 years of age or older and is dependent on you due to a mental or physical impairment":
the caller's count, 1 for yes and 0 for no; an optional input, and a blank is read as 0."""

NU479_CUSTODY_OF_A_CHILD_CHECKED = CountKind.declare(
    CATALOG, "nu479_custody_of_a_child_checked", non_negative=True
)
"""Custody of a child: the answer of `ca-nu/nu479_custody_of_a_child` after the check that it is 0
or 1 (`ca/yes_or_no_count`), a blank read as 0. A count of 2 or more is refused, not capped. Not a
printed line."""

NU479_CUSTODY_OF_A_CHILD_NOT_ANSWERED_NO = CountKind.declare(
    CATALOG, "nu479_custody_of_a_child_not_answered_no", non_negative=True
)
"""The custody answer read with a blank as 1, so 0 only when it was answered no
(`ca/yes_or_no_count`). Not a printed line."""

NU479_PARENT_OF_A_CHILD = CountKind.declare(CATALOG, "nu479_parent_of_a_child", non_negative=True)
"""Was a parent of a child: the T1's checked answer, 1 or 0, a blank read as 0. Not a printed
line."""

NU479_CUSTODY_OF_A_CHILD_COUNTED = CountKind.declare(
    CATALOG, "nu479_custody_of_a_child_counted", non_negative=True
)
"""Custody of a child as line 13 counts it: 1 when the custody answer is yes, or a parent claims an
eligible dependant and did not answer no, else 0 (`ca/count_by_conditions`). Not a printed line."""

NU479_ELIGIBLE_DEPENDANT_NET_INCOME = AmountKind.declare(
    CATALOG, "nu479_eligible_dependant_net_income", non_negative=False
)
"""The eligible dependant's net income (Schedule 5 line 30400 line 4), copied, blank when not given.
Not a printed line."""

NU479_ELIGIBLE_DEPENDANT_NET_INCOME_NOT_BELOW_ZERO = AmountKind.declare(
    CATALOG, "nu479_eligible_dependant_net_income_not_below_zero", non_negative=False
)
"""That net income with a negative figure read as 0, blank when not given. Signed, as the custody
count reads a blank one as -1, which is no claim. Not a printed line."""

NU479_SPOUSE_OR_COMMON_LAW_PARTNER = CountKind.declare(
    CATALOG, "nu479_spouse_or_common_law_partner", non_negative=True
)
"""Had a spouse or common-law partner on December 31: the T1's checked answer, 1 or 0, a blank read
as 0. Not a printed line."""

NU479_SINGLE_AT_ANY_TIME = CountKind.declare(CATALOG, "nu479_single_at_any_time", non_negative=True)
"""Was single at any time in 2025, Form NU479 Line 13 and guide 5014-PC "Cost of living supplement
for single parents" ("at any time in 2025, you met all of the following conditions: You are not
married or living in a common-law partnership, or ... living apart due to a breakdown"): the answer,
1 for yes and 0 for no, a blank read as 0 so that the partner answer alone decides. Not a printed
line."""

NU479_SINGLE_AT_ANY_TIME_CHECKED = CountKind.declare(
    CATALOG, "nu479_single_at_any_time_checked", non_negative=True
)
"""Was single at any time in 2025, checked: `ca-nu/nu479_single_at_any_time` after the check that it
is 0 or 1, a blank read as 0. Not a printed line."""

NU479_SINGLE_PARENT = CountKind.declare(CATALOG, "nu479_single_parent", non_negative=True)
"""Was a single parent, as guide 5014-PC puts it: 1 when the custody answer is yes and either the
T1's partner answer is not yes or the single at any time answer is yes, else 0. Line 13 multiplies
by it. Not a printed line."""

NU479_SUPPLEMENT_BEFORE_MAXIMUM = AmountKind.declare(
    CATALOG, "nu479_supplement_before_maximum", non_negative=True
)
"""Cost of living supplement before the maximum, Form NU479 Line 13 "Cost of living supplement
(maximum $255.12)": 2% of line 11, before the printed maximum is applied. Not a printed line."""

NU479_SUPPLEMENT_CLAIM = AmountKind.declare(CATALOG, "nu479_supplement_claim", non_negative=True)
"""Cost of living supplement claim, Form NU479 Line 13: the supplement before the maximum, at most
the printed maximum, before the single-parent count. Not a printed line."""

NU479_COST_OF_LIVING_SUPPLEMENT_LINE_13 = AmountKind.declare(
    CATALOG, "nu479_cost_of_living_supplement_line_13", non_negative=True
)
"""Cost of living supplement, Form NU479 Line 13 "Cost of living supplement (maximum $255.12)": 2%
of line 11, at most the maximum, for a single parent; 0.00 otherwise.

Not triggered: for a filer who is not a single parent, or whose adjusted net income is $60,000 or
less, it is 0.00."""

NU479_TOTAL_COST_OF_LIVING_CREDIT_LINE_14 = AmountKind.declare(
    CATALOG, "nu479_total_cost_of_living_credit_line_14", non_negative=True
)
"""Total cost of living tax credit, Form NU479 Line 14 "Line 8 plus line 13 Total cost of living tax
credit": the basic credit plus the supplement. Supplied for T1 line 47900."""

NU428_BRACKET_LOWER_BOUND_LINE_3 = AmountKind.declare(
    CATALOG, "nu428_bracket_lower_bound_line_3", non_negative=True
)
"""Lower bound of the column, Form NU428 line 3 "Column 1: Line 1 is $54,707 or less / Line 3:
0.00" (54,707.00; 109,413.00; 177,881.00): the printed lower bound of the column of lines 2 to 8
that line 1 falls in."""

NU428_TAXABLE_INCOME_OVER_LOWER_BOUND_LINE_4 = AmountKind.declare(
    CATALOG, "nu428_taxable_income_over_lower_bound_line_4", non_negative=True
)
"""Taxable income over the lower bound, NU428 line 4 "Line 4: Line 2 minus line 3 (cannot be
negative)": line 1 minus line 3, not below zero."""

NU428_BRACKET_RATE_LINE_5 = AmountKind.declare(
    CATALOG, "nu428_bracket_rate_line_5", non_negative=True
)
"""Rate of the column, Form NU428 line 5 "Column 1: Line 1 is $54,707 or less / Line 5: Rate 4%"
(7%; 9%; 11.5%): the printed rate of the column of lines 2 to 8 that line 1 falls in."""

NU428_TAX_ON_EXCESS_LINE_6 = AmountKind.declare(
    CATALOG, "nu428_tax_on_excess_line_6", non_negative=True
)
"""Tax on the excess, NU428 line 6 "Line 6: Line 4 multiplied by the percentage from line 5": line 4
times the rate of line 5, rounded to the cent."""

NU428_BRACKET_TAX_AT_START_LINE_7 = AmountKind.declare(
    CATALOG, "nu428_bracket_tax_at_start_line_7", non_negative=True
)
"""Tax at the start of the column of lines 2 to 8 (the engine's description; the form prints no
title for line 7), Form NU428 line 7 "Column 1: Line 1 is $54,707 or less / Line 7: 0.00" (2,188.28;
6,017.70; 12,179.82): the figure printed on line 7 of the column that line 1 falls in."""

NU428_TAX_ON_TAXABLE_INCOME_LINE_8 = AmountKind.declare(
    CATALOG, "nu428_tax_on_taxable_income_line_8", non_negative=True
)
"""Nunavut tax on taxable income, NU428 line 8 "Line 8: Line 6 plus line 7 Nunavut tax on taxable
income": line 6 plus line 7, copied to line 53 and read by the lines after it."""

BASIC_PERSONAL_AMOUNT = AmountKind.declare(CATALOG, "basic_personal_amount", non_negative=True)
"""Basic personal amount, NU428 line 9 "Line 9 and line 58040: Basic personal amount Claim $19,274":
the printed $19,274, claimed whole and not income-tested."""

WORKSHEET_NU428_AGE_AMOUNT_MAXIMUM_LINE_1 = AmountKind.declare(
    CATALOG, "worksheet_nu428_age_amount_maximum_line_1", non_negative=True
)
"""Worksheet NU428 age amount line 1 "Maximum amount 12,303.00"."""

WORKSHEET_NU428_AGE_AMOUNT_NET_INCOME_LINE_2 = AmountKind.declare(
    CATALOG, "worksheet_nu428_age_amount_net_income_line_2", non_negative=True
)
"""Worksheet NU428 age amount line 2 "Amount from line 23600 of your return"."""

WORKSHEET_NU428_AGE_AMOUNT_INCOME_THRESHOLD_LINE_3 = AmountKind.declare(
    CATALOG, "worksheet_nu428_age_amount_income_threshold_line_3", non_negative=True
)
"""Worksheet NU428 age amount line 3 "Income threshold 45,522.00"."""

WORKSHEET_NU428_AGE_AMOUNT_LINE_4 = AmountKind.declare(
    CATALOG, "worksheet_nu428_age_amount_line_4", non_negative=True
)
"""Worksheet NU428 age amount line 4 "Line 2 minus line 3 (if negative, enter \"0\")"."""

WORKSHEET_NU428_AGE_AMOUNT_LINE_6 = AmountKind.declare(
    CATALOG, "worksheet_nu428_age_amount_line_6", non_negative=True
)
"""Worksheet NU428 age amount line 6 "Line 4 multiplied by the percentage from line 5"."""

WORKSHEET_NU428_AGE_AMOUNT_LINE_7 = AmountKind.declare(
    CATALOG, "worksheet_nu428_age_amount_line_7", non_negative=True
)
"""Worksheet NU428 age amount line 7 "Line 1 minus line 6 (if negative, enter \"0\")": the amount
for NU428 line 10 when the filer was born in 1960 or earlier."""

NU428_AGE_AMOUNT_CLAIMED_LINE_10 = AmountKind.declare(
    CATALOG, "nu428_age_amount_claimed_line_10", non_negative=True
)
"""NU428 line 10: worksheet line 7 when born in 1960 or earlier, 0.00 otherwise, before the check
against the printed maximum."""

NU428_AGE_65_OR_OLDER = CountKind.declare(CATALOG, "nu428_age_65_or_older", non_negative=True)
"""Aged 65 or older at the end of the year, read from the T1's `ca/age_65_or_older` (worked out
once there from the year of birth) for the age lines of NU428: 1 or 0, blank when the year is
blank."""

NU428_AGE_AMOUNT_LINE_10 = AmountKind.declare(
    CATALOG, "nu428_age_amount_line_10", non_negative=True
)
"""NU428 line 10 "Age amount (if you were born in 1960 or earlier) (use Worksheet NU428)
(maximum $12,303)": worksheet line 7 when born in 1960 or earlier, 0.00 otherwise."""

SPOUSE_AMOUNT_BASE = AmountKind.declare(CATALOG, "spouse_amount_base", non_negative=True)
"""Base amount, NU428 line 11 "Base amount 19,274.00": the printed figure the partner's net income
is taken off, claimed whole (`parameters/spouse_amount_base`)."""

NU428_SPOUSE_NET_INCOME_LINE_12 = AmountKind.declare(
    CATALOG, "nu428_spouse_net_income_line_12", non_negative=False
)
"""Spouse's or common-law partner's net income, NU428 line 12 "Your spouse's or common-law
partner's net income from line 23600 of their return": a copy of Schedule 5 line 4, the one input
for that figure. Signed because the form prints no floor; blank where no figure is given."""

NU428_SPOUSE_NET_INCOME_LINE_12_NOT_BELOW_ZERO = AmountKind.declare(
    CATALOG, "nu428_spouse_net_income_line_12_not_below_zero", non_negative=True
)
"""Net income of the spouse or common-law partner as line 23600 of their return prints it ("if
negative, enter 0"): `nu428_spouse_net_income_line_12` with a negative figure taken as 0; blank
where no figure is given, which is no claim. Not a line of the form."""

NU428_SPOUSE_OR_COMMON_LAW_PARTNER_AMOUNT_LINE_13 = AmountKind.declare(
    CATALOG, "nu428_spouse_or_common_law_partner_amount_line_13", non_negative=True
)
"""Spouse or common-law partner amount, NU428 line 13 (line 58120) "Line 11 minus line 12 (if
negative, enter "0")": line 11 less line 12, not below zero; blank where no partner net income is
given, which is no claim. A part of line 19."""

ELIGIBLE_DEPENDANT_AMOUNT_BASE = AmountKind.declare(
    CATALOG, "eligible_dependant_amount_base", non_negative=True
)
"""Base amount, NU428 line 14 "Base amount 19,274.00": the printed figure the dependant's net income
is taken off, claimed whole (`parameters/eligible_dependant_amount_base`)."""

NU428_ELIGIBLE_DEPENDANT_NET_INCOME_LINE_15 = AmountKind.declare(
    CATALOG, "nu428_eligible_dependant_net_income_line_15", non_negative=False
)
"""Eligible dependant's net income, NU428 line 15 "Your eligible dependant's net income from line
23600 of their return": a copy of Schedule 5 line 30400 line 4, the one input for that figure.
Signed because the form prints no floor; blank where no figure is given."""

NU428_ELIGIBLE_DEPENDANT_NET_INCOME_LINE_15_NOT_BELOW_ZERO = AmountKind.declare(
    CATALOG, "nu428_eligible_dependant_net_income_line_15_not_below_zero", non_negative=True
)
"""Net income of the eligible dependant as line 23600 of their return prints it ("if negative, enter
0"): `nu428_eligible_dependant_net_income_line_15` with a negative figure taken as 0; blank where
no figure is given, which is no claim. Not a line of the form."""

NU428_ELIGIBLE_DEPENDANT_AMOUNT_LINE_16 = AmountKind.declare(
    CATALOG, "nu428_eligible_dependant_amount_line_16", non_negative=True
)
"""Amount for an eligible dependant, NU428 line 16 (line 58160) "Line 14 minus line 15 (if negative,
enter "0")": line 14 less line 15, not below zero; blank where no dependant net income is given,
which is no claim. A part of line 19."""

NU428_ELIGIBLE_DEPENDANT_AMOUNT_COPIED_LINE_16 = AmountKind.declare(
    CATALOG, "nu428_eligible_dependant_amount_copied_line_16", non_negative=True
)
"""Amount for an eligible dependant, NU428 line 16 (line 58160) as the credits of
`ca-nu/nu428_credits` read it: the figure of the form `ca-nu/nu428_eligible_dependant`, copied as a
record list; blank where no dependant net income is given, which is no claim. Checked against
line 13 (`nu428_credits_line_16_claim_check.yaml`), then read by line 19 as
`nu428_eligible_dependant_amount_allowed`."""

NU428_LINE_16_SPOUSE_OR_COMMON_LAW_PARTNER = CountKind.declare(
    CATALOG, "nu428_line_16_spouse_or_common_law_partner", non_negative=True
)
"""Spouse or common-law partner on December 31, read from the T1's checked answer
(`ca/spouse_or_common_law_partner_on_december_31_checked`) for the rules of Schedule 5 line 30400
that NU428 line 16 follows: 1 or 0."""

NU428_LINE_16_PARTNER_LIVED_WITH_SUPPORTED_OR_SUPPORTED_BY = CountKind.declare(
    CATALOG, "nu428_line_16_partner_lived_with_supported_or_supported_by", non_negative=True
)
"""Living with, supporting or being supported by a partner, read from Schedule 5's answer
(`ca/partner_lived_with_supported_or_supported_by`) for NU428 line 16; blank when not given."""

NU428_LINE_16_PARTNER_LIVED_WITH_SUPPORTED_OR_SUPPORTED_BY_CHECKED = CountKind.declare(
    CATALOG,
    "nu428_line_16_partner_lived_with_supported_or_supported_by_checked",
    non_negative=True,
)
"""The answer of `ca-nu/nu428_line_16_partner_lived_with_supported_or_supported_by` after the check
that it is 0 or 1 (`ca/yes_or_no_count`), a blank read as 1, as Schedule 5 reads it."""

NU428_ELIGIBLE_DEPENDANT_CLAIM_ALLOWED = CountKind.declare(
    CATALOG, "nu428_eligible_dependant_claim_allowed", non_negative=True
)
"""Whether the amount for an eligible dependant (NU428 line 16) may be claimed beside the spouse
amount (line 13), or beside a partner lived with (Schedule 5 line 30400): 0 when an amount is
claimed on both, or when there was a partner, lived with, supported or supported by, and an amount
is claimed on line 16, else 1."""

NU428_ELIGIBLE_DEPENDANT_CLAIM_ALLOWED_CHECKED = CountKind.declare(
    CATALOG, "nu428_eligible_dependant_claim_allowed_checked", non_negative=True
)
"""The count of `ca-nu/nu428_eligible_dependant_claim_allowed` once it has passed the printed
minimum of 1; a 0 is refused before this is produced."""

NU428_ELIGIBLE_DEPENDANT_AMOUNT_ALLOWED = AmountKind.declare(
    CATALOG, "nu428_eligible_dependant_amount_allowed", non_negative=True
)
"""Amount for an eligible dependant, NU428 line 16 (line 58160), once it has passed the check that
the spouse amount (line 13) is not claimed with it; blank where no dependant net income is given,
which is no claim. A part of line 19."""

NU428_INFIRM_DEPENDANTS_AMOUNT_LINE_17 = AmountKind.declare(
    CATALOG, "nu428_infirm_dependants_amount_line_17", non_negative=True
)
"""Amount for infirm dependants age 18 or older (use Worksheet NU428), NU428 line 17 "Line 17 and
line 58200: Amount for infirm dependants age 18 or older (use Worksheet NU428)": the amount as
the filer gives it, an optional input; a blank input is read as blank."""

NU428_YOUNG_CHILD_UNDER_AGE = AmountKind.declare(
    CATALOG, "young_child_under_age", non_negative=True
)
"""Child under 6, the chart "Details of amount for young children" (CRA 5014-C, last page) of one
child before the dependant check: 1 when the child was "less than 6 years of age at any time in
2025" (guide 5014-PC, line 58230), else 0. Not a line of the form."""

NU428_YOUNG_CHILDREN_DEPENDANT_AMOUNT_CLAIMED = AmountKind.declare(
    CATALOG, "young_children_dependant_amount_claimed", non_negative=True
)
"""Amount for an eligible dependant claimed on line 58160 (NU428 line 16), copied into one child's
column of the chart "Details of amount for young children" (last page): the figure of the form
`ca-nu/nu428_eligible_dependant`; blank where no dependant net income is given, which is no
claim. Not a line of the form."""

NU428_YOUNG_CHILD_NOT_ELIGIBLE_DEPENDANT = CountKind.declare(
    CATALOG, "young_child_not_eligible_dependant", non_negative=True
)
"""Child not claimed as the eligible dependant, the chart "Details of amount for young children"
(CRA 5014-C, last page) of one child: 0 when the child's year of birth is the "Year of birth" of the
dependant on Schedule 5 line 30400 and the amount claimed on line 58160 is above 0, else 1 (guide
5014-PC, line 58230: "You cannot claim this amount if anyone made a claim for this child as an
eligible dependant on line 58160"). Not a line of the form."""

NU428_YOUNG_CHILD_COUNTED = AmountKind.declare(CATALOG, "young_child_counted", non_negative=True)
"""Child counted, the chart "Details of amount for young children" (CRA 5014-C, last page) of one
child: 1 when the child was "less than 6 years of age at any time in 2025" (guide 5014-PC, line
58230), else 0, and not claimed as the eligible dependant (`ca-nu/young_child_under_age` times
`ca-nu/young_child_not_eligible_dependant`), the export of the column form
`ca-nu/young_children_chart`."""

NU428_YOUNG_CHILDREN_NUMBER_LINE_63710 = AmountKind.declare(
    CATALOG, "nu428_young_children_number_line_63710", non_negative=True
)
"""Number of children, NU428 line 18 "Line 63710: Number of children multiplied by $1,200 =": the 1
or 0 of each child's column added, 0 with no child listed, times 1 or 0 for the lower net income
rule."""

NU428_NET_INCOME_SIGNED = AmountKind.declare(CATALOG, "nu428_net_income_signed", non_negative=False)
"""Net income from line 23600 of the return before its floor, a record total of the T1's export
(`ca/net_income_signed`), so it can be negative. Read by the lower net income rule for the amount
for young children (NU428 line 18); not a line of the form."""

NU428_SPOUSE_OR_COMMON_LAW_PARTNER_ON_DECEMBER_31 = CountKind.declare(
    CATALOG, "nu428_spouse_or_common_law_partner_on_december_31", non_negative=True
)
"""Spouse or common-law partner on December 31, read from the T1's checked answer
(`ca/spouse_or_common_law_partner_on_december_31_checked`) for the lower net income rule of NU428
line 18: 1 or 0."""

NU428_YOUNG_CHILDREN_NUMBER_TOTAL = AmountKind.declare(
    CATALOG, "nu428_young_children_number_total", non_negative=True
)
"""Children before the lower net income rule: the 1 or 0 of each child's column added, 0 with no
child listed. Line 63710 is this total times the claim
(`ca-nu/nu428_young_children_lower_income_claim`)."""

NU428_YOUNG_CHILDREN_PARTNER_FIGURE_NEEDED = CountKind.declare(
    CATALOG, "nu428_young_children_partner_figure_needed", non_negative=True
)
"""Whether the partner's net income is needed for the amount for young children (NU428 line 18): 1
when the filer had a spouse or common-law partner on December 31 and the chart counts a child,
else 0."""

NU428_YOUNG_CHILDREN_COMPARED_NET_INCOME = AmountKind.declare(
    CATALOG, "nu428_young_children_compared_net_income", non_negative=False
)
"""Net income to compare with the filer's for the lower net income rule of the amount for young
children (NU428 line 18): the spouse's or common-law partner's from line 23600 when the filer had
one on December 31, else the filer's own, which is never above itself. Signed; not a line of the
form."""

NU428_YOUNG_CHILDREN_LOWER_INCOME_CLAIM = CountKind.declare(
    CATALOG, "nu428_young_children_lower_income_claim", non_negative=True
)
"""Whether the filer makes the claim for young children, guide 5014-PC line 58230 "the person with
the lower net income must make the initial claim": 0 when the filer had a spouse or common-law
partner on December 31 and a net income above the partner's, else 1."""

NU428_YOUNG_CHILDREN_AMOUNT_PER_CHILD_LINE_18 = AmountKind.declare(
    CATALOG, "young_children_amount_per_child_line_18", non_negative=True
)
"""Amount for each child, NU428 line 18 "Number of children multiplied by $1,200 =": the printed
$1,200, from the `ca-nu/young_children_amount_per_child_line_18` dataset."""

NU428_YOUNG_CHILDREN_AMOUNT_LINE_18 = AmountKind.declare(
    CATALOG, "nu428_young_children_amount_line_18", non_negative=True
)
"""Amount for young children less than 6 years of age, NU428 line 18 and line 58230 "Amount for
young children less than 6 years of age (complete the chart on the last page) Line 63710: Number of
children multiplied by $1,200 =": the number of children times $1,200, rounded to the cent; 0.00
with no child listed. A part of line 19.

Not triggered: the guide's other conditions (the child living with the filer at the end of the
year, no special allowance, no claim for the child as an eligible dependant, the lower net income
spouse claiming) are the filer's answers, as the caller lists only the children claimed."""

NU428_CREDITS_SUBTOTAL_LINE_19 = AmountKind.declare(
    CATALOG, "nu428_credits_subtotal_line_19", non_negative=True
)
"""Nunavut credits subtotal, NU428 line 19 "Line 19: Add lines 9, 10, 13, and 16 to 18. = ^": the
basic personal amount plus the age amount, the spouse or common-law partner amount (line 13), the
amount for an eligible dependant (line 16), the optional line 17 and the amount for young children
(line 18, 0.00 with no child listed), each blank one read as 0."""

NU428_CPP_CONTRIBUTIONS_LINE_20 = AmountKind.declare(
    CATALOG, "nu428_cpp_contributions_line_20", non_negative=True
)
"""CPP or QPP contributions, NU428 line 20 and line 58240 "Amount from line 30800 of your return": a
copy of Schedule 8 line 25, the CPP base contributions on the return."""

NU428_QPP_CONTRIBUTIONS_LINE_21 = AmountKind.declare(
    CATALOG, "nu428_qpp_contributions_line_21", non_negative=True
)
"""Amount from line 31000 of your return, NU428 line 21 and line 58280: a record total of the T1's
export (`ca/self_employment_cpp_qpp_contributions_line_31000`), 0 for a salary-only caller."""

NU428_EI_PREMIUMS_LINE_22 = AmountKind.declare(
    CATALOG, "nu428_ei_premiums_line_22", non_negative=True
)
"""EI premiums credit amount, NU428 line 22 and line 58300 "Amount from line 31200 of your return":
a copy of T2204 line 16, the EI premiums credit amount."""

NU428_EI_PREMIUMS_LINE_23 = AmountKind.declare(
    CATALOG, "nu428_ei_premiums_line_23", non_negative=True
)
"""Employment insurance premiums, NU428 line 23 and line 58305 "Amount from line 31217 of your
return": a record total of the T1's export (`ca/ei_premiums_on_self_employment_line_31217`), 0
for a salary-only caller."""

NU428_CPP_EI_AND_OTHER_LINE_24 = AmountKind.declare(
    CATALOG, "nu428_cpp_ei_and_other_line_24", non_negative=True
)
"""CPP or QPP and EI amounts, NU428 line 24 "Line 24: Add lines 20 to 23. = ^": the sum of the CPP
or QPP contributions, the self-employment contributions and the EI premiums on lines 20 to 23."""

NU428_CREDITS_SUBTOTAL_LINE_25 = AmountKind.declare(
    CATALOG, "nu428_credits_subtotal_line_25", non_negative=True
)
"""Nunavut credits subtotal, NU428 line 25 "Line 25: Line 19 plus line 24 = ^": line 19 plus line
24, the personal credits and the CPP and EI credits; line 26 is a copy of it."""

NU428_PENSION_INCOME_AMOUNT_CLAIMED_LINE_27 = AmountKind.declare(
    CATALOG, "nu428_pension_income_amount_claimed_line_27", non_negative=True
)
"""Pension income amount claimed, NU428 line 27 and line 58360 "Pension income amount (amount from
line 31400 of your return) (maximum $2,000)": the amount as the filer gives it, an optional input;
a blank input is read as blank, and the line 27 step checks it against the printed maximum."""

NU428_PENSION_INCOME_AMOUNT_MAXIMUM = AmountKind.declare(
    CATALOG, "nu428_pension_income_amount_maximum", non_negative=True
)
"""Pension income amount maximum, printed on NU428 line 27 "(maximum $2,000)": the printed maximum,
from the `ca-nu/pension_income_amount_maximum` dataset; the bound line 27 cannot pass."""

NU428_PENSION_INCOME_AMOUNT_LINE_27 = AmountKind.declare(
    CATALOG, "nu428_pension_income_amount_line_27", non_negative=True
)
"""Pension income amount, NU428 line 27 and line 58360 "Pension income amount (amount from line
31400 of your return) (maximum $2,000)": the entered amount, passed on unchanged when it is at most
the printed maximum, blank when left out; above the maximum it is refused, not capped."""

NU428_CAREGIVER_AMOUNT_LINE_28 = AmountKind.declare(
    CATALOG, "nu428_caregiver_amount_line_28", non_negative=True
)
"""Caregiver amount, NU428 line 28 and line 58400 "Caregiver amount (use Worksheet NU428)": the
amount as the filer gives it, an optional input; a blank input is read as blank."""

NU428_CREDITS_SUBTOTAL_LINE_29 = AmountKind.declare(
    CATALOG, "nu428_credits_subtotal_line_29", non_negative=True
)
"""Nunavut credits subtotal, NU428 line 29 "Line 29: Add lines 26 to 28. = ^": line 25 (line 26
copies it) plus the optional lines 27 and 28 read as 0 when blank."""

NU428_DISABILITY_AMOUNT_FOR_SELF_CLAIMED_LINE_30 = CountKind.declare(
    CATALOG, "nu428_disability_amount_for_self_claimed_line_30", non_negative=True
)
"""Disability amount for self claimed, NU428 line 30 and line 58440 "Disability amount for self
(claim $16,405 or, if you were under 18 years of age, use Worksheet NU428)": the eligibility claim,
1 when the disability tax credit is approved and the amount is claimed, read as blank when left
out."""

NU428_DISABILITY_AMOUNT_FOR_SELF_CLAIMED_CHECKED_LINE_30 = CountKind.declare(
    CATALOG, "nu428_disability_amount_for_self_claimed_checked_line_30", non_negative=True
)
"""Disability amount for self claim, checked, NU428 line 30: the claim with a blank read as 0,
refused above 1 so the amount cannot be claimed twice."""

DISABILITY_AMOUNT_SELF = AmountKind.declare(CATALOG, "disability_amount_self", non_negative=True)
"""Disability amount for self, NU428 line 30 "Disability amount for self (claim $16,405 or, if you
were under 18 years of age, use Worksheet NU428)": the printed $16,405, the amount claimed when the
disability tax credit is approved."""

NU428_DISABILITY_AMOUNT_FOR_SELF_LINE_30 = AmountKind.declare(
    CATALOG, "nu428_disability_amount_for_self_line_30", non_negative=True
)
"""Disability amount for self, NU428 line 30 and line 58440: the printed $16,405 when the claim is
1, 0 when the claim is blank or 0. The under-18 alternative, Worksheet NU428, is not built."""

NU428_DISABILITY_AMOUNT_TRANSFERRED_LINE_31 = AmountKind.declare(
    CATALOG, "nu428_disability_amount_transferred_line_31", non_negative=True
)
"""Disability amount transferred from a dependant, NU428 line 31 and line 58480 "Disability
amount transferred from a dependant (use Worksheet NU428)": the amount as the filer gives it,
an optional input; a blank input is read as blank."""

NU428_CREDITS_SUBTOTAL_LINE_32 = AmountKind.declare(
    CATALOG, "nu428_credits_subtotal_line_32", non_negative=True
)
"""Nunavut credits subtotal, NU428 line 32 "Line 32: Add lines 29 to 31. = ^": line 29 plus the
optional lines 30 and 31 read as 0 when blank."""

NU428_STUDENT_LOAN_INTEREST_LINE_33 = AmountKind.declare(
    CATALOG, "nu428_student_loan_interest_line_33", non_negative=True
)
"""Interest paid on your student loans, NU428 line 33 and line 58520 "Interest paid on your
student loans (amount from line 31900 of your return)": a record total of the T1's export
(`ca/student_loan_interest_line_31900`), 0 for a salary-only caller."""

NU428_TUITION_EDUCATION_AND_TEXTBOOK_AMOUNTS_LINE_34 = AmountKind.declare(
    CATALOG, "nu428_tuition_education_and_textbook_amounts_line_34", non_negative=True
)
"""Tuition, education, and textbook amounts, NU428 line 34 and line 58560 "Your tuition,
education, and textbook amounts (attach Schedule NU(S11))": the amount as the filer gives it,
an optional input; a blank input is read as blank."""

NU428_TUITION_EDUCATION_AND_TEXTBOOK_AMOUNTS_TRANSFERRED_LINE_35 = AmountKind.declare(
    CATALOG, "nu428_tuition_education_and_textbook_amounts_transferred_line_35", non_negative=True
)
"""Tuition, education, and textbook amounts transferred from a child or grandchild, NU428 line 35
and line 58600: the amount as the filer gives it, an optional input; a blank input is read as
blank."""

NU428_AMOUNTS_TRANSFERRED_FROM_SPOUSE_LINE_36 = AmountKind.declare(
    CATALOG, "nu428_amounts_transferred_from_spouse_or_partner_line_36", non_negative=True
)
"""Amounts transferred from your spouse or common-law partner, NU428 line 36 and line 58640
"(attach Schedule NU(S2))": a record total of Schedule NU(S2) line 13, 0 when no spouse figures are
given."""

NU428_S2_YOUNG_CHILDREN_AMOUNT_LINE_1 = AmountKind.declare(
    CATALOG, "nu428_s2_young_children_amount_line_1", non_negative=True
)
"""Schedule NU(S2) line 1 and line 59000 "Enter the amount from line 58230 of their Form NU428": the
amount for young children less than 6 years of age as they entered it, an input read as 0 when left
out."""

NU428_S2_PARTNER_AGE_65_OR_OLDER = CountKind.declare(
    CATALOG, "nu428_s2_partner_age_65_or_older", non_negative=True
)
"""The spouse or common-law partner aged 65 or older at the end of the year, read from the T1's
`ca/partner_age_65_or_older` (worked out once there from their year of birth) for Schedule NU(S2)
line 2, "Age amount (if your spouse or common-law partner was born in 1960 or earlier)": 1 or 0,
blank when their year is blank. Not a line of the form."""

NU428_S2_AGE_AMOUNT_LINE_2_INPUT = AmountKind.declare(
    CATALOG, "nu428_s2_age_amount_line_2_input", non_negative=True
)
"""Schedule NU(S2) line 2 and line 59020 "Enter the amount from line 58080 of their Form NU428": the
spouse's age amount as entered, an input read as 0 when left out; line 2 counts it only when they
were born in 1960 or earlier."""

NU428_S2_AGE_AMOUNT_LINE_2 = AmountKind.declare(
    CATALOG, "nu428_s2_age_amount_line_2", non_negative=True
)
"""Schedule NU(S2) line 2 and line 59020 "Age amount (if your spouse or common-law partner was born
in 1960 or earlier): Enter the amount from line 58080 of their Form NU428": the entered amount when
their year of birth shows 65 or older, 0 otherwise."""

NU428_S2_PENSION_INCOME_AMOUNT_LINE_3_INPUT = AmountKind.declare(
    CATALOG, "nu428_s2_pension_income_amount_line_3_input", non_negative=True
)
"""Schedule NU(S2) line 3 and line 59050 "Enter the amount from line 58360 of their Form NU428.
(maximum $2,000)": the spouse's pension income amount as entered, an input read as 0 when left out;
the line 3 step checks it against the printed maximum."""

NU428_S2_PENSION_INCOME_AMOUNT_MAXIMUM_LINE_3 = AmountKind.declare(
    CATALOG, "nu428_s2_pension_income_amount_maximum_line_3", non_negative=True
)
"""Schedule NU(S2) line 3 "(maximum $2,000)": the printed maximum, from the `ca-
nu/s2_pension_income_amount_maximum` dataset; the bound line 3 cannot pass."""

NU428_S2_PENSION_INCOME_AMOUNT_LINE_3 = AmountKind.declare(
    CATALOG, "nu428_s2_pension_income_amount_line_3", non_negative=True
)
"""Schedule NU(S2) line 3 and line 59050 "Enter the amount from line 58360 of their Form NU428.
(maximum $2,000)": the entered amount, passed on unchanged when it is at most the printed maximum, 0
when left out; above the maximum it is refused, not capped."""

NU428_S2_DISABILITY_AMOUNT_LINE_4 = AmountKind.declare(
    CATALOG, "nu428_s2_disability_amount_line_4", non_negative=True
)
"""Schedule NU(S2) line 4 and line 59070 "Enter the amount from line 58440 of their Form NU428": the
spouse's disability amount, an input read as 0 when left out."""

NU428_S2_TUITION_AMOUNT_LINE_5 = AmountKind.declare(
    CATALOG, "nu428_s2_tuition_amount_line_5", non_negative=True
)
"""Schedule NU(S2) line 5 and line 59090 "Enter the territorial amount designated to you from their
forms T2202, TL11A, or TL11C": the tuition, education, and textbook amounts, an input read as 0 when
left out."""

NU428_S2_TRANSFERABLE_AMOUNTS_LINE_6 = AmountKind.declare(
    CATALOG, "nu428_s2_transferable_amounts_line_6", non_negative=True
)
"""Schedule NU(S2) line 6 "Add lines 1 to 5.": the spouse's young children, age, pension income,
disability and tuition, education, and textbook amounts."""

NU428_S2_TRANSFERABLE_AMOUNTS_CHECKED_LINE_6 = AmountKind.declare(
    CATALOG, "nu428_s2_transferable_amounts_checked_line_6", non_negative=True
)
"""Schedule NU(S2) line 6, passed on unchanged once their line 26000 or their Form NU428 line 8 is
given: line 6 above 0 with both left out is refused. Not a line of the form."""

NU428_S2_SPOUSE_TAXABLE_INCOME_LINE_7_INPUT = AmountKind.declare(
    CATALOG, "nu428_s2_spouse_taxable_income_line_7_input", non_negative=True
)
"""Schedule NU(S2) line 7 "Enter the amount from line 26000 of their return on line 7 if it is
$54,707 or less": their taxable income, an input read as blank when left out."""

NU428_S2_SPOUSE_TAX_LINE_7_INPUT = AmountKind.declare(
    CATALOG, "nu428_s2_spouse_tax_line_7_input", non_negative=True
)
"""Schedule NU(S2) line 7 "Amount from line 8 of their Form NU428 divided by 4%": their line 8, an
input read as blank when left out."""

NU428_S2_SPOUSE_INCOME_LINE_7 = AmountKind.declare(
    CATALOG, "nu428_s2_spouse_income_line_7", non_negative=True
)
"""Schedule NU(S2) line 7 "Enter the amount from line 26000 of their return on line 7 if it is
$54,707 or less. If it is more than $54,707, enter the result of the following calculation: Amount
from line 8 of their Form NU428 divided by 4%": their taxable income up to the threshold, above it
their line 8 divided by the rate."""

NU428_S2_LINE_8_INPUT = AmountKind.declare(CATALOG, "nu428_s2_line_8_input", non_negative=True)
"""Schedule NU(S2) line 8 "Amount from line 58040 of their Form NU428": an input read as blank when
left out."""

NU428_S2_LINE_9_INPUT = AmountKind.declare(CATALOG, "nu428_s2_line_9_input", non_negative=True)
"""Schedule NU(S2) line 9 "Amount from line 24 of their Form NU428": an input read as blank when
left out."""

NU428_S2_LINE_10_INPUT = AmountKind.declare(CATALOG, "nu428_s2_line_10_input", non_negative=True)
"""Schedule NU(S2) line 10 "Amount from line 58560 of their Form NU428": an input read as blank when
left out."""

NU428_S2_LINE_8_CHECKED = AmountKind.declare(CATALOG, "nu428_s2_line_8_checked", non_negative=True)
"""Schedule NU(S2) line 8, passed on unchanged once given: left blank while line 6 is above 0 it is
refused, 0 when line 6 is 0. Not a line of the form."""

NU428_S2_LINE_9_CHECKED = AmountKind.declare(CATALOG, "nu428_s2_line_9_checked", non_negative=True)
"""Schedule NU(S2) line 9, passed on unchanged once given: left blank while line 6 is above 0 it is
refused, 0 when line 6 is 0. Not a line of the form."""

NU428_S2_LINE_10_CHECKED = AmountKind.declare(
    CATALOG, "nu428_s2_line_10_checked", non_negative=True
)
"""Schedule NU(S2) line 10, passed on unchanged once given: left blank while line 6 is above 0 it is
refused, 0 when line 6 is 0. Not a line of the form."""

NU428_S2_DEDUCTIONS_LINE_11 = AmountKind.declare(
    CATALOG, "nu428_s2_deductions_line_11", non_negative=True
)
"""Schedule NU(S2) line 11 "Add lines 8 to 10.": the sum of lines 8, 9 and 10."""

NU428_S2_ADJUSTED_INCOME_LINE_12 = AmountKind.declare(
    CATALOG, "nu428_s2_adjusted_income_line_12", non_negative=True
)
"""Schedule NU(S2) line 12 and line 59120 "Line 7 minus line 11 (if negative, enter "0")": the
spouse's adjusted taxable income, not below zero."""

NU428_S2_UNUSED_AMOUNTS = AmountKind.declare(CATALOG, "nu428_s2_unused_amounts", non_negative=True)
"""Schedule NU(S2) line 13 "Line 6 minus line 12 (if negative, enter "0")": line 6 less line 12, not
below zero, before the rule that a filer who cannot claim the federal transfer claims none. Not a
line of the form."""

NU428_S2_NOT_SEPARATED_90_DAYS = CountKind.declare(
    CATALOG, "nu428_s2_not_separated_90_days", non_negative=True
)
"""The filer was not separated for 90 days or more including December 31, 1 or 0, read from Schedule
2 (`ca/schedule_2.spouse_not_separated_90_days_checked`) because Schedule NU(S2) lets the filer
claim these amounts only if they are eligible to claim the equivalent federal amounts on their
federal Schedule 2. Not a line of the form."""

NU428_S2_AMOUNTS_TRANSFERRED_LINE_13 = AmountKind.declare(
    CATALOG, "nu428_s2_amounts_transferred_line_13", non_negative=True
)
"""Schedule NU(S2) line 13 "Line 6 minus line 12 (if negative, enter "0") Enter this amount on line
58640 of your Form NU428. Territorial amounts transferred from your spouse or common-law partner":
the amounts transferred from the spouse, not below zero; the form's export, read by NU428 line
36."""

NU428_CREDITS_SUBTOTAL_LINE_37 = AmountKind.declare(
    CATALOG, "nu428_credits_subtotal_line_37", non_negative=True
)
"""Nunavut credits subtotal, NU428 line 37 "Line 37: Add lines 32 to 36. = ^": line 32 plus the
student loan interest and the optional lines 34 to 36 read as 0 when blank."""

NU428_MEDICAL_EXPENSES_LINE_38 = AmountKind.declare(
    CATALOG, "nu428_medical_expenses_line_38", non_negative=True
)
"""Medical expenses, NU428 line 38 and line 58689 "Amount from line 33099 of your return": a
record total of the T1's export (`ca/medical_expenses_line_33099`), 0 for a salary-only
caller."""

NU428_NET_INCOME_LINE_39 = AmountKind.declare(
    CATALOG, "nu428_net_income_line_39", non_negative=True
)
"""Net income, NU428 line 39 "Amount from line 23600 of your return": a record total of the T1's
net income (`ca/t1_taxable_income.net_income`, floored at 0)."""

NU428_MEDICAL_EXPENSES_RATE_AMOUNT_LINE_41 = AmountKind.declare(
    CATALOG, "nu428_medical_expenses_rate_amount_line_41", non_negative=True
)
"""Net income multiplied by 3%, NU428 line 41 "Line 39 multiplied by the percentage from line
40": line 39 times the printed line 40 rate, rounded half-up to the cent."""

NU428_MEDICAL_EXPENSES_LIMITED_AMOUNT_LINE_42 = AmountKind.declare(
    CATALOG, "nu428_medical_expenses_limited_amount_line_42", non_negative=True
)
"""Line 41 limited to $2,834, NU428 line 42 "Enter whichever is less: $2,834 or the amount on
line 41": the lesser of the printed $2,834 and line 41."""

NU428_MEDICAL_EXPENSES_OVER_LIMIT_LINE_43 = AmountKind.declare(
    CATALOG, "nu428_medical_expenses_over_limit_line_43", non_negative=True
)
"""Medical expenses over the limit, NU428 line 43 "Line 38 minus line 42 (if negative, enter
"0")": line 38 less line 42, not below zero."""

NU428_OTHER_DEPENDANTS_MEDICAL_EXPENSES_LINE_44 = AmountKind.declare(
    CATALOG, "nu428_other_dependants_medical_expenses_line_44", non_negative=True
)
"""Allowable medical expenses for other dependants, NU428 line 44 and line 58729 "Allowable
amount of medical expenses for other dependants from line 33199 of your return": a record
total of the T1's export (`ca/other_dependants_medical_expenses_line_33199`), 0 for a salary-
only caller."""

NU428_MEDICAL_EXPENSES_ALLOWABLE_LINE_45 = AmountKind.declare(
    CATALOG, "nu428_medical_expenses_allowable_line_45", non_negative=True
)
"""Allowable medical expenses, NU428 line 45 and line 58769 "Line 43 plus line 44 = ^": line 43
plus line 44."""

NU428_CREDITS_TOTAL_LINE_46 = AmountKind.declare(
    CATALOG, "nu428_credits_total_line_46", non_negative=True
)
"""Credits total, NU428 line 46 and line 58800 "Line 37 plus line 45 = ^": the credits subtotal
plus the allowable medical expenses."""

NU428_CREDITS_AT_RATE_LINE_48 = AmountKind.declare(
    CATALOG, "nu428_credits_at_rate_line_48", non_negative=True
)
"""Credits at 4%, NU428 line 48 and line 58840 "Line 46 multiplied by the percentage from line 47
= ^": line 46 times the printed line 47 rate, rounded half-up to the cent."""

NU428_DONATIONS_AMOUNT_LINE_49 = AmountKind.declare(
    CATALOG, "nu428_donations_amount_line_49", non_negative=True
)
"""Donations amount, NU428 line 49 box A "Amount from line 13 of your federal Schedule 9": a
record total of Schedule 9's export (`ca/schedule_9.donations_and_gifts_line_13`), 0 for a
salary-only caller."""

NU428_DONATIONS_CREDIT_AT_RATE_LINE_49 = AmountKind.declare(
    CATALOG, "nu428_donations_credit_at_rate_line_49", non_negative=True
)
"""Donations credit at 4%, NU428 line 49 box B "Amount from line 13 of your federal Schedule 9
multiplied by 4% = ^": the Schedule 9 amount times 4%; a blank amount is read as 0."""

NU428_DONATIONS_AMOUNT_LINE_50 = AmountKind.declare(
    CATALOG, "nu428_donations_amount_line_50", non_negative=True
)
"""Donations amount, NU428 line 50 box A "Amount from line 14 of your federal Schedule 9": a
record total of Schedule 9's export (`ca/schedule_9.donations_and_gifts_line_14`), 0 for a
salary-only caller."""

NU428_DONATIONS_CREDIT_AT_RATE_LINE_50 = AmountKind.declare(
    CATALOG, "nu428_donations_credit_at_rate_line_50", non_negative=True
)
"""Donations credit at 11.5%, NU428 line 50 box B "Amount from line 14 of your federal Schedule 9
multiplied by 11.5% = ^": the Schedule 9 amount times 11.5%; a blank amount is read as 0."""

NU428_DONATIONS_AND_GIFTS_CREDIT_LINE_51 = AmountKind.declare(
    CATALOG, "nu428_donations_and_gifts_credit_line_51", non_negative=True
)
"""Donations and gifts credit, NU428 line 51 and line 58969 "Line 49 plus line 50 = ^": line 49
plus line 50."""

NU428_NON_REFUNDABLE_CREDITS_LINE_52 = AmountKind.declare(
    CATALOG, "nu428_non_refundable_credits_line_52", non_negative=True
)
"""Nunavut non-refundable tax credits, NU428 line 52 and line 61500 "Line 48 plus line 51 Enter
this amount on line 56": line 48 plus line 51, exported for line 56."""

NU428_TAX_ON_SPLIT_INCOME_LINE_54 = AmountKind.declare(
    CATALOG, "nu428_tax_on_split_income_line_54", non_negative=True
)
"""Nunavut tax on split income, NU428 line 54 and line 61510 "Line 54 and line 61510: Nunavut tax on
split income (complete Form T1206)": the amount as the filer gives it, an optional input; a blank
input is read as blank, and the sum that reads it reads it as 0."""

NU428_TAX_LINE_55 = AmountKind.declare(CATALOG, "nu428_tax_line_55", non_negative=True)
"""Nunavut tax before credits, NU428 line 55 "Line 55: Line 53 plus line 54 =": the tax on taxable
income (line 53, a copy of line 8) plus the tax on split income."""

NU428_NON_REFUNDABLE_CREDITS_LINE_56 = AmountKind.declare(
    CATALOG, "nu428_non_refundable_credits_line_56", non_negative=True
)
"""Nunavut non-refundable tax credits from line 52, NU428 line 56 "Line 56: Nunavut non-refundable
tax credits from line 52": a copy of line 52, read across the forms as the total of the credits
form's line 52 export."""

NU428_DIVIDEND_TAX_CREDIT_LINE_57 = AmountKind.declare(
    CATALOG, "nu428_dividend_tax_credit_line_57", non_negative=True
)
"""Nunavut dividend tax credit, NU428 line 57 and line 61520 "Line 57 and line 61520: Nunavut
dividend tax credit (use Worksheet NU428)": the amount as the filer gives it, an optional input; a
blank input is read as blank, and the sum that reads it reads it as 0."""

NU428_MINIMUM_TAX_CARRYOVER_AMOUNT_LINE_58 = AmountKind.declare(
    CATALOG, "nu428_minimum_tax_carryover_amount_line_58", non_negative=True
)
"""Nunavut minimum tax carryover amount, NU428 line 58 and line 61540 "Amount from line 40427 of
your return": the amount from line 40427 of the T1 return, box A of the line, a record total of the
T1's export (`ca/minimum_tax_carryover_line_40427`), 0 for a salary-only caller; the 45% is applied
by the next step."""

NU428_MINIMUM_TAX_CARRYOVER_LINE_58 = AmountKind.declare(
    CATALOG, "nu428_minimum_tax_carryover_line_58", non_negative=True
)
"""Nunavut minimum tax carryover, NU428 line 58 and line 61540 "Amount from line 40427 of your
return multiplied by 45% =": calculated, the amount from line 40427 multiplied by 45%."""

NU428_CREDITS_TOTAL_LINE_59 = AmountKind.declare(
    CATALOG, "nu428_credits_total_line_59", non_negative=True
)
"""Nunavut credits total, NU428 line 59 "Line 59: Add lines 56 to 58. =": the non-refundable credits
(line 56) plus the dividend tax credit and the minimum tax carryover."""

NU428_TAX_LINE_60 = AmountKind.declare(CATALOG, "nu428_tax_line_60", non_negative=True)
"""Nunavut tax after the credits, NU428 line 60 "Line 60: Line 55 minus line 59 (if negative, enter
"0") =": the tax before credits less the credits, not below 0."""

NU428_T691_AMOUNT_LINE_61 = AmountKind.declare(
    CATALOG, "nu428_t691_amount_line_61", non_negative=True
)
"""Form T691 amount, NU428 line 61 "Line 61: Amount from line 14 of Part 7 of Form T691 multiplied
by 45% =": the amount from line 14 of Part 7 of Form T691, a record total of the T691's export
(`ca/t691_additional_taxes_for_minimum_tax_carryover_line_14`), 0 for a salary-only caller; the 45%
is applied by the next step."""

NU428_ADDITIONAL_TAX_MINIMUM_TAX_LINE_61 = AmountKind.declare(
    CATALOG, "nu428_additional_tax_minimum_tax_line_61", non_negative=True
)
"""Nunavut additional tax for minimum tax purposes, NU428 line 61 "Line 61: Amount from line 14 of
Part 7 of Form T691 multiplied by 45% =": calculated, the Form T691 amount multiplied by 45%."""

NU428_TAX_LINE_62 = AmountKind.declare(CATALOG, "nu428_tax_line_62", non_negative=True)
"""Nunavut tax with the additional minimum tax, NU428 line 62 "Line 62: Line 60 plus line 61 =":
line 60 plus the additional tax for minimum tax purposes."""

NU428_TERRITORIAL_FOREIGN_TAX_CREDIT_LINE_63 = AmountKind.declare(
    CATALOG, "nu428_territorial_foreign_tax_credit_line_63", non_negative=True
)
"""Territorial foreign tax credit, NU428 line 63 "Line 63: Territorial foreign tax credit (complete
Form T2036)": the amount as the filer gives it, an optional input; a blank input is read as blank,
and the subtraction that reads it reads it as 0."""

NU428_TAX_LINE_64 = AmountKind.declare(CATALOG, "nu428_tax_line_64", non_negative=True)
"""Nunavut tax after the territorial foreign tax credit, NU428 line 64 "Line 64: Line 62 minus line
63 (if negative, enter "0") =": line 62 less the territorial foreign tax credit, not below 0."""

NU428_VOLUNTEER_FIREFIGHTERS_AND_SEARCH_AND_RESCUE_CREDIT_CLAIMED_LINE_65 = CountKind.declare(
    CATALOG,
    "nu428_volunteer_firefighters_and_search_and_rescue_credit_claimed_line_65",
    non_negative=True,
)
"""Volunteer firefighters and search and rescue volunteers credit claimed, NU428 line 65 and line
62290 "Line 65 and line 62290: Tax credit for volunteer firefighters and search and rescue
volunteers Claim $722": the eligibility claim, 1 when the credit is claimed, read as blank when left
out."""

NU428_VOLUNTEER_FIREFIGHTERS_AND_SEARCH_AND_RESCUE_CREDIT_CLAIMED_CHECKED_LINE_65 = (
    CountKind.declare(
        CATALOG,
        "nu428_volunteer_firefighters_and_search_and_rescue_credit_claimed_checked_line_65",
        non_negative=True,
    )
)
"""Volunteer firefighters and search and rescue volunteers credit claim, checked, NU428 line 65: the
claim with a blank read as 0, refused above 1 so the credit cannot be claimed twice."""

VOLUNTEER_FIREFIGHTERS_AND_SEARCH_AND_RESCUE_CREDIT = AmountKind.declare(
    CATALOG, "volunteer_firefighters_and_search_and_rescue_credit", non_negative=True
)
"""Volunteer firefighters and search and rescue volunteers credit, NU428 line 65 "Line 65 and line
62290: Tax credit for volunteer firefighters and search and rescue volunteers Claim $722": the
printed $722, the amount claimed when the filer qualifies."""

NU428_VOLUNTEER_FIREFIGHTERS_AND_SEARCH_AND_RESCUE_CREDIT_LINE_65 = AmountKind.declare(
    CATALOG, "nu428_volunteer_firefighters_and_search_and_rescue_credit_line_65", non_negative=True
)
"""Volunteer firefighters and search and rescue volunteers credit, NU428 line 65 and line 62290: the
printed $722 when the claim is 1, 0 when the claim is blank or 0."""

NU428_NUNAVUT_TAX_LINE_66 = AmountKind.declare(
    CATALOG, "nu428_nunavut_tax_line_66", non_negative=True
)
"""Nunavut tax, NU428 line 66 "Line 66: Line 64 minus line 65 (if negative, enter "0") Enter this
amount on line 42800 of your return. Nunavut tax =": line 64 less the volunteer credit, not below 0;
the tax entered on T1 line 42800."""

AVERAGE_TAX_RATE = AmountKind.declare(CATALOG, "average_tax_rate", non_negative=True)
"""Average tax rate on the take-home basis, the Nunavut return summary's own figure (no form prints
it): the income tax, CPP (Schedule 8 lines 25, 12 and 22) and EI (T2204 line 16) together divided by
the salary (`ca/return_employment_income`), as a fraction, so 0.1598 is 15.98%. Paid credits are
not in it. It is 0 when the salary is 0."""

NUNAVUT_BRACKET_RATE_RETURN = AmountKind.declare(
    CATALOG, "nunavut_bracket_rate_return", non_negative=True
)
"""Nunavut bracket rate, NU428 line 5 "Rate": the printed rate of the column that line 1 falls in
(4%, 7%, 9% or 11.5%), read from NU428 into the return summary."""

NUNAVUT_TAX_AFTER_CREDITS_RETURN = AmountKind.declare(
    CATALOG, "nunavut_tax_after_credits_return", non_negative=True
)
"""Nunavut tax, NU428 line 66 "Line 66: Line 64 minus line 65 (if negative, enter "0")": the one
amount of NU428's export totalled into the return summary's own artifact, the base of the Nunavut
rate gate."""

NUNAVUT_RATE_GATE = AmountKind.declare(CATALOG, "nunavut_rate_gate", non_negative=True)
"""Nunavut rate gate: 0 where the Nunavut tax (NU428 line 66) is 0.00 and 1 where it is at least one
cent, from the `ca-nu/marginal_rate_gate` dataset. A plain figure, not printed on the form."""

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

MARGINAL_NUNAVUT_CREDIT_RATE = AmountKind.declare(
    CATALOG, "marginal_nunavut_credit_rate", non_negative=True
)
"""Nunavut non-refundable tax credit rate, NU428 line 47: the `ca-nu/credit_rate` dataset as it is,
with none of the cent rounding the credit box applies. A rate, not printed as its own figure."""

MARGINAL_NUNAVUT_CONTRIBUTION_CREDIT_RATE = AmountKind.declare(
    CATALOG, "marginal_nunavut_contribution_credit_rate", non_negative=True
)
"""Nunavut credit rate on the CPP base and EI of a further dollar of salary: the credit-earning
contribution rate times the Nunavut credit rate (NU428 line 47 "Nunavut non-refundable tax credit
rate"), the Nunavut tax the contributions take off. An exact product, not printed on the form."""

MARGINAL_NUNAVUT_BRACKET_RATE = AmountKind.declare(
    CATALOG, "marginal_nunavut_bracket_rate", non_negative=True
)
"""Nunavut bracket rate on a further dollar of salary, NU428 line 5 "Rate" times the part left in
the taxable income. An exact product, not printed on the form."""

MARGINAL_NUNAVUT_RATE_AFTER_CREDITS = AmountKind.declare(
    CATALOG, "marginal_nunavut_rate_after_credits", non_negative=True
)
"""Nunavut rate on a further dollar of salary after the CPP base and EI credits, before the age
amount fall and the gate: the bracket rate less the contributions' credit rate. An exact
difference, floored at zero, not printed on the form."""

MARGINAL_AGE_INCOME_OVER_THRESHOLD = AmountKind.declare(
    CATALOG, "marginal_age_income_over_threshold", non_negative=True
)
"""Worksheet NU428 "Line 58080 - Age amount" line 4 "Line 2 minus line 3 (if negative, enter 0)":
the NU428 form's export totalled into the return summary's own artifact, the net income over the
age threshold, the base of the age threshold gate."""

MARGINAL_AGE_AMOUNT_CLAIMED = AmountKind.declare(
    CATALOG, "marginal_age_amount_claimed", non_negative=True
)
"""NU428 line 10 before the printed maximum check (worksheet line 7 times the aged 65 or older
count; 0 for a filer under 65 or with no birth year): the NU428 form's export totalled into the
return summary's own artifact, the base of the age amount gate."""

MARGINAL_AGE_THRESHOLD_GATE = AmountKind.declare(
    CATALOG, "marginal_age_threshold_gate", non_negative=True
)
"""Age threshold gate: 0 where the net income over the age threshold is 0.00 and 1 where it is at
least one cent, from the `ca-nu/marginal_rate_gate` dataset: the age amount is falling only over
its threshold. A plain figure, not printed on the form."""

MARGINAL_AGE_AMOUNT_GATE = AmountKind.declare(
    CATALOG, "marginal_age_amount_gate", non_negative=True
)
"""Age amount gate: 0 where the age amount claimed is 0.00 (a filer under 65, no birth year, or an
amount already reduced to nothing) and 1 where it is at least one cent, from the
`ca-nu/marginal_rate_gate` dataset. A plain figure, not printed on the form."""

MARGINAL_AGE_RATE = AmountKind.declare(CATALOG, "marginal_age_rate", non_negative=True)
"""Age amount reduction rate, Worksheet NU428 "Line 58080 - Age amount" line 5 "Applicable rate
15%": the `ca-nu/age_rate` dataset as it is, the fall of the age amount per dollar of net income
over the threshold. A rate, with the cent rounding of the worksheet's line 6 box left off."""

MARGINAL_AGE_REDUCTION_RATE_OVER_THRESHOLD = AmountKind.declare(
    CATALOG, "marginal_age_reduction_rate_over_threshold", non_negative=True
)
"""The age amount reduction rate where the net income is over the age threshold, 0 at or under it.
An exact product, not printed on the form."""

MARGINAL_AGE_REDUCTION_RATE = AmountKind.declare(
    CATALOG, "marginal_age_reduction_rate", non_negative=True
)
"""Fall of the age amount (NU428 line 10) on a further dollar of net income: the reduction rate
where net income is over the threshold and an age amount is still claimed, 0 otherwise. An exact
product, not printed on the form."""

MARGINAL_AGE_PHASE_DOWN_NET_INCOME_RATE = AmountKind.declare(
    CATALOG, "marginal_age_phase_down_net_income_rate", non_negative=True
)
"""Fall of the age amount on a further dollar of salary: its fall per dollar of net income times
the part of the dollar left in the net income. An exact product, not printed on the form."""

MARGINAL_NUNAVUT_AGE_CREDIT_RATE = AmountKind.declare(
    CATALOG, "marginal_nunavut_age_credit_rate", non_negative=True
)
"""Nunavut tax a further dollar of salary adds through the age amount: the fall of the
age amount times the credit rate (NU428 line 47). An exact product, not printed on the form."""

MARGINAL_NUNAVUT_RATE_BEFORE_GATE = AmountKind.declare(
    CATALOG, "marginal_nunavut_rate_before_gate", non_negative=True
)
"""Nunavut rate on a further dollar of salary after the credits plus the age amount fall, before
the line 66 gate. An exact sum, not printed on the form."""

NUNAVUT_MARGINAL_RATE = AmountKind.declare(CATALOG, "nunavut_marginal_rate", non_negative=True)
"""Nunavut marginal rate on the take-home basis: the Nunavut rate on a further dollar of salary
after the credits plus the age amount fall, where the Nunavut tax (NU428 line 66) is above zero,
and 0 where it is not. Nunavut has no tax reduction. Not printed on the form."""

MARGINAL_TAX_RATE = AmountKind.declare(CATALOG, "marginal_tax_rate", non_negative=True)
"""Marginal tax rate on the take-home basis: the change in the T1 line 43500 income tax, the CPP
and the EI (T2204 line 16) per further dollar of salary, the sum of the federal marginal rate, the
Nunavut marginal rate and the contribution rate (NU428 and T4127 print no surtax, health premium or
low-income reduction), on the return summary. Calculated from the forms' rates, not printed on the
form."""

MARGINAL_NORTHERN_DEDUCTION_RATE = AmountKind.declare(
    CATALOG, "marginal_northern_deduction_rate", non_negative=True
)
"""Fall in the taxable income per further dollar of salary through the Northern residents
deduction (T2222 line 13, T1 line 25500): 20% of the part of the dollar left in the net income
while the 20% limit of T2222 line 12 binds, otherwise 0. The federal form's export
`ca/take_home_marginal_rates_northern_residents.marginal_northern_deduction_rate`, totalled
into the return summary's own artifact. Not printed on the form."""

MARGINAL_FEDERAL_BRACKET_COLUMN_RATE = AmountKind.declare(
    CATALOG, "marginal_federal_bracket_column_rate", non_negative=True
)
"""Federal bracket rate of the column the taxable income falls in (T1 line 42900 bracket table).
The federal form's export `ca/take_home_marginal_rates.marginal_federal_bracket_column_rate`,
totalled into the return summary's own artifact. Not printed on the form."""

MARGINAL_FEDERAL_GATE = AmountKind.declare(CATALOG, "marginal_federal_gate", non_negative=True)
"""Federal gate: 0 where the basic federal tax (T1 line 42900) is 0.00 and 1 where it is at least
one cent. The federal form's export `ca/take_home_marginal_rates.marginal_federal_gate`,
totalled into the return summary's own artifact. Not printed on the form."""

MARGINAL_NUNAVUT_NORTHERN_DEDUCTION_SLOPE = AmountKind.declare(
    CATALOG, "marginal_nunavut_northern_deduction_slope", non_negative=True
)
"""Nunavut tax a further dollar of salary no longer pays because the Northern residents deduction
rises with it: NU428 line 5 "Rate" times the fall in taxable income per dollar through the
deduction. An exact product, not printed on the form."""

MARGINAL_NUNAVUT_BRACKET_RATE_AFTER_DEDUCTION = AmountKind.declare(
    CATALOG, "marginal_nunavut_bracket_rate_after_deduction", non_negative=True
)
"""Nunavut bracket rate on a further dollar of salary after the Northern residents deduction's
slope, before the CPP base and EI credits. An exact difference, floored at zero, not printed
on the form."""

MARGINAL_FEDERAL_NORTHERN_DEDUCTION_COLUMN_SLOPE = AmountKind.declare(
    CATALOG, "marginal_federal_northern_deduction_column_slope", non_negative=True
)
"""Federal bracket column rate times the fall in taxable income per further dollar through the
Northern residents deduction, before the federal gate. An exact product, not printed on the
form."""

MARGINAL_FEDERAL_NORTHERN_DEDUCTION_SLOPE = AmountKind.declare(
    CATALOG, "marginal_federal_northern_deduction_slope", non_negative=True
)
"""Federal tax a further dollar of salary no longer pays because of the Northern residents
deduction, counted only where the basic federal tax is above zero. An exact product, not
printed on the form."""

MARGINAL_FEDERAL_RATE_AFTER_DEDUCTION = AmountKind.declare(
    CATALOG, "marginal_federal_rate_after_deduction", non_negative=True
)
"""Federal marginal rate on the take-home basis after the Northern residents deduction's slope.
An exact difference, floored at zero, not printed on the form."""
