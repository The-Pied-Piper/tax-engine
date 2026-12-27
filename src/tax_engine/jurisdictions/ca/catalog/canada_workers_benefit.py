"""The federal catalog: the Canada workers benefit.

The Canada workers benefit lines.
"""

from __future__ import annotations

from tax_engine.domain.kinds import AmountKind, CountKind
from tax_engine.jurisdictions.ca.catalog.base import CATALOG

CWB_EMPLOYMENT_INCOME = AmountKind.declare(CATALOG, "cwb_employment_income", non_negative=True)
"""Employment income for the Canada workers benefit, Schedule 6 line 1 "Employment income and other
employment income from line 10100 and line 10400 of the return": the employment income and the
other employment income added. The take-home sum adds line 10400 (`ca/other_employment_income`,
which reads as 0 when the filer has none) to line 10100. The quote is from Schedule 6 (5000-S6)."""

CWB_EMPLOYMENT_INCOME_LINE_10100 = AmountKind.declare(
    CATALOG, "cwb_employment_income_line_10100", non_negative=True
)
"""Schedule 6 line 1, the part from T1 line 10100 (employment income): the T1's line, read as the
form's export."""

CWB_OTHER_EMPLOYMENT_INCOME_LINE_10400 = AmountKind.declare(
    CATALOG, "cwb_other_employment_income_line_10400", non_negative=True
)
"""Schedule 6 line 1, the part from T1 line 10400 (other employment income): the T1's line, read as
the form's export."""

CWB_UCCB_INCOME_LINE_11700 = AmountKind.declare(
    CATALOG, "cwb_uccb_income_line_11700", non_negative=True
)
"""Schedule 6 line 11, the part from T1 line 11700 (UCCB): the T1's line, read as the form's
export."""

CWB_RDSP_INCOME_LINE_12500 = AmountKind.declare(
    CATALOG, "cwb_rdsp_income_line_12500", non_negative=True
)
"""Schedule 6 line 11, the part from T1 line 12500 (RDSP income): the T1's line, read as the form's
export."""

CWB_UCCB_REPAYMENT_LINE_21300 = AmountKind.declare(
    CATALOG, "cwb_uccb_repayment_line_21300", non_negative=True
)
"""Schedule 6 line 9, the part from T1 line 21300 (UCCB repayment): the T1's line, read as the
form's export."""

CWB_RDSP_INCOME_REPAYMENT_LINE_23200 = AmountKind.declare(
    CATALOG, "cwb_rdsp_income_repayment_line_23200", non_negative=True
)
"""Schedule 6 line 9, the part from T1 line 23200 (RDSP income repayment): the T1's line, read as
the form's export."""

CWB_UCCB_AND_RDSP_REPAYMENT_LINE_9 = AmountKind.declare(
    CATALOG, "cwb_uccb_and_rdsp_repayment_line_9", non_negative=True
)
"""Schedule 6 line 9 "Total of universal child care benefit (UCCB) repayment (line 21300 of the
return) and registered disability savings plan (RDSP) income repayment (included on line 23200 of
the return)": the sum of the two T1 line exports (`schedule_6_line_9.yaml`), added into line 10."""

WORKING_INCOME = AmountKind.declare(CATALOG, "working_income", non_negative=True)
"""Working income, Schedule 6 line 5 "Add lines 1 to 4. Enter the result, even if it is "0".
Working income". The take-home sum has line 1 only: line 1 "Employment income and other employment
income from line 10100 and line 10400 of the return" (the employment income and the other
employment income, see CWB_EMPLOYMENT_INCOME). Lines 2 "Taxable scholarships, fellowships,
bursaries, and artists' project grants from line 13010 of the return", 3 "Total self-employment
income from lines 13500, 13700, 13900, 14100, and 14300 of the return (excluding losses) (Note 2)",
and 4 "Tax-exempt working income earned on a reserve" (`ca/cwb_tax_exempt_working_income`) are not
built, so they are not added here.

This is column 1 ("You") only; line 6 "Add the amounts from line 5 in columns 1 and 2. Enter this
amount on line 16. Family working income" adds column 2 (`ca/cwb_spouse_working_income`), see
`ca/cwb_family_working_income`."""

CWB_NET_INCOME_LINE_7 = AmountKind.declare(CATALOG, "cwb_net_income_line_7", non_negative=False)
"""Your column, Schedule 6 line 7 "Net income from line 23600 of the return (or the amount you would
have entered if the instructions on line 23600 said "if negative, show in brackets")": the net
income of the T1 return before its floor, read from the signed T1 net income export
(`ca/net_income_signed`, not the floored `ca/net_income`). Column 1 ("You") only; line 7 of
column 2 is for the eligible spouse. The form asks for the amount with a negative shown in
brackets, so the kind is signed."""

CWB_NET_INCOME_TOTAL_LINE_10 = AmountKind.declare(CATALOG, "cwb_net_income_total_line_10")
"""Your column, Schedule 6 Part B line 10 "Add lines 7 to 9.": the net income of line 7 "Net income
from line 23600 of the return (or the amount you would have entered if the instructions on line
23600 said "if negative, show in brackets")" (here the signed T1 net income, `ca/net_income_signed`;
Form T1206 is not built), plus lines 8 and 9. Line 8 is "Total of net exempt income earned on a
reserve" (`ca/cwb_tax_exempt_net_income`, zero unless the election is yes), and line 9 is "Total of
universal child care benefit (UCCB) repayment (line 21300 of the return) and registered disability
savings plan (RDSP) income repayment (included on line 23200 of the return)" (the UCCB and RDSP
income repayments of the other payments worksheet). The take-home calculator builds only line 7 and
does not add lines 8 and 9. The form prints no "(if negative, enter "0")" on line 10, so the kind is
signed."""

CWB_NET_INCOME_LESS_UCCB_RDSP_LINE_12 = AmountKind.declare(
    CATALOG, "cwb_net_income_less_uccb_rdsp_line_12", non_negative=True
)
"""Your column, Schedule 6 Part B line 12 "Line 10 minus line 11 (if negative, enter "0")": line 11
is "Total of UCCB (line 11700 of the return) and RDSP income (line 12500 of the return)" (the UCCB
and RDSP income of the other payments worksheet)."""

