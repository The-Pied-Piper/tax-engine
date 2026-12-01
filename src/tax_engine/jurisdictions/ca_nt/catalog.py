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

NT428_SPOUSE_OR_COMMON_LAW_PARTNER_AMOUNT_LINE_13 = AmountKind.declare(
    CATALOG, "nt428_spouse_or_common_law_partner_amount_line_13", non_negative=True
)
"""Spouse or common-law partner amount, NT428 line 13 "Line 13 and line 58120: Line 11 minus line 12
(if negative, enter "0")": the claim as the filer gives it, an optional input; a blank input is
read as blank."""

NT428_ELIGIBLE_DEPENDANT_AMOUNT_LINE_16 = AmountKind.declare(
    CATALOG, "nt428_eligible_dependant_amount_line_16", non_negative=True
)
"""Amount for an eligible dependant, NT428 line 16 "Line 16 and line 58160: Line 14 minus line 15
(if negative, enter "0")": the claim as the filer gives it, an optional input; a blank input is
read as blank."""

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
amount plus the age amount and the optional lines 13, 16 and 17, each read as 0 when blank."""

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
