"""The Manitoba artifact catalog: Manitoba's own kinds, named from the Manitoba forms.

Amounts are `Decimal`, non-negative unless the form prints no floor. Federal kinds come from
`tax_engine.jurisdictions.ca.catalog`; identifiers are stable.
"""

from __future__ import annotations

from tax_engine.domain.artifact import ArtifactCatalog
from tax_engine.domain.kinds import AmountKind, CountKind, RecordListKind
from tax_engine.domain.registry import Namespace
from tax_engine.jurisdictions.ca_mb import NAMESPACE

CATALOG = ArtifactCatalog(Namespace(NAMESPACE))

MB428_TAX_ON_TAXABLE_INCOME_LINE_8 = AmountKind.declare(
    CATALOG, "mb428_tax_on_taxable_income_line_8", non_negative=True
)
"""Manitoba tax on taxable income, MB428 line 8 "Line 6 plus line 7 Manitoba tax on taxable income
=": line 6 plus line 7 of the column that line 1 falls in, read by line 58 on the tax form."""

MB428_BASIC_PERSONAL_AMOUNT_LINE_9 = AmountKind.declare(
    CATALOG, "mb428_basic_personal_amount_line_9", non_negative=True
)
"""Basic personal amount, MB428 line 9 and line 58040 "Basic personal amount (use Worksheet MB428)":
the amount of Worksheet MB428 line 9, which says to enter it on line 58040."""

SPOUSE_AMOUNT_BASE = AmountKind.declare(CATALOG, "spouse_amount_base", non_negative=True)
"""Base amount, MB428 line 11 "Base amount 9,134.00": the printed figure the partner's net income
is taken off, claimed whole (`parameters/spouse_amount_base`)."""

MB428_SPOUSE_NET_INCOME_LINE_12 = AmountKind.declare(
    CATALOG, "mb428_spouse_net_income_line_12", non_negative=False
)
"""Spouse's or common-law partner's net income, MB428 line 12 "Your spouse's or common-law
partner's net income from line 23600 of their return": a copy of Schedule 5 line 4, the one input
for that figure. Signed because the form prints no floor; blank where no figure is given."""

MB428_SPOUSE_NET_INCOME_LINE_12_NOT_BELOW_ZERO = AmountKind.declare(
    CATALOG, "mb428_spouse_net_income_line_12_not_below_zero", non_negative=True
)
"""Net income of the spouse or common-law partner as line 23600 of their return prints it ("if
negative, enter 0"): `mb428_spouse_net_income_line_12` with a negative figure taken as 0; blank
where no figure is given, which is no claim. Not a line of the form."""

MB428_SPOUSE_AMOUNT_LINE_13 = AmountKind.declare(
    CATALOG, "mb428_spouse_amount_line_13", non_negative=True
)
"""Spouse or common-law partner amount, MB428 line 13 (line 58120) "Line 11 minus line 12 (if
negative, enter "0")": line 11 less line 12, not below zero; blank where no partner net income is
given, which is no claim. A part of line 18; Schedule MB428-A line 2 reads it."""

ELIGIBLE_DEPENDANT_AMOUNT_BASE = AmountKind.declare(
    CATALOG, "eligible_dependant_amount_base", non_negative=True
)
"""Base amount, MB428 line 14 "Base amount 9,134.00": the printed figure the dependant's net income
is taken off, claimed whole (`parameters/eligible_dependant_amount_base`)."""

MB428_ELIGIBLE_DEPENDANT_NET_INCOME_LINE_15 = AmountKind.declare(
    CATALOG, "mb428_eligible_dependant_net_income_line_15", non_negative=False
)
"""Eligible dependant's net income, MB428 line 15 "Your eligible dependant's net income from line
23600 of their return": a copy of Schedule 5 line 30400 line 4, the one input for that figure.
Signed because the form prints no floor; blank where no figure is given."""

MB428_ELIGIBLE_DEPENDANT_NET_INCOME_LINE_15_NOT_BELOW_ZERO = AmountKind.declare(
    CATALOG, "mb428_eligible_dependant_net_income_line_15_not_below_zero", non_negative=True
)
"""Net income of the eligible dependant as line 23600 of their return prints it ("if negative, enter
0"): `mb428_eligible_dependant_net_income_line_15` with a negative figure taken as 0; blank where
no figure is given, which is no claim. Not a line of the form."""

MB428_ELIGIBLE_DEPENDANT_AMOUNT_LINE_16 = AmountKind.declare(
    CATALOG, "mb428_eligible_dependant_amount_line_16", non_negative=True
)
"""Amount for an eligible dependant, MB428 line 16 (line 58160) "Line 14 minus line 15 (if negative,
enter "0")": line 14 less line 15, not below zero; blank where no dependant net income is given,
which is no claim. A part of line 18; Schedule MB428-A line 3 and MB479 line 13 read it."""

MB428_CREDITS_SUBTOTAL_LINE_18 = AmountKind.declare(
    CATALOG, "mb428_credits_subtotal_line_18", non_negative=True
)
"""Credits subtotal, MB428 line 18 "Line 18: Add lines 9, 10, 13, 16, and 17. = ^": the basic
personal amount, line 9, the age amount, line 10 (0.00 unless the filer was born in 1960 or
earlier), the spouse or common-law partner amount, line 13, and the amount for an eligible
dependant, line 16 (each 0 where no net income is given), are summed here; the filer has no infirm
dependant amount (line 17)."""

MB428_AGE_65_OR_OLDER = CountKind.declare(CATALOG, "mb428_age_65_or_older", non_negative=True)
"""Aged 65 or older at the end of the year as Form MB428 line 10 reads it:
the T1's `ca/age_65_or_older` (worked out once there from the year of birth), taken from the
export of `ca/t1_lines_copied_by_provinces` by `core/first_record_count`: 1 or 0, blank when the
year is blank."""

MB428_A_AGE_65_OR_OLDER = CountKind.declare(CATALOG, "mb428_a_age_65_or_older", non_negative=True)
"""Aged 65 or older at the end of the year as Schedule MB428-A line 4 reads it:
the T1's `ca/age_65_or_older` (worked out once there from the year of birth), taken from the
export of `ca/t1_lines_copied_by_provinces` by `core/first_record_count`: 1 or 0, blank when the
year is blank."""

MB479_AGE_65_OR_OLDER = CountKind.declare(CATALOG, "mb479_age_65_or_older", non_negative=True)
"""Aged 65 or older at the end of the year as Form MB479 line 8 reads it:
the T1's `ca/age_65_or_older` (worked out once there from the year of birth), taken from the
export of `ca/t1_lines_copied_by_provinces` by `core/first_record_count`: 1 or 0, blank when the
year is blank."""

WORKSHEET_MB428_AGE_AMOUNT_MAXIMUM_LINE_1 = AmountKind.declare(
    CATALOG, "worksheet_mb428_age_amount_maximum_line_1", non_negative=True
)
"""Worksheet MB428 age amount line 1 "Maximum amount 3,728.00"."""

WORKSHEET_MB428_AGE_AMOUNT_NET_INCOME_LINE_2 = AmountKind.declare(
    CATALOG, "worksheet_mb428_age_amount_net_income_line_2", non_negative=True
)
"""Worksheet MB428 age amount line 2 "Amount from line 23600 of your return"."""

WORKSHEET_MB428_AGE_AMOUNT_INCOME_THRESHOLD_LINE_3 = AmountKind.declare(
    CATALOG, "worksheet_mb428_age_amount_income_threshold_line_3", non_negative=True
)
"""Worksheet MB428 age amount line 3 "Income threshold 27,749.00"."""

WORKSHEET_MB428_AGE_AMOUNT_LINE_4 = AmountKind.declare(
    CATALOG, "worksheet_mb428_age_amount_line_4", non_negative=True
)
"""Worksheet MB428 age amount line 4 "Line 2 minus line 3 (if negative, enter \"0\")"."""

WORKSHEET_MB428_AGE_AMOUNT_LINE_6 = AmountKind.declare(
    CATALOG, "worksheet_mb428_age_amount_line_6", non_negative=True
)
"""Worksheet MB428 age amount line 6 "Line 4 multiplied by the percentage from line 5"."""

WORKSHEET_MB428_AGE_AMOUNT_LINE_7 = AmountKind.declare(
    CATALOG, "worksheet_mb428_age_amount_line_7", non_negative=True
)
"""Worksheet MB428 age amount line 7 "Line 1 minus line 6 (if negative, enter \"0\")": the
amount for MB428 line 10 when the filer was born in 1960 or earlier."""

MB428_AGE_AMOUNT_UPPER_LIMIT = AmountKind.declare(
    CATALOG, "mb428_age_amount_upper_limit", non_negative=True
)
"""Upper income limit of the age amount, Worksheet MB428 "Line 58080 - Age amount": "$52,602 or
more, enter \"0\"", the printed limit, from the `ca-mb/age_amount_upper_limit` dataset. Not a line
of the form."""

MB428_NET_INCOME_UNDER_AGE_AMOUNT_UPPER_LIMIT = AmountKind.declare(
    CATALOG, "mb428_net_income_under_age_amount_upper_limit", non_negative=True
)
"""The age amount upper income limit less net income (worksheet line 2), not below 0: above 0
exactly when net income is less than the limit. Not a line of the form."""

MB428_AGE_AMOUNT_UPPER_LIMIT_GATE = AmountKind.declare(
    CATALOG, "mb428_age_amount_upper_limit_gate", non_negative=True
)
"""Switch of the age amount's upper income limit, 0 or 1, from the
`ca-mb/age_amount_upper_limit_gate` dataset. Not a CRA figure and not a line of the form."""

WORKSHEET_MB428_AGE_AMOUNT_GATED_LINE_7 = AmountKind.declare(
    CATALOG, "worksheet_mb428_age_amount_gated_line_7", non_negative=True
)
"""Worksheet MB428 age amount line 7 after the printed "$52,602 or more, enter \"0\"": line 7 times
the upper limit gate. Not a line of the form."""

MB428_AGE_AMOUNT_CLAIMED_LINE_10 = AmountKind.declare(
    CATALOG, "mb428_age_amount_claimed_line_10", non_negative=True
)
"""MB428 line 10: worksheet line 7 when born in 1960 or earlier, 0.00 otherwise, before the check
against the printed maximum."""

MB428_AGE_AMOUNT_LINE_10 = AmountKind.declare(
    CATALOG, "mb428_age_amount_line_10", non_negative=True
)
"""MB428 line 10 and line 58080 "Age amount (if you were born in 1960 or earlier) (use Worksheet
MB428) (maximum $3,728)": worksheet line 7 when born in 1960 or earlier, 0.00 otherwise."""

MB428_CPP_CONTRIBUTIONS_LINE_19 = AmountKind.declare(
    CATALOG, "mb428_cpp_contributions_line_19", non_negative=True
)
"""CPP or QPP contributions, MB428 line 19 and line 58240 "Amount from line 30800 of your return": a
copy of Schedule 8 line 25, the CPP base contributions on the return."""

MB428_PENSION_INCOME_AMOUNT = AmountKind.declare(
    CATALOG, "mb428_pension_income_amount", non_negative=True
)
"""Pension income amount, MB428 line 31 "Line 31 and line 58360: Pension income amount (maximum
$1,000)": the amount the filer claims, a caller input that is read as blank when left out; the
line 31 step checks it against the printed maximum."""

MB428_PENSION_INCOME_AMOUNT_MAXIMUM = AmountKind.declare(
    CATALOG, "mb428_pension_income_amount_maximum", non_negative=True
)
"""Pension income amount maximum, printed on MB428 line 31 "(maximum $1,000)": the printed
maximum, from the `ca-mb/pension_income_amount_maximum` dataset; the bound line 31 cannot pass."""

MB428_PENSION_INCOME_AMOUNT_LINE_31 = AmountKind.declare(
    CATALOG, "mb428_pension_income_amount_line_31", non_negative=True
)
"""Pension income amount, MB428 line 31 "Line 31 and line 58360: Pension income amount (maximum
$1,000)": the entered amount, passed on unchanged when it is at most the printed maximum, blank when
left out; above the maximum it is refused, not capped."""

MB428_MEDICAL_EXPENSES_LINE_43 = AmountKind.declare(
    CATALOG, "mb428_medical_expenses_line_43", non_negative=True
)
"""Medical expenses, MB428 line 43 (line 58689) "Amount from line 33099 of your return": a record
total of the T1's export (`ca/medical_expenses_line_33099`), 0 for a salary-only caller."""

MB428_NET_INCOME_LINE_44 = AmountKind.declare(
    CATALOG, "mb428_net_income_line_44", non_negative=True
)
"""Net income, MB428 line 44 "Amount from line 23600 of your return": the T1 net income, read from
the T1 taxable income form."""

MB428_MEDICAL_EXPENSES_RATE_AMOUNT_LINE_46 = AmountKind.declare(
    CATALOG, "mb428_medical_expenses_rate_amount_line_46", non_negative=True
)
"""Medical expenses threshold, MB428 line 46 "Line 44 multiplied by the percentage from line 45 =":
line 44 times the 3% of line 45."""

MB428_MEDICAL_EXPENSES_LIMITED_AMOUNT_LINE_47 = AmountKind.declare(
    CATALOG, "mb428_medical_expenses_limited_amount_line_47", non_negative=True
)
"""Medical expenses threshold, limited, MB428 line 47 "Enter whichever is less: $1,728 or the amount
from line 46.": the lesser of the printed ceiling and line 46."""

MB428_MEDICAL_EXPENSES_OVER_LIMIT_LINE_48 = AmountKind.declare(
    CATALOG, "mb428_medical_expenses_over_limit_line_48", non_negative=True
)
"""Medical expenses over the limit, MB428 line 48 "Line 43 minus line 47 (if negative, enter "0")
=": line 43 minus line 47, never below 0; a blank line 43 is read as 0."""

MB428_OTHER_DEPENDANTS_MEDICAL_EXPENSES_LINE_49 = AmountKind.declare(
    CATALOG, "mb428_other_dependants_medical_expenses_line_49", non_negative=True
)
"""Allowable amount of medical expenses for other dependants, MB428 line 49 (line 58729) "(use
Worksheet MB428)": the total of Worksheet MB428 line 4 of the section "Line 58729", which says to
enter it on line 58729 of Form MB428; 0 when the filer lists no other dependant."""

WORKSHEET_MB428_OTHER_DEPENDANTS_LINE_1 = AmountKind.declare(
    CATALOG, "worksheet_mb428_other_dependants_medical_expenses_line_1", non_negative=True
)
"""Medical expenses for other dependant, Worksheet MB428 (CRA 5007-D) section "Line 58729", line 1
"Medical expenses for other dependant": the amount the filer enters for each dependant, a field of
each record of `ca-mb/worksheet_mb428_other_dependants`."""

WORKSHEET_MB428_OTHER_DEPENDANTS_LINE_2 = AmountKind.declare(
    CATALOG, "worksheet_mb428_other_dependants_medical_expenses_line_2", non_negative=True
)
"""Amount from line 47 of the dependant's Form MB428, Worksheet MB428 section "Line 58729", line 2
"Enter the amount from line 47 of the dependant's Form MB428.": the amount the filer enters for
each dependant (another person's return), blank when left out; a field of each record of
`ca-mb/worksheet_mb428_other_dependants`."""

WORKSHEET_MB428_OTHER_DEPENDANTS_LINE_3 = AmountKind.declare(
    CATALOG, "worksheet_mb428_other_dependants_medical_expenses_line_3", non_negative=True
)
"""Line 1 minus line 2 for one dependant, Worksheet MB428 section "Line 58729", line 3 "Line 1 minus
line 2 (if negative, enter "0")": never below 0, the export of the column form."""

WORKSHEET_MB428_OTHER_DEPENDANTS = RecordListKind.declare(
    CATALOG,
    "worksheet_mb428_other_dependants",
    fields=(WORKSHEET_MB428_OTHER_DEPENDANTS_LINE_1, WORKSHEET_MB428_OTHER_DEPENDANTS_LINE_2),
)
"""Dependants of Worksheet MB428 section "Line 58729", lines 1 and 2: a starting list with one
record for each dependant ("Complete one column for each dependant"), holding line 1 and line 2.
The column form `ca-mb/worksheet_mb428_other_dependants` runs once for each record."""

WORKSHEET_MB428_OTHER_DEPENDANTS_LINE_4 = AmountKind.declare(
    CATALOG, "worksheet_mb428_other_dependants_medical_expenses_line_4", non_negative=True
)
"""Total of the dependants' line 3, Worksheet MB428 section "Line 58729", line 4 "Add the amounts
from line 3 for columns 1, 2, and 3 (and others, if any). Enter this amount on line 58729 of your
Form MB428.": the total of the column form's line 3 over its records, 0 with no dependant."""

MB428_MEDICAL_EXPENSES_LINE_50 = AmountKind.declare(
    CATALOG, "mb428_medical_expenses_line_50", non_negative=True
)
"""Medical expenses, MB428 line 50 (line 58769) "Line 48 plus line 49 =": line 48 plus line 49
(a blank line 49 is read as 0), read by line 51."""

MB428_DONATIONS_AMOUNT_LINE_54 = AmountKind.declare(
    CATALOG, "mb428_donations_amount_line_54", non_negative=True
)
"""Donations amount, MB428 line 54 box A "Amount from line 13 of your federal Schedule 9": the
amount, a record total of Schedule 9's export
(`ca/schedule_9.donations_and_gifts_line_13`), 0 for a salary-only caller."""

MB428_DONATIONS_CREDIT_AT_RATE_LINE_54 = AmountKind.declare(
    CATALOG, "mb428_donations_credit_at_rate_line_54", non_negative=True
)
"""Donations credit at 10.8%, MB428 line 54 box B "Amount from line 13 of your federal Schedule 9
multiplied by 10.8% =": the Schedule 9 amount times 10.8%; a blank amount is read as 0."""

MB428_DONATIONS_AMOUNT_LINE_55 = AmountKind.declare(
    CATALOG, "mb428_donations_amount_line_55", non_negative=True
)
"""Donations amount, MB428 line 55 box A "Amount from line 14 of your federal Schedule 9": the
amount, a record total of Schedule 9's export
(`ca/schedule_9.donations_and_gifts_line_14`), 0 for a salary-only caller."""

MB428_DONATIONS_CREDIT_AT_RATE_LINE_55 = AmountKind.declare(
    CATALOG, "mb428_donations_credit_at_rate_line_55", non_negative=True
)
"""Donations credit at 17.4%, MB428 line 55 box B "Amount from line 14 of your federal Schedule 9
multiplied by 17.4% =": the Schedule 9 amount times 17.4%; a blank amount is read as 0."""

MB428_DONATIONS_CREDIT_LINE_56 = AmountKind.declare(
    CATALOG, "mb428_donations_credit_line_56", non_negative=True
)
"""Donations and gifts credit, MB428 line 56 (line 58969) "Line 56 and line 58969: Line 54 plus line
55 =": line 54 plus line 55, read by line 57."""

MB428_NON_REFUNDABLE_CREDITS_LINE_57 = AmountKind.declare(
    CATALOG, "mb428_non_refundable_credits_line_57", non_negative=True
)
"""Manitoba non-refundable tax credits, MB428 line 57 "Line 57 and line 61500: Line 53 plus line 56
Enter this amount on line 61. Manitoba non-refundable tax credits =": line 53 plus line 56, read by
line 61 on the tax form."""