CWB_FAMILY_WORKING_INCOME = AmountKind.declare(
    CATALOG, "cwb_family_working_income", non_negative=True
)
"""Family working income, Schedule 6 Part A line 6 "Add the amounts from line 5 in columns 1 and 2.
Enter this amount on line 16. Family working income". The take-home sum has line 5 of column 1
(`ca/working_income`) and column 2, the eligible spouse's (`ca/cwb_spouse_working_income`, an
optional input, 0 when left out)."""

CWB_FAMILY_NET_INCOME_LINE_13 = AmountKind.declare(
    CATALOG, "cwb_family_net_income_line_13", non_negative=True
)
"""Schedule 6 Part B line 13 "Add the amounts from line 12 in columns 1 and 2. If you had an
eligible spouse, continue at line 14; if not, continue at line 15.": the line 12 of column 1
(`ca/cwb_net_income_less_uccb_rdsp_line_12`) and column 2, the eligible spouse's line 12
(`ca/cwb_spouse_net_income_less_uccb_rdsp_line_12`)."""

CWB_SPOUSE_WORKING_INCOME = AmountKind.declare(
    CATALOG, "cwb_spouse_working_income", non_negative=True
)
"""Schedule 6 line 5, column 2 "Your eligible spouse", working income ("Add lines 1 to 4. Enter the
result, even if it is "0". Working income"): the optional input of
schedule_6_line_5_column_2_inputs.yaml, the amount as the filer gives it, 0 when left out."""

CWB_SPOUSE_OR_COMMON_LAW_PARTNER = CountKind.declare(
    CATALOG, "cwb_spouse_or_common_law_partner", non_negative=True
)
"""Had a spouse or common-law partner, as Schedule 6 (5000-S6) reads it before line 38101: the
T1's spouse or common-law partner answer
(`ca/spouse_or_common_law_partner_on_december_31_checked`), taken by `core/first_record_count`,
1 or 0, never blank. Not a line of the form."""

CWB_ELIGIBLE_SPOUSE_LINE_38101 = CountKind.declare(
    CATALOG, "cwb_eligible_spouse_line_38101", non_negative=True
)
"""Eligible spouse answer, Schedule 6 (5000-S6) line 38101 "Do you have an eligible spouse? 1 Yes or
2 No": 1 for yes, 0 for no, read as the spouse or common-law partner answer when the caller gives
none."""

CWB_ELIGIBLE_SPOUSE_CHECKED_LINE_38101 = CountKind.declare(
    CATALOG, "cwb_eligible_spouse_checked_line_38101", non_negative=True
)
"""Eligible spouse answer, checked, Schedule 6 (5000-S6) line 38101 "Do you have an eligible spouse?
1 Yes or 2 No": the answer, refused above 1 so that it cannot be answered twice."""

CWB_ELIGIBLE_DEPENDANT_LINE_38100 = CountKind.declare(
    CATALOG, "cwb_eligible_dependant_line_38100", non_negative=True
)
"""Eligible dependant answer, Schedule 6 (5000-S6) line 38100 "Do you have an eligible dependant? 1
Yes or 2 No": 1 for yes, 0 for no, read as the T1's parent answer when the caller gives none."""

CWB_ELIGIBLE_DEPENDANT_CHECKED_LINE_38100 = CountKind.declare(
    CATALOG, "cwb_eligible_dependant_checked_line_38100", non_negative=True
)
"""Eligible dependant answer, checked, Schedule 6 (5000-S6) line 38100 "Do you have an eligible
dependant? 1 Yes or 2 No": the answer, refused above 1 so that it cannot be answered twice."""

CWB_DEPENDANT_CUSTODY_AND_CONTROL_CHILD = CountKind.declare(
    CATALOG, "cwb_dependant_custody_and_control_child", non_negative=True
)
"""Child under the filer's custody and control, Schedule 6 (5000-S6): a child includes a person
under your custody and control who was wholly dependent on you for support. 1 for yes, 0 for no,
read as 0 when the caller gives none. Not a line of the form."""

CWB_DEPENDANT_CUSTODY_AND_CONTROL_CHILD_CHECKED = CountKind.declare(
    CATALOG, "cwb_dependant_custody_and_control_child_checked", non_negative=True
)
"""Child under the filer's custody and control, checked, Schedule 6 (5000-S6): the answer, refused
above 1 so that it cannot be answered twice. Not a line of the form."""

CWB_DEPENDANT_KINSHIP_CHILD = CountKind.declare(
    CATALOG, "cwb_dependant_kinship_child", non_negative=True
)
"""Kinship or close relationship program child, Schedule 6 (5000-S6): a child you lived with and
cared for under a kinship or close relationship program can still be an eligible dependant. 1 for
yes, 0 for no, read as 0 when the caller gives none. Not a line of the form."""

CWB_DEPENDANT_KINSHIP_CHILD_CHECKED = CountKind.declare(
    CATALOG, "cwb_dependant_kinship_child_checked", non_negative=True
)
"""Kinship or close relationship program child, checked, Schedule 6 (5000-S6): the answer, refused
above 1 so that it cannot be answered twice. Not a line of the form."""

CWB_DEPENDANT_ELIGIBLE_FOR_CWB = CountKind.declare(
    CATALOG, "cwb_dependant_eligible_for_cwb", non_negative=True
)
"""Dependant eligible for the CWB, Schedule 6 (5000-S6): an eligible dependant was not eligible for
the CWB. 1 for yes, 0 for no, read as 0 when the caller gives none. Not a line of the form."""

CWB_DEPENDANT_ELIGIBLE_FOR_CWB_CHECKED = CountKind.declare(
    CATALOG, "cwb_dependant_eligible_for_cwb_checked", non_negative=True
)
"""Dependant eligible for the CWB, checked, Schedule 6 (5000-S6): the answer, refused above 1 so
that it cannot be answered twice. Not a line of the form."""

