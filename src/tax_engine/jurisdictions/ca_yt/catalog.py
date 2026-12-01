"""The Yukon artifact catalog: Yukon's own kinds, named from the Yukon forms.

Amounts are `Decimal`, non-negative unless the form prints no floor. Federal kinds come from
`tax_engine.jurisdictions.ca.catalog`; identifiers are stable.
"""

from __future__ import annotations

from tax_engine.domain.artifact import ArtifactCatalog
from tax_engine.domain.kinds import AmountKind
from tax_engine.domain.registry import Namespace
from tax_engine.jurisdictions.ca_yt import NAMESPACE

CATALOG = ArtifactCatalog(Namespace(NAMESPACE))

YT428_BASIC_PERSONAL_AMOUNT_LINE_9 = AmountKind.declare(
    CATALOG, "yt428_basic_personal_amount_line_9", non_negative=True
)
"""Basic personal amount, YT428 line 9 and line 58040: a copy of T1 line 30000 (maximum $16,129),
read as the total of the records
`ca/t1_personal_amounts_copied_by_provinces.basic_personal_amount`."""


YT428_AGE_AMOUNT_LINE_10 = AmountKind.declare(
    CATALOG, "yt428_age_amount_line_10", non_negative=True
)
"""Age amount (amount from line 30100 of your return) (maximum $9,028), YT428 line 10 "Line 10 and
line 58080: Age amount (amount from line 30100 of your return) (maximum $9,028)": the amount as
the filer gives it, an optional input; a blank input is read as blank."""


YT428_SPOUSE_OR_COMMON_LAW_PARTNER_AMOUNT_LINE_11 = AmountKind.declare(
    CATALOG, "yt428_spouse_or_common_law_partner_amount_line_11", non_negative=True
)
"""Spouse or common-law partner amount (amount from line 30300 of your return), YT428 line 11 "Line
11 and line 58120: Spouse or common-law partner amount (amount from line 30300 of your return)":
the amount as the filer gives it, an optional input; a blank input is read as blank."""


YT428_ELIGIBLE_DEPENDANT_AMOUNT_LINE_12 = AmountKind.declare(
    CATALOG, "yt428_eligible_dependant_amount_line_12", non_negative=True
)
"""Amount for an eligible dependant (amount from line 30400 of your return), YT428 line 12 "Line 12
and line 58160: Amount for an eligible dependant (amount from line 30400 of your return)": the
amount as the filer gives it, an optional input; a blank input is read as blank."""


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