MB428_MANITOBA_TAX_ON_TAXABLE_INCOME_LINE_58 = AmountKind.declare(
    CATALOG, "mb428_manitoba_tax_on_taxable_income_line_58", non_negative=True
)
"""Manitoba tax on taxable income, MB428 line 58 "Line 58: Manitoba tax on taxable income from
line 8": line 8 of the Manitoba tax form's Part A, read across the forms."""

MB428_TAX_ON_SPLIT_INCOME_LINE_59 = AmountKind.declare(
    CATALOG, "mb428_tax_on_split_income_line_59", non_negative=True
)
"""Manitoba tax on split income, MB428 line 59 (line 61510) "Line 59 and line 61510: Manitoba tax on
split income (complete Form T1206)": a caller input, read as blank when left out; line 60 reads
it."""

MB428_TAX_BEFORE_CREDITS_LINE_60 = AmountKind.declare(
    CATALOG, "mb428_tax_before_credits_line_60", non_negative=True
)
"""MB428 line 60 "Line 60: Line 58 plus line 59 =": the sum of line 58 and line 59, where a blank
line 59 is read as 0."""

MB428_NON_REFUNDABLE_CREDITS_LINE_61 = AmountKind.declare(
    CATALOG, "mb428_non_refundable_credits_line_61", non_negative=True
)
"""Manitoba non-refundable tax credits, MB428 line 61 "Line 61: Manitoba non-refundable tax credits
from line 57 ^": line 57 of the credits form, read across the forms."""

MB428_MINIMUM_TAX_CARRYOVER_AMOUNT_LINE_63 = AmountKind.declare(
    CATALOG, "mb428_minimum_tax_carryover_amount_line_63", non_negative=True
)
"""Minimum tax carryover amount, MB428 line 63 (line 40427) "Line 63 and line 61540: Amount from
line 40427 of your return": a record total of the T1's export
(`ca/minimum_tax_carryover_line_40427`), 0 for a salary-only caller; the carryover credit step reads
it."""

MB428_MINIMUM_TAX_CARRYOVER_LINE_63 = AmountKind.declare(
    CATALOG, "mb428_minimum_tax_carryover_line_63", non_negative=True
)
"""Manitoba minimum tax carryover, MB428 line 63 and line 61540 "Amount from line 40427 of your
return multiplied by 50% =": calculated, the amount from line 40427 multiplied by 50%."""

MB428_CREDITS_TOTAL_LINE_64 = AmountKind.declare(
    CATALOG, "mb428_credits_total_line_64", non_negative=True
)
"""Total credits, MB428 line 64 "Line 64: Add lines 61 to 63. =": calculated, lines 61 to 63 added
(line 62 read as 0 when left blank)."""

MB428_TAX_AFTER_CREDITS_LINE_65 = AmountKind.declare(
    CATALOG, "mb428_tax_after_credits_line_65", non_negative=True
)
"""Manitoba tax after credits, MB428 line 65 "Line 65: Line 60 minus line 64 (if negative, enter
"0") =": calculated, line 60 less line 64, not below 0."""

MB428_ADDITIONAL_TAX_MINIMUM_TAX_LINE_66 = AmountKind.declare(
    CATALOG, "mb428_additional_tax_minimum_tax_line_66", non_negative=True
)
"""Manitoba additional tax for minimum tax purposes, MB428 line 66 "Line 66: Form T691: line 1 minus
line 2 of Part 7 multiplied by 50% =": calculated, the Form T691 amount multiplied by 50%."""

MB428_TAX_LINE_67 = AmountKind.declare(CATALOG, "mb428_tax_line_67", non_negative=True)
"""Manitoba tax, MB428 line 67 "Line 67: Line 65 plus line 66 =": calculated, line 65 plus line
66."""

MB428_TAX_LINE_70 = AmountKind.declare(CATALOG, "mb428_tax_line_70", non_negative=True)
"""Manitoba tax, MB428 line 70 "Line 70: Line 67 minus line 69 (if negative, enter "0") =":
calculated, line 67 less line 69 (line 69 read as 0 when blank), not below 0."""

MB428_TAX_LINE_72 = AmountKind.declare(CATALOG, "mb428_tax_line_72", non_negative=True)
"""Manitoba tax, MB428 line 72 "Line 72: Line 70 minus line 71 (if negative, enter "0") =":
calculated, line 70 less line 71 (line 71 read as 0 when blank), not below 0."""

MB428_TAX_LINE_74 = AmountKind.declare(CATALOG, "mb428_tax_line_74", non_negative=True)
"""Manitoba tax, MB428 line 74 "Line 74: Line 72 minus line 73 (if negative, enter "0") =":
calculated, line 72 less line 73 (line 73 read as 0 when blank), not below 0."""

MB428_TAX_LINE_76 = AmountKind.declare(CATALOG, "mb428_tax_line_76", non_negative=True)
"""Manitoba tax, MB428 line 76 "Line 76: Line 74 minus line 75 (if negative, enter "0") =":
calculated, line 74 less line 75 (line 75 read as 0 when blank), not below 0."""

WORKSHEET_MB428_BASIC_PERSONAL_AMOUNT_LINE_9 = AmountKind.declare(
    CATALOG, "worksheet_mb428_basic_personal_amount_line_9", non_negative=True
)
"""Manitoba basic personal amount, Worksheet MB428 line 9 "Line 9: Line 1 minus line 8 (if negative,
enter "0") Enter this amount on line 58040 of your Form MB428.": the basic personal amount entered
on line 58040 of Form MB428."""

MB479_MANITOBA_CREDITS_LINE_81 = AmountKind.declare(
    CATALOG, "mb479_manitoba_credits_line_81", non_negative=True
)
"""Manitoba credits, MB479 line 81 "Add lines 78 to 80. Enter this amount on line 47900 of your
return.": the Manitoba credits, entered on T1 line 47900."""

MB428_DIVIDEND_TAX_CREDIT_LINE_62 = AmountKind.declare(
    CATALOG, "mb428_dividend_tax_credit_line_62", non_negative=True
)
"""Manitoba dividend tax credit, MB428 line 62 (line 61520) "Line 62 and line 61520: Manitoba
dividend tax credit (use Worksheet MB428)": computed from Worksheet MB428 (5007-D), the sum of its
line 1 and line 2 over the T1 lines 12000 and 12010. A caller who gives neither line has a credit of
0.00."""

MB428_DIVIDEND_TAX_CREDIT_WORKSHEET_LINE_A = AmountKind.declare(
    CATALOG, "mb428_dividend_tax_credit_worksheet_line_a", non_negative=True
)
"""Manitoba dividend tax credit worksheet, MB428 line 62 (Worksheet MB428, 5007-D), Line A "Amount
from line 12000 of your return": the T1 line 12000 total."""

MB428_DIVIDEND_TAX_CREDIT_WORKSHEET_LINE_B = AmountKind.declare(
    CATALOG, "mb428_dividend_tax_credit_worksheet_line_b", non_negative=True
)
"""Manitoba dividend tax credit worksheet, MB428 line 62 (Worksheet MB428, 5007-D), Line B "Amount
from line 12010 of your return": the T1 line 12010 total."""

MB428_DIVIDEND_TAX_CREDIT_WORKSHEET_LINE_1 = AmountKind.declare(
    CATALOG, "mb428_dividend_tax_credit_worksheet_line_1", non_negative=True
)
"""Manitoba dividend tax credit worksheet, MB428 line 62 (Worksheet MB428, 5007-D), Line 1 "Amount
from line 12010 of your return Line B multiplied by 0.7835% =": line B at the first printed rate,
rounded half-up to the cent."""

MB428_DIVIDEND_TAX_CREDIT_WORKSHEET_LINE_C = AmountKind.declare(
    CATALOG, "mb428_dividend_tax_credit_worksheet_line_c", non_negative=True
)
"""Manitoba dividend tax credit worksheet, MB428 line 62 (Worksheet MB428, 5007-D), Line C "Amount A
minus amount B": line A less line B."""

MB428_DIVIDEND_TAX_CREDIT_WORKSHEET_LINE_2 = AmountKind.declare(
    CATALOG, "mb428_dividend_tax_credit_worksheet_line_2", non_negative=True
)
"""Manitoba dividend tax credit worksheet, MB428 line 62 (Worksheet MB428, 5007-D), Line 2 "Amount A
minus amount B Line C = multiplied by 8% =": line C at the second printed rate, rounded half-up to
the cent."""

MB428_POLITICAL_CONTRIBUTION_TAX_CREDIT_LINE_69 = AmountKind.declare(
    CATALOG, "mb428_political_contribution_tax_credit_line_69", non_negative=True
)
"""Manitoba political contribution tax credit, MB428 line 69 "Line 69: Manitoba political
contribution tax credit (use Worksheet MB428) (maximum $1,000)": a caller input, read as blank
when left out."""

MB428_LABOUR_SPONSORED_FUNDS_CREDIT_LINE_71 = AmountKind.declare(
    CATALOG, "mb428_labour_sponsored_funds_credit_line_71", non_negative=True
)
"""Labour-sponsored funds tax credit, MB428 line 71 (line 60800) "Enter your labour-sponsored funds
tax credit from Slip T2C (MAN.).": a caller input, read as blank when left out."""

MB428_PROVINCIAL_FOREIGN_TAX_CREDIT_LINE_73 = AmountKind.declare(
    CATALOG, "mb428_provincial_foreign_tax_credit_line_73", non_negative=True
)
"""Provincial foreign tax credit, MB428 line 73 "Line 73: Provincial foreign tax credit (complete
Form T2036)": a caller input, read as blank when left out."""

MB428_COMMUNITY_ENTERPRISE_DEVELOPMENT_TAX_CREDIT_LINE_75 = AmountKind.declare(
    CATALOG, "mb428_community_enterprise_development_tax_credit_line_75", non_negative=True
)
"""Manitoba community enterprise development tax credit, MB428 line 75 "Line 75 and line 60830:
Manitoba community enterprise development tax credit (complete Form T1256)": a caller input, read
as blank when left out."""

MB428_VENTURE_CAPITAL_CREDIT = AmountKind.declare(
    CATALOG, "mb428_venture_capital_credit", non_negative=True
)
"""Manitoba small business venture capital tax credit for individuals, MB428 line 77 "Line 77 and
line 60850: Manitoba small business venture capital tax credit for individuals (complete Form
T1256-1) (maximum $120,000)": the amount the filer claims, a caller input that is read as blank when
left out; the line 77 step checks it against the printed maximum."""

MB428_VENTURE_CAPITAL_CREDIT_MAXIMUM = AmountKind.declare(
    CATALOG, "mb428_venture_capital_credit_maximum", non_negative=True
)
"""Venture capital credit maximum, printed on MB428 line 77 "(maximum $120,000)": the printed
maximum, from the `ca-mb/venture_capital_credit_maximum` dataset; the bound line 77 cannot pass."""

MB428_VENTURE_CAPITAL_CREDIT_LINE_77 = AmountKind.declare(
    CATALOG, "mb428_venture_capital_credit_line_77", non_negative=True
)
"""Manitoba small business venture capital tax credit for individuals, MB428 line 77 "Line 77 and
line 60850: Manitoba small business venture capital tax credit for individuals (complete Form
T1256-1) (maximum $120,000)": the entered amount, passed on unchanged when it is at most the printed
maximum, blank when left out; above the maximum it is refused, not capped."""

MB428_TAX_LINE_78 = AmountKind.declare(CATALOG, "mb428_tax_line_78", non_negative=True)
"""Manitoba tax, MB428 line 78 "Line 78: Line 76 minus line 77 (if negative, enter "0") =":
calculated, line 76 less line 77 (line 77 read as 0 when blank), not below 0."""

MB428_EMPLOYEE_SHARE_PURCHASE_TAX_CREDIT_LINE_79 = AmountKind.declare(
    CATALOG, "mb428_employee_share_purchase_tax_credit_line_79", non_negative=True
)
"""Manitoba employee share purchase tax credit, MB428 line 79 "Line 79 and line 60860: Manitoba
employee share purchase tax credit (complete Form T1256-2)": a caller input, read as blank when left
out."""

MB428_TAX_LINE_80 = AmountKind.declare(CATALOG, "mb428_tax_line_80", non_negative=True)
"""Manitoba tax, MB428 line 80 "Line 80: Line 78 minus line 79 (if negative, enter "0") =":
calculated, line 78 less line 79 (line 79 read as 0 when blank), not below 0."""

MB428_MINERAL_EXPLORATION_TAX_CREDIT_LINE_81 = AmountKind.declare(
    CATALOG, "mb428_mineral_exploration_tax_credit_line_81", non_negative=True
)
"""Manitoba mineral exploration tax credit, MB428 line 81 "Line 81 and line 60920: Manitoba mineral
exploration tax credit (complete Form T1241)": a caller input, read as blank when left out."""

MB428_MANITOBA_TAX_LINE_82 = AmountKind.declare(
    CATALOG, "mb428_manitoba_tax_line_82", non_negative=True
)
"""Manitoba tax, MB428 line 82 "Enter this amount on line 42800 of your return.": the Manitoba
tax, entered on T1 line 42800."""

MB428_A_FAMILY_TAX_BENEFIT_LINE_12 = AmountKind.declare(
    CATALOG, "mb428_a_family_tax_benefit_line_12", non_negative=True
)
"""Family tax benefit, Schedule MB428-A line 12 "Line 12: Line 10 minus line 11 (if negative, enter
"0") Enter this amount on line 61470 of your Form MB428.": the family tax benefit entered on line
61470 of Form MB428."""

WORKSHEET_MB428_LINE_3 = AmountKind.declare(CATALOG, "worksheet_mb428_line_3", non_negative=True)
"""Income threshold, Worksheet MB428 line 3 "Line 3: Income threshold 200,000.00": the income
threshold of the basic personal amount section."""

WORKSHEET_MB428_LINE_2 = AmountKind.declare(CATALOG, "worksheet_mb428_line_2", non_negative=True)
"""Net income, Worksheet MB428 line 2 "Line 2: Amount from line 23600 of your return": the T1 net
income, line 23600 after its floor."""

WORKSHEET_MB428_LINE_1 = AmountKind.declare(CATALOG, "worksheet_mb428_line_1", non_negative=True)
"""Base amount, Worksheet MB428 line 1 "Line 1: Base amount 15,780.00": the base amount of the
basic personal amount section."""

MB428_EI_PREMIUMS_LINE_21 = AmountKind.declare(
    CATALOG, "mb428_ei_premiums_line_21", non_negative=True
)
"""EI premiums credit amount, MB428 line 21 (line 58300) "Amount from line 31200 of your return": a
copy of T2204 line 16, the EI premiums credit amount."""

WORKSHEET_MB428_LINE_5 = AmountKind.declare(CATALOG, "worksheet_mb428_line_5", non_negative=True)
"""Income threshold, Worksheet MB428 line 5 "Line 5: Income threshold 200,000.00": the income
threshold of the basic personal amount section."""

WORKSHEET_MB428_LINE_4 = AmountKind.declare(CATALOG, "worksheet_mb428_line_4", non_negative=True)
"""Net income over the threshold, Worksheet MB428 line 4 "Line 4: Line 2 minus line 3 (if negative,
enter "0")": line 2 minus line 3, not below zero."""

WORKSHEET_MB428_LINE_7 = AmountKind.declare(CATALOG, "worksheet_mb428_line_7", non_negative=True)
"""Base amount, Worksheet MB428 line 7 "Line 7: Base amount 15,780.00": the base amount of the
basic personal amount section."""

MB428_TAXABLE_INCOME_LINE_1 = AmountKind.declare(
    CATALOG, "mb428_taxable_income_line_1", non_negative=True
)
"""Taxable income, Form MB428 Line 1 "Enter your taxable income from line 26000 of your return":
the T1 taxable income, read directly by lines 3 and 4."""

WORKSHEET_MB428_LINE_6 = AmountKind.declare(CATALOG, "worksheet_mb428_line_6", non_negative=True)
"""Net income over the threshold as a share of the threshold, Worksheet MB428 line 6 "Line 6: Line 4
divided by line 5 = ^": the ratio of line 4 to line 5, a fraction (0.25 is a quarter), not money."""

MB428_A_BASIC_AMOUNT_LINE_1 = AmountKind.declare(
    CATALOG, "mb428_a_basic_amount_line_1", non_negative=True
)
"""Basic amount, Schedule MB428-A line 1 "Line 1: Basic amount 2,065.00": the basic amount of the
family tax benefit."""

MB428_A_NET_INCOME_LINE_11 = AmountKind.declare(
    CATALOG, "mb428_a_net_income_line_11", non_negative=True
)
"""Net income, Schedule MB428-A (CRA 5007-A) line 11 "Line 11: Net income from line 23600 of your
return": the first box of the line, the net income read from the T1, before the multiplication
by 9%."""

MB479_NET_INCOME_LINE_1 = AmountKind.declare(CATALOG, "mb479_net_income_line_1", non_negative=False)
"""Net income, MB479 line 1 "Line 1: Net income from line 23600 of the return (or the amount you
would have entered if the instructions on line 23600 said "if negative, show in brackets")": the
net income of the T1 return before its floor, read from the signed T1 net income export
(`ca/net_income_signed`, not the floored `ca/net_income`). Column 1 only. The form shows a negative
net income in brackets, so the kind is signed."""

MB479_UCCB_RDSP_REPAYMENTS_LINE_2 = AmountKind.declare(
    CATALOG, "mb479_uccb_rdsp_repayments_line_2", non_negative=True
)
"""UCCB and RDSP repayments, MB479 line 2 "Total of the universal child care benefit (UCCB)
repayment (line 21300 of the return) and the registered disability savings plan (RDSP) income
repayment (included on line 23200 of the return)": the total of the two repayments, the sum of
the two T1 lines (read from the T1 form's exports), column 1 (you) only."""

MB479_UCCB_REPAYMENT_LINE_21300 = AmountKind.declare(
    CATALOG, "mb479_uccb_repayment_line_21300", non_negative=True
)
"""MB479 line 2, the part from T1 line 21300 (UCCB repayment): the T1's line, read as the form's
export."""

MB479_RDSP_INCOME_REPAYMENT_LINE_23200 = AmountKind.declare(
    CATALOG, "mb479_rdsp_income_repayment_line_23200", non_negative=True
)
"""MB479 line 2, the RDSP income repayment included on T1 line 23200: the T1's line, read as the
form's export."""

MB479_UCCB_INCOME_LINE_11700 = AmountKind.declare(
    CATALOG, "mb479_uccb_income_line_11700", non_negative=True
)
"""MB479 line 4, the part from T1 line 11700 (UCCB income): the T1's line, read as the form's
export."""

MB479_RDSP_INCOME_LINE_12500 = AmountKind.declare(
    CATALOG, "mb479_rdsp_income_line_12500", non_negative=True
)
"""MB479 line 4, the part from T1 line 12500 (RDSP income): the T1's line, read as the form's
export."""

WORKSHEET_MB428_LINE_8 = AmountKind.declare(CATALOG, "worksheet_mb428_line_8", non_negative=True)
"""Worksheet MB428 line 8 "Line 8: Line 6 multiplied by line 7 = ^": line 6 times line 7, money."""

MB428_A_AGE_AMOUNT_CLAIM_LINE_4 = AmountKind.declare(
    CATALOG, "mb428_a_age_amount_claim_line_4", non_negative=True
)
"""Age amount for self claim, Schedule MB428-A line 4 "Claim $2,065": the printed figure, from the
`ca-mb/family_tax_benefit_age_amount_line_4` dataset."""