CWB_DEPENDANT_DIED_AFTER_JUNE_30_NOT_LIVING_WITH_YOU = CountKind.declare(
    CATALOG, "cwb_dependant_died_after_june_30_not_living_with_you", non_negative=True
)
"""Dependant died after June 30 without living with the filer on the date of death, Schedule 6
(5000-S6): an eligible dependant who died after June 30 lived with you on the date of death. 1 for
yes, 0 for no, read as 0 when the caller gives none. Not a line of the form."""

CWB_DEPENDANT_DIED_AFTER_JUNE_30_NOT_LIVING_WITH_YOU_CHECKED = CountKind.declare(
    CATALOG, "cwb_dependant_died_after_june_30_not_living_with_you_checked", non_negative=True
)
"""Dependant died after June 30 without living with the filer on the date of death, checked,
Schedule 6 (5000-S6): the answer, refused above 1 so that it cannot be answered twice. Not a
line of the form."""

CWB_DEPENDANT_NOT_LIVING_WITH_YOU_ON_DECEMBER_31 = CountKind.declare(
    CATALOG, "cwb_dependant_not_living_with_you_on_december_31", non_negative=True
)
"""Your dependant did not live with you on December 31, and did not die after June 30, Schedule 6
(5000-S6): a condition of an eligible dependant ("They were under 19 years of age and lived with
you on December 31, 2025"). 1 for yes, which means the dependant is not an eligible dependant, 0
for no, read as 0 when the caller gives none. Not a line of the form."""

CWB_DEPENDANT_NOT_LIVING_WITH_YOU_ON_DECEMBER_31_CHECKED = CountKind.declare(
    CATALOG, "cwb_dependant_not_living_with_you_on_december_31_checked", non_negative=True
)
"""Schedule 6 (5000-S6) dependant not living with you on December 31, checked: the answer, refused
above 1 so that it cannot be answered twice. Not a line of the form."""

CWB_DEPENDANT_DIED_ON_OR_BEFORE_JUNE_30 = CountKind.declare(
    CATALOG, "cwb_dependant_died_on_or_before_june_30", non_negative=True
)
"""Your dependant died on or before June 30, Schedule 6 (5000-S6): a condition of an eligible
dependant ("or, if they died after June 30, 2025, they lived with you on the date of death"). 1
for yes, which means the dependant is not an eligible dependant, 0 for no, read as 0 when the
caller gives none. Not a line of the form."""

CWB_DEPENDANT_DIED_ON_OR_BEFORE_JUNE_30_CHECKED = CountKind.declare(
    CATALOG, "cwb_dependant_died_on_or_before_june_30_checked", non_negative=True
)
"""Schedule 6 (5000-S6) dependant died on or before June 30, checked: the answer, refused
above 1 so that it cannot be answered twice. Not a line of the form."""

CWB_DEPENDANT_19_OR_OLDER_ON_DECEMBER_31 = CountKind.declare(
    CATALOG, "cwb_dependant_19_or_older_on_december_31", non_negative=True
)
"""Your dependant was 19 years of age or older on December 31, or, if they died after June 30,
would have been, Schedule 6 (5000-S6): a condition of an eligible dependant ("They were under 19
years of age and lived with you on December 31, 2025"). 1 for yes, which means the dependant is
not an eligible dependant, 0 for no, read as 0 when the caller gives none. Not a line of the
form."""

CWB_DEPENDANT_19_OR_OLDER_ON_DECEMBER_31_CHECKED = CountKind.declare(
    CATALOG, "cwb_dependant_19_or_older_on_december_31_checked", non_negative=True
)
"""Schedule 6 (5000-S6) dependant 19 or older on December 31, checked: the answer, refused
above 1 so that it cannot be answered twice. Not a line of the form."""

CWB_DEPENDANT_PARTNER_CHILD = CountKind.declare(
    CATALOG, "cwb_dependant_partner_child", non_negative=True
)
"""Child of your spouse or common-law partner, Schedule 6 (5000-S6): "They were your or your
spouse's or common-law partner's child". 1 for yes, which satisfies the child condition of an
eligible dependant on its own, 0 for no, read as 0 when the caller gives none. Not a line of the
form."""

CWB_DEPENDANT_PARTNER_CHILD_CHECKED = CountKind.declare(
    CATALOG, "cwb_dependant_partner_child_checked", non_negative=True
)
"""Child of your spouse or common-law partner, checked, Schedule 6 (5000-S6): the answer, refused
above 1 so that it cannot be answered twice. Not a line of the form."""

CWB_RESIDED_WITH_CHILD = CountKind.declare(CATALOG, "cwb_resided_with_child", non_negative=True)
"""Resided with your child, Schedule 6 (5000-S6): the opening condition "you resided with your
spouse or common-law partner or your child". 1 for yes, 0 for no, read as 0 when the caller
gives none. Not a line of the form."""

CWB_RESIDED_WITH_CHILD_CHECKED = CountKind.declare(
    CATALOG, "cwb_resided_with_child_checked", non_negative=True
)
"""Resided with your child, checked, Schedule 6 (5000-S6): the answer, refused above 1 so that it
cannot be answered twice. Not a line of the form."""

CWB_PARTNER_DIED_ON_OR_BEFORE_JUNE_30 = CountKind.declare(
    CATALOG, "cwb_partner_died_on_or_before_june_30", non_negative=True
)
"""Partner died on or before June 30, Schedule 6 (5000-S6): an eligible spouse who died in the year
counts only if they died after June 30 ("if they died after June 30, 2025, they were your cohabiting
spouse or common-law partner on the date of death"). 1 for yes, 0 for no, read as 0 when the caller
gives none. Not a line of the form."""

CWB_PARTNER_DIED_ON_OR_BEFORE_JUNE_30_CHECKED = CountKind.declare(
    CATALOG, "cwb_partner_died_on_or_before_june_30_checked", non_negative=True
)
"""Partner died on or before June 30, checked, Schedule 6 (5000-S6): the answer, refused above 1 so
that it cannot be answered twice. Not a line of the form."""

CWB_PARTNER_SEPARATE_AND_APART_90_DAYS = CountKind.declare(
    CATALOG, "cwb_partner_separate_and_apart_90_days", non_negative=True
)
"""Separate and apart for 90 days or more including December 31, Schedule 6 (5000-S6): a condition
of an eligible spouse ("An eligible spouse is a person who meets all of the following
conditions"). 1 for yes, which means the spouse or common-law partner is not an eligible spouse,
0 for no, read as 0 when the caller gives none. Not a line of the form."""

CWB_PARTNER_SEPARATE_AND_APART_90_DAYS_CHECKED = CountKind.declare(
    CATALOG, "cwb_partner_separate_and_apart_90_days_checked", non_negative=True
)
"""Separate and apart for 90 days or more including December 31, checked, Schedule 6 (5000-S6): the
answer, refused above 1 so that it cannot be answered twice. Not a line of the form."""

CWB_PARTNER_NOT_RESIDENT_THROUGHOUT_YEAR = CountKind.declare(
    CATALOG, "cwb_partner_not_resident_throughout_year", non_negative=True
)
"""Not a resident of Canada throughout the year, Schedule 6 (5000-S6): a condition of an eligible
spouse ("An eligible spouse is a person who meets all of the following conditions"). 1 for yes,
which means the spouse or common-law partner is not an eligible spouse, 0 for no, read as 0 when
the caller gives none. Not a line of the form."""

CWB_PARTNER_NOT_RESIDENT_THROUGHOUT_YEAR_CHECKED = CountKind.declare(
    CATALOG, "cwb_partner_not_resident_throughout_year_checked", non_negative=True
)
"""Not a resident of Canada throughout the year, checked, Schedule 6 (5000-S6): the answer, refused
above 1 so that it cannot be answered twice. Not a line of the form."""

CWB_PARTNER_FULL_TIME_STUDENT_MORE_THAN_13_WEEKS = CountKind.declare(
    CATALOG, "cwb_partner_full_time_student_more_than_13_weeks", non_negative=True
)
"""Full-time student for more than 13 weeks, Schedule 6 (5000-S6): the printed condition on the
spouse or common-law partner ("enrolled as a full-time student at a designated educational
institution for a total of more than 13 weeks in the year, unless ... an eligible dependant at
the end of the year"). 1 for yes, 0 for no, read as 0 when the caller gives none. The exclusion
applies only without an eligible dependant (`ca/cwb_eligible_dependant`). Not a line of the
form."""

CWB_PARTNER_FULL_TIME_STUDENT_MORE_THAN_13_WEEKS_CHECKED = CountKind.declare(
    CATALOG, "cwb_partner_full_time_student_more_than_13_weeks_checked", non_negative=True
)
"""Full-time student for more than 13 weeks, checked, Schedule 6 (5000-S6): the answer, refused
above 1 so that it cannot be answered twice. Not a line of the form."""

CWB_PARTNER_CONFINED_90_DAYS = CountKind.declare(
    CATALOG, "cwb_partner_confined_90_days", non_negative=True
)
"""Confined to a prison or similar institution for 90 days or more, Schedule 6 (5000-S6): a
condition of an eligible spouse ("An eligible spouse is a person who meets all of the following
conditions"). 1 for yes, which means the spouse or common-law partner is not an eligible spouse,
0 for no, read as 0 when the caller gives none. Not a line of the form."""

CWB_PARTNER_CONFINED_90_DAYS_CHECKED = CountKind.declare(
    CATALOG, "cwb_partner_confined_90_days_checked", non_negative=True
)
"""Confined to a prison or similar institution for 90 days or more, checked, Schedule 6 (5000-S6):
the answer, refused above 1 so that it cannot be answered twice. Not a line of the form."""

CWB_PARTNER_EXEMPT_FROM_INCOME_TAX = CountKind.declare(
    CATALOG, "cwb_partner_exempt_from_income_tax", non_negative=True
)
"""Exempt from income tax in Canada (diplomat or family member), Schedule 6 (5000-S6): a condition
of an eligible spouse ("An eligible spouse is a person who meets all of the following
conditions"). 1 for yes, which means the spouse or common-law partner is not an eligible spouse,
0 for no, read as 0 when the caller gives none. Not a line of the form."""

CWB_PARTNER_EXEMPT_FROM_INCOME_TAX_CHECKED = CountKind.declare(
    CATALOG, "cwb_partner_exempt_from_income_tax_checked", non_negative=True
)
"""Exempt from income tax in Canada (diplomat or family member), checked, Schedule 6 (5000-S6): the
answer, refused above 1 so that it cannot be answered twice. Not a line of the form."""

CWB_PARTNER_DIED_AFTER_JUNE_30_NOT_COHABITING_ON_DATE_OF_DEATH = CountKind.declare(
    CATALOG, "cwb_partner_died_after_june_30_not_cohabiting_on_date_of_death", non_negative=True
)
"""Died after June 30 and not cohabiting on the date of death, Schedule 6 (5000-S6): a condition of
an eligible spouse ("An eligible spouse is a person who meets all of the following conditions").
1 for yes, which means the spouse or common-law partner is not an eligible spouse, 0 for no, read
as 0 when the caller gives none. Not a line of the form."""

CWB_PARTNER_DIED_AFTER_JUNE_30_NOT_COHABITING_ON_DATE_OF_DEATH_CHECKED = CountKind.declare(
    CATALOG,
    "cwb_partner_died_after_june_30_not_cohabiting_on_date_of_death_checked",
    non_negative=True,
)
"""Died after June 30 and not cohabiting on the date of death, checked, Schedule 6 (5000-S6): the
answer, refused above 1 so that it cannot be answered twice. Not a line of the form."""

CWB_PARTNER_DIED_AFTER_JUNE_30_OTHER_PARTNER_ON_DECEMBER_31 = CountKind.declare(
    CATALOG, "cwb_partner_died_after_june_30_other_partner_on_december_31", non_negative=True
)
"""Died after June 30 and you had another partner on December 31, Schedule 6 (5000-S6): a condition
of an eligible spouse ("An eligible spouse is a person who meets all of the following
conditions"). 1 for yes, which means the spouse or common-law partner is not an eligible spouse,
0 for no, read as 0 when the caller gives none. Not a line of the form."""