MB428_A_AGE_AMOUNT_LINE_4 = AmountKind.declare(
    CATALOG, "mb428_a_age_amount_line_4", non_negative=True
)
"""Age amount for self, Schedule MB428-A line 4 "Age amount for self if you were born in 1960 or
earlier Claim $2,065": $2,065.00 when born in 1960 or earlier, 0.00 otherwise."""

MB428_A_SPOUSE_AMOUNT_LINE_58120 = AmountKind.declare(
    CATALOG, "mb428_a_spouse_amount_line_58120", non_negative=True
)
"""Amount for a dependent spouse or common-law partner claimed on MB428 line 58120, Schedule MB428-A
line 2 "Amount for dependent spouse or common-law partner claimed on line 58120 of your Form MB428
Claim $2,065": a copy of MB428 line 13, read from the first part of that form; 0.00 where it is
blank."""

MB428_A_SPOUSE_AMOUNT_CAN_CLAIM = CountKind.declare(
    CATALOG, "mb428_a_spouse_amount_can_claim", non_negative=True
)
"""Can claim the amount for a dependent spouse or common-law partner, Schedule MB428-A line 2: 1
when the amount claimed on line 58120 of Form MB428 (MB428 line 13) is above 0.00, else 0."""

MB428_A_SPOUSE_AMOUNT_CLAIM_LINE_2 = AmountKind.declare(
    CATALOG, "mb428_a_spouse_amount_claim_line_2", non_negative=True
)
"""Spouse or common-law partner amount claim, Schedule MB428-A line 2 "Claim $2,065": the printed
figure, from the `ca-mb/family_tax_benefit_spouse_amount_line_2` dataset."""

MB428_A_SPOUSE_AMOUNT_LINE_2 = AmountKind.declare(
    CATALOG, "mb428_a_spouse_amount_line_2", non_negative=True
)
"""Amount for dependent spouse or common-law partner, Schedule MB428-A line 2 "Amount for dependent
spouse or common-law partner claimed on line 58120 of your Form MB428 Claim $2,065": $2,065.00 when
MB428 line 13 is above 0.00, 0.00 otherwise."""

MB428_A_PARTNER_AGE_AMOUNT_TRANSFERRED_LINE_1 = AmountKind.declare(
    CATALOG, "mb428_a_partner_age_amount_transferred_line_1", non_negative=True
)
"""Age amount transferred from a spouse or common-law partner, Schedule MB(S2) line 1, read for
Schedule MB428-A line 5: a copy of that line, read from the schedule's export; 0.00 where it is
blank."""

MB428_A_PARTNER_ADJUSTED_INCOME_LINE_11 = AmountKind.declare(
    CATALOG, "mb428_a_partner_adjusted_income_line_11", non_negative=True
)
"""Spouse's or common-law partner's adjusted taxable income, Schedule MB(S2) line 11, read for
Schedule MB428-A line 5: a copy of that line, read from the schedule's export; 0.00 where it is
blank."""

MB428_A_PARTNER_AGE_AMOUNT_CAN_CLAIM = CountKind.declare(
    CATALOG, "mb428_a_partner_age_amount_can_claim", non_negative=True
)
"""Can claim the age amount for a spouse or common-law partner, Schedule MB428-A line 5: 1 when the
age amount on line 1 of Schedule MB(S2) is more than its line 11, else 0."""

MB428_A_PARTNER_AGE_AMOUNT_CLAIM_LINE_5 = AmountKind.declare(
    CATALOG, "mb428_a_partner_age_amount_claim_line_5", non_negative=True
)
"""Age amount for a spouse or common-law partner claim, Schedule MB428-A line 5 "Claim $2,065": the
printed figure, from the `ca-mb/family_tax_benefit_partner_age_amount_line_5` dataset."""

MB428_A_PARTNER_AGE_AMOUNT_LINE_5 = AmountKind.declare(
    CATALOG, "mb428_a_partner_age_amount_line_5", non_negative=True
)
"""Age amount for spouse or common-law partner, Schedule MB428-A line 5 "Age amount for spouse or
common-law partner who was born in 1960 or earlier Claim $2,065": $2,065.00 when the transfer of
their age amount is claimed on Schedule MB(S2) and its line 1 is more than its line 11, 0.00
otherwise."""

MB428_A_PARTNER_DISABILITY_AMOUNT_TRANSFERRED_LINE_3 = AmountKind.declare(
    CATALOG, "mb428_a_partner_disability_amount_transferred_line_3", non_negative=True
)
"""Disability amount transferred from a spouse or common-law partner, Schedule MB(S2) line 3, read
for Schedule MB428-A line 6: a copy of that line, read from the schedule's export; 0.00 where it
is blank."""

MB428_A_PARTNER_AMOUNTS_TRANSFERRED_LINE_12 = AmountKind.declare(
    CATALOG, "mb428_a_partner_amounts_transferred_line_12", non_negative=True
)
"""Provincial amounts transferred from a spouse or common-law partner, Schedule MB(S2) line 12, read
for Schedule MB428-A line 6: a copy of that line, read from the schedule's export; 0.00 where it
is blank."""

MB428_A_PARTNER_TUITION_AMOUNT_LINE_4 = AmountKind.declare(
    CATALOG, "mb428_a_partner_tuition_amount_line_4", non_negative=True
)
"""Tuition and education amounts transferred from a spouse or common-law partner, Schedule MB(S2)
line 4, read for Schedule MB428-A line 6: a copy of that line, read from the schedule's export;
0.00 where it is blank."""

MB428_A_PARTNER_DISABILITY_AMOUNT_CAN_CLAIM = CountKind.declare(
    CATALOG, "mb428_a_partner_disability_amount_can_claim", non_negative=True
)
"""Can claim the disability amount for a spouse or common-law partner, Schedule MB428-A line 6: 1
when the disability amount on line 3 of Schedule MB(S2) is above 0 and its line 12 is more than its
line 4, else 0."""

MB428_A_PARTNER_DISABILITY_AMOUNT_CLAIM_LINE_6 = AmountKind.declare(
    CATALOG, "mb428_a_partner_disability_amount_claim_line_6", non_negative=True
)
"""Disability amount for a spouse or common-law partner claim, Schedule MB428-A line 6 "Claim
$2,752": the printed figure, from the `ca-mb/family_tax_benefit_partner_disability_amount_line_6`
dataset."""

MB428_A_PARTNER_DISABILITY_AMOUNT_LINE_6 = AmountKind.declare(
    CATALOG, "mb428_a_partner_disability_amount_line_6", non_negative=True
)
"""Disability amount for spouse or common-law partner, Schedule MB428-A line 6 "Disability amount
for spouse or common-law partner Claim $2,752": $2,752.00 when the transfer of their disability
amount is claimed on Schedule MB(S2) as the guide describes, 0.00 otherwise."""

MB428_A_ELIGIBLE_DEPENDANT_AMOUNT_LINE_58160 = AmountKind.declare(
    CATALOG, "mb428_a_eligible_dependant_amount_line_58160", non_negative=True
)
"""Amount for an eligible dependant claimed on MB428 line 58160, Schedule MB428-A line 3 "Amount for
an eligible dependant claimed on line 58160 of your Form MB428 Claim $2,065": a copy of MB428 line
16, read from the first part of that form; 0.00 where it is blank."""

MB428_A_ELIGIBLE_DEPENDANT_AMOUNT_CAN_CLAIM = CountKind.declare(
    CATALOG, "mb428_a_eligible_dependant_amount_can_claim", non_negative=True
)
"""Can claim the amount for an eligible dependant, Schedule MB428-A line 3: 1 when the amount
claimed on line 58160 of Form MB428 (MB428 line 16) is above 0.00, else 0."""

MB428_A_ELIGIBLE_DEPENDANT_AMOUNT_CLAIM_LINE_3 = AmountKind.declare(
    CATALOG, "mb428_a_eligible_dependant_amount_claim_line_3", non_negative=True
)
"""Eligible dependant amount claim, Schedule MB428-A line 3 "Claim $2,065": the printed figure, from
the `ca-mb/family_tax_benefit_eligible_dependant_amount_line_3` dataset."""

MB428_A_ELIGIBLE_DEPENDANT_AMOUNT_LINE_3 = AmountKind.declare(
    CATALOG, "mb428_a_eligible_dependant_amount_line_3", non_negative=True
)
"""Amount for an eligible dependant, Schedule MB428-A line 3 "Amount for an eligible dependant
claimed on line 58160 of your Form MB428 Claim $2,065": $2,065.00 when MB428 line 16 is above 0.00,
0.00 otherwise."""

MB428_A_DISABILITY_CLAIMS_NUMBER_LINE_7 = CountKind.declare(
    CATALOG, "mb428_a_disability_claims_number_line_7", non_negative=True
)
"""Number of disability claims, Schedule MB428-A line 7 "Number of disability claims Line 60720
multiplied by $2,752": the count on MB479 line 14, taken from that form's export by
`core/first_record_count`; 0 when left out."""

MB428_A_DISABLED_DEPENDANTS_NUMBER_LINE_8 = CountKind.declare(
    CATALOG, "mb428_a_disabled_dependants_number_line_8", non_negative=True
)
"""Number of disabled dependants, Schedule MB428-A line 8 "Number of disabled dependants Line 60740
multiplied by $2,752": the count on MB479 line 15, taken from that form's export by
`core/first_record_count`; 0 when left out."""

MB428_A_DEPENDENT_CHILDREN_NUMBER_LINE_9 = CountKind.declare(
    CATALOG, "mb428_a_dependent_children_number_line_9", non_negative=True
)
"""Number of dependent children, Schedule MB428-A line 9 "Number of dependent children Line 60760
multiplied by $2,752": the count on MB479 line 16, taken from that form's export by
`core/first_record_count`; 0 when left out."""

MB428_A_NET_INCOME_LINE_9 = AmountKind.declare(
    CATALOG, "mb428_a_net_income_line_9", non_negative=False
)
"""The filer's net income from line 23600 of their return, before its floor, read for the higher net
income rule of Schedule MB428-A line 9. Signed; not a line of the form."""

MB428_A_SPOUSE_NET_INCOME_LINE_9 = AmountKind.declare(
    CATALOG, "mb428_a_spouse_net_income_line_9", non_negative=False
)
"""Spouse's or common-law partner's net income from line 23600 of their return, the figure of
Schedule 5 line 4 read for the higher net income rule of Schedule MB428-A line 9. Signed; blank
where no figure is given. Not a line of the form."""

MB428_A_SPOUSE_OR_COMMON_LAW_PARTNER_LINE_9 = CountKind.declare(
    CATALOG, "mb428_a_spouse_or_common_law_partner_line_9", non_negative=True
)
"""Spouse or common-law partner on December 31, read from the T1's checked answer for the higher net
income rule of Schedule MB428-A line 9: 1 or 0. Not a line of the form."""

MB428_A_PARTNER_FIGURE_NEEDED_LINE_9 = CountKind.declare(
    CATALOG, "mb428_a_partner_figure_needed_line_9", non_negative=True
)
"""Whether the partner's net income is needed for Schedule MB428-A line 9: 1 when the filer had a
spouse or common-law partner on December 31 and has dependent children, else 0. Not a line of the
form."""

MB428_A_COMPARED_NET_INCOME_LINE_9 = AmountKind.declare(
    CATALOG, "mb428_a_compared_net_income_line_9", non_negative=False
)
"""Net income to compare with the filer's for Schedule MB428-A line 9: the partner's when it is
needed, else the filer's own, which is never above itself. Signed; not a line of the form."""

MB428_A_HIGHER_INCOME_CLAIM_LINE_9 = CountKind.declare(
    CATALOG, "mb428_a_higher_income_claim_line_9", non_negative=True
)
"""Whether the filer may claim Schedule MB428-A line 9, guide 5007-PC: "If you have a spouse or
common-law partner, only the spouse or common-law partner with the higher net income can claim this
amount": 0 when the partner's net income is above the filer's, else 1."""

MB428_A_DEPENDENT_CHILDREN_COUNTED_LINE_9 = CountKind.declare(
    CATALOG, "mb428_a_dependent_children_counted_line_9", non_negative=True
)
"""Number of dependent children the filer can claim on Schedule MB428-A line 9: the number of
dependent children times the higher net income claim."""

MB428_A_DISABILITY_AMOUNT_CLAIM_LINE_7 = AmountKind.declare(
    CATALOG, "mb428_a_disability_amount_claim_line_7", non_negative=True
)
"""Disability claim amount, Schedule MB428-A line 7 "multiplied by $2,752": the printed figure, from
the `ca-mb/family_tax_benefit_disability_amount_line_7` dataset."""

MB428_A_DISABILITY_AMOUNT_LINE_7 = AmountKind.declare(
    CATALOG, "mb428_a_disability_amount_line_7", non_negative=True
)
"""Disability amount for self or for a dependant other than the spouse, Schedule MB428-A line 7
"Number of disability claims Line 60720 multiplied by $2,752 =": the printed claim times the number
of disability claims."""

MB428_A_DISABLED_DEPENDANTS_AMOUNT_CLAIM_LINE_8 = AmountKind.declare(
    CATALOG, "mb428_a_disabled_dependants_amount_claim_line_8", non_negative=True
)
"""Disabled dependant claim amount, Schedule MB428-A line 8 "multiplied by $2,752": the printed
figure, from the `ca-mb/family_tax_benefit_disabled_dependants_amount_line_8` dataset."""

MB428_A_DISABLED_DEPENDANTS_AMOUNT_LINE_8 = AmountKind.declare(
    CATALOG, "mb428_a_disabled_dependants_amount_line_8", non_negative=True
)
"""Amount for disabled dependants, Schedule MB428-A line 8 "Number of disabled dependants Line 60740
multiplied by $2,752 =": the printed claim times the number of disabled dependants."""

MB428_A_DEPENDENT_CHILDREN_AMOUNT_CLAIM_LINE_9 = AmountKind.declare(
    CATALOG, "mb428_a_dependent_children_amount_claim_line_9", non_negative=True
)
"""Dependent child claim amount, Schedule MB428-A line 9 "multiplied by $2,752": the printed figure,
from the `ca-mb/family_tax_benefit_dependent_children_amount_line_9` dataset."""

MB428_A_DEPENDENT_CHILDREN_AMOUNT_LINE_9 = AmountKind.declare(
    CATALOG, "mb428_a_dependent_children_amount_line_9", non_negative=True
)
"""Amount for dependent children, Schedule MB428-A line 9 "Number of dependent children Line 60760
multiplied by $2,752 =": the printed claim times the number of dependent children the filer can
claim."""

MB428_A_LINE_10 = AmountKind.declare(CATALOG, "mb428_a_line_10", non_negative=True)
"""Sum of lines 1 to 9, Schedule MB428-A line 10 "Line 10: Add lines 1 to 9.": the basic amount of
the family tax benefit (line 1), the amounts for a dependent spouse or common-law partner and for an
eligible dependant (lines 2 and 3), the age amount for self (line 4, 0.00 unless born in 1960 or
earlier) and the amounts for disability claims, disabled dependants and dependent children (lines 7
to 9), the lines of the block that are built; lines 5 and 6 are not built."""

MB428_A_LINE_11 = AmountKind.declare(CATALOG, "mb428_a_line_11", non_negative=True)
"""Net income multiplied by 9%, Schedule MB428-A (CRA 5007-A) line 11 "Line 11: Net income from line
23600 of your return multiplied by 9%": the net income of the first box times the printed rate."""

MB479_UCCB_RDSP_INCOME_LINE_4 = AmountKind.declare(
    CATALOG, "mb479_uccb_rdsp_income_line_4", non_negative=True
)
"""UCCB and RDSP income, MB479 line 4 "Total of the UCCB income (line 11700 of the return) and RDSP
income (line 12500 of the return)": the total of the two incomes, a caller input that is read as
blank when left out, column 1 (you) only."""

MB479_SPOUSE_DIED_COLUMN_2 = CountKind.declare(
    CATALOG, "mb479_spouse_died_column_2", non_negative=True
)
"""Whether your spouse or common-law partner died in the year, 1 for yes and 0 for no: the filer's
optional answer. Lines 1 to 5 of column 2 of MB479 are then not completed. Not a line of the
form."""

MB479_SPOUSE_DIED_COLUMN_2_CHECKED = CountKind.declare(
    CATALOG, "mb479_spouse_died_column_2_checked", non_negative=True
)
"""The died answer with a blank read as 0, a count above 1 refused. Not a line of the form."""

MB479_SEPARATE_RESIDENCES_MEDICAL_LINE_60890 = CountKind.declare(
    CATALOG, "mb479_separate_residences_medical_line_60890", non_negative=True
)
"""Separate principal residences, MB479 line 60890 "If you and your spouse or common-law partner
occupied separate principal residences for medical reasons at the end of the year, do not complete
lines 1 to 5 of column 2": the filer's optional answer, 1 for yes and 0 for no. The address the line
also asks for is not read."""

MB479_SEPARATE_RESIDENCES_MEDICAL_LINE_60890_CHECKED = CountKind.declare(
    CATALOG, "mb479_separate_residences_medical_line_60890_checked", non_negative=True
)
"""The line 60890 answer with a blank read as 0, a count above 1 refused. Not a line of the form."""

MB479_COLUMN_2_COMPLETED_COUNT = CountKind.declare(
    CATALOG, "mb479_column_2_completed_count", non_negative=True
)
"""Whether column 2 of MB479 lines 1 to 5 is completed: 0 when the filer had no spouse or common-law
partner, the partner died in the year or line 60890 applies, else 1. Lines 1, 2 and 4 of column 2
are multiplied by it. Not a line of the form."""

MB479_SPOUSE_NET_INCOME_ENTERED_LINE_1 = AmountKind.declare(
    CATALOG, "mb479_spouse_net_income_entered_line_1", non_negative=False
)
"""MB479 line 1, column 2: the partner's net income as typed (the figure Schedule 5 line 4 asks
for), 0 when none is typed. Not a line of the form."""

MB479_SPOUSE_NET_INCOME_LINE_1_COLUMN_2 = AmountKind.declare(
    CATALOG, "mb479_spouse_net_income_line_1_column_2", non_negative=False
)
"""Net income, MB479 line 1 column 2 "Your spouse or common-law partner": the partner's net income
from line 23600 of their return when column 2 is completed, else 0. It is signed because the form
asks for a negative net income shown in brackets."""

MB479_SPOUSE_UCCB_RDSP_REPAYMENTS_ENTERED = AmountKind.declare(
    CATALOG, "mb479_spouse_uccb_rdsp_repayments_entered", non_negative=True
)
"""MB479 line 2, column 2: the partner's UCCB and RDSP income repayments as typed (the figure
Schedule 6 line 9, column 2, asks), 0 when none is typed. Not a line of the form."""

MB479_SPOUSE_UCCB_RDSP_REPAYMENTS_LINE_2_COLUMN_2 = AmountKind.declare(
    CATALOG, "mb479_spouse_uccb_rdsp_repayments_line_2_column_2", non_negative=True
)
"""UCCB and RDSP repayments, MB479 line 2 column 2 "Your spouse or common-law partner": the typed
figure when column 2 is completed, else 0."""

MB479_SPOUSE_INCOME_WITH_REPAYMENTS_LINE_3_COLUMN_2 = AmountKind.declare(
    CATALOG, "mb479_spouse_income_with_repayments_line_3_column_2", non_negative=False
)
"""MB479 line 3 column 2 "Line 1 plus line 2": the partner's net income plus the repayments, signed
as line 1 is."""