CWB_PARTNER_DIED_AFTER_JUNE_30_OTHER_PARTNER_ON_DECEMBER_31_CHECKED = CountKind.declare(
    CATALOG,
    "cwb_partner_died_after_june_30_other_partner_on_december_31_checked",
    non_negative=True,
)
"""Died after June 30 and you had another partner on December 31, checked, Schedule 6 (5000-S6): the
answer, refused above 1 so that it cannot be answered twice. Not a line of the form."""

CWB_ELIGIBLE_SPOUSE = CountKind.declare(CATALOG, "cwb_eligible_spouse", non_negative=True)
"""Had an eligible spouse as Schedule 6 reads it ("Complete columns 1 and 2 if you had an eligible
spouse on December 31, 2025. If not, complete column 1 only."): 1 only with a spouse or common-law
partner (`ca/cwb_spouse_or_common_law_partner`) and a yes on line 38101
(`ca/cwb_eligible_spouse_checked_line_38101`) and no death on or before June 30
(`ca/cwb_partner_died_on_or_before_june_30_checked`) and no failed condition among the remaining
printed ones (`ca/cwb_partner_separate_and_apart_90_days_checked` and the six
others declared above), else 0, never blank. Not a line of the
form."""

CWB_SPOUSE_WORKING_INCOME_LINE_5 = AmountKind.declare(
    CATALOG, "cwb_spouse_working_income_line_5", non_negative=True
)
"""Schedule 6 line 5, column 2: the input (`ca/cwb_spouse_working_income`) for a filer with an
eligible spouse, 0 for one without. Lines 6 and 14 read it."""

CWB_ELIGIBLE_SPOUSE_EXEMPT_INCOME_LINE_8 = AmountKind.declare(
    CATALOG, "cwb_eligible_spouse_exempt_income_line_8", non_negative=True
)
"""Schedule 6 line 8, column 2: the input
(`ca/cwb_spouse_tax_exempt_income_line_8`) for a filer with
an eligible spouse, 0 for one without."""

CWB_ELIGIBLE_SPOUSE_UCCB_AND_RDSP_REPAYMENT_LINE_9 = AmountKind.declare(
    CATALOG, "cwb_eligible_spouse_uccb_and_rdsp_repayment_line_9", non_negative=True
)
"""Schedule 6 line 9, column 2: the input (`ca/cwb_spouse_uccb_and_rdsp_repayment_line_9`) for a
filer with an eligible spouse, 0 for one without."""

CWB_ELIGIBLE_SPOUSE_UCCB_AND_RDSP_INCOME_LINE_11 = AmountKind.declare(
    CATALOG, "cwb_eligible_spouse_uccb_and_rdsp_income_line_11", non_negative=True
)
"""Schedule 6 line 11, column 2: the input
(`ca/cwb_spouse_uccb_and_rdsp_income_line_11`) for a filer
with an eligible spouse, 0 for one without."""

CWB_SPOUSE_NET_INCOME_ENTERED_LINE_7 = AmountKind.declare(
    CATALOG, "cwb_spouse_net_income_entered_line_7"
)
"""Schedule 6 line 7, column 2 as read from the partner's net income, before the test of whether the
filer had an eligible spouse. Signed. Not a line of the form."""

CWB_SPOUSE_TAX_EXEMPT_INCOME_LINE_8 = AmountKind.declare(
    CATALOG, "cwb_spouse_tax_exempt_income_line_8", non_negative=True
)
"""Schedule 6 line 8, column 2 "Your eligible spouse" ("Total of net exempt income earned on a
reserve (line 10026 of Form T90) and the tax-exempt portion of any allowance received as an
emergency volunteer (line 10105 of the return)"): an optional input, 0 when left out."""

CWB_SPOUSE_UCCB_AND_RDSP_REPAYMENT_LINE_9 = AmountKind.declare(
    CATALOG, "cwb_spouse_uccb_and_rdsp_repayment_line_9", non_negative=True
)
"""Schedule 6 line 9, column 2 "Your eligible spouse" ("Total of universal child care benefit
(UCCB) repayment (line 21300 of the return) and registered disability savings plan (RDSP) income
repayment (included on line 23200 of the return)"): an optional input, 0 when left out."""

CWB_SPOUSE_UCCB_AND_RDSP_INCOME_LINE_11 = AmountKind.declare(
    CATALOG, "cwb_spouse_uccb_and_rdsp_income_line_11", non_negative=True
)
"""Schedule 6 line 11, column 2 "Your eligible spouse" ("Total of UCCB (line 11700 of the return)
and RDSP income (line 12500 of the return)"): an optional input, 0 when left out."""

CWB_SPOUSE_NET_INCOME_LINE_7 = AmountKind.declare(
    CATALOG, "cwb_spouse_net_income_line_7", non_negative=False
)
"""Schedule 6 line 7, column 2 "Your eligible spouse" ("Net income from line 23600 of the return"):
the partner's net income Schedule 5 line 4 asks for
(`ca/schedule_5.spouse_net_income_line_4_if_spouse`),
the same figure, so it is read from there. Signed, as the form prints no floor; blank when
the filer gave no partner net income."""

CWB_SPOUSE_NET_INCOME_TOTAL_LINE_10 = AmountKind.declare(
    CATALOG, "cwb_spouse_net_income_total_line_10"
)
"""Schedule 6 line 10, column 2 "Your eligible spouse" ("Add lines 7 to 9."). Signed, as the form
prints no floor."""

CWB_SPOUSE_NET_INCOME_LESS_UCCB_RDSP_LINE_12 = AmountKind.declare(
    CATALOG, "cwb_spouse_net_income_less_uccb_rdsp_line_12", non_negative=True
)
"""Schedule 6 line 12, column 2 "Your eligible spouse" ("Line 10 minus line 11 (if negative, enter
"0")")."""

CWB_SECONDARY_EARNER_YOU = AmountKind.declare(
    CATALOG, "cwb_secondary_earner_you", non_negative=True
)
"""Schedule 6 line 14, the first printed amount: "whichever is less from column 1: amount from line
5 or line 12". Not a line of the form."""