MB479_SPOUSE_UCCB_RDSP_INCOME_ENTERED = AmountKind.declare(
    CATALOG, "mb479_spouse_uccb_rdsp_income_entered", non_negative=True
)
"""MB479 line 4, column 2: the partner's UCCB and RDSP income as typed (the figure Schedule 6 line
11, column 2, asks), 0 when none is typed. Not a line of the form."""

MB479_SPOUSE_UCCB_RDSP_INCOME_LINE_4_COLUMN_2 = AmountKind.declare(
    CATALOG, "mb479_spouse_uccb_rdsp_income_line_4_column_2", non_negative=True
)
"""UCCB and RDSP income, MB479 line 4 column 2 "Your spouse or common-law partner": the typed figure
when column 2 is completed, else 0."""

MB479_FAMILY_INCOME_COLUMN_2_LINE_5 = AmountKind.declare(
    CATALOG, "mb479_family_income_column_2_line_5", non_negative=True
)
"""Family income, MB479 line 5 column 2 "Your spouse or common-law partner": the partner's line 3
less line 4, floored at 0 as the form prints."""

MB479_FAMILY_INCOME_BEFORE_BENEFITS_LINE_3 = AmountKind.declare(
    CATALOG, "mb479_family_income_before_benefits_line_3", non_negative=False
)
"""Family income before benefits, MB479 line 3 "Line 3: Line 1 plus line 2": the net income of
line 1 plus the UCCB and RDSP repayments of line 2, column 1 (you) only. Line 1 can be negative, so
the kind is signed."""

MB479_BASIC_CREDIT_LINE_7 = AmountKind.declare(
    CATALOG, "mb479_basic_credit_line_7", non_negative=True
)
"""Basic credit, MB479 line 7 "Line 7: Basic credit 195.00": the basic credit of the Manitoba
personal tax credits: the printed claim, or 0.00 for a filer under 19 at the end of the year
(from the year of birth, `ca/birth_year`; see `MB479_AGE_19_OR_OLDER`)."""

MB479_BASIC_CREDIT_CLAIM_LINE_7 = AmountKind.declare(
    CATALOG, "mb479_basic_credit_claim_line_7", non_negative=True
)
"""Basic credit claim, MB479 line 7 "Basic credit 195.00": the printed figure, from the
`ca-mb/personal_tax_credit_basic` dataset."""

MB479_BASIC_CREDIT_CAN_CLAIM = CountKind.declare(
    CATALOG, "mb479_basic_credit_can_claim", non_negative=True
)
"""Whether the basic credit can be claimed, as the Manitoba guide 5007-PC (Form MB479, Personal tax
credit) puts it: 1 when the filer was 19 or older at the end of the year, or can claim the
homeowners affordability tax credit (16 or older, with school tax paid on a principal residence,
MB479 line 26 above 0), else 0. A blank year of birth reads as 1. Line 7 multiplies the claim by
it."""

MB479_CLAIMED_AS_DEPENDANT_LINE_7 = CountKind.declare(
    CATALOG, "mb479_claimed_as_dependant_line_7", non_negative=True
)
"""Claimed as a dependant, MB479 line 7, guide 5007-PC "Individuals who do not qualify" "You were
claimed as a dependant by anyone on their Form MB428": the filer's answer, 1 for yes and 0 for
no, an optional input; read as blank when left out."""

MB479_CLAIMED_AS_DEPENDANT_LINE_7_CHECKED = CountKind.declare(
    CATALOG, "mb479_claimed_as_dependant_line_7_checked", non_negative=True
)
"""Claimed as a dependant, checked, MB479 line 7: the answer with a blank read as 0, refused above
1."""

MB479_CONFINED_TO_INSTITUTION_LINE_7 = CountKind.declare(
    CATALOG, "mb479_confined_to_institution_line_7", non_negative=True
)
"""Confined to a prison or a similar institution, MB479 line 7, guide 5007-PC "Individuals who do
not qualify" "You were confined to a prison or a similar institution at the end of the year and
you were there for six months or more during the year": the filer's answer, 1 for yes and 0 for
no, an optional input; read as blank when left out."""

MB479_CONFINED_TO_INSTITUTION_LINE_7_CHECKED = CountKind.declare(
    CATALOG, "mb479_confined_to_institution_line_7_checked", non_negative=True
)
"""Confined to a prison or a similar institution, checked, MB479 line 7: the answer with a blank
read as 0, refused above 1."""

MB479_SPOUSE_TRANSFER_LINE_7 = CountKind.declare(
    CATALOG, "mb479_spouse_transfer_line_7", non_negative=True
)
"""Spouse or common-law partner claiming a transfer, MB479 line 7, guide 5007-PC "Individuals who
do not qualify" "Your spouse or common-law partner is claiming a transfer of part or all of your
age amount or your disability amount on their Schedule MB(S2)": the filer's answer, 1 for yes
and 0 for no, an optional input; read as blank when left out."""

MB479_SPOUSE_TRANSFER_LINE_7_CHECKED = CountKind.declare(
    CATALOG, "mb479_spouse_transfer_line_7_checked", non_negative=True
)
"""Spouse or common-law partner claiming a transfer, checked, MB479 line 7: the answer with a blank
read as 0, refused above 1."""

MB479_DISABILITY_TRANSFER_LINE_7 = CountKind.declare(
    CATALOG, "mb479_disability_transfer_line_7", non_negative=True
)
"""Another person claiming a transfer of the disability amount, MB479 line 7, guide 5007-PC
"Individuals who do not qualify" "Another person is claiming a transfer of part or all of your
disability amount on line 58480 of their Form MB428": the filer's answer, 1 for yes and 0 for
no, an optional input; read as blank when left out."""

MB479_DISABILITY_TRANSFER_LINE_7_CHECKED = CountKind.declare(
    CATALOG, "mb479_disability_transfer_line_7_checked", non_negative=True
)
"""Another person claiming a transfer of the disability amount, checked, MB479 line 7: the answer
with a blank read as 0, refused above 1."""

MB479_NOT_RESIDENT_LINE_7 = CountKind.declare(
    CATALOG, "mb479_not_resident_line_7", non_negative=True
)
"""Not a resident of Manitoba, MB479 line 7, guide 5007-PC "You must have been a resident of
Manitoba at the end of the year to claim this credit": the filer's answer, 1 for yes (not a
resident) and 0 for no, an optional input; read as blank when left out."""

MB479_NOT_RESIDENT_LINE_7_CHECKED = CountKind.declare(
    CATALOG, "mb479_not_resident_line_7_checked", non_negative=True
)
"""Not a resident of Manitoba, checked, MB479 line 7: the answer with a blank read as 0, refused
above 1."""

MB479_SPOUSE_CLAIMING_CREDIT_LINE_7 = CountKind.declare(
    CATALOG, "mb479_spouse_claiming_credit_line_7", non_negative=True
)
"""Spouse or common-law partner claiming the credit for both of you, MB479 line 7, guide 5007-PC:
"You and your spouse or common-law partner need to decide who will claim this credit for both of
you. Only one of you must claim this amount": the filer's answer, 1 for yes (the partner is
claiming it) and 0 for no, an optional input; read as blank when left out. Line 9 reads the checked
answer too, the claim being for both of you."""

MB479_SPOUSE_CLAIMING_CREDIT_LINE_7_CHECKED = CountKind.declare(
    CATALOG, "mb479_spouse_claiming_credit_line_7_checked", non_negative=True
)
"""Spouse or common-law partner claiming the credit for both of you, checked, MB479 line 7: the
answer with a blank read as 0, refused above 1."""

MB479_BASIC_CREDIT_EXCLUSIONS_COUNT_LINE_7 = CountKind.declare(
    CATALOG, "mb479_basic_credit_exclusions_count_line_7", non_negative=True
)
"""Line 7 multiplier, MB479 line 7: 0 when any of the four printed non-qualifying conditions
applies, the filer was not a resident of Manitoba at the end of the year, the spouse or common-law
partner is claiming the credit for both of you, or the filer cannot
claim under the age and homeowners conditions, else 1, from the
`ca-mb/personal_tax_credit_exclusions` dataset. Not a printed line."""

MB479_AGE_19_OR_OLDER = CountKind.declare(CATALOG, "mb479_age_19_or_older", non_negative=True)
"""Aged 19 or older at the end of the year as Form MB479 line 7 reads it: the T1's
`ca/age_19_or_older` (worked out once there from the year of birth), taken from the export of
`ca/t1_lines_copied_by_provinces` by `core/first_record_count`: 1 or 0, blank when the year is
blank. The Manitoba guide 5007-PC: a filer under 19 at the end of the year can claim the personal
tax credit only with a spouse or common-law partner, as a parent, or with the homeowners
affordability tax credit."""

MB479_PRIMARY_CAREGIVER_CREDIT_LINE_59 = AmountKind.declare(
    CATALOG, "mb479_primary_caregiver_credit_line_59", non_negative=True
)
"""Primary caregiver tax credit, MB479 line 59 "Line 59 and line 61260: Primary caregiver tax
credit": a caller input that is read as blank when left out."""

MB479_ODOUR_CONTROL_CREDIT_LINE_65 = AmountKind.declare(
    CATALOG, "mb479_odour_control_credit_line_65", non_negative=True
)
"""Unused odour-control tax credit, MB479 line 65 "Line 65 and line 61340: Enter your unused
odour-control tax credit from your 2024 notice of assessment or reassessment.": a caller input that
is read as blank when left out."""

MB479_EMPLOYEE_SHARE_PURCHASE_CREDIT_LINE_77 = AmountKind.declare(
    CATALOG, "mb479_employee_share_purchase_credit_line_77", non_negative=True
)
"""Employee share purchase tax credit, MB479 line 77 "Line 77 and line 61490: Enter your Manitoba
employee share purchase tax credit from line 6 of Form T1256-2. (maximum $27,000)": a caller input
that is read as blank when left out; the line 77 step checks it against the printed maximum."""

MB479_EMPLOYEE_SHARE_PURCHASE_CREDIT_MAXIMUM = AmountKind.declare(
    CATALOG, "mb479_employee_share_purchase_credit_maximum", non_negative=True
)
"""Employee share purchase tax credit maximum, printed on MB479 line 77 "(maximum $27,000)": the
printed maximum, from the `ca-mb/employee_share_purchase_credit_maximum` dataset; the bound line 77
cannot pass."""

MB479_EMPLOYEE_SHARE_PURCHASE_CREDIT_CHECKED_LINE_77 = AmountKind.declare(
    CATALOG, "mb479_employee_share_purchase_credit_checked_line_77", non_negative=True
)
"""Employee share purchase tax credit, MB479 line 77 "Line 77 and line 61490: Enter your Manitoba
employee share purchase tax credit from line 6 of Form T1256-2. (maximum $27,000)": the entered
amount, passed on unchanged when it is at most the printed maximum, blank when left out; above the
maximum it is refused, not capped."""

MB428_CPP_EI_AND_OTHER_LINE_28 = AmountKind.declare(
    CATALOG, "mb428_cpp_ei_and_other_line_28", non_negative=True
)
"""CPP, EI and other credit amounts subtotal, MB428 line 28 "Line 28: Add lines 19 to 27. = ^": the
sum of lines 19 and 21. Lines 20 and 22 to 27 are not built: a salary-only filer has none."""

MB428_AMOUNTS_TRANSFERRED_FROM_SPOUSE_LINE_40 = AmountKind.declare(
    CATALOG, "mb428_amounts_transferred_from_spouse_line_40", non_negative=True
)
"""Amounts transferred from your spouse or common-law partner, MB428 line 40 and line 58640 "Line 40
and line 58640: Amounts transferred from your spouse or common-law partner (attach Schedule
MB(S2))": a record total of Schedule MB(S2) line 12, 0 when no spouse figures are given."""

MB428_AMOUNTS_TRANSFERRED_FROM_LINE_40_LINE_42 = AmountKind.declare(
    CATALOG, "mb428_amounts_transferred_from_line_40_line_42", non_negative=True
)
"""Amounts transferred from a spouse copied to MB428 line 42 "Line 42: Add lines 36 to 41. = ^" (the
form's second part reads line 40 of its first part)."""

MB428_S2_PARTNER_AGE_65_OR_OLDER = CountKind.declare(
    CATALOG, "mb428_s2_partner_age_65_or_older", non_negative=True
)
"""The spouse or common-law partner aged 65 or older at the end of the year, read from the T1's
`ca/partner_age_65_or_older` (worked out once there from their year of birth) for Schedule MB(S2)
line 1, "Age amount (if your spouse or common-law partner was born in 1960 or earlier)": 1 or 0,
blank when their year is blank."""

MB428_S2_AGE_AMOUNT_LINE_1_INPUT = AmountKind.declare(
    CATALOG, "mb428_s2_age_amount_line_1_input", non_negative=True
)
"""Schedule MB(S2) line 1 and line 59020 "Enter the amount from line 58080 of their Form MB428": the
spouse's age amount as entered, an input read as 0 when left out; line 1 counts it only when they
were born in 1960 or earlier."""

MB428_S2_AGE_AMOUNT_LINE_1 = AmountKind.declare(
    CATALOG, "mb428_s2_age_amount_line_1", non_negative=True
)
"""Schedule MB(S2) line 1 and line 59020 "Age amount (if your spouse or common-law partner was born
in 1960 or earlier): Enter the amount from line 58080 of their Form MB428": the entered amount when
their year of birth shows 65 or older, 0 otherwise."""

MB428_S2_PENSION_INCOME_AMOUNT_LINE_2 = AmountKind.declare(
    CATALOG, "mb428_s2_pension_income_amount_line_2", non_negative=True
)
"""Schedule MB(S2) line 2 and line 59050 "Enter the amount from line 58360 of their Form MB428.
(maximum $1,000)": the spouse's pension income amount as entered, an input read as 0 when left out;
the line 2 step checks it against the printed maximum."""

MB428_S2_PENSION_INCOME_AMOUNT_MAXIMUM_LINE_2 = AmountKind.declare(
    CATALOG, "mb428_s2_pension_income_amount_maximum_line_2", non_negative=True
)
"""Schedule MB(S2) line 2 "(maximum $1,000)": the printed maximum, from the
`ca-mb/s2_pension_income_amount_maximum` dataset; the bound line 2 cannot pass."""

MB428_S2_PENSION_INCOME_AMOUNT_CHECKED_LINE_2 = AmountKind.declare(
    CATALOG, "mb428_s2_pension_income_amount_checked_line_2", non_negative=True
)
"""Schedule MB(S2) line 2 and line 59050 "Enter the amount from line 58360 of their Form MB428.
(maximum $1,000)": the entered amount, passed on unchanged when it is at most the printed maximum, 0
when left out; above the maximum it is refused, not capped."""

MB428_S2_DISABILITY_AMOUNT_LINE_3 = AmountKind.declare(
    CATALOG, "mb428_s2_disability_amount_line_3", non_negative=True
)
"""Schedule MB(S2) line 3 and line 59070 "Enter the amount from line 58440 of their Form MB428": the
spouse's disability amount, an input read as 0 when left out."""

MB428_S2_TUITION_AMOUNT_LINE_4 = AmountKind.declare(
    CATALOG, "mb428_s2_tuition_amount_line_4", non_negative=True
)
"""Schedule MB(S2) line 4 and line 59090 "Enter the provincial amount designated to you from their
forms T2202, TL11A, or TL11C": the tuition and education amounts, an input read as 0 when left
out."""

MB428_S2_TRANSFERABLE_AMOUNTS_LINE_5 = AmountKind.declare(
    CATALOG, "mb428_s2_transferable_amounts_line_5", non_negative=True
)
"""Schedule MB(S2) line 5 "Add lines 1 to 4.": the spouse's age amount, pension income amount (after
its maximum check), disability amount and tuition and education amounts."""

MB428_S2_TRANSFERABLE_AMOUNTS_CHECKED_LINE_5 = AmountKind.declare(
    CATALOG, "mb428_s2_transferable_amounts_checked_line_5", non_negative=True
)
"""Schedule MB(S2) line 5, passed on unchanged once their line 26000 or their Form MB428 line 8 is
given: line 5 above 0 with both left out is refused. Not a line of the form."""

MB428_S2_SPOUSE_TAXABLE_INCOME_LINE_6_INPUT = AmountKind.declare(
    CATALOG, "mb428_s2_spouse_taxable_income_line_6_input", non_negative=True
)
"""Schedule MB(S2) line 6 "Enter the amount from line 26000 of their return on line 6 if it is
$47,000 or less": their taxable income, an input read as blank when left out."""

MB428_S2_SPOUSE_TAX_LINE_6_INPUT = AmountKind.declare(
    CATALOG, "mb428_s2_spouse_tax_line_6_input", non_negative=True
)
"""Schedule MB(S2) line 6 "Amount from line 8 of their Form MB428 divided by 10.8%": their line 8,
an input read as blank when left out."""

MB428_S2_SPOUSE_INCOME_LINE_6 = AmountKind.declare(
    CATALOG, "mb428_s2_spouse_income_line_6", non_negative=True
)
"""Schedule MB(S2) line 6 "Enter the amount from line 26000 of their return on line 6 if it is
$47,000 or less. If it is more than $47,000, enter the result of the following calculation: Amount
from line 8 of their Form MB428 divided by 10.8%": their taxable income up to the threshold, above
it their line 8 divided by the rate."""

MB428_S2_LINE_7_INPUT = AmountKind.declare(CATALOG, "mb428_s2_line_7_input", non_negative=True)
"""Schedule MB(S2) line 7 "Amount from line 58040 of their Form MB428": an input read as blank when
left out."""

MB428_S2_LINE_8_INPUT = AmountKind.declare(CATALOG, "mb428_s2_line_8_input", non_negative=True)
"""Schedule MB(S2) line 8 "Amount from line 28 of their Form MB428": an input read as blank when
left out."""

MB428_S2_LINE_9_INPUT = AmountKind.declare(CATALOG, "mb428_s2_line_9_input", non_negative=True)
"""Schedule MB(S2) line 9 "Amount from line 58560 of their Form MB428": an input read as blank when
left out."""

MB428_S2_LINE_7_CHECKED = AmountKind.declare(CATALOG, "mb428_s2_line_7_checked", non_negative=True)
"""Schedule MB(S2) line 7, passed on unchanged once given: left blank while line 5 is above 0 it is
refused, 0 when line 5 is 0. Not a line of the form."""

MB428_S2_LINE_8_CHECKED = AmountKind.declare(CATALOG, "mb428_s2_line_8_checked", non_negative=True)
"""Schedule MB(S2) line 8, passed on unchanged once given: left blank while line 5 is above 0 it is
refused, 0 when line 5 is 0. Not a line of the form."""

MB428_S2_LINE_9_CHECKED = AmountKind.declare(CATALOG, "mb428_s2_line_9_checked", non_negative=True)
"""Schedule MB(S2) line 9, passed on unchanged once given: left blank while line 5 is above 0 it is
refused, 0 when line 5 is 0. Not a line of the form."""

MB428_S2_DEDUCTIONS_LINE_10 = AmountKind.declare(
    CATALOG, "mb428_s2_deductions_line_10", non_negative=True
)
"""Schedule MB(S2) line 10 "Add lines 7 to 9.": the sum of lines 7, 8 and 9."""