CWB_SECONDARY_EARNER_SPOUSE = AmountKind.declare(
    CATALOG, "cwb_secondary_earner_spouse", non_negative=True
)
"""Schedule 6 line 14, the second printed amount: "whichever is less from column 2: amount from
line 5 or line 12". Not a line of the form."""

CWB_SPOUSE_WORKS_MORE = CountKind.declare(CATALOG, "cwb_spouse_works_more", non_negative=True)
"""Schedule 6 line 14's test, "If your working income (line 5) is less than your eligible spouse's
working income": 1 when it is, else 0. Not a line of the form."""

CWB_SECONDARY_EARNER_LESSER = AmountKind.declare(
    CATALOG, "cwb_secondary_earner_lesser", non_negative=True
)
"""Schedule 6 line 14 before its printed maximum: the column 1 amount when the filer's working
income is less than the eligible spouse's, else the column 2 amount. Not a line of the form."""

CWB_SECONDARY_EARNER_EXEMPTION = AmountKind.declare(
    CATALOG, "cwb_secondary_earner_exemption", non_negative=True
)
"""Schedule 6 line 14 "Secondary earner exemption (maximum $16,386)": the lesser of the chosen
column's line 5 and line 12, not above the printed maximum (a dataset figure). 0 for a filer whose
eligible spouse has no working income. Line 15 subtracts it."""

ADJUSTED_FAMILY_NET_INCOME = AmountKind.declare(CATALOG, "adjusted_family_net_income")
"""Adjusted family net income, Schedule 6 line 15 "Line 13 minus line 14 Enter this amount on line
23 and line 35. Adjusted family net income": line 13 (`ca/cwb_family_net_income_line_13`) less line
14 (`ca/cwb_secondary_earner_exemption`, 0 with no eligible spouse). Signed: the form prints no "if
negative, enter 0" on this line."""

CWB_REDUCTION_THRESHOLD = AmountKind.declare(CATALOG, "cwb_reduction_threshold", non_negative=True)
"""Canada workers benefit reduction threshold, Schedule 6 line 24 "If you had an eligible spouse or
an eligible dependant, enter $30,639. If not, enter $26,855.": the base amount for a filer with no
eligible spouse and no eligible dependant, here $26,855, the printed figure taken whole. Line 25
takes it as line 24, "Line 23 minus line 24 (if negative, enter "0")"."""

CWB_BASE_AMOUNT = AmountKind.declare(CATALOG, "cwb_base_amount", non_negative=True)
"""Schedule 6 line 17 "Base amount 3,000.00": the $3,000 base amount of the Canada workers benefit,
a dataset figure, claimed whole."""

CWB_WORKING_INCOME_OVER_BASE_AMOUNT = AmountKind.declare(
    CATALOG, "cwb_working_income_over_base_amount", non_negative=True
)
"""Schedule 6 Step 2 (Basic CWB) line 18 "Line 16 minus line 17 (if negative, enter "0")": line 16
(a copy of line 6, `ca/cwb_family_working_income`) less line 17 (`ca/cwb_base_amount`), floored at
zero."""

CWB_WORKING_INCOME_RATE_LINE_20 = AmountKind.declare(
    CATALOG, "cwb_working_income_rate_line_20", non_negative=True
)
"""Schedule 6 line 20 "Line 18 multiplied by the percentage from line 19": line 18
(`ca/cwb_working_income_over_base_amount`) times the 27% of line 19 (`ca/cwb_rate`), to the cent."""

CWB_BASIC_BENEFIT_LINE_22 = AmountKind.declare(
    CATALOG, "cwb_basic_benefit_line_22", non_negative=True
)
"""Schedule 6 line 22 "Enter whichever is less: amount from line 20 or line 21.": the lesser of
line 20 (`ca/cwb_working_income_rate_line_20`) and line 21 (`ca/cwb_maximum`), the basic CWB before
reduction."""

CWB_NET_INCOME_OVER_BASE_AMOUNT = AmountKind.declare(
    CATALOG, "cwb_net_income_over_base_amount", non_negative=True
)
"""Schedule 6 Step 2 (Basic CWB) line 25 "Line 23 minus line 24 (if negative, enter "0")": line 23
(a copy of line 15, `ca/adjusted_family_net_income`) less line 24 (`ca/cwb_reduction_threshold`),
floored at zero."""

CWB_REDUCTION_LINE_27 = AmountKind.declare(CATALOG, "cwb_reduction_line_27", non_negative=True)
"""Schedule 6 line 27 "Line 25 multiplied by the percentage from line 26": line 25
(`ca/cwb_net_income_over_base_amount`) times the 15% of line 26 (`ca/cwb_reduction_rate`), to the
cent."""

CWB_FILER_NOT_RESIDENT_THROUGHOUT_YEAR = CountKind.declare(
    CATALOG, "cwb_filer_not_resident_throughout_year", non_negative=True
)
"""Not a resident of Canada throughout the year, Schedule 6 (5000-S6): a condition on the filer's
own claim ("You cannot claim the CWB if any of the following conditions apply to you"). 1 for
yes, which means the filer cannot claim the benefit, 0 for no, read as 0 when the caller gives
none. Not a line of the form."""

CWB_FILER_NOT_RESIDENT_THROUGHOUT_YEAR_CHECKED = CountKind.declare(
    CATALOG, "cwb_filer_not_resident_throughout_year_checked", non_negative=True
)
"""Not a resident of Canada throughout the year, checked, Schedule 6 (5000-S6): the answer,
refused above 1 so that it cannot be answered twice. Not a line of the form."""

CWB_FILER_FULL_TIME_STUDENT_MORE_THAN_13_WEEKS = CountKind.declare(
    CATALOG, "cwb_filer_full_time_student_more_than_13_weeks", non_negative=True
)
"""Full-time student for more than 13 weeks, Schedule 6 (5000-S6): the printed condition on the
filer ("enrolled as a full-time student at a designated educational institution for a total of
more than 13 weeks in the year, unless ... an eligible dependant at the end of the year"). 1 for
yes, 0 for no, read as 0 when the caller gives none. The exclusion applies only without an
eligible dependant (`ca/cwb_eligible_dependant`). Not a line of the form."""