MB428_S2_ADJUSTED_INCOME_LINE_11 = AmountKind.declare(
    CATALOG, "mb428_s2_adjusted_income_line_11", non_negative=True
)
"""Schedule MB(S2) line 11 and line 59120 "Line 6 minus line 10 (if negative, enter "0")": the
spouse's adjusted taxable income, not below zero."""

MB428_S2_AMOUNTS_TRANSFERRED_LINE_12 = AmountKind.declare(
    CATALOG, "mb428_s2_amounts_transferred_line_12", non_negative=True
)
"""Schedule MB(S2) line 12 "Line 5 minus line 11 (if negative, enter "0") Enter this amount on line
58640 of your Form MB428": the amounts transferred from the spouse, not below zero; the form's
export, read by MB428 line 40."""

MB428_FAMILY_TAX_BENEFIT_LINE_41 = AmountKind.declare(
    CATALOG, "mb428_family_tax_benefit_line_41", non_negative=True
)
"""Family tax benefit, MB428 line 41 and line 61470 "Line 41 and line 61470: Family tax benefit
(attach Schedule MB428-A)": the amount of Schedule MB428-A line 12, which says to enter it on line
61470 of Form MB428."""

MB428_CREDITS_SUBTOTAL_LINE_29 = AmountKind.declare(
    CATALOG, "mb428_credits_subtotal_line_29", non_negative=True
)
"""Credits subtotal, MB428 line 29 "Line 29: Line 18 plus line 28.": the sum of line 18 and line
28."""

MB428_CREDITS_SUBTOTAL_LINE_33 = AmountKind.declare(
    CATALOG, "mb428_credits_subtotal_line_33", non_negative=True
)
"""Credits subtotal, MB428 line 33 "Line 33: Add lines 30 to 32. = ^": the sum of line 30 (a copy of
line 29) and the line 31 pension income amount; line 32, the caregiver amount, is not built."""

MB428_CREDITS_SUBTOTAL_LINE_36 = AmountKind.declare(
    CATALOG, "mb428_credits_subtotal_line_36", non_negative=True
)
"""Credits subtotal, MB428 line 36 "Line 36: Add lines 33 to 35. = ^": lines 34 and 35, the
disability amounts, are not built, so the sum reads line 33 alone. The second part of the form reads
it for line 42."""

MB428_CREDITS_FROM_LINE_36_LINE_42 = AmountKind.declare(
    CATALOG, "mb428_credits_from_line_36_line_42", non_negative=True
)
"""Credits subtotal copied to MB428 line 42 "Line 42: Add lines 36 to 41. = ^" (the form's second
part reads line 36 of its first part)."""

MB428_CREDITS_SUBTOTAL_LINE_42 = AmountKind.declare(
    CATALOG, "mb428_credits_subtotal_line_42", non_negative=True
)
"""Credits subtotal, MB428 line 42 "Line 42: Add lines 36 to 41. = ^": the sum of line 36, the
line 40 amounts transferred from a spouse and the line 41 family tax benefit; lines 37 to 39, the
optional student loan and tuition amounts, are left blank and not built."""

MB428_CREDITS_TOTAL_LINE_51 = AmountKind.declare(
    CATALOG, "mb428_credits_total_line_51", non_negative=True
)
"""MB428 line 51 "Line 51 and line 58800: Line 42 plus line 50 = ^": the sum of line 42 and the
line 50 medical expense amount; lines 43 to 49, the medical expense working, are not built."""

MB428_CREDITS_AT_RATE_LINE_53 = AmountKind.declare(
    CATALOG, "mb428_credits_at_rate_line_53", non_negative=True
)
"""MB428 line 53 (line 58840) "Line 51 multiplied by the percentage from line 52 = ^": line 51
multiplied by the 10.8% of line 52, rounded half-up to the cent."""

MB479_FAMILY_INCOME_COLUMN_1_LINE_5 = AmountKind.declare(
    CATALOG, "mb479_family_income_column_1_line_5", non_negative=True
)
"""Family income, MB479 line 5 "Line 3 minus line 4 (if negative, enter "0")": line 3 less the UCCB
and RDSP income of line 4, floored at 0, column 1 (you) only."""

MB428_BRACKET_LOWER_BOUND_LINE_3 = AmountKind.declare(
    CATALOG, "mb428_bracket_lower_bound_line_3", non_negative=True
)
"""Lower bound of the column, MB428 line 3 "Line 3: 0.00" (47,000.00; 100,000.00): the printed lower
bound of the column of lines 2 to 8 that line 1 falls in."""

MB428_TAXABLE_INCOME_OVER_LOWER_BOUND_LINE_4 = AmountKind.declare(
    CATALOG, "mb428_taxable_income_over_lower_bound_line_4", non_negative=True
)
"""Taxable income over the lower bound, MB428 line 4 "Line 4: Line 2 minus line 3 (can not be
negative) =": line 1 minus line 3, not below zero."""

MB428_BRACKET_RATE_LINE_5 = AmountKind.declare(
    CATALOG, "mb428_bracket_rate_line_5", non_negative=True
)
"""Bracket column rate, MB428 line 5 (each column prints "Line 5: Rate" with 10.8%, 12.75% or
17.4%): the printed rate of the column of lines 2 to 8 that line 1 falls in."""

MB428_TAX_ON_EXCESS_LINE_6 = AmountKind.declare(
    CATALOG, "mb428_tax_on_excess_line_6", non_negative=True
)
"""Tax on the taxable income over the lower bound, MB428 line 6 "Line 6: Line 4 multiplied by the
percentage from line 5 =": line 4 times the line 5 rate, rounded half-up to the cent."""

MB479_AGE_CREDIT_BEFORE_EXCLUSIONS_LINE_8 = AmountKind.declare(
    CATALOG, "mb479_age_credit_before_exclusions_line_8", non_negative=True
)
"""Age credit for self before the non-qualifying conditions, MB479 line 8: $113.00 when born in 1960
or earlier, 0.00 otherwise. Not a printed line."""

MB479_AGE_CREDIT_LINE_8 = AmountKind.declare(CATALOG, "mb479_age_credit_line_8", non_negative=True)
"""Age credit for self, MB479 line 8 "Age credit for self (if you were born in 1960 or earlier)
Claim $113": $113.00 when born in 1960 or earlier and no non-qualifying condition applies, 0.00
otherwise, from the year of birth (`ca/birth_year`)."""

MB479_AGE_CREDIT_CLAIM_LINE_8 = AmountKind.declare(
    CATALOG, "mb479_age_credit_claim_line_8", non_negative=True
)
"""Age credit for self claim, MB479 line 8 "Claim $113": the printed figure, from the
`ca-mb/age_credit_amount_line_8` dataset."""

MB479_BASIC_CREDIT_SPOUSE_LINE_9 = AmountKind.declare(
    CATALOG, "mb479_basic_credit_spouse_line_9", non_negative=True
)
"""Basic credit for spouse or common-law partner, MB479 line 9 "Line 9: Basic credit for spouse or
common-law partner Claim $195": the printed claim when the T1's answer says the filer had a spouse
or common-law partner at the end of the year, else 0.00; never blank."""

MB479_SPOUSE_OR_COMMON_LAW_PARTNER = CountKind.declare(
    CATALOG, "mb479_spouse_or_common_law_partner", non_negative=True
)
"""Had a spouse or common-law partner at the end of the year, as Form MB479 line 9 reads it: the
T1's `ca/spouse_or_common_law_partner_on_december_31_checked`, taken from the export of
`ca/t1_lines_copied_by_provinces` by `core/first_record_count`: 1 or 0, never blank. Guide 5007-PC,
line 9: "Claim $195 if you had a spouse or common-law partner at the end of the year." Line 9
multiplies the claim by it."""

MB479_BASIC_CREDIT_SPOUSE_CLAIM_LINE_9 = AmountKind.declare(
    CATALOG, "mb479_basic_credit_spouse_claim_line_9", non_negative=True
)
"""Basic credit for spouse or common-law partner claim, MB479 line 9 "Claim $195": the printed
figure, from the `ca-mb/basic_credit_spouse_line_9` dataset."""

MB479_SPOUSE_CONFINED_TO_INSTITUTION_LINE_9 = CountKind.declare(
    CATALOG, "mb479_spouse_confined_to_institution_line_9", non_negative=True
)
"""Spouse or common-law partner confined to a prison or a similar institution, MB479 line 9, guide
5007-PC: "You cannot claim the personal tax credit for a spouse or common-law partner who was
confined to a prison or a similar institution at the end of the year and was there for six months
or more during the year": the filer's answer, 1 for yes and 0 for no, an optional input; read as
blank when left out."""

MB479_SPOUSE_CONFINED_TO_INSTITUTION_LINE_9_CHECKED = CountKind.declare(
    CATALOG, "mb479_spouse_confined_to_institution_line_9_checked", non_negative=True
)
"""Spouse or common-law partner confined to a prison or a similar institution, checked, MB479 line
9: the answer with a blank read as 0, refused above 1."""

MB479_BASIC_CREDIT_SPOUSE_EXCLUSIONS_COUNT_LINE_9 = CountKind.declare(
    CATALOG, "mb479_basic_credit_spouse_exclusions_count_line_9", non_negative=True
)
"""Line 9 multiplier, MB479 line 9: 0 when the spouse or common-law partner was confined, any of
line 7's six answers (the guide's non-qualifying conditions, residency, one claim per couple) is
yes, or the filer had no spouse or common-law partner, else 1, from the
`ca-mb/basic_credit_spouse_exclusions` dataset. Not a printed line."""

MB479_AGE_CREDIT_SPOUSE_CLAIM_LINE_10 = AmountKind.declare(
    CATALOG, "mb479_age_credit_spouse_claim_line_10", non_negative=True
)
"""Age credit for spouse or common-law partner claimed, MB479 line 10 "Line 10: Age credit for
spouse or common-law partner (if they were born in 1960 or earlier) Claim $113": a caller input that
is read as blank when left out; line 10 is this claim times the personal tax credit exclusions
count."""

MB479_AGE_CREDIT_SPOUSE_LINE_10 = AmountKind.declare(
    CATALOG, "mb479_age_credit_spouse_line_10", non_negative=True
)
"""Age credit for spouse or common-law partner, MB479 line 10 "Line 10: Age credit for spouse or
common-law partner (if they were born in 1960 or earlier) Claim $113": the claimed credit, 0.00 when
none is claimed or a non-qualifying condition applies; line 12 adds it."""

MB479_DISABILITY_CREDIT_SPOUSE_CLAIM_LINE_11 = AmountKind.declare(
    CATALOG, "mb479_disability_credit_spouse_claim_line_11", non_negative=True
)
"""Disability credit for spouse or common-law partner claimed, MB479 line 11 "Line 11: Disability
credit for spouse or common-law partner Claim $113": a caller input that is read as blank when left
out; line 11 is this claim times the personal tax credit exclusions count."""

MB479_DISABILITY_CREDIT_SPOUSE_LINE_11 = AmountKind.declare(
    CATALOG, "mb479_disability_credit_spouse_line_11", non_negative=True
)
"""Disability credit for spouse or common-law partner, MB479 line 11 "Line 11: Disability credit for
spouse or common-law partner Claim $113": the claimed credit, 0.00 when none is claimed or a
non-qualifying condition applies; line 12 adds it."""

MB479_SPOUSE_CREDITS_LINE_12 = AmountKind.declare(
    CATALOG, "mb479_spouse_credits_line_12", non_negative=True
)
"""Spouse or common-law partner credits, MB479 line 12 "Line 12 and line 60900: Add lines 9 to 11.":
the sum of lines 9, 10 and 11, rounded half-up to the cent."""

MB479_ELIGIBLE_DEPENDANT_AMOUNT_LINE_58160 = AmountKind.declare(
    CATALOG, "mb479_eligible_dependant_amount_line_58160", non_negative=True
)
"""Amount for an eligible dependant claimed on MB428, read by MB479 line 13 "Credit for an eligible
dependant claimed on line 58160 of your Form MB428": line 16 of the credits form, read across the
forms; 0.00 when MB428 line 16 is blank."""

MB479_ELIGIBLE_DEPENDANT_CREDIT_CAN_CLAIM = CountKind.declare(
    CATALOG, "mb479_eligible_dependant_credit_can_claim", non_negative=True
)
"""Whether the eligible dependant credit is claimed, as the Manitoba guide 5007-PC (Form MB479, line
13) puts it: 1 when the amount on MB428 line 16 (line 58160) is above 0, else 0. Line 13 multiplies
the claim by it."""

MB479_ELIGIBLE_DEPENDANT_CREDIT_CLAIM_LINE_13 = AmountKind.declare(
    CATALOG, "mb479_eligible_dependant_credit_claim_line_13", non_negative=True
)
"""Eligible dependant credit claim, MB479 line 13 "Claim $195": the printed figure, from the
`ca-mb/eligible_dependant_credit_amount_line_13` dataset."""

MB479_ELIGIBLE_DEPENDANT_CREDIT_BEFORE_EXCLUSIONS_LINE_13 = AmountKind.declare(
    CATALOG, "mb479_eligible_dependant_credit_before_exclusions_line_13", non_negative=True
)
"""Eligible dependant credit before the non-qualifying conditions, MB479 line 13.
Not a printed line."""

MB479_ELIGIBLE_DEPENDANT_CREDIT_LINE_13 = AmountKind.declare(
    CATALOG, "mb479_eligible_dependant_credit_line_13", non_negative=True
)
"""Eligible dependant credit, MB479 line 13 "Credit for an eligible dependant claimed on line 58160
of your Form MB428 Claim $195": the printed claim when MB428 line 16 is above 0, else 0.00."""

MB479_DISABILITY_CLAIMS_NUMBER_LINE_14 = CountKind.declare(
    CATALOG, "mb479_disability_claims_number_line_14", non_negative=True
)
"""Number of disability claims, MB479 line 14 "Number of disability claims Line 60950", as the filer
gives it, before the dependants the guide bars are taken off, an optional input; left out, it
is 0."""

MB479_DISABILITY_CREDIT_AMOUNT_LINE_14 = AmountKind.declare(
    CATALOG, "disability_credit_amount_line_14", non_negative=True
)
"""Amount for each of the disability claims, MB479 line 14 "multiplied by $113 =": the printed $113,
from the `ca-mb/disability_credit_amount_line_14` dataset."""

MB479_DISABILITY_CREDIT_BEFORE_EXCLUSIONS_LINE_14 = AmountKind.declare(
    CATALOG, "mb479_disability_credit_before_exclusions_line_14", non_negative=True
)
"""Disability credit before the non-qualifying conditions, MB479 line 14.
Not a printed line."""

MB479_DISABILITY_CREDIT_LINE_14 = AmountKind.declare(
    CATALOG, "mb479_disability_credit_line_14", non_negative=True
)
"""Disability credit, MB479 line 14 box B "Number of disability claims Line 60950 multiplied by $113
=": the number counted (the line's box A, the filer's count
less the dependants the guide bars) times $113, rounded to the cent; line 17 adds it."""

MB479_DISABLED_DEPENDANTS_NUMBER_LINE_15 = CountKind.declare(
    CATALOG, "mb479_disabled_dependants_number_line_15", non_negative=True
)
"""Number of disabled dependants, MB479 line 15 "Number of disabled dependants Line 60970", as
the filer gives it, before the dependants the guide bars are taken off, an optional
input; left out, it is 0."""

MB479_DISABLED_DEPENDANTS_CREDIT_AMOUNT_LINE_15 = AmountKind.declare(
    CATALOG, "disabled_dependants_credit_amount_line_15", non_negative=True
)
"""Amount for each of the disabled dependants, MB479 line 15 "multiplied by $62 =": the printed $62,
from the `ca-mb/disabled_dependants_credit_amount_line_15` dataset."""

MB479_DISABLED_DEPENDANTS_CREDIT_BEFORE_EXCLUSIONS_LINE_15 = AmountKind.declare(
    CATALOG, "mb479_disabled_dependants_credit_before_exclusions_line_15", non_negative=True
)
"""Disabled dependants credit before the non-qualifying conditions, MB479 line 15.
Not a printed line."""

MB479_DISABLED_DEPENDANTS_CREDIT_LINE_15 = AmountKind.declare(
    CATALOG, "mb479_disabled_dependants_credit_line_15", non_negative=True
)
"""Disabled dependants credit, MB479 line 15 box B "Number of disabled dependants Line 60970
multiplied by $62 =": the number counted (the line's box A, the filer's count
less the dependants the guide bars, 0 for the partner with the lower net income) times $62,
rounded to the cent; line 17 adds it."""

MB479_DEPENDENT_CHILDREN_NUMBER_LINE_16 = CountKind.declare(
    CATALOG, "mb479_dependent_children_number_line_16", non_negative=True
)
"""Number of dependent children, MB479 line 16 "Number of dependent children Line 60999", as the
filer gives it, before the dependants the guide bars are taken off, an optional input; left out,
it is 0."""

MB479_DEPENDENT_CHILDREN_CREDIT_AMOUNT_LINE_16 = AmountKind.declare(
    CATALOG, "dependent_children_credit_amount_line_16", non_negative=True
)
"""Amount for each of the dependent children, MB479 line 16 "multiplied by $26 =": the printed $26,
from the `ca-mb/dependent_children_credit_amount_line_16` dataset."""

MB479_DEPENDENT_CHILDREN_CREDIT_BEFORE_EXCLUSIONS_LINE_16 = AmountKind.declare(
    CATALOG, "mb479_dependent_children_credit_before_exclusions_line_16", non_negative=True
)
"""Dependent children credit before the non-qualifying conditions, MB479 line 16.
Not a printed line."""

MB479_DEPENDENT_CHILDREN_CREDIT_LINE_16 = AmountKind.declare(
    CATALOG, "mb479_dependent_children_credit_line_16", non_negative=True
)
"""Dependent children credit, MB479 line 16 box B "Number of dependent children Line 60999
multiplied by $26 =": the number counted (the line's box A, the filer's count
less the dependants the guide bars, 0 for the partner with the lower net income) times $26,
rounded to the cent; line 17 adds it."""

MB479_DEPENDANT_SOCIAL_ASSISTANCE_LINE_13 = CountKind.declare(
    CATALOG, "mb479_dependant_social_assistance_line_13", non_negative=True
)
"""Dependant on social assistance, MB479 line 13, guide 5007-PC "Individuals who qualify" "You had
dependants in 2025" "You cannot claim the personal tax credit for a dependant who": "received
social assistance payments in 2025 (other than your spouse or common-law partner)": the filer's
answer for the dependant claimed on line 58160, 1 for yes and 0 for no, an optional input; read
as blank when left out."""

MB479_DEPENDANT_SOCIAL_ASSISTANCE_LINE_13_CHECKED = CountKind.declare(
    CATALOG, "mb479_dependant_social_assistance_line_13_checked", non_negative=True
)
"""Dependant on social assistance, checked, MB479 line 13: the answer with a blank read as 0,
refused above 1."""

MB479_DEPENDANT_CONFINED_LINE_13 = CountKind.declare(
    CATALOG, "mb479_dependant_confined_line_13", non_negative=True
)
"""Dependant confined to a prison or a similar institution, MB479 line 13, guide 5007-PC
"Individuals who qualify" "You had dependants in 2025" "You cannot claim the personal tax credit
for a dependant who": "was confined to a prison or a similar institution at the end of the year
for six months or more during the year": the filer's answer for the dependant claimed on line
58160, 1 for yes and 0 for no, an optional input; read as blank when left out."""