CWB_FILER_FULL_TIME_STUDENT_MORE_THAN_13_WEEKS_CHECKED = CountKind.declare(
    CATALOG, "cwb_filer_full_time_student_more_than_13_weeks_checked", non_negative=True
)
"""Full-time student for more than 13 weeks, checked, Schedule 6 (5000-S6): the answer, refused
above 1 so that it cannot be answered twice. Not a line of the form."""

CWB_FILER_CONFINED_90_DAYS = CountKind.declare(
    CATALOG, "cwb_filer_confined_90_days", non_negative=True
)
"""Confined to a prison or similar institution for 90 days or more, Schedule 6 (5000-S6): a
condition on the filer's own claim ("You cannot claim the CWB if any of the following
conditions apply to you"). 1 for yes, which means the filer cannot claim the benefit, 0 for
no, read as 0 when the caller gives none. Not a line of the form."""

CWB_FILER_CONFINED_90_DAYS_CHECKED = CountKind.declare(
    CATALOG, "cwb_filer_confined_90_days_checked", non_negative=True
)
"""Confined to a prison or similar institution for 90 days or more, checked, Schedule 6
(5000-S6): the answer, refused above 1 so that it cannot be answered twice. Not a line of the
form."""

CWB_FILER_EXEMPT_FROM_INCOME_TAX = CountKind.declare(
    CATALOG, "cwb_filer_exempt_from_income_tax", non_negative=True
)
"""Exempt from income tax in Canada (diplomat or family member), Schedule 6 (5000-S6): a
condition on the filer's own claim ("You cannot claim the CWB if any of the following
conditions apply to you"). 1 for yes, which means the filer cannot claim the benefit, 0 for
no, read as 0 when the caller gives none. Not a line of the form."""

CWB_FILER_EXEMPT_FROM_INCOME_TAX_CHECKED = CountKind.declare(
    CATALOG, "cwb_filer_exempt_from_income_tax_checked", non_negative=True
)
"""Exempt from income tax in Canada (diplomat or family member), checked, Schedule 6 (5000-S6):
the answer, refused above 1 so that it cannot be answered twice. Not a line of the form."""

CWB_FILER_DIED_ON_OR_BEFORE_JUNE_30 = CountKind.declare(
    CATALOG, "cwb_filer_died_on_or_before_june_30", non_negative=True
)
"""Died on or before June 30, Schedule 6 (5000-S6): a condition on the filer's own claim ("You
cannot claim the CWB if any of the following conditions apply to you"). 1 for yes, which means
the filer cannot claim the benefit, 0 for no, read as 0 when the caller gives none. Not a line
of the form."""

CWB_FILER_DIED_ON_OR_BEFORE_JUNE_30_CHECKED = CountKind.declare(
    CATALOG, "cwb_filer_died_on_or_before_june_30_checked", non_negative=True
)
"""Died on or before June 30, checked, Schedule 6 (5000-S6): the answer, refused above 1 so that
it cannot be answered twice. Not a line of the form."""

CWB_BENEFIT_BEFORE_FILER_CONDITIONS = AmountKind.declare(
    CATALOG, "cwb_benefit_before_filer_conditions", non_negative=True
)
"""Schedule 6 (5000-S6) line 22 less line 27, floored at zero, before the filer's own conditions
(`ca/cwb_filer_meets_conditions`) are applied; line 28 is this amount times that count. Not a
line of the form."""

CWB_FILER_MEETS_CONDITIONS = CountKind.declare(
    CATALOG, "cwb_filer_meets_conditions", non_negative=True
)
"""Met the conditions to claim the Canada workers benefit, Schedule 6 (5000-S6): 1 when none of
the five failed-condition answers (`ca/cwb_filer_not_resident_throughout_year_checked` and the
four others declared above) is yes, else 0, never blank. Line 28 is the line 22 less line 27
amount times it; not a line of the form."""

CWB_BENEFIT_LINE_28 = AmountKind.declare(CATALOG, "cwb_benefit_line_28", non_negative=True)
"""Schedule 6 line 28 "Line 22 minus line 27 (if negative, enter "0")": line 22
(`ca/cwb_basic_benefit_line_22`) less line 27 (`ca/cwb_reduction_line_27`), floored at zero. If
you are not completing Step 3, the form has this amount go to T1 line 45300."""

CWB_MAXIMUM_CLAIM = AmountKind.declare(CATALOG, "cwb_maximum_claim", non_negative=True)
"""The $1,633 of Schedule 6 line 21 "If you had an eligible spouse or an eligible dependant, enter
$2,813. If not, enter $1,633." for a filer with no eligible spouse or dependant, claimed whole, a
dataset figure (`ca/cwb_maximum`); not a line of the form."""

CWB_AGE_19_OR_OLDER = CountKind.declare(CATALOG, "cwb_age_19_or_older", non_negative=True)
"""Aged 19 or older at the end of the year as Schedule 6 reads it ("You were, at the end of the
year, 19 years of age or older, or you resided with your spouse or common-law partner or your
child"): worked out in Schedule 6 from the checked year of birth (`ca/cwb_birth_year`), residing
with the partner (`ca/cwb_resided_with_partner`) and the eligible dependant
(`ca/cwb_eligible_dependant`) or with their child (`ca/cwb_resided_with_child_checked`): 1 or 0,
blank when the year is blank. A filer under 19 passes only by residing with a partner, an eligible
dependant or their child. Not a line of the form."""

CWB_BIRTH_YEAR = CountKind.declare(CATALOG, "cwb_birth_year", non_negative=True)
"""The T1's checked year of birth (`ca/birth_year_checked`) taken from the export of
`ca/t1_lines_copied_by_provinces` by `core/first_record_count`, blank when the year is blank. Read
by the Schedule 6 age test. Not a line of the form."""

CWB_RESIDED_WITH_PARTNER = CountKind.declare(CATALOG, "cwb_resided_with_partner", non_negative=True)
"""Resided with your spouse or common-law partner, as Schedule 6 reads it in its opening conditions
("you resided with your spouse or common-law partner"): 1 only with a spouse or common-law partner
(`ca/cwb_spouse_or_common_law_partner`) who did not die on or before June 30
(`ca/cwb_partner_died_on_or_before_june_30_checked`) and from whom the filer was not separate and
apart for 90 days or more including December 31
(`ca/cwb_partner_separate_and_apart_90_days_checked`) and not a partner who died after June 30
without the filer cohabiting on the date of death, else 0, never blank. Not a line of the form."""

CWB_MAXIMUM = AmountKind.declare(CATALOG, "cwb_maximum", non_negative=True)
"""Schedule 6 line 21 "If you had an eligible spouse or an eligible dependant, enter $2,813. If not,
enter $1,633.": the $1,633 maximum benefit (`ca/cwb_maximum_claim`) for a filer with no eligible
spouse or dependant, times the aged 19 or older flag (`ca/cwb_age_19_or_older`): 0 for a filer under
19 at the end of the year, who does not complete the schedule."""

CWB_ELIGIBLE_SPOUSE_OR_DEPENDANT = CountKind.declare(
    CATALOG, "cwb_eligible_spouse_or_dependant", non_negative=True
)
"""Had an eligible spouse or an eligible dependant as Schedule 6 reads it (line 21 "If you had an
eligible spouse or an eligible dependant, enter $2,813. If not, enter $1,633."): 1 with an eligible
spouse (`ca/cwb_eligible_spouse`) or an eligible dependant (`ca/cwb_eligible_dependant`), else 0.
Lines 21, 24 and 26 choose their printed figure by it. Not a line of the form."""

CWB_PARENT_OF_A_CHILD = CountKind.declare(CATALOG, "cwb_parent_of_a_child", non_negative=True)
"""Was a parent of a child, as Schedule 6 reads it for "an eligible dependant": the T1's parent
answer (`ca/parent_of_a_child_checked`) taken by `core/first_record_count`, 1 or 0, never blank.
Read by the eligible dependant count. Not a line of the form."""

CWB_ELIGIBLE_DEPENDANT = CountKind.declare(CATALOG, "cwb_eligible_dependant", non_negative=True)
"""Had an eligible dependant as Schedule 6 (5000-S6) reads it ("An eligible dependant is a person
who ... was under 19 years of age and lived with you on December 31"; line 38100 "Do you have an
eligible dependant? 1 Yes or 2 No"): 1 only with a child (the parent answer
`ca/cwb_parent_of_a_child`, or a partner's, custody and control or kinship child answer), a yes on
line 38100 (`ca/cwb_eligible_dependant_checked_line_38100`) and none of the answers that rule the
dependant out, else 0, never blank. Not a line of the form."""

CWB_MAXIMUM_CLAIM_WITH_ELIGIBLE_SPOUSE_OR_DEPENDANT = AmountKind.declare(
    CATALOG, "cwb_maximum_claim_with_eligible_spouse_or_dependant", non_negative=True
)
"""The $2,813 of Schedule 6 line 21 "If you had an eligible spouse or an eligible dependant, enter
$2,813. If not, enter $1,633." for a filer with an eligible spouse or dependant, claimed whole, a
dataset figure (`ca/cwb_maximum_with_eligible_spouse_or_dependant`); not a line of the form."""

CWB_MAXIMUM_CHOSEN = AmountKind.declare(CATALOG, "cwb_maximum_chosen", non_negative=True)
"""The figure line 21 prints for the filer: the $2,813
(`ca/cwb_maximum_claim_with_eligible_spouse_or_dependant`) when the filer had an eligible spouse or
dependant (`ca/cwb_eligible_spouse_or_dependant`), else the $1,633 (`ca/cwb_maximum_claim`), before
the aged 19 or older flag is applied; not a line of the form."""

CWB_REDUCTION_THRESHOLD_CLAIM = AmountKind.declare(
    CATALOG, "cwb_reduction_threshold_claim", non_negative=True
)
"""The $26,855 of Schedule 6 line 24 "If you had an eligible spouse or an eligible dependant, enter
$30,639. If not, enter $26,855." for a filer with no eligible spouse or dependant, claimed whole, a
dataset figure (`ca/cwb_reduction_threshold`); not a line of the form."""

CWB_REDUCTION_THRESHOLD_CLAIM_WITH_ELIGIBLE_SPOUSE_OR_DEPENDANT = AmountKind.declare(
    CATALOG,
    "cwb_reduction_threshold_claim_with_eligible_spouse_or_dependant",
    non_negative=True,
)
"""The $30,639 of Schedule 6 line 24 for a filer with an eligible spouse or dependant, claimed
whole, a dataset figure (`ca/cwb_reduction_threshold_with_eligible_spouse_or_dependant`); not a line
of the form."""

CWB_REDUCTION_RATE = AmountKind.declare(CATALOG, "cwb_reduction_rate", non_negative=True)
"""Rate for a filer with no eligible spouse or dependant, Schedule 6 line 26 "Rate 15%" (Nunavut
5014-S6: "If you had an eligible spouse or an eligible dependant, enter 8%. If not, enter 4%."): the
printed rate (`ca/cwb_reduction_rate`), read as a rate; line 26 chooses it when the answer is no."""

CWB_REDUCTION_RATE_WITH_ELIGIBLE_SPOUSE_OR_DEPENDANT = AmountKind.declare(
    CATALOG, "cwb_reduction_rate_with_eligible_spouse_or_dependant", non_negative=True
)
"""Rate for a filer with an eligible spouse or dependant, Schedule 6 line 26 (the 15% the federal
form prints for everyone; Nunavut prints 8%): the printed rate, read as a rate; line 26 chooses it
when the answer is yes."""

CWB_REDUCTION_RATE_LINE_26 = AmountKind.declare(
    CATALOG, "cwb_reduction_rate_line_26", non_negative=True
)
"""Schedule 6 line 26 "Rate 15%": the rate that line 27 applies to line 25, the one for an eligible
spouse or dependant when the filer had one, else the other."""