MB479_DEPENDANT_CONFINED_LINE_13_CHECKED = CountKind.declare(
    CATALOG, "mb479_dependant_confined_line_13_checked", non_negative=True
)
"""Dependant confined to a prison or a similar institution, checked, MB479 line 13: the answer with
a blank read as 0, refused above 1."""

MB479_DISABILITY_CLAIMS_SOCIAL_ASSISTANCE_LINE_14 = CountKind.declare(
    CATALOG, "mb479_disability_claims_social_assistance_line_14", non_negative=True
)
"""Number of disability claims on social assistance, MB479 line 14, guide 5007-PC "Individuals who
qualify" "You had dependants in 2025" "You cannot claim the personal tax credit for a dependant
who": "received social assistance payments in 2025 (other than your spouse or common-law
partner)": the number of the disability claims in box A for a dependant who did, as the filer
gives it, an optional input; read as blank when left out."""

MB479_DISABILITY_CLAIMS_AFTER_SOCIAL_ASSISTANCE_LINE_14 = CountKind.declare(
    CATALOG, "mb479_disability_claims_after_social_assistance_line_14", non_negative=True
)
"""Number of disability claims, MB479 line 14, after taking off those on social assistance: box A
less that answer. Not a printed line."""

MB479_DISABILITY_CLAIMS_CONFINED_LINE_14 = CountKind.declare(
    CATALOG, "mb479_disability_claims_confined_line_14", non_negative=True
)
"""Number of disability claims confined to a prison or a similar institution, MB479 line 14, guide
5007-PC "Individuals who qualify" "You had dependants in 2025" "You cannot claim the personal tax
credit for a dependant who": "was confined to a prison or a similar institution at the end of the
year for six months or more during the year": the number of the disability claims in box A for a
dependant who was, as the filer gives it, an optional input; read as blank when left out. Count a
dependant who is also on social assistance in the answer above only."""

MB479_DISABILITY_CLAIMS_COUNTED_LINE_14 = CountKind.declare(
    CATALOG, "mb479_disability_claims_counted_line_14", non_negative=True
)
"""Number of disability claims counted, MB479 line 14 box A: the number after social assistance less
those confined, the figure the line prints and box B multiplies."""

MB479_DISABLED_DEPENDANTS_SOCIAL_ASSISTANCE_LINE_15 = CountKind.declare(
    CATALOG, "mb479_disabled_dependants_social_assistance_line_15", non_negative=True
)
"""Number of disabled dependants on social assistance, MB479 line 15, guide 5007-PC "Individuals who
qualify" "You had dependants in 2025" "You cannot claim the personal tax credit for a dependant
who": "received social assistance payments in 2025 (other than your spouse or common-law
partner)": the number of the disabled dependants in box A of dependants who did, as the filer
gives it, an optional input; read as blank when left out."""

MB479_DISABLED_DEPENDANTS_AFTER_SOCIAL_ASSISTANCE_LINE_15 = CountKind.declare(
    CATALOG, "mb479_disabled_dependants_after_social_assistance_line_15", non_negative=True
)
"""Number of disabled dependants, MB479 line 15, after taking off those on social assistance: box A
less that answer. Not a printed line."""

MB479_DISABLED_DEPENDANTS_CONFINED_LINE_15 = CountKind.declare(
    CATALOG, "mb479_disabled_dependants_confined_line_15", non_negative=True
)
"""Number of disabled dependants confined to a prison or a similar institution, MB479 line 15, guide
5007-PC "Individuals who qualify" "You had dependants in 2025" "You cannot claim the personal tax
credit for a dependant who": "was confined to a prison or a similar institution at the end of the
year for six months or more during the year": the number of the disabled dependants in box A of
dependants who were, as the filer gives it, an optional input; read as blank when left out. Count
a dependant who is also on social assistance in the answer above only."""

MB479_DISABLED_DEPENDANTS_COUNTED_LINE_15 = CountKind.declare(
    CATALOG, "mb479_disabled_dependants_counted_line_15", non_negative=True
)
"""Number of disabled dependants counted, MB479 line 15 box A: the number after the bars times the
higher net income claim, the figure the line prints and box B multiplies."""

MB479_DEPENDENT_CHILDREN_SOCIAL_ASSISTANCE_LINE_16 = CountKind.declare(
    CATALOG, "mb479_dependent_children_social_assistance_line_16", non_negative=True
)
"""Number of dependent children on social assistance, MB479 line 16, guide 5007-PC "Individuals who
qualify" "You had dependants in 2025" "You cannot claim the personal tax credit for a dependant
who": "received social assistance payments in 2025 (other than your spouse or common-law
partner)": the number of the dependent children in box A of dependants who did, as the filer
gives it, an optional input; read as blank when left out."""

MB479_DEPENDENT_CHILDREN_AFTER_SOCIAL_ASSISTANCE_LINE_16 = CountKind.declare(
    CATALOG, "mb479_dependent_children_after_social_assistance_line_16", non_negative=True
)
"""Number of dependent children, MB479 line 16, after taking off those on social assistance: box A
less that answer. Not a printed line."""

MB479_DEPENDENT_CHILDREN_CONFINED_LINE_16 = CountKind.declare(
    CATALOG, "mb479_dependent_children_confined_line_16", non_negative=True
)
"""Number of dependent children confined to a prison or a similar institution, MB479 line 16, guide
5007-PC "Individuals who qualify" "You had dependants in 2025" "You cannot claim the personal tax
credit for a dependant who": "was confined to a prison or a similar institution at the end of the
year for six months or more during the year": the number of the dependent children in box A of
dependants who were, as the filer gives it, an optional input; read as blank when left out. Count
a dependant who is also on social assistance in the answer above only."""

MB479_DEPENDENT_CHILDREN_COUNTED_LINE_16 = CountKind.declare(
    CATALOG, "mb479_dependent_children_counted_line_16", non_negative=True
)
"""Number of dependent children counted, MB479 line 16 box A: the number after the bars times the
higher net income claim, the figure the line prints and box B multiplies."""

MB479_DISABLED_DEPENDANTS_AFTER_BARS_LINE_15 = CountKind.declare(
    CATALOG, "mb479_disabled_dependants_after_bars_line_15", non_negative=True
)
"""Number of disabled dependants, MB479 line 15, after taking off those on social assistance and
those confined. Not a printed line."""

MB479_DEPENDENT_CHILDREN_AFTER_BARS_LINE_16 = CountKind.declare(
    CATALOG, "mb479_dependent_children_after_bars_line_16", non_negative=True
)
"""Number of dependent children, MB479 line 16, after taking off those on social assistance and
those confined. Not a printed line."""

MB479_NET_INCOME_FAMILY_TAX_BENEFIT = AmountKind.declare(
    CATALOG, "mb479_net_income_family_tax_benefit", non_negative=False
)
"""The filer's net income from line 23600 of their return, before its floor, read for the higher net
income rule of Form MB479 lines 15 and 16. Signed; not a line of the form."""

MB479_SPOUSE_NET_INCOME_FAMILY_TAX_BENEFIT = AmountKind.declare(
    CATALOG, "mb479_spouse_net_income_family_tax_benefit", non_negative=False
)
"""Spouse's or common-law partner's net income from line 23600 of their return, the figure of
Schedule 5 line 4 read for the higher net income rule of Form MB479 lines 15 and 16. Signed; blank
where no figure is given. Not a line of the form."""

MB479_SPOUSE_OR_COMMON_LAW_PARTNER_FAMILY_TAX_BENEFIT = CountKind.declare(
    CATALOG, "mb479_spouse_or_common_law_partner_family_tax_benefit", non_negative=True
)
"""Spouse or common-law partner on December 31, read from the T1's checked answer for the higher net
income rule of Form MB479 lines 15 and 16: 1 or 0. Not a line of the form."""

MB479_PARTNER_FIGURE_NEEDED_FAMILY_TAX_BENEFIT = CountKind.declare(
    CATALOG, "mb479_partner_figure_needed_family_tax_benefit", non_negative=True
)
"""Whether the partner's net income is needed for Form MB479 lines 15 and 16: 1 when the filer had a
spouse or common-law partner on December 31 and counts a disabled dependant or a dependent child,
else 0. Not a line of the form."""

MB479_COMPARED_NET_INCOME_FAMILY_TAX_BENEFIT = AmountKind.declare(
    CATALOG, "mb479_compared_net_income_family_tax_benefit", non_negative=False
)
"""Net income to compare with the filer's for Form MB479 lines 15 and 16: the partner's when it is
needed, else the filer's own, which is never above itself. Signed; not a line of the form."""

MB479_HIGHER_INCOME_CLAIM_FAMILY_TAX_BENEFIT = CountKind.declare(
    CATALOG, "mb479_higher_income_claim_family_tax_benefit", non_negative=True
)
"""Whether the filer may claim the credits of Form MB479 lines 15 and 16, guide 5007-PC: "You can
claim this credit for a dependant if you are entitled to claim the family tax benefit for that
dependant on your Schedule MB428-A": 0 when the partner's net income is above the filer's, else
1."""

MB479_TOTAL_CREDITS_LINE_17 = AmountKind.declare(
    CATALOG, "mb479_total_credits_line_17", non_negative=True
)
"""Total credits, MB479 line 17 "Line 17 and line 61050: Add lines 7, 8, and 12 to 16. Total
credits": the basic credit of line 7 plus the credits of lines 8 and 12 to 16, each blank one taken
as 0."""

MB479_HOMEOWNER_RENTER_SENIOR_CREDITS_LINE_53 = AmountKind.declare(
    CATALOG, "mb479_homeowner_renter_senior_credits_line_53", non_negative=True
)
"""Homeowners, renters and seniors credits, MB479 line 53 "Line 53: Line 41 plus line 52 = ^": the
sum of the homeowners and renters credits (line 40, copied to line 41) and the seniors school tax
rebate (line 52), rounded to the cent."""

MB479_EIA_MSPD_NUMBER_LINE_56 = AmountKind.declare(
    CATALOG, "mb479_eia_mspd_number_line_56", non_negative=True
)
"""EIA or MSPD number, MB479 line 56 "Line 56 and line 61255: If you (or your spouse or common-law
partner) did receive EIA or MSPD payments from Manitoba in 2025, enter the number from box 14 of
your (or your spouse's or common-law partner's) Form T5007, Statement of Benefits (even if it is
0.00)": the number from box 14 of Form T5007, a caller input that is read as 1 when left out."""

MB479_GREEN_ENERGY_PURCHASER_CREDIT_LINE_67 = AmountKind.declare(
    CATALOG, "mb479_green_energy_purchaser_credit_line_67", non_negative=True
)
"""Green energy equipment tax credit (purchaser), MB479 line 67 "Line 67 and line 61380: Complete
Form T1294": the credit worked out on Form T1294, which is not built, a caller input that is read
as blank when left out."""

MB479_GEOTHERMAL_HEAT_PUMP_COST_LINE_68 = AmountKind.declare(
    CATALOG, "mb479_geothermal_heat_pump_cost_line_68", non_negative=True
)
"""Geothermal heat pump cost, MB479 line 68 "Line 68 and line 61390: 7.5% of the adjusted cost of
geothermal heat pumps": the adjusted cost of geothermal heat pumps the 7.5% is taken of, a caller
input that is read as blank when left out."""

MB479_GEOTHERMAL_HEAT_PUMP_CREDIT_LINE_68 = AmountKind.declare(
    CATALOG, "mb479_geothermal_heat_pump_credit_line_68", non_negative=True
)
"""Green energy equipment tax credit (manufacturer), MB479 line 68 "Line 68 and line 61390: 7.5% of
the adjusted cost of geothermal heat pumps": calculated, 7.5% of the adjusted cost of geothermal
heat pumps, rounded half-up to the cent."""

MB479_GREEN_ENERGY_CREDITS_LINE_69 = AmountKind.declare(
    CATALOG, "mb479_green_energy_credits_line_69", non_negative=True
)
"""Green energy credits, MB479 line 69 "Line 69: Line 67 plus line 68 = ^": calculated, line 67 plus
line 68, with a blank line 67 read as 0."""

MB479_BOOK_PUBLISHING_CREDIT_LINE_71 = AmountKind.declare(
    CATALOG, "mb479_book_publishing_credit_line_71", non_negative=True
)
"""Book publishing tax credit, MB479 line 71 "Line 71 and line 61430: Enter your book publishing
tax credit from Form T1299": the credit worked out on Form T1299, which is not built, a caller
input that is read as blank when left out."""

MB479_CULTURAL_INDUSTRIES_PRINTING_CREDIT_LINE_73 = AmountKind.declare(
    CATALOG, "mb479_cultural_industries_printing_credit_line_73", non_negative=True
)
"""Cultural industries printing tax credit, MB479 line 73 "Line 73 and line 61480: Cultural
industries printing tax credit (maximum $1,100,000)": the credit of the line, a caller input that is
read as blank when left out; the printed maximum $1,100,000 is checked by the step that reads it."""

MB479_CULTURAL_INDUSTRIES_PRINTING_CREDIT_MAXIMUM = AmountKind.declare(
    CATALOG, "mb479_cultural_industries_printing_credit_maximum", non_negative=True
)
"""Cultural industries printing tax credit maximum, printed on MB479 line 73 "(maximum $1,100,000)":
the printed maximum, from the `ca-mb/cultural_industries_printing_credit_maximum` dataset; the bound
line 73 cannot pass."""

MB479_CULTURAL_INDUSTRIES_PRINTING_CREDIT_CHECKED_LINE_73 = AmountKind.declare(
    CATALOG, "mb479_cultural_industries_printing_credit_checked_line_73", non_negative=True
)
"""Cultural industries printing tax credit, MB479 line 73 "Line 73 and line 61480: Cultural
industries printing tax credit (maximum $1,100,000)": the entered amount, passed on unchanged when
it is at most the printed maximum, blank when left out; above the maximum it is refused, not
capped."""

MB479_COMMUNITY_ENTERPRISE_DEVELOPMENT_TAX_CREDIT_LINE_75 = AmountKind.declare(
    CATALOG, "mb479_community_enterprise_development_tax_credit_line_75", non_negative=True
)
"""Community enterprise development tax credit, MB479 line 75 "Line 75 and line 61484: Enter your
Manitoba community enterprise development tax credit from line 4 of Form T1256": the credit worked
out on Form T1256, which is not built, a caller input that is read as blank when left out; the
line 75 step checks it against the printed maximum."""

MB479_COMMUNITY_ENTERPRISE_DEVELOPMENT_TAX_CREDIT_MAXIMUM = AmountKind.declare(
    CATALOG, "mb479_community_enterprise_development_tax_credit_maximum", non_negative=True
)
"""Community enterprise development tax credit maximum, printed on MB479 line 75 "(maximum
$27,000)": the printed maximum, from the `ca-mb/community_enterprise_development_tax_credit_maximum`
dataset; the bound line 75 cannot pass."""

MB479_COMMUNITY_ENTERPRISE_DEVELOPMENT_TAX_CREDIT_CHECKED_LINE_75 = AmountKind.declare(
    CATALOG,
    "mb479_community_enterprise_development_tax_credit_checked_line_75",
    non_negative=True,
)
"""Community enterprise development tax credit, MB479 line 75 "Line 75 and line 61484: Enter your
Manitoba community enterprise development tax credit from line 4 of Form T1256. (maximum
$27,000)": the entered amount, passed on unchanged when it is at most the printed maximum, blank
when left out; above the maximum it is refused, not capped."""

MB479_TEACHING_SUPPLIES_EXPENSES_LINE_79 = AmountKind.declare(
    CATALOG, "mb479_teaching_supplies_expenses_line_79", non_negative=True
)
"""Teaching expense tax credit, MB479 line 79 "Line 79: Eligible teaching supplies expenses
(maximum $1,000) Line 61495": the eligible teaching supplies expenses the 15% is taken of, a caller
input read as blank when left out; the printed maximum $1,000 is checked by the step that reads
it."""

MB479_TEACHING_SUPPLIES_EXPENSES_MAXIMUM = AmountKind.declare(
    CATALOG, "mb479_teaching_supplies_expenses_maximum", non_negative=True
)
"""Teaching supplies expenses maximum, printed on MB479 line 79 "(maximum $1,000)": the printed
maximum, from the `ca-mb/teaching_supplies_expenses_maximum` dataset; the bound line 79 cannot
pass."""

MB479_TEACHING_SUPPLIES_EXPENSES_CHECKED_LINE_79 = AmountKind.declare(
    CATALOG, "mb479_teaching_supplies_expenses_checked_line_79", non_negative=True
)
"""Teaching expense tax credit, MB479 line 79 "Line 79: Eligible teaching supplies expenses
(maximum $1,000) Line 61495": the entered amount, passed on unchanged when it is at most the printed
maximum, blank when left out; above the maximum it is refused, not capped."""

MB479_TEACHING_EXPENSE_CREDIT_LINE_79 = AmountKind.declare(
    CATALOG, "mb479_teaching_expense_credit_line_79", non_negative=True
)
"""Teaching expense tax credit, MB479 line 79 "Line 79: Eligible teaching supplies expenses
(maximum $1,000) Line 61495 multiplied by 15% =": calculated, the checked eligible teaching supplies
expenses multiplied by 15%, rounded half-up to the cent, with a blank entry read as 0."""

MB479_SCHOOL_TAXES_LINE_20 = AmountKind.declare(
    CATALOG, "mb479_school_taxes_line_20", non_negative=True
)
"""School taxes, MB479 line 20 "Line 20 and line 61120: School taxes (total of column C above)": the
column total as the filer gives it, an optional input read as blank when left out; line 22 reads
it as 0."""

MB479_HOMEOWNERS_ADVANCE_LINE_21 = AmountKind.declare(
    CATALOG, "mb479_homeowners_advance_line_21", non_negative=True
)
"""Homeowners affordability tax credit advance, MB479 line 21 "Line 21 and line 61140: Homeowners
affordability tax credit advance shown on your property tax statement (if not received, enter "0")
or amount credited to your municipal property tax account for a late-designation of your principal
residence.": an optional input read as blank when left out; lines 22 and 28 read it as 0."""

MB479_DAYS_AT_ADDRESS_LINE_24 = AmountKind.declare(
    CATALOG, "mb479_days_at_address_line_24", non_negative=True
)
"""Number of days at address, MB479 line 24 "Line 24: Number of days at address (total of column B
above) Line 61163 divided by 365 =": the column total as the filer gives it, an optional input
that is 0 when left out; line 24's own step checks it against the 365 and divides it."""

MB479_SCHOOL_TAXES_PLUS_ADVANCE_LINE_22 = AmountKind.declare(
    CATALOG, "mb479_school_taxes_plus_advance_line_22", non_negative=True
)
"""School taxes plus advance, MB479 line 22 "Line 22 and line 61160: Line 20 plus line 21 =":
line 20 plus line 21, each blank read as 0, rounded to the cent."""

MB479_HOMEOWNERS_BASE_AMOUNT_LINE_23 = AmountKind.declare(
    CATALOG, "mb479_homeowners_base_amount_line_23", non_negative=True
)
"""Base amount, MB479 line 23 "Line 23: Base amount 1,500": the printed 1,500, from the
`ca-mb/homeowners_credit_base_amount` dataset."""

MB479_DAYS_IN_YEAR = AmountKind.declare(CATALOG, "mb479_days_in_year", non_negative=True)
"""Days in the year, printed on MB479 line 24 "Line 61163 divided by 365 =": the printed 365, from
the `ca-mb/homeowners_credit_days_in_year` dataset; the bound and the divisor of line 24."""

MB479_DAYS_AT_ADDRESS_CHECKED_LINE_24 = AmountKind.declare(
    CATALOG, "mb479_days_at_address_checked_line_24", non_negative=True
)
"""Number of days at address, MB479 line 24 "Number of days at address (total of column B above)
Line 61163" with Note 1 "Enter the number of days in the year that you qualified": the days
entered, passed on unchanged when at most the 365 days of the year, refused above it."""

MB479_DAYS_DIVIDED_BY_365_LINE_24 = AmountKind.declare(
    CATALOG, "mb479_days_divided_by_365_line_24", non_negative=True
)
"""Number of days at address divided by 365, MB479 line 24 "Number of days at address (total of
column B above) Line 61163 divided by 365 =": the checked days over the 365 days of the year,
rounded through the `ca-mb/homeowners_credit_days_ratio_rounding` dataset."""

MB479_HOMEOWNERS_CREDIT_BY_DAYS_LINE_25 = AmountKind.declare(
    CATALOG, "mb479_homeowners_credit_by_days_line_25", non_negative=True
)
"""Homeowners credit by days, MB479 line 25 "Line 25: Line 23 multiplied by line 24 =": line 23
multiplied by line 24 (the days at address divided by 365), rounded to the cent."""

MB479_HOMEOWNERS_CREDIT_BEFORE_ADVANCE_LINE_26 = AmountKind.declare(
    CATALOG, "mb479_homeowners_credit_before_advance_line_26", non_negative=True
)
"""Homeowners credit before the advance, MB479 line 26 "Line 26: Enter whichever is less: amount
from line 22 or line 25.": the lesser of line 22 and line 25."""

MB479_AGE_16_OR_OLDER = CountKind.declare(CATALOG, "mb479_age_16_or_older", non_negative=True)
"""Aged 16 or older at the end of the year, as the Manitoba guide 5007-PC makes it a condition of
the homeowners affordability tax credit (MB479 line 28): the T1's `ca/age_16_or_older` (worked out
once from the year of birth), 1 or 0; blank when the year is blank, which line 28 reads as 1."""

MB479_HOMEOWNERS_CREDIT_BEFORE_AGE_CHECK = AmountKind.declare(
    CATALOG, "mb479_homeowners_credit_before_age_check", non_negative=True
)
"""Homeowners affordability tax credit before the age check, MB479 line 28 "Line 26 minus line 27
(if negative, enter "0")": line 26 less the advance of line 21, not below 0, to the cent."""

MB479_HOMEOWNERS_CREDIT_CONDITIONS_COUNT_LINE_28 = CountKind.declare(
    CATALOG, "mb479_homeowners_credit_conditions_count_line_28", non_negative=True
)
"""Line 28 multiplier, MB479 line 28: 0 when the filer was under 16 at the end of the year or was
not a resident of Manitoba at the end of the year (the guide's "Individuals who qualify"), else 1,
from the `ca-mb/homeowners_and_renters_credits_conditions` dataset. Not a printed line."""

MB479_HOMEOWNERS_AFFORDABILITY_CREDIT_LINE_28 = AmountKind.declare(
    CATALOG, "mb479_homeowners_affordability_credit_line_28", non_negative=True
)
"""Homeowners affordability tax credit, MB479 line 28 "Line 28: Line 26 minus line 27 (if negative,
enter "0") Homeowners affordability tax credit =": line 26 minus line 27 (a copy of line 21, blank
read as 0), not below 0, rounded to the cent, and 0 when under 16 at the end of the year or not a
resident of Manitoba at its end."""

MB479_RENT_PAID_LINE_30 = AmountKind.declare(CATALOG, "mb479_rent_paid_line_30", non_negative=True)
"""Rent paid, MB479 line 30 "Line 30 and line 61165: Rent paid (total of column B above)": the
column total as the filer gives it, an optional input that is 0 when left out; line 39 takes
the lesser of it and line 38."""

MB479_MONTHS_RENTED_LINE_37 = AmountKind.declare(
    CATALOG, "mb479_months_rented_line_37", non_negative=True
)
"""Number of months, MB479 line 37 "Line 37 and line 61167: Number of months (total of column C
above)": the column total as the filer gives it, an optional input that is 0 when left out; line 38
multiplies line 36 by it."""

MB479_MONTHS_RENTED_CHECKED_LINE_37 = AmountKind.declare(
    CATALOG, "mb479_months_rented_checked_line_37", non_negative=True
)
"""Number of months, MB479 line 37 "Number of months (total of column C above)" against line 34
"Number of months in the year 12": the months entered, passed on unchanged when at most the 12
months of the year, refused above it."""

MB479_RENTERS_BASE_AMOUNT_LINE_31 = AmountKind.declare(
    CATALOG, "mb479_renters_base_amount_line_31", non_negative=True
)
"""Base amount, MB479 line 31 "Line 31: Base amount 903.57": the printed 903.57, from the
`ca-mb/renters_credit_base_amount` dataset."""

MB479_RENTERS_FAMILY_INCOME_AMOUNT = AmountKind.declare(
    CATALOG, "mb479_renters_family_income_amount", non_negative=True
)
"""Family income multiplied by 0.8214%, MB479 line 32 "Line 32: Amount from line 6 multiplied by
0.8214% (maximum $328.57) =": line 6 times the `ca-mb/renters_credit_income_rate` dataset, rounded
to the cent, before the printed maximum is applied."""

MB479_RENTERS_FAMILY_INCOME_MAXIMUM = AmountKind.declare(
    CATALOG, "mb479_renters_family_income_maximum", non_negative=True
)
"""Family income amount maximum, printed on MB479 line 32 "(maximum $328.57)": the printed
maximum, from the `ca-mb/renters_credit_income_maximum` dataset. Not a line of the form."""

MB479_RENTERS_FAMILY_INCOME_REDUCTION_LINE_32 = AmountKind.declare(
    CATALOG, "mb479_renters_family_income_reduction_line_32", non_negative=True
)
"""Family income amount, MB479 line 32 "Line 32: Amount from line 6 multiplied by 0.8214% (maximum
$328.57) =": the product of line 6 and 0.8214%, or the printed maximum when the product is above
it."""

MB479_RENTERS_BASE_LESS_REDUCTION_LINE_33 = AmountKind.declare(
    CATALOG, "mb479_renters_base_less_reduction_line_33", non_negative=True
)
"""Line 31 minus line 32, MB479 line 33 "Line 33: Line 31 minus line 32 =", rounded to the cent."""

MB479_RENTERS_MONTHS_IN_YEAR_LINE_34 = AmountKind.declare(
    CATALOG, "mb479_renters_months_in_year_line_34", non_negative=True
)
"""Number of months in the year, MB479 line 34 "Line 34: Number of months in the year 12": the
printed 12, from the `ca-mb/renters_credit_months_in_year` dataset."""

MB479_RENTERS_AGE_65_OR_OLDER = CountKind.declare(
    CATALOG, "mb479_renters_age_65_or_older", non_negative=True
)
"""Aged 65 or older at the end of the year as MB479 line 35 reads it ("If you (or your spouse or
common-law partner) were 65 years of age or older at the end of the year, complete lines 31 to 35"):
the T1's `ca/age_65_or_older` (worked out once there from the year of birth), taken from the export
of `ca/t1_lines_copied_by_provinces` by `core/first_record_count`: 1 or 0, blank when the year is
blank, which line 35 reads as 0. The spouse or common-law partner is not modelled."""

MB479_RENTERS_MONTHLY_AMOUNT_BEFORE_AGE_CHECK = AmountKind.declare(
    CATALOG, "mb479_renters_monthly_amount_before_age_check", non_negative=True
)
"""Line 33 divided by line 34, MB479 line 35 "Line 35: Line 33 divided by line 34 =", before the
age check: rounded to the cent through the `ca-mb/cent_rounding` dataset."""

MB479_RENTERS_MONTHLY_AMOUNT_LINE_35 = AmountKind.declare(
    CATALOG, "mb479_renters_monthly_amount_line_35", non_negative=True
)
"""Line 33 divided by line 34, MB479 line 35 "Line 35: Line 33 divided by line 34 =": the
quotient when the filer was 65 or older at the end of the year, 0 when both were under 65
("enter \"0\" on line 35")."""

MB479_RENTERS_MONTHLY_MINIMUM = AmountKind.declare(
    CATALOG, "mb479_renters_monthly_minimum", non_negative=True
)
"""Monthly minimum, printed on MB479 line 36 "Enter whichever is more: amount from line 35 or
$47.91.": the printed 47.91, from the `ca-mb/renters_credit_monthly_minimum` dataset. Not a line
of the form."""

MB479_RENTERS_MONTHLY_CREDIT_LINE_36 = AmountKind.declare(
    CATALOG, "mb479_renters_monthly_credit_line_36", non_negative=True
)
"""Monthly credit, MB479 line 36 "Line 36: Enter whichever is more: amount from line 35 or $47.91.":
the greater of line 35 and the 47.91, not rounded."""

MB479_RENTERS_CREDIT_BY_MONTHS_LINE_38 = AmountKind.declare(
    CATALOG, "mb479_renters_credit_by_months_line_38", non_negative=True
)
"""Renters credit by months, MB479 line 38 "Line 38: Line 36 multiplied by line 37 =": line 36
times the number of months, rounded to the cent."""

MB479_RENTERS_AGE_16_OR_OLDER = CountKind.declare(
    CATALOG, "mb479_renters_age_16_or_older", non_negative=True
)
"""Aged 16 or older at the end of the year, as the Manitoba guide 5007-PC makes it a condition of
the renters affordability tax credit (MB479 line 39): the T1's `ca/age_16_or_older` (worked out
once from the year of birth), 1 or 0; blank when the year is blank, which line 39 reads as 1."""

MB479_RENTERS_CREDIT_BEFORE_AGE_CHECK = AmountKind.declare(
    CATALOG, "mb479_renters_credit_before_age_check", non_negative=True
)
"""Renters tax credit before the age check, MB479 line 39 "Enter whichever is less: amount from
line 30 or line 38": the lesser of the rent paid and line 38."""

MB479_RENTERS_CREDIT_CONDITIONS_COUNT_LINE_39 = CountKind.declare(
    CATALOG, "mb479_renters_credit_conditions_count_line_39", non_negative=True
)
"""Line 39 multiplier, MB479 line 39: 0 when the filer was under 16 at the end of the year or was
not a resident of Manitoba at the end of the year (the guide's "Individuals who qualify"), else 1,
from the `ca-mb/homeowners_and_renters_credits_conditions` dataset. Not a printed line."""

MB479_RENTERS_CREDIT_LINE_39 = AmountKind.declare(
    CATALOG, "mb479_renters_credit_line_39", non_negative=True
)
"""Renters tax credit, MB479 line 39 "Line 39: Enter whichever is less: amount from line 30 or line
38. Renters tax credit": the lesser of the rent paid and line 38 when the filer was 16 or older at
the end of the year, 0 when under 16 or not a resident of Manitoba at the end of the year."""

MB479_HOMEOWNERS_AND_RENTERS_CREDITS_LINE_40 = AmountKind.declare(
    CATALOG, "mb479_homeowners_and_renters_credits_line_40", non_negative=True
)
"""Homeowners and renters credits, MB479 line 40 "Line 40: Line 29 plus line 39 =": line 29 (a
copy of line 28, the homeowners affordability tax credit) plus line 39, rounded to the cent."""

MB479_SCHOOL_TAXES_OVER_CREDIT_BEFORE_MAXIMUM_LINE_44 = AmountKind.declare(
    CATALOG, "mb479_school_taxes_over_credit_before_maximum_line_44", non_negative=True
)
"""School taxes over the homeowners credit before its maximum, MB479 line 44 "Line 42 minus line 43
(if negative, enter "0") (maximum $235) =" before the maximum: line 42 (a copy of line 22) less
line 43 (a copy of line 26), not below 0, to the cent."""

MB479_SCHOOL_TAXES_OVER_CREDIT_LINE_44 = AmountKind.declare(
    CATALOG, "mb479_school_taxes_over_credit_line_44", non_negative=True
)
"""School taxes over the homeowners credit, MB479 line 44 "Line 44: Line 42 minus line 43 (if
negative, enter "0") (maximum $235) =": line 42 minus line 43, not below 0, then at most the printed
maximum of $235, claimed at the maximum and not refused above it."""

MB479_SENIORS_REBATE_BASE_AMOUNT_LINE_46 = AmountKind.declare(
    CATALOG, "mb479_seniors_rebate_base_amount_line_46", non_negative=True
)
"""Base amount, MB479 line 46 "Line 46: Base amount 40,000.00": the printed 40,000.00, from the
`ca-mb/seniors_school_tax_rebate_base_amount` dataset."""

MB479_SENIORS_REBATE_INCOME_OVER_BASE_LINE_47 = AmountKind.declare(
    CATALOG, "mb479_seniors_rebate_income_over_base_line_47", non_negative=True
)
"""Family income over the base amount, MB479 line 47 "Line 47: Line 45 minus line 46 (if negative,
enter "0") =": line 45 (a copy of line 6) minus line 46, not below 0, rounded to the cent."""

MB479_SENIORS_REBATE_INCOME_REDUCTION_LINE_49 = AmountKind.declare(
    CATALOG, "mb479_seniors_rebate_income_reduction_line_49", non_negative=True
)
"""Seniors school tax rebate income reduction, MB479 line 49 "Line 49: Line 47 multiplied by the
percentage from line 48 =": line 47 multiplied by the printed 1% of line 48, rounded to the cent."""

MB479_SENIORS_REBATE_BEFORE_DAYS_LINE_50 = AmountKind.declare(
    CATALOG, "mb479_seniors_rebate_before_days_line_50", non_negative=True
)
"""Seniors school tax rebate before the days at address, MB479 line 50 "Line 50: Line 44 minus line
49 (if negative, enter "0") =": line 44 minus line 49, not below 0, rounded to the cent."""

MB479_SENIORS_REBATE_INCOME_LIMIT = AmountKind.declare(
    CATALOG, "mb479_seniors_rebate_income_limit", non_negative=True
)
"""Family income limit of the seniors school tax rebate, printed on MB479 page 4 "Your family income
(line 6) is less than $63,500": the printed 63,500, from the
`ca-mb/seniors_school_tax_rebate_income_limit` dataset."""

MB479_SENIORS_REBATE_INCOME_UNDER_LIMIT = AmountKind.declare(
    CATALOG, "mb479_seniors_rebate_income_under_limit", non_negative=True
)
"""Family income limit less family income, MB479 page 4 "Your family income (line 6) is less than
$63,500": the limit minus line 6, not below 0, rounded to the cent; 0.00 when family income is not
less than the limit."""

MB479_SENIORS_REBATE_INCOME_GATE = AmountKind.declare(
    CATALOG, "mb479_seniors_rebate_income_gate", non_negative=True
)
"""Family income gate of the seniors school tax rebate, MB479 page 4 "Your family income (line 6) is
less than $63,500": 1 where the limit less line 6 is at least one cent, 0 where it is 0.00, from
the `ca-mb/seniors_school_tax_rebate_income_gate` dataset."""

MB479_SENIORS_REBATE_BEFORE_CONDITIONS = AmountKind.declare(
    CATALOG, "mb479_seniors_rebate_before_conditions", non_negative=True
)
"""Seniors school tax rebate before the conditions, MB479 line 52 "Line 52: Line 50 multiplied by
line 51 Seniors school tax rebate =": line 50 multiplied by line 51 (a copy of line 24), rounded to
the cent."""

MB479_SENIORS_REBATE_AFTER_INCOME_CONDITION = AmountKind.declare(
    CATALOG, "mb479_seniors_rebate_after_income_condition", non_negative=True
)
"""Seniors school tax rebate after the family income condition, MB479 line 52 "Complete lines 42 to
52 if all of the following conditions are met: ... Your family income (line 6) is less than
$63,500": the figure before the conditions times the income gate, rounded to the cent."""

MB479_SENIORS_SCHOOL_TAX_REBATE_CONDITIONS_COUNT_LINE_52 = CountKind.declare(
    CATALOG, "mb479_seniors_school_tax_rebate_conditions_count_line_52", non_negative=True
)
"""Line 52 multiplier, MB479 line 52: 0 when the filer was not 65 or older at the end of the year or
was not a resident of Manitoba at the end of the year (the guide's "Individuals who qualify"), else
1, from the `ca-mb/seniors_school_tax_rebate_conditions` dataset. Not a printed line."""

MB479_SENIORS_SCHOOL_TAX_REBATE_LINE_52 = AmountKind.declare(
    CATALOG, "mb479_seniors_school_tax_rebate_line_52", non_negative=True
)
"""Seniors school tax rebate, MB479 line 52 "Line 52: Line 50 multiplied by line 51 Seniors school
tax rebate =": calculated, line 50 multiplied by line 51 (a copy of line 24), 0 unless family income
is under $63,500 and the filer is 65 or older and was a resident of Manitoba at the end of the year
(blank age read as 0), rounded to the cent."""

MB479_RENTAL_HOUSING_CONSTRUCTION_INCENTIVE_TAX_CREDIT_LINE_80 = AmountKind.declare(
    CATALOG,
    "mb479_rental_housing_construction_incentive_tax_credit_line_80",
    non_negative=True,
)
"""Rental housing construction incentive tax credit, MB479 line 80 "Line 80: Certificate number:
Line 61496 Tax credit amount from your certificate": the credit amount on the certificate, a caller
input that is read as blank when left out; the certificate number is not read."""

MB428_BRACKET_TAX_AT_START_LINE_7 = AmountKind.declare(
    CATALOG, "mb428_bracket_tax_at_start_line_7", non_negative=True
)
"""Tax at the start of the column, MB428 line 7 "Line 7: 0.00" (5,076.00; 11,833.50): the printed
tax at the start of the column of lines 2 to 8 that line 1 falls in. Column 3 is unbounded, so it is
never blank."""

MB479_FAMILY_INCOME_LINE_6 = AmountKind.declare(
    CATALOG, "mb479_family_income_line_6", non_negative=True
)
"""Family income, MB479 line 6: line 5 of column 1 (you) plus line 5 of column 2 (your spouse or
common-law partner), the amount that later lines refer to as "Amount from line 6". Column 2 is built
from the partner's figures and is 0 when it is not completed."""

MB479_REDUCTION_LINE_18 = AmountKind.declare(CATALOG, "mb479_reduction_line_18", non_negative=True)
"""Reduction, MB479 line 18: the amount from line 6 multiplied by 1%, the printed rate held in the
`ca-mb/personal_tax_credit_reduction_rate` dataset, rounded half-up to the cent."""

MB479_FERTILITY_TREATMENT_EXPENSES_LINE_61 = AmountKind.declare(
    CATALOG, "mb479_fertility_treatment_expenses_line_61", non_negative=True
)
"""Fertility treatment expenses, MB479 line 61 "Line 61: Eligible medical expenses for fertility
treatments Line 61268 multiplied by 40% (maximum $16,000)": the eligible medical expenses of the
first box, a caller input that is read as blank when left out."""

MB428_T691_AMOUNT_LINE_66 = AmountKind.declare(
    CATALOG, "mb428_t691_amount_line_66", non_negative=True
)
"""Form T691 amount, MB428 line 66 "Line 66: Form T691: line 1 minus line 2 of Part 7": a record
total of the T691's export (`ca/t691_line_1_minus_line_2_of_part_7`), 0 when the caller leaves
it out. The 50% multiplication step reads it. The kind keeps the non-negative declaration it
already had; the one refusal of a negative figure is at the T691."""

MB479_PAID_WORK_EXPERIENCE_CREDIT_LINE_63 = AmountKind.declare(
    CATALOG, "mb479_paid_work_experience_credit_line_63", non_negative=True
)
"""Paid work experience tax credit, MB479 line 63 "Line 63 and line 61310: Paid work experience tax
credit": the credit of the line, a caller input that is read as blank when left out."""

MB479_PERSONAL_TAX_CREDIT_LINE_19 = AmountKind.declare(
    CATALOG, "mb479_personal_tax_credit_line_19", non_negative=True
)
"""Personal tax credit, MB479 line 19 "Line 19: Line 17 minus line 18 (if negative, enter "0")
Enter this amount on line 54. Personal tax credit =": line 17 and line 18 (total credits less the
reduction, not below 0), rounded to the cent."""

MB479_CREDITS_LINE_55 = AmountKind.declare(CATALOG, "mb479_credits_line_55", non_negative=True)
"""Credits, MB479 line 55 "Line 55: Line 53 plus line 54 =": line 53 (the homeowner, renter and
senior credits) plus line 54 (a copy of line 19), rounded to the cent."""

MB479_CREDITS_LINE_57 = AmountKind.declare(CATALOG, "mb479_credits_line_57", non_negative=True)
"""Credits, MB479 line 57 "Line 57: If you entered a number on line 56, multiply line 55 by line
56. Otherwise, enter the amount from line 55.": line 55 multiplied by line 56, a blank line 56 read
as 1, rounded to the cent."""

MB479_CREDITS_LINE_60 = AmountKind.declare(CATALOG, "mb479_credits_line_60", non_negative=True)
"""Credits, MB479 line 60 "Line 60: Line 58 plus line 59 =": line 58 (a copy of line 57) plus line
59 (the primary caregiver tax credit, blank read as 0), rounded to the cent."""

MB479_FERTILITY_TREATMENT_CREDIT_BEFORE_MAXIMUM_LINE_61 = AmountKind.declare(
    CATALOG, "mb479_fertility_treatment_credit_before_maximum_line_61", non_negative=True
)
"""Fertility treatment tax credit before its maximum, MB479 line 61 "Line 61: Eligible medical
expenses for fertility treatments Line 61268 multiplied by 40% (maximum $16,000) =" before the
maximum: the eligible medical expenses multiplied by 40%."""

MB479_FERTILITY_TREATMENT_CREDIT_LINE_61 = AmountKind.declare(
    CATALOG, "mb479_fertility_treatment_credit_line_61", non_negative=True
)
"""Fertility treatment tax credit, MB479 line 61 "Line 61: Eligible medical expenses for fertility
treatments Line 61268 multiplied by 40% (maximum $16,000) =": calculated, the eligible medical
expenses multiplied by 40%, then at most the printed maximum of $16,000."""

MB479_CREDITS_LINE_62 = AmountKind.declare(CATALOG, "mb479_credits_line_62", non_negative=True)
"""Credits, MB479 line 62 "Line 62: Line 60 plus line 61 =": line 60 plus line 61 (the fertility
treatment tax credit, already at most its $16,000 maximum), rounded to the cent."""

MB479_CREDITS_LINE_64 = AmountKind.declare(CATALOG, "mb479_credits_line_64", non_negative=True)
"""Credits, MB479 line 64 "Line 64: Line 62 plus line 63 =": line 62 plus line 63 (the paid work
experience tax credit, an optional input a caller leaves blank, read as 0), rounded to the cent."""

MB479_CREDITS_LINE_66 = AmountKind.declare(CATALOG, "mb479_credits_line_66", non_negative=True)
"""Credits, MB479 line 66 "Line 66: Line 64 plus line 65 =": line 64 plus line 65 (the odour control
credit, an optional input a caller leaves blank, read as 0), rounded to the cent."""

MB479_CREDITS_LINE_70 = AmountKind.declare(CATALOG, "mb479_credits_line_70", non_negative=True)
"""Credits, MB479 line 70 "Line 70: Line 66 plus line 69 = ^": line 66 plus line 69 (the green
energy credits), rounded to the cent."""

MB479_CREDITS_LINE_72 = AmountKind.declare(CATALOG, "mb479_credits_line_72", non_negative=True)
"""Credits, MB479 line 72 "Line 72: Line 70 plus line 71 = ^": line 70 plus line 71 (the book
publishing credit, an optional input a caller leaves blank, read as 0), rounded to the cent."""

MB479_CREDITS_LINE_74 = AmountKind.declare(CATALOG, "mb479_credits_line_74", non_negative=True)
"""Credits, MB479 line 74 "Line 74: Line 72 plus line 73 = ^": line 72 plus line 73 (the cultural
industries printing credit, checked against its printed maximum, blank when left out and read as 0),
rounded to the cent."""

MB479_CREDITS_LINE_76 = AmountKind.declare(CATALOG, "mb479_credits_line_76", non_negative=True)
"""Credits, MB479 line 76 "Line 76: Line 74 plus line 75 = ^": line 74 plus line 75 (the community
enterprise development tax credit, an optional input a caller leaves blank, read as 0), rounded to
the cent."""

MB479_CREDITS_LINE_78 = AmountKind.declare(CATALOG, "mb479_credits_line_78", non_negative=True)
"""Credits, MB479 line 78 "Line 78: Line 76 plus line 77 = ^": line 76 plus line 77 (the employee
share purchase tax credit, an optional input a caller leaves blank, read as 0), rounded to the
cent."""

AVERAGE_TAX_RATE = AmountKind.declare(CATALOG, "average_tax_rate", non_negative=True)
"""Average tax rate on the take-home basis, the Manitoba return summary's own figure (no form prints
it): the income tax, CPP (Schedule 8 lines 25 and 28), EI (T2204 line 16) together divided by the
salary (`ca/return_employment_income`), as a fraction, so 0.1598 is 15.98%. Paid credits are not
in it. It is 0 when the salary is 0."""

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

MARGINAL_MANITOBA_BRACKET_RATE = AmountKind.declare(
    CATALOG, "marginal_manitoba_bracket_rate", non_negative=True
)
"""Manitoba bracket rate on a further dollar of salary, MB428 line 5 "Line 5: Rate" times the part
left in the taxable income. An exact product, not printed on the form."""

MARGINAL_MANITOBA_PHASE_OUT_RATE = AmountKind.declare(
    CATALOG, "marginal_manitoba_phase_out_rate", non_negative=True
)
"""Manitoba phase-out rate on a further dollar of salary: the phase-out rate (per dollar of net
income) times the part left in the net income. An exact product, not printed on the form."""

MARGINAL_MANITOBA_CREDIT_RATE = AmountKind.declare(
    CATALOG, "marginal_manitoba_credit_rate", non_negative=True
)
"""Manitoba non-refundable tax credit rate, MB428 line 52: the `ca-mb/credit_rate` dataset as it
is, with none of the cent rounding the credit box applies. A rate, not printed as its own
figure."""

MARGINAL_MANITOBA_CONTRIBUTION_CREDIT_RATE = AmountKind.declare(
    CATALOG, "marginal_manitoba_contribution_credit_rate", non_negative=True
)
"""Manitoba credit rate on the CPP base and EI of a further dollar of salary: the credit-earning
contribution rate times the Manitoba credit rate (MB428 lines 19, 21 and 52), the Manitoba tax the
contributions take off. An exact product, not printed on the form."""

MARGINAL_MANITOBA_RATE_AFTER_CREDITS = AmountKind.declare(
    CATALOG, "marginal_manitoba_rate_after_credits", non_negative=True
)
"""Manitoba rate on a further dollar of salary after the CPP base and EI credits, before the
gate. An exact difference, floored at zero, not printed on the form."""

FAMILY_TAX_BENEFIT_RETURN = AmountKind.declare(
    CATALOG, "family_tax_benefit_return", non_negative=True
)
"""Family tax benefit, Schedule MB428-A line 12 "Line 10 minus line 11 (if negative, enter "0")":
the one amount of the schedule's export totalled into the return summary's own artifact, the base
of the family tax benefit gate."""

FAMILY_TAX_BENEFIT_GATE = AmountKind.declare(CATALOG, "family_tax_benefit_gate", non_negative=True)
"""Family tax benefit gate: 0 where the family tax benefit (Schedule MB428-A line 12) is 0.00 and 1
where it is at least one cent, from the `ca-mb/marginal_rate_gate` dataset: the benefit falls with
income only while it is above zero. A plain figure, not printed on the form."""

MARGINAL_FAMILY_TAX_BENEFIT_RATE = AmountKind.declare(
    CATALOG, "marginal_family_tax_benefit_rate", non_negative=True
)
"""Family tax benefit rate, Schedule MB428-A line 11 "multiplied by 9%": the
`ca-mb/family_tax_benefit_rate` dataset as it is, with none of the cent rounding the box applies.
A rate, not printed as its own figure."""

MARGINAL_FAMILY_TAX_BENEFIT_FALL = AmountKind.declare(
    CATALOG, "marginal_family_tax_benefit_fall", non_negative=True
)
"""Fall of the family tax benefit for each further dollar of net income: 9% while the benefit
(Schedule MB428-A line 12) is above zero, 0 elsewhere. An exact product, not printed on the
form."""

MARGINAL_FAMILY_TAX_BENEFIT_CREDIT_RATE = AmountKind.declare(
    CATALOG, "marginal_family_tax_benefit_credit_rate", non_negative=True
)
"""Manitoba tax the fall of the family tax benefit adds for each further dollar of net income: the
fall times the Manitoba credit rate (MB428 line 52). An exact product, not printed on the form."""

MARGINAL_MANITOBA_FAMILY_TAX_BENEFIT_RATE = AmountKind.declare(
    CATALOG, "marginal_manitoba_family_tax_benefit_rate", non_negative=True
)
"""Manitoba tax the fall of the family tax benefit adds for each further dollar of salary: the
credit rate of the fall times the part of a further dollar left in the net income. An exact
product, not printed on the form."""

MARGINAL_AGE_INCOME_OVER_THRESHOLD = AmountKind.declare(
    CATALOG, "marginal_age_income_over_threshold", non_negative=True
)
"""Worksheet MB428 age amount line 4 "Line 2 minus line 3 (if negative, enter \"0\")": the net
income over the age threshold, the one amount of MB428's export totalled into the return
summary's own artifact, the base of the age threshold gate."""

MARGINAL_AGE_AMOUNT_CLAIMED = AmountKind.declare(
    CATALOG, "marginal_age_amount_claimed", non_negative=True
)
"""MB428 line 10 before the check against the printed maximum (0.00 for a filer born after 1960,
with no year of birth, or at a net income of 52,602.00 or more): the one amount of MB428's export
totalled into the return summary's own artifact, the base of the age amount gate."""

MARGINAL_AGE_THRESHOLD_GATE = AmountKind.declare(
    CATALOG, "marginal_age_threshold_gate", non_negative=True
)
"""Age threshold gate: 0 where the net income over the age threshold (Worksheet MB428 line 4) is
0.00 and 1 where it is at least one cent, from the `ca-mb/marginal_rate_gate` dataset: the age
amount is falling only over its threshold. A plain figure, not printed on the form."""

MARGINAL_AGE_AMOUNT_GATE = AmountKind.declare(
    CATALOG, "marginal_age_amount_gate", non_negative=True
)
"""Age amount gate: 0 where the age amount claimed (MB428 line 10 before the maximum check) is 0.00
and 1 where it is at least one cent, from the `ca-mb/marginal_rate_gate` dataset: the age amount
falls only while an amount is claimed. A plain figure, not printed on the form."""

MARGINAL_AGE_RATE = AmountKind.declare(CATALOG, "marginal_age_rate", non_negative=True)
"""Age amount reduction rate, Worksheet MB428 age amount line 5 "Applicable rate 15%": the
`ca-mb/age_rate` dataset as it is, with none of the cent rounding the line 6 box applies. A rate,
not printed as its own figure."""

MARGINAL_AGE_REDUCTION_RATE_OVER_THRESHOLD = AmountKind.declare(
    CATALOG, "marginal_age_reduction_rate_over_threshold", non_negative=True
)
"""The age amount reduction rate where the net income is over the age threshold, 0 at or under it.
An exact product, not printed on the form."""

MARGINAL_AGE_REDUCTION_RATE = AmountKind.declare(
    CATALOG, "marginal_age_reduction_rate", non_negative=True
)
"""Fall of the age amount (MB428 line 10) for each further dollar of net income: 15% where the net
income is over the threshold and an age amount is still claimed, 0 elsewhere. An exact product,
not printed on the form."""

MARGINAL_AGE_PHASE_DOWN_NET_INCOME_RATE = AmountKind.declare(
    CATALOG, "marginal_age_phase_down_net_income_rate", non_negative=True
)
"""Fall of the age amount for each further dollar of salary: its fall per dollar of net income
times the part of a further dollar left in the net income. An exact product, not printed on the
form."""

MARGINAL_MANITOBA_AGE_CREDIT_RATE = AmountKind.declare(
    CATALOG, "marginal_manitoba_age_credit_rate", non_negative=True
)
"""Manitoba tax the fall of the age amount adds for each further dollar of salary: the fall of the
age amount times the Manitoba credit rate (MB428 line 52). An exact product, not printed on the
form."""

MANITOBA_BRACKET_RATE_RETURN = AmountKind.declare(
    CATALOG, "manitoba_bracket_rate_return", non_negative=True
)
"""Manitoba bracket rate, MB428 line 5 "Line 5: Rate": the printed rate of the column that line 1
falls in (10.8%, 12.75% or 17.4%), read from MB428 into the return summary. The form fills one
column, so the line is never blank."""

MANITOBA_TAX_AFTER_CREDITS_RETURN = AmountKind.declare(
    CATALOG, "manitoba_tax_after_credits_return", non_negative=True
)
"""Manitoba tax after the credits, MB428 line 65 "Line 60 minus line 64 (if negative, enter "0")":
the one amount of MB428's export totalled into the return summary's own artifact, the base of the
Manitoba rate gate."""

MANITOBA_RATE_GATE = AmountKind.declare(CATALOG, "manitoba_rate_gate", non_negative=True)
"""Manitoba rate gate: 0 where the Manitoba tax after the credits (MB428 line 65) is 0.00 and 1
where it is at least one cent, from the `ca-mb/marginal_rate_gate` dataset. A plain figure, not
printed on the form."""

MANITOBA_PHASE_OUT_AMOUNT_RETURN = AmountKind.declare(
    CATALOG, "manitoba_phase_out_amount_return", non_negative=True
)
"""Basic personal amount reduction, Worksheet MB428 line 8 "Line 6 multiplied by line 7": the one
amount of the worksheet's export totalled into the return summary's own artifact, the base of the
reduction slope."""

MANITOBA_BASIC_PERSONAL_AMOUNT_RETURN = AmountKind.declare(
    CATALOG, "manitoba_basic_personal_amount_return", non_negative=True
)
"""Basic personal amount, Worksheet MB428 line 9 "Line 1 minus line 8 (if negative, enter "0")": the
one amount of the worksheet's export totalled into the return summary's own artifact, the base of
the basic personal amount gate."""

MANITOBA_BASE_AMOUNT_RETURN = AmountKind.declare(
    CATALOG, "manitoba_base_amount_return", non_negative=True
)
"""Base amount, Worksheet MB428 line 7 "Line 7: Base amount 15,780.00": the one amount of the
worksheet's export totalled into the return summary's own artifact, the dividend of the phase-out
ratio."""

MANITOBA_INCOME_THRESHOLD_RETURN = AmountKind.declare(
    CATALOG, "manitoba_income_threshold_return", non_negative=True
)
"""Income threshold, Worksheet MB428 line 5 "Line 5: Income threshold 200,000.00": the one amount of
the worksheet's export totalled into the return summary's own artifact, the divisor of the phase-out
ratio."""

MANITOBA_BASIC_PERSONAL_AMOUNT_GATE = AmountKind.declare(
    CATALOG, "manitoba_basic_personal_amount_gate", non_negative=True
)
"""Manitoba basic personal amount gate: 0 where the basic personal amount (Worksheet MB428 line 9)
is 0.00 and 1 where it is at least one cent, from the `ca-mb/marginal_rate_gate` dataset: the
phase-out counts only up to the net income where the amount reaches zero (400,000). A plain figure,
not printed on the form."""

MANITOBA_REDUCTION_SLOPE = AmountKind.declare(
    CATALOG, "manitoba_reduction_slope", non_negative=True
)
"""Manitoba reduction slope: 0 where the basic personal amount reduction (Worksheet MB428 line 8) is
0.00 and the printed 10.8% of MB428 line 52 where it is at least one cent, from the
`ca-mb/reduction_slope` dataset, with no rounding: the credit rate of the amount that falls away
above a net income of 200,000. Not printed on the form."""

MANITOBA_PHASE_OUT_RATIO = AmountKind.declare(
    CATALOG, "manitoba_phase_out_ratio", non_negative=True
)
"""Manitoba phase-out ratio: Worksheet MB428 line 7 over line 5 (15,780 / 200,000 = 0.0789), the
amount the basic personal amount falls by for each further dollar of net income. Exact. Not printed
on the form."""

MANITOBA_PHASE_OUT_CREDIT_RATE = AmountKind.declare(
    CATALOG, "manitoba_phase_out_credit_rate", non_negative=True
)
"""Manitoba phase-out credit rate: the phase-out ratio times the reduction slope (0.0789 x 0.108 =
0.0085212), the credit a further dollar of net income takes away where the reduction is above
zero. Exact. Not printed on the form."""

MANITOBA_PHASE_OUT_RATE = AmountKind.declare(CATALOG, "manitoba_phase_out_rate", non_negative=True)
"""Manitoba phase-out rate: the basic personal amount gate (line 9 above zero) times the phase-out
credit rate: 0.0085212 inside the range where the basic personal amount falls with income, 0
outside it. Exact. Not printed on the form."""

MANITOBA_BRACKET_RATE_WITH_PHASE_OUT = AmountKind.declare(
    CATALOG, "manitoba_bracket_rate_with_phase_out", non_negative=True
)
"""Manitoba bracket rate with the phase-outs on a further dollar of salary: the bracket rate plus
the basic personal amount phase-out rate and the family tax benefit rate, each times the part
left in the income, since a further dollar of income also takes away part of those credit amounts.
Exact. Not printed on the form."""

MANITOBA_MARGINAL_RATE = AmountKind.declare(CATALOG, "manitoba_marginal_rate", non_negative=True)
"""Manitoba marginal rate: the bracket rate with the phase-out, less the credit on the CPP base and
EI, where the Manitoba tax after the credits (MB428 line 65) is above zero, and 0 where it is not:
the Manitoba tax on a further dollar of salary, on the return summary. Not printed on the form."""

MARGINAL_TAX_RATE = AmountKind.declare(CATALOG, "marginal_tax_rate", non_negative=True)
"""Marginal tax rate on the take-home basis: the change in the T1 line 43500 income tax, the CPP
and the EI (T2204 line 16) per further dollar of salary, the sum of the federal marginal rate, the
Manitoba marginal rate and the contribution rate (Manitoba has no surtax or health premium), on the
return summary. Calculated from the forms' rates, not printed on the form."""
