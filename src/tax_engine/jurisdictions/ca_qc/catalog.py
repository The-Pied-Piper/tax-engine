"""The Quebec artifact catalog: Quebec's own kinds, named
from the Quebec forms.

Amounts are `Decimal`, non-negative unless the form prints no floor. Federal kinds come from
`tax_engine.jurisdictions.ca.catalog`; identifiers are stable.
"""

from __future__ import annotations

from tax_engine.domain.artifact import ArtifactCatalog
from tax_engine.domain.kinds import AmountKind, CountKind
from tax_engine.domain.registry import Namespace
from tax_engine.jurisdictions.ca_qc import NAMESPACE

CATALOG = ArtifactCatalog(Namespace(NAMESPACE))

SOLIDARITY_QST_BASE_AMOUNT = AmountKind.declare(
    CATALOG, "solidarity_qst_base_amount", non_negative=True
)
"""Solidarity tax credit, QST component, base amount ("montant de base" 363, Table C.9 of fiche
110201, July 2026 to June 2027): the printed figure, claimed whole."""

SOLIDARITY_LIVING_ALONE_AMOUNT = AmountKind.declare(
    CATALOG, "solidarity_living_alone_amount", non_negative=True
)
"""Solidarity tax credit, QST component, living-alone amount ("montant pour personne vivant seule"
172, Table C.9 of fiche 110201, July 2026 to June 2027): the printed figure, claimed whole."""

SOLIDARITY_HOUSING_SINGLE_AMOUNT = AmountKind.declare(
    CATALOG, "solidarity_housing_single_amount", non_negative=True
)
"""Solidarity tax credit, housing component, basic housing amount for a single person or a
single-parent family ("montant de base pour frais de logement", 746, Table C.9 of fiche 110201,
July 2026 to June 2027): the printed figure, claimed whole."""

SOLIDARITY_HOUSING_MULTIPLE_AMOUNT = AmountKind.declare(
    CATALOG, "solidarity_housing_multiple_amount", non_negative=True
)
"""Solidarity tax credit, housing component, basic housing amount for multiple owners or tenants
("montant de base pour frais de logement", 906, Table C.9 of fiche 110201, July 2026 to June
2027): the printed figure before the division by the number of owners, tenants or subtenants (note
2), claimed whole."""

SOLIDARITY_QST_SPOUSE_AMOUNT = AmountKind.declare(
    CATALOG, "solidarity_qst_spouse_amount", non_negative=True
)
"""Solidarity tax credit, QST component, spouse amount ("montant pour conjoint" 363, Table C.9 of
fiche 110201, July 2026 to June 2027): the printed figure, claimed whole."""

SOLIDARITY_HOUSING_COUPLE_AMOUNT = AmountKind.declare(
    CATALOG, "solidarity_housing_couple_amount", non_negative=True
)
"""Solidarity tax credit, housing component, basic housing amount for a couple ("montant de base
pour frais de logement, pour un couple", 906, Table C.9 of fiche 110201, July 2026 to June 2027):
the printed figure, claimed whole."""

SOLIDARITY_HOUSING_CHILD_AMOUNT = AmountKind.declare(
    CATALOG, "solidarity_housing_child_amount", non_negative=True
)
"""Solidarity tax credit, housing component, supplement for a child ("supplément pour enfant, enfant
ne faisant pas l'objet d'une garde partagée", 158, Table C.9 of fiche 110201, July 2026 to June
2027): the printed figure, claimed whole."""

SOLIDARITY_HOUSING_SHARED_CUSTODY_CHILD_AMOUNT = AmountKind.declare(
    CATALOG, "solidarity_housing_shared_custody_child_amount", non_negative=True
)
"""Solidarity tax credit, housing component, supplement for a child in shared custody ("supplément
pour enfant, enfant faisant l'objet d'une garde partagée", 79, Table C.9 of fiche 110201, July 2026
to June 2027): the printed figure, claimed whole."""

SOLIDARITY_REDUCTION_THRESHOLD = AmountKind.declare(
    CATALOG, "solidarity_reduction_threshold", non_negative=True
)
"""Solidarity tax credit, reduction threshold ("seuil de réduction", 43195, Table C.9 of fiche
110201, July 2026 to June 2027, note 4: rounded to the nearest $5): the printed figure, claimed
whole."""

TP1_PENSIONABLE_SALARY_GIVEN_LINE_98_1 = AmountKind.declare(
    CATALOG, "tp1_pensionable_salary_given_line_98_1", non_negative=True
)
"""Pensionable salary or wages (QPP) as given, TP-1 line 98.1 "Pensionable salary or wages (QPP).
RL-1 slip, box G": the figure the caller copies from the RL-1 slip; blank when the caller does
not give it, and line 98.1 is then computed from the salary."""

TP1_PENSIONABLE_SALARY_LINE_98_1 = AmountKind.declare(
    CATALOG, "tp1_pensionable_salary_line_98_1", non_negative=True
)
"""Pensionable salary or wages (QPP), TP-1 line 98.1 "Pensionable salary or wages (QPP). RL-1 slip,
box G": the figure given, else the salary up to $81,200."""

TP1_BASE_QPP_FOR_LINE_98 = AmountKind.declare(
    CATALOG, "tp1_base_qpp_for_line_98", non_negative=True
)
"""Schedule 8 line 11, the required base contributions, read by TP-1 line 98 when the caller leaves
it blank. 0 for a filer with no QPP months. The form prints no line of its own for it."""

TP1_FIRST_ADDITIONAL_QPP_FOR_LINE_98 = AmountKind.declare(
    CATALOG, "tp1_first_additional_qpp_for_line_98", non_negative=True
)
"""Schedule 8 line 12, the required first additional contributions, read by TP-1 line 98 when the
caller leaves it blank. 0 for a filer with no QPP months. The form prints no line of its own."""

TP1_QPP_COMPUTED_LINE_98 = AmountKind.declare(
    CATALOG, "tp1_qpp_computed_line_98", non_negative=True
)
"""Schedule 8 line 11 plus line 12 (the printed contribution of the salary alone): the figure TP-1
line 98 takes when the caller leaves it blank. The form prints no line of its own for it."""

TP1_PENSIONABLE_EARNINGS_FOR_LINE_98_1 = AmountKind.declare(
    CATALOG, "tp1_pensionable_earnings_for_line_98_1", non_negative=True
)
"""The pensionable earnings line 98.1 is computed on when the caller leaves it blank: Schedule 8
line 2, the earnings up to the additional maximum (prorated by the months of line A). 0 for a
filer with no QPP months. The form prints no line of its own for it."""

TP1_QPP_EARNINGS_FOR_LINE_98_2 = AmountKind.declare(
    CATALOG, "tp1_qpp_earnings_for_line_98_2", non_negative=True
)
"""The earnings line 98.2 is computed on when the caller leaves it blank: Schedule 8 line 4, the
earnings above the maximum pensionable earnings (prorated by the months of line A) up to the
additional maximum. 0 for a filer with no QPP months. The form prints no line of its own for it."""

TP1_QPP_CONTRIBUTION_GIVEN_LINE_98 = AmountKind.declare(
    CATALOG, "tp1_qpp_contribution_given_line_98", non_negative=True
)
"""QPP contribution as given, TP-1 line 98 "QPP contribution. RL-1 slip, box B.A": the figure the
caller copies from the RL-1 slip; blank when the caller does not give it, and line 98 is then
computed from the salary."""

TP1_QPP_CONTRIBUTION_LINE_98 = AmountKind.declare(
    CATALOG, "tp1_qpp_contribution_line_98", non_negative=True
)
"""QPP contribution, TP-1 line 98 "QPP contribution. RL-1 slip, box B.A": the figure given, else
6.40% from $3,500 to $71,300, at most $4,339.20."""

TP1_ADDITIONAL_QPP_CONTRIBUTION_GIVEN_LINE_98_2 = AmountKind.declare(
    CATALOG, "tp1_additional_qpp_contribution_given_line_98_2", non_negative=True
)
"""Additional contribution to the QPP as given, TP-1 line 98.2 "Additional contribution to the QPP.
RL-1, box B.B": the figure the caller copies from the RL-1 slip; blank when the caller does not
give it, and line 98.2 is then computed from the salary."""

TP1_ADDITIONAL_QPP_CONTRIBUTION_LINE_98_2 = AmountKind.declare(
    CATALOG, "tp1_additional_qpp_contribution_line_98_2", non_negative=True
)
"""Additional contribution to the QPP, TP-1 line 98.2 "Additional contribution to the QPP. RL-1, box
B.B": the figure given, else 4% from $71,300 to $81,200, at most $396.00."""

TP1_QPIP_PREMIUM_GIVEN_LINE_97 = AmountKind.declare(
    CATALOG, "tp1_qpip_premium_given_line_97", non_negative=True
)
"""QPIP premium as given, TP-1 line 97 "QPIP premium. RL-1 slip, box H": the figure the caller
copies from the RL-1 slip; blank when the caller does not give it, and line 97 is then computed
from the salary."""

TP1_QPIP_PREMIUM_LINE_97 = AmountKind.declare(
    CATALOG, "tp1_qpip_premium_line_97", non_negative=True
)
"""QPIP premium, TP-1 line 97 "QPIP premium. RL-1 slip, box H": the figure given, else 0.494% up to
$98,000, at most $484.12."""

TP1_LINE_110 = AmountKind.declare(CATALOG, "tp1_line_110", non_negative=True)
"""TP-1 line 110, "Parental insurance benefits, RL-6 slip, box A": an optional input of the TP-1
income form that line 199 adds; blank when the caller has none, and line 199 reads it as 0."""

TP1_LINE_111 = AmountKind.declare(CATALOG, "tp1_line_111", non_negative=True)
"""TP-1 line 111, "Employment Insurance benefits, T4E slip": an optional input of the TP-1 income
form that line 199 adds; blank when the caller has none, and line 199 reads it as 0."""

TP1_LINE_114 = AmountKind.declare(CATALOG, "tp1_line_114", non_negative=True)
"""TP-1 line 114, "Old Age Security pension, T4A(OAS) slip": an optional input of the TP-1 income
form that line 199 adds; blank when the caller has none, and line 199 reads it as 0."""

TP1_LINE_119 = AmountKind.declare(CATALOG, "tp1_line_119", non_negative=True)
"""TP-1 line 119, "QPP or CPP benefits, RL-2 slip, box C": an optional input of the TP-1 income
form that line 199 adds; blank when the caller has none, and line 199 reads it as 0."""

TP1_LINE_122 = AmountKind.declare(CATALOG, "tp1_line_122", non_negative=True)
"""TP-1 line 122, "Payments from a pension plan, an RRSP, a RRIF, a DPSP or a PRPP/VRSP, or
annuities": an optional input of the TP-1 income form that line 199 adds; blank when the caller
has none, and line 199 reads it as 0."""

TP1_LINE_123 = AmountKind.declare(CATALOG, "tp1_line_123", non_negative=True)
"""TP-1 line 123, "Retirement income transferred by your spouse": an optional input of the TP-1
income form that line 199 adds; blank when the caller has none, and line 199 reads it as 0."""

TP1_LINE_128 = AmountKind.declare(CATALOG, "tp1_line_128", non_negative=True)
"""TP-1 line 128, "Dividends from taxable Canadian corporations, taxable amount of dividends": an
optional input of the TP-1 income form that line 199 adds; blank when the caller has none, and
line 199 reads it as 0."""

TP1_LINE_130 = AmountKind.declare(CATALOG, "tp1_line_130", non_negative=True)
"""TP-1 line 130, "Interest and other investment income": an optional input of the TP-1 income form
that line 199 adds; blank when the caller has none, and line 199 reads it as 0."""

TP1_LINE_136 = AmountKind.declare(CATALOG, "tp1_line_136")
"""TP-1 line 136, "Rental income, net rental income": an optional input of the TP-1 income form
that line 199 adds; blank when the caller has none, and line 199 reads it as 0. Signed: a loss
is entered as a negative figure and is added."""

TP1_LINE_139 = AmountKind.declare(CATALOG, "tp1_line_139", non_negative=True)
"""TP-1 line 139, "Taxable capital gains": an optional input of the TP-1 income form that line 199
adds; blank when the caller has none, and line 199 reads it as 0."""

TP1_LINE_142 = AmountKind.declare(CATALOG, "tp1_line_142", non_negative=True)
"""TP-1 line 142, "Support payments received (taxable amount)": an optional input of the TP-1
income form that line 199 adds; blank when the caller has none, and line 199 reads it as 0."""

TP1_LINE_147 = AmountKind.declare(CATALOG, "tp1_line_147", non_negative=True)
"""TP-1 line 147, "Social assistance payments, RL-5 slip, box A, and similar financial assistance,
RL-5 slip, box B": an optional input of the TP-1 income form that line 199 adds; blank when the
caller has none, and line 199 reads it as 0."""

TP1_LINE_148 = AmountKind.declare(CATALOG, "tp1_line_148", non_negative=True)
"""TP-1 line 148, "Income replacement indemnities and net federal supplements": an optional input
of the TP-1 income form that line 199 adds; blank when the caller has none, and line 199 reads
it as 0."""

TP1_LINE_154 = AmountKind.declare(CATALOG, "tp1_line_154", non_negative=True)
"""TP-1 line 154, "Other income": an optional input of the TP-1 income form that line 199 adds;
blank when the caller has none, and line 199 reads it as 0."""

TP1_LINE_164 = AmountKind.declare(CATALOG, "tp1_line_164")
"""TP-1 line 164, "Net business income. Complete Schedule L.": an optional input of the TP-1 income
form that line 199 adds and Work Chart 201 line 5 reads through a floor at 0; blank when the caller
has none, and each reads it as 0. Signed: a loss is entered as a negative figure and is added."""

TP1_TOTAL_INCOME_LINE_199 = AmountKind.declare(CATALOG, "tp1_total_income_line_199")
"""Total income, TP-1 line 199 "Add lines 101 and 105 through 164. Total income": line 101, the
salary, plus the optional income of lines 105 through 164, rounded half-up to the cent."""

TP1_EMPLOYMENT_INCOME_LINE_101 = AmountKind.declare(
    CATALOG, "tp1_employment_income_line_101", non_negative=True
)
"""Employment income, TP-1 line 101 "Employment income, RL-1 slip, box A": the salary, read from the
Quebec T1 employment income form's line 10100 export and exported for Work Chart 201."""

TP1_LINE_105 = AmountKind.declare(CATALOG, "tp1_line_105")
"""TP-1 line 105, "Correction of employment income", a line of the TP-1 income form: an optional
input that form takes once and exports, blank when the caller has none and read as 0 by the forms
that read it. It carries its sign: Work Chart 105 prints "If the result is negative, enter a minus
sign (-) before the amount and subtract it instead of adding it". Line 199 and Schedule F line 14
take it signed; Work Chart 201 line 1 and Schedule P line 10 take it only "if positive"."""

TP1_LINE_107 = AmountKind.declare(CATALOG, "tp1_line_107")
"""TP-1 line 107, a line of the TP-1 income form: an optional input that form takes once and
exports, blank when the caller has none and read as 0 by the forms that read it."""

RL1_SLIP_BOX_211 = AmountKind.declare(CATALOG, "rl1_slip_box_211")
"""RL-1 slip box 211 ("minus the amount from box 211 of your RL-1 slip" on Work Chart 201 line 1 and
Schedule P line 10): an optional input the TP-1 income form takes once and exports, blank when the
caller has none and read as 0 by the forms that read it."""

WORK_CHART_201_TP1_LINE_107 = AmountKind.declare(CATALOG, "work_chart_201_tp1_line_107")
"""TP-1 line 107 as Work Chart 201 line 1 reads it: the TP-1 income form's export, a record list of
one, totalled; a blank is read as 0."""

WORK_CHART_201_TP1_LINE_105 = AmountKind.declare(CATALOG, "work_chart_201_tp1_line_105")
"""TP-1 line 105 as Work Chart 201 line 1 reads it: the TP-1 income form's export, a record list of
one, totalled; a blank is read as 0. Signed."""

WORK_CHART_201_TP1_LINE_164 = AmountKind.declare(CATALOG, "work_chart_201_tp1_line_164")
"""TP-1 line 164 as Work Chart 201 line 5 reads it: the TP-1 income form's export, a record list of
one, totalled; a blank is read as 0. Signed."""

WORK_CHART_201_LINE_105_IF_POSITIVE = AmountKind.declare(
    CATALOG, "work_chart_201_line_105_if_positive", non_negative=True
)
"""Work Chart 201 line 1, "if positive, 105": the amount of TP-1 line 105 if it is positive, else 0,
rounded half-up to the cent."""

WORK_CHART_201_TP1_LINE_101 = AmountKind.declare(
    CATALOG, "work_chart_201_tp1_line_101", non_negative=True
)
"""Work Chart 201's copy of TP-1 line 101, read from the TP-1 income form's export; line 1 sums
it."""

WORK_CHART_201_RL1_SLIP_BOX_211 = AmountKind.declare(CATALOG, "work_chart_201_rl1_slip_box_211")
"""RL-1 slip box 211 as Work Chart 201 line 1 reads it: the TP-1 income form's export, a record list
of one, totalled; a blank is read as 0."""

WORK_CHART_201_ELIGIBLE_WORK_INCOME_BEFORE_BOX_211 = AmountKind.declare(
    CATALOG, "work_chart_201_eligible_work_income_before_box_211"
)
"""Work Chart 201 line 1, the sum before box 211 is taken off: lines 101, 107 and 105. Not a printed
line; the first operation of line 1."""

WORK_CHART_201_ELIGIBLE_WORK_INCOME_LINE_1 = AmountKind.declare(
    CATALOG, "work_chart_201_eligible_work_income_line_1"
)
"""Work Chart 201 line 1 "Eligible work income": lines 101, 107 and, if positive, 105, minus the
amount from box 211 of the RL-1 slip, rounded half-up to the cent. The form prints no floor, so it
is signed."""

WORK_CHART_201_WORK_INCENTIVE_AMOUNTS_LINE_2 = AmountKind.declare(
    CATALOG, "work_chart_201_work_incentive_amounts_line_2"
)
"""Work Chart 201 line 2 "Amounts received under a work-incentive project": an optional input,
blank when the caller has none and read as 0."""

WORK_CHART_201_RESEARCH_GRANTS_LINE_3 = AmountKind.declare(
    CATALOG, "work_chart_201_research_grants_line_3"
)
"""Work Chart 201 line 3 "Net amount of research grants": an optional input, blank when the caller
has none and read as 0."""

WORK_CHART_201_WEPP_PAYMENTS_LINE_4 = AmountKind.declare(
    CATALOG, "work_chart_201_wepp_payments_line_4"
)
"""Work Chart 201 line 4 "Wage Earner Protection Program (WEPP) payments": an optional input, blank
when the caller has none and read as 0."""

WORK_CHART_201_NET_BUSINESS_INCOME_LINE_5 = AmountKind.declare(
    CATALOG, "work_chart_201_net_business_income_line_5", non_negative=True
)
"""Work Chart 201 line 5 "Net business income (line 27 of Schedule L). If the result is negative,
enter 0": computed from TP-1 line 164 (the same Schedule L figure), floored at 0 as printed, rounded
half-up to the cent; 0 when the caller gives no line 164."""

WORK_CHART_201_TOTAL_LINE_6 = AmountKind.declare(CATALOG, "work_chart_201_total_line_6")
"""Work Chart 201 line 6 "Add lines 1 through 5": the sum, rounded half-up to the cent. Signed, as
line 1 is."""

WORK_CHART_201_LINE_293_AMOUNT_LINE_7 = AmountKind.declare(
    CATALOG, "work_chart_201_line_293_amount_line_7"
)
"""Work Chart 201 line 7 "Amount included in the income above and entitling you to a deduction on
line 293": an optional input, blank when the caller has none and read as 0."""

WORK_CHART_201_LINE_8 = AmountKind.declare(CATALOG, "work_chart_201_line_8")
"""Work Chart 201 line 8 "Subtract line 7 from line 6": the difference, rounded half-up to the cent.
The form prints no floor, so it is signed."""

WORK_CHART_201_DEDUCTION_BEFORE_MAXIMUM = AmountKind.declare(
    CATALOG, "work_chart_201_deduction_before_maximum"
)
"""Work Chart 201 line 9, the first operation: line 8 multiplied by 6%, unrounded. Not a printed
line; the cap of line 9 rounds it once."""

WORK_CHART_201_DEDUCTION_FOR_WORKERS_LINE_9 = AmountKind.declare(
    CATALOG, "work_chart_201_deduction_for_workers_line_9"
)
"""Work Chart 201 line 9 "Deduction for workers" (maximum $1,420), the figure TP-1 line 201 reads:
6% of line 8, at most the printed maximum, rounded half-up to the cent. Signed, as line 8 is."""

SCHEDULE_U_LINE_11 = AmountKind.declare(CATALOG, "schedule_u_line_11", non_negative=True)
"""Schedule U line 11 "Multiply line 10 by 0.156250": line 10 (the TP-1 line 98 QPP contribution) at
the printed rate, rounded half-up to the cent."""

SCHEDULE_U_LINE_98_FOR_LINE_10 = AmountKind.declare(
    CATALOG, "schedule_u_line_98_for_line_10", non_negative=True
)
"""The TP-1 line 98 figure that Schedule U line 10 caps at its printed maximum, read from the TP-1
income form. The form prints no line of its own for it."""

SCHEDULE_U_LINE_10 = AmountKind.declare(CATALOG, "schedule_u_line_10", non_negative=True)
"""Schedule U line 10 "QPP contribution (line 98 of your return) (maximum $4,339.20)": the TP-1
line 98 figure, held at the printed maximum."""

SCHEDULE_U_PENSIONABLE_SALARY_LINE_12 = AmountKind.declare(
    CATALOG, "schedule_u_pensionable_salary_line_12", non_negative=True
)
"""Schedule U line 12 "Pensionable salary or wages (QPP) (line 98.1 of your return) (maximum
$71,300)": the TP-1 line 98.1 figure, at most the printed $71,300."""

SCHEDULE_U_LINE_98_1_FOR_LINE_12 = AmountKind.declare(
    CATALOG, "schedule_u_line_98_1_for_line_12", non_negative=True
)
"""The TP-1 line 98.1 figure that Schedule U line 12 caps at its printed maximum, read from the TP-1
income form. The form prints no line of its own for it."""

SCHEDULE_U_MONTHS_TO_CONSIDER = CountKind.declare(
    CATALOG, "schedule_u_months_to_consider", non_negative=True
)
"""The months Schedule U Part B lines 13, 14.1 and 18.8 take to their Table 2 row (column C of Table
1): Schedule 8's line A, read from that form's export. The form prints no line of its own for it."""

SCHEDULE_U_PERSONAL_QPP_EXEMPTION_LINE_13 = AmountKind.declare(
    CATALOG, "schedule_u_personal_qpp_exemption_line_13", non_negative=True
)
"""Schedule U line 13 "Personal QPP exemption": the Table 2 amount of column B for the months to
consider, which is the printed $3,500 when none of the situations of Table 1 applied."""

SCHEDULE_U_LINE_14 = AmountKind.declare(CATALOG, "schedule_u_line_14", non_negative=True)
"""Schedule U line 14 "Subtract line 13 from line 12": the pensionable salary (TP-1 line 98.1) less
the personal QPP exemption, not below 0. The printed line has no floor; the floor is the owner's
ruling (QPP Act ss. 42 to 44; 5005-S8 line 7)."""

SCHEDULE_U_MAXIMUM_PENSIONABLE_EARNINGS_LINE_14_1 = AmountKind.declare(
    CATALOG, "schedule_u_maximum_pensionable_earnings_line_14_1", non_negative=True
)
"""Schedule U line 14.1 "Maximum pensionable earnings": the Table 2 amount of column C for the
months to consider, which is the printed $71,300 when none of the situations of Table 1 applied."""

SCHEDULE_U_LINE_14_3 = AmountKind.declare(CATALOG, "schedule_u_line_14_3", non_negative=True)
"""Schedule U line 14.3 "Subtract line 14.2 from line 14.1. If the result is negative, enter 0": the
maximum pensionable earnings less the personal QPP exemption, not below 0."""

SCHEDULE_U_LINE_14_4 = AmountKind.declare(CATALOG, "schedule_u_line_14_4")
"""Schedule U line 14.4 "Amount from line 14 or line 14.3, whichever is less"."""

SCHEDULE_U_LINE_15 = AmountKind.declare(CATALOG, "schedule_u_line_15")
"""Schedule U line 15 "Multiply line 14.4 by 1%": line 14.4 at the printed rate, rounded half-up to
the cent."""

SCHEDULE_U_LINE_16 = AmountKind.declare(CATALOG, "schedule_u_line_16")
"""Schedule U line 16 "Amount from line 11 or line 15, whichever is less": the QPP contribution
amount of Part B."""

SCHEDULE_U_LINE_17_2 = AmountKind.declare(CATALOG, "schedule_u_line_17_2")
"""Schedule U line 17.2 "Multiply line 17.1 by 6.4%": line 17.1 (a copy of line 14.4) at the printed
rate, rounded half-up to the cent. Line 14 is floored at 0, so line 14.4 and this figure are 0 or
more."""

SCHEDULE_U_LINE_17 = AmountKind.declare(CATALOG, "schedule_u_line_17", non_negative=True)
"""Schedule U line 17 "QPP contribution (line 98 of your return)": the TP-1 line 98 figure, read
from the TP-1 income form."""

SCHEDULE_U_LINE_17_3 = AmountKind.declare(CATALOG, "schedule_u_line_17_3", non_negative=True)
"""Schedule U line 17.3 "Subtract line 17.2 from line 17. If the result is negative, enter 0": the
QPP contribution (TP-1 line 98) less line 17.2, not below 0."""

SCHEDULE_U_LINE_17_4 = AmountKind.declare(CATALOG, "schedule_u_line_17_4", non_negative=True)
"""Schedule U line 17.4 "Additional contribution to the QPP (line 98.2 of your return)": the TP-1
line 98.2 figure, read from the TP-1 income form."""

SCHEDULE_U_LINE_17_5 = AmountKind.declare(CATALOG, "schedule_u_line_17_5", non_negative=True)
"""Schedule U line 17.5 "Add lines 17.3 and 17.4": the excess over the base contribution plus the
additional QPP contribution (TP-1 line 98.2), rounded half-up to the cent."""

SCHEDULE_U_LINE_18_5 = AmountKind.declare(CATALOG, "schedule_u_line_18_5", non_negative=True)
"""Schedule U line 18.5 "Pensionable salary or wages (QPP) (line 98.1 of your return)": the TP-1
line 98.1 figure, read from the TP-1 income form."""

SCHEDULE_U_LINE_18_7 = AmountKind.declare(CATALOG, "schedule_u_line_18_7", non_negative=True)
"""Schedule U line 18.7 "Subtract line 18.6 from line 18.5. If the result is negative, enter 0": the
pensionable salary (TP-1 line 98.1) less the maximum pensionable earnings, not below 0."""

SCHEDULE_U_ADDITIONAL_MAXIMUM_PENSIONABLE_EARNINGS_LINE_18_8 = AmountKind.declare(
    CATALOG, "schedule_u_additional_maximum_pensionable_earnings_line_18_8", non_negative=True
)
"""Schedule U line 18.8 "Additional maximum pensionable earnings": the Table 2 amount of column D
for the months to consider, which is the printed $81,200 when none of the situations of Table 1
applied."""

SCHEDULE_U_LINE_19 = AmountKind.declare(CATALOG, "schedule_u_line_19", non_negative=True)
"""Schedule U line 19 "Subtract line 18.9 from line 18.8. If the result is negative, enter 0": the
additional maximum pensionable earnings less the maximum pensionable earnings, not below 0."""

SCHEDULE_U_LINE_20 = AmountKind.declare(CATALOG, "schedule_u_line_20", non_negative=True)
"""Schedule U line 20 "Amount from line 18.7 or line 19, whichever is less"."""

SCHEDULE_U_LINE_21 = AmountKind.declare(CATALOG, "schedule_u_line_21", non_negative=True)
"""Schedule U line 21 "Multiply line 20 by 4%": line 20 at the printed rate, rounded half-up to the
cent."""

SCHEDULE_U_LINE_22 = AmountKind.declare(CATALOG, "schedule_u_line_22", non_negative=True)
"""Schedule U line 22 "Amount from line 17.5 or line 21, whichever is less"."""

SCHEDULE_U_LINE_23 = AmountKind.declare(CATALOG, "schedule_u_line_23", non_negative=True)
"""Schedule U line 23 "Add lines 22 and 22.1", "Deduction for QPP contributions on employment
income": the figure TP-1 line 248 takes, rounded half-up to the cent. Line 22.1 (a copy of line 16)
is never negative, because line 14 is floored at zero."""

T1_LINE_21 = AmountKind.declare(CATALOG, "t1_line_21")
"""Add lines 1 to 20, 5005-R line 21 "Line 21: Add lines 1 to 20.": the employment income of line 1
(`ca/employment_income`) and line 2 (`ca/other_employment_income`); lines 3 to 20 are not built (the
salary-only filer has none). Produced by one core/sum (`t1_taxable_income_line_21.yaml`)."""

T1_LINE_13500 = AmountKind.declare(CATALOG, "t1_line_13500")
"""5005-R line 22, line 13500 "Net" (business income): an optional input, read as 0 when blank;
signed, as a loss is allowed (`t1_taxable_income_line_27_inputs.yaml`)."""

T1_LINE_13700 = AmountKind.declare(CATALOG, "t1_line_13700")
"""5005-R line 23, line 13700 "Net" (professional income): an optional input, read as 0 when blank;
signed, as a loss is allowed (`t1_taxable_income_line_27_inputs.yaml`)."""

T1_LINE_13900 = AmountKind.declare(CATALOG, "t1_line_13900")
"""5005-R line 24, line 13900 "Net" (commission income): an optional input, read as 0 when blank;
signed, as a loss is allowed (`t1_taxable_income_line_27_inputs.yaml`)."""

T1_LINE_14100 = AmountKind.declare(CATALOG, "t1_line_14100")
"""5005-R line 25, line 14100 "Net" (farming income): an optional input, read as 0 when blank;
signed, as a loss is allowed (`t1_taxable_income_line_27_inputs.yaml`)."""

T1_LINE_14300 = AmountKind.declare(CATALOG, "t1_line_14300")
"""5005-R line 26, line 14300 "Net" (fishing income): an optional input, read as 0 when blank;
signed, as a loss is allowed (`t1_taxable_income_line_27_inputs.yaml`)."""

NET_SELF_EMPLOYMENT_INCOME = AmountKind.declare(CATALOG, "net_self_employment_income")
"""Net self-employment income, 5005-R line 27 "Line 27: Add lines 22 to 26. Net self-employment
income =": the printed sum of the net lines 13500, 13700, 13900, 14100 and 14300 (lines 22 to 26),
one core/sum (`t1_taxable_income_line_27.yaml`). Not floored: the form prints no floor and a loss
is shown in brackets."""

T1_LINE_28 = AmountKind.declare(CATALOG, "t1_line_28")
"""Line 21 plus line 27, 5005-R line 28 "Line 28: Line 21 plus line 27 =". Not floored: line 27 may
be a loss. Produced by one core/sum (`t1_taxable_income_line_28.yaml`)."""

T1_LINE_14400 = AmountKind.declare(CATALOG, "t1_line_14400")
"""5005-R line 29 and line 14400, workers' compensation benefits: an optional input, read as 0 when
blank (`t1_taxable_income_line_32_inputs.yaml`)."""

T1_LINE_14500 = AmountKind.declare(CATALOG, "t1_line_14500")
"""5005-R line 30 and line 14500, social assistance payments: an optional input, read as 0 when
blank (`t1_taxable_income_line_32_inputs.yaml`)."""

T1_LINE_14600 = AmountKind.declare(CATALOG, "t1_line_14600")
"""5005-R line 31 and line 14600, net federal supplements paid: an optional input, read as 0 when
blank (`t1_taxable_income_line_32_inputs.yaml`)."""

T1_LINE_32 = AmountKind.declare(CATALOG, "t1_line_32")
"""Add lines 29 to 31, 5005-R line 32 and line 14700 "Line 32 and line 14700: Add lines 29 to 31":
the printed sum of lines 14400, 14500 and 14600 (lines 29 to 31), one core/sum
(`t1_taxable_income_line_32.yaml`)."""

T1_LINE_24400 = AmountKind.declare(CATALOG, "t1_line_24400", non_negative=True)
"""5005-R line 59 and line 24400, Canadian Armed Forces personnel and police deduction: an optional
input, read as 0 when blank (`t1_taxable_income_line_25700_inputs.yaml`)."""

T1_LINE_24900 = AmountKind.declare(CATALOG, "t1_line_24900", non_negative=True)
"""5005-R line 60 and line 24900, security options deductions: an optional input, read as 0 when
blank (`t1_taxable_income_line_25700_inputs.yaml`)."""

T1_LINE_25000 = AmountKind.declare(CATALOG, "t1_line_25000", non_negative=True)
"""5005-R line 61 and line 25000, other payments deduction: an optional input, read as 0 when blank
(`t1_taxable_income_line_25700_inputs.yaml`)."""

T1_LINE_25100 = AmountKind.declare(CATALOG, "t1_line_25100", non_negative=True)
"""5005-R line 62 and line 25100, limited partnership losses of other years: an optional input,
read as 0 when blank (`t1_taxable_income_line_25700_inputs.yaml`)."""

T1_LINE_25200 = AmountKind.declare(CATALOG, "t1_line_25200", non_negative=True)
"""5005-R line 63 and line 25200, non-capital losses of other years: an optional input, read as 0
when blank (`t1_taxable_income_line_25700_inputs.yaml`)."""

T1_LINE_25300 = AmountKind.declare(CATALOG, "t1_line_25300", non_negative=True)
"""5005-R line 64 and line 25300, net capital losses of other years: an optional input, read as 0
when blank (`t1_taxable_income_line_25700_inputs.yaml`)."""

T1_LINE_25395 = AmountKind.declare(CATALOG, "t1_line_25395", non_negative=True)
"""5005-R line 65 and line 25395, capital gains deduction for qualifying business transfers or
qualifying cooperative conversions: an optional input, read as 0 when blank
(`t1_taxable_income_line_25700_inputs.yaml`)."""

T1_LINE_25400 = AmountKind.declare(CATALOG, "t1_line_25400", non_negative=True)
"""5005-R line 66 and line 25400, capital gains deduction: an optional input, read as 0 when blank
(`t1_taxable_income_line_25700_inputs.yaml`)."""

T1_LINE_25500 = AmountKind.declare(CATALOG, "t1_line_25500", non_negative=True)
"""5005-R line 67 and line 25500, northern residents deductions: an optional input, read as 0 when
blank (`t1_taxable_income_line_25700_inputs.yaml`)."""

T1_LINE_25600 = AmountKind.declare(CATALOG, "t1_line_25600", non_negative=True)
"""5005-R line 68 and line 25600, additional deductions: an optional input, read as 0 when blank
(`t1_taxable_income_line_25700_inputs.yaml`)."""

EMPLOYMENT_INCOME_LINE_10100 = AmountKind.declare(
    CATALOG, "employment_income_line_10100", non_negative=True
)
"""Employment income as 5005-R line 1 and T1 line 10100 print it: the salary input, exported by the
Quebec T1 employment income form (`t1_employment_income_line_10100.yaml`)."""

OTHER_EMPLOYMENT_INCOME_LINE_10400 = AmountKind.declare(
    CATALOG, "other_employment_income_line_10400", non_negative=True
)
"""Other employment income as 5005-R line 2 and T1 line 10400 print it: the optional input, exported
by the Quebec T1 employment income form (`t1_employment_income_line_10400.yaml`)."""

T1_LINE_21_EMPLOYMENT_INCOME_LINE_10100 = AmountKind.declare(
    CATALOG, "t1_line_21_employment_income_line_10100", non_negative=True
)
"""Line 21, the part from line 10100 (employment income): the Quebec T1 employment income form's
export, read by line 21 (`t1_taxable_income_line_21.yaml`)."""

T1_LINE_21_OTHER_EMPLOYMENT_INCOME_LINE_10400 = AmountKind.declare(
    CATALOG, "t1_line_21_other_employment_income_line_10400", non_negative=True
)
"""Line 21, the part from line 10400 (other employment income): the Quebec T1 employment income
form's export, read by line 21 (`t1_taxable_income_line_21.yaml`)."""

TOTAL_INCOME = AmountKind.declare(CATALOG, "total_income")
"""Total income, 5005-R line 33 and line 15000 "Line 33 and line 15000: Line 28 plus line 32 =".
Not floored, so a loss larger than the other income is shown in brackets as the form prints it.
Produced by one core/sum (`t1_taxable_income_line_15000.yaml`); Step 3 starts from it."""

SCHEDULE_K_GROUP_PLAN_COVERED_LINE_50 = CountKind.declare(
    CATALOG, "schedule_k_group_plan_covered_line_50", non_negative=True
)
"""Group drug plan answer, Schedule K line 50 "You were covered by basic prescription drug
insurance provided by a group insurance plan (see line 447 in the guide) of which you, your spouse,
your father or your mother was a member, and this plan covered the cost of medications": 1 for yes,
0 for no, read as 0 when the caller gives no answer."""

SCHEDULE_K_GROUP_PLAN_COVERED_CHECKED_LINE_50 = CountKind.declare(
    CATALOG, "schedule_k_group_plan_covered_checked_line_50", non_negative=True
)
"""Group drug plan answer, checked, Schedule K line 50: the answer, refused above 1 so that the
situation cannot be checked twice."""

SCHEDULE_K_MESS_CLAIM_SLIP_LINE_51 = CountKind.declare(
    CATALOG, "schedule_k_mess_claim_slip_line_51", non_negative=True
)
"""MESS claim slip, Schedule K line 51 "You held a valid claim slip issued by the Ministère de
l’Emploi et de la Solidarité sociale (MESS)": 1 for yes, 0 for no, read as 0 when the caller
gives no answer. The months it applied are the month checks."""

SCHEDULE_K_MESS_CLAIM_SLIP_CHECKED_LINE_51 = CountKind.declare(
    CATALOG, "schedule_k_mess_claim_slip_checked_line_51", non_negative=True
)
"""MESS claim slip, checked, Schedule K line 51: the answer, refused above 1 so that the situation
cannot be checked twice."""

SCHEDULE_K_LAST_RESORT_ASSISTANCE_LINE_52 = CountKind.declare(
    CATALOG, "schedule_k_last_resort_assistance_line_52", non_negative=True
)
"""Last-resort assistance, Schedule K line 52 "You received last-resort financial assistance or
payments under the Aim for Employment Program or the Basic Income Program": 1 for yes, 0 for no,
read as 0 when the caller gives no answer. The months it applied are the month checks."""

SCHEDULE_K_LAST_RESORT_ASSISTANCE_CHECKED_LINE_52 = CountKind.declare(
    CATALOG, "schedule_k_last_resort_assistance_checked_line_52", non_negative=True
)
"""Last-resort assistance, checked, Schedule K line 52: the answer, refused above 1 so that the
situation cannot be checked twice."""

SCHEDULE_K_UNDER_18_NOT_MARRIED_LINE_53 = CountKind.declare(
    CATALOG, "schedule_k_under_18_not_married_line_53", non_negative=True
)
"""Under 18 and not married, Schedule K line 53 "You were under 18 and not married": 1 for yes, 0
for no, read as 0 when the caller gives no answer. The months it applied are the month checks."""

SCHEDULE_K_UNDER_18_NOT_MARRIED_CHECKED_LINE_53 = CountKind.declare(
    CATALOG, "schedule_k_under_18_not_married_checked_line_53", non_negative=True
)
"""Under 18 and not married, checked, Schedule K line 53: the answer, refused above 1 so that the
situation cannot be checked twice."""

SCHEDULE_K_FULL_TIME_STUDENT_LINE_54 = CountKind.declare(
    CATALOG, "schedule_k_full_time_student_line_54", non_negative=True
)
"""Full-time student, Schedule K line 54 "You were at least 18 but under 26, attended an educational
institution on a full-time basis and, at the time, did not have a spouse (see line 447 in the
guide)": 1 for yes, 0 for no, read as 0 when the caller gives no answer. The months it applied are
the month checks."""

SCHEDULE_K_FULL_TIME_STUDENT_CHECKED_LINE_54 = CountKind.declare(
    CATALOG, "schedule_k_full_time_student_checked_line_54", non_negative=True
)
"""Full-time student, checked, Schedule K line 54: the answer, refused above 1 so that the situation
cannot be checked twice."""

SCHEDULE_K_REGISTERED_INDIAN_OR_INUK_LINE_55 = CountKind.declare(
    CATALOG, "schedule_k_registered_indian_or_inuk_line_55", non_negative=True
)
"""Registered Indian or Inuk, Schedule K line 55 "You were an Indian registered with Indigenous
Services Canada (ISC) or were recognized as an Inuk by that department": 1 for yes, 0 for no, read
as 0 when the caller gives no answer. The months it applied are the month checks."""

SCHEDULE_K_REGISTERED_INDIAN_OR_INUK_CHECKED_LINE_55 = CountKind.declare(
    CATALOG, "schedule_k_registered_indian_or_inuk_checked_line_55", non_negative=True
)
"""Registered Indian or Inuk, checked, Schedule K line 55: the answer, refused above 1 so that the
situation cannot be checked twice."""

SCHEDULE_K_JAMES_BAY_BENEFICIARY_LINE_56 = CountKind.declare(
    CATALOG, "schedule_k_james_bay_beneficiary_line_56", non_negative=True
)
"""James Bay beneficiary, Schedule K line 56 "You were a beneficiary under the James Bay and
Northern Québec Agreement or the Northeastern Québec Agreement": 1 for yes, 0 for no, read as 0
when the caller gives no answer. The months it applied are the month checks."""

SCHEDULE_K_JAMES_BAY_BENEFICIARY_CHECKED_LINE_56 = CountKind.declare(
    CATALOG, "schedule_k_james_bay_beneficiary_checked_line_56", non_negative=True
)
"""James Bay beneficiary, checked, Schedule K line 56: the answer, refused above 1 so that the
situation cannot be checked twice."""

SCHEDULE_K_CHSLD_RESIDENT_LINE_57 = CountKind.declare(
    CATALOG, "schedule_k_chsld_resident_line_57", non_negative=True
)
"""CHSLD resident, Schedule K line 57 "You were in a residential and long-term care centre (CHSLD)":
1 for yes, 0 for no, read as 0 when the caller gives no answer. The months it applied are the
month checks."""

SCHEDULE_K_CHSLD_RESIDENT_CHECKED_LINE_57 = CountKind.declare(
    CATALOG, "schedule_k_chsld_resident_checked_line_57", non_negative=True
)
"""CHSLD resident, checked, Schedule K line 57: the answer, refused above 1 so that the situation
cannot be checked twice."""

SCHEDULE_K_FUNCTIONAL_IMPAIRMENT_LINE_58 = CountKind.declare(
    CATALOG, "schedule_k_functional_impairment_line_58", non_negative=True
)
"""Functional impairment, Schedule K line 58 "You had a functional impairment that occurred before
you turned 18 (see line 447 in the guide)": 1 for yes, 0 for no, read as 0 when the caller gives
no answer. The months it applied are the month checks."""

SCHEDULE_K_FUNCTIONAL_IMPAIRMENT_CHECKED_LINE_58 = CountKind.declare(
    CATALOG, "schedule_k_functional_impairment_checked_line_58", non_negative=True
)
"""Functional impairment, checked, Schedule K line 58: the answer, refused above 1 so that the
situation cannot be checked twice."""

SCHEDULE_K_OTHER_SITUATIONS_LINE_59 = CountKind.declare(
    CATALOG, "schedule_k_other_situations_line_59", non_negative=True
)
"""Other situations, Schedule K line 59 "One of the situations described under “Other situations” at
line 447 in the guide applied to you": 1 for yes, 0 for no, read as 0 when the caller gives no
answer. The months it applied are the month checks."""

SCHEDULE_K_OTHER_SITUATIONS_CHECKED_LINE_59 = CountKind.declare(
    CATALOG, "schedule_k_other_situations_checked_line_59", non_negative=True
)
"""Other situations, checked, Schedule K line 59: the answer, refused above 1 so that the situation
cannot be checked twice."""

SCHEDULE_K_MONTH_JANUARY = CountKind.declare(CATALOG, "schedule_k_month_january", non_negative=True)
"""January, Schedule K Part B section 1 Month(s) "check the month(s) for which the situation(s)
applied to you (for at least one day). Do not check the same month more than once": 1 when
checked, 0 when not, read as 0 when the caller gives no answer. The column is shared by lines 50
to 59."""

SCHEDULE_K_MONTH_JANUARY_CHECKED = CountKind.declare(
    CATALOG, "schedule_k_month_january_checked", non_negative=True
)
"""January, checked, Schedule K Part B section 1 Month(s): the answer, refused above 1 so that the
month cannot be checked twice."""

SCHEDULE_K_MONTH_JANUARY_MONTHS = AmountKind.declare(
    CATALOG, "schedule_k_month_january_months", non_negative=True
)
"""January, in months, Schedule K Part B section 1 Month(s) "check the month(s) for which the
situation(s) applied to you (for at least one day)": the checked answer as a figure of months, 1 for
a month checked and 0 for a month not checked, from the `ca-qc/schedule_k_month_months` dataset.
Boxes 60 and 61 add these figures."""

SCHEDULE_K_MONTH_FEBRUARY = CountKind.declare(
    CATALOG, "schedule_k_month_february", non_negative=True
)
"""February, Schedule K Part B section 1 Month(s) "check the month(s) for which the situation(s)
applied to you (for at least one day). Do not check the same month more than once": 1 when checked,
0 when not, read as 0 when the caller gives no answer. The column is shared by lines 50 to 59."""

SCHEDULE_K_MONTH_FEBRUARY_CHECKED = CountKind.declare(
    CATALOG, "schedule_k_month_february_checked", non_negative=True
)
"""February, checked, Schedule K Part B section 1 Month(s): the answer, refused above 1 so that the
month cannot be checked twice."""

SCHEDULE_K_MONTH_FEBRUARY_MONTHS = AmountKind.declare(
    CATALOG, "schedule_k_month_february_months", non_negative=True
)
"""February, in months, Schedule K Part B section 1 Month(s) "check the month(s) for which the
situation(s) applied to you (for at least one day)": the checked answer as a figure of months, 1 for
a month checked and 0 for a month not checked, from the `ca-qc/schedule_k_month_months` dataset.
Boxes 60 and 61 add these figures."""

SCHEDULE_K_MONTH_MARCH = CountKind.declare(CATALOG, "schedule_k_month_march", non_negative=True)
"""March, Schedule K Part B section 1 Month(s) "check the month(s) for which the situation(s)
applied to you (for at least one day). Do not check the same month more than once": 1 when
checked, 0 when not, read as 0 when the caller gives no answer. The column is shared by lines 50
to 59."""

SCHEDULE_K_MONTH_MARCH_CHECKED = CountKind.declare(
    CATALOG, "schedule_k_month_march_checked", non_negative=True
)
"""March, checked, Schedule K Part B section 1 Month(s): the answer, refused above 1 so that the
month cannot be checked twice."""

SCHEDULE_K_MONTH_MARCH_MONTHS = AmountKind.declare(
    CATALOG, "schedule_k_month_march_months", non_negative=True
)
"""March, in months, Schedule K Part B section 1 Month(s) "check the month(s) for which the
situation(s) applied to you (for at least one day)": the checked answer as a figure of months, 1 for
a month checked and 0 for a month not checked, from the `ca-qc/schedule_k_month_months` dataset.
Boxes 60 and 61 add these figures."""

SCHEDULE_K_MONTH_APRIL = CountKind.declare(CATALOG, "schedule_k_month_april", non_negative=True)
"""April, Schedule K Part B section 1 Month(s) "check the month(s) for which the situation(s)
applied to you (for at least one day). Do not check the same month more than once": 1 when
checked, 0 when not, read as 0 when the caller gives no answer. The column is shared by lines 50
to 59."""

SCHEDULE_K_MONTH_APRIL_CHECKED = CountKind.declare(
    CATALOG, "schedule_k_month_april_checked", non_negative=True
)
"""April, checked, Schedule K Part B section 1 Month(s): the answer, refused above 1 so that the
month cannot be checked twice."""

SCHEDULE_K_MONTH_APRIL_MONTHS = AmountKind.declare(
    CATALOG, "schedule_k_month_april_months", non_negative=True
)
"""April, in months, Schedule K Part B section 1 Month(s) "check the month(s) for which the
situation(s) applied to you (for at least one day)": the checked answer as a figure of months, 1 for
a month checked and 0 for a month not checked, from the `ca-qc/schedule_k_month_months` dataset.
Boxes 60 and 61 add these figures."""

SCHEDULE_K_MONTH_MAY = CountKind.declare(CATALOG, "schedule_k_month_may", non_negative=True)
"""May, Schedule K Part B section 1 Month(s) "check the month(s) for which the situation(s) applied
to you (for at least one day). Do not check the same month more than once": 1 when checked, 0
when not, read as 0 when the caller gives no answer. The column is shared by lines 50 to 59."""

SCHEDULE_K_MONTH_MAY_CHECKED = CountKind.declare(
    CATALOG, "schedule_k_month_may_checked", non_negative=True
)
"""May, checked, Schedule K Part B section 1 Month(s): the answer, refused above 1 so that the month
cannot be checked twice."""

SCHEDULE_K_MONTH_MAY_MONTHS = AmountKind.declare(
    CATALOG, "schedule_k_month_may_months", non_negative=True
)
"""May, in months, Schedule K Part B section 1 Month(s) "check the month(s) for which the
situation(s) applied to you (for at least one day)": the checked answer as a figure of months, 1 for
a month checked and 0 for a month not checked, from the `ca-qc/schedule_k_month_months` dataset.
Boxes 60 and 61 add these figures."""

SCHEDULE_K_MONTH_JUNE = CountKind.declare(CATALOG, "schedule_k_month_june", non_negative=True)
"""June, Schedule K Part B section 1 Month(s) "check the month(s) for which the situation(s) applied
to you (for at least one day). Do not check the same month more than once": 1 when checked, 0
when not, read as 0 when the caller gives no answer. The column is shared by lines 50 to 59."""

SCHEDULE_K_MONTH_JUNE_CHECKED = CountKind.declare(
    CATALOG, "schedule_k_month_june_checked", non_negative=True
)
"""June, checked, Schedule K Part B section 1 Month(s): the answer, refused above 1 so that the
month cannot be checked twice."""

SCHEDULE_K_MONTH_JUNE_MONTHS = AmountKind.declare(
    CATALOG, "schedule_k_month_june_months", non_negative=True
)
"""June, in months, Schedule K Part B section 1 Month(s) "check the month(s) for which the
situation(s) applied to you (for at least one day)": the checked answer as a figure of months, 1 for
a month checked and 0 for a month not checked, from the `ca-qc/schedule_k_month_months` dataset.
Boxes 60 and 61 add these figures."""

SCHEDULE_K_MONTH_JULY = CountKind.declare(CATALOG, "schedule_k_month_july", non_negative=True)
"""July, Schedule K Part B section 1 Month(s) "check the month(s) for which the situation(s) applied
to you (for at least one day). Do not check the same month more than once": 1 when checked, 0
when not, read as 0 when the caller gives no answer. The column is shared by lines 50 to 59."""

SCHEDULE_K_MONTH_JULY_CHECKED = CountKind.declare(
    CATALOG, "schedule_k_month_july_checked", non_negative=True
)
"""July, checked, Schedule K Part B section 1 Month(s): the answer, refused above 1 so that the
month cannot be checked twice."""

SCHEDULE_K_MONTH_JULY_MONTHS = AmountKind.declare(
    CATALOG, "schedule_k_month_july_months", non_negative=True
)
"""July, in months, Schedule K Part B section 1 Month(s) "check the month(s) for which the
situation(s) applied to you (for at least one day)": the checked answer as a figure of months, 1 for
a month checked and 0 for a month not checked, from the `ca-qc/schedule_k_month_months` dataset.
Boxes 60 and 61 add these figures."""

SCHEDULE_K_MONTH_AUGUST = CountKind.declare(CATALOG, "schedule_k_month_august", non_negative=True)
"""August, Schedule K Part B section 1 Month(s) "check the month(s) for which the situation(s)
applied to you (for at least one day). Do not check the same month more than once": 1 when
checked, 0 when not, read as 0 when the caller gives no answer. The column is shared by lines 50
to 59."""

SCHEDULE_K_MONTH_AUGUST_CHECKED = CountKind.declare(
    CATALOG, "schedule_k_month_august_checked", non_negative=True
)
"""August, checked, Schedule K Part B section 1 Month(s): the answer, refused above 1 so that the
month cannot be checked twice."""

SCHEDULE_K_MONTH_AUGUST_MONTHS = AmountKind.declare(
    CATALOG, "schedule_k_month_august_months", non_negative=True
)
"""August, in months, Schedule K Part B section 1 Month(s) "check the month(s) for which the
situation(s) applied to you (for at least one day)": the checked answer as a figure of months, 1 for
a month checked and 0 for a month not checked, from the `ca-qc/schedule_k_month_months` dataset.
Boxes 60 and 61 add these figures."""

SCHEDULE_K_MONTH_SEPTEMBER = CountKind.declare(
    CATALOG, "schedule_k_month_september", non_negative=True
)
"""September, Schedule K Part B section 1 Month(s) "check the month(s) for which the situation(s)
applied to you (for at least one day). Do not check the same month more than once": 1 when checked,
0 when not, read as 0 when the caller gives no answer. The column is shared by lines 50 to 59."""

SCHEDULE_K_MONTH_SEPTEMBER_CHECKED = CountKind.declare(
    CATALOG, "schedule_k_month_september_checked", non_negative=True
)
"""September, checked, Schedule K Part B section 1 Month(s): the answer, refused above 1 so that the
month cannot be checked twice."""

SCHEDULE_K_MONTH_SEPTEMBER_MONTHS = AmountKind.declare(
    CATALOG, "schedule_k_month_september_months", non_negative=True
)
"""September, in months, Schedule K Part B section 1 Month(s) "check the month(s) for which the
situation(s) applied to you (for at least one day)": the checked answer as a figure of months, 1 for
a month checked and 0 for a month not checked, from the `ca-qc/schedule_k_month_months` dataset.
Boxes 60 and 61 add these figures."""

SCHEDULE_K_MONTH_OCTOBER = CountKind.declare(CATALOG, "schedule_k_month_october", non_negative=True)
"""October, Schedule K Part B section 1 Month(s) "check the month(s) for which the situation(s)
applied to you (for at least one day). Do not check the same month more than once": 1 when
checked, 0 when not, read as 0 when the caller gives no answer. The column is shared by lines 50
to 59."""

SCHEDULE_K_MONTH_OCTOBER_CHECKED = CountKind.declare(
    CATALOG, "schedule_k_month_october_checked", non_negative=True
)
"""October, checked, Schedule K Part B section 1 Month(s): the answer, refused above 1 so that the
month cannot be checked twice."""

SCHEDULE_K_MONTH_OCTOBER_MONTHS = AmountKind.declare(
    CATALOG, "schedule_k_month_october_months", non_negative=True
)
"""October, in months, Schedule K Part B section 1 Month(s) "check the month(s) for which the
situation(s) applied to you (for at least one day)": the checked answer as a figure of months, 1 for
a month checked and 0 for a month not checked, from the `ca-qc/schedule_k_month_months` dataset.
Boxes 60 and 61 add these figures."""

SCHEDULE_K_MONTH_NOVEMBER = CountKind.declare(
    CATALOG, "schedule_k_month_november", non_negative=True
)
"""November, Schedule K Part B section 1 Month(s) "check the month(s) for which the situation(s)
applied to you (for at least one day). Do not check the same month more than once": 1 when checked,
0 when not, read as 0 when the caller gives no answer. The column is shared by lines 50 to 59."""

SCHEDULE_K_MONTH_NOVEMBER_CHECKED = CountKind.declare(
    CATALOG, "schedule_k_month_november_checked", non_negative=True
)
"""November, checked, Schedule K Part B section 1 Month(s): the answer, refused above 1 so that the
month cannot be checked twice."""

SCHEDULE_K_MONTH_NOVEMBER_MONTHS = AmountKind.declare(
    CATALOG, "schedule_k_month_november_months", non_negative=True
)
"""November, in months, Schedule K Part B section 1 Month(s) "check the month(s) for which the
situation(s) applied to you (for at least one day)": the checked answer as a figure of months, 1 for
a month checked and 0 for a month not checked, from the `ca-qc/schedule_k_month_months` dataset.
Boxes 60 and 61 add these figures."""

SCHEDULE_K_MONTH_DECEMBER = CountKind.declare(
    CATALOG, "schedule_k_month_december", non_negative=True
)
"""December, Schedule K Part B section 1 Month(s) "check the month(s) for which the situation(s)
applied to you (for at least one day). Do not check the same month more than once": 1 when checked,
0 when not, read as 0 when the caller gives no answer. The column is shared by lines 50 to 59."""

SCHEDULE_K_MONTH_DECEMBER_CHECKED = CountKind.declare(
    CATALOG, "schedule_k_month_december_checked", non_negative=True
)
"""December, checked, Schedule K Part B section 1 Month(s): the answer, refused above 1 so that the
month cannot be checked twice."""

SCHEDULE_K_MONTH_DECEMBER_MONTHS = AmountKind.declare(
    CATALOG, "schedule_k_month_december_months", non_negative=True
)
"""December, in months, Schedule K Part B section 1 Month(s) "check the month(s) for which the
situation(s) applied to you (for at least one day)": the checked answer as a figure of months, 1 for
a month checked and 0 for a month not checked, from the `ca-qc/schedule_k_month_months` dataset.
Boxes 60 and 61 add these figures."""

SCHEDULE_K_MONTHS_JANUARY_TO_JUNE_BOX_60 = AmountKind.declare(
    CATALOG, "schedule_k_months_january_to_june_box_60", non_negative=True
)
"""Number of months checked from January to June, Schedule K box 60: the six month checks of January
to June added, in months."""

SCHEDULE_K_MONTHS_JULY_TO_DECEMBER_BOX_61 = AmountKind.declare(
    CATALOG, "schedule_k_months_july_to_december_box_61", non_negative=True
)
"""Number of months checked from July to December, Schedule K box 61: the six month checks of July
to December added, in months."""

SCHEDULE_K_MONTHS_CHECKED_BOXES_60_61 = AmountKind.declare(
    CATALOG, "schedule_k_months_checked_boxes_60_61", non_negative=True
)
"""Schedule K, "Add boxes 60 and 61", in months: boxes 60 and 61 added, the first part of box 62
(`tp1_schedule_k_box_62_months_checked.yaml`)."""

SCHEDULE_K_OTHER_SITUATIONS_MONTHS_LINE_59 = AmountKind.declare(
    CATALOG, "schedule_k_other_situations_months_line_59", non_negative=True
)
"""The months a checked Schedule K line 59 enters on box 62, in months: 12 when line 59 is checked,
0 when not (guide TP-1.G-V (2025-12), "Other situations (lines 59 and 73 of Schedule K)": "Enter
'12' on line 62 or 76 of Schedule K, as applicable")."""

SCHEDULE_K_MONTHS_BEFORE_CHECK_BOX_62 = AmountKind.declare(
    CATALOG, "schedule_k_months_before_check_box_62", non_negative=True
)
"""Months before the check, Schedule K box 62 "Add boxes 60 and 61": the greater of boxes 60 and 61
added and the 12 months a checked line 59 enters, in months, before the situations and months are
found to agree (`tp1_schedule_k_box_62_months_entered.yaml`); not a line of the form.

Not triggered as box 62 until the check passes: the figure is read by the check and by box 62
only."""

SCHEDULE_K_MONTHS_AND_SITUATIONS_AGREE = CountKind.declare(
    CATALOG, "schedule_k_months_and_situations_agree", non_negative=True
)
"""Situations and months agree, Schedule K Part B, section 1 "check YES for each applicable
situation and check the month(s) for which the situation(s) applied to you (for at least one day)":
1 when there is no month and no yes answer on lines 50 to 59, or a month and at least one yes, 0
otherwise (`ca-qc/schedule_k_months_and_situations_conditions`). One ca/count_by_conditions
(`tp1_schedule_k_months_and_situations_agree.yaml`); not a line of the form."""

SCHEDULE_K_MONTHS_AND_SITUATIONS_AGREE_CHECKED = CountKind.declare(
    CATALOG, "schedule_k_months_and_situations_agree_checked", non_negative=True
)
"""Situations and months agree, checked, Schedule K Part B, section 1: the count of whether they
agree, refused below 1 so that a situation with no month, or a month with no situation, is not read
(`tp1_schedule_k_months_and_situations_check.yaml`); box 62 counts its months by it."""

SCHEDULE_K_MONTHS_TOTAL_BOX_62 = AmountKind.declare(
    CATALOG, "schedule_k_months_total_box_62", non_negative=True
)
"""Months checked, Schedule K box 62 "Add boxes 60 and 61": the greater of boxes 60 and 61 added and
the 12 months a checked line 59 enters, in months, once the situations and months agree."""

SCHEDULE_K_SPOUSE_GROUP_PLAN_COVERED_LINE_64 = CountKind.declare(
    CATALOG, "schedule_k_spouse_group_plan_covered_line_64", non_negative=True
)
"""Spouse's group drug plan answer, Schedule K line 64 "Your spouse was covered by basic
prescription drug insurance provided by a group insurance plan (see line 447 in the guide) of which
you, your spouse, your spouse's father or your spouse's mother was a member, and this plan covered
the cost of medications": 1 for yes, 0 for no, read as 0 when the caller gives no answer.

Not triggered unless the filer chooses to pay the spouse's premium and had a spouse on December 31;
otherwise the answer changes no line that is counted."""

SCHEDULE_K_SPOUSE_GROUP_PLAN_COVERED_CHECKED_LINE_64 = CountKind.declare(
    CATALOG, "schedule_k_spouse_group_plan_covered_checked_line_64", non_negative=True
)
"""Spouse's group drug plan answer, checked, Schedule K line 64: the answer, refused above 1 so that
the situation cannot be checked twice."""

SCHEDULE_K_SPOUSE_MESS_CLAIM_SLIP_LINE_65 = CountKind.declare(
    CATALOG, "schedule_k_spouse_mess_claim_slip_line_65", non_negative=True
)
"""Spouse, mess claim slip, Schedule K line 65 "Your spouse held a valid claim slip issued by the
MESS": 1 for yes, 0 for no, read as 0 when the caller gives no answer. The months it applied are the
spouse month checks."""

SCHEDULE_K_SPOUSE_MESS_CLAIM_SLIP_CHECKED_LINE_65 = CountKind.declare(
    CATALOG, "schedule_k_spouse_mess_claim_slip_checked_line_65", non_negative=True
)
"""Spouse, mess claim slip, checked, Schedule K line 65: the answer, refused above 1 so that the
situation cannot be checked twice."""

SCHEDULE_K_SPOUSE_LAST_RESORT_ASSISTANCE_LINE_66 = CountKind.declare(
    CATALOG, "schedule_k_spouse_last_resort_assistance_line_66", non_negative=True
)
"""Spouse, last-resort assistance, Schedule K line 66 "Your spouse received last-resort financial
assistance or payments under the Aim for Employment Program or the Basic Income Program": 1 for yes,
0 for no, read as 0 when the caller gives no answer. The months it applied are the spouse month
checks."""

SCHEDULE_K_SPOUSE_LAST_RESORT_ASSISTANCE_CHECKED_LINE_66 = CountKind.declare(
    CATALOG, "schedule_k_spouse_last_resort_assistance_checked_line_66", non_negative=True
)
"""Spouse, last-resort assistance, checked, Schedule K line 66: the answer, refused above 1 so that
the situation cannot be checked twice."""

SCHEDULE_K_SPOUSE_UNDER_18_NOT_MARRIED_LINE_67 = CountKind.declare(
    CATALOG, "schedule_k_spouse_under_18_not_married_line_67", non_negative=True
)
"""Spouse, under 18 and not married, Schedule K line 67 "Your spouse was under 18 and not married at
the time": 1 for yes, 0 for no, read as 0 when the caller gives no answer. The months it applied are
the spouse month checks."""

SCHEDULE_K_SPOUSE_UNDER_18_NOT_MARRIED_CHECKED_LINE_67 = CountKind.declare(
    CATALOG, "schedule_k_spouse_under_18_not_married_checked_line_67", non_negative=True
)
"""Spouse, under 18 and not married, checked, Schedule K line 67: the answer, refused above 1 so
that the situation cannot be checked twice."""

SCHEDULE_K_SPOUSE_FULL_TIME_STUDENT_LINE_68 = CountKind.declare(
    CATALOG, "schedule_k_spouse_full_time_student_line_68", non_negative=True
)
"""Spouse, full-time student, Schedule K line 68 "Your spouse was at least 18 but under 26, attended
an educational institution on a full-time basis and, at the time, did not have a spouse (see line
447 in the guide)": 1 for yes, 0 for no, read as 0 when the caller gives no answer. The months it
applied are the spouse month checks."""

SCHEDULE_K_SPOUSE_FULL_TIME_STUDENT_CHECKED_LINE_68 = CountKind.declare(
    CATALOG, "schedule_k_spouse_full_time_student_checked_line_68", non_negative=True
)
"""Spouse, full-time student, checked, Schedule K line 68: the answer, refused above 1 so that the
situation cannot be checked twice."""

SCHEDULE_K_SPOUSE_REGISTERED_INDIAN_OR_INUK_LINE_69 = CountKind.declare(
    CATALOG, "schedule_k_spouse_registered_indian_or_inuk_line_69", non_negative=True
)
"""Spouse, registered indian or inuk, Schedule K line 69 "Your spouse was an Indian registered with
ISC or was recognized as an Inuk by that department": 1 for yes, 0 for no, read as 0 when the caller
gives no answer. The months it applied are the spouse month checks."""

SCHEDULE_K_SPOUSE_REGISTERED_INDIAN_OR_INUK_CHECKED_LINE_69 = CountKind.declare(
    CATALOG, "schedule_k_spouse_registered_indian_or_inuk_checked_line_69", non_negative=True
)
"""Spouse, registered indian or inuk, checked, Schedule K line 69: the answer, refused above 1 so
that the situation cannot be checked twice."""

SCHEDULE_K_SPOUSE_JAMES_BAY_BENEFICIARY_LINE_70 = CountKind.declare(
    CATALOG, "schedule_k_spouse_james_bay_beneficiary_line_70", non_negative=True
)
"""Spouse, james bay beneficiary, Schedule K line 70 "Your spouse was a beneficiary under the James
Bay and Northern Québec Agreement or the Northeastern Québec Agreement": 1 for yes, 0 for no, read
as 0 when the caller gives no answer. The months it applied are the spouse month checks."""

SCHEDULE_K_SPOUSE_JAMES_BAY_BENEFICIARY_CHECKED_LINE_70 = CountKind.declare(
    CATALOG, "schedule_k_spouse_james_bay_beneficiary_checked_line_70", non_negative=True
)
"""Spouse, james bay beneficiary, checked, Schedule K line 70: the answer, refused above 1 so that
the situation cannot be checked twice."""

SCHEDULE_K_SPOUSE_CHSLD_RESIDENT_LINE_71 = CountKind.declare(
    CATALOG, "schedule_k_spouse_chsld_resident_line_71", non_negative=True
)
"""Spouse, chsld resident, Schedule K line 71 "Your spouse was in a CHSLD": 1 for yes, 0 for no,
read as 0 when the caller gives no answer. The months it applied are the spouse month checks."""

SCHEDULE_K_SPOUSE_CHSLD_RESIDENT_CHECKED_LINE_71 = CountKind.declare(
    CATALOG, "schedule_k_spouse_chsld_resident_checked_line_71", non_negative=True
)
"""Spouse, chsld resident, checked, Schedule K line 71: the answer, refused above 1 so that the
situation cannot be checked twice."""

SCHEDULE_K_SPOUSE_FUNCTIONAL_IMPAIRMENT_LINE_72 = CountKind.declare(
    CATALOG, "schedule_k_spouse_functional_impairment_line_72", non_negative=True
)
"""Spouse, functional impairment, Schedule K line 72 "Your spouse had a functional impairment that
occurred before they turned 18 (see line 447 in the guide)": 1 for yes, 0 for no, read as 0 when the
caller gives no answer. The months it applied are the spouse month checks."""

SCHEDULE_K_SPOUSE_FUNCTIONAL_IMPAIRMENT_CHECKED_LINE_72 = CountKind.declare(
    CATALOG, "schedule_k_spouse_functional_impairment_checked_line_72", non_negative=True
)
"""Spouse, functional impairment, checked, Schedule K line 72: the answer, refused above 1 so that
the situation cannot be checked twice."""

SCHEDULE_K_SPOUSE_OTHER_SITUATIONS_LINE_73 = CountKind.declare(
    CATALOG, "schedule_k_spouse_other_situations_line_73", non_negative=True
)
"""Spouse, other situations, Schedule K line 73 "One of the situations described under “Other
situations” at line 447 in the guide applied to your spouse": 1 for yes, 0 for no, read as 0 when
the caller gives no answer. The months it applied are the spouse month checks."""

SCHEDULE_K_SPOUSE_OTHER_SITUATIONS_CHECKED_LINE_73 = CountKind.declare(
    CATALOG, "schedule_k_spouse_other_situations_checked_line_73", non_negative=True
)
"""Spouse, other situations, checked, Schedule K line 73: the answer, refused above 1 so that the
situation cannot be checked twice."""

SCHEDULE_K_SPOUSE_MONTH_JANUARY = CountKind.declare(
    CATALOG, "schedule_k_spouse_month_january", non_negative=True
)
"""January, spouse, Schedule K Part B section 2 Month(s) "check the month(s) for which the
situation(s) applied to your spouse (for at least one day). Do not check the same month more than
once": 1 when checked, 0 when not, read as 0 when the caller gives no answer. The column is shared
by lines 64 to 73."""

SCHEDULE_K_SPOUSE_MONTH_JANUARY_CHECKED = CountKind.declare(
    CATALOG, "schedule_k_spouse_month_january_checked", non_negative=True
)
"""January, spouse, checked, Schedule K Part B section 2 Month(s): the answer, refused above 1 so
that the month cannot be checked twice."""

SCHEDULE_K_SPOUSE_MONTH_JANUARY_MONTHS = AmountKind.declare(
    CATALOG, "schedule_k_spouse_month_january_months", non_negative=True
)
"""January, spouse, in months, Schedule K Part B section 2 Month(s): the checked answer as a figure
of months, 1 for a month checked and 0 for a month not checked, from the
`ca-qc/schedule_k_month_months` dataset. Boxes 74 and 75 add these figures."""

SCHEDULE_K_SPOUSE_MONTH_FEBRUARY = CountKind.declare(
    CATALOG, "schedule_k_spouse_month_february", non_negative=True
)
"""February, spouse, Schedule K Part B section 2 Month(s) "check the month(s) for which the
situation(s) applied to your spouse (for at least one day). Do not check the same month more than
once": 1 when checked, 0 when not, read as 0 when the caller gives no answer. The column is shared
by lines 64 to 73."""

SCHEDULE_K_SPOUSE_MONTH_FEBRUARY_CHECKED = CountKind.declare(
    CATALOG, "schedule_k_spouse_month_february_checked", non_negative=True
)
"""February, spouse, checked, Schedule K Part B section 2 Month(s): the answer, refused above 1 so
that the month cannot be checked twice."""

SCHEDULE_K_SPOUSE_MONTH_FEBRUARY_MONTHS = AmountKind.declare(
    CATALOG, "schedule_k_spouse_month_february_months", non_negative=True
)
"""February, spouse, in months, Schedule K Part B section 2 Month(s): the checked answer as a figure
of months, 1 for a month checked and 0 for a month not checked, from the
`ca-qc/schedule_k_month_months` dataset. Boxes 74 and 75 add these figures."""

SCHEDULE_K_SPOUSE_MONTH_MARCH = CountKind.declare(
    CATALOG, "schedule_k_spouse_month_march", non_negative=True
)
"""March, spouse, Schedule K Part B section 2 Month(s) "check the month(s) for which the
situation(s) applied to your spouse (for at least one day). Do not check the same month more than
once": 1 when checked, 0 when not, read as 0 when the caller gives no answer. The column is shared
by lines 64 to 73."""

SCHEDULE_K_SPOUSE_MONTH_MARCH_CHECKED = CountKind.declare(
    CATALOG, "schedule_k_spouse_month_march_checked", non_negative=True
)
"""March, spouse, checked, Schedule K Part B section 2 Month(s): the answer, refused above 1 so that
the month cannot be checked twice."""

SCHEDULE_K_SPOUSE_MONTH_MARCH_MONTHS = AmountKind.declare(
    CATALOG, "schedule_k_spouse_month_march_months", non_negative=True
)
"""March, spouse, in months, Schedule K Part B section 2 Month(s): the checked answer as a figure of
months, 1 for a month checked and 0 for a month not checked, from the
`ca-qc/schedule_k_month_months` dataset. Boxes 74 and 75 add these figures."""

SCHEDULE_K_SPOUSE_MONTH_APRIL = CountKind.declare(
    CATALOG, "schedule_k_spouse_month_april", non_negative=True
)
"""April, spouse, Schedule K Part B section 2 Month(s) "check the month(s) for which the
situation(s) applied to your spouse (for at least one day). Do not check the same month more than
once": 1 when checked, 0 when not, read as 0 when the caller gives no answer. The column is shared
by lines 64 to 73."""

SCHEDULE_K_SPOUSE_MONTH_APRIL_CHECKED = CountKind.declare(
    CATALOG, "schedule_k_spouse_month_april_checked", non_negative=True
)
"""April, spouse, checked, Schedule K Part B section 2 Month(s): the answer, refused above 1 so that
the month cannot be checked twice."""

SCHEDULE_K_SPOUSE_MONTH_APRIL_MONTHS = AmountKind.declare(
    CATALOG, "schedule_k_spouse_month_april_months", non_negative=True
)
"""April, spouse, in months, Schedule K Part B section 2 Month(s): the checked answer as a figure of
months, 1 for a month checked and 0 for a month not checked, from the
`ca-qc/schedule_k_month_months` dataset. Boxes 74 and 75 add these figures."""

SCHEDULE_K_SPOUSE_MONTH_MAY = CountKind.declare(
    CATALOG, "schedule_k_spouse_month_may", non_negative=True
)
"""May, spouse, Schedule K Part B section 2 Month(s) "check the month(s) for which the situation(s)
applied to your spouse (for at least one day). Do not check the same month more than once": 1 when
checked, 0 when not, read as 0 when the caller gives no answer. The column is shared by lines 64 to
73."""

SCHEDULE_K_SPOUSE_MONTH_MAY_CHECKED = CountKind.declare(
    CATALOG, "schedule_k_spouse_month_may_checked", non_negative=True
)
"""May, spouse, checked, Schedule K Part B section 2 Month(s): the answer, refused above 1 so that
the month cannot be checked twice."""

SCHEDULE_K_SPOUSE_MONTH_MAY_MONTHS = AmountKind.declare(
    CATALOG, "schedule_k_spouse_month_may_months", non_negative=True
)
"""May, spouse, in months, Schedule K Part B section 2 Month(s): the checked answer as a figure of
months, 1 for a month checked and 0 for a month not checked, from the
`ca-qc/schedule_k_month_months` dataset. Boxes 74 and 75 add these figures."""

SCHEDULE_K_SPOUSE_MONTH_JUNE = CountKind.declare(
    CATALOG, "schedule_k_spouse_month_june", non_negative=True
)
"""June, spouse, Schedule K Part B section 2 Month(s) "check the month(s) for which the situation(s)
applied to your spouse (for at least one day). Do not check the same month more than once": 1 when
checked, 0 when not, read as 0 when the caller gives no answer. The column is shared by lines 64 to
73."""

SCHEDULE_K_SPOUSE_MONTH_JUNE_CHECKED = CountKind.declare(
    CATALOG, "schedule_k_spouse_month_june_checked", non_negative=True
)
"""June, spouse, checked, Schedule K Part B section 2 Month(s): the answer, refused above 1 so that
the month cannot be checked twice."""

SCHEDULE_K_SPOUSE_MONTH_JUNE_MONTHS = AmountKind.declare(
    CATALOG, "schedule_k_spouse_month_june_months", non_negative=True
)
"""June, spouse, in months, Schedule K Part B section 2 Month(s): the checked answer as a figure of
months, 1 for a month checked and 0 for a month not checked, from the
`ca-qc/schedule_k_month_months` dataset. Boxes 74 and 75 add these figures."""

SCHEDULE_K_SPOUSE_MONTH_JULY = CountKind.declare(
    CATALOG, "schedule_k_spouse_month_july", non_negative=True
)
"""July, spouse, Schedule K Part B section 2 Month(s) "check the month(s) for which the situation(s)
applied to your spouse (for at least one day). Do not check the same month more than once": 1 when
checked, 0 when not, read as 0 when the caller gives no answer. The column is shared by lines 64 to
73."""

SCHEDULE_K_SPOUSE_MONTH_JULY_CHECKED = CountKind.declare(
    CATALOG, "schedule_k_spouse_month_july_checked", non_negative=True
)
"""July, spouse, checked, Schedule K Part B section 2 Month(s): the answer, refused above 1 so that
the month cannot be checked twice."""

SCHEDULE_K_SPOUSE_MONTH_JULY_MONTHS = AmountKind.declare(
    CATALOG, "schedule_k_spouse_month_july_months", non_negative=True
)
"""July, spouse, in months, Schedule K Part B section 2 Month(s): the checked answer as a figure of
months, 1 for a month checked and 0 for a month not checked, from the
`ca-qc/schedule_k_month_months` dataset. Boxes 74 and 75 add these figures."""

SCHEDULE_K_SPOUSE_MONTH_AUGUST = CountKind.declare(
    CATALOG, "schedule_k_spouse_month_august", non_negative=True
)
"""August, spouse, Schedule K Part B section 2 Month(s) "check the month(s) for which the
situation(s) applied to your spouse (for at least one day). Do not check the same month more than
once": 1 when checked, 0 when not, read as 0 when the caller gives no answer. The column is shared
by lines 64 to 73."""

SCHEDULE_K_SPOUSE_MONTH_AUGUST_CHECKED = CountKind.declare(
    CATALOG, "schedule_k_spouse_month_august_checked", non_negative=True
)
"""August, spouse, checked, Schedule K Part B section 2 Month(s): the answer, refused above 1 so
that the month cannot be checked twice."""

SCHEDULE_K_SPOUSE_MONTH_AUGUST_MONTHS = AmountKind.declare(
    CATALOG, "schedule_k_spouse_month_august_months", non_negative=True
)
"""August, spouse, in months, Schedule K Part B section 2 Month(s): the checked answer as a figure
of months, 1 for a month checked and 0 for a month not checked, from the
`ca-qc/schedule_k_month_months` dataset. Boxes 74 and 75 add these figures."""

SCHEDULE_K_SPOUSE_MONTH_SEPTEMBER = CountKind.declare(
    CATALOG, "schedule_k_spouse_month_september", non_negative=True
)
"""September, spouse, Schedule K Part B section 2 Month(s) "check the month(s) for which the
situation(s) applied to your spouse (for at least one day). Do not check the same month more than
once": 1 when checked, 0 when not, read as 0 when the caller gives no answer. The column is shared
by lines 64 to 73."""

SCHEDULE_K_SPOUSE_MONTH_SEPTEMBER_CHECKED = CountKind.declare(
    CATALOG, "schedule_k_spouse_month_september_checked", non_negative=True
)
"""September, spouse, checked, Schedule K Part B section 2 Month(s): the answer, refused above 1 so
that the month cannot be checked twice."""

SCHEDULE_K_SPOUSE_MONTH_SEPTEMBER_MONTHS = AmountKind.declare(
    CATALOG, "schedule_k_spouse_month_september_months", non_negative=True
)
"""September, spouse, in months, Schedule K Part B section 2 Month(s): the checked answer as a
figure of months, 1 for a month checked and 0 for a month not checked, from the
`ca-qc/schedule_k_month_months` dataset. Boxes 74 and 75 add these figures."""

SCHEDULE_K_SPOUSE_MONTH_OCTOBER = CountKind.declare(
    CATALOG, "schedule_k_spouse_month_october", non_negative=True
)
"""October, spouse, Schedule K Part B section 2 Month(s) "check the month(s) for which the
situation(s) applied to your spouse (for at least one day). Do not check the same month more than
once": 1 when checked, 0 when not, read as 0 when the caller gives no answer. The column is shared
by lines 64 to 73."""

SCHEDULE_K_SPOUSE_MONTH_OCTOBER_CHECKED = CountKind.declare(
    CATALOG, "schedule_k_spouse_month_october_checked", non_negative=True
)
"""October, spouse, checked, Schedule K Part B section 2 Month(s): the answer, refused above 1 so
that the month cannot be checked twice."""

SCHEDULE_K_SPOUSE_MONTH_OCTOBER_MONTHS = AmountKind.declare(
    CATALOG, "schedule_k_spouse_month_october_months", non_negative=True
)
"""October, spouse, in months, Schedule K Part B section 2 Month(s): the checked answer as a figure
of months, 1 for a month checked and 0 for a month not checked, from the
`ca-qc/schedule_k_month_months` dataset. Boxes 74 and 75 add these figures."""

SCHEDULE_K_SPOUSE_MONTH_NOVEMBER = CountKind.declare(
    CATALOG, "schedule_k_spouse_month_november", non_negative=True
)
"""November, spouse, Schedule K Part B section 2 Month(s) "check the month(s) for which the
situation(s) applied to your spouse (for at least one day). Do not check the same month more than
once": 1 when checked, 0 when not, read as 0 when the caller gives no answer. The column is shared
by lines 64 to 73."""

SCHEDULE_K_SPOUSE_MONTH_NOVEMBER_CHECKED = CountKind.declare(
    CATALOG, "schedule_k_spouse_month_november_checked", non_negative=True
)
"""November, spouse, checked, Schedule K Part B section 2 Month(s): the answer, refused above 1 so
that the month cannot be checked twice."""

SCHEDULE_K_SPOUSE_MONTH_NOVEMBER_MONTHS = AmountKind.declare(
    CATALOG, "schedule_k_spouse_month_november_months", non_negative=True
)
"""November, spouse, in months, Schedule K Part B section 2 Month(s): the checked answer as a figure
of months, 1 for a month checked and 0 for a month not checked, from the
`ca-qc/schedule_k_month_months` dataset. Boxes 74 and 75 add these figures."""

SCHEDULE_K_SPOUSE_MONTH_DECEMBER = CountKind.declare(
    CATALOG, "schedule_k_spouse_month_december", non_negative=True
)
"""December, spouse, Schedule K Part B section 2 Month(s) "check the month(s) for which the
situation(s) applied to your spouse (for at least one day). Do not check the same month more than
once": 1 when checked, 0 when not, read as 0 when the caller gives no answer. The column is shared
by lines 64 to 73."""

SCHEDULE_K_SPOUSE_MONTH_DECEMBER_CHECKED = CountKind.declare(
    CATALOG, "schedule_k_spouse_month_december_checked", non_negative=True
)
"""December, spouse, checked, Schedule K Part B section 2 Month(s): the answer, refused above 1 so
that the month cannot be checked twice."""

SCHEDULE_K_SPOUSE_MONTH_DECEMBER_MONTHS = AmountKind.declare(
    CATALOG, "schedule_k_spouse_month_december_months", non_negative=True
)
"""December, spouse, in months, Schedule K Part B section 2 Month(s): the checked answer as a figure
of months, 1 for a month checked and 0 for a month not checked, from the
`ca-qc/schedule_k_month_months` dataset. Boxes 74 and 75 add these figures."""

SCHEDULE_K_SPOUSE_MONTHS_JANUARY_TO_JUNE_BOX_74 = AmountKind.declare(
    CATALOG, "schedule_k_spouse_months_january_to_june_box_74", non_negative=True
)
"""Number of months checked from January to June, Schedule K box 74 (section 2, your spouse): the
spouse's month figures from January to June added, in months."""

SCHEDULE_K_SPOUSE_MONTHS_JULY_TO_DECEMBER_BOX_75 = AmountKind.declare(
    CATALOG, "schedule_k_spouse_months_july_to_december_box_75", non_negative=True
)
"""Number of months checked from July to December, Schedule K box 75 (section 2, your spouse): the
spouse's month figures from July to December added, in months."""

SCHEDULE_K_SPOUSE_MONTHS_CHECKED_BOXES_74_75 = AmountKind.declare(
    CATALOG, "schedule_k_spouse_months_checked_boxes_74_75", non_negative=True
)
"""Months checked in boxes 74 and 75, Schedule K section 2: boxes 74 and 75 added, in months
(`tp1_schedule_k_box_76_months_checked.yaml`)."""

SCHEDULE_K_SPOUSE_OTHER_SITUATIONS_WITHOUT_MONTHS_LINE_73 = CountKind.declare(
    CATALOG, "schedule_k_spouse_other_situations_without_months_line_73", non_negative=True
)
"""Line 73 checked with no month checked, Schedule K section 2: 1 when line 73 is checked and
boxes 74 and 75 are 0, 0 otherwise
(`ca-qc/schedule_k_spouse_other_situations_without_months_conditions`); only then does line 73
enter the 12 months. Not a line of the form."""

SCHEDULE_K_SPOUSE_OTHER_SITUATIONS_MONTHS_LINE_73 = AmountKind.declare(
    CATALOG, "schedule_k_spouse_other_situations_months_line_73", non_negative=True
)
"""Months entered for line 73, Schedule K section 2: the 12 months of the year when line 73 is
checked and no month is, 0 otherwise (guide TP-1.G-V (2025-12), "Other situations (lines 59 and 73
of Schedule K)": "Enter '12' on line 62 or 76 of Schedule K, as applicable")."""

SCHEDULE_K_SPOUSE_MONTHS_BEFORE_CHECK_BOX_76 = AmountKind.declare(
    CATALOG, "schedule_k_spouse_months_before_check_box_76", non_negative=True
)
"""Months before the check, Schedule K box 76: the greater of boxes 74 and 75 added and the 12
months a checked line 73 enters, in months, before the spouse's situations and months are found to
agree (`tp1_schedule_k_box_76_months_entered.yaml`); not a line of the form.

Not triggered as box 76 until the check passes: the figure is read by the check and by box 76
only."""

SCHEDULE_K_SPOUSE_MONTHS_AND_SITUATIONS_AGREE = CountKind.declare(
    CATALOG, "schedule_k_spouse_months_and_situations_agree", non_negative=True
)
"""Spouse's situations and months agree, Schedule K Part B, section 2 "check YES for each applicable
situation and check the month(s) for which the situation(s) applied to your spouse (for at least one
day)": 1 when there is no month and no yes answer on lines 64 to 73, or a month and at least one
yes, 0 otherwise (`ca-qc/schedule_k_spouse_months_and_situations_conditions`). One
ca/count_by_conditions (`tp1_schedule_k_spouse_months_and_situations_agree.yaml`); not a line of the
form."""

SCHEDULE_K_SPOUSE_MONTHS_AND_SITUATIONS_AGREE_CHECKED = CountKind.declare(
    CATALOG, "schedule_k_spouse_months_and_situations_agree_checked", non_negative=True
)
"""Spouse's situations and months agree, checked, Schedule K Part B, section 2: the count of whether
they agree, refused below 1 so that a situation with no month, or a month with no situation, is not
read (`tp1_schedule_k_spouse_months_and_situations_check.yaml`); box 76 counts its months by it."""

SCHEDULE_K_SPOUSE_MONTHS_TOTAL_BOX_76 = AmountKind.declare(
    CATALOG, "schedule_k_spouse_months_total_box_76", non_negative=True
)
"""Months checked, Add boxes 74 and 75, Schedule K box 76: boxes 74 and 75 added, in months."""

SCHEDULE_K_PAYS_SPOUSE_PREMIUM = CountKind.declare(
    CATALOG, "schedule_k_pays_spouse_premium", non_negative=True
)
"""Choice to pay the spouse's premium, Schedule K Part C "If you wish to pay your spouse's premium,
complete lines 91 through 97": 1 for yes, 0 for no, read as 0 when the caller gives no answer. The
choice is the filer's, so it is an input; line 97 counts only when it is 1 and the filer had a
spouse on December 31."""

SCHEDULE_K_PAYS_SPOUSE_PREMIUM_CHECKED = CountKind.declare(
    CATALOG, "schedule_k_pays_spouse_premium_checked", non_negative=True
)
"""Choice to pay the spouse's premium, checked, Schedule K Part C "If you wish to pay your spouse's
premium, complete lines 91 through 97": the choice, refused above 1 so that the situation cannot be
checked twice."""

PPIP_PREMIUMS_GIVEN = AmountKind.declare(CATALOG, "ppip_premiums_given", non_negative=True)
"""PPIP premiums paid as given, 5005-R line 91 "Line 91 and line 31205: Provincial parental
insurance plan (PPIP) premiums paid (box 55 of all T4 slips) (maximum $484.12)": the figure the
caller gives, from the T4 slips; blank when the caller does not give it, and line 91 is then
computed."""

PPIP_INSURABLE_EARNINGS_GIVEN = AmountKind.declare(
    CATALOG, "ppip_insurable_earnings_given", non_negative=True
)
"""PPIP insurable earnings as given, 5005-S10 line 13 "Enter the amount from box 56 of all of your
T4 slips where Quebec is the province of employment (if box 56 is blank, enter the amount from box
14 of the T4 slip) (include employment income that you did not get a T4 slip for)": the figure the
caller gives from box 56; blank when the caller does not give it, and the employment income is
then taken in its place."""

PPIP_INSURABLE_EARNINGS = AmountKind.declare(CATALOG, "ppip_insurable_earnings", non_negative=True)
"""PPIP insurable earnings, the figure the guide to line 31205 tests against $2,000: the box 56
figure the caller gave or, when it is blank, the employment income (the box 14 of 5005-S10
line 13)."""

PPIP_PREMIUM_MAXIMUM = AmountKind.declare(CATALOG, "ppip_premium_maximum", non_negative=True)
"""PPIP premiums maximum, 5005-R line 91 "(maximum $484.12)": the printed maximum, from the
`ca-qc/ppip_premium_maximum` dataset; the bound a given figure cannot pass."""

PPIP_PREMIUMS_GIVEN_CHECKED = AmountKind.declare(
    CATALOG, "ppip_premiums_given_checked", non_negative=True
)
"""PPIP premiums paid as given, 5005-R line 91, checked against the printed maximum: the given
figure (a blank passes on as blank) when it is at most `ca-qc/ppip_premium_maximum`; above it, it
is refused, not capped. Line 91 reads it."""

PPIP_PREMIUMS_BEFORE_EARNINGS_TEST = AmountKind.declare(
    CATALOG, "ppip_premiums_before_earnings_test", non_negative=True
)
"""PPIP premiums paid, 5005-R line 91, before the $2,000 test of the guide to line 31205: the given
figure or, when none is given, the premium computed from the employment income. Line 91 and line
31205 read it only through the earnings test (`ppip_premium_line_91.yaml`)."""

PPIP_PREMIUM_UNDER_THRESHOLD_COUNT = CountKind.declare(
    CATALOG, "ppip_premium_under_threshold_count", non_negative=True
)
"""Guide to line 31205: 1 when the PPIP insurable earnings are less than $2,000 (no premium is
claimed on line 31205), else 0."""

PPIP_PREMIUM_ZERO = AmountKind.declare(CATALOG, "ppip_premium_zero", non_negative=True)
"""Guide to line 31205: the nothing claimed when the PPIP insurable earnings are less than $2,000,
from the `ca-qc/ppip_premium_zero` dataset."""

PPIP_PREMIUM_EMPLOYMENT_INCOME = AmountKind.declare(
    CATALOG, "ppip_premium_employment_income", non_negative=True
)
"""The PPIP premium form's own copy of line 10100, read from the Quebec T1 employment income form's
export (core/record_total); the premium is computed from it."""

PPIP_PREMIUMS_PAID = AmountKind.declare(CATALOG, "ppip_premiums_paid", non_negative=True)
"""PPIP premiums paid, 5005-R line 91 "Line 91 and line 31205: Provincial parental insurance plan
(PPIP) premiums paid (box 55 of all T4 slips) (maximum $484.12)": the given figure
(`ca-qc/ppip_premiums_given`) or, when none is given, 0.494% of the employment income to the
$98,000 maximum insurable income (maximum $484.12); 0 when the PPIP insurable earnings are less than
$2,000, as the guide to line 31205 says. TP-1 line 97 (RL-1 box H) carries the premium itself."""

SOLIDARITY_FAMILY_INCOME = AmountKind.declare(
    CATALOG, "solidarity_family_income", non_negative=True
)
"""Solidarity tax credit, family income (TP-1 line 275, fiche 110201): the income the reduction is
figured on, consumed here by name."""

SOLIDARITY_INCOME_OVER_THRESHOLD = AmountKind.declare(
    CATALOG, "solidarity_income_over_threshold", non_negative=True
)
"""Solidarity tax credit, family income over the reduction threshold (fiche 110201, Table C.9):
family income less the printed threshold, not below 0."""

SOLIDARITY_REDUCTION_AT_RATE = AmountKind.declare(
    CATALOG, "solidarity_reduction_at_rate", non_negative=True
)
"""Solidarity tax credit, reduction at 6% (fiche 110201, Table C.9): 6% of the family income over
the reduction threshold, rounded half-up to the cent."""

SOLIDARITY_REDUCTION_AT_ONE_COMPONENT_RATE = AmountKind.declare(
    CATALOG, "solidarity_reduction_at_one_component_rate", non_negative=True
)
"""Solidarity tax credit, reduction at 3% (fiche 110201, Table C.9): 3% of the family income over
the reduction threshold, rounded half-up to the cent, for a person who receives only one of the
three components."""

SOLIDARITY_HOUSING_RECEIVED = CountKind.declare(
    CATALOG, "solidarity_housing_received", non_negative=True
)
"""Solidarity tax credit, housing component received (fiche 110201): 1 when the housing component
is received, 0 when it is not; consumed here by name."""

SOLIDARITY_REDUCTION = AmountKind.declare(CATALOG, "solidarity_reduction", non_negative=True)
"""Solidarity tax credit, reduction chosen (fiche 110201, Table C.9): the 3% reduction when the
housing component is not received (one component only), else the 6% reduction."""

SOLIDARITY_MAXIMUM_BEFORE_REDUCTION = AmountKind.declare(
    CATALOG, "solidarity_maximum_before_reduction", non_negative=True
)
"""Solidarity tax credit, maximum before reduction (fiche 110201, Table C.9): the components
received added together; consumed here by name."""

SOLIDARITY_MAXIMUM_LESS_REDUCTION = AmountKind.declare(
    CATALOG, "solidarity_maximum_less_reduction", non_negative=True
)
"""Solidarity tax credit, maximum less the reduction (fiche 110201, Table C.9): the maximum before
reduction less the chosen reduction, not below 0."""

SOLIDARITY_QST_COMPONENT_AMOUNT = AmountKind.declare(
    CATALOG, "solidarity_qst_component_amount", non_negative=True
)
"""Solidarity tax credit, QST component amount (fiche 110201, Table C.9): the base amount plus the
living-alone amount when it applies; consumed here by name."""

SOLIDARITY_QST_COMPONENT_LESS_REDUCTION = AmountKind.declare(
    CATALOG, "solidarity_qst_component_less_reduction", non_negative=True
)
"""Solidarity tax credit, QST component less the 3% reduction (fiche 110201, Table C.9): the floor
of the credit, the QST component amount less the 3% reduction on the same excess, not below 0."""

SOLIDARITY_CREDIT_AFTER_REDUCTION = AmountKind.declare(
    CATALOG, "solidarity_credit_after_reduction", non_negative=True
)
"""Solidarity tax credit after the reduction (fiche 110201, Table C.9): the greater of the maximum
less the reduction and the QST component less the 3% reduction, so the credit never falls below
the QST-only credit."""

SOLIDARITY_AGE_18_OR_OLDER = CountKind.declare(
    CATALOG, "solidarity_age_18_or_older", non_negative=True
)
"""The solidarity tax credit's age 18 test (Schedule D eligibility requirements): Quebec's
`ca-qc/age_18_or_older` flag taken by `core/first_record_count`, 1 or 0, blank when the year is
blank; not a line of the form."""

SOLIDARITY_CREDIT_BEFORE_AGE_TEST = AmountKind.declare(
    CATALOG, "solidarity_credit_before_age_test", non_negative=True
)
"""Solidarity tax credit after the reduction, before the age 18 test of Schedule D; the credit after
the reduction is this figure times the flag; not a line of the form."""

TP1_FOREST_PRODUCER_AVERAGING_LINE_276 = AmountKind.declare(
    CATALOG, "tp1_forest_producer_averaging_line_276", non_negative=True
)
"""The amount for income averaging for forest producers, included on TP-1 line 276, which Schedule F
line 10 adds to total income; blank when the caller has none, and line 10 reads it as 0."""

TP1_SCHEDULE_F_TOTAL_INCOME_LINE_199 = AmountKind.declare(
    CATALOG, "tp1_schedule_f_total_income_line_199"
)
"""Total income of TP-1 line 199, as Schedule F line 10 reads it from the TP-1 income form."""

TP1_SCHEDULE_F_INCOME_LINE_10 = AmountKind.declare(CATALOG, "tp1_schedule_f_income_line_10")
"""Schedule F line 10, "Total income (line 199 of your return) plus the amount for income averaging
for forest producers (included on line 276 of your return)": line 199 plus line 276, rounded
half-up to the cent."""

TP1_SCHEDULE_F_EMPLOYMENT_INCOME_LINE_12 = AmountKind.declare(
    CATALOG, "tp1_schedule_f_employment_income_line_12", non_negative=True
)
"""Schedule F line 12, "Employment income (line 101)": TP-1 line 101, read from the TP-1 income
form."""

TP1_SCHEDULE_F_EMPLOYMENT_INCOME_CORRECTION_LINE_14 = AmountKind.declare(
    CATALOG, "tp1_schedule_f_employment_income_correction_line_14"
)
"""Schedule F line 14, "Correction of employment income (line 105)", signed: a figure to subtract is
negative. A copy of TP-1 line 105, read from the TP-1 income form's export
(`tp1_schedule_f_line_14.yaml`), 0 when the caller gave none."""

TP1_SCHEDULE_F_EMPLOYMENT_INCOME_TOTAL_LINE_16 = AmountKind.declare(
    CATALOG, "tp1_schedule_f_employment_income_total_line_16"
)
"""Schedule F line 16, "Add lines 12 and 14, or subtract line 14 from line 12, as applicable":
line 12 plus the signed line 14, rounded half-up to the cent."""

TP1_SCHEDULE_F_INCOME_LINE_18 = AmountKind.declare(CATALOG, "tp1_schedule_f_income_line_18")
"""Schedule F line 18, "Subtract line 16 from line 10": no floor is printed, so it can be
negative."""

TP1_SCHEDULE_F_LINE_20 = AmountKind.declare(CATALOG, "tp1_schedule_f_line_20", non_negative=True)
"""Schedule F line 20, "Amounts allocated under a profit-sharing plan (line 107, point 3)": one
of the lines that line 34 adds, an optional input (the line comes from a TP-1 line the take-home
does not build), read as 0 when blank (`tp1_schedule_f_line_34_inputs.yaml`)."""

TP1_SCHEDULE_F_LINE_22 = AmountKind.declare(CATALOG, "tp1_schedule_f_line_22", non_negative=True)
"""Schedule F line 22, "Old Age Security pension (line 114)": one of the lines that line 34 adds, a
record total of the TP-1 income export of line 114 (`tp1_schedule_f_line_22.yaml`), read as 0 when
TP-1 line 114 is blank."""

TP1_SCHEDULE_F_LINE_23 = AmountKind.declare(CATALOG, "tp1_schedule_f_line_23", non_negative=True)
"""Schedule F line 23, "Dividends from taxable Canadian corporations, taxable amount (line
128)": one of the two lines that line 25 subtracts, a record total of the TP-1 income export of line
128 (`tp1_schedule_f_line_23.yaml`), read as 0 when TP-1 line 128 is blank."""

TP1_SCHEDULE_F_LINE_24 = AmountKind.declare(CATALOG, "tp1_schedule_f_line_24", non_negative=True)
"""Schedule F line 24, "Dividends from taxable Canadian corporations, actual amount (total of
lines 166 and 167)": one of the two lines that
line 25 subtracts, an optional input (the line comes from a TP-1 line the take-home does not build),
read as 0 when blank (`tp1_schedule_f_line_25_inputs.yaml`)."""

TP1_SCHEDULE_F_LINE_25 = AmountKind.declare(CATALOG, "tp1_schedule_f_line_25")
"""Schedule F line 25, "Subtract line 24 from line 23": the taxable amount of dividends less their
actual amount, rounded half-up to the cent. No floor is printed, so it is signed. Produced by one
core/subtract (`tp1_schedule_f_line_25.yaml`)."""

TP1_SCHEDULE_F_LINE_26 = AmountKind.declare(CATALOG, "tp1_schedule_f_line_26", non_negative=True)
"""Schedule F line 26, "Support payments received (taxable amount), other than a repayment (line
142)": one of the lines that line 34 adds, a record total of the TP-1 income export of line 142
(`tp1_schedule_f_line_26.yaml`), read as 0 when TP-1 line 142 is blank."""

TP1_SCHEDULE_F_LINE_28 = AmountKind.declare(CATALOG, "tp1_schedule_f_line_28", non_negative=True)
"""Schedule F line 28, "Social assistance payments and similar financial assistance (line 147)": one
of the lines that line 34 adds, a record total of the TP-1 income export of line 147
(`tp1_schedule_f_line_28.yaml`), read as 0 when TP-1 line 147 is blank."""

TP1_SCHEDULE_F_LINE_29 = AmountKind.declare(CATALOG, "tp1_schedule_f_line_29", non_negative=True)
"""Schedule F line 29, "Income replacement indemnities and net federal supplements (line 148)": one
of the lines that line 34 adds, a record total of the TP-1 income export of line 148
(`tp1_schedule_f_line_29.yaml`), read as 0 when TP-1 line 148 is blank."""

TP1_SCHEDULE_F_LINE_30 = AmountKind.declare(CATALOG, "tp1_schedule_f_line_30", non_negative=True)
"""Schedule F line 30, "Scholarships, bursaries or similar financial assistance (line 154, point
1)": one of the lines that line 34 adds, an optional input (the line comes from a TP-1 line the
take-home does not build), read as 0 when blank (`tp1_schedule_f_line_34_inputs.yaml`)."""

TP1_SCHEDULE_F_LINE_31 = AmountKind.declare(CATALOG, "tp1_schedule_f_line_31", non_negative=True)
"""Schedule F line 31, "Amount reported on line 122 as recovery of a deduction for contributions
to a spousal RRSP": one of the lines that line 34 adds, an optional input (the line comes from a
TP-1 line the take-home does not build), read as 0 when blank
(`tp1_schedule_f_line_34_inputs.yaml`)."""

TP1_SCHEDULE_F_LINE_33 = AmountKind.declare(CATALOG, "tp1_schedule_f_line_33", non_negative=True)
"""Schedule F line 33, "Income reported on line 154 (points 2, 5 and 12)": one of the lines that
line 34 adds, an optional input (the line comes from a TP-1 line the take-home does not build),
read as 0 when blank (`tp1_schedule_f_line_34_inputs.yaml`)."""

TP1_SCHEDULE_F_LINES_20_TO_33_TOTAL_LINE_34 = AmountKind.declare(
    CATALOG, "tp1_schedule_f_lines_20_to_33_total_line_34"
)
"""Schedule F line 34, "Add lines 20, 22 and 25 through 33": lines 20, 22, 25, 26, 28, 29, 30, 31
and 33 added, rounded half-up to the cent; blank lines read as 0. Signed, as line 25 is. Produced by
one core/sum (`tp1_schedule_f_line_34.yaml`)."""

TP1_SCHEDULE_F_INCOME_LINE_36 = AmountKind.declare(CATALOG, "tp1_schedule_f_income_line_36")
"""Schedule F line 36, "Income": line 18 less line 34; no floor is printed, so it can be
negative."""

TP1_SCHEDULE_F_LINE_41 = AmountKind.declare(CATALOG, "tp1_schedule_f_line_41", non_negative=True)
"""Schedule F line 41, "Amounts you repaid in 2025 because you received an overpayment (line
246)": one of the lines that line 68 adds, an optional input (the line comes from a TP-1 line,
slip or form the take-home does not build), read as 0 when blank
(`tp1_schedule_f_line_68_inputs.yaml`). It keeps its own input and does not copy TP-1 line 246:
the printed line excludes certain repayments that line 246 includes, so it can be smaller."""

TP1_SCHEDULE_F_LINE_42 = AmountKind.declare(CATALOG, "tp1_schedule_f_line_42", non_negative=True)
"""Schedule F line 42, "Deduction for a repayment of wage loss replacement benefits (line 207,
point 12)": one of the lines that line 68 adds, an optional input (the line comes from a TP-1
line, slip or form the take-home does not build), read as 0 when blank
(`tp1_schedule_f_line_68_inputs.yaml`)."""

TP1_SCHEDULE_F_LINE_43 = AmountKind.declare(CATALOG, "tp1_schedule_f_line_43", non_negative=True)
"""Schedule F line 43, "Amount from line 26 of Schedule R": one of the lines that line 68 adds,
an optional input (the line comes from a TP-1 line, slip or form the take-home does not build),
read as 0 when blank (`tp1_schedule_f_line_68_inputs.yaml`)."""

TP1_SCHEDULE_F_LINE_43_1 = AmountKind.declare(
    CATALOG, "tp1_schedule_f_line_43_1", non_negative=True
)
"""Schedule F line 43.1, "Total of lines 101, 103 and 115 of Schedule U or, if you completed
form LE-35-V, total of lines 112, 113 and 116 of that form": one of the lines that line 68 adds,
an optional input (the line comes from a TP-1 line, slip or form the take-home does not build),
read as 0 when blank (`tp1_schedule_f_line_68_inputs.yaml`)."""

TP1_SCHEDULE_F_LINE_44 = AmountKind.declare(CATALOG, "tp1_schedule_f_line_44", non_negative=True)
"""Schedule F line 44, "Employment Insurance benefits to be repaid in your federal income tax
return (line 250, point 3)": one of the lines that line 68 adds, an optional input (the line
comes from a TP-1 line, slip or form the take-home does not build), read as 0 when blank
(`tp1_schedule_f_line_68_inputs.yaml`)."""

TP1_SCHEDULE_F_LINE_45 = AmountKind.declare(CATALOG, "tp1_schedule_f_line_45", non_negative=True)
"""Schedule F line 45, "Deductions claimed on line 250 (points 4, 5, 6, 11, 13, 14 and 15)": one
of the lines that line 68 adds, an optional input (the line comes from a TP-1 line, slip or form
the take-home does not build), read as 0 when blank (`tp1_schedule_f_line_68_inputs.yaml`)."""

TP1_SCHEDULE_F_LINE_46 = AmountKind.declare(CATALOG, "tp1_schedule_f_line_46", non_negative=True)
"""Schedule F line 46, "Deduction for retirement income transferred to your spouse on December 31
(line 245)": one of the lines that line 68 adds, a record total of the TP-1 net income export of
line 245 (`tp1_schedule_f_line_46.yaml`), read as 0 when TP-1 line 245 is blank."""

TP1_SCHEDULE_F_LINE_54 = AmountKind.declare(CATALOG, "tp1_schedule_f_line_54", non_negative=True)
"""Schedule F line 54, "Support payments made (deductible amount) (line 225)": one of the lines that
line 68 adds, a record total of the TP-1 net income export of line 225
(`tp1_schedule_f_line_54.yaml`), read as 0 when TP-1 line 225 is blank."""

TP1_SCHEDULE_F_LINE_56 = AmountKind.declare(CATALOG, "tp1_schedule_f_line_56", non_negative=True)
"""Schedule F line 56, "Carrying charges and interest expenses (line 231)": one of the lines that
line 68 adds, a record total of the TP-1 net income export of line 231
(`tp1_schedule_f_line_56.yaml`), read as 0 when TP-1 line 231 is blank."""

TP1_SCHEDULE_F_LINE_58 = AmountKind.declare(CATALOG, "tp1_schedule_f_line_58", non_negative=True)
"""Schedule F line 58, "Business investment loss (line 234)": one of the lines that line 68 adds, a
record total of the TP-1 net income export of line 234 (`tp1_schedule_f_line_58.yaml`), read as 0
when TP-1 line 234 is blank."""

TP1_SCHEDULE_F_LINE_60 = AmountKind.declare(CATALOG, "tp1_schedule_f_line_60", non_negative=True)
"""Schedule F line 60, "Deduction claimed on line 293, unless it was for the amount on line 16,
20, 25 or 28 above": one of the lines that line 68 adds, an optional input (the line comes from
a TP-1 line, slip or form the take-home does not build), read as 0 when blank
(`tp1_schedule_f_line_68_inputs.yaml`)."""

TP1_SCHEDULE_F_LINE_62 = AmountKind.declare(CATALOG, "tp1_schedule_f_line_62", non_negative=True)
"""Schedule F line 62, "Deductions claimed on line 297, except those claimed for the amount on
line 12 or 26 above": one of the lines that line 68 adds, an optional input (the line comes from
a TP-1 line, slip or form the take-home does not build), read as 0 when blank
(`tp1_schedule_f_line_68_inputs.yaml`)."""

TP1_SCHEDULE_F_DEDUCTIONS_LINE_68 = AmountKind.declare(
    CATALOG, "tp1_schedule_f_deductions_line_68", non_negative=True
)
"""Schedule F line 68, "Add lines 41 through 62. Deductions": lines 41, 42, 43, 43.1, 44, 45, 46,
54, 56, 58, 60 and 62 added, rounded half-up to the cent; blank lines read as 0. Produced by one
core/sum (`tp1_schedule_f_line_68.yaml`)."""

TP1_SCHEDULE_F_INCOME_SUBJECT_LINE_70 = AmountKind.declare(
    CATALOG, "tp1_schedule_f_income_subject_line_70"
)
"""Schedule F line 70, "Income subject to the contribution": line 36 less line 68; no floor is
printed, so it can be negative. Part B tests it against $18,130."""

SCHEDULE_P_TP1_LINE_101 = AmountKind.declare(CATALOG, "schedule_p_tp1_line_101")
"""Schedule P (TP-1.D.P-V) line 10, first step: the amount from line 101 of the TP-1 return,
"Employment income, RL-1 slip, box A", read from the TP-1 income form as a record list and
totalled."""

SCHEDULE_P_LINE_105_IF_POSITIVE = AmountKind.declare(
    CATALOG, "schedule_p_line_105_if_positive", non_negative=True
)
"""Schedule P line 10, second step: the amount of TP-1 line 105 if it is positive, else 0, rounded
half-up to the cent."""

SCHEDULE_P_LINE_101_PLUS_105 = AmountKind.declare(CATALOG, "schedule_p_line_101_plus_105")
"""Schedule P line 10, third step: the amount of TP-1 line 101 plus the amount of line 105 if it is
positive, rounded half-up to the cent."""

SCHEDULE_P_LINE_10 = AmountKind.declare(CATALOG, "schedule_p_line_10")
"""Schedule P (TP-1.D.P-V) Part A line 10, "Amount from line 101 of your return, plus the amount
from line 105 if it is positive, minus the amount from box 211 of your RL-1 slip, if applicable",
rounded half-up to the cent."""

SCHEDULE_P_TP1_LINE_105 = AmountKind.declare(CATALOG, "schedule_p_tp1_line_105")
"""Schedule P line 10, first read of TP-1 line 105: the TP-1 income form's export, a record list of
one, totalled; a blank is read as 0. Signed."""

SCHEDULE_P_RL1_SLIP_BOX_211 = AmountKind.declare(CATALOG, "schedule_p_rl1_slip_box_211")
"""Schedule P line 10, read of RL-1 box 211: the TP-1 income form's export, a record list of one,
totalled; a blank is read as 0."""

SCHEDULE_P_TP1_LINE_107 = AmountKind.declare(CATALOG, "schedule_p_tp1_line_107")
"""Schedule P line 12, a copy of TP-1 line 107: the optional input the TP-1 income form takes and
exports, read as a record list and totalled; a blank is read as 0."""

SCHEDULE_P_RESEARCH_GRANTS_LINE_13 = AmountKind.declare(
    CATALOG, "schedule_p_research_grants_line_13"
)
"""Schedule P line 13, "Net amount of research grants (see line 154, point 3(j), in the guide)": the
figure Work Chart 201 line 3 takes and exports, read as a record list and totalled; a blank is read
as 0."""

SCHEDULE_P_SCHEDULE_L_INCOME_LINE_14 = AmountKind.declare(
    CATALOG, "schedule_p_schedule_l_income_line_14", non_negative=True
)
"""Schedule P line 14, "Total of lines 22 through 26.1 of Schedule L. Do not include losses.", as
the caller gives it; blank when the caller has none, and line 18 reads it as 0."""

SCHEDULE_P_WEPP_PAYMENTS_LINE_15 = AmountKind.declare(CATALOG, "schedule_p_wepp_payments_line_15")
"""Schedule P line 15, "Wage Earner Protection Program (WEPP) payments (line 154, point 12)": the
figure Work Chart 201 line 4 takes and exports, read as a record list and totalled; a blank is read
as 0."""

SCHEDULE_P_LINE_18 = AmountKind.declare(CATALOG, "schedule_p_line_18")
"""Schedule P Part A line 18, "Add lines 10 through 15", column "You", rounded half-up to the
cent."""

SCHEDULE_P_DEDUCTIBLE_INCOME_LINE_22 = AmountKind.declare(
    CATALOG, "schedule_p_deductible_income_line_22", non_negative=True
)
"""Schedule P line 22, "Amount included in one of the above sources of income and entitling you to
a deduction on line 293 of your return", as the caller gives it; blank when the caller has none, and
line 29 reads it as 0."""

SCHEDULE_P_WORK_INCOME_LINE_29 = AmountKind.declare(CATALOG, "schedule_p_work_income_line_29")
"""Schedule P Part A line 29, "Subtract line 22 from line 18", "Work income", column "You", rounded
half-up to the cent. The form prints no floor."""

SCHEDULE_P_WORK_PREMIUM_INCOME_CEILING_LINE_66 = AmountKind.declare(
    CATALOG, "schedule_p_work_premium_income_ceiling_line_66", non_negative=True
)
"""Schedule P Part E, section 2, column 1 "Work premium", line 66: the printed 12,620, claimed
whole."""

SCHEDULE_P_WORK_PREMIUM_INCOME_LINE_68 = AmountKind.declare(
    CATALOG, "schedule_p_work_premium_income_line_68"
)
"""Schedule P Part E, section 2, column 1, line 68, "Amount from line 64 or line 66, whichever is
less": the work income of line 29 up to 12,620."""

SCHEDULE_P_WORK_PREMIUM_EXEMPT_AMOUNT_LINE_70 = AmountKind.declare(
    CATALOG, "schedule_p_work_premium_exempt_amount_line_70", non_negative=True
)
"""Schedule P Part E, section 2, column 1, line 70: the printed 2,400, claimed whole."""

SCHEDULE_P_WORK_PREMIUM_INCOME_OVER_EXEMPT_LINE_72 = AmountKind.declare(
    CATALOG, "schedule_p_work_premium_income_over_exempt_line_72", non_negative=True
)
"""Schedule P Part E, section 2, column 1, line 72, "Subtract line 70 from line 68. If the result
is negative, enter 0", rounded half-up to the cent."""

SCHEDULE_P_WORK_PREMIUM_BEFORE_REDUCTION_LINE_76 = AmountKind.declare(
    CATALOG, "schedule_p_work_premium_before_reduction_line_76", non_negative=True
)
"""Schedule P Part E, section 2, column 1, line 76, "Multiply line 72 by line 74 or line 75 (as
applicable)": the work premium before the family-income reduction, rounded half-up to the cent."""

SCHEDULE_P_WORK_PREMIUM_REDUCTION_THRESHOLD_LINE_80 = AmountKind.declare(
    CATALOG, "schedule_p_work_premium_reduction_threshold_line_80", non_negative=True
)
"""Schedule P Part E, section 2, column 1 "Work premium", line 80: the printed 12,620, claimed
whole."""

SCHEDULE_P_FAMILY_INCOME_OVER_THRESHOLD_LINE_82 = AmountKind.declare(
    CATALOG, "schedule_p_family_income_over_threshold_line_82", non_negative=True
)
"""Schedule P Part E, section 2, column 1, line 82, "Subtract line 80 from line 78. If the result is
negative, enter 0", rounded half-up to the cent."""

SCHEDULE_P_WORK_PREMIUM_REDUCTION_LINE_83 = AmountKind.declare(
    CATALOG, "schedule_p_work_premium_reduction_line_83", non_negative=True
)
"""Schedule P Part E, section 2, column 1, line 83, "Multiply line 82 by 10%": the reduction of the
work premium by family income, rounded half-up to the cent."""

SCHEDULE_P_WORK_PREMIUM_LINE_87 = AmountKind.declare(
    CATALOG, "schedule_p_work_premium_line_87", non_negative=True
)
"""Schedule P Part E, section 2, column 1, line 84, "Subtract line 83 from line 76. If the result is
negative, enter 0", the work premium after the reduction, rounded half-up to the cent. Line 87
("Amount from line 84 in column 1 or column 2, whichever is greater") carries it to Part F: column 2
is left out, so line 87 is this figure."""

SCHEDULE_P_NET_INCOME_LINE_52 = AmountKind.declare(
    CATALOG, "schedule_p_net_income_line_52", non_negative=True
)
"""Schedule P Part C line 52, "Amount from line 275 of your return": the net income of TP-1 line
275, read from the TP-1 net income form as a record list and totalled."""

SCHEDULE_P_WORK_PREMIUM_SUPPLEMENT_AMOUNT_LINE_56 = AmountKind.declare(
    CATALOG, "schedule_p_work_premium_supplement_amount_line_56", non_negative=True
)
"""Schedule P Part D, line 56: the printed 200.00, the amount for each month of the supplement to
the work premium, claimed whole."""

SCHEDULE_P_RL5_MONTHS_LINE_57 = CountKind.declare(
    CATALOG, "schedule_p_rl5_months_line_57", non_negative=True
)
"""Schedule P Part D line 57, "Total number of months in box V of your RL-5 slip", as the caller
gives it; blank when the caller has none, and line 59 reads it as 0."""

SCHEDULE_P_SUPPLEMENT_MONTHS_LINE_58 = CountKind.declare(
    CATALOG, "schedule_p_supplement_months_line_58", non_negative=True
)
"""Schedule P Part D line 58, "Number of months in 2025 for which you meet the requirements for
claiming the supplement to the work premium (see the guide)", as the caller gives it; blank when the
caller has none, and line 59 reads it as 0."""

SCHEDULE_P_LESSER_MONTHS_LINE_59 = CountKind.declare(
    CATALOG, "schedule_p_lesser_months_line_59", non_negative=True
)
"""Schedule P Part D line 59, "Number from line 57 or line 58, whichever is less": the lesser of the
months of line 57 and of line 58, each blank read as 0."""

SCHEDULE_P_SUPPLEMENT_LINE_60 = AmountKind.declare(
    CATALOG, "schedule_p_supplement_line_60", non_negative=True
)
"""Schedule P Part D line 60, "Multiply line 56 by line 59": the supplement to the work premium, the
amount for each month times the months, rounded half-up to the cent. Carried to line 88 on
page 2."""

SCHEDULE_P_TAX_CREDITS_LINE_90 = AmountKind.declare(
    CATALOG, "schedule_p_tax_credits_line_90", non_negative=True
)
"""Schedule P Part F line 90, "Add lines 88 and 89" (the supplement of line 60 and the work premium
of line 87), "Tax credits respecting the work premium", rounded half-up to the cent. Carried to
line 456 of the TP-1."""

SCHEDULE_P_AGE_18_OR_OLDER = CountKind.declare(
    CATALOG, "schedule_p_age_18_or_older", non_negative=True
)
"""The work premium's age 18 test: Quebec's `ca-qc/age_18_or_older` flag taken by
`core/first_record_count`, 1 or 0, blank when the year is blank; not a line of the form."""

SCHEDULE_P_TAX_CREDITS_BEFORE_AGE_TEST = AmountKind.declare(
    CATALOG, "schedule_p_tax_credits_before_age_test", non_negative=True
)
"""Schedule P line 90 as the form adds it (lines 88 and 89), before the age 18 test of guide
TP-1.G-V line 456 "Basic requirements"; line 90 is this figure times the flag; not a line of the
form."""

T1_LINE_48 = AmountKind.declare(CATALOG, "t1_line_48", non_negative=True)
"""Deduction for CPP or QPP enhanced contributions on employment income, 5005-R line 48 and line
22215 "Deduction for CPP or QPP enhanced contributions on employment income (complete Schedule 8 or
Form RC381, whichever applies) (maximum $1,074.00)": the figure Schedule 8 line 28 exports
(`ca-qc/schedule_8.schedule_8_cpp_enhanced_contributions_on_return`, a record list of one amount),
totalled by one core/record_total (`t1_taxable_income_line_22215.yaml`)."""

T1_LINE_54 = AmountKind.declare(CATALOG, "t1_line_54", non_negative=True)
"""Deductions from total income, 5005-R line 54 and line 23300 "Add lines 35 to 53.": line 48 alone,
the only deduction a salary-only filer has (lines 35 to 47 and 49 to 53 are blank and not built).
Produced by one core/sum (`t1_taxable_income_line_23300.yaml`)."""

T1_LINE_55 = AmountKind.declare(CATALOG, "t1_line_55")
"""Net income before adjustments, 5005-R line 55 and line 23400 "Line 34 minus line 54 (if negative,
show in brackets) Net income before adjustments =": total income (line 33, copied to line 34) less
line 54, not floored, so a deduction above income is shown in brackets as the form prints it.
Produced by one core/subtract (`t1_taxable_income_line_23400.yaml`)."""

NET_INCOME = AmountKind.declare(CATALOG, "net_income", non_negative=True)
"""Net income, 5005-R line 57 and line 23600 "Line 55 minus line 56 (if negative, enter "0") ...
Net income =": net income before adjustments (line 55) less the social benefits repayment (line
56), not below zero. Produced by one core/subtract_not_below_zero
(`t1_taxable_income_line_23600.yaml`); Step 4 starts from it."""

NET_INCOME_SIGNED = AmountKind.declare(CATALOG, "net_income_signed")
"""Net income before its floor, 5005-R line 57 and line 23600 "Line 55 minus line 56 (if negative,
enter "0")" as the shared Schedule 6 line 7 reads it: "Net income from line 23600 of the return (or
the amount you would have entered if the instructions on line 23600 said "if negative, show in
brackets")". Net income before adjustments (line 55) less the social benefits repayment (line 56),
signed. Produced by one core/subtract (`t1_taxable_income_line_23600_signed.yaml`) and supplied to
the neutral name `ca/t1_taxable_income.net_income_signed` by the form declaration."""

TP1_DEDUCTION_FOR_WORKERS_LINE_201 = AmountKind.declare(
    CATALOG, "tp1_deduction_for_workers_line_201"
)
"""TP-1 line 201 "Deduction for workers": the result of Work Chart 201 line 9, carried to the line
("Carry the result to line 201 of your return"). Signed, as the chart's line 9 is."""

TP1_QPP_DEDUCTION_LINE_248 = AmountKind.declare(CATALOG, "tp1_qpp_deduction_line_248")
"""TP-1 line 248 "Deduction for QPP and CPP contributions and QPIP premiums": Schedule U line 23,
the deduction for QPP contributions on employment income, carried to the line ("Carry the result to
line 248 of your return"). Signed, as Schedule U line 23 is."""

TP1_LINE_205 = AmountKind.declare(CATALOG, "tp1_line_205")
"""TP-1 line 205, one of the lines that line 254 adds ("Add lines 201 through 207, 214 through 231,
and 234 through 252"): an optional input, read as 0 when blank
(`tp1_net_income_line_254_inputs.yaml`)."""

TP1_LINE_207 = AmountKind.declare(CATALOG, "tp1_line_207")
"""TP-1 line 207, one of the lines that line 254 adds ("Add lines 201 through 207, 214 through 231,
and 234 through 252"): an optional input, read as 0 when blank
(`tp1_net_income_line_254_inputs.yaml`)."""

TP1_LINE_214 = AmountKind.declare(CATALOG, "tp1_line_214")
"""TP-1 line 214, RRSP or PRPP/VRSP deduction, one of the lines that line 254 adds ("Add lines 201
through 207, 214 through 231, and 234 through 252"): Schedule 7 line 20 (line 20800 of the federal
return) less the transfers (Schedule 7 line 15), which the form has the filer enter on line 250
instead (`tp1_net_income_line_214.yaml`)."""

TP1_NET_INCOME_RRSP_DEDUCTION_LINE_20800 = AmountKind.declare(
    CATALOG, "tp1_net_income_rrsp_deduction_line_20800"
)
"""Schedule 7 line 20 (line 20800 of the federal return), as TP-1 line 214 reads it."""

TP1_NET_INCOME_RRSP_TRANSFERS_LINE_15 = AmountKind.declare(
    CATALOG, "tp1_net_income_rrsp_transfers_line_15"
)
"""Schedule 7 line 15, the transfers, as TP-1 line 214 takes them off line 20800."""

TP1_NET_INCOME_TRANSFERS_IN_LINE_20800 = AmountKind.declare(
    CATALOG, "tp1_net_income_transfers_in_line_20800"
)
"""The transfers that line 20800 includes, as TP-1 line 214 takes them off: the lesser of Schedule 7
line 15 and line 20."""

TP1_LINE_215 = AmountKind.declare(CATALOG, "tp1_line_215")
"""TP-1 line 215, FHSA deduction, one of the lines that line 254 adds ("Add lines 201 through 207,
214 through 231, and 234 through 252"): Schedule 15 line 57, which is line 20805 of the federal
return (`tp1_net_income_line_215.yaml`)."""

TP1_LINE_225 = AmountKind.declare(CATALOG, "tp1_line_225", non_negative=True)
"""TP-1 line 225, one of the lines that line 254 adds ("Add lines 201 through 207, 214 through 231,
and 234 through 252"): an optional non-negative input, exported and read as 0 when blank
(`tp1_net_income_line_254_inputs.yaml`); Schedule F line 54 reads it."""

TP1_LINE_228 = AmountKind.declare(CATALOG, "tp1_line_228")
"""TP-1 line 228, one of the lines that line 254 adds ("Add lines 201 through 207, 214 through 231,
and 234 through 252"): an optional input, read as 0 when blank
(`tp1_net_income_line_254_inputs.yaml`)."""

TP1_LINE_231 = AmountKind.declare(CATALOG, "tp1_line_231", non_negative=True)
"""TP-1 line 231, one of the lines that line 254 adds ("Add lines 201 through 207, 214 through 231,
and 234 through 252"): an optional non-negative input, exported and read as 0 when blank
(`tp1_net_income_line_254_inputs.yaml`); Schedule F line 56 reads it."""

TP1_LINE_234 = AmountKind.declare(CATALOG, "tp1_line_234", non_negative=True)
"""TP-1 line 234, one of the lines that line 254 adds ("Add lines 201 through 207, 214 through 231,
and 234 through 252"): an optional non-negative input, exported and read as 0 when blank
(`tp1_net_income_line_254_inputs.yaml`); Schedule F line 58 reads it."""

TP1_LINE_236 = AmountKind.declare(CATALOG, "tp1_line_236")
"""TP-1 line 236, one of the lines that line 254 adds ("Add lines 201 through 207, 214 through 231,
and 234 through 252"): an optional input, read as 0 when blank
(`tp1_net_income_line_254_inputs.yaml`)."""

TP1_LINE_241 = AmountKind.declare(CATALOG, "tp1_line_241")
"""TP-1 line 241, one of the lines that line 254 adds ("Add lines 201 through 207, 214 through 231,
and 234 through 252"): an optional input, read as 0 when blank
(`tp1_net_income_line_254_inputs.yaml`)."""

TP1_LINE_245 = AmountKind.declare(CATALOG, "tp1_line_245", non_negative=True)
"""TP-1 line 245, one of the lines that line 254 adds ("Add lines 201 through 207, 214 through 231,
and 234 through 252"): an optional non-negative input, exported and read as 0 when blank
(`tp1_net_income_line_254_inputs.yaml`); Schedule F line 46 reads it."""

TP1_LINE_246 = AmountKind.declare(CATALOG, "tp1_line_246")
"""TP-1 line 246, one of the lines that line 254 adds ("Add lines 201 through 207, 214 through 231,
and 234 through 252"): an optional input, read as 0 when blank
(`tp1_net_income_line_254_inputs.yaml`)."""

TP1_LINE_250 = AmountKind.declare(CATALOG, "tp1_line_250")
"""TP-1 line 250, one of the lines that line 254 adds ("Add lines 201 through 207, 214 through 231,
and 234 through 252"): an optional input, read as 0 when blank
(`tp1_net_income_line_254_inputs.yaml`)."""

TP1_OTHER_DEDUCTIONS_LINE_250 = AmountKind.declare(CATALOG, "tp1_other_deductions_line_250")
"""Other deductions, TP-1 line 250: the filer's optional line 250 amount plus the RRSP transfers
line 214 leaves out of line 20800 (`tp1_net_income_line_250.yaml`), rounded half-up to the cent."""

TP1_LINE_252 = AmountKind.declare(CATALOG, "tp1_line_252")
"""TP-1 line 252, one of the lines that line 254 adds ("Add lines 201 through 207, 214 through 231,
and 234 through 252"): an optional input, read as 0 when blank
(`tp1_net_income_line_254_inputs.yaml`)."""

TP1_TOTAL_DEDUCTIONS_LINE_254 = AmountKind.declare(CATALOG, "tp1_total_deductions_line_254")
"""Total deductions, TP-1 line 254 "Add lines 201 through 207, 214 through 231, and 234 through
252": the printed sum of line 201, line 248 and the optional lines, rounded half-up to the cent.
Signed, as lines 201 and 248 are."""

TP1_NET_INCOME_TOTAL_INCOME_LINE_199 = AmountKind.declare(
    CATALOG, "tp1_net_income_total_income_line_199"
)
"""Total income of TP-1 line 199, as the net income lines read it ("Amount from line 199") from the
TP-1 income form."""

TP1_INCOME_LESS_DEDUCTIONS_LINE_256 = AmountKind.declare(
    CATALOG, "tp1_income_less_deductions_line_256"
)
"""TP-1 line 256 "Subtract line 254 from line 199": total income less total deductions, rounded
half-up to the cent. The form prints no floor, so the figure can be negative."""

TP1_INVESTMENT_EXPENSES_ADJUSTMENT_LINE_260 = AmountKind.declare(
    CATALOG, "tp1_investment_expenses_adjustment_line_260", non_negative=True
)
"""TP-1 line 260 "Adjustment of investment expenses. Complete Schedule N": an input a salary-only
caller does not give; line 275 reads it as 0 when it is left out."""

TP1_NET_INCOME_LINE_275 = AmountKind.declare(CATALOG, "tp1_net_income_line_275", non_negative=True)
"""Net income, TP-1 line 275 "Add lines 256 and 260. If the result is negative, enter 0": line 256
plus line 260, not below zero, rounded half-up to the cent."""

TP1_ADJUSTMENT_OF_DEDUCTIONS_LINE_276 = AmountKind.declare(
    CATALOG, "tp1_adjustment_of_deductions_line_276", non_negative=True
)
"""TP-1 line 276 "Adjustment of deductions. Specify": an input a salary-only caller does not give;
line 279 reads it as 0 when it is left out."""

TP1_BENEFIT_AND_DISABILITY_SAVINGS_INCOME_LINE_278 = AmountKind.declare(
    CATALOG, "tp1_benefit_and_disability_savings_income_line_278", non_negative=True
)
"""TP-1 line 278 "Universal Child Care Benefit and income from a registered disability savings
plan": an input a salary-only caller does not give; line 279 reads it as 0 when it is left out."""

TP1_LINE_279 = AmountKind.declare(CATALOG, "tp1_line_279", non_negative=True)
"""TP-1 line 279 "Add lines 275 through 278": net income plus lines 276 and 278, rounded half-up to
the cent."""

TP1_LINE_287 = AmountKind.declare(CATALOG, "tp1_line_287")
"""TP-1 line 287, one of the lines that line 298 adds ("Add lines 287 through 297"): an optional
input, read as 0 when blank (`tp1_net_income_line_298_inputs.yaml`)."""

TP1_LINE_289 = AmountKind.declare(CATALOG, "tp1_line_289")
"""TP-1 line 289, one of the lines that line 298 adds ("Add lines 287 through 297"): an optional
input, read as 0 when blank (`tp1_net_income_line_298_inputs.yaml`)."""

TP1_LINE_290 = AmountKind.declare(CATALOG, "tp1_line_290")
"""TP-1 line 290, one of the lines that line 298 adds ("Add lines 287 through 297"): an optional
input, read as 0 when blank (`tp1_net_income_line_298_inputs.yaml`)."""

TP1_LINE_291 = AmountKind.declare(CATALOG, "tp1_line_291")
"""TP-1 line 291, one of the lines that line 298 adds ("Add lines 287 through 297"): an optional
input, read as 0 when blank (`tp1_net_income_line_298_inputs.yaml`)."""

TP1_LINE_292 = AmountKind.declare(CATALOG, "tp1_line_292")
"""TP-1 line 292, one of the lines that line 298 adds ("Add lines 287 through 297"): an optional
input, read as 0 when blank (`tp1_net_income_line_298_inputs.yaml`)."""

TP1_LINE_293 = AmountKind.declare(CATALOG, "tp1_line_293")
"""TP-1 line 293, one of the lines that line 298 adds ("Add lines 287 through 297"): an optional
input, read as 0 when blank (`tp1_net_income_line_298_inputs.yaml`)."""

TP1_LINE_295 = AmountKind.declare(CATALOG, "tp1_line_295")
"""TP-1 line 295, one of the lines that line 298 adds ("Add lines 287 through 297"): an optional
input, read as 0 when blank (`tp1_net_income_line_298_inputs.yaml`)."""

TP1_LINE_297 = AmountKind.declare(CATALOG, "tp1_line_297")
"""TP-1 line 297, one of the lines that line 298 adds ("Add lines 287 through 297"): an optional
input, read as 0 when blank (`tp1_net_income_line_298_inputs.yaml`)."""

TP1_TOTAL_DEDUCTIONS_LINE_298 = AmountKind.declare(CATALOG, "tp1_total_deductions_line_298")
"""TP-1 line 298 "Add lines 287 through 297. Total deductions": the printed sum of lines 287 to 297,
rounded half-up to the cent. Signed: the form prints no floor on the lines or the sum."""

TP1_TAXABLE_INCOME_LINE_299 = AmountKind.declare(
    CATALOG, "tp1_taxable_income_line_299", non_negative=True
)
"""Taxable income, TP-1 line 299 "Subtract line 298 from line 279. If the result is negative, enter
0": line 279 less line 298, not below zero, rounded half-up to the cent."""

BASIC_PERSONAL_AMOUNT_NET_INCOME_LINE_3 = AmountKind.declare(
    CATALOG, "basic_personal_amount_net_income_line_3", non_negative=True
)
"""Federal Worksheet 5000-D1, line 30000 line 3 "Amount from line 23600 of your return": the
floored net income, read from the T1 taxable income export (`ca-qc/net_income`, 5005-R line 57 and
line 23600) into the taper of the basic personal amount. Produced by one core/record_total
(`t1_tax_and_credits_line_30000_line_3.yaml`)."""

BASIC_PERSONAL_AMOUNT = AmountKind.declare(CATALOG, "basic_personal_amount", non_negative=True)
"""Basic personal amount, 5005-R line 78 and line 30000 "If the amount on line 23600 is $177,882 or
less, enter $16,129. If the amount on line 23600 is $253,414 or more, enter $14,538. Otherwise, use
the Federal Worksheet to calculate the amount to enter. (maximum $16,129)": Federal Worksheet
5000-D1 lines 1 to 11, one ca/tapered_amount step over the dataset `ca/basic_personal_amount`
(`t1_tax_and_credits_line_30000.yaml`, in the form `ca-qc/t1_basic_personal_amount`); Schedule 5
line 1 and the T1's line 78 read it."""

BASIC_PERSONAL_AMOUNT_LINE_78 = AmountKind.declare(
    CATALOG, "basic_personal_amount_line_78", non_negative=True
)
"""Basic personal amount, 5005-R line 78 and line 30000, as the T1 form totals it from the form that
works it out (`t1_tax_and_credits_line_78.yaml`); line 85 adds it."""

AGE_65_OR_OLDER_LINE_79 = CountKind.declare(CATALOG, "age_65_or_older_line_79", non_negative=True)
"""Aged 65 or older as 5005-R line 79 reads it: the T1 identification form's export of
`ca/age_65_or_older` (`core/first_record_count`)."""

AGE_AMOUNT_LINE_79 = AmountKind.declare(CATALOG, "age_amount_line_79", non_negative=True)
"""Age amount, 5005-R line 79 and line 30100 "Age amount (if you were born in 1960 or earlier)
(use Federal Worksheet) (maximum $9,028)": the federal worksheet's line 7 when born in 1960 or
earlier (1961 for 2026), 0.00 otherwise, checked against the printed maximum
(`t1_tax_and_credits_line_79.yaml`); the credit sum of line 85 adds it."""

SPOUSE_AMOUNT_LINE_80 = AmountKind.declare(CATALOG, "spouse_amount_line_80", non_negative=True)
"""Spouse or common-law partner amount, 5005-R line 80 and line 30300 "Spouse or common-law partner
amount (complete Schedule 5)": a copy of Schedule 5 line 5 (`ca/schedule_5.spouse_amount_claimed`)
read as 0 where it is blank, which line 85 adds (`t1_tax_and_credits_line_30300.yaml`)."""

ELIGIBLE_DEPENDANT_AMOUNT_LINE_81 = AmountKind.declare(
    CATALOG, "eligible_dependant_amount_line_81", non_negative=True
)
"""Amount for an eligible dependant, 5005-R line 81 and line 30400 "Amount for an eligible dependant
(complete Schedule 5)": a copy of Schedule 5's line 30400 amount allowed
(`ca/schedule_5.eligible_dependant_amount_allowed`) read as 0 where it is blank, which line 85 adds
(`t1_tax_and_credits_line_30400.yaml`)."""

CAREGIVER_AMOUNT_SPOUSE_LINE_82 = AmountKind.declare(
    CATALOG, "caregiver_amount_spouse_line_82", non_negative=True
)
"""Canada caregiver amount for spouse or common-law partner, or eligible dependant age 18 or older,
5005-R line 82 and line 30425: an optional input a salary-only caller does not give; the credit
sum that adds it reads a blank as 0 (`t1_tax_and_credits_line_30425_inputs.yaml`)."""

CAREGIVER_AMOUNT_INFIRM_DEPENDANTS_LINE_83 = AmountKind.declare(
    CATALOG, "caregiver_amount_infirm_dependants_line_83", non_negative=True
)
"""Canada caregiver amount for other infirm dependants age 18 or older, 5005-R line 83 and line
30450: an optional input a salary-only caller does not give; the credit sum that adds it reads a
blank as 0 (`t1_tax_and_credits_line_30450_inputs.yaml`)."""

CAREGIVER_AMOUNT_INFIRM_CHILDREN_LINE_84 = AmountKind.declare(
    CATALOG, "caregiver_amount_infirm_children_line_84", non_negative=True
)
"""Canada caregiver amount for infirm children under 18 years of age, 5005-R line 84 and line
30500: an optional input a salary-only caller does not give; the credit sum that adds it reads a
blank as 0 (`t1_tax_and_credits_line_30500_inputs.yaml`)."""

QPP_BASE_SELF_EMPLOYMENT_LINE_88 = AmountKind.declare(
    CATALOG, "qpp_base_self_employment_line_88", non_negative=True
)
"""Base CPP or QPP contributions on self-employment income and other earnings, 5005-R line 88 and
line 31000: an optional input a salary-only caller does not give; the credit sum that adds it
reads a blank as 0 (`t1_tax_and_credits_line_31000_inputs.yaml`)."""

EI_PREMIUMS_SELF_EMPLOYMENT_LINE_90 = AmountKind.declare(
    CATALOG, "ei_premiums_self_employment_line_90", non_negative=True
)
"""Employment insurance premiums on self-employment and other eligible earnings, 5005-R line 90 and
line 31217: an optional input a salary-only caller does not give; the credit sum that adds it
reads a blank as 0 (`t1_tax_and_credits_line_31217_inputs.yaml`)."""

PPIP_PREMIUMS_PAYABLE_LINE_92 = AmountKind.declare(
    CATALOG, "ppip_premiums_payable_line_92", non_negative=True
)
"""PPIP premiums payable on employment income, 5005-R line 92 and line 31210: an optional input a
salary-only caller does not give; the credit sum that adds it reads a blank as 0
(`t1_tax_and_credits_line_31210_inputs.yaml`)."""

PPIP_PREMIUMS_PAYABLE_SELF_EMPLOYMENT_LINE_93 = AmountKind.declare(
    CATALOG, "ppip_premiums_payable_self_employment_line_93", non_negative=True
)
"""PPIP premiums payable on self-employment income, 5005-R line 93 and line 31215: an optional
input a salary-only caller does not give; the credit sum that adds it reads a blank as 0
(`t1_tax_and_credits_line_31215_inputs.yaml`)."""

VOLUNTEER_FIREFIGHTERS_AMOUNT_LINE_94 = AmountKind.declare(
    CATALOG, "volunteer_firefighters_amount_line_94", non_negative=True
)
"""Volunteer firefighters' amount (VFA), 5005-R line 94 and line 31220: an optional input a salary-
only caller does not give; the credit sum that adds it reads a blank as 0
(`t1_tax_and_credits_line_31220_inputs.yaml`)."""

SEARCH_AND_RESCUE_AMOUNT_LINE_95 = AmountKind.declare(
    CATALOG, "search_and_rescue_amount_line_95", non_negative=True
)
"""Search and rescue volunteers' amount (SRVA), 5005-R line 95 and line 31240: an optional input a
salary-only caller does not give; the credit sum that adds it reads a blank as 0
(`t1_tax_and_credits_line_31240_inputs.yaml`)."""

HOME_BUYERS_AMOUNT_LINE_97 = AmountKind.declare(
    CATALOG, "home_buyers_amount_line_97", non_negative=True
)
"""Home buyers' amount, 5005-R line 97 and line 31270: an optional input a salary-only caller does
not give; the credit sum that adds it reads a blank as 0
(`t1_tax_and_credits_line_31270_inputs.yaml`)."""

HOME_ACCESSIBILITY_EXPENSES_LINE_98 = AmountKind.declare(
    CATALOG, "home_accessibility_expenses_line_98", non_negative=True
)
"""Home accessibility expenses, 5005-R line 98 and line 31285: an optional input a salary-only
caller does not give; the credit sum that adds it reads a blank as 0
(`t1_tax_and_credits_line_31285_inputs.yaml`)."""

ADOPTION_EXPENSES_LINE_99 = AmountKind.declare(
    CATALOG, "adoption_expenses_line_99", non_negative=True
)
"""Adoption expenses, 5005-R line 99 and line 31300: an optional input a salary-only caller does
not give; the credit sum that adds it reads a blank as 0
(`t1_tax_and_credits_line_31300_inputs.yaml`)."""

CREDIT_AMOUNTS_LINE_85 = AmountKind.declare(CATALOG, "credit_amounts_line_85", non_negative=True)
"""Credit amounts through line 84, 5005-R line 85 "Line 85: Add lines 78 to 84. =": the basic
personal amount (line 78) plus the optional lines 79 to 84, each blank read as 0. Produced by
one core/sum (`t1_tax_and_credits_line_85.yaml`); line 86 is its copy, so it has no step."""

QPP_BASE_CONTRIBUTIONS_LINE_87 = AmountKind.declare(
    CATALOG, "qpp_base_contributions_line_87", non_negative=True
)
"""Base CPP or QPP contributions through employment income, 5005-R line 87 and line 30800 (maximum
$3,661.20): a copy of Schedule 8 line 25, read from the Schedule 8 export by one
core/record_total (`t1_tax_and_credits_line_30800.yaml`)."""

EI_PREMIUMS_LINE_89 = AmountKind.declare(CATALOG, "ei_premiums_line_89", non_negative=True)
"""Employment insurance premiums through employment, 5005-R line 89 and line 31200 (maximum
$860.67): a copy of T2204 line 16, read from the T2204 export by one core/record_total
(`t1_tax_and_credits_line_31200.yaml`)."""

PPIP_PREMIUMS_LINE_91 = AmountKind.declare(CATALOG, "ppip_premiums_line_91", non_negative=True)
"""Provincial parental insurance plan (PPIP) premiums paid, 5005-R line 91 and line 31205 (maximum
$484.12): a copy of the PPIP premium figure, read from the `ca-qc/ppip_premium` export by one
core/record_total (`t1_tax_and_credits_line_31205.yaml`)."""

CANADA_EMPLOYMENT_AMOUNT_INCOME = AmountKind.declare(
    CATALOG, "canada_employment_amount_income", non_negative=True
)
"""Line 1 plus line 2, 5005-R line 96 and line 31260 "Enter whichever is less: $1,471 or line 1
plus line 2.": the base the cap is applied to, from one core/sum
(`t1_tax_and_credits_line_31260.yaml`)."""

CANADA_EMPLOYMENT_AMOUNT = AmountKind.declare(
    CATALOG, "canada_employment_amount", non_negative=True
)
"""Canada employment amount, 5005-R line 96 and line 31260: the lesser of the printed $1,471 (the
dataset `ca/canada_employment_amount`) and line 1 plus line 2, from one core/capped_amount
(`t1_tax_and_credits_line_31260.yaml`)."""

CREDITS_LINE_100 = AmountKind.declare(CATALOG, "credits_line_100", non_negative=True)
"""Credits of lines 87 to 99, 5005-R line 100 "Line 100: Add lines 87 to 99. =": the base QPP, EI
and PPIP lines, the Canada employment amount and the optional lines 88, 90, 92 to 95 and 97 to
99, each blank read as 0. Produced by core/sum steps (`t1_tax_and_credits_line_100.yaml`); line
102 reads it."""

CREDITS_LINES_87_TO_93_SUBTOTAL = AmountKind.declare(
    CATALOG, "credits_lines_87_to_93_subtotal", non_negative=True
)
"""Unprinted subtotal of the first parts of 5005-R line 100, so that the sentence of the line stays
short: lines 87 to 93 added up."""

CREDITS_LINES_94_TO_99_SUBTOTAL = AmountKind.declare(
    CATALOG, "credits_lines_94_to_99_subtotal", non_negative=True
)
"""Unprinted subtotal of the last parts of 5005-R line 100, so that the sentence of the line stays
short: lines 94 to 99 added up."""

PENSION_INCOME_AMOUNT_LINE_101 = AmountKind.declare(
    CATALOG, "pension_income_amount_line_101", non_negative=True
)
"""Pension income amount, 5005-R line 101 and line 31400: an optional input a salary-only caller
does not give; the line that reads it takes a blank as 0
(`t1_tax_and_credits_line_31400_inputs.yaml`)."""

CREDITS_LINE_102 = AmountKind.declare(CATALOG, "credits_line_102", non_negative=True)
"""Credits of lines 86, 100 and 101, 5005-R line 102 "Line 102: Add lines 86, 100, and 101. =":
the credit amounts through line 84 plus the credits of lines 87 to 99 plus the pension income
amount, each blank read as 0, from one core/sum (`t1_tax_and_credits_line_102.yaml`); line 105
reads it."""

DISABILITY_AMOUNT_SELF_LINE_103 = AmountKind.declare(
    CATALOG, "disability_amount_self_line_103", non_negative=True
)
"""Disability amount for self, 5005-R line 103 and line 31600: an optional input a salary-only
caller does not give; the line that reads it takes a blank as 0
(`t1_tax_and_credits_line_31600_inputs.yaml`)."""

DISABILITY_AMOUNT_TRANSFERRED_LINE_104 = AmountKind.declare(
    CATALOG, "disability_amount_transferred_line_104", non_negative=True
)
"""Disability amount transferred from a dependant, 5005-R line 104 and line 31800: an optional
input a salary-only caller does not give; the line that reads it takes a blank as 0
(`t1_tax_and_credits_line_31800_inputs.yaml`)."""

CREDITS_LINE_105 = AmountKind.declare(CATALOG, "credits_line_105", non_negative=True)
"""Credits of lines 102 to 104, 5005-R line 105 "Line 105: Add lines 102 to 104. =": the credits
through line 102 plus the disability amount for self (line 103) and the disability amount
transferred from a dependant (line 104), each blank read as 0, from one core/sum
(`t1_tax_and_credits_line_105.yaml`); line 110 reads it."""

STUDENT_LOAN_INTEREST_LINE_106 = AmountKind.declare(
    CATALOG, "student_loan_interest_line_106", non_negative=True
)
"""Interest paid on your student loans, 5005-R line 106 and line 31900: an optional input a
salary-only caller does not give; the line that reads it takes a blank as 0
(`t1_tax_and_credits_line_31900_inputs.yaml`)."""

FEDERAL_TUITION_AMOUNT_LINE_107 = AmountKind.declare(
    CATALOG, "federal_tuition_amount_line_107", non_negative=True
)
"""Your federal tuition amount, 5005-R line 107 and line 32300: an optional input a salary-only
caller does not give; the line that reads it takes a blank as 0
(`t1_tax_and_credits_line_32300_inputs.yaml`)."""

TUITION_AMOUNT_TRANSFERRED_LINE_108 = AmountKind.declare(
    CATALOG, "tuition_amount_transferred_line_108", non_negative=True
)
"""Tuition amount transferred from a child or grandchild, 5005-R line 108 and line 32400: an
optional input a salary-only caller does not give; the line that reads it takes a blank as 0
(`t1_tax_and_credits_line_32400_inputs.yaml`)."""

AMOUNTS_TRANSFERRED_FROM_SPOUSE_LINE_109 = AmountKind.declare(
    CATALOG, "amounts_transferred_from_spouse_line_109", non_negative=True
)
"""Amounts transferred from your spouse or common-law partner, 5005-R line 109 and line 32600: an
optional input a salary-only caller does not give; the line that reads it takes a blank as 0
(`t1_tax_and_credits_line_32600_inputs.yaml`)."""

CREDITS_LINE_110 = AmountKind.declare(CATALOG, "credits_line_110", non_negative=True)
"""Credits of lines 105 to 109, 5005-R line 110 "Line 110: Add lines 105 to 109. =": the credits
through line 105 plus the student loan interest, the federal tuition amount, the tuition amount
transferred and the amounts transferred from a spouse (lines 106 to 109), each blank read as 0,
from one core/sum (`t1_tax_and_credits_line_110.yaml`); line 117 reads it."""

NET_INCOME_LINE_112 = AmountKind.declare(CATALOG, "net_income_line_112", non_negative=True)
"""Amount from line 23600, 5005-R line 112 "Line 112: Amount from line 23600 multiplied by 3% =":
a copy of net income, read from the net income export by one core/record_total
(`t1_tax_and_credits_line_112.yaml`); the 3% is applied to it by the next step."""

MEDICAL_NET_INCOME_SHARE_LINE_112 = AmountKind.declare(
    CATALOG, "medical_net_income_share_line_112", non_negative=True
)
"""Share of net income for medical expenses, 5005-R line 112 "Line 112: Amount from line 23600
multiplied by 3% =": net income times the printed 3% (the dataset `ca/medical_net_income_rate`),
from one core/apply_rate (`t1_tax_and_credits_line_112.yaml`); line 113 caps it."""

MEDICAL_THRESHOLD_LINE_113 = AmountKind.declare(
    CATALOG, "medical_threshold_line_113", non_negative=True
)
"""Medical expenses threshold, 5005-R line 113 "Line 113: Enter whichever is less: $2,834 or the
amount from line 112.": the lesser of the printed $2,834 (the dataset
`ca/medical_threshold_ceiling`) and line 112, from one core/capped_amount
(`t1_tax_and_credits_line_113.yaml`); line 114 takes it off line 111."""

MEDICAL_EXPENSES_LINE_111 = AmountKind.declare(
    CATALOG, "medical_expenses_line_111", non_negative=True
)
"""Medical expenses for self, spouse or common-law partner and your dependent children under 18
years of age, 5005-R line 111 and line 33099: an optional input a salary-only caller does not
give; the line that reads it takes a blank as 0 (`t1_tax_and_credits_line_33099_inputs.yaml`)."""

MEDICAL_EXPENSES_OVER_THRESHOLD_LINE_114 = AmountKind.declare(
    CATALOG, "medical_expenses_over_threshold_line_114", non_negative=True
)
"""Medical expenses over the threshold, 5005-R line 114 "Line 114: Line 111 minus line 113 (if
negative, enter "0") =": the medical expenses of line 111 (a blank read as 0) less the threshold
of line 113, not below zero, from one core/subtract_not_below_zero
(`t1_tax_and_credits_line_114.yaml`); line 116 adds line 115 to it."""

MEDICAL_EXPENSES_OTHER_DEPENDANTS_LINE_115 = AmountKind.declare(
    CATALOG, "medical_expenses_other_dependants_line_115", non_negative=True
)
"""Allowable amount of medical expenses for other dependants, 5005-R line 115 and line 33199: an
optional input a salary-only caller does not give; the line that reads it takes a blank as 0
(`t1_tax_and_credits_line_33199_inputs.yaml`)."""

MEDICAL_EXPENSES_LINE_116 = AmountKind.declare(
    CATALOG, "medical_expenses_line_116", non_negative=True
)
"""Medical expenses for the credit, 5005-R line 116 and line 33200 "Line 114 plus line 115 =":
the medical expenses over the threshold plus the allowable medical expenses for other dependants
(line 115, a blank read as 0), from one core/sum (`t1_tax_and_credits_line_33200.yaml`); line 117
adds it to line 110."""

CREDIT_AMOUNTS_LINE_117 = AmountKind.declare(CATALOG, "credit_amounts_line_117", non_negative=True)
"""Total credit amounts, 5005-R line 117 and line 33500 "Line 110 plus line 116 =": the credits
of lines 85 to 110 plus the medical expenses of line 116, from one core/sum
(`t1_tax_and_credits_line_33500.yaml`); line 119 applies the federal credit rate to it."""

CREDITS_AT_CREDIT_RATE_LINE_119 = AmountKind.declare(
    CATALOG, "credits_at_credit_rate_line_119", non_negative=True
)
"""Federal non-refundable tax credits at the credit rate, 5005-R line 119 and line 33800 "Line
117 multiplied by the percentage from line 118 =": line 117 times the printed 14.5% (the dataset
`ca/credit_rate`), from one core/apply_rate (`t1_tax_and_credits_line_33800.yaml`); line 122 adds
the donations and the top-up to it."""

DONATIONS_AND_GIFTS_LINE_120 = AmountKind.declare(
    CATALOG, "donations_and_gifts_line_120", non_negative=True
)
"""Donations and gifts, 5005-R line 120 and line 34900: an optional input a salary-only caller
does not give; the line that reads it takes a blank as 0
(`t1_tax_and_credits_line_34900_inputs.yaml`)."""

TOP_UP_TAX_CREDIT_LINE_121 = AmountKind.declare(
    CATALOG, "top_up_tax_credit_line_121", non_negative=True
)
"""Top-up tax credit, 5005-R line 121 and line 34990: an optional input a salary-only caller does
not give; the line that reads it takes a blank as 0
(`t1_tax_and_credits_line_34990_inputs.yaml`)."""

NON_REFUNDABLE_TAX_CREDITS_LINE_122 = AmountKind.declare(
    CATALOG, "non_refundable_tax_credits_line_122", non_negative=True
)
"""Total federal non-refundable tax credits, 5005-R line 122 and line 35000 "Add lines 119 to
121.": the credits at the credit rate plus the donations and gifts (line 120) and the top-up tax
credit (line 121), each blank read as 0, from one core/sum
(`t1_tax_and_credits_line_35000.yaml`); Part C line 126 copies it."""

FEDERAL_TAX_ON_SPLIT_INCOME_LINE_124 = AmountKind.declare(
    CATALOG, "federal_tax_on_split_income_line_124", non_negative=True
)
"""Federal tax on split income (TOSI), 5005-R line 124 and line 40424: an optional input a
salary-only caller does not give; the line that reads it takes a blank as 0
(`t1_tax_and_credits_line_40424_inputs.yaml`)."""

FEDERAL_TAX_WITH_SPLIT_INCOME_LINE_125 = AmountKind.declare(
    CATALOG, "federal_tax_with_split_income_line_125", non_negative=True
)
"""Net federal tax before credits, 5005-R line 125 and line 40400 "Line 123 plus line 124 =": line
77 (line 123 copies it) plus the federal tax on split income (line 124), a blank read as 0 from
one core/sum (`t1_tax_and_credits_line_40400.yaml`)."""

FEDERAL_DIVIDEND_TAX_CREDIT_LINE_127 = AmountKind.declare(
    CATALOG, "federal_dividend_tax_credit_line_127", non_negative=True
)
"""Federal dividend tax credit, 5005-R line 127 and line 40425: an optional input a salary-only
caller does not give; the line that reads it takes a blank as 0
(`t1_tax_and_credits_line_40425_inputs.yaml`)."""

MINIMUM_TAX_CARRYOVER_LINE_128 = AmountKind.declare(
    CATALOG, "minimum_tax_carryover_line_128", non_negative=True
)
"""Minimum tax carryover, 5005-R line 128 and line 40427: an optional input a salary-only caller
does not give; the line that reads it takes a blank as 0
(`t1_tax_and_credits_line_40427_inputs.yaml`)."""

FEDERAL_CREDITS_AND_CARRYOVERS_LINE_129 = AmountKind.declare(
    CATALOG, "federal_credits_and_carryovers_line_129", non_negative=True
)
"""Credits and carryovers, 5005-R line 129 "Add lines 126 to 128. =": line 122 (line 126 copies it)
plus the federal dividend tax credit (line 127) and the minimum tax carryover (line 128), each
blank read as 0 from one core/sum (`t1_tax_and_credits_line_129.yaml`)."""

BASIC_FEDERAL_TAX_LINE_130 = AmountKind.declare(
    CATALOG, "basic_federal_tax_line_130", non_negative=True
)
"""Basic federal tax, 5005-R line 130 and line 42900 "Line 125 minus line 129 (if negative, enter
"0") Basic federal tax =": line 125 less line 129, not below zero from one
core/subtract_not_below_zero (`t1_tax_and_credits_line_42900.yaml`)."""

FEDERAL_SURTAX_OUTSIDE_CANADA_LINE_131 = AmountKind.declare(
    CATALOG, "federal_surtax_outside_canada_line_131", non_negative=True
)
"""Federal surtax on income earned outside Canada, 5005-R line 131: an optional input a salary-only
caller does not give; the line that reads it takes a blank as 0
(`t1_tax_and_credits_line_131_inputs.yaml`)."""

FEDERAL_TAX_WITH_SURTAX_LINE_132 = AmountKind.declare(
    CATALOG, "federal_tax_with_surtax_line_132", non_negative=True
)
"""Federal tax with the surtax, 5005-R line 132 "Line 130 plus line 131 =": line 130 plus the
federal surtax on income earned outside Canada (line 131), a blank read as 0 from one core/sum
(`t1_tax_and_credits_line_132.yaml`)."""

FEDERAL_FOREIGN_TAX_CREDIT_LINE_133 = AmountKind.declare(
    CATALOG, "federal_foreign_tax_credit_line_133", non_negative=True
)
"""Federal foreign tax credit, 5005-R line 133 and line 40500: an optional input a salary-only
caller does not give; the line that reads it takes a blank as 0
(`t1_tax_and_credits_line_40500_inputs.yaml`)."""

FEDERAL_TAX_LESS_FOREIGN_TAX_CREDIT_LINE_134 = AmountKind.declare(
    CATALOG, "federal_tax_less_foreign_tax_credit_line_134"
)
"""Federal tax less the foreign tax credit, 5005-R line 134 "Line 132 minus line 133 =": line 132
less the federal foreign tax credit (line 133), a blank read as 0; the form prints no floor, so
the figure is signed from one core/subtract (`t1_tax_and_credits_line_134.yaml`)."""

INVESTMENT_TAX_CREDIT_RECAPTURE_LINE_135 = AmountKind.declare(
    CATALOG, "investment_tax_credit_recapture_line_135", non_negative=True
)
"""Recapture of investment tax credit, 5005-R line 135: an optional input a salary-only caller does
not give; the line that reads it takes a blank as 0 (`t1_tax_and_credits_line_135_inputs.yaml`)."""

FEDERAL_TAX_WITH_ITC_RECAPTURE_LINE_136 = AmountKind.declare(
    CATALOG, "federal_tax_with_itc_recapture_line_136"
)
"""Federal tax with the investment tax credit recapture, 5005-R line 136 "Line 134 plus line 135
=": line 134 plus the recapture of investment tax credit (line 135), a blank read as 0; the
figure is signed from one core/sum (`t1_tax_and_credits_line_136.yaml`)."""

FEDERAL_LOGGING_TAX_CREDIT_LINE_137 = AmountKind.declare(
    CATALOG, "federal_logging_tax_credit_line_137", non_negative=True
)
"""Federal logging tax credit, 5005-R line 137: an optional input a salary-only caller does not
give; the line that reads it takes a blank as 0 (`t1_tax_and_credits_line_137_inputs.yaml`)."""

FEDERAL_TAX_LINE_138 = AmountKind.declare(CATALOG, "federal_tax_line_138", non_negative=True)
"""Federal tax, 5005-R line 138 and line 40600 "Line 136 minus line 137 (if negative, enter "0")
Federal tax =": line 136 less the federal logging tax credit (line 137), a blank read as 0, not
below zero; line 143 and the Quebec abatement read it from one core/subtract_not_below_zero
(`t1_tax_and_credits_line_40600.yaml`)."""

T1_LINE_41000 = AmountKind.declare(CATALOG, "t1_line_41000", non_negative=True)
"""5005-R line 139 and line 41000, federal political contribution tax credit (from the Federal
Worksheet): an optional input, read as 0 when blank
(`t1_tax_and_credits_line_41600_inputs.yaml`)."""

T1_LINE_41200 = AmountKind.declare(CATALOG, "t1_line_41200", non_negative=True)
"""5005-R line 140 and line 41200, investment tax credit (Form T2038(IND)): an optional input, read
as 0 when blank (`t1_tax_and_credits_line_41600_inputs.yaml`)."""

T1_LINE_41400 = AmountKind.declare(CATALOG, "t1_line_41400", non_negative=True)
"""5005-R line 141 and line 41400, labour-sponsored funds tax credit (the allowable credit): an
optional input, read as 0 when blank (`t1_tax_and_credits_line_41600_inputs.yaml`)."""

FEDERAL_CREDITS_LINE_142 = AmountKind.declare(
    CATALOG, "federal_credits_line_142", non_negative=True
)
"""Federal political contribution, investment tax and labour-sponsored funds credits, 5005-R line
142 and line 41600 "Add lines 139 to 141. =": the printed sum of lines 41000, 41200 and 41400,
one core/sum (`t1_tax_and_credits_line_41600.yaml`)."""

FEDERAL_TAX_LESS_CREDITS_LINE_143 = AmountKind.declare(
    CATALOG, "federal_tax_less_credits_line_143", non_negative=True
)
"""Federal tax less credits, 5005-R line 143 and line 41700 "Line 138 minus line 142 (if negative,
enter "0") =": line 138 less the credits of line 142, a blank read as 0, not below zero from one
core/subtract_not_below_zero (`t1_tax_and_credits_line_41700.yaml`)."""

ADVANCED_CANADA_WORKERS_BENEFIT_LINE_144 = AmountKind.declare(
    CATALOG, "advanced_canada_workers_benefit_line_144", non_negative=True
)
"""Advanced Canada workers benefit (ACWB), 5005-R line 144 and line 41500: an optional input a
salary-only caller does not give; the line that reads it takes a blank as 0
(`t1_tax_and_credits_line_41500_inputs.yaml`)."""

SPECIAL_TAXES_LINE_145 = AmountKind.declare(CATALOG, "special_taxes_line_145", non_negative=True)
"""Special taxes, 5005-R line 145 and line 41800: an optional input a salary-only caller does not
give; the line that reads it takes a blank as 0 (`t1_tax_and_credits_line_41800_inputs.yaml`)."""

NET_FEDERAL_TAX_LINE_146 = AmountKind.declare(
    CATALOG, "net_federal_tax_line_146", non_negative=True
)
"""Net federal tax, 5005-R line 146 and line 42000 "Add lines 143 to 145. Net federal tax =": line
143 plus the advanced Canada workers benefit (line 144) and the special taxes (line 145), each
blank read as 0, from one core/sum (`t1_tax_and_credits_line_42000.yaml`); line 147 copies it."""

EI_PREMIUMS_SELF_EMPLOYED_LINE_148 = AmountKind.declare(
    CATALOG, "ei_premiums_self_employed_line_148", non_negative=True
)
"""Employment insurance premiums payable on self-employment and other eligible earnings, 5005-R line
148 and line 42120: an optional input a salary-only caller does not give; the line that reads it
takes a blank as 0 (`t1_tax_and_credits_line_42120_inputs.yaml`)."""

SOCIAL_BENEFITS_REPAYMENT_LINE_149 = AmountKind.declare(
    CATALOG, "social_benefits_repayment_line_149", non_negative=True
)
"""Social benefits repayment, 5005-R line 149 and line 42200 "Social benefits repayment (amount from
line 23500)": a copy of line 56, read from the T1 taxable-income export by one core/record_total
(`t1_tax_and_credits_line_42200.yaml`)."""

PROVINCIAL_TAX_LINE_150 = AmountKind.declare(CATALOG, "provincial_tax_line_150", non_negative=True)
"""Provincial or territorial tax (from Form T2203, if applicable), 5005-R line 150 and line
42800: an optional input a salary-only caller does not give; the line that reads it takes a
blank as 0 (`t1_tax_and_credits_line_42800_inputs.yaml`)."""

TOTAL_PAYABLE_LINE_151 = AmountKind.declare(CATALOG, "total_payable_line_151", non_negative=True)
"""Total payable, 5005-R line 151 and line 43500 "Add lines 147 to 150. Total payable =": line
147 (a copy of line 146) plus the lines 148 and 150 (blank, read as 0), the social benefits
repayment (line 149) from one core/sum (`t1_tax_and_credits_line_43500.yaml`);
Step 6 line 152 reads it."""

T1_LINE_43700 = AmountKind.declare(CATALOG, "t1_line_43700", non_negative=True)
"""5005-R line 153 and line 43700, total income tax deducted: an optional input, read as 0 when
blank (`t1_tax_and_credits_line_43850_inputs.yaml`)."""

T1_LINE_43800 = AmountKind.declare(CATALOG, "t1_line_43800", non_negative=True)
"""5005-R line 154 and line 43800, tax transfer for residents of Quebec: an optional input, read
as 0 when blank (`t1_tax_and_credits_line_43850_inputs.yaml`)."""

INCOME_TAX_DEDUCTED_NET_LINE_155 = AmountKind.declare(CATALOG, "income_tax_deducted_net_line_155")
"""Total income tax deducted less the tax transfer for residents of Quebec, 5005-R line 155 and
line 43850 "Line 153 minus line 154 =": line 43700 less line 43800, one core/subtract, signed
because the form prints no floor (`t1_tax_and_credits_line_43850.yaml`); the sum on line 171
takes a blank as 0."""

REFUNDABLE_QUEBEC_ABATEMENT_LINE_156 = AmountKind.declare(
    CATALOG, "refundable_quebec_abatement_line_156", non_negative=True
)
"""Refundable Quebec abatement, 5005-R line 156 and line 44000 "Amount from Line 42900 multiplied by
16.5% =": line 130 (line 42900) at the printed 16.5% from one core/apply_rate
(`t1_tax_and_credits_line_44000.yaml`); the total credits of line 171 add it, and the Quebec return
summary reads it."""

CWB_ELIGIBLE_DEPENDANT_LINE_38100 = CountKind.declare(
    CATALOG, "cwb_eligible_dependant_line_38100", non_negative=True
)
"""Eligible dependant answer, Schedule 6 (5005-S6) line 38100 "Do you have an eligible dependant? 1
Yes or 2 No": 1 for yes, 0 for no, read as 1 when the caller gives no answer, so that the answer
follows the T1's parent answer.

It is not the Schedule P designated child (line 50) nor the Schedule K dependent child count: the
sets of children differ."""

CWB_ELIGIBLE_DEPENDANT_CHECKED_LINE_38100 = CountKind.declare(
    CATALOG, "cwb_eligible_dependant_checked_line_38100", non_negative=True
)
"""Eligible dependant answer, checked, Schedule 6 (5005-S6) line 38100 "Do you have an eligible
dependant? 1 Yes or 2 No": the answer, refused above 1 so that it cannot be answered twice. The
eligible dependant count reads it."""

CWB_DEPENDANT_CUSTODY_AND_CONTROL_CHILD = CountKind.declare(
    CATALOG, "cwb_dependant_custody_and_control_child", non_negative=True
)
"""Child under the filer's custody and control, Schedule 6 (5005-S6): a child includes a person
under your custody and control who was wholly dependent on you for support. 1 for yes, 0 for no,
read as 0 when the caller gives none. Not a line of the form."""

CWB_DEPENDANT_CUSTODY_AND_CONTROL_CHILD_CHECKED = CountKind.declare(
    CATALOG, "cwb_dependant_custody_and_control_child_checked", non_negative=True
)
"""Child under the filer's custody and control, checked, Schedule 6 (5005-S6): the answer, refused
above 1 so that it cannot be answered twice. Not a line of the form."""

CWB_DEPENDANT_KINSHIP_CHILD = CountKind.declare(
    CATALOG, "cwb_dependant_kinship_child", non_negative=True
)
"""Kinship or close relationship program child, Schedule 6 (5005-S6): a child you lived with and
cared for under a kinship or close relationship program can still be an eligible dependant. 1 for
yes, 0 for no, read as 0 when the caller gives none. Not a line of the form."""

CWB_DEPENDANT_KINSHIP_CHILD_CHECKED = CountKind.declare(
    CATALOG, "cwb_dependant_kinship_child_checked", non_negative=True
)
"""Kinship or close relationship program child, checked, Schedule 6 (5005-S6): the answer, refused
above 1 so that it cannot be answered twice. Not a line of the form."""

CWB_DEPENDANT_ELIGIBLE_FOR_CWB = CountKind.declare(
    CATALOG, "cwb_dependant_eligible_for_cwb", non_negative=True
)
"""Dependant eligible for the CWB, Schedule 6 (5005-S6): an eligible dependant was not eligible for
the CWB. 1 for yes, 0 for no, read as 0 when the caller gives none. Not a line of the form."""

CWB_DEPENDANT_ELIGIBLE_FOR_CWB_CHECKED = CountKind.declare(
    CATALOG, "cwb_dependant_eligible_for_cwb_checked", non_negative=True
)
"""Dependant eligible for the CWB, checked, Schedule 6 (5005-S6): the answer, refused above 1 so
that it cannot be answered twice. Not a line of the form."""

CWB_DEPENDANT_DIED_AFTER_JUNE_30_NOT_LIVING_WITH_YOU = CountKind.declare(
    CATALOG, "cwb_dependant_died_after_june_30_not_living_with_you", non_negative=True
)
"""Dependant died after June 30 without living with the filer on the date of death, Schedule 6
(5005-S6): an eligible dependant who died after June 30 lived with you on the date of death. 1 for
yes, 0 for no, read as 0 when the caller gives none. Not a line of the form."""

CWB_DEPENDANT_DIED_AFTER_JUNE_30_NOT_LIVING_WITH_YOU_CHECKED = CountKind.declare(
    CATALOG, "cwb_dependant_died_after_june_30_not_living_with_you_checked", non_negative=True
)
"""Dependant died after June 30 without living with the filer on the date of death, checked,
Schedule 6 (5005-S6): the answer, refused above 1 so that it cannot be answered twice. Not a
line of the form."""

CWB_DEPENDANT_NOT_LIVING_WITH_YOU_ON_DECEMBER_31 = CountKind.declare(
    CATALOG, "cwb_dependant_not_living_with_you_on_december_31", non_negative=True
)
"""Your dependant did not live with you on December 31, and did not die after June 30, Schedule 6
(5005-S6): a condition of an eligible dependant ("They were under 19 years of age and lived with
you on December 31, 2025"). 1 for yes, which means the dependant is not an eligible dependant, 0
for no, read as 0 when the caller gives none. Not a line of the form."""

CWB_DEPENDANT_NOT_LIVING_WITH_YOU_ON_DECEMBER_31_CHECKED = CountKind.declare(
    CATALOG, "cwb_dependant_not_living_with_you_on_december_31_checked", non_negative=True
)
"""Schedule 6 (5005-S6) dependant not living with you on December 31, checked: the answer, refused
above 1 so that it cannot be answered twice. Not a line of the form."""

CWB_DEPENDANT_DIED_ON_OR_BEFORE_JUNE_30 = CountKind.declare(
    CATALOG, "cwb_dependant_died_on_or_before_june_30", non_negative=True
)
"""Your dependant died on or before June 30, Schedule 6 (5005-S6): a condition of an eligible
dependant ("or, if they died after June 30, 2025, they lived with you on the date of death"). 1
for yes, which means the dependant is not an eligible dependant, 0 for no, read as 0 when the
caller gives none. Not a line of the form."""

CWB_DEPENDANT_DIED_ON_OR_BEFORE_JUNE_30_CHECKED = CountKind.declare(
    CATALOG, "cwb_dependant_died_on_or_before_june_30_checked", non_negative=True
)
"""Schedule 6 (5005-S6) dependant died on or before June 30, checked: the answer, refused
above 1 so that it cannot be answered twice. Not a line of the form."""

CWB_DEPENDANT_19_OR_OLDER_ON_DECEMBER_31 = CountKind.declare(
    CATALOG, "cwb_dependant_19_or_older_on_december_31", non_negative=True
)
"""Your dependant was 19 years of age or older on December 31, or, if they died after June 30,
would have been, Schedule 6 (5005-S6): a condition of an eligible dependant ("They were under 19
years of age and lived with you on December 31, 2025"). 1 for yes, which means the dependant is
not an eligible dependant, 0 for no, read as 0 when the caller gives none. Not a line of the
form."""

CWB_DEPENDANT_19_OR_OLDER_ON_DECEMBER_31_CHECKED = CountKind.declare(
    CATALOG, "cwb_dependant_19_or_older_on_december_31_checked", non_negative=True
)
"""Schedule 6 (5005-S6) dependant 19 or older on December 31, checked: the answer, refused
above 1 so that it cannot be answered twice. Not a line of the form."""

CWB_DEPENDANT_PARTNER_CHILD = CountKind.declare(
    CATALOG, "cwb_dependant_partner_child", non_negative=True
)
"""Child of your spouse or common-law partner, Schedule 6 (5005-S6): "They were your or your
spouse's or common-law partner's child". 1 for yes, which satisfies the child condition of an
eligible dependant on its own, 0 for no, read as 0 when the caller gives none. Not a line of the
form."""

CWB_DEPENDANT_PARTNER_CHILD_CHECKED = CountKind.declare(
    CATALOG, "cwb_dependant_partner_child_checked", non_negative=True
)
"""Child of your spouse or common-law partner, checked, Schedule 6 (5005-S6): the answer, refused
above 1 so that it cannot be answered twice. Not a line of the form."""

CWB_RESIDED_WITH_CHILD = CountKind.declare(CATALOG, "cwb_resided_with_child", non_negative=True)
"""Resided with your child, Schedule 6 (5005-S6): the opening condition "you resided with your
spouse or common-law partner or your child". 1 for yes, 0 for no, read as 0 when the caller
gives none. Not a line of the form."""

CWB_RESIDED_WITH_CHILD_CHECKED = CountKind.declare(
    CATALOG, "cwb_resided_with_child_checked", non_negative=True
)
"""Resided with your child, checked, Schedule 6 (5005-S6): the answer, refused above 1 so that it
cannot be answered twice. Not a line of the form."""

CWB_SPOUSE_OR_COMMON_LAW_PARTNER = CountKind.declare(
    CATALOG, "cwb_spouse_or_common_law_partner", non_negative=True
)
"""Had a spouse or common-law partner, as Schedule 6 (5005-S6) reads it before line 38101: the T1
identification form's checked answer to the spouse or common-law partner on December 31 question
(`ca-qc/t1_birth_year.spouse_or_common_law_partner_on_december_31_checked`), taken by
`core/first_record_count`, 1 or 0, never blank. Not a line of the form."""

CWB_ELIGIBLE_SPOUSE_LINE_38101 = CountKind.declare(
    CATALOG, "cwb_eligible_spouse_line_38101", non_negative=True
)
"""Eligible spouse answer, Schedule 6 (5005-S6) line 38101 "Do you have an eligible spouse? 1 Yes or
2 No": 1 for yes, 0 for no, read as the spouse or common-law partner answer when the caller gives
none."""

CWB_ELIGIBLE_SPOUSE_CHECKED_LINE_38101 = CountKind.declare(
    CATALOG, "cwb_eligible_spouse_checked_line_38101", non_negative=True
)
"""Eligible spouse answer, checked, Schedule 6 (5005-S6) line 38101 "Do you have an eligible spouse?
1 Yes or 2 No": the answer, refused above 1 so that it cannot be answered twice."""

CWB_PARTNER_DIED_ON_OR_BEFORE_JUNE_30 = CountKind.declare(
    CATALOG, "cwb_partner_died_on_or_before_june_30", non_negative=True
)
"""Partner died on or before June 30, Schedule 6 (5005-S6): an eligible spouse who died in the year
counts only if they died after June 30 ("if they died after June 30, 2025, they were your cohabiting
spouse or common-law partner on the date of death"). 1 for yes, 0 for no, read as 0 when the caller
gives none. Not a line of the form."""

CWB_PARTNER_DIED_ON_OR_BEFORE_JUNE_30_CHECKED = CountKind.declare(
    CATALOG, "cwb_partner_died_on_or_before_june_30_checked", non_negative=True
)
"""Partner died on or before June 30, checked, Schedule 6 (5005-S6): the answer, refused above 1 so
that it cannot be answered twice. Not a line of the form."""

CWB_PARTNER_SEPARATE_AND_APART_90_DAYS = CountKind.declare(
    CATALOG, "cwb_partner_separate_and_apart_90_days", non_negative=True
)
"""Separate and apart for 90 days or more including December 31, Schedule 6 (5005-S6): a condition
of an eligible spouse ("An eligible spouse is a person who meets all of the following
conditions"). 1 for yes, which means the spouse or common-law partner is not an eligible spouse,
0 for no, read as 0 when the caller gives none. Not a line of the form."""

CWB_PARTNER_SEPARATE_AND_APART_90_DAYS_CHECKED = CountKind.declare(
    CATALOG, "cwb_partner_separate_and_apart_90_days_checked", non_negative=True
)
"""Separate and apart for 90 days or more including December 31, checked, Schedule 6 (5005-S6): the
answer, refused above 1 so that it cannot be answered twice. Not a line of the form."""

CWB_PARTNER_NOT_RESIDENT_THROUGHOUT_YEAR = CountKind.declare(
    CATALOG, "cwb_partner_not_resident_throughout_year", non_negative=True
)
"""Not a resident of Canada throughout the year, Schedule 6 (5005-S6): a condition of an eligible
spouse ("An eligible spouse is a person who meets all of the following conditions"). 1 for yes,
which means the spouse or common-law partner is not an eligible spouse, 0 for no, read as 0 when
the caller gives none. Not a line of the form."""

CWB_PARTNER_NOT_RESIDENT_THROUGHOUT_YEAR_CHECKED = CountKind.declare(
    CATALOG, "cwb_partner_not_resident_throughout_year_checked", non_negative=True
)
"""Not a resident of Canada throughout the year, checked, Schedule 6 (5005-S6): the answer, refused
above 1 so that it cannot be answered twice. Not a line of the form."""

CWB_PARTNER_FULL_TIME_STUDENT_MORE_THAN_13_WEEKS = CountKind.declare(
    CATALOG, "cwb_partner_full_time_student_more_than_13_weeks", non_negative=True
)
"""Full-time student for more than 13 weeks, Schedule 6 (5005-S6): the printed condition on the
spouse or common-law partner ("enrolled as a full-time student at a designated educational
institution for a total of more than 13 weeks in the year, unless ... an eligible dependant at
the end of the year"). 1 for yes, 0 for no, read as 0 when the caller gives none. The exclusion
applies only without an eligible dependant (`ca-qc/cwb_eligible_dependant`).
Not a line of the form."""

CWB_PARTNER_FULL_TIME_STUDENT_MORE_THAN_13_WEEKS_CHECKED = CountKind.declare(
    CATALOG, "cwb_partner_full_time_student_more_than_13_weeks_checked", non_negative=True
)
"""Full-time student for more than 13 weeks, checked, Schedule 6 (5005-S6): the answer, refused
above 1 so that it cannot be answered twice. Not a line of the form."""

CWB_PARTNER_CONFINED_90_DAYS = CountKind.declare(
    CATALOG, "cwb_partner_confined_90_days", non_negative=True
)
"""Confined to a prison or similar institution for 90 days or more, Schedule 6 (5005-S6): a
condition of an eligible spouse ("An eligible spouse is a person who meets all of the following
conditions"). 1 for yes, which means the spouse or common-law partner is not an eligible spouse,
0 for no, read as 0 when the caller gives none. Not a line of the form."""

CWB_PARTNER_CONFINED_90_DAYS_CHECKED = CountKind.declare(
    CATALOG, "cwb_partner_confined_90_days_checked", non_negative=True
)
"""Confined to a prison or similar institution for 90 days or more, checked, Schedule 6 (5005-S6):
the answer, refused above 1 so that it cannot be answered twice. Not a line of the form."""

CWB_PARTNER_EXEMPT_FROM_INCOME_TAX = CountKind.declare(
    CATALOG, "cwb_partner_exempt_from_income_tax", non_negative=True
)
"""Exempt from income tax in Canada (diplomat or family member), Schedule 6 (5005-S6): a condition
of an eligible spouse ("An eligible spouse is a person who meets all of the following
conditions"). 1 for yes, which means the spouse or common-law partner is not an eligible spouse,
0 for no, read as 0 when the caller gives none. Not a line of the form."""

CWB_PARTNER_EXEMPT_FROM_INCOME_TAX_CHECKED = CountKind.declare(
    CATALOG, "cwb_partner_exempt_from_income_tax_checked", non_negative=True
)
"""Exempt from income tax in Canada (diplomat or family member), checked, Schedule 6 (5005-S6): the
answer, refused above 1 so that it cannot be answered twice. Not a line of the form."""

CWB_PARTNER_DIED_AFTER_JUNE_30_NOT_COHABITING_ON_DATE_OF_DEATH = CountKind.declare(
    CATALOG, "cwb_partner_died_after_june_30_not_cohabiting_on_date_of_death", non_negative=True
)
"""Died after June 30 and not cohabiting on the date of death, Schedule 6 (5005-S6): a condition of
an eligible spouse ("An eligible spouse is a person who meets all of the following conditions").
1 for yes, which means the spouse or common-law partner is not an eligible spouse, 0 for no, read
as 0 when the caller gives none. Not a line of the form."""

CWB_PARTNER_DIED_AFTER_JUNE_30_NOT_COHABITING_ON_DATE_OF_DEATH_CHECKED = CountKind.declare(
    CATALOG,
    "cwb_partner_died_after_june_30_not_cohabiting_on_date_of_death_checked",
    non_negative=True,
)
"""Died after June 30 and not cohabiting on the date of death, checked, Schedule 6 (5005-S6): the
answer, refused above 1 so that it cannot be answered twice. Not a line of the form."""

CWB_PARTNER_DIED_AFTER_JUNE_30_OTHER_PARTNER_ON_DECEMBER_31 = CountKind.declare(
    CATALOG, "cwb_partner_died_after_june_30_other_partner_on_december_31", non_negative=True
)
"""Died after June 30 and you had another partner on December 31, Schedule 6 (5005-S6): a condition
of an eligible spouse ("An eligible spouse is a person who meets all of the following
conditions"). 1 for yes, which means the spouse or common-law partner is not an eligible spouse,
0 for no, read as 0 when the caller gives none. Not a line of the form."""

CWB_PARTNER_DIED_AFTER_JUNE_30_OTHER_PARTNER_ON_DECEMBER_31_CHECKED = CountKind.declare(
    CATALOG,
    "cwb_partner_died_after_june_30_other_partner_on_december_31_checked",
    non_negative=True,
)
"""Died after June 30 and you had another partner on December 31, checked, Schedule 6 (5005-S6): the
answer, refused above 1 so that it cannot be answered twice. Not a line of the form."""

CWB_ELIGIBLE_SPOUSE = CountKind.declare(CATALOG, "cwb_eligible_spouse", non_negative=True)
"""Had an eligible spouse as Schedule 6 (5005-S6) reads it ("Line 38101: Do you have an eligible
spouse? 1 Yes or 2 No"): 1 only with a spouse or common-law partner
(`ca-qc/cwb_spouse_or_common_law_partner`) and a yes on line 38101
(`ca-qc/cwb_eligible_spouse_checked_line_38101`) and no death on or before June 30
(`ca-qc/cwb_partner_died_on_or_before_june_30_checked`) and no failed condition among the remaining
printed ones (`ca-qc/cwb_partner_separate_and_apart_90_days_checked` and the six
others declared above), else 0, never blank. Lines 17, 19, 21 and
24 choose by it; not a line of the form."""

CWB_EMPLOYMENT_INCOME = AmountKind.declare(CATALOG, "cwb_employment_income", non_negative=True)
"""Employment income, Schedule 6 (5005-S6) line 1 "Employment income and other employment income
from line 10100 and line 10400 of the return": the employment income and the other employment income
added (line 10400 reads as 0 when the filer has none)."""

CWB_EMPLOYMENT_INCOME_LINE_10100 = AmountKind.declare(
    CATALOG, "cwb_employment_income_line_10100", non_negative=True
)
"""Employment income from line 10100, Schedule 6 (5005-S6) line 1 "Employment income and other
employment income from line 10100 and line 10400 of the return": the T1 line, read as the form's
export."""

CWB_OTHER_EMPLOYMENT_INCOME_LINE_10400 = AmountKind.declare(
    CATALOG, "cwb_other_employment_income_line_10400", non_negative=True
)
"""Other employment income from line 10400, Schedule 6 (5005-S6) line 1 "Employment income and other
employment income from line 10100 and line 10400 of the return": the T1 line, read as the form's
export."""

CWB_UCCB_INCOME_LINE_11700 = AmountKind.declare(
    CATALOG, "cwb_uccb_income_line_11700", non_negative=True
)
"""UCCB income from line 11700, Schedule 6 (5005-S6) line 11 "Total of UCCB (line 11700 of the
return) and RDSP income (line 12500 of the return)": the T1 line, read as the form's export."""

CWB_RDSP_INCOME_LINE_12500 = AmountKind.declare(
    CATALOG, "cwb_rdsp_income_line_12500", non_negative=True
)
"""RDSP income from line 12500, Schedule 6 (5005-S6) line 11 "Total of UCCB (line 11700 of the
return) and RDSP income (line 12500 of the return)": the T1 line, read as the form's export."""

CWB_UCCB_REPAYMENT_LINE_21300 = AmountKind.declare(
    CATALOG, "cwb_uccb_repayment_line_21300", non_negative=True
)
"""UCCB repayment from line 21300, Schedule 6 (5005-S6) line 9 "Total of universal child care
benefit (UCCB) repayment (line 21300 of the return) and registered disability savings plan (RDSP)
income repayment (included on line 23200 of the return)": the T1 line, read as the form's export."""

CWB_RDSP_INCOME_REPAYMENT_LINE_23200 = AmountKind.declare(
    CATALOG, "cwb_rdsp_income_repayment_line_23200", non_negative=True
)
"""RDSP income repayment from line 23200, Schedule 6 (5005-S6) line 9 "Total of universal child care
benefit (UCCB) repayment (line 21300 of the return) and registered disability savings plan (RDSP)
income repayment (included on line 23200 of the return)": the T1 line, read as the form's export."""

CWB_UCCB_AND_RDSP_REPAYMENT_LINE_9 = AmountKind.declare(
    CATALOG, "cwb_uccb_and_rdsp_repayment_line_9", non_negative=True
)
"""Repayments, Schedule 6 (5005-S6) line 9 "Total of universal child care benefit (UCCB) repayment
(line 21300 of the return) and registered disability savings plan (RDSP) income repayment (included
on line 23200 of the return)": the sum of the two T1 line exports, added into line 10."""

UCCB_AND_RDSP_INCOME = AmountKind.declare(CATALOG, "uccb_and_rdsp_income", non_negative=True)
"""UCCB and RDSP income, Schedule 6 (5005-S6) line 11 "Total of UCCB (line 11700 of the return) and
RDSP income (line 12500 of the return)": the sum of the two T1 line exports, added into line 12."""

WORKING_INCOME = AmountKind.declare(CATALOG, "working_income", non_negative=True)
"""Working income, Schedule 6 (5005-S6) line 5 "Add lines 1 to 4. Enter the result, even if it is
"0". Working income": column 1 ("You") only, with line 1 alone; lines 2 to 4 are not built.

Column 2 (the eligible spouse) is the optional input `ca-qc/cwb_spouse_working_income`."""

CWB_NET_INCOME_LINE_7 = AmountKind.declare(CATALOG, "cwb_net_income_line_7")
"""Net income, Schedule 6 (5005-S6) line 7 "Net income from line 23600 of the return (or the amount
you would have entered if the instructions on line 23600 said "if negative, show in brackets")": the
Quebec T1 net income before its floor, so the kind is signed. Column 1 ("You") only."""

CWB_NET_INCOME_TOTAL_LINE_10 = AmountKind.declare(CATALOG, "cwb_net_income_total_line_10")
"""Total of net incomes, Schedule 6 (5005-S6) line 10 "Add lines 7 to 9.": line 7 plus line 9 (line
8, the net exempt income earned on a reserve, is not built). The form prints no floor, so the kind
is signed."""

CWB_NET_INCOME_LESS_UCCB_RDSP_LINE_12 = AmountKind.declare(
    CATALOG, "cwb_net_income_less_uccb_rdsp_line_12", non_negative=True
)
"""Net income less UCCB and RDSP, Schedule 6 (5005-S6) line 12 "Line 10 minus line 11 (if negative,
enter "0")": line 11 is the total of the UCCB and the RDSP income of the T1."""

CWB_SPOUSE_WORKING_INCOME = AmountKind.declare(
    CATALOG, "cwb_spouse_working_income", non_negative=True
)
"""Schedule 6 (5005-S6) line 5, column 2 "Your eligible spouse" (line 38108), working income ("Add
lines 1 to 4. Enter the result, even if it is "0". Working income"): an optional input, 0 when left
out."""

CWB_SPOUSE_WORKING_INCOME_LINE_5 = AmountKind.declare(
    CATALOG, "cwb_spouse_working_income_line_5", non_negative=True
)
"""Schedule 6 (5005-S6) line 5, column 2: the input (`ca-qc/cwb_spouse_working_income`) for a filer
with an eligible spouse, 0 for one without. Lines 6 and 14 read it."""

CWB_ELIGIBLE_SPOUSE_EXEMPT_INCOME_LINE_8 = AmountKind.declare(
    CATALOG, "cwb_eligible_spouse_exempt_income_line_8", non_negative=True
)
"""Schedule 6 (5005-S6) line 8, column 2: the input
(`ca-qc/cwb_spouse_tax_exempt_income_line_8`)
for a filer with an eligible spouse, 0 for one without."""

CWB_ELIGIBLE_SPOUSE_UCCB_AND_RDSP_REPAYMENT_LINE_9 = AmountKind.declare(
    CATALOG, "cwb_eligible_spouse_uccb_and_rdsp_repayment_line_9", non_negative=True
)
"""Schedule 6 (5005-S6) line 9, column 2: the input
(`ca-qc/cwb_spouse_uccb_and_rdsp_repayment_line_9`)
for a filer with an eligible spouse, 0 for one without."""

CWB_ELIGIBLE_SPOUSE_UCCB_AND_RDSP_INCOME_LINE_11 = AmountKind.declare(
    CATALOG, "cwb_eligible_spouse_uccb_and_rdsp_income_line_11", non_negative=True
)
"""Schedule 6 (5005-S6) line 11, column 2: the input
(`ca-qc/cwb_spouse_uccb_and_rdsp_income_line_11`)
for a filer with an eligible spouse, 0 for one without."""

CWB_SPOUSE_NET_INCOME_ENTERED_LINE_7 = AmountKind.declare(
    CATALOG, "cwb_spouse_net_income_entered_line_7"
)
"""Schedule 6 (5005-S6) line 7, column 2 as read from the partner's net income, before the test of
whether the filer had an eligible spouse. Signed. Not a line of the form."""

CWB_SPOUSE_TAX_EXEMPT_INCOME_LINE_8 = AmountKind.declare(
    CATALOG, "cwb_spouse_tax_exempt_income_line_8", non_negative=True
)
"""Schedule 6 (5005-S6) line 8, column 2 "Your eligible spouse" (line 38109): the total of net
exempt income earned on a reserve and the tax-exempt portion of any allowance received as an
emergency volunteer, an optional input, 0 when left out."""

CWB_SPOUSE_UCCB_AND_RDSP_REPAYMENT_LINE_9 = AmountKind.declare(
    CATALOG, "cwb_spouse_uccb_and_rdsp_repayment_line_9", non_negative=True
)
"""Schedule 6 (5005-S6) line 9, column 2 "Your eligible spouse": the total of the UCCB repayment and
the RDSP income repayment, an optional input, 0 when left out."""

CWB_SPOUSE_UCCB_AND_RDSP_INCOME_LINE_11 = AmountKind.declare(
    CATALOG, "cwb_spouse_uccb_and_rdsp_income_line_11", non_negative=True
)
"""Schedule 6 (5005-S6) line 11, column 2 "Your eligible spouse": the total of the UCCB and the RDSP
income, an optional input, 0 when left out."""

CWB_SPOUSE_NET_INCOME_LINE_7 = AmountKind.declare(CATALOG, "cwb_spouse_net_income_line_7")
"""Schedule 6 (5005-S6) line 7, column 2 "Your eligible spouse": the partner's net income Schedule 5
line 4 asks for (`ca/schedule_5.spouse_net_income_line_4_if_spouse`), the same figure, read as 0
when the filer gave none. Signed, as the form prints no floor."""

CWB_SPOUSE_NET_INCOME_TOTAL_LINE_10 = AmountKind.declare(
    CATALOG, "cwb_spouse_net_income_total_line_10"
)
"""Schedule 6 (5005-S6) line 10, column 2 "Your eligible spouse" ("Add lines 7 to 9."). Signed, as
the form prints no floor."""

CWB_SPOUSE_NET_INCOME_LESS_UCCB_RDSP_LINE_12 = AmountKind.declare(
    CATALOG, "cwb_spouse_net_income_less_uccb_rdsp_line_12", non_negative=True
)
"""Schedule 6 (5005-S6) line 12, column 2 "Your eligible spouse" (line 38110): "Line 10 minus line
11 (if negative, enter "0")"."""

CWB_SECONDARY_EARNER_YOU = AmountKind.declare(
    CATALOG, "cwb_secondary_earner_you", non_negative=True
)
"""Schedule 6 (5005-S6) line 14, the first printed amount: "whichever is less from column 1: amount
from line 5 or line 12". Not a line of the form."""

CWB_SECONDARY_EARNER_SPOUSE = AmountKind.declare(
    CATALOG, "cwb_secondary_earner_spouse", non_negative=True
)
"""Schedule 6 (5005-S6) line 14, the second printed amount: "whichever is less from column 2: amount
from line 5 or line 12". Not a line of the form."""

CWB_SPOUSE_WORKS_MORE = CountKind.declare(CATALOG, "cwb_spouse_works_more", non_negative=True)
"""Schedule 6 (5005-S6) line 14's test, "If your working income (line 5) is less than your eligible
spouse's working income": 1 when it is, else 0. Not a line of the form."""

CWB_SECONDARY_EARNER_LESSER = AmountKind.declare(
    CATALOG, "cwb_secondary_earner_lesser", non_negative=True
)
"""Schedule 6 (5005-S6) line 14 before its printed maximum: the column 1 amount when the filer's
working income is less than the eligible spouse's, else the column 2 amount. Not a line of the
form."""

CWB_SECONDARY_EARNER_EXEMPTION = AmountKind.declare(
    CATALOG, "cwb_secondary_earner_exemption", non_negative=True
)
"""Schedule 6 (5005-S6) line 14 "Secondary earner exemption (maximum $16,386)": the lesser of the
chosen column's line 5 and line 12, not above the printed maximum (a dataset figure). Line 15
subtracts it."""

CWB_FAMILY_WORKING_INCOME = AmountKind.declare(
    CATALOG, "cwb_family_working_income", non_negative=True
)
"""Family working income, Schedule 6 (5005-S6) line 6 "Add the amounts from line 5 in columns 1 and
2. Enter this amount on line 16. Family working income": line 5 of column 1 and line 5 of column 2
(`ca-qc/cwb_spouse_working_income`, 0 when left out)."""

CWB_FAMILY_NET_INCOME_LINE_13 = AmountKind.declare(
    CATALOG, "cwb_family_net_income_line_13", non_negative=True
)
"""Family net income, Schedule 6 (5005-S6) line 13 "Add the amounts from line 12 in columns 1 and 2.
If you had an eligible spouse, continue at line 14; if not, continue at line 15.": line 12 of column
1 and line 12 of column 2 (`ca-qc/cwb_spouse_net_income_less_uccb_rdsp_line_12`)."""

ADJUSTED_FAMILY_NET_INCOME = AmountKind.declare(CATALOG, "adjusted_family_net_income")
"""Adjusted family net income, Schedule 6 (5005-S6) line 15 "Line 13 minus line 14 Enter this amount
on line 23 and line 35. Adjusted family net income": line 13 less line 14 (secondary earner
exemption, `ca-qc/cwb_secondary_earner_exemption`). Signed: the form prints no "if negative, enter
0" on this line."""

CWB_BASE_AMOUNT = AmountKind.declare(CATALOG, "cwb_base_amount", non_negative=True)
"""Base amount, Schedule 6 (5005-S6) line 17 "If you had an eligible spouse or you had both an
eligible spouse and an eligible dependant, enter $3,600. If not, enter $2,400.": the printed $2,400
(the same with or without an eligible dependant when there is no spouse), a dataset figure, claimed
whole.

Line 17 chooses it, or the $3,600 (`ca-qc/cwb_base_amount_with_eligible_spouse`) when the filer had
an eligible spouse."""

CWB_BASE_AMOUNT_WITH_ELIGIBLE_SPOUSE = AmountKind.declare(
    CATALOG, "cwb_base_amount_with_eligible_spouse", non_negative=True
)
"""Base amount with an eligible spouse, Schedule 6 (5005-S6) line 17 "If you had an eligible spouse
or you had both an eligible spouse and an eligible dependant, enter $3,600. If not, enter $2,400.":
the printed $3,600, claimed whole, a dataset figure; line 17 chooses it when the filer had an
eligible spouse."""

CWB_BASE_AMOUNT_LINE_17 = AmountKind.declare(CATALOG, "cwb_base_amount_line_17", non_negative=True)
"""Base amount, Schedule 6 (5005-S6) line 17 "If you had an eligible spouse or you had both an
eligible spouse and an eligible dependant, enter $3,600. If not, enter $2,400.": the $3,600 when the
filer had an eligible spouse, else the $2,400."""

CWB_WORKING_INCOME_OVER_BASE_AMOUNT = AmountKind.declare(
    CATALOG, "cwb_working_income_over_base_amount", non_negative=True
)
"""Working income over the base amount, Schedule 6 (5005-S6) line 18 "Line 16 minus line 17 (if
negative, enter "0")": line 16 (a copy of line 6) less line 17, floored at zero."""

CWB_RATE = AmountKind.declare(CATALOG, "cwb_rate", non_negative=True)
"""Rate with no eligible dependant, Schedule 6 (5005-S6) line 19 "If you had an eligible dependant
but did not have an eligible spouse, enter 20%. If you had both an eligible spouse and an eligible
dependant, enter 23.9%. If not, enter 37.3%.": the printed 37.3%, read as a rate; line 19 chooses it
when the answer to line 38100 is no."""

CWB_RATE_WITH_ELIGIBLE_DEPENDANT = AmountKind.declare(
    CATALOG, "cwb_rate_with_eligible_dependant", non_negative=True
)
"""Rate with an eligible dependant, Schedule 6 (5005-S6) line 19 "If you had an eligible dependant
but did not have an eligible spouse, enter 20%. If you had both an eligible spouse and an eligible
dependant, enter 23.9%. If not, enter 37.3%.": the printed 20%, read as a rate; line 19 chooses it
when the answer to line 38100 is yes."""

CWB_RATE_LINE_19 = AmountKind.declare(CATALOG, "cwb_rate_line_19", non_negative=True)
"""Rate, Schedule 6 (5005-S6) line 19 "If you had an eligible dependant but did not have an eligible
spouse, enter 20%. If you had both an eligible spouse and an eligible dependant, enter 23.9%. If
not, enter 37.3%.": the rate of the filer's family status, chosen by the eligible spouse and the
checked answer of line 38100: 20% (dependant only), 23.9% (both), else 37.3%."""

CWB_RATE_WITH_ELIGIBLE_SPOUSE_AND_DEPENDANT = AmountKind.declare(
    CATALOG, "cwb_rate_with_eligible_spouse_and_dependant", non_negative=True
)
"""Rate with an eligible spouse and an eligible dependant, Schedule 6 (5005-S6) line 19 "If you had
an eligible dependant but did not have an eligible spouse, enter 20%. If you had both an eligible
spouse and an eligible dependant, enter 23.9%. If not, enter 37.3%.": the printed 23.9%, read as a
rate; line 19 chooses it when the filer had both."""

CWB_RATE_WITHOUT_ELIGIBLE_SPOUSE = AmountKind.declare(
    CATALOG, "cwb_rate_without_eligible_spouse", non_negative=True
)
"""Rate for a filer with no eligible spouse, Schedule 6 (5005-S6) line 19: the 20% when the checked
answer of line 38100 is yes, else the 37.3%; not a line of the form."""

CWB_RATE_WITH_ELIGIBLE_SPOUSE = AmountKind.declare(
    CATALOG, "cwb_rate_with_eligible_spouse", non_negative=True
)
"""Rate for a filer with an eligible spouse, Schedule 6 (5005-S6) line 19: the 23.9% when the
checked answer of line 38100 is yes, else the 37.3% ("If not"); not a line of the form."""

CWB_WORKING_INCOME_RATE_LINE_20 = AmountKind.declare(
    CATALOG, "cwb_working_income_rate_line_20", non_negative=True
)
"""Working income rate amount, Schedule 6 (5005-S6) line 20 "Line 18 multiplied by the percentage
from line 19": line 18 times the rate of line 19, to the cent."""

CWB_MAXIMUM = AmountKind.declare(CATALOG, "cwb_maximum", non_negative=True)
"""Maximum with no eligible dependant, Schedule 6 (5005-S6) line 21 "If you did not have an eligible
spouse or an eligible dependant, enter $3,812.06. If you had an eligible spouse but did not have an
eligible dependant, enter $5,943.38. If you had an eligible dependant but did not have an eligible
spouse, enter $2,044.00. If you had both an eligible spouse and an eligible dependant, enter
$3,808.23.": the printed $3,812.06, claimed whole, a dataset figure."""

CWB_MAXIMUM_WITH_ELIGIBLE_DEPENDANT = AmountKind.declare(
    CATALOG, "cwb_maximum_with_eligible_dependant", non_negative=True
)
"""Maximum with an eligible dependant, Schedule 6 (5005-S6) line 21 "If you did not have an eligible
spouse or an eligible dependant, enter $3,812.06. If you had an eligible spouse but did not have an
eligible dependant, enter $5,943.38. If you had an eligible dependant but did not have an eligible
spouse, enter $2,044.00. If you had both an eligible spouse and an eligible dependant, enter
$3,808.23.": the printed $2,044.00, claimed whole, a dataset figure."""

CWB_AGE_19_OR_OLDER = CountKind.declare(CATALOG, "cwb_age_19_or_older", non_negative=True)
"""Aged 19 or older at the end of the year as Schedule 6 (5005-S6) reads it ("You were, at the end
of the year, 19 years of age or older, or you resided with your spouse or common-law partner or your
child"): worked out in Schedule 6 from the checked year of birth (`ca-qc/cwb_birth_year`), residing
with the partner (`ca-qc/cwb_resided_with_partner`) and the eligible dependant
(`ca-qc/cwb_eligible_dependant`) or with their child (`ca-qc/cwb_resided_with_child_checked`): 1 or
0, blank when the year is blank. A filer under 19 passes only by residing with a partner, an
eligible dependant or their child. Not a line of the form."""

CWB_BIRTH_YEAR = CountKind.declare(CATALOG, "cwb_birth_year", non_negative=True)
"""The T1's checked year of birth (`ca/birth_year_checked`) taken from the export of
`ca/t1_lines_copied_by_provinces` by `core/first_record_count`, blank when the year is blank. Read
by the Schedule 6 (5005-S6) age test. Not a line of the form."""

CWB_PARENT_OF_A_CHILD = CountKind.declare(CATALOG, "cwb_parent_of_a_child", non_negative=True)
"""Was a parent of a child, as Schedule 6 reads it for "an eligible dependant": the T1's parent
answer (`ca/parent_of_a_child_checked`) taken by `core/first_record_count`, 1 or 0, never blank.
Read by the eligible dependant count. Not a line of the form."""

CWB_ELIGIBLE_DEPENDANT = CountKind.declare(CATALOG, "cwb_eligible_dependant", non_negative=True)
"""Had an eligible dependant as Schedule 6 (5005-S6) reads it ("An eligible dependant is a person
who ... was under 19 years of age and lived with you on December 31"; line 38100 "Do you have an
eligible dependant? 1 Yes or 2 No"): 1 only with a child (the parent answer
`ca-qc/cwb_parent_of_a_child`, or a partner's, custody and control or kinship child answer), a yes
on line 38100 (`ca-qc/cwb_eligible_dependant_checked_line_38100`) and none of the answers that rule
the dependant out, else 0, never blank. Not a line of the form."""

CWB_RESIDED_WITH_PARTNER = CountKind.declare(CATALOG, "cwb_resided_with_partner", non_negative=True)
"""Resided with your spouse or common-law partner, as Schedule 6 (5005-S6) reads it in its opening
conditions ("you resided with your spouse or common-law partner"): 1 only with a spouse or
common-law partner (`ca-qc/cwb_spouse_or_common_law_partner`) who did not die on or before June 30
(`ca-qc/cwb_partner_died_on_or_before_june_30_checked`) and from whom the filer was not separate and
apart for 90 days or more including December 31
(`ca-qc/cwb_partner_separate_and_apart_90_days_checked`) and not a partner who died after June 30
without the filer cohabiting on the date of death
(`ca-qc/cwb_partner_died_after_june_30_not_cohabiting_on_date_of_death_checked`), else 0, never
blank. Not a line of the form."""

AGE_18_OR_OLDER = CountKind.declare(CATALOG, "age_18_or_older", non_negative=True)
"""Aged 18 or older at the end of the year, or with a spouse or a child, worked out once from the
year of birth and the two optional answers (the work premium guide TP-1.G-V line 456 "Basic
requirements" and Schedule D eligibility requirements): 1 or 0, blank when the year is blank; not a
line of the form."""

CWB_MAXIMUM_CLAIM = AmountKind.declare(CATALOG, "cwb_maximum_claim", non_negative=True)
"""Maximum benefit claim for a filer with no eligible spouse, Schedule 6 (5005-S6) line 21 "If you
did not have an eligible spouse or an eligible dependant, enter $3,812.06. ... If you had an
eligible dependant but did not have an eligible spouse, enter $2,044.00. ...": the $2,044.00 when
the checked answer of line 38100 is yes, else the $3,812.06; not a line of the form."""

CWB_MAXIMUM_WITH_ELIGIBLE_SPOUSE = AmountKind.declare(
    CATALOG, "cwb_maximum_with_eligible_spouse", non_negative=True
)
"""Maximum with an eligible spouse and no eligible dependant, Schedule 6 (5005-S6) line 21 "... If
you had an eligible spouse but did not have an eligible dependant, enter $5,943.38. ...": the
printed $5,943.38, claimed whole, a dataset figure."""

CWB_MAXIMUM_WITH_ELIGIBLE_SPOUSE_AND_DEPENDANT = AmountKind.declare(
    CATALOG, "cwb_maximum_with_eligible_spouse_and_dependant", non_negative=True
)
"""Maximum with an eligible spouse and an eligible dependant, Schedule 6 (5005-S6) line 21 "... If
you had both an eligible spouse and an eligible dependant, enter $3,808.23.": the printed $3,808.23,
claimed whole, a dataset figure."""

CWB_MAXIMUM_CLAIM_WITH_ELIGIBLE_SPOUSE = AmountKind.declare(
    CATALOG, "cwb_maximum_claim_with_eligible_spouse", non_negative=True
)
"""Maximum benefit claim for a filer with an eligible spouse, Schedule 6 (5005-S6) line 21: the
$3,808.23 when the checked answer of line 38100 is yes, else the $5,943.38; not a line of the
form."""

CWB_MAXIMUM_CHOSEN = AmountKind.declare(CATALOG, "cwb_maximum_chosen", non_negative=True)
"""The figure line 21 prints for the filer: the claim with an eligible spouse
(`ca-qc/cwb_maximum_claim_with_eligible_spouse`) when the filer had one, else the claim without
(`ca-qc/cwb_maximum_claim`), before the aged 19 or older flag is applied; not a line of the form."""

CWB_MAXIMUM_LINE_21 = AmountKind.declare(CATALOG, "cwb_maximum_line_21", non_negative=True)
"""Maximum benefit, Schedule 6 (5005-S6) line 21 "If you did not have an eligible spouse or an
eligible dependant, enter $3,812.06. If you had an eligible spouse but did not have an eligible
dependant, enter $5,943.38. If you had an eligible dependant but did not have an eligible spouse,
enter $2,044.00. If you had both an eligible spouse and an eligible dependant, enter $3,808.23.":
the figure of the filer's family status (`ca-qc/cwb_maximum_chosen`) times the aged 19 or older
flag: 0.00 for a filer under 19."""

CWB_BASIC_BENEFIT_LINE_22 = AmountKind.declare(
    CATALOG, "cwb_basic_benefit_line_22", non_negative=True
)
"""Basic benefit, Schedule 6 (5005-S6) line 22 "Enter whichever is less: amount from line 20 or line
21.": the lesser of line 20 and line 21, the basic CWB before reduction."""

CWB_REDUCTION_THRESHOLD = AmountKind.declare(CATALOG, "cwb_reduction_threshold", non_negative=True)
"""Reduction threshold with no eligible dependant, Schedule 6 (5005-S6) line 24 "If you did not have
an eligible spouse or an eligible dependant, enter $14,170.05. If you had an eligible spouse but did
not have an eligible dependant, enter $21,787.19. If you had an eligible dependant but did not have
an eligible spouse, enter $14,341.56. If you had both an eligible spouse and an eligible dependant,
enter $22,007.75.": the printed $14,170.05, claimed whole, a dataset figure."""

CWB_REDUCTION_THRESHOLD_WITH_ELIGIBLE_DEPENDANT = AmountKind.declare(
    CATALOG, "cwb_reduction_threshold_with_eligible_dependant", non_negative=True
)
"""Reduction threshold with an eligible dependant, Schedule 6 (5005-S6) line 24 "If you did not have
an eligible spouse or an eligible dependant, enter $14,170.05. If you had an eligible spouse but did
not have an eligible dependant, enter $21,787.19. If you had an eligible dependant but did not have
an eligible spouse, enter $14,341.56. If you had both an eligible spouse and an eligible dependant,
enter $22,007.75.": the printed $14,341.56, claimed whole, a dataset figure."""

CWB_REDUCTION_THRESHOLD_LINE_24 = AmountKind.declare(
    CATALOG, "cwb_reduction_threshold_line_24", non_negative=True
)
"""Reduction threshold, Schedule 6 (5005-S6) line 24 "If you did not have an eligible spouse or an
eligible dependant, enter $14,170.05. If you had an eligible spouse but did not have an eligible
dependant, enter $21,787.19. If you had an eligible dependant but did not have an eligible spouse,
enter $14,341.56. If you had both an eligible spouse and an eligible dependant, enter $22,007.75.":
the figure of the filer's family status, chosen by the eligible spouse and the checked answer of
line 38100."""

CWB_REDUCTION_THRESHOLD_WITH_ELIGIBLE_SPOUSE = AmountKind.declare(
    CATALOG, "cwb_reduction_threshold_with_eligible_spouse", non_negative=True
)
"""Reduction threshold with an eligible spouse and no eligible dependant, Schedule 6 (5005-S6) line
24 "... If you had an eligible spouse but did not have an eligible dependant, enter $21,787.19.
...": the printed $21,787.19, claimed whole, a dataset figure."""

CWB_REDUCTION_THRESHOLD_WITH_ELIGIBLE_SPOUSE_AND_DEPENDANT = AmountKind.declare(
    CATALOG, "cwb_reduction_threshold_with_eligible_spouse_and_dependant", non_negative=True
)
"""Reduction threshold with an eligible spouse and an eligible dependant, Schedule 6 (5005-S6) line
24 "... If you had both an eligible spouse and an eligible dependant, enter $22,007.75.": the
printed $22,007.75, claimed whole, a dataset figure."""

CWB_REDUCTION_THRESHOLD_WITHOUT_ELIGIBLE_SPOUSE = AmountKind.declare(
    CATALOG, "cwb_reduction_threshold_without_eligible_spouse", non_negative=True
)
"""Reduction threshold for a filer with no eligible spouse, Schedule 6 (5005-S6) line 24: the
$14,341.56 when the checked answer of line 38100 is yes, else the $14,170.05; not a line of the
form."""

CWB_REDUCTION_THRESHOLD_FOR_ELIGIBLE_SPOUSE = AmountKind.declare(
    CATALOG, "cwb_reduction_threshold_for_eligible_spouse", non_negative=True
)
"""Reduction threshold for a filer with an eligible spouse, Schedule 6 (5005-S6) line 24: the
$22,007.75 when the checked answer of line 38100 is yes, else the $21,787.19; not a line of the
form."""

CWB_NET_INCOME_OVER_BASE_AMOUNT = AmountKind.declare(
    CATALOG, "cwb_net_income_over_base_amount", non_negative=True
)
"""Net income over the threshold, Schedule 6 (5005-S6) line 25 "Line 23 minus line 24 (if negative,
enter "0")": line 23 (a copy of line 15) less line 24, floored at zero."""

CWB_REDUCTION_LINE_27 = AmountKind.declare(CATALOG, "cwb_reduction_line_27", non_negative=True)
"""Reduction, Schedule 6 (5005-S6) line 27 "Line 25 multiplied by the percentage from line 26": line
25 times the 20% of line 26, to the cent."""

CWB_FILER_NOT_RESIDENT_THROUGHOUT_YEAR = CountKind.declare(
    CATALOG, "cwb_filer_not_resident_throughout_year", non_negative=True
)
"""Not a resident of Canada throughout the year, Schedule 6 (5005-S6): a condition on the filer's
own claim ("You cannot claim the CWB if any of the following conditions apply to you"). 1 for
yes, which means the filer cannot claim the benefit, 0 for no, read as 0 when the caller gives
none. Not a line of the form."""

CWB_FILER_NOT_RESIDENT_THROUGHOUT_YEAR_CHECKED = CountKind.declare(
    CATALOG, "cwb_filer_not_resident_throughout_year_checked", non_negative=True
)
"""Not a resident of Canada throughout the year, checked, Schedule 6 (5005-S6): the answer,
refused above 1 so that it cannot be answered twice. Not a line of the form."""

CWB_FILER_FULL_TIME_STUDENT_MORE_THAN_13_WEEKS = CountKind.declare(
    CATALOG, "cwb_filer_full_time_student_more_than_13_weeks", non_negative=True
)
"""Full-time student for more than 13 weeks, Schedule 6 (5005-S6): the printed condition on the
filer ("enrolled as a full-time student at a designated educational institution for a total of
more than 13 weeks in the year, unless ... an eligible dependant at the end of the year"). 1 for
yes, 0 for no, read as 0 when the caller gives none. The exclusion applies only without an
eligible dependant (`ca-qc/cwb_eligible_dependant`). Not a line of the form."""

CWB_FILER_FULL_TIME_STUDENT_MORE_THAN_13_WEEKS_CHECKED = CountKind.declare(
    CATALOG, "cwb_filer_full_time_student_more_than_13_weeks_checked", non_negative=True
)
"""Full-time student for more than 13 weeks, checked, Schedule 6 (5005-S6): the answer, refused
above 1 so that it cannot be answered twice. Not a line of the form."""

CWB_FILER_CONFINED_90_DAYS = CountKind.declare(
    CATALOG, "cwb_filer_confined_90_days", non_negative=True
)
"""Confined to a prison or similar institution for 90 days or more, Schedule 6 (5005-S6): a
condition on the filer's own claim ("You cannot claim the CWB if any of the following
conditions apply to you"). 1 for yes, which means the filer cannot claim the benefit, 0 for
no, read as 0 when the caller gives none. Not a line of the form."""

CWB_FILER_CONFINED_90_DAYS_CHECKED = CountKind.declare(
    CATALOG, "cwb_filer_confined_90_days_checked", non_negative=True
)
"""Confined to a prison or similar institution for 90 days or more, checked, Schedule 6
(5005-S6): the answer, refused above 1 so that it cannot be answered twice. Not a line of the
form."""

CWB_FILER_EXEMPT_FROM_INCOME_TAX = CountKind.declare(
    CATALOG, "cwb_filer_exempt_from_income_tax", non_negative=True
)
"""Exempt from income tax in Canada (diplomat or family member), Schedule 6 (5005-S6): a
condition on the filer's own claim ("You cannot claim the CWB if any of the following
conditions apply to you"). 1 for yes, which means the filer cannot claim the benefit, 0 for
no, read as 0 when the caller gives none. Not a line of the form."""

CWB_FILER_EXEMPT_FROM_INCOME_TAX_CHECKED = CountKind.declare(
    CATALOG, "cwb_filer_exempt_from_income_tax_checked", non_negative=True
)
"""Exempt from income tax in Canada (diplomat or family member), checked, Schedule 6 (5005-S6):
the answer, refused above 1 so that it cannot be answered twice. Not a line of the form."""

CWB_FILER_DIED_ON_OR_BEFORE_JUNE_30 = CountKind.declare(
    CATALOG, "cwb_filer_died_on_or_before_june_30", non_negative=True
)
"""Died on or before June 30, Schedule 6 (5005-S6): a condition on the filer's own claim ("You
cannot claim the CWB if any of the following conditions apply to you"). 1 for yes, which means
the filer cannot claim the benefit, 0 for no, read as 0 when the caller gives none. Not a line
of the form."""

CWB_FILER_DIED_ON_OR_BEFORE_JUNE_30_CHECKED = CountKind.declare(
    CATALOG, "cwb_filer_died_on_or_before_june_30_checked", non_negative=True
)
"""Died on or before June 30, checked, Schedule 6 (5005-S6): the answer, refused above 1 so that
it cannot be answered twice. Not a line of the form."""

CWB_BENEFIT_BEFORE_FILER_CONDITIONS = AmountKind.declare(
    CATALOG, "cwb_benefit_before_filer_conditions", non_negative=True
)
"""Schedule 6 (5005-S6) line 22 less line 27, floored at zero, before the filer's own conditions
(`ca-qc/cwb_filer_meets_conditions`) are applied; line 28 is this amount times that count. Not
a line of the form."""

CWB_FILER_MEETS_CONDITIONS = CountKind.declare(
    CATALOG, "cwb_filer_meets_conditions", non_negative=True
)
"""Met the conditions to claim the Canada workers benefit, Schedule 6 (5005-S6): 1 when none of
the five failed-condition answers (`ca-qc/cwb_filer_not_resident_throughout_year_checked` and
the four others declared above) is yes, else 0, never blank. Line 28 is the line 22 less line
27 amount times it; not a line of the form."""

CWB_BENEFIT_LINE_28 = AmountKind.declare(CATALOG, "cwb_benefit_line_28", non_negative=True)
"""Canada workers benefit, Schedule 6 (5005-S6) line 28 "Line 22 minus line 27 (if negative, enter
"0") If you are not completing Step 3, enter this amount on line 45300 of your return.": line 22
less line 27, floored at zero; T1 line 45300 reads it."""

SCHEDULE_P_DESIGNATED_CHILD_LINE_50 = CountKind.declare(
    CATALOG, "schedule_p_designated_child_line_50", non_negative=True
)
"""Designated dependent child answer, Schedule P Part B line 50 "Information about a designated
dependent child. If applicable, enter the last name and first name of the designated dependent child
(see the definition at line 456 in the guide)": the number of designated children, 1 for yes and 0
for no, read as 0 (no child designated) when the caller gives no answer. The child's name and social
insurance number are not taken.

It is not the 5005-S6 eligible dependant (line 38100) nor the Schedule K dependent child count: the
sets of children differ."""

SCHEDULE_P_DESIGNATED_CHILD_CHECKED_LINE_50 = CountKind.declare(
    CATALOG, "schedule_p_designated_child_checked_line_50", non_negative=True
)
"""Designated dependent child answer, checked, Schedule P Part B line 50 "Information about a
designated dependent child.": the answer, refused above 1 so that it cannot be answered twice. Line
74 chooses by it."""

SCHEDULE_P_WORK_PREMIUM_RATE_NO_DESIGNATED_CHILD = AmountKind.declare(
    CATALOG, "schedule_p_work_premium_rate_no_designated_child", non_negative=True
)
"""Work premium rate with no designated child, Schedule P line 74 "If you designated a child on line
50, enter 30%. Otherwise, enter 11.6%.": the printed 11.6%, read as a rate; line 74 chooses it when
the checked answer of line 50 is no."""

SCHEDULE_P_WORK_PREMIUM_RATE_DESIGNATED_CHILD = AmountKind.declare(
    CATALOG, "schedule_p_work_premium_rate_designated_child", non_negative=True
)
"""Work premium rate with a designated child, Schedule P line 74 "If you designated a child on line
50, enter 30%. Otherwise, enter 11.6%.": the printed 30%, read as a rate; line 74 chooses it when
the checked answer of line 50 is yes."""

SCHEDULE_P_WORK_PREMIUM_RATE_LINE_74 = AmountKind.declare(
    CATALOG, "schedule_p_work_premium_rate_line_74", non_negative=True
)
"""Work premium rate, Schedule P Part E, section 2, line 74 "If you designated a child on line 50,
enter 30%. Otherwise, enter 11.6%.": the 30% when the checked answer of line 50 is yes, else the
11.6%. Line 76 multiplies line 72 by it."""

SCHEDULE_P_SPOUSE_ON_DECEMBER_31 = CountKind.declare(
    CATALOG, "schedule_p_spouse_on_december_31", non_negative=True
)
"""Had a spouse on December 31, as Schedule P reads it (the "Your spouse on December 31, 2025"
column and Part E, section 1 "Individual with a spouse on December 31, 2025"): the T1 identification
form's checked answer to the spouse or common-law partner on December 31 question
(`ca-qc/t1_birth_year.spouse_or_common_law_partner_on_december_31_checked`), taken by
`core/first_record_count`: 1 or 0, never blank because that answer reads as 0 when left out. The
spouse lines and Part E choose by it; not a line of the form."""

SCHEDULE_P_SPOUSE_LINE_30 = AmountKind.declare(CATALOG, "schedule_p_spouse_line_30")
"""Schedule P line 30, "Amount from line 101 of your return, plus the amount from line 105 if it is
positive, minus the amount from box 211 of your RL-1 slip", column "Your spouse on December 31,
2025": the figure of the spouse's return, as the caller gives it; blank when the caller has none,
and the lines that add or subtract it read it as 0."""

SCHEDULE_P_SPOUSE_LINE_32 = AmountKind.declare(CATALOG, "schedule_p_spouse_line_32")
"""Schedule P line 32, "Amount from line 107 of the return", column "Your spouse on December 31,
2025": the spouse's line 107, as the caller gives it; blank when the caller has none, and the lines
that add or subtract it read it as 0."""

SCHEDULE_P_SPOUSE_LINE_33 = AmountKind.declare(CATALOG, "schedule_p_spouse_line_33")
"""Schedule P line 33, "Net amount of research grants", column "Your spouse on December 31, 2025":
the spouse's net research grants, as the caller gives it; blank when the caller has none, and the
lines that add or subtract it read it as 0."""

SCHEDULE_P_SPOUSE_LINE_34 = AmountKind.declare(
    CATALOG, "schedule_p_spouse_line_34", non_negative=True
)
"""Schedule P line 34, "Total of lines 22 through 26.1 of Schedule L. Do not include losses.",
column "Your spouse on December 31, 2025": the spouse's figure, as the caller gives it; blank when
the caller has none, and the lines that add or subtract it read it as 0."""

SCHEDULE_P_SPOUSE_LINE_35 = AmountKind.declare(CATALOG, "schedule_p_spouse_line_35")
"""Schedule P line 35, "Wage Earner Protection Program (WEPP) payments", column "Your spouse on
December 31, 2025": the spouse's payments, as the caller gives it; blank when the caller has none,
and the lines that add or subtract it read it as 0."""

SCHEDULE_P_SPOUSE_LINE_42 = AmountKind.declare(
    CATALOG, "schedule_p_spouse_line_42", non_negative=True
)
"""Schedule P line 42, "Amount included in one of the above sources of income and entitling you to a
deduction on line 293 of your return", column "Your spouse on December 31, 2025": the spouse's
amount, as the caller gives it; blank when the caller has none, and the lines that add or subtract
it read it as 0."""

SCHEDULE_P_SPOUSE_LINE_38 = AmountKind.declare(CATALOG, "schedule_p_spouse_line_38")
"""Schedule P line 38, "Add lines 10 through 15 and, if applicable, lines 30 through 35", column
"Your spouse on December 31, 2025": the sum of lines 30, 32, 33, 34 and 35, rounded half-up to the
cent."""

SCHEDULE_P_SPOUSE_WORK_INCOME_ENTERED_LINE_49 = AmountKind.declare(
    CATALOG, "schedule_p_spouse_work_income_entered_line_49"
)
"""Schedule P line 49, "Subtract line 22 from line 18 and, if applicable, subtract line 42 from line
38. Work income", column "Your spouse on December 31, 2025": line 38 less line 42, rounded half-up
to the cent. The form prints no floor. Counted only for a filer who had a spouse
(`ca-qc/schedule_p_spouse_work_income_line_49`)."""

SCHEDULE_P_SPOUSE_WORK_INCOME_LINE_49 = AmountKind.declare(
    CATALOG, "schedule_p_spouse_work_income_line_49"
)
"""Schedule P line 49, "Work income", column "Your spouse on December 31, 2025": the spouse's work
income for a filer who had a spouse on December 31, 0 for one without, rounded half-up to the cent.
Signed. Not a line of the form."""

SCHEDULE_P_SPOUSE_NET_INCOME_ENTERED_LINE_53 = AmountKind.declare(
    CATALOG, "schedule_p_spouse_net_income_entered_line_53"
)
"""Schedule P line 53, "Amount from line 275 of your spouse's return (spouse on December 31, 2025)",
before the spouse answer is counted: the spouse's line 275 Schedule B owns
(`ca-qc/spouse_line_275`), signed as typed (the next step reads a negative figure as 0). Not a line
of the form."""

SCHEDULE_P_SPOUSE_NET_INCOME_LINE_53_NOT_BELOW_ZERO = AmountKind.declare(
    CATALOG, "schedule_p_spouse_net_income_line_53_not_below_zero", non_negative=True
)
"""The entered figure of line 53 (`schedule_p_spouse_net_income_entered_line_53`) with a negative
one taken as 0, as line 275 of TP-1 never prints below zero. Not a line of the form."""

SCHEDULE_P_SPOUSE_NET_INCOME_LINE_53 = AmountKind.declare(
    CATALOG, "schedule_p_spouse_net_income_line_53"
)
"""Schedule P line 53, "Amount from line 275 of your spouse's return (spouse on December 31, 2025)":
the partner's net income for a filer who had a spouse on December 31, 0 for one without, rounded
half-up to the cent, from the partner's figure with a loss read as 0."""

SCHEDULE_P_FAMILY_INCOME_LINE_54 = AmountKind.declare(CATALOG, "schedule_p_family_income_line_54")
"""Schedule P Part C line 54, "Add lines 52 and 53", "Family income", rounded half-up to the cent.
Line 53 reads a partner's loss as 0."""

SCHEDULE_P_WITH_SPOUSE_LINE_64 = AmountKind.declare(CATALOG, "schedule_p_with_spouse_line_64")
"""Schedule P Part E, section 1 "Individual with a spouse on December 31, 2025", column 1 "Work
premium", line 64, "Add lines 29 and 49": the work income of the filer and of the spouse, rounded
half-up to the cent. Signed, as line 29 prints no floor."""

SCHEDULE_P_WITH_SPOUSE_INCOME_CEILING_LINE_66 = AmountKind.declare(
    CATALOG, "schedule_p_with_spouse_income_ceiling_line_66", non_negative=True
)
"""Schedule P Part E, section 1 "Individual with a spouse on December 31, 2025", column 1 "Work
premium", line 66: the printed 19,534, claimed whole."""

SCHEDULE_P_WITH_SPOUSE_INCOME_LINE_68 = AmountKind.declare(
    CATALOG, "schedule_p_with_spouse_income_line_68"
)
"""Schedule P Part E, section 1 "Individual with a spouse on December 31, 2025", column 1 "Work
premium", line 68, "Amount from line 64 or line 66, whichever is less": the work income of line 64
up to 19,534."""

SCHEDULE_P_WITH_SPOUSE_EXEMPT_AMOUNT_LINE_70 = AmountKind.declare(
    CATALOG, "schedule_p_with_spouse_exempt_amount_line_70", non_negative=True
)
"""Schedule P Part E, section 1 "Individual with a spouse on December 31, 2025", column 1 "Work
premium", line 70: the printed 3,600, claimed whole."""

SCHEDULE_P_WITH_SPOUSE_INCOME_OVER_EXEMPT_LINE_72 = AmountKind.declare(
    CATALOG, "schedule_p_with_spouse_income_over_exempt_line_72", non_negative=True
)
"""Schedule P Part E, section 1 "Individual with a spouse on December 31, 2025", column 1 "Work
premium", line 72, "Subtract line 70 from line 68. If the result is negative, enter 0", rounded
half-up to the cent."""

SCHEDULE_P_WORK_PREMIUM_RATE_DESIGNATED_CHILD_WITH_SPOUSE = AmountKind.declare(
    CATALOG, "schedule_p_work_premium_rate_designated_child_with_spouse", non_negative=True
)
"""Work premium rate with a spouse and a designated child, Schedule P Part E, section 1, line 74 "If
you designated a child on line 50, enter 25%. Otherwise, enter 11.6%.": the printed 25%, read as a
rate; line 74 chooses it when the checked answer of line 50 is yes."""

SCHEDULE_P_WITH_SPOUSE_RATE_LINE_74 = AmountKind.declare(
    CATALOG, "schedule_p_with_spouse_rate_line_74", non_negative=True
)
"""Schedule P Part E, section 1 "Individual with a spouse on December 31, 2025", column 1 "Work
premium", line 74 "If you designated a child on line 50, enter 25%. Otherwise, enter 11.6%.": the
25% when the checked answer of line 50 is yes, else the 11.6%
(`ca-qc/schedule_p_work_premium_rate_no_designated_child`). Line 76 multiplies line 72 by it."""

SCHEDULE_P_WITH_SPOUSE_BEFORE_REDUCTION_LINE_76 = AmountKind.declare(
    CATALOG, "schedule_p_with_spouse_before_reduction_line_76", non_negative=True
)
"""Schedule P Part E, section 1 "Individual with a spouse on December 31, 2025", column 1 "Work
premium", line 76, "Multiply line 72 by line 74 or line 75 (as applicable)": the work premium before
the family-income reduction, rounded half-up to the cent."""

SCHEDULE_P_WITH_SPOUSE_REDUCTION_THRESHOLD_LINE_80 = AmountKind.declare(
    CATALOG, "schedule_p_with_spouse_reduction_threshold_line_80", non_negative=True
)
"""Schedule P Part E, section 1 "Individual with a spouse on December 31, 2025", column 1 "Work
premium", line 80: the printed 19,534, claimed whole."""

SCHEDULE_P_WITH_SPOUSE_FAMILY_INCOME_OVER_THRESHOLD_LINE_82 = AmountKind.declare(
    CATALOG, "schedule_p_with_spouse_family_income_over_threshold_line_82", non_negative=True
)
"""Schedule P Part E, section 1 "Individual with a spouse on December 31, 2025", column 1 "Work
premium", line 82, "Subtract line 80 from line 78. If the result is negative, enter 0", rounded
half-up to the cent. Line 78 is "Amount from line 54", a copy with no step."""

SCHEDULE_P_WITH_SPOUSE_REDUCTION_LINE_83 = AmountKind.declare(
    CATALOG, "schedule_p_with_spouse_reduction_line_83", non_negative=True
)
"""Schedule P Part E, section 1 "Individual with a spouse on December 31, 2025", column 1 "Work
premium", line 83, "Multiply line 82 by 10%": the reduction of the work premium by family income,
rounded half-up to the cent."""

SCHEDULE_P_WITH_SPOUSE_LINE_84 = AmountKind.declare(
    CATALOG, "schedule_p_with_spouse_line_84", non_negative=True
)
"""Schedule P Part E, section 1 "Individual with a spouse on December 31, 2025", column 1 "Work
premium", line 84, "Subtract line 83 from line 76. If the result is negative, enter 0", the work
premium after the reduction, rounded half-up to the cent. Line 85 ("Amount from line 84 in column 1
or column 2, whichever is greater") is this figure, as column 2 is left out."""

SCHEDULE_P_SPOUSE_LINE_89_LINE_86 = AmountKind.declare(
    CATALOG, "schedule_p_spouse_line_89_line_86", non_negative=True
)
"""Schedule P Part E, section 1, line 86, "Amount on line 89 of your spouse's Schedule P (spouse on
December 31, 2025)", as the caller gives it: a figure of the spouse's return, so an optional input;
blank when the caller has none, and line 87 reads it as 0."""

SCHEDULE_P_WITH_SPOUSE_LINE_87 = AmountKind.declare(CATALOG, "schedule_p_with_spouse_line_87")
"""Schedule P Part E, section 1 "Individual with a spouse on December 31, 2025", column 1 "Work
premium", line 87, "Subtract line 86 from line 85. Carry the result to line 89 below.", rounded
half-up to the cent. The form prints no floor."""

SCHEDULE_P_WORK_PREMIUM_LINE_89 = AmountKind.declare(CATALOG, "schedule_p_work_premium_line_89")
"""Schedule P Part F line 89, "Amount from line 87": line 87 of Part E, section 1 for a filer who
had a spouse on December 31, else line 87 of section 2 (`ca-qc/schedule_p_work_premium_line_87`)."""

EI_OVERPAYMENT_LINE_157 = AmountKind.declare(CATALOG, "ei_overpayment_line_157", non_negative=True)
"""Employment insurance (EI) overpayment, 5005-R line 157 and line 45000: the T2204 line 15 amount
(0 when line 15 is not more than $1), read from the T2204 export by one core/record_total
(`t1_tax_and_credits_line_45000.yaml`); line 159 reads it."""

NET_EI_OVERPAYMENT_LINE_159 = AmountKind.declare(
    CATALOG, "net_ei_overpayment_line_159", non_negative=True
)
"""Net EI overpayment, 5005-R line 159 and line 45100 "Line 157 minus line 158 (if negative, enter
"0") =": line 157 less line 158 (a copy of line 92, a blank read as 0), not below zero from one
core/subtract_not_below_zero (`t1_tax_and_credits_line_45100.yaml`); the total credits of line 171
add it."""

REFUNDABLE_MEDICAL_EXPENSE_SUPPLEMENT_LINE_160 = AmountKind.declare(
    CATALOG, "refundable_medical_expense_supplement_line_160", non_negative=True
)
"""Refundable medical expense supplement, 5005-R line 160 and line 45200: an optional input a
salary-only caller does not give; the sum on line 171 takes a blank as 0
(`t1_tax_and_credits_line_45200_inputs.yaml`)."""

CANADA_TRAINING_CREDIT_LINE_162 = AmountKind.declare(
    CATALOG, "canada_training_credit_line_162", non_negative=True
)
"""Canada training credit (CTC), 5005-R line 162 and line 45350: an optional input a salary-only
caller does not give; the sum on line 171 takes a blank as 0
(`t1_tax_and_credits_line_45350_inputs.yaml`)."""

MULTIGENERATIONAL_HOME_RENOVATION_CREDIT_LINE_163 = AmountKind.declare(
    CATALOG, "multigenerational_home_renovation_credit_line_163", non_negative=True
)
"""Multigenerational home renovation tax credit (MHRTC), 5005-R line 163 and line 45355: an optional
input a salary-only caller does not give; the sum on line 171 takes a blank as 0
(`t1_tax_and_credits_line_45355_inputs.yaml`)."""

INVESTMENT_TAX_CREDIT_REFUND_LINE_164 = AmountKind.declare(
    CATALOG, "investment_tax_credit_refund_line_164", non_negative=True
)
"""Refund of investment tax credit, 5005-R line 164 and line 45400: an optional input a salary-only
caller does not give; the sum on line 171 takes a blank as 0
(`t1_tax_and_credits_line_45400_inputs.yaml`)."""

PART_XII_2_TAX_CREDIT_LINE_165 = AmountKind.declare(
    CATALOG, "part_xii_2_tax_credit_line_165", non_negative=True
)
"""Part XII.2 tax credit, 5005-R line 165 and line 45600: an optional input a salary-only caller
does not give; the sum on line 171 takes a blank as 0
(`t1_tax_and_credits_line_45600_inputs.yaml`)."""

GST_HST_REBATE_LINE_166 = AmountKind.declare(CATALOG, "gst_hst_rebate_line_166", non_negative=True)
"""Employee and partner GST/HST rebate, 5005-R line 166 and line 45700: an optional input a
salary-only caller does not give; the sum on line 171 takes a blank as 0
(`t1_tax_and_credits_line_45700_inputs.yaml`)."""

T1_LINE_46800 = AmountKind.declare(CATALOG, "t1_line_46800", non_negative=True)
"""5005-R line 167 and line 46800, educator supplies expenses, before the maximum: an optional
input, "0" when left out (`t1_tax_and_credits_line_46900_inputs.yaml`)."""

EDUCATOR_SUPPLIES_COUNTED_LINE_167 = AmountKind.declare(
    CATALOG, "educator_supplies_counted_line_167", non_negative=True
)
"""Educator supplies expenses that count, 5005-R line 167 "Supplies expenses (maximum $1,000)
Line 46800": line 46800 held at the printed $1,000, which sits before the 25%, so it caps the
supplies and not the credit (`t1_tax_and_credits_line_46900.yaml`)."""

ELIGIBLE_EDUCATOR_CREDIT_LINE_167 = AmountKind.declare(
    CATALOG, "eligible_educator_credit_line_167", non_negative=True
)
"""Eligible educator school supply tax credit, 5005-R line 167 and line 46900 "Supplies expenses
(maximum $1,000) Line 46800 multiplied by 25% =": the supplies that count at 25%, one
core/apply_rate (`t1_tax_and_credits_line_46900.yaml`); the sum on line 171 takes a blank as 0."""

JOURNALISM_LABOUR_CREDIT_LINE_168 = AmountKind.declare(
    CATALOG, "journalism_labour_credit_line_168", non_negative=True
)
"""Canadian journalism labour tax credit, 5005-R line 168 and line 47555: an optional input a
salary-only caller does not give; the sum on line 171 takes a blank as 0
(`t1_tax_and_credits_line_47555_inputs.yaml`)."""

FUEL_CHARGE_FARMERS_CREDIT_LINE_169 = AmountKind.declare(
    CATALOG, "fuel_charge_farmers_credit_line_169", non_negative=True
)
"""Return of fuel charge proceeds to farmers tax credit, 5005-R line 169 and line 47556: an optional
input a salary-only caller does not give; the sum on line 171 takes a blank as 0
(`t1_tax_and_credits_line_47556_inputs.yaml`)."""

TAX_PAID_BY_INSTALMENTS_LINE_170 = AmountKind.declare(
    CATALOG, "tax_paid_by_instalments_line_170", non_negative=True
)
"""Tax paid by instalments, 5005-R line 170 and line 47600: an optional input a salary-only caller
does not give; the sum on line 171 takes a blank as 0
(`t1_tax_and_credits_line_47600_inputs.yaml`)."""

CWB_LINE_161 = AmountKind.declare(CATALOG, "cwb_line_161", non_negative=True)
"""Canada workers benefit (CWB), 5005-R line 161 and line 45300 "(complete Schedule 6)": Schedule 6
line 28, read from the Schedule 6 export by one core/record_total
(`t1_tax_and_credits_line_45300.yaml`); the total credits of line 171 add it, and the Quebec return
summary reads it."""

TOTAL_CREDITS_LINE_171 = AmountKind.declare(CATALOG, "total_credits_line_171")
"""Total credits, 5005-R line 171 and line 48200 "Add lines 155, 156, and 159 to 170. Total credits
=": the refundable Quebec abatement (line 156), the net EI overpayment (line 159) and the Canada
workers benefit (line 161) plus the optional lines 155, 160 and 162 to 170 (each blank read as 0),
from core/sum steps (`t1_tax_and_credits_line_48200.yaml`); line 172 reads it.
Signed, as the line prints no floor."""

TOTAL_CREDITS_LINES_155_TO_161_SUBTOTAL = AmountKind.declare(
    CATALOG, "total_credits_lines_155_to_161_subtotal"
)
"""Unprinted subtotal of the first parts of 5005-R line 171, so that the sentence of the line stays
short: lines 155, 156 and 159 to 161 added up."""

TOTAL_CREDITS_LINES_162_TO_170_SUBTOTAL = AmountKind.declare(
    CATALOG, "total_credits_lines_162_to_170_subtotal"
)
"""Unprinted subtotal of the last parts of 5005-R line 171, so that the sentence of the line stays
short: lines 162 to 170 added up."""

REFUND_OR_BALANCE_OWING_LINE_172 = AmountKind.declare(CATALOG, "refund_or_balance_owing_line_172")
"""Refund or balance owing, 5005-R line 172 "Line 152 minus line 171 ... Refund or balance owing =":
line 152 (a copy of line 151) less the total credits of line 171 from one core/subtract
(`t1_tax_and_credits_line_172.yaml`). Signed, as the line prints no floor: negative is a refund
(line 48400), positive a balance owing (line 48500); the Quebec return summary reads it."""

TAXABLE_INCOME = AmountKind.declare(CATALOG, "taxable_income", non_negative=True)
"""Taxable income, 5005-R line 70 and line 26000 "Line 58 minus line 69 (if negative, enter "0")
Taxable income =": net income (line 58, a copy of line 57) less the deductions from net income (line
69, an optional input read as 0), not below zero. Produced by one core/subtract_not_below_zero
(`t1_taxable_income_line_26000.yaml`); the federal bracket columns (line 71 onward) start from
it."""

TP1_SCHEDULE_F_LOWER_BOUND_LINE_77 = AmountKind.declare(
    CATALOG, "tp1_schedule_f_lower_bound_line_77", non_negative=True
)
"""Schedule F line 77, the printed lower bound of the column that line 76 falls in (each column
prints 18,130.00 under "If $63,060 or less" and 63,060.00 under "If more than $63,060"); blank
when line 76 is $18,130 or less, because Part B is then not completed."""

TP1_SCHEDULE_F_INCOME_OVER_LOWER_BOUND_LINE_78 = AmountKind.declare(
    CATALOG, "tp1_schedule_f_income_over_lower_bound_line_78", non_negative=True
)
"""Schedule F line 78, "Subtract line 77 from line 76. If the result is negative, enter 0": the
part of line 76 over the column's lower bound; blank when line 77 is blank."""

TP1_SCHEDULE_F_COLUMN_RATE = AmountKind.declare(
    CATALOG, "tp1_schedule_f_column_rate", non_negative=True
)
"""Schedule F, Part B, the row "x 1%" below line 78 (the form gives it no line number): the printed
rate of the column that line 76 falls in; blank for a line 76 of $18,130 or less."""

TP1_SCHEDULE_F_CONTRIBUTION_ON_EXCESS_LINE_80 = AmountKind.declare(
    CATALOG, "tp1_schedule_f_contribution_on_excess_line_80", non_negative=True
)
"""Schedule F line 80, "Multiply line 78 by 1%": line 78 times the column's rate, rounded half-up to
the cent; blank when line 78 or the rate is blank."""

TP1_SCHEDULE_F_COLUMN_CONSTANT_LINE_81 = AmountKind.declare(
    CATALOG, "tp1_schedule_f_column_constant_line_81", non_negative=True
)
"""Schedule F line 81, "+ 81 0 00 | 150 00": the printed constant of the column that line 76 falls
in (0.00 and 150.00); blank for a line 76 of $18,130 or less."""

TP1_SCHEDULE_F_CONTRIBUTION_BEFORE_MAXIMUM = AmountKind.declare(
    CATALOG, "tp1_schedule_f_contribution_before_maximum", non_negative=True
)
"""Schedule F line 82, "Add lines 80 and 81", before its maximum is applied: the sum of the two
lines, each read as 0 when blank. Not printed on its own, so it is engine-internal."""

TP1_SCHEDULE_F_COLUMN_MAXIMUM = AmountKind.declare(
    CATALOG, "tp1_schedule_f_column_maximum", non_negative=True
)
"""Schedule F line 82, "Maximum: $150 | Maximum: $1,000": the printed maximum of the column that
line 76 falls in; blank for a line 76 of $18,130 or less."""

TP1_SCHEDULE_F_CONTRIBUTION_LINE_82 = AmountKind.declare(
    CATALOG, "tp1_schedule_f_contribution_line_82", non_negative=True
)
"""Schedule F line 82, "Contribution to the health services fund", carried to TP-1 line 446: the
lesser of lines 80 plus 81 and the column's maximum; 0.00 when Part B is not completed."""

SCHEDULE_B_LINE_10 = AmountKind.declare(CATALOG, "schedule_b_line_10", non_negative=True)
"""Schedule B (TP-1.D.B-V) Part A line 10, "Amount from line 275 of your return": the net income of
the TP-1 net income form, read from its export. Produced by one core/record_total
(`schedule_b_line_10.yaml`)."""

SPOUSE_NET_INCOME_LINE_275 = AmountKind.declare(CATALOG, "spouse_net_income_line_275")
"""Line 275 of the spouse's TP-1, "Net income" (lines 256 and 260 added, 0 if negative): an optional
input, signed like the partner's line 4 (each form reads a negative figure as 0), a figure of the
spouse's return, which is not this return. It is the figure Schedule B line 12, Schedule K line
37, Schedule P line 53 and the solidarity credit's family income ask for, and not Schedule 5 line
4's, which is line 23600 of the spouse's federal return. A filer who had a spouse must give
it: the engine does not work it out from other figures."""

SPOUSE_LINE_275 = AmountKind.declare(CATALOG, "spouse_line_275")
"""The spouse's line 275 (`ca-qc/spouse_net_income_line_275`) for a filer who had a spouse on
December 31, blank for one without. The forms of this return that ask for it read this figure. Not
a line of the form."""

SCHEDULE_B_SPOUSE_ON_DECEMBER_31 = CountKind.declare(
    CATALOG, "schedule_b_spouse_on_december_31", non_negative=True
)
"""Had a spouse on December 31, as Schedule B Part A line 12 reads it: the T1 identification form's
checked answer to the spouse or common-law partner on December 31 question
(`ca-qc/t1_birth_year.spouse_or_common_law_partner_on_december_31_checked`), taken by
core/first_record_count."""

SCHEDULE_B_SPOUSE_NET_INCOME_LINE_12 = AmountKind.declare(
    CATALOG, "schedule_b_spouse_net_income_line_12", non_negative=False
)
"""Schedule B Part A line 12, "Amount from line 275 of your spouse's return (spouse on December 31,
2025)": the spouse's line 275 (`ca-qc/spouse_line_275`) for a filer who had a spouse on December 31,
0 for one without (`schedule_b_line_12.yaml`). Signed, as the form prints no floor."""

SCHEDULE_B_SPOUSE_NET_INCOME_LINE_12_NOT_BELOW_ZERO = AmountKind.declare(
    CATALOG, "schedule_b_spouse_net_income_line_12_not_below_zero", non_negative=True
)
"""Line 12 as line 275 of the spouse's return prints it ("if negative, enter 0" on TP-1):
`schedule_b_spouse_net_income_line_12` with a negative figure taken as 0, which line 14 adds. Not a
line of the form."""

SCHEDULE_B_LINE_14 = AmountKind.declare(CATALOG, "schedule_b_line_14", non_negative=False)
"""Schedule B Part A line 14, "Add lines 10 and 12. Family income": line 275 of the filer's return
plus the partner's (line 12 is 0 where none is given, and a loss reads as 0).
Produced by one core/sum (`schedule_b_line_14.yaml`)."""

SCHEDULE_B_THRESHOLD_LINE_16 = AmountKind.declare(
    CATALOG, "schedule_b_threshold_line_16", non_negative=True
)
"""Schedule B Part A line 16, the printed 42,090.00 subtracted from the family income, claimed
whole (`schedule_b_line_16.yaml`)."""

SCHEDULE_B_LINE_18 = AmountKind.declare(CATALOG, "schedule_b_line_18", non_negative=True)
"""Schedule B Part A line 18, "Subtract line 16 from line 15. If the result is negative, enter 0":
the family income (line 15, a copy of line 14) less line 16,
not below zero, rounded half-up to the cent. Produced by one
core/subtract_not_below_zero (`schedule_b_line_18.yaml`)."""

SCHEDULE_B_LIVED_ALONE_LINE_20 = CountKind.declare(
    CATALOG, "schedule_b_lived_alone_line_20", non_negative=True
)
"""Lived alone answer, Schedule B line 20 "If, throughout 2025, you maintained and ordinarily lived
in a dwelling in which you lived alone or only with ...": 1 for yes, 0 for no, read as 0 (not alone)
when the caller gives no answer."""

SCHEDULE_B_LIVED_ALONE_CHECKED_LINE_20 = CountKind.declare(
    CATALOG, "schedule_b_lived_alone_checked_line_20", non_negative=True
)
"""Lived alone answer, checked, Schedule B line 20: the answer, refused above 1 so that the
situation cannot be checked twice."""

SCHEDULE_B_LIVING_ALONE_AMOUNT_LINE_20 = AmountKind.declare(
    CATALOG, "schedule_b_living_alone_amount_line_20", non_negative=True
)
"""Schedule B line 20, the printed $2,128 for a person living alone, claimed whole."""

SCHEDULE_B_LINE_18_GATE_COUNT_LINE_20 = CountKind.declare(
    CATALOG, "schedule_b_line_18_gate_count_line_20", non_negative=True
)
"""Schedule B line 20's income gate: 0 when the amount on line 18 is more than $64,699 (not entitled
to the amount, no spouse), else 1."""

SCHEDULE_B_LIVING_ALONE_AMOUNT_IF_ALONE_LINE_20 = AmountKind.declare(
    CATALOG, "schedule_b_living_alone_amount_if_alone_line_20", non_negative=True
)
"""Schedule B line 20, fourth step: the printed $2,128 when the answer is yes, 0 when it is no,
rounded half-up to the cent."""

SCHEDULE_B_LINE_20 = AmountKind.declare(CATALOG, "schedule_b_line_20", non_negative=True)
"""Schedule B Part B line 20, the amount for a person living alone: $2,128 when the answer is yes
and the income gate does not apply, else 0, rounded half-up to the cent."""

SCHEDULE_B_AGE_65_OR_OLDER_LINE_22 = CountKind.declare(
    CATALOG, "schedule_b_age_65_or_older_line_22", non_negative=True
)
"""Schedule B line 22 "If you were born before January 1, 1961": the T1 identification form's
`ca/age_65_or_older` (1 or 0, blank when no year of birth is given), read through
`core/first_record_count` (`schedule_b_line_22.yaml`)."""

SCHEDULE_B_AGE_AMOUNT_LINE_22 = AmountKind.declare(
    CATALOG, "schedule_b_age_amount_line_22", non_negative=True
)
"""Schedule B line 22, the printed $3,906 for a filer born before January 1, 1961, claimed whole."""

SCHEDULE_B_LINE_22 = AmountKind.declare(CATALOG, "schedule_b_line_22", non_negative=True)
"""Schedule B Part B line 22, the age amount: $3,906 when born before January 1, 1961, else 0,
rounded half-up to the cent."""

SCHEDULE_B_LINE_30 = AmountKind.declare(CATALOG, "schedule_b_line_30", non_negative=True)
"""Schedule B Part B line 30, "Add lines 20 through 28": lines 20 and 22, the amounts the
take-home builds (lines 21, 23, 27 and 28 are not built), rounded half-up to the cent. Produced
by one core/sum (`schedule_b_line_30.yaml`)."""

SCHEDULE_B_LINE_31 = AmountKind.declare(CATALOG, "schedule_b_line_31", non_negative=True)
"""Schedule B Part B line 31, "Amount from line 18 x 18.75%": line 18 at the printed rate, rounded
half-up to the cent. Produced by one core/apply_rate (`schedule_b_line_31.yaml`)."""

SCHEDULE_B_LINE_32 = AmountKind.declare(CATALOG, "schedule_b_line_32", non_negative=True)
"""Schedule B Part B line 32, "Subtract line 31 from line 30. If the result is negative, enter 0.
Amount to which you or, if applicable, your spouse is entitled", rounded half-up to the cent.
Produced by one core/subtract_not_below_zero (`schedule_b_line_32.yaml`)."""

SCHEDULE_B_LINE_33 = AmountKind.declare(CATALOG, "schedule_b_line_33", non_negative=True)
"""Schedule B Part B line 33, "Amount claimed on line 361 of your spouse's return (spouse on
December 31, 2025)": an optional input, a spouse line a salary-only caller does not give; line 34
reads it as 0 when it is left out."""

SCHEDULE_B_LINE_34 = AmountKind.declare(CATALOG, "schedule_b_line_34")
"""Schedule B Part B line 34, "Subtract line 33 from line 32. Carry the result to line 361 of your
return. Age amount, amount for a person living alone and amount for retirement income", rounded
half-up to the cent. The form prints no floor, so the figure is signed. Produced by one
core/subtract (`schedule_b_line_34.yaml`) and exported by the form for TP-1 line 361."""

SCHEDULE_B_MEDICAL_EXPENSES_LINE_36 = AmountKind.declare(
    CATALOG, "schedule_b_medical_expenses_line_36", non_negative=True
)
"""Schedule B Part C line 36, "Medical expenses (see line 381 in the guide)", the filer's other
medical expenses: an optional input that excludes the prescription drug insurance premium, which
line 36 adds itself from Schedule K. Read as 0 when blank
(`schedule_b_part_c_line_36_input.yaml`)."""

SCHEDULE_B_OWN_PREMIUM_LINE_36 = AmountKind.declare(
    CATALOG, "schedule_b_own_premium_line_36", non_negative=True
)
"""Schedule B Part C line 36, "Medical expenses (see line 381 in the guide)", the filer's own
premium: the Schedule K line 90 figure ("Enter the amount from line 86 or line 89, whichever is
less"), read through one core/record_total (`schedule_b_part_c_line_36.yaml`); not a line of the
form."""

SCHEDULE_B_SPOUSE_PREMIUM_LINE_36 = AmountKind.declare(
    CATALOG, "schedule_b_spouse_premium_line_36", non_negative=True
)
"""Schedule B Part C line 36, "Medical expenses (see line 381 in the guide)", the spouse's premium:
the Schedule K spouse's premium payable, read through one core/record_total
(`schedule_b_part_c_line_36.yaml`); not a line of the form.

Not triggered without a spouse on December 31: the figure is 0."""

SCHEDULE_B_LINE_36 = AmountKind.declare(CATALOG, "schedule_b_line_36", non_negative=True)
"""Schedule B Part C line 36 "Medical expenses (see line 381 in the guide)": the typed expenses plus
the filer's own premium and the spouse's premium, rounded half-up to the cent. One core/sum
(`schedule_b_part_c_line_36.yaml`); line 40 subtracts line 39 from it."""

SCHEDULE_B_LINE_37 = AmountKind.declare(CATALOG, "schedule_b_line_37", non_negative=False)
"""Schedule B Part C line 37 "Family income (amount from line 14)": the figure of Schedule B line
14, read through one core/record_total (`schedule_b_part_c_line_37.yaml`). The form prints no floor,
so the figure is signed, as line 14 is."""

SCHEDULE_B_LINE_39 = AmountKind.declare(CATALOG, "schedule_b_line_39", non_negative=True)
"""Schedule B Part C line 39 "Multiply line 37 by 3%.": line 37 at the printed 3%, rounded half-up
to the cent. One core/apply_rate (`schedule_b_part_c_line_39.yaml`)."""

SCHEDULE_B_LINE_40 = AmountKind.declare(CATALOG, "schedule_b_line_40", non_negative=True)
"""Schedule B Part C line 40 "Subtract line 39 from line 36. If the result is negative, enter 0.
Carry this amount to line 381 of your return. Medical expenses": rounded half-up to the cent. One
core/subtract_not_below_zero (`schedule_b_part_c_line_40.yaml`), exported by the form for TP-1
line 381.

Not triggered when line 39 is not below line 36: the figure is 0."""

FEDERAL_TAXABLE_INCOME_LINE_71 = AmountKind.declare(
    CATALOG, "federal_taxable_income_line_71", non_negative=True
)
"""5005-R Step 5 Part A line 71 "Amount from line 26000": taxable income read from the T1 taxable
income export (`ca-qc/taxable_income`, line 70 and line 26000) into Part A, Federal tax on
taxable income. Produced by one core/record_total (`t1_tax_and_credits_line_71.yaml`)."""

FEDERAL_BRACKET_LOWER_BOUND_LINE_72 = AmountKind.declare(
    CATALOG, "federal_bracket_lower_bound_line_72", non_negative=True
)
"""5005-R Step 5 Part A line 72 (0.00, 57,375.00, 114,750.00, 177,882.00 or 253,414.00): the
printed lower bound of the column that line 71 falls in. Produced by one
core/bracket_column_lower_bound (`t1_tax_and_credits_line_72.yaml`)."""

FEDERAL_TAXABLE_INCOME_OVER_LOWER_BOUND_LINE_73 = AmountKind.declare(
    CATALOG, "federal_taxable_income_over_lower_bound_line_73", non_negative=True
)
"""5005-R Step 5 Part A line 73 "Line 71 minus line 72 (cannot be negative) =": line 71 minus line
72, not below zero, rounded half-up to the cent. Produced by one core/subtract_not_below_zero
(`t1_tax_and_credits_line_73.yaml`)."""

FEDERAL_BRACKET_COLUMN_RATE_LINE_74 = AmountKind.declare(
    CATALOG, "federal_bracket_column_rate_line_74", non_negative=True
)
"""5005-R Step 5 Part A line 74 "Rate" (14.5%, 20.5%, 26%, 29% or 33%): the printed rate of the
column that line 71 falls in, a fraction (0.205 for 20.5%). Produced by one
core/bracket_column_rate (`t1_tax_and_credits_line_74.yaml`)."""

FEDERAL_EXCESS_TIMES_COLUMN_RATE_LINE_75 = AmountKind.declare(
    CATALOG, "federal_excess_times_column_rate_line_75", non_negative=True
)
"""5005-R Step 5 Part A line 75 "Line 73 multiplied by the percentage from line 74 =": line 73
times line 74, rounded half-up to the cent. Produced by one core/multiply_by_rate
(`t1_tax_and_credits_line_75.yaml`)."""

FEDERAL_TAX_AT_COLUMN_START_LINE_76 = AmountKind.declare(
    CATALOG, "federal_tax_at_column_start_line_76", non_negative=True
)
"""5005-R Step 5 Part A line 76 (0.00, 8,319.38, 20,081.25, 36,495.57 or 58,399.85): the printed
constant of the column that line 71 falls in, taken as printed. Produced by one
core/bracket_column_tax_at_start (`t1_tax_and_credits_line_76.yaml`)."""

FEDERAL_TAX_ON_TAXABLE_INCOME_LINE_77 = AmountKind.declare(
    CATALOG, "federal_tax_on_taxable_income_line_77", non_negative=True
)
"""5005-R Step 5 Part A line 77 "Line 75 plus line 76 Federal tax on taxable income =": line 75
plus line 76, rounded half-up to the cent, which the form enters on line 123. Produced by one
core/sum (`t1_tax_and_credits_line_77.yaml`)."""

WORK_CHART_401_TAXABLE_INCOME_LINE_1 = AmountKind.declare(
    CATALOG, "work_chart_401_taxable_income_line_1", non_negative=True
)
"""Work Chart 401 line 1 "Taxable income (line 299 of your return)": TP-1 line 299, read from the
net income form's export. Produced by one core/record_total (`work_chart_401_line_1.yaml`); line 2
is a copy of it and has no step."""

WORK_CHART_401_LOWER_BOUND_LINE_3 = AmountKind.declare(
    CATALOG, "work_chart_401_lower_bound_line_3", non_negative=True
)
"""Work Chart 401 line 3 (0.00, 53,255.00, 106,495.00 or 129,590.00): the printed lower bound of the
column that line 1 falls in. Produced by one core/bracket_column_lower_bound
(`work_chart_401_line_3.yaml`)."""

WORK_CHART_401_INCOME_OVER_LOWER_BOUND_LINE_4 = AmountKind.declare(
    CATALOG, "work_chart_401_income_over_lower_bound_line_4", non_negative=True
)
"""Work Chart 401 line 4 "Subtract line 3 from line 2": line 1 (line 2 is a copy of it) less the
column's lower bound (line 3), rounded half-up to the cent. Produced by one
core/subtract_not_below_zero (`work_chart_401_line_4.yaml`)."""

WORK_CHART_401_COLUMN_RATE_LINE_5 = AmountKind.declare(
    CATALOG, "work_chart_401_column_rate_line_5", non_negative=True
)
"""Work Chart 401 line 5 "x 5" (14%, 19%, 24% or 25.75%): the printed rate of the column that line
1 falls in, a fraction (0.2575 for 25.75%). Produced by one core/bracket_column_rate
(`work_chart_401_line_5.yaml`)."""

WORK_CHART_401_TAX_ON_EXCESS_LINE_6 = AmountKind.declare(
    CATALOG, "work_chart_401_tax_on_excess_line_6", non_negative=True
)
"""Work Chart 401 line 6 "Multiply line 4 by line 5": the tax on the part of the taxable income over
the column's lower bound, rounded half-up to the cent. Produced by one core/multiply_by_rate
(`work_chart_401_line_6.yaml`)."""

WORK_CHART_401_TAX_AT_START_LINE_7 = AmountKind.declare(
    CATALOG, "work_chart_401_tax_at_start_line_7", non_negative=True
)
"""Work Chart 401 line 7 "+ 7" (0.00, 7,455.70, 17,571.30 or 23,114.10): the printed amount of the
column that line 1 falls in, taken as printed. Produced by one core/bracket_column_tax_at_start
(`work_chart_401_line_7.yaml`)."""

WORK_CHART_401_INCOME_TAX_LINE_8 = AmountKind.declare(
    CATALOG, "work_chart_401_income_tax_line_8", non_negative=True
)
"""Work Chart 401 line 8 "Add lines 6 and 7. Income tax on taxable income": line 6 plus line 7,
rounded half-up to the cent, which the chart carries to line 401 of the return. Produced by one
core/sum (`work_chart_401_line_8.yaml`); the chart exports it."""

SCHEDULE_K_NET_INCOME_LINE_36 = AmountKind.declare(
    CATALOG, "schedule_k_net_income_line_36", non_negative=True
)
"""Net income, Schedule K line 36 "Amount from line 275 of your return": a copy of TP-1 line 275.
The amount arrives from the TP-1 net income form as a record list of one, so the one step is
core/record_total (`tp1_schedule_k_line_36.yaml`)."""

SCHEDULE_K_SPOUSE_ON_DECEMBER_31 = CountKind.declare(
    CATALOG, "schedule_k_spouse_on_december_31", non_negative=True
)
"""Had a spouse on December 31, as Schedule K reads it (lines 41, 42, 44 and the Part C tables, "If
you had a spouse on December 31, 2025"): the T1 identification form's checked answer to the spouse
or common-law partner on December 31 question
(`ca-qc/t1_birth_year.spouse_or_common_law_partner_on_december_31_checked`), taken by
`core/first_record_count` (`tp1_schedule_k_spouse.yaml`): 1 or 0, never blank because that answer
reads as 0 when left out. Not a line of the form."""

SCHEDULE_K_SPOUSE_NET_INCOME_LINE_37 = AmountKind.declare(
    CATALOG, "schedule_k_spouse_net_income_line_37", non_negative=False
)
"""Spouse's net income, Schedule K line 37 "Amount from line 275 of your spouse's return (spouse on
December 31, 2025)": the spouse's line 275, Schedule B line 12's figure totalled into this form's
own artifact (`tp1_schedule_k_line_37.yaml`); 0 where the filer had no spouse."""

SCHEDULE_K_SPOUSE_NET_INCOME_LINE_37_NOT_BELOW_ZERO = AmountKind.declare(
    CATALOG, "schedule_k_spouse_net_income_line_37_not_below_zero", non_negative=True
)
"""Line 37 as line 275 of the spouse's return prints it ("if negative, enter 0" on TP-1):
`schedule_k_spouse_net_income_line_37` with a negative figure taken as 0, which line 40 adds. Not a
line of the form."""

SCHEDULE_K_TOTAL_LINE_40 = AmountKind.declare(
    CATALOG, "schedule_k_total_line_40", non_negative=False
)
"""Total, Schedule K line 40 "Add lines 36 and 37": line 36 and line 37 added, rounded half-up to
the cent, by one core/sum (`tp1_schedule_k_line_40.yaml`). Line 37 reads a loss as
0."""

SCHEDULE_K_LINE_41_AMOUNT_WITHOUT_SPOUSE = AmountKind.declare(
    CATALOG, "schedule_k_line_41_amount_without_spouse", non_negative=True
)
"""Schedule K line 41 "If you had a spouse on December 31, 2025, enter $32,240; otherwise, enter
$19,890", the printed $19,890 of a filer without a spouse, a dataset figure
(`ca-qc/schedule_k_line_41_amount`) claimed whole by one core/credit_amount
(`tp1_schedule_k_line_41_amounts.yaml`)."""

SCHEDULE_K_LINE_41_AMOUNT_WITH_SPOUSE = AmountKind.declare(
    CATALOG, "schedule_k_line_41_amount_with_spouse", non_negative=True
)
"""Schedule K line 41 "If you had a spouse on December 31, 2025, enter $32,240; otherwise, enter
$19,890", the printed $32,240 of a filer with a spouse, a dataset figure
(`ca-qc/schedule_k_line_41_with_spouse_amount`) claimed whole by one core/credit_amount
(`tp1_schedule_k_line_41_amounts.yaml`)."""

SCHEDULE_K_AMOUNT_LINE_41 = AmountKind.declare(
    CATALOG, "schedule_k_amount_line_41", non_negative=True
)
"""Amount, Schedule K line 41 "If you had a spouse on December 31, 2025, enter $32,240; otherwise,
enter $19,890": the printed $32,240 with a spouse, $19,890 without, chosen by one
core/choose_by_count on the spouse answer (`tp1_schedule_k_line_41.yaml`)."""

SCHEDULE_K_DEPENDENT_CHILDREN_LINE_44 = CountKind.declare(
    CATALOG, "schedule_k_dependent_children_line_44", non_negative=True
)
"""Dependent children answer, Schedule K line 44 "If you did not have a spouse on December 31, 2025,
but you had a dependent child (see line 447 in the guide for the definition), enter $12,350. If you
had more than one dependent child, enter $16,570": the number of dependent children, read as 0 when
the caller gives no answer. Line 42 reads the same answer for a filer with a spouse."""

SCHEDULE_K_FAMILY_ALLOWANCE_CHILDREN = CountKind.declare(
    CATALOG, "schedule_k_family_allowance_children", non_negative=True
)
"""Children not in shared custody for whom the Family Allowance was received (guide TP-1.G-V, line
447, "Dependent child"), read by Schedule K from the solidarity credit's answer."""

SCHEDULE_K_FAMILY_ALLOWANCE_SHARED_CUSTODY_CHILDREN = CountKind.declare(
    CATALOG, "schedule_k_family_allowance_shared_custody_children", non_negative=True
)
"""Children in shared custody for whom the Family Allowance was received (guide TP-1.G-V, line 447,
"Dependent child"), read by Schedule K from the solidarity credit's answer."""

SCHEDULE_K_HAD_DEPENDENT_CHILD_LINE_44 = CountKind.declare(
    CATALOG, "schedule_k_had_dependent_child_line_44", non_negative=True
)
"""Schedule K line 44, "you had a dependent child": 1 when the typed number of dependent children or
either Family Allowance count is more than 0, 0 otherwise
(`ca-qc/schedule_k_had_dependent_child_conditions`)."""

SCHEDULE_K_MORE_THAN_ONE_DEPENDENT_CHILD_LINE_44 = CountKind.declare(
    CATALOG, "schedule_k_more_than_one_dependent_child_line_44", non_negative=True
)
"""Schedule K line 44, "you had more than one dependent child": 1 when the typed number of dependent
children or either Family Allowance count is more than 1, or both Family Allowance counts are more
than 0; 0 otherwise
(`ca-qc/schedule_k_more_than_one_dependent_child_conditions`)."""

SCHEDULE_K_LINE_44_ONE_CHILD_AMOUNT = AmountKind.declare(
    CATALOG, "schedule_k_line_44_one_child_amount", non_negative=True
)
"""Schedule K line 44, the printed $12,350 for a dependent child, a dataset figure
(`ca-qc/schedule_k_line_44_one_child_amount`) claimed whole by one core/credit_amount
(`tp1_schedule_k_line_44_amounts.yaml`)."""

SCHEDULE_K_LINE_44_MORE_THAN_ONE_CHILD_AMOUNT = AmountKind.declare(
    CATALOG, "schedule_k_line_44_more_than_one_child_amount", non_negative=True
)
"""Schedule K line 44, the printed $16,570 for more than one dependent child, a dataset figure
(`ca-qc/schedule_k_line_44_more_than_one_child_amount`) claimed whole by one core/credit_amount
(`tp1_schedule_k_line_44_amounts.yaml`)."""

SCHEDULE_K_LINE_44_AMOUNT_FOR_THE_CHILDREN = AmountKind.declare(
    CATALOG, "schedule_k_line_44_amount_for_the_children", non_negative=True
)
"""Schedule K line 44, the printed amount that applies to a filer with at least one dependent
child: $16,570 for more than one, $12,350 for one. Chosen by one core/choose_by_count
(`tp1_schedule_k_line_44.yaml`)."""

SCHEDULE_K_AMOUNT_ENTERED_LINE_44 = AmountKind.declare(
    CATALOG, "schedule_k_amount_entered_line_44", non_negative=True
)
"""Schedule K line 44 as entered, before the spouse answer is counted: the amount for the children
when the filer had a dependent child, 0 when not. Produced by one core/times_count
(`tp1_schedule_k_line_44.yaml`); not a line of the form."""

SCHEDULE_K_HAD_NO_SPOUSE_LINE_44 = CountKind.declare(
    CATALOG, "schedule_k_had_no_spouse_line_44", non_negative=True
)
"""Schedule K line 44, "If you did not have a spouse on December 31, 2025": 1 when the spouse
answer is 0, 0 otherwise (`ca-qc/schedule_k_no_spouse_conditions`)."""

SCHEDULE_K_AMOUNT_LINE_44 = AmountKind.declare(
    CATALOG, "schedule_k_amount_line_44", non_negative=True
)
"""Amount, Schedule K line 44, the dependent child amount of a filer without a spouse: the entered
amount when the filer did not have a spouse, 0 when the filer did. Produced by one core/times_count
(`tp1_schedule_k_line_44.yaml`); line 46 adds it."""

SCHEDULE_K_LINE_42_ONE_CHILD_AMOUNT = AmountKind.declare(
    CATALOG, "schedule_k_line_42_one_child_amount", non_negative=True
)
"""Schedule K line 42, the printed $4,220 for a filer with a spouse and a dependent child, a dataset
figure (`ca-qc/schedule_k_line_42_one_child_amount`) claimed whole by one core/credit_amount
(`tp1_schedule_k_line_42_amounts.yaml`)."""

SCHEDULE_K_LINE_42_MORE_THAN_ONE_CHILD_AMOUNT = AmountKind.declare(
    CATALOG, "schedule_k_line_42_more_than_one_child_amount", non_negative=True
)
"""Schedule K line 42, the printed $8,120 for a filer with a spouse and more than one dependent
child, a dataset figure (`ca-qc/schedule_k_line_42_more_than_one_child_amount`) claimed whole by one
core/credit_amount (`tp1_schedule_k_line_42_amounts.yaml`)."""

SCHEDULE_K_LINE_42_AMOUNT_FOR_THE_CHILDREN = AmountKind.declare(
    CATALOG, "schedule_k_line_42_amount_for_the_children", non_negative=True
)
"""Schedule K line 42, the printed amount that applies to a filer with at least one dependent child:
$8,120 for more than one, $4,220 for one. Chosen by one core/choose_by_count
(`tp1_schedule_k_line_42.yaml`)."""

SCHEDULE_K_AMOUNT_ENTERED_LINE_42 = AmountKind.declare(
    CATALOG, "schedule_k_amount_entered_line_42", non_negative=True
)
"""Schedule K line 42 as entered, before the spouse answer is counted: the amount for the children
when the filer had a dependent child, 0 when not. Produced by one core/times_count
(`tp1_schedule_k_line_42.yaml`); not a line of the form."""

SCHEDULE_K_AMOUNT_LINE_42 = AmountKind.declare(
    CATALOG, "schedule_k_amount_line_42", non_negative=True
)
"""Amount, Schedule K line 42 "If you had a spouse on December 31, 2025, and you had a dependent
child (see line 447 in the guide for the definition), enter $4,220. If you had more than one
dependent child, enter $8,120": the entered amount when the filer had a spouse, 0 when not. Produced
by one core/times_count (`tp1_schedule_k_line_42.yaml`); line 46 adds it."""

SCHEDULE_K_TOTAL_LINE_46 = AmountKind.declare(
    CATALOG, "schedule_k_total_line_46", non_negative=True
)
"""Total, Schedule K line 46 "Add line 41 and, as applicable, line 42 or line 44": lines 41, 42 and
44 added, the one that does not apply being 0, by one core/sum (`tp1_schedule_k_line_46.yaml`)."""

SCHEDULE_K_PREMIUM_INCOME_LINE_48 = AmountKind.declare(
    CATALOG, "schedule_k_premium_income_line_48", non_negative=True
)
"""Income used to calculate the premium, Schedule K line 48 "Subtract line 46 from line 40. If the
result is negative, enter 0. In this case, you do not have to pay a premium": one
core/subtract_not_below_zero (`tp1_schedule_k_line_48.yaml`). The form exports it; Part C reads
it."""

TP1_BASIC_PERSONAL_AMOUNT_LINE_350 = AmountKind.declare(
    CATALOG, "tp1_basic_personal_amount_line_350", non_negative=True
)
"""TP-1 line 350 "Basic personal amount": the printed figure 18,571.00, claimed whole. Produced by
one core/credit_amount over the dataset of the same name (`tp1_credits_line_350.yaml`). It is its
own kind: `ca-qc/basic_personal_amount` is the federal basic personal amount of 5005-R line 78."""


TP1_INCOME_REPLACEMENT_ADJUSTMENT_LINE_358 = AmountKind.declare(
    CATALOG, "tp1_income_replacement_adjustment_line_358", non_negative=True
)
"""TP-1 line 358 "Adjustment for income replacement indemnities": one optional input a salary-only
caller does not give; line 359 reads a blank as 0 (`tp1_credits_line_358_input.yaml`)."""


TP1_LINE_359 = AmountKind.declare(CATALOG, "tp1_line_359")
"""TP-1 line 359 "Subtract line 358 from line 350": the basic personal amount less the adjustment,
rounded half-up to the cent. The form prints no floor, so the figure is signed. Produced by one
core/subtract (`tp1_credits_line_359.yaml`)."""


TP1_AGE_LIVING_ALONE_RETIREMENT_AMOUNT_LINE_361 = AmountKind.declare(
    CATALOG, "tp1_age_living_alone_retirement_amount_line_361"
)
"""TP-1 line 361 "Age amount, amount for a person living alone and amount for retirement income.
Complete Schedule B": the figure Schedule B carries from its line 34, which is signed. Produced by
one core/record_total over the Schedule B export (`tp1_credits_line_361.yaml`)."""


TP1_LINE_377 = AmountKind.declare(CATALOG, "tp1_line_377")
"""TP-1 line 377 "Add lines 359 through 376": lines 359 and 361, rounded half-up to the cent (lines
367 and 376 are not built). Signed, as its parts are. Produced by one core/sum
(`tp1_credits_line_377.yaml`)."""

TP1_CREDITS_LINE_377_LINE_359 = AmountKind.declare(CATALOG, "tp1_credits_line_377_line_359")
"""TP-1 line 359 as line 377 reads it: the export of the split part
(`ca-qc/tp1_credits_lines_350_to_361`) read through one core/record_total
(`tp1_credits_line_377.yaml`). Not a line of the form."""

TP1_CREDITS_LINE_377_LINE_361 = AmountKind.declare(CATALOG, "tp1_credits_line_377_line_361")
"""TP-1 line 361 as line 377 reads it: the split part's export read through one core/record_total
(`tp1_credits_line_377.yaml`). Not a line of the form."""


TP1_LINE_377_1 = AmountKind.declare(CATALOG, "tp1_line_377_1")
"""TP-1 line 377.1 "Multiply line 377 by 14%": line 377 at the printed 14%, rounded half-up to the
cent. Signed, as line 377 is. Produced by one core/apply_rate (`tp1_credits_line_377_1.yaml`)."""


TP1_LINE_378 = AmountKind.declare(CATALOG, "tp1_line_378", non_negative=True)
"""TP-1 line 378 "Expenses for medical services not available in your area": one of the lines that
line 388 adds, an optional input (form TP-752.0.13.1-V is not built), read as 0 when blank
(`tp1_credits_line_388_inputs.yaml`)."""

TP1_LINE_381 = AmountKind.declare(CATALOG, "tp1_line_381", non_negative=True)
"""TP-1 line 381 "Medical expenses. Complete Schedule B.": one of the lines that line 388 adds, the
figure of Schedule B Part C line 40, read through one core/record_total
(`tp1_credits_line_381.yaml`)."""

TP1_LINE_385 = AmountKind.declare(CATALOG, "tp1_line_385", non_negative=True)
"""TP-1 line 385 "Interest paid on a student loan": one of the lines that line 388 adds, an
optional input (Schedule M is not built), read as 0 when blank
(`tp1_credits_line_388_inputs.yaml`)."""

TP1_LINE_388 = AmountKind.declare(CATALOG, "tp1_line_388", non_negative=True)
"""TP-1 line 388 "Add lines 378 through 385": lines 378, 381 and 385 added, rounded half-up to the
cent; blank lines read as 0. Produced by one core/sum (`tp1_credits_line_388.yaml`)."""


TP1_LINE_389 = AmountKind.declare(CATALOG, "tp1_line_389", non_negative=True)
"""TP-1 line 389 "Multiply line 388 by 20%": line 388 at the printed 20%, rounded half-up to the
cent. Produced by one core/apply_rate (`tp1_credits_line_389.yaml`)."""


TP1_UNION_DUES_LINE_397_1 = AmountKind.declare(
    CATALOG, "tp1_union_dues_line_397_1", non_negative=True
)
"""TP-1 line 397.1 "Union, professional or other dues": one optional input a salary-only caller does
not give; line 397 reads a blank as 0 (`tp1_credits_line_397_1_input.yaml`)."""


TP1_UNION_DUES_CREDIT_LINE_397 = AmountKind.declare(
    CATALOG, "tp1_union_dues_credit_line_397", non_negative=True
)
"""TP-1 line 397 "Multiply line 397.1 by 10%. Tax credit for union, professional or other dues":
line 397.1 at the printed 10%, rounded half-up to the cent. Produced by one core/apply_rate
(`tp1_credits_line_397.yaml`)."""


TP1_LINE_390 = AmountKind.declare(CATALOG, "tp1_line_390", non_negative=True)
"""TP-1 line 390, one of the lines that line 399 adds ("Add lines 377.1, 389 through 392, 395
through 397, 398 and 398.1"): one optional input a salary-only caller does not give; line 399 reads
a blank as 0 (`tp1_credits_line_399_inputs.yaml`)."""

TP1_LINE_391 = AmountKind.declare(CATALOG, "tp1_line_391", non_negative=True)
"""TP-1 line 391 "Tax credit for career extension. Complete form TP-752.PC-V": the credit of line 50
of that form, read through one core/record_total over the form's export
(`tp1_credits_line_391.yaml`); 0.00 for a filer under 65 on December 31 or with no birth year."""

TP1_LINE_392 = AmountKind.declare(CATALOG, "tp1_line_392", non_negative=True)
"""TP-1 line 392, one of the lines that line 399 adds: an optional input, read as 0 when blank
(`tp1_credits_line_399_inputs.yaml`)."""

TP1_LINE_395 = AmountKind.declare(CATALOG, "tp1_line_395", non_negative=True)
"""TP-1 line 395, one of the lines that line 399 adds: an optional input, read as 0 when blank
(`tp1_credits_line_399_inputs.yaml`)."""

TP1_LINE_396 = AmountKind.declare(CATALOG, "tp1_line_396", non_negative=True)
"""TP-1 line 396, one of the lines that line 399 adds: an optional input, read as 0 when blank
(`tp1_credits_line_399_inputs.yaml`)."""

TP1_LINE_398 = AmountKind.declare(CATALOG, "tp1_line_398", non_negative=True)
"""TP-1 line 398, one of the lines that line 399 adds: an optional input, read as 0 when blank
(`tp1_credits_line_399_inputs.yaml`)."""

TP1_LINE_398_1 = AmountKind.declare(CATALOG, "tp1_line_398_1", non_negative=True)
"""TP-1 line 398.1, one of the lines that line 399 adds: an optional input, read as 0 when blank
(`tp1_credits_line_399_inputs.yaml`)."""

TP752_PC_AGE_65_OR_OLDER = CountKind.declare(CATALOG, "tp752_pc_age_65_or_older", non_negative=True)
"""TP-752.PC-V "65 or over on December 31": the T1 identification form's `ca/age_65_or_older` (1 or
0, blank when no year of birth is given), read through `core/first_record_count`
(`tp752_pc_line_10.yaml`). Not a line of the form."""

TP752_PC_WORK_CHART_201_LINE_6 = AmountKind.declare(CATALOG, "tp752_pc_work_chart_201_line_6")
"""Work Chart 201 line 6 as TP-752.PC-V line 10 reads it: the chart's export read through one
core/record_total (`tp752_pc_line_10.yaml`). Signed, as the line is. Not a line of the form."""

TP752_PC_LINE_10 = AmountKind.declare(CATALOG, "tp752_pc_line_10")
"""TP-752.PC-V line 10 "Eligible work income": Work Chart 201 line 6 for a filer 65 or over on
December 31, 0.00 otherwise (blank birth year included), rounded half-up to the cent. Signed, as the
chart line is. Produced by one core/times_count (`tp752_pc_line_10.yaml`)."""

TP752_PC_LINE_11 = AmountKind.declare(CATALOG, "tp752_pc_line_11", non_negative=True)
"""TP-752.PC-V line 11 "Amount deducted on lines 293 and 297 of your income tax return for an amount
included on line 10 or employment income received from a non-arm's length employer ...": an
optional input, read as 0 when blank (`tp752_pc_line_11_input.yaml`)."""

TP752_PC_LINE_12 = AmountKind.declare(CATALOG, "tp752_pc_line_12")
"""TP-752.PC-V line 12 "Subtract line 11 from line 10": rounded half-up to the cent. The form prints
no floor, so the figure is signed. Produced by one core/subtract (`tp752_pc_line_12.yaml`)."""

TP752_PC_LINE_13 = AmountKind.declare(CATALOG, "tp752_pc_line_13", non_negative=True)
"""TP-752.PC-V line 13 "Portion of the income on line 12 that relates to a previous year
(retroactive amount)": an optional input, read as 0 when blank (`tp752_pc_line_13_input.yaml`)."""

TP752_PC_LINE_14 = AmountKind.declare(CATALOG, "tp752_pc_line_14")
"""TP-752.PC-V line 14 "Subtract line 13 from line 12": rounded half-up to the cent, signed as line
12 is. Produced by one core/subtract (`tp752_pc_line_14.yaml`)."""

TP752_PC_LINE_15 = AmountKind.declare(CATALOG, "tp752_pc_line_15", non_negative=True)
"""TP-752.PC-V line 15 "- 15 7,655 00" (7,500 00 on the 2025-10 edition): the printed figure,
claimed whole. Produced by one core/credit_amount (`tp752_pc_line_15.yaml`)."""

TP752_PC_LINE_14_LESS_LINE_15 = AmountKind.declare(CATALOG, "tp752_pc_line_14_less_line_15")
"""TP-752.PC-V line 16, first step "Subtract $7,655 from line 14": line 14 less line 15, exact and
signed (the form prints no floor). Not a printed line."""

TP752_PC_LINE_16 = AmountKind.declare(CATALOG, "tp752_pc_line_16")
"""TP-752.PC-V line 16 "Subtract $7,655 from line 14 (maximum $12,755)": the figure of the step
before, up to the printed maximum, rounded half-up to the cent. Produced by one core/capped_amount
(`tp752_pc_line_16.yaml`)."""

TP752_PC_LINE_35 = AmountKind.declare(CATALOG, "tp752_pc_line_35")
"""TP-752.PC-V line 35 "Multiply line 16 by 14%": rounded half-up to the cent. Produced by one
core/apply_rate (`tp752_pc_line_35.yaml`)."""

TP752_PC_LINE_36 = AmountKind.declare(CATALOG, "tp752_pc_line_36")
"""TP-752.PC-V line 36 "Net income (line 275 of your return)": TP-1 line 275, which is signed.
Produced by one core/record_total over the net income form's export (`tp752_pc_line_36.yaml`)."""

TP752_PC_LINE_37 = AmountKind.declare(CATALOG, "tp752_pc_line_37", non_negative=True)
"""TP-752.PC-V line 37 "- 37 57,660 00" (56,500 00 on the 2025-10 edition): the printed figure,
claimed whole. Produced by one core/credit_amount (`tp752_pc_line_37.yaml`)."""

TP752_PC_LINE_38 = AmountKind.declare(CATALOG, "tp752_pc_line_38", non_negative=True)
"""TP-752.PC-V line 38 "Subtract $57,660 from line 36. If the result is negative, enter 0": rounded
half-up to the cent. Produced by one core/subtract_not_below_zero (`tp752_pc_line_38.yaml`)."""

TP752_PC_LINE_39 = AmountKind.declare(CATALOG, "tp752_pc_line_39", non_negative=True)
"""TP-752.PC-V line 39 "Multiply line 38 by 7%": rounded half-up to the cent. Produced by one
core/apply_rate (`tp752_pc_line_39.yaml`)."""

TP752_PC_LINE_40 = AmountKind.declare(CATALOG, "tp752_pc_line_40", non_negative=True)
"""TP-752.PC-V line 40 "Subtract line 39 from line 35. If the result is negative, enter 0": rounded
half-up to the cent. Produced by one core/subtract_not_below_zero (`tp752_pc_line_40.yaml`)."""

TP752_PC_LINE_47 = AmountKind.declare(CATALOG, "tp752_pc_line_47", non_negative=True)
"""TP-752.PC-V line 47 "Income tax on taxable income (line 401 of your return)": Work Chart 401
line 8, which line 401 carries (read from the chart so that the form does not read TP-1 itself).
Produced by one core/record_total over the chart's export (`tp752_pc_line_47.yaml`)."""

TP752_PC_TP1_LINE_359 = AmountKind.declare(CATALOG, "tp752_pc_tp1_line_359")
"""TP-1 line 359 as TP-752.PC-V line 48 reads it: the split part's export read through one
core/record_total (`tp752_pc_line_48.yaml`). Signed, as line 359 is. Not a line of the form."""

TP752_PC_TP1_LINE_361 = AmountKind.declare(CATALOG, "tp752_pc_tp1_line_361")
"""TP-1 line 361 as TP-752.PC-V line 48 reads it: the split part's export read through one
core/record_total (`tp752_pc_line_48.yaml`). Signed, as line 361 is. Not a line of the form."""

TP752_PC_LINES_359_TO_367 = AmountKind.declare(CATALOG, "tp752_pc_lines_359_to_367")
"""TP-752.PC-V line 48 "Add lines 359 through 367 of your return": lines 359 and 361, the lines the
take-home builds (line 367, dependants, is left out), exact. Signed. Not a printed line."""

TP752_PC_LINE_48 = AmountKind.declare(CATALOG, "tp752_pc_line_48")
"""TP-752.PC-V line 48 "Add lines 359 through 367 of your return. x 14% - 48": that sum at the
printed 14%, rounded half-up to the cent. Signed, as the sum is. Produced by one core/apply_rate
(`tp752_pc_line_48.yaml`)."""

TP752_PC_LINE_49 = AmountKind.declare(CATALOG, "tp752_pc_line_49", non_negative=True)
"""TP-752.PC-V line 49 "Subtract line 48 from line 47. If the result is negative, enter 0": rounded
half-up to the cent. Produced by one core/subtract_not_below_zero (`tp752_pc_line_49.yaml`)."""

TP752_PC_LINE_50 = AmountKind.declare(CATALOG, "tp752_pc_line_50", non_negative=True)
"""TP-752.PC-V line 50 "Enter the amount from line 40 or line 49, whichever is less. Carry this
amount to line 391 of your return. Tax credit for career extension": the lesser of the two. Produced
by one core/lesser_of (`tp752_pc_line_50.yaml`); the form exports it."""

TP1_NON_REFUNDABLE_TAX_CREDITS_LINE_399 = AmountKind.declare(
    CATALOG, "tp1_non_refundable_tax_credits_line_399"
)
"""TP-1 line 399 "Add lines 377.1, 389 through 392, 395 through 397, 398 and 398.1. Non-refundable
tax credits": the sum, rounded half-up to the cent; the optional lines read as 0 when blank. Signed,
as line 377.1 is. Produced by core/sum steps (`tp1_credits_line_399.yaml`) and exported by the form
for TP-1 line 406."""

TP1_CREDITS_LINES_377_1_TO_392_SUBTOTAL = AmountKind.declare(
    CATALOG, "tp1_credits_lines_377_1_to_392_subtotal"
)
"""Unprinted subtotal of the first parts of TP-1 line 399, so that the sentence of the line stays
short: lines 377.1 and 389 to 392 added up."""

TP1_CREDITS_LINES_395_TO_398_1_SUBTOTAL = AmountKind.declare(
    CATALOG, "tp1_credits_lines_395_to_398_1_subtotal"
)
"""Unprinted subtotal of the last parts of TP-1 line 399, so that its sentence stays short:
lines 395 to 398.1 added up."""

SCHEDULE_K_COLUMN_LOWER_BOUND_LINE_78_WITHOUT_SPOUSE = AmountKind.declare(
    CATALOG, "schedule_k_column_lower_bound_line_78_without_spouse", non_negative=True
)
"""Schedule K line 78, table "Individual without a spouse on December 31": the printed lower bound
of the column that line 77 (a copy of line 48) falls in, 0.00 under column A ($5,000 or less) and
5,000.00 under column B (more than $5,000). One core/bracket_column_lower_bound
(`tp1_schedule_k_line_78.yaml`)."""

SCHEDULE_K_COLUMN_LOWER_BOUND_LINE_78_WITH_SPOUSE = AmountKind.declare(
    CATALOG, "schedule_k_column_lower_bound_line_78_with_spouse", non_negative=True
)
"""Schedule K line 78, table "Individual with a spouse on December 31": the printed lower bound of
the column that line 77 falls in, 0.00 under column A and 5,000.00 under column B. One
core/bracket_column_lower_bound (`tp1_schedule_k_with_spouse_line_78.yaml`)."""

SCHEDULE_K_COLUMN_LOWER_BOUND_LINE_78 = AmountKind.declare(
    CATALOG, "schedule_k_column_lower_bound_line_78", non_negative=True
)
"""Schedule K line 78, the printed lower bound of the column that line 77 (a copy of line 48) falls
in, of the table that applies: the one with a spouse for a filer who had a spouse on December 31,
the one without otherwise. One core/choose_by_count on the spouse answer
(`tp1_schedule_k_line_78.yaml`)."""

SCHEDULE_K_INCOME_OVER_LOWER_BOUND_LINE_79 = AmountKind.declare(
    CATALOG, "schedule_k_income_over_lower_bound_line_79", non_negative=True
)
"""Schedule K line 79, "Subtract line 78 from line 77": the part of line 48 over the column's lower
bound, rounded half-up to the cent. One core/subtract_not_below_zero
(`tp1_schedule_k_line_79.yaml`)."""

SCHEDULE_K_COLUMN_RATE_LINE_80_WITHOUT_SPOUSE = AmountKind.declare(
    CATALOG, "schedule_k_column_rate_line_80_without_spouse", non_negative=True
)
"""Schedule K line 80, table "Individual without a spouse on December 31", the row "x 80 | 7.84% |
11.76%": the printed rate of the column that line 48 falls in. One core/bracket_column_rate
(`tp1_schedule_k_line_80.yaml`)."""

SCHEDULE_K_COLUMN_RATE_LINE_80_WITH_SPOUSE = AmountKind.declare(
    CATALOG, "schedule_k_column_rate_line_80_with_spouse", non_negative=True
)
"""Schedule K line 80, table "Individual with a spouse on December 31", the row "x 80 | 3.93% |
5.89%": the printed rate of the column that line 48 falls in. One core/bracket_column_rate
(`tp1_schedule_k_with_spouse_line_80.yaml`)."""

SCHEDULE_K_COLUMN_RATE_LINE_80 = AmountKind.declare(
    CATALOG, "schedule_k_column_rate_line_80", non_negative=True
)
"""Schedule K line 80, the printed rate of the column that line 48 falls in, of the table that
applies (with or without a spouse on December 31). One core/choose_by_count on the spouse answer
(`tp1_schedule_k_line_80.yaml`)."""

SCHEDULE_K_PREMIUM_ON_EXCESS_LINE_81 = AmountKind.declare(
    CATALOG, "schedule_k_premium_on_excess_line_81", non_negative=True
)
"""Schedule K line 81, "Multiply line 79 by line 80": line 79 times the column's rate, rounded
half-up to the cent. One core/multiply_by_rate (`tp1_schedule_k_line_81.yaml`)."""

SCHEDULE_K_COLUMN_CONSTANT_LINE_82_WITHOUT_SPOUSE = AmountKind.declare(
    CATALOG, "schedule_k_column_constant_line_82_without_spouse", non_negative=True
)
"""Schedule K line 82, table "Individual without a spouse on December 31", "+ 82 | 000 00 | 392
00": the printed constant of the column that line 48 falls in (0.00 and 392.00), taken as printed.
One core/bracket_column_tax_at_start (`tp1_schedule_k_line_82.yaml`)."""

SCHEDULE_K_COLUMN_CONSTANT_LINE_82_WITH_SPOUSE = AmountKind.declare(
    CATALOG, "schedule_k_column_constant_line_82_with_spouse", non_negative=True
)
"""Schedule K line 82, table "Individual with a spouse on December 31", "+ 82 | 000 00 | 196 50":
the printed constant of the column that line 48 falls in (0.00 and 196.50), taken as printed. One
core/bracket_column_tax_at_start (`tp1_schedule_k_with_spouse_line_82.yaml`)."""

SCHEDULE_K_COLUMN_CONSTANT_LINE_82 = AmountKind.declare(
    CATALOG, "schedule_k_column_constant_line_82", non_negative=True
)
"""Schedule K line 82, the printed constant of the column that line 48 falls in, of the table that
applies (with or without a spouse on December 31), taken as printed. One core/choose_by_count on
the spouse answer (`tp1_schedule_k_line_82.yaml`)."""

SCHEDULE_K_COLUMN_PREMIUM_BEFORE_MAXIMUM = AmountKind.declare(
    CATALOG, "schedule_k_column_premium_before_maximum", non_negative=True
)
"""Schedule K line 83, "Add lines 81 and 82 (maximum $766)", before the maximum: the two lines
added, rounded half-up to the cent. One core/sum, the first step of `tp1_schedule_k_line_83.yaml`;
engine-internal, not a line of the form. It is above 766 for a line 48 over about $8,180."""

SCHEDULE_K_COLUMN_PREMIUM_LINE_83 = AmountKind.declare(
    CATALOG, "schedule_k_column_premium_line_83", non_negative=True
)
"""Schedule K line 83, "Add lines 81 and 82 (maximum $766)": the lesser of the two lines added and
the printed maximum of line 83. One core/lesser_of, the last step of
`tp1_schedule_k_line_83.yaml`."""

SCHEDULE_K_MAXIMUM_PREMIUM_LINE_83 = AmountKind.declare(
    CATALOG, "schedule_k_maximum_premium_line_83", non_negative=True
)
"""The printed maximum of Schedule K line 83 (766.00), taken as printed from
`ca-qc/schedule_k_line_83_maximum` and never recomputed. One core/credit_amount, the second step of
`tp1_schedule_k_line_83.yaml`; engine-internal, not a line of the form."""

SCHEDULE_K_MONTHS_IN_YEAR_LINE_85 = AmountKind.declare(
    CATALOG, "schedule_k_months_in_year_line_85", non_negative=True
)
"""The printed 12 of Schedule K line 85, "Amount from line 84 x Number of months entered in box 62 /
12", in months: the months of the year, taken as printed from the
`ca-qc/schedule_k_months_in_year_line_85` dataset. One core/credit_amount
(`tp1_schedule_k_line_85.yaml`); it is not a line of the form."""

SCHEDULE_K_PREMIUM_FOR_MONTHS_LINE_85 = AmountKind.declare(
    CATALOG, "schedule_k_premium_for_months_line_85", non_negative=True
)
"""Schedule K line 85, "Amount from line 84 x Number of months entered in box 62 / 12": line 84
times the months checked in the year over 12, formed as one exact fraction and rounded once,
half-up to the cent. One core/apply_ratio (`tp1_schedule_k_line_85.yaml`)."""

SCHEDULE_K_PREMIUM_AFTER_MONTHS_LINE_86 = AmountKind.declare(
    CATALOG, "schedule_k_premium_after_months_line_86", non_negative=True
)
"""Schedule K line 86, "Subtract line 85 from line 84": the premium left after the months covered by
a group plan, rounded half-up to the cent. One core/subtract (`tp1_schedule_k_line_86.yaml`)."""

SCHEDULE_K_MAXIMUM_PREMIUM_LINE_87 = AmountKind.declare(
    CATALOG, "schedule_k_maximum_premium_line_87", non_negative=True
)
"""Schedule K line 87, "Maximum premium for 2025": the printed 755.00, taken as printed from
`ca-qc/schedule_k_line_87_maximum` and never recomputed. One core/credit_amount
(`tp1_schedule_k_line_87.yaml`)."""

SCHEDULE_K_MONTHLY_AMOUNT_BOX_60 = AmountKind.declare(
    CATALOG, "schedule_k_monthly_amount_box_60", non_negative=True
)
"""The printed 62.00 of the Schedule K line 88 row "Number of months entered in box 60 x $62.00":
the amount for each month, taken as printed from `ca-qc/schedule_k_monthly_amount_box_60`. One
core/credit_amount (`tp1_schedule_k_line_88_box_60.yaml`); it is not a line of the form."""

SCHEDULE_K_AMOUNT_FOR_MONTHS_BOX_60 = AmountKind.declare(
    CATALOG, "schedule_k_amount_for_months_box_60", non_negative=True
)
"""Schedule K line 88, the row "Number of months entered in box 60 x $62.00": the months of box
60 times 62.00, rounded half-up to the cent. One core/multiply
(`tp1_schedule_k_line_88_box_60.yaml`); line 88 adds the two rows."""

SCHEDULE_K_MONTHLY_AMOUNT_BOX_61 = AmountKind.declare(
    CATALOG, "schedule_k_monthly_amount_box_61", non_negative=True
)
"""The printed 63.83 of the Schedule K line 88 row "Number of months entered in box 61 x $63.83":
the amount for each month, taken as printed from `ca-qc/schedule_k_monthly_amount_box_61`. One
core/credit_amount (`tp1_schedule_k_line_88_box_61.yaml`); it is not a line of the form."""

SCHEDULE_K_AMOUNT_FOR_MONTHS_BOX_61 = AmountKind.declare(
    CATALOG, "schedule_k_amount_for_months_box_61", non_negative=True
)
"""Schedule K line 88, the row "Number of months entered in box 61 x $63.83": the months of box
61 times 63.83, rounded half-up to the cent. One core/multiply
(`tp1_schedule_k_line_88_box_61.yaml`); line 88 adds the two rows."""

SCHEDULE_K_MONTHS_PREMIUM_LINE_88 = AmountKind.declare(
    CATALOG, "schedule_k_months_premium_line_88", non_negative=True
)
"""Schedule K line 88, "Add the results": the two rows (box 60 months times 62.00 and box 61
months times 63.83) added, rounded half-up to the cent. One core/sum
(`tp1_schedule_k_line_88.yaml`)."""

SCHEDULE_K_PREMIUM_REMAINING_LINE_89 = AmountKind.declare(
    CATALOG, "schedule_k_premium_remaining_line_89", non_negative=True
)
"""Schedule K line 89, "Subtract line 88 from line 87": the maximum premium of 755.00 less the
premium of the months checked, rounded half-up to the cent. One core/subtract
(`tp1_schedule_k_line_89.yaml`)."""

SCHEDULE_K_PREMIUM_LINE_90 = AmountKind.declare(
    CATALOG, "schedule_k_premium_line_90", non_negative=True
)
"""Schedule K line 90, "Enter the amount from line 86 or line 89, whichever is less": the lesser
of the two lines. One core/lesser_of (`tp1_schedule_k_line_90.yaml`)."""

SCHEDULE_K_SPOUSE_PREMIUM_FOR_MONTHS_LINE_92 = AmountKind.declare(
    CATALOG, "schedule_k_spouse_premium_for_months_line_92", non_negative=True
)
"""Schedule K line 92, "Amount from line 91 x Number of months entered in box 76 / 12": line 91 (a
copy of line 83) times the spouse's months checked in the year over 12, formed as one exact fraction
and rounded once, half-up to the cent. One core/apply_ratio (`tp1_schedule_k_line_92.yaml`)."""

SCHEDULE_K_SPOUSE_PREMIUM_AFTER_MONTHS_LINE_93 = AmountKind.declare(
    CATALOG, "schedule_k_spouse_premium_after_months_line_93", non_negative=True
)
"""Schedule K line 93, "Subtract line 92 from line 91": the spouse's premium left after the months
covered by a group plan, rounded half-up to the cent. One core/subtract
(`tp1_schedule_k_line_93.yaml`)."""

SCHEDULE_K_SPOUSE_MAXIMUM_PREMIUM_LINE_94 = AmountKind.declare(
    CATALOG, "schedule_k_spouse_maximum_premium_line_94", non_negative=True
)
"""Schedule K line 94, "Maximum premium for 2025": the printed 755.00, taken as printed from
`ca-qc/schedule_k_line_94_maximum` and never recomputed. One core/credit_amount
(`tp1_schedule_k_line_94.yaml`)."""

SCHEDULE_K_MONTHLY_AMOUNT_BOX_74 = AmountKind.declare(
    CATALOG, "schedule_k_monthly_amount_box_74", non_negative=True
)
"""The printed 62.00 of the Schedule K line 95 row "Number of months entered in box 74 x $62.00":
the amount for each month, taken as printed from `ca-qc/schedule_k_monthly_amount_box_74`. One
core/credit_amount (`tp1_schedule_k_line_95_box_74_amount.yaml`); it is not a line of the form."""

SCHEDULE_K_AMOUNT_FOR_MONTHS_BOX_74 = AmountKind.declare(
    CATALOG, "schedule_k_amount_for_months_box_74", non_negative=True
)
"""Schedule K line 95, the row "Number of months entered in box 74 x $62.00": the months of box 74
times 62.00, rounded half-up to the cent. One core/multiply
(`tp1_schedule_k_line_95_box_74.yaml`); line 95 adds the two rows."""

SCHEDULE_K_MONTHLY_AMOUNT_BOX_75 = AmountKind.declare(
    CATALOG, "schedule_k_monthly_amount_box_75", non_negative=True
)
"""The printed 63.83 of the Schedule K line 95 row "Number of months entered in box 75 x $63.83":
the amount for each month, taken as printed from `ca-qc/schedule_k_monthly_amount_box_75`. One
core/credit_amount (`tp1_schedule_k_line_95_box_75_amount.yaml`); it is not a line of the form."""

SCHEDULE_K_AMOUNT_FOR_MONTHS_BOX_75 = AmountKind.declare(
    CATALOG, "schedule_k_amount_for_months_box_75", non_negative=True
)
"""Schedule K line 95, the row "Number of months entered in box 75 x $63.83": the months of box 75
times 63.83, rounded half-up to the cent. One core/multiply
(`tp1_schedule_k_line_95_box_75.yaml`); line 95 adds the two rows."""

SCHEDULE_K_SPOUSE_MONTHS_PREMIUM_LINE_95 = AmountKind.declare(
    CATALOG, "schedule_k_spouse_months_premium_line_95", non_negative=True
)
"""Schedule K line 95, "Add the results": the two rows (box 74 months times 62.00 and box 75 months
times 63.83) added, rounded half-up to the cent. One core/sum (`tp1_schedule_k_line_95.yaml`)."""

SCHEDULE_K_SPOUSE_PREMIUM_REMAINING_LINE_96 = AmountKind.declare(
    CATALOG, "schedule_k_spouse_premium_remaining_line_96", non_negative=True
)
"""Schedule K line 96, "Subtract line 95 from line 94": the maximum premium of 755.00 less the
premium of the spouse's months checked, rounded half-up to the cent. One core/subtract
(`tp1_schedule_k_line_96.yaml`)."""

SCHEDULE_K_SPOUSE_PREMIUM_ENTERED_LINE_97 = AmountKind.declare(
    CATALOG, "schedule_k_spouse_premium_entered_line_97", non_negative=True
)
"""Schedule K line 97, "Enter the amount from line 93 or line 96, whichever is less", as entered:
the lesser of the two lines, before the line is counted only for a filer who pays the spouse's
premium. One core/lesser_of (`tp1_schedule_k_line_97.yaml`); not a line of the form."""

SCHEDULE_K_PAYS_SPOUSE_PREMIUM_LINE_97 = CountKind.declare(
    CATALOG, "schedule_k_pays_spouse_premium_line_97", non_negative=True
)
"""Schedule K line 97, "If you wish to pay your spouse's premium, complete lines 91 through 97": 1
when the filer chose to pay it and had a spouse on December 31, 0 otherwise
(`ca-qc/schedule_k_pays_spouse_premium_conditions`). Produced by one ca/count_by_conditions
(`tp1_schedule_k_line_97.yaml`); not a line of the form."""

SCHEDULE_K_SPOUSE_PREMIUM_LINE_97 = AmountKind.declare(
    CATALOG, "schedule_k_spouse_premium_line_97", non_negative=True
)
"""Spouse's premium, Schedule K line 97 "Enter the amount from line 93 or line 96, whichever is
less": the entered figure when the filer chose to pay the spouse's premium and had a spouse on
December 31, 0 otherwise. One core/times_count (`tp1_schedule_k_line_97.yaml`); line 98 adds it.

Not triggered when the filer does not pay the spouse's premium: the line is 0 and lines 91 to 96 and
boxes 74 to 76 change nothing in the return."""

SCHEDULE_K_PREMIUM_PAYABLE_LINE_98 = AmountKind.declare(
    CATALOG, "schedule_k_premium_payable_line_98", non_negative=True
)
"""Premium payable under the Québec prescription drug insurance plan, Schedule K line 98, "Add
lines 90 and 97": line 90 and line 97 (the computed spouse's premium, 0 unless chosen) added,
rounded half-up to the cent. One core/sum (`tp1_schedule_k_line_98.yaml`). The form exports it for
TP-1 line 447."""

SCHEDULE_K_SPOUSE_PREMIUM_PAYABLE = AmountKind.declare(
    CATALOG, "schedule_k_spouse_premium_payable", non_negative=True
)
"""Spouse's premium payable, Schedule K line 97 "Enter the amount from line 93 or line 96, whichever
is less", counted by the spouse on December 31 alone: the entered figure when the filer had a spouse
on December 31, 0 otherwise, whether or not the filer chose to pay it. One core/times_count
(`tp1_schedule_k_line_97.yaml`); not a line of the form. Schedule B Part C line 36 reads it.

Not triggered without a spouse on December 31: the figure is 0."""

TP1_INCOME_TAX_ON_TAXABLE_INCOME_LINE_401 = AmountKind.declare(
    CATALOG, "tp1_income_tax_on_taxable_income_line_401", non_negative=True
)
"""TP-1 line 401 "Income tax on taxable income. Complete Work Chart 401": the chart's line 8, which
it says to carry to line 401. Produced by one core/record_total over the chart's export
(`tp1_tax_line_401.yaml`)."""

TP1_NON_REFUNDABLE_TAX_CREDITS_LINE_406 = AmountKind.declare(
    CATALOG, "tp1_non_refundable_tax_credits_line_406"
)
"""TP-1 line 406 "Non-refundable tax credits (line 399)": the credits form's line 399, a copy.
Signed, as line 399 is. Produced by one core/record_total over the credits form's export
(`tp1_tax_line_406.yaml`)."""

TP1_LINE_413 = AmountKind.declare(CATALOG, "tp1_line_413")
"""TP-1 line 413 "Subtract line 406 from line 401": the income tax on taxable income less the
non-refundable tax credits, rounded half-up to the cent. The form prints no floor, so the figure is
signed (line 432 floors it). Produced by one core/subtract (`tp1_tax_line_413.yaml`) and exported by
the form for lines 425 and 430."""

WORK_CHART_414_CONTRIBUTIONS_INPUT_LINE_1 = AmountKind.declare(
    CATALOG, "work_chart_414_contributions_input_line_1", non_negative=True
)
"""Work Chart 414 line 1 "Contributions to authorized Québec municipal political parties (maximum
$200)", as the caller gives it: the chart's only input, optional, read as 0 when the caller gives
none (`work_chart_414_line_1_input.yaml`)."""

WORK_CHART_414_CONTRIBUTIONS_LINE_1 = AmountKind.declare(
    CATALOG, "work_chart_414_contributions_line_1", non_negative=True
)
"""Work Chart 414 line 1 "Contributions to authorized Québec municipal political parties (maximum
$200)": the contributions up to the printed maximum `ca-qc/work_chart_414_line_1_maximum` (200.00).
One core/capped_amount (`work_chart_414_line_1.yaml`)."""

WORK_CHART_414_LESSER_LINE_2 = AmountKind.declare(
    CATALOG, "work_chart_414_lesser_line_2", non_negative=True
)
"""Work Chart 414 line 2 "Enter the amount from line 1 or $50, whichever is less": line 1 up to the
printed `ca-qc/work_chart_414_line_2_limit` (50.00). One core/capped_amount
(`work_chart_414_line_2.yaml`)."""

WORK_CHART_414_LINE_10 = AmountKind.declare(CATALOG, "work_chart_414_line_10", non_negative=True)
"""Work Chart 414 line 10, line 2 "x 85% = 10": line 2 times the printed 85%
(`ca-qc/work_chart_414_line_10_rate`), rounded half-up to the cent by the dataset. One
core/apply_rate (`work_chart_414_line_10.yaml`)."""

WORK_CHART_414_REMAINDER_LINE_3 = AmountKind.declare(
    CATALOG, "work_chart_414_remainder_line_3", non_negative=True
)
"""Work Chart 414 line 3 "Subtract line 2 from line 1": line 1 less line 2, rounded half-up to the
cent. Line 2 never exceeds line 1, so the result is never negative. One core/subtract
(`work_chart_414_line_3.yaml`)."""

WORK_CHART_414_LINE_11 = AmountKind.declare(CATALOG, "work_chart_414_line_11", non_negative=True)
"""Work Chart 414 line 11, line 3 "x 75% = 11": line 3 times the printed 75%
(`ca-qc/work_chart_414_line_11_rate`), rounded half-up to the cent by the dataset. One
core/apply_rate (`work_chart_414_line_11.yaml`)."""

WORK_CHART_414_CREDIT_BEFORE_MAXIMUM = AmountKind.declare(
    CATALOG, "work_chart_414_credit_before_maximum", non_negative=True
)
"""Work Chart 414 line 14, the sum before the maximum: lines 10 and 11 added, rounded half-up to the
cent. Not a printed line; the first of the two steps of line 14 (`work_chart_414_line_14.yaml`)."""

WORK_CHART_414_CREDIT_LINE_14 = AmountKind.declare(
    CATALOG, "work_chart_414_credit_line_14", non_negative=True
)
"""Work Chart 414 line 14 "Add lines 10 and 11. Carry the result to line 414 of your return (maximum
$155)": the lines added, up to the printed `ca-qc/work_chart_414_line_14_maximum` (155.00). One
core/capped_amount, the last step of `work_chart_414_line_14.yaml`; the chart exports it."""

TP1_LINE_414 = AmountKind.declare(CATALOG, "tp1_line_414", non_negative=True)
"""TP-1 line 414 "Tax credit for contributions to authorized Québec political parties": Work Chart
414 line 14, which the chart's own form exports. Another form reads an export as a record list, so
the one step is core/record_total (`tp1_tax_line_414.yaml`); the chart is always computed (0.00 with
no contributions)."""

TP1_LINE_415 = AmountKind.declare(CATALOG, "tp1_line_415", non_negative=True)
"""TP-1 line 415 "Dividend tax credit": one of the lines that line 425 adds, an optional input,
read as 0 when blank (`tp1_tax_line_425_inputs.yaml`)."""

TP1_LINE_422 = AmountKind.declare(CATALOG, "tp1_line_422", non_negative=True)
"""TP-1 line 422 "Tax credit for the acquisition of Capital régional et coopératif Desjardins
shares" (RL-26 slip, box B): one of the lines that line 425 adds, an optional input, read as 0 when
blank (`tp1_tax_line_425_inputs.yaml`)."""

TP1_LINE_424 = AmountKind.declare(CATALOG, "tp1_line_424", non_negative=True)
"""TP-1 line 424 "Tax credit for a labour-sponsored fund": one of the lines that line 425 adds, an
optional input, read as 0 when blank (`tp1_tax_line_425_inputs.yaml`)."""

TP1_LINE_425 = AmountKind.declare(CATALOG, "tp1_line_425", non_negative=True)
"""TP-1 line 425 "Add lines 414 through 424": lines 414, 415, 422 and 424 added, rounded half-up
to the cent; blank input lines read as 0. Produced by one core/sum (`tp1_tax_line_425.yaml`)."""


TP1_LINE_430 = AmountKind.declare(CATALOG, "tp1_line_430")
"""TP-1 line 430 "Subtract line 425 from line 413": signed, as the form prints no floor here (line
432 floors it). Rounded half-up to the cent. Produced by one core/subtract
(`tp1_tax_line_430.yaml`)."""

TP1_CREDITS_TRANSFERRED_BETWEEN_SPOUSES_LINE_431 = AmountKind.declare(
    CATALOG, "tp1_credits_transferred_between_spouses_line_431", non_negative=True
)
"""TP-1 line 431 "Credits transferred from one spouse to the other": an optional input a single
salary-only caller does not give; line 432 reads a blank as 0 (`tp1_tax_line_431_input.yaml`)."""

TP1_LINE_432 = AmountKind.declare(CATALOG, "tp1_line_432", non_negative=True)
"""TP-1 line 432 "Subtract line 431 from line 430": the income tax after credits, floored at 0 as
the form prints, rounded half-up to the cent. Produced by one core/subtract_not_below_zero
(`tp1_tax_line_432.yaml`) and exported by the form for line 450."""

SOLIDARITY_LIVED_ALONE_LINE_12 = CountKind.declare(
    CATALOG, "solidarity_lived_alone_line_12", non_negative=True
)
"""Solidarity tax credit answer, Schedule D line 12 "Did you live alone in a dwelling throughout
2025? (You are considered to have lived alone if everyone you lived with was under 18.)": 1 for
yes, 0 for no, read as 0 when the caller gives no answer."""

SOLIDARITY_LIVED_ALONE_CHECKED_LINE_12 = CountKind.declare(
    CATALOG, "solidarity_lived_alone_checked_line_12", non_negative=True
)
"""Solidarity tax credit answer, Schedule D line 12, checked: the answer, refused above 1 so that
the situation cannot be checked twice."""

SOLIDARITY_TENANT_OR_OWNER_LINES_32_36 = CountKind.declare(
    CATALOG, "solidarity_tenant_or_owner_lines_32_36", non_negative=True
)
"""Solidarity tax credit answer, Schedule D lines 32 and 33 (tenant or subtenant on December 31,
2025) or lines 35 and 36 (owner): 1 when the filer was a tenant, a subtenant or an owner, 0 when
neither, read as 0 when the caller gives no answer."""

SOLIDARITY_LIVED_WITH_SPOUSE_LINE_40 = CountKind.declare(
    CATALOG, "solidarity_lived_with_spouse_line_40", non_negative=True
)
"""Solidarity tax credit answer, Schedule D line 40 "On December 31, 2025, were you living with your
spouse?": 1 for yes, 0 for no. Left blank, a filer who had a spouse on December 31 is read as having
lived with them (`ca-qc/solidarity_spouse`), unless they answered yes to line 12, lived alone.

Not triggered: a spouse's own tenancy or ownership (Part B, lines 44 to 52) has no answer of its
own, the tenant or owner answer covers either spouse."""

SOLIDARITY_OCCUPANTS_LINES_33_36 = CountKind.declare(
    CATALOG, "solidarity_occupants_lines_33_36", non_negative=True
)
"""Solidarity tax credit answer, Schedule D line 33 "Number from box B of the RL-31 slip issued in
your name" or line 36 "Number of owners living in your dwelling": the number of owners or tenants,
read as 1 when the caller gives no answer."""

SOLIDARITY_LIVING_ALONE_AMOUNT_CLAIMED = AmountKind.declare(
    CATALOG, "solidarity_living_alone_amount_claimed", non_negative=True
)
"""Solidarity tax credit, living-alone amount claimed (fiche 110201, Table C.9): the living-alone
amount when the filer lived alone, 0 otherwise."""

SOLIDARITY_MORE_THAN_ONE_OCCUPANT = CountKind.declare(
    CATALOG, "solidarity_more_than_one_occupant", non_negative=True
)
"""Solidarity tax credit, more than one owner or tenant (fiche 110201, Table C.9): 1 when the number
of owners or tenants is more than one, 0 otherwise."""

SOLIDARITY_HOUSING_MULTIPLE_AMOUNT_PER_OCCUPANT = AmountKind.declare(
    CATALOG, "solidarity_housing_multiple_amount_per_occupant", non_negative=True
)
"""Solidarity tax credit, housing amount for multiple owners or tenants shared among them (fiche
110201, Table C.9): the basic housing amount for multiple owners or tenants divided by their
number."""

SOLIDARITY_HOUSING_BASIC_AMOUNT = AmountKind.declare(
    CATALOG, "solidarity_housing_basic_amount", non_negative=True
)
"""Solidarity tax credit, basic housing amount (fiche 110201, Table C.9): the single amount for one
owner or tenant, the shared multiple amount for more than one."""

SOLIDARITY_HOUSING_AMOUNT = AmountKind.declare(
    CATALOG, "solidarity_housing_amount", non_negative=True
)
"""Solidarity tax credit, housing component amount (fiche 110201, Table C.9): the basic housing
amount when the filer is a tenant, a subtenant or an owner, 0 otherwise."""

SOLIDARITY_NET_INCOME_LINE_275 = AmountKind.declare(
    CATALOG, "solidarity_net_income_line_275", non_negative=True
)
"""Solidarity tax credit, family income, the filer's own part: TP-1 line 275 "Net income", read from
the export of the TP-1 net income form (core/record_total) and added to the partner's net income."""

SOLIDARITY_SPOUSE_NET_INCOME = AmountKind.declare(
    CATALOG, "solidarity_spouse_net_income", non_negative=False
)
"""Solidarity tax credit, family income, the partner's part: Schedule D "line 275 of your spouse's
return" (if you had a spouse): the spouse's line 275 Schedule B owns (`ca-qc/spouse_line_275`).
The input is signed as typed, so the next step reads a negative figure as 0."""

SOLIDARITY_SPOUSE_NET_INCOME_LINE_275 = AmountKind.declare(
    CATALOG, "solidarity_spouse_net_income_line_275", non_negative=True
)
"""Solidarity tax credit, family income, the partner's part floored: Schedule D "line 275 of your
spouse's return" (if you had a spouse): the partner's net income floored at 0, as line 275 is on the
partner's own return, so a loss adds 0 to the family income.

Not triggered: no floor on the sum of the two figures."""

SOLIDARITY_SPOUSE_NET_INCOME_CLAIMED = AmountKind.declare(
    CATALOG, "solidarity_spouse_net_income_claimed", non_negative=True
)
"""Solidarity tax credit, family income, the partner's part counted: Schedule D "line 275 of your
spouse's return" (if you had a spouse): the partner's floored net income
(`ca-qc/solidarity_spouse_net_income_line_275`) when the filer had a spouse on December 31
(`ca-qc/solidarity_family_income_spouse`), 0 otherwise.

Not triggered: no floor on the sum with the filer's own line 275."""

SOLIDARITY_CHILDREN = CountKind.declare(CATALOG, "solidarity_children", non_negative=True)
"""Solidarity tax credit answer, Schedule D page 1 "the number of children under 18 for whom you or
your spouse received the Family Allowance" (information from Retraite Quebec), the children not in
shared custody: the form prints no line for it, so the answer has no reference; read as 0 when the
caller gives none."""

SOLIDARITY_SHARED_CUSTODY_CHILDREN = CountKind.declare(
    CATALOG, "solidarity_shared_custody_children", non_negative=True
)
"""Solidarity tax credit answer, Schedule D page 1 "the number of children under 18 for whom you or
your spouse received the Family Allowance", the children in shared custody, none of them counted in
`ca-qc/solidarity_children`: the form prints no line for it, so the answer has no reference; read as
0 when the caller gives none."""

SOLIDARITY_LIVED_WITH_SPOUSE_CHECKED_LINE_40 = CountKind.declare(
    CATALOG, "solidarity_lived_with_spouse_checked_line_40", non_negative=True
)
"""Solidarity tax credit answer, Schedule D line 40 "On December 31, 2025, were you living with your
spouse?", checked: the answer, 1 or 0, produced by `ca/yes_or_no_count` from the optional input
`ca-qc/solidarity_lived_with_spouse_line_40`, refused above 1; a blank passes on."""

SOLIDARITY_LIVED_WITH_SPOUSE_POSSIBLE = CountKind.declare(
    CATALOG, "solidarity_lived_with_spouse_possible", non_negative=True
)
"""Solidarity tax credit, Schedule D lines 12 and 40: 0 when the filer answered yes to line 12,
lived alone, and did not answer yes to line 40, 1 otherwise, by `ca/count_by_conditions`, so that a
blank line 40 is not read as living with the spouse."""

SOLIDARITY_SPOUSE = CountKind.declare(CATALOG, "solidarity_spouse", non_negative=True)
"""Solidarity tax credit, Schedule D line 40 "On December 31, 2025, were you living with your
spouse?": the checked answer times the filer having had a spouse on December 31
(`ca-qc/solidarity_family_income_spouse`), 1 or 0, so an answer of yes without a spouse is
ignored. A blank answer reads as 1 here, so a filer with a spouse counts unless they answered no or
said they lived alone (`ca-qc/solidarity_lived_with_spouse_possible`)."""

SOLIDARITY_LIVED_ALONE_CLAIMED_LINE_12 = CountKind.declare(
    CATALOG, "solidarity_lived_alone_claimed_line_12", non_negative=True
)
"""Solidarity tax credit answer, Schedule D line 12, the one claimed: the checked answer, refused
when line 40 is also yes (`ca-qc/solidarity_spouse`), since one who lives alone does not live with a
spouse."""

SOLIDARITY_FAMILY_INCOME_SPOUSE = CountKind.declare(
    CATALOG, "solidarity_family_income_spouse", non_negative=True
)
"""Had a spouse on December 31, as the solidarity credit's family income reads it (Schedule D Part B
"Complete this part only if, on December 31, 2025, you had a spouse"): the T1 identification form's
checked answer to the spouse or common-law partner on December 31 question
(`ca-qc/t1_birth_year.spouse_or_common_law_partner_on_december_31_checked`), taken by
`core/first_record_count`. It does not depend on line 40, so a spouse who did not live with the
filer still counts. Never blank, because that answer reads as 0 when left out."""

SOLIDARITY_QST_SPOUSE_AMOUNT_CLAIMED = AmountKind.declare(
    CATALOG, "solidarity_qst_spouse_amount_claimed", non_negative=True
)
"""Solidarity tax credit, spouse amount claimed (fiche 110201, Table C.9): the QST spouse amount
when the filer lived with a spouse, 0 otherwise."""

SOLIDARITY_HOUSING_MULTIPLE_AMOUNT_FOR_SPOUSE = AmountKind.declare(
    CATALOG, "solidarity_housing_multiple_amount_for_spouse", non_negative=True
)
"""Solidarity tax credit, housing amount for multiple owners or tenants, the partner's share
(fiche 110201, Table C.9): a further multiple amount when the filer lived with a spouse, 0
otherwise."""

SOLIDARITY_HOUSING_MULTIPLE_AMOUNT_FOR_HOUSEHOLD = AmountKind.declare(
    CATALOG, "solidarity_housing_multiple_amount_for_household", non_negative=True
)
"""Solidarity tax credit, housing amount for multiple owners or tenants, for the household (fiche
110201, Table C.9): the multiple amount, twice when the filer lived with a spouse, before the
division by the number of owners or tenants."""

SOLIDARITY_HOUSING_UNSHARED_AMOUNT = AmountKind.declare(
    CATALOG, "solidarity_housing_unshared_amount", non_negative=True
)
"""Solidarity tax credit, basic housing amount when it is not shared (fiche 110201, Table C.9): the
single amount, or the couple amount when the filer lived with a spouse."""

SOLIDARITY_HOUSING_CHILDREN_AMOUNT = AmountKind.declare(
    CATALOG, "solidarity_housing_children_amount", non_negative=True
)
"""Solidarity tax credit, housing supplement for the children not in shared custody (fiche 110201,
Table C.9): the child amount times their number."""

SOLIDARITY_HOUSING_SHARED_CUSTODY_CHILDREN_AMOUNT = AmountKind.declare(
    CATALOG, "solidarity_housing_shared_custody_children_amount", non_negative=True
)
"""Solidarity tax credit, housing supplement for the children in shared custody (fiche 110201, Table
C.9): the shared-custody child amount times their number."""

SOLIDARITY_HOUSING_CHILD_SUPPLEMENT = AmountKind.declare(
    CATALOG, "solidarity_housing_child_supplement", non_negative=True
)
"""Solidarity tax credit, housing supplement for children (fiche 110201, Table C.9): the two child
supplements added."""

SOLIDARITY_HOUSING_CHILD_SUPPLEMENT_CLAIMED = AmountKind.declare(
    CATALOG, "solidarity_housing_child_supplement_claimed", non_negative=True
)
"""Solidarity tax credit, housing supplement for children claimed (fiche 110201, Table C.9): the
supplement when the housing component is received, 0 otherwise."""
TP1_TOTALS_LINE_432 = AmountKind.declare(CATALOG, "tp1_totals_line_432", non_negative=True)
"""TP-1 page 5 "Amount from line 432": a copy of the tax form's line 432, the income tax after
credits. Produced by one core/record_total over the tax form's export (`tp1_totals_line_432.yaml`).
"""

TP1_HEALTH_SERVICES_FUND_LINE_446 = AmountKind.declare(
    CATALOG, "tp1_health_services_fund_line_446", non_negative=True
)
"""TP-1 line 446 "Contribution to the health services fund": Schedule F line 82, a copy. Produced by
one core/record_total over Schedule F's export (`tp1_totals_line_446.yaml`)."""

TP1_DRUG_INSURANCE_PREMIUM_LINE_447 = AmountKind.declare(
    CATALOG, "tp1_drug_insurance_premium_line_447", non_negative=True
)
"""TP-1 line 447 "Premium payable under the Québec prescription drug insurance plan": Schedule K
line 98, a copy. Produced by one core/record_total over Schedule K's export
(`tp1_totals_line_447.yaml`)."""

TP1_LINE_438 = AmountKind.declare(CATALOG, "tp1_line_438", non_negative=True)
"""TP-1 line 438, one of the lines that line 450 adds ("Add lines 432 through 447"): the annual
registration fee for the enterprise register. One optional input a salary-only caller does not give;
line 450 reads a blank as 0 (`tp1_totals_line_450_inputs.yaml`)."""

TP1_LINE_439 = AmountKind.declare(CATALOG, "tp1_line_439", non_negative=True)
"""TP-1 line 439, one of the lines that line 450 adds ("Add lines 432 through 447"): the QPIP
premium on income from self-employment or employment outside Quebec. One optional input a
salary-only caller does not give; line 450 reads a blank as 0 (`tp1_totals_line_450_inputs.yaml`).
"""

TP1_LINE_441 = AmountKind.declare(CATALOG, "tp1_line_441", non_negative=True)
"""TP-1 line 441, one of the lines that line 450 adds ("Add lines 432 through 447"): advance
payments of tax credits. One optional input a salary-only caller does not give; line 450 reads a
blank as 0 (`tp1_totals_line_450_inputs.yaml`)."""

TP1_LINE_443 = AmountKind.declare(CATALOG, "tp1_line_443", non_negative=True)
"""TP-1 line 443, one of the lines that line 450 adds ("Add lines 432 through 447"): special taxes
and tax adjustment. One optional input a salary-only caller does not give; line 450 reads a blank as
0 (`tp1_totals_line_450_inputs.yaml`)."""

TP1_LINE_445 = AmountKind.declare(CATALOG, "tp1_line_445", non_negative=True)
"""TP-1 line 445, one of the lines that line 450 adds ("Add lines 432 through 447"): the QPP
contribution on income from self-employment. One optional input a salary-only caller does not give;
line 450 reads a blank as 0 (`tp1_totals_line_450_inputs.yaml`)."""

TP1_INCOME_TAX_AND_CONTRIBUTIONS_LINE_450 = AmountKind.declare(
    CATALOG, "tp1_income_tax_and_contributions_line_450", non_negative=True
)
"""TP-1 line 450 "Add lines 432 through 447. Income tax and contributions": rounded half-up to the
cent. Produced by one core/sum (`tp1_totals_line_450.yaml`)."""

TP1_WORK_PREMIUM_TAX_CREDITS_LINE_456 = AmountKind.declare(
    CATALOG, "tp1_work_premium_tax_credits_line_456", non_negative=True
)
"""TP-1 line 456 "Tax credits respecting the work premium": Schedule P line 90, a copy. Produced by
one core/record_total over Schedule P's export (`tp1_totals_line_456.yaml`)."""

TP1_LINE_451_2 = AmountKind.declare(CATALOG, "tp1_line_451_2", non_negative=True)
"""TP-1 line 451.2, one of the lines that line 465 adds ("Add lines 451.2 through 463"): Quebec
income tax withheld at source after line 451.1. One optional input a salary-only caller does not
give; line 465 reads a blank as 0 (`tp1_totals_line_465_inputs.yaml`)."""

TP1_LINE_451_3 = AmountKind.declare(CATALOG, "tp1_line_451_3", non_negative=True)
"""TP-1 line 451.3, one of the lines that line 465 adds ("Add lines 451.2 through 463"): Quebec
income tax withholding transferred by the spouse. One optional input a salary-only caller does not
give; line 465 reads a blank as 0 (`tp1_totals_line_465_inputs.yaml`)."""

TP1_LINE_452 = AmountKind.declare(CATALOG, "tp1_line_452", non_negative=True)
"""TP-1 line 452, one of the lines that line 465 adds ("Add lines 451.2 through 463"): the QPP or
CPP overpayment. One optional input a salary-only caller does not give; line 465 reads a blank as 0
(`tp1_totals_line_465_inputs.yaml`)."""

TP1_LINE_453 = AmountKind.declare(CATALOG, "tp1_line_453", non_negative=True)
"""TP-1 line 453, one of the lines that line 465 adds ("Add lines 451.2 through 463"): income tax
paid in instalments. One optional input a salary-only caller does not give; line 465 reads a blank
as 0 (`tp1_totals_line_465_inputs.yaml`)."""

TP1_LINE_454 = AmountKind.declare(CATALOG, "tp1_line_454", non_negative=True)
"""TP-1 line 454, one of the lines that line 465 adds ("Add lines 451.2 through 463"): the
transferable portion of the income tax withheld for another province. One optional input a
salary-only caller does not give; line 465 reads a blank as 0 (`tp1_totals_line_465_inputs.yaml`).
"""

TP1_LINE_455 = AmountKind.declare(CATALOG, "tp1_line_455", non_negative=True)
"""TP-1 line 455, one of the lines that line 465 adds ("Add lines 451.2 through 463"): the tax
credit for childcare expenses. One optional input a salary-only caller does not give; line 465 reads
a blank as 0 (`tp1_totals_line_465_inputs.yaml`)."""

TP1_NET_BUSINESS_INCOME_SCHEDULE_L_LINE_27 = AmountKind.declare(
    CATALOG, "tp1_net_business_income_schedule_l_line_27", non_negative=True
)
"""Net business income (Schedule L line 27), one of the three amounts TP-1 line 457 tests against
$2,000. Schedule L is not computed, so it is an optional input a salary-only caller does not give;
line 457 reads a blank as 0 (`tp1_totals_line_457_inputs.yaml`). Schedule R line 10 enters 0 for a
negative amount, so the figure is given as 0 for a loss."""

TP1_FAMILY_RESOURCE_EARNINGS_SCHEDULE_L_LINE_40 = AmountKind.declare(
    CATALOG, "tp1_family_resource_earnings_schedule_l_line_40", non_negative=True
)
"""Insurable earnings of a person responsible for a family-type resource or an intermediate
resource (Schedule L line 40), one of the three amounts TP-1 line 457 tests against $2,000. An
optional input a salary-only caller does not give; line 457 reads a blank as 0
(`tp1_totals_line_457_inputs.yaml`)."""

TP1_RL1_SLIP_BOX_I = AmountKind.declare(CATALOG, "tp1_rl1_slip_box_i", non_negative=True)
"""RL-1 slip box I, the employment income subject to the QPIP that Schedule R line 14 totals ("Total
of the amounts from box I of your RL-1 slips (if box I is blank, use the amount from box A of the
RL-1 slip)"), which TP-1 line 457 tests against $2,000. An optional input a salary-only caller does
not give; line 457 then takes line 101 (`tp1_totals_line_457_inputs.yaml`)."""

TP1_EMPLOYMENT_INCOME_FOR_LINE_457 = AmountKind.declare(
    CATALOG, "tp1_employment_income_for_line_457", non_negative=True
)
"""TP-1 line 457: the employment income of line 101 of the return (the RL-1 box A figure), read as
the export of the income form (`tp1_totals_line_457.yaml`); it is the figure taken when box I is
blank. It prints no line of its own."""

TP1_QPIP_EMPLOYMENT_INCOME_FOR_LINE_457 = AmountKind.declare(
    CATALOG, "tp1_qpip_employment_income_for_line_457", non_negative=True
)
"""TP-1 line 457: the employment income subject to the QPIP, the RL-1 box I figure the caller gave
or, when it is blank, line 101 (`tp1_totals_line_457.yaml`). It prints no line of its own."""

TP1_LINE_97_FOR_LINE_457 = AmountKind.declare(
    CATALOG, "tp1_line_97_for_line_457", non_negative=True
)
"""TP-1 line 457: the QPIP premium of line 97, read as the export of the income form
(`tp1_totals_line_457.yaml`). It prints no line of its own."""

TP1_LINE_457_INCOME_TOTAL = AmountKind.declare(
    CATALOG, "tp1_line_457_income_total", non_negative=True
)
"""TP-1 line 457: the total of the net business income, the employment income subject to the QPIP
and the insurable earnings of a family-type resource that the guide tests against $2,000, unrounded
(the form prints no line for it)."""

TP1_LINE_457_UNDER_THRESHOLD_COUNT = CountKind.declare(
    CATALOG, "tp1_line_457_under_threshold_count", non_negative=True
)
"""TP-1 line 457: 1 when the total of the three amounts is less than $2,000 (the whole of line 97
is carried to line 457), else 0 (only the excess over the maximum premium is)."""

TP1_LINE_457_MAXIMUM_PREMIUM = AmountKind.declare(
    CATALOG, "tp1_line_457_maximum_premium", non_negative=True
)
"""TP-1 line 457, the maximum QPIP premium the guide prints ($484.12 for 2025), claimed whole."""

TP1_LINE_97_WITHIN_MAXIMUM_FOR_LINE_457 = AmountKind.declare(
    CATALOG, "tp1_line_97_within_maximum_for_line_457", non_negative=True
)
"""TP-1 line 457: line 97 or the maximum premium, whichever is less, unrounded (the form prints no
line for it)."""

TP1_LINE_457_EXCESS = AmountKind.declare(CATALOG, "tp1_line_457_excess", non_negative=True)
"""TP-1 line 457: the excess of line 97 over the maximum premium, unrounded (the form prints no line
for it)."""

TP1_LINE_457 = AmountKind.declare(CATALOG, "tp1_line_457", non_negative=True)
"""TP-1 line 457, "QPIP overpayment", one of the lines that line 465 adds ("Add lines 451.2 through
463"): line 97 when the total of the net business income, the employment income subject to the QPIP
and the earnings of a family-type resource is less than $2,000, else the excess of line 97 over the
maximum premium (guide, line 457). Produced by `tp1_totals_line_457.yaml`, exported by the totals
form, and read by the return summary."""

TP1_LINE_458 = AmountKind.declare(CATALOG, "tp1_line_458", non_negative=True)
"""TP-1 line 458, one of the lines that line 465 adds ("Add lines 451.2 through 463"): the tax
credit for home-support services for seniors. One optional input a salary-only caller does not give;
line 465 reads a blank as 0 (`tp1_totals_line_465_inputs.yaml`)."""

TP1_LINE_459 = AmountKind.declare(CATALOG, "tp1_line_459", non_negative=True)
"""TP-1 line 459, one of the lines that line 465 adds ("Add lines 451.2 through 463"): the QST
rebate for employees and partners. One optional input a salary-only caller does not give; line 465
reads a blank as 0 (`tp1_totals_line_465_inputs.yaml`)."""

TP1_LINE_460 = AmountKind.declare(CATALOG, "tp1_line_460", non_negative=True)
"""TP-1 line 460, one of the lines that line 465 adds ("Add lines 451.2 through 463"): the tax
shield. One optional input a salary-only caller does not give; line 465 reads a blank as 0
(`tp1_totals_line_465_inputs.yaml`)."""

TP1_LINE_462 = AmountKind.declare(CATALOG, "tp1_line_462", non_negative=True)
"""TP-1 line 462, one of the lines that line 465 adds ("Add lines 451.2 through 463"): other
credits. One optional input a salary-only caller does not give; line 465 reads a blank as 0
(`tp1_totals_line_465_inputs.yaml`)."""

TP1_LINE_463 = AmountKind.declare(CATALOG, "tp1_line_463", non_negative=True)
"""TP-1 line 463, one of the lines that line 465 adds ("Add lines 451.2 through 463"): the senior
assistance tax credit. One optional input a salary-only caller does not give; line 465 reads a blank
as 0 (`tp1_totals_line_465_inputs.yaml`)."""

TP1_INCOME_TAX_PAID_AND_OTHER_CREDITS_LINE_465 = AmountKind.declare(
    CATALOG, "tp1_income_tax_paid_and_other_credits_line_465", non_negative=True
)
"""TP-1 line 465 "Add lines 451.2 through 463. Income tax paid and other credits": rounded half-up
to the cent. Produced by core/sum steps (`tp1_totals_line_465.yaml`)."""

TP1_TOTALS_LINES_451_2_TO_456_SUBTOTAL = AmountKind.declare(
    CATALOG, "tp1_totals_lines_451_2_to_456_subtotal", non_negative=True
)
"""Unprinted subtotal of the first parts of TP-1 line 465, so that the sentence of the line stays
short: lines 451.2 to 456 added up."""

TP1_TOTALS_LINES_457_TO_463_SUBTOTAL = AmountKind.declare(
    CATALOG, "tp1_totals_lines_457_to_463_subtotal", non_negative=True
)
"""Unprinted subtotal of the last parts of TP-1 line 465, so that its sentence stays short:
lines 457 to 463 added up."""

TP1_FINANCIAL_COMPENSATION_LINE_466 = AmountKind.declare(
    CATALOG, "tp1_financial_compensation_line_466", non_negative=True
)
"""TP-1 line 466 "Financial compensation for home-support services": an optional input a salary-only
caller does not give; line 468 reads a blank as 0 (`tp1_totals_line_466_input.yaml`)."""

TP1_LINE_468 = AmountKind.declare(CATALOG, "tp1_line_468", non_negative=True)
"""TP-1 line 468 "Add lines 465 and 466": rounded half-up to the cent. Produced by one core/sum
(`tp1_totals_line_468.yaml`)."""

TP1_LINE_470 = AmountKind.declare(CATALOG, "tp1_line_470")
"""TP-1 line 470 "Subtract line 468 from line 450": signed, as the form prints no floor (negative is
a refund, positive a balance due). Rounded half-up to the cent. Produced by one core/subtract
(`tp1_totals_line_470.yaml`)."""

TP1_ZERO_LINE_474_475 = AmountKind.declare(CATALOG, "tp1_zero_line_474_475", non_negative=True)
"""The "0" of the other side of the sign of line 470, for TP-1 lines 474 and 475: the `ca-
qc/tp1_zero_line_474_475` dataset's amount. Not a line of the form. Produced by one
core/credit_amount (`tp1_totals_zero_line_474_475.yaml`)."""

TP1_LINE_475 = AmountKind.declare(CATALOG, "tp1_line_475", non_negative=True)
"""TP-1 line 475 "Amount from line 470, if it is positive": the greater of line 470 and 0. Produced
by one core/greater_of (`tp1_totals_line_475.yaml`)."""

TP1_LINE_474 = AmountKind.declare(CATALOG, "tp1_line_474", non_negative=True)
"""TP-1 line 474 "Amount from line 470, if it is negative": the refund as a positive figure, 0 less
line 470 not below 0. Produced by one core/subtract_not_below_zero (`tp1_totals_line_474.yaml`)."""

TP1_REFUND_TRANSFERRED_TO_SPOUSE_LINE_476 = AmountKind.declare(
    CATALOG, "tp1_refund_transferred_to_spouse_line_476", non_negative=True
)
"""TP-1 line 476 "Refund transferred to your spouse": an optional input a single filer does not
give; line 478 reads a blank as 0 (`tp1_totals_line_476_input.yaml`)."""

TP1_AMOUNT_TRANSFERRED_BY_SPOUSE_LINE_477 = AmountKind.declare(
    CATALOG, "tp1_amount_transferred_by_spouse_line_477", non_negative=True
)
"""TP-1 line 477 "Amount transferred by your spouse": an optional input a single filer does not
give; line 479 reads a blank as 0 (`tp1_totals_line_477_input.yaml`)."""

TP1_REFUND_LINE_478 = AmountKind.declare(CATALOG, "tp1_refund_line_478")
"""TP-1 line 478 "Subtract line 476 from line 474. Refund": rounded half-up to the cent, signed as
given. Produced by one core/subtract (`tp1_totals_line_478.yaml`) and exported by the form."""

TP1_BALANCE_DUE_LINE_479 = AmountKind.declare(CATALOG, "tp1_balance_due_line_479")
"""TP-1 line 479 "Subtract line 477 from line 475. Balance due": rounded half-up to the cent, signed
as given. The "not required to pay a balance of less than $2" note is a payment note and is not
built. Produced by one core/subtract (`tp1_totals_line_479.yaml`) and exported by the form."""

FEDERAL_REFUND_OR_BALANCE_OWING_RETURN = AmountKind.declare(
    CATALOG, "federal_refund_or_balance_owing_return"
)
"""Quebec return summary: 5005-R line 172 "Refund or balance owing", read from the form's export
(signed: negative is a refund, positive a balance owing). One core/record_total (`return.yaml`)."""

TP1_INCOME_TAX_AND_CONTRIBUTIONS_RETURN = AmountKind.declare(
    CATALOG, "tp1_income_tax_and_contributions_return", non_negative=True
)
"""Quebec return summary: TP-1 line 450 "Income tax and contributions", read from the totals form's
export. One core/record_total (`return.yaml`)."""

TP1_INCOME_TAX_LESS_CREDITS_RETURN = AmountKind.declare(
    CATALOG, "tp1_income_tax_less_credits_return"
)
"""Quebec return summary: TP-1 line 470 "Subtract line 468 from line 450", read from the totals
form's export (signed: negative is a refund, positive a balance due). One core/record_total
(`return.yaml`)."""

FEDERAL_TOTAL_PAYABLE_RETURN = AmountKind.declare(
    CATALOG, "federal_total_payable_return", non_negative=True
)
"""Quebec return summary: 5005-R line 43500 "Total payable", read from the form's export. One
core/record_total (`return.yaml`)."""

TOTAL_PAYABLE = AmountKind.declare(CATALOG, "total_payable")
"""Quebec return summary: the total payable of both returns, 5005-R line 43500 plus TP-1 line 450
(the refundable Quebec abatement, line 44000, is not taken off). A `ca-qc` kind, because
`ca/total_payable` is the federal kind the shared forms declare. One core/sum (`return.yaml`); the
second output of the return."""

REFUNDABLE_QUEBEC_ABATEMENT_RETURN = AmountKind.declare(
    CATALOG, "refundable_quebec_abatement_return", non_negative=True
)
"""Quebec return summary: the refundable Quebec abatement, 5005-R line 156 and line 44000, read from
the form's export. One core/record_total (`return.yaml`)."""

INCOME_TAX_AFTER_ABATEMENT = AmountKind.declare(CATALOG, "income_tax_after_abatement")
"""Quebec income tax on the take-home basis: the total payable of both returns less the refundable
Quebec abatement (5005-R line 44000), which reduces the tax in the take-home and in the rates. The
total payable output itself stays as the forms print it. One core/subtract (`return.yaml`)."""

SOLIDARITY_CREDIT = AmountKind.declare(CATALOG, "solidarity_credit", non_negative=True)
"""Quebec return summary: the solidarity tax credit for July 2026 to June 2027, read from the
solidarity form's export and shown as its own yearly amount next to the result, not added to the
2025 refund or balance owing or the total payable. One core/record_total (`return.yaml`)."""

SCHEDULE_P_TP1_LINE_107_TOTAL = AmountKind.declare(CATALOG, "schedule_p_tp1_line_107_total")
"""The export of the other form that `schedule_p_tp1_line_107` prints, totalled
before the line rounds it half-up to the cent; a blank is read as 0."""

SCHEDULE_P_RESEARCH_GRANTS_LINE_13_TOTAL = AmountKind.declare(
    CATALOG, "schedule_p_research_grants_line_13_total"
)
"""The export of the other form that `schedule_p_research_grants_line_13` prints, totalled
before the line rounds it half-up to the cent; a blank is read as 0."""

SCHEDULE_P_WEPP_PAYMENTS_LINE_15_TOTAL = AmountKind.declare(
    CATALOG, "schedule_p_wepp_payments_line_15_total"
)
"""The export of the other form that `schedule_p_wepp_payments_line_15` prints, totalled
before the line rounds it half-up to the cent; a blank is read as 0."""

AVERAGE_TAX_RATE = AmountKind.declare(CATALOG, "average_tax_rate", non_negative=True)
"""Average tax rate on the take-home basis, the Quebec return summary's own figure (no form prints
it): the income tax (less the refundable Quebec abatement), CPP (Schedule 8 lines 25 and 28), EI
(T2204 line 16) and QPIP (5005-R line 91) together divided by the salary
(`ca/return_employment_income`), as a fraction, so 0.1598 is 15.98%. Paid credits are not in it.
It is 0 when the salary is 0."""

RETURN_QPIP_PREMIUMS = AmountKind.declare(CATALOG, "return_qpip_premiums", non_negative=True)
"""The return's own copy of the QPIP premium paid (the `ppip_premium` form's export), which the
average rate adds."""

PPIP_PREMIUM_TIER_RATE = AmountKind.declare(CATALOG, "ppip_premium_tier_rate", non_negative=True)
"""QPIP rate on a further dollar of employment income: 0.494% from the `ca-qc/ppip_premium` tier
while the earnings are inside its band, 0 at either end. Not printed on any form."""

PPIP_PREMIUM_ZERO_RATE = AmountKind.declare(CATALOG, "ppip_premium_zero_rate", non_negative=True)
"""The QPIP rate on a further dollar of employment income while the premium is claimed on the Revenu
Quebec return instead (insurable earnings under $2,000): 0, from the `ca-qc/ppip_premium_zero`
dataset. Not printed on any form."""

PPIP_MARGINAL_RATE = AmountKind.declare(CATALOG, "ppip_marginal_rate", non_negative=True)
"""QPIP rate on the take-home basis: the tier rate, or 0 while the PPIP insurable earnings are under
$2,000 and 5005-R line 91 is 0. The `ppip_premium` form's export, read by the return summary. Not
printed on any form."""

MARGINAL_NET_INCOME_RATE = AmountKind.declare(
    CATALOG, "marginal_net_income_rate", non_negative=True
)
"""Part of a further dollar of salary left in the net income and the taxable income: 1 less the QPP
first additional rate and the QPP second additional rate, which 5005-R line 22215 and TP-1 line 248
take off the income. The federal form's export
`ca/take_home_marginal_rates.marginal_net_income_rate`, totalled into the return summary's own
artifact. Not printed on any form."""

MARGINAL_FEDERAL_RATE_BEFORE_QPIP = AmountKind.declare(
    CATALOG, "marginal_federal_rate_before_qpip", non_negative=True
)
"""Federal rate on a further dollar of salary after the credits on the pension plan and EI, before
the credit on the QPIP premium. The federal form's export
`ca/take_home_marginal_rates.marginal_federal_rate`, totalled into the return summary's own
artifact. Not printed on any form."""

MARGINAL_CONTRIBUTION_RATE_BEFORE_QPIP = AmountKind.declare(
    CATALOG, "marginal_contribution_rate_before_qpip", non_negative=True
)
"""The QPP base, first additional, second additional and EI rates on a further dollar of salary. The
federal form's export `ca/take_home_marginal_rates.marginal_contribution_rate`, totalled into the
return summary's own artifact. Not printed on any form."""

MARGINAL_BASIC_FEDERAL_TAX = AmountKind.declare(
    CATALOG, "marginal_basic_federal_tax", non_negative=True
)
"""Basic federal tax, 5005-R line 42900 and line 130, totalled into the return summary's own
artifact, the base of the federal gate."""

MARGINAL_FEDERAL_GATE = AmountKind.declare(CATALOG, "marginal_federal_gate", non_negative=True)
"""Federal gate: 0 where the basic federal tax (5005-R line 42900) is 0.00 and 1 where it is at
least one cent, from the `ca/marginal_rate_gate` dataset. A plain figure, not printed on any
form."""

MARGINAL_FEDERAL_CREDIT_RATE = AmountKind.declare(
    CATALOG, "marginal_federal_credit_rate", non_negative=True
)
"""The federal non-refundable credit rate (5005-R line 119 and line 33800), as a figure. Not printed
as a line."""

MARGINAL_FEDERAL_QPIP_CREDIT_RATE = AmountKind.declare(
    CATALOG, "marginal_federal_qpip_credit_rate", non_negative=True
)
"""Federal tax a further dollar of QPIP premium takes off: the QPIP rate times the federal credit
rate (5005-R line 31205 earns the credit), before the federal gate. An exact product, not printed on
any form."""

MARGINAL_FEDERAL_QPIP_CREDIT_GATED_RATE = AmountKind.declare(
    CATALOG, "marginal_federal_qpip_credit_gated_rate", non_negative=True
)
"""The federal credit on the QPIP premium of a further dollar of salary, counted only where the
basic federal tax (line 42900) is above zero. An exact product, not printed on any form."""

MARGINAL_FEDERAL_RATE_BEFORE_ABATEMENT = AmountKind.declare(
    CATALOG, "marginal_federal_rate_before_abatement", non_negative=True
)
"""Federal rate on a further dollar of salary after the credits on the QPP, EI and QPIP, where the
basic federal tax (5005-R line 42900) is above zero, and 0 where it is not, before the refundable
Quebec abatement. A fraction (0.2 for 20%). Not printed on any form."""

MARGINAL_FEDERAL_ABATEMENT_RATE_FIGURE = AmountKind.declare(
    CATALOG, "marginal_federal_abatement_rate_figure", non_negative=True
)
"""The refundable Quebec abatement rate (5005-R line 44000, 16.5%), as a figure. Not printed as a
line."""

MARGINAL_FEDERAL_ABATEMENT_RATE = AmountKind.declare(
    CATALOG, "marginal_federal_abatement_rate", non_negative=True
)
"""Federal tax a further dollar of salary takes off through the refundable Quebec abatement: the
federal rate before the abatement times the abatement rate (line 44000 is a share of line 42900).
An exact product, not printed on any form."""

MARGINAL_FEDERAL_RATE = AmountKind.declare(CATALOG, "marginal_federal_rate", non_negative=True)
"""Federal marginal rate on the take-home basis: the federal rate on a further dollar of salary
after the credits on the QPP, EI and QPIP and the refundable Quebec abatement (5005-R line 44000),
where the basic federal tax (5005-R line 42900) is above zero, and 0 where it is not. A fraction
(0.2 for 20%). Not printed on any form."""

MARGINAL_WORK_DEDUCTION_AMOUNT = AmountKind.declare(
    CATALOG, "marginal_work_deduction_amount", non_negative=True
)
"""TP-1 line 201 (Work Chart 201 line 9), totalled into the return summary's own artifact, the base
of the deduction for workers gate."""

MARGINAL_WORK_DEDUCTION_BEFORE_MAXIMUM = AmountKind.declare(
    CATALOG, "marginal_work_deduction_before_maximum", non_negative=True
)
"""Work Chart 201 line 9 before the maximum (the 6% of line 8), totalled into the return summary's
own artifact."""

MARGINAL_WORK_DEDUCTION_EXCESS = AmountKind.declare(
    CATALOG, "marginal_work_deduction_excess", non_negative=True
)
"""What the Work Chart 201 deduction before the maximum is over line 9, not below zero: more than 0
only once the maximum cuts the deduction. Not printed on any form."""

MARGINAL_WORK_DEDUCTION_CAPPED_GATE = AmountKind.declare(
    CATALOG, "marginal_work_deduction_capped_gate", non_negative=True
)
"""Deduction for workers capped gate: 1 once the maximum cuts the deduction and 0 while it does not,
from the `ca/marginal_rate_gate` dataset. A plain figure, not printed on any form."""

MARGINAL_SALARY_GATE = AmountKind.declare(CATALOG, "marginal_salary_gate", non_negative=True)
"""Salary gate: 0 for a salary of 0.00 and 1 from one cent, from the `ca/marginal_rate_gate`
dataset. A plain figure, not printed on any form."""

MARGINAL_WORK_DEDUCTION_GATE = AmountKind.declare(
    CATALOG, "marginal_work_deduction_gate", non_negative=True
)
"""Deduction for workers gate: 1 while the deduction (Work Chart 201 line 9) is under its maximum
and 0 once it is not, from the `ca/marginal_rate_gate` dataset. A plain figure, not printed on any
form."""

MARGINAL_WORK_DEDUCTION_RATE_FIGURE = AmountKind.declare(
    CATALOG, "marginal_work_deduction_rate_figure", non_negative=True
)
"""The Work Chart 201 line 9 rate (6%), as a figure, from the `ca-qc/work_chart_201_rate` dataset.
Not printed as a line."""

MARGINAL_WORK_DEDUCTION_RATE = AmountKind.declare(
    CATALOG, "marginal_work_deduction_rate", non_negative=True
)
"""The part of a further dollar of salary the deduction for workers (TP-1 line 201) takes off the
taxable income: the Work Chart 201 rate while the deduction is under its maximum, else 0. An exact
product, not printed on any form."""

MARGINAL_TAXABLE_INCOME_RATE = AmountKind.declare(
    CATALOG, "marginal_taxable_income_rate", non_negative=True
)
"""Part of a further dollar of salary left in the TP-1 net income and taxable income (lines 275 and
299): the net income rate less the deduction for workers rate. Not printed on any form."""

MARGINAL_TP1_BRACKET_RATE = AmountKind.declare(
    CATALOG, "marginal_tp1_bracket_rate", non_negative=True
)
"""Quebec bracket rate, Work Chart 401 line 5, totalled into the return summary's own artifact. The
printed rate of the column that line 1 falls in."""

MARGINAL_TP1_TAX_AFTER_CREDITS = AmountKind.declare(
    CATALOG, "marginal_tp1_tax_after_credits", non_negative=True
)
"""TP-1 line 432, the Quebec income tax after the credits, totalled into the return summary's own
artifact, the base of the Quebec gate."""

MARGINAL_TP1_GATE = AmountKind.declare(CATALOG, "marginal_tp1_gate", non_negative=True)
"""Quebec gate: 0 where the income tax after credits (TP-1 line 432) is 0.00 and 1 where it is at
least one cent, from the `ca/marginal_rate_gate` dataset. A plain figure, not printed on any
form."""

MARGINAL_TP1_BRACKET_RATE_ON_TAXABLE_INCOME = AmountKind.declare(
    CATALOG, "marginal_tp1_bracket_rate_on_taxable_income", non_negative=True
)
"""The Quebec bracket rate on a further dollar of salary: Work Chart 401 line 5 times the part left
in the taxable income. An exact product, not printed on any form."""

MARGINAL_SCHEDULE_B_LINE_18 = AmountKind.declare(
    CATALOG, "marginal_schedule_b_line_18", non_negative=True
)
"""Schedule B line 18 "Line 10 minus line 16", the net income over the threshold, totalled into the
return summary's own artifact, the base of the age threshold gate."""

MARGINAL_SCHEDULE_B_LINE_32 = AmountKind.declare(
    CATALOG, "marginal_schedule_b_line_32", non_negative=True
)
"""Schedule B line 32, the age amount (and living-alone amount) still claimed after the reduction,
totalled into the return summary's own artifact, the base of the age amount gate. It is line 32,
not line 34: TP-1 line 361 carries line 34 signed, so the tax keeps rising with the fall of line 32
whatever the spouse's line 33 is."""

MARGINAL_SCHEDULE_B_THRESHOLD_GATE = AmountKind.declare(
    CATALOG, "marginal_schedule_b_threshold_gate", non_negative=True
)
"""Age threshold gate: 0 where Schedule B line 18 is 0.00 and 1 where it is at least one cent, from
the `ca/marginal_rate_gate` dataset. A plain figure, not printed on any form."""

MARGINAL_SCHEDULE_B_AMOUNT_GATE = AmountKind.declare(
    CATALOG, "marginal_schedule_b_amount_gate", non_negative=True
)
"""Age amount gate: 0 where Schedule B line 32 is 0.00 and 1 where it is at least one cent, from
the `ca/marginal_rate_gate` dataset. A plain figure, not printed on any form."""

MARGINAL_SCHEDULE_B_RATE = AmountKind.declare(
    CATALOG, "marginal_schedule_b_rate", non_negative=True
)
"""Schedule B line 31 "18.75%", the `ca-qc/schedule_b_line_31_rate` dataset as it is: the fall of
line 32 per dollar of net income over the threshold. A rate, with the cent rounding of the printed
box left off."""

MARGINAL_SCHEDULE_B_REDUCTION_RATE_OVER_THRESHOLD = AmountKind.declare(
    CATALOG, "marginal_schedule_b_reduction_rate_over_threshold", non_negative=True
)
"""The Schedule B reduction rate where the net income is over the threshold, 0 at or under it. An
exact product, not printed on any form."""

MARGINAL_SCHEDULE_B_REDUCTION_RATE = AmountKind.declare(
    CATALOG, "marginal_schedule_b_reduction_rate", non_negative=True
)
"""Fall of Schedule B line 32 on a further dollar of net income: the reduction rate where net
income is over the threshold and an amount is still claimed, 0 otherwise. An exact product, not
printed on any form."""

MARGINAL_SCHEDULE_B_NET_INCOME_RATE = AmountKind.declare(
    CATALOG, "marginal_schedule_b_net_income_rate", non_negative=True
)
"""Fall of Schedule B line 32 on a further dollar of salary: its fall per dollar of net income
times the part of the dollar left in the net income. An exact product, not printed on any form."""

MARGINAL_TP1_CREDIT_RATE = AmountKind.declare(
    CATALOG, "marginal_tp1_credit_rate", non_negative=True
)
"""TP-1 line 377.1 "14%", the `ca-qc/tp1_line_377_1_rate` dataset as it is: the rate at which the
Quebec age amount is a credit. A rate, with the cent rounding of the printed box left off."""

MARGINAL_TP1_AGE_CREDIT_RATE = AmountKind.declare(
    CATALOG, "marginal_tp1_age_credit_rate", non_negative=True
)
"""Quebec tax a further dollar of salary adds through the Schedule B age amount: the fall of line
32 times the Quebec credit rate (TP-1 line 377.1). An exact product, not printed on any form."""

MARGINAL_CAREER_EXTENSION_LINE_38 = AmountKind.declare(
    CATALOG, "marginal_career_extension_line_38", non_negative=True
)
"""TP-752.PC-V line 38 "Subtract $57,660 from line 36", the net income over the threshold, totalled
into the return summary's own artifact, the base of the career extension threshold gate."""

MARGINAL_CAREER_EXTENSION_LINE_40 = AmountKind.declare(
    CATALOG, "marginal_career_extension_line_40", non_negative=True
)
"""TP-752.PC-V line 40 "Subtract line 39 from line 35", the credit after the reduction and before
the tax limit of line 49, totalled into the return summary's own artifact, the base of the career
extension amount gate."""

MARGINAL_CAREER_EXTENSION_THRESHOLD_GATE = AmountKind.declare(
    CATALOG, "marginal_career_extension_threshold_gate", non_negative=True
)
"""Career extension threshold gate: 0 where TP-752.PC-V line 38 is 0.00 and 1 where it is at least
one cent, from the `ca/marginal_rate_gate` dataset. A plain figure, not printed on any form."""

MARGINAL_CAREER_EXTENSION_AMOUNT_GATE = AmountKind.declare(
    CATALOG, "marginal_career_extension_amount_gate", non_negative=True
)
"""Career extension amount gate: 0 where TP-752.PC-V line 40 is 0.00 and 1 where it is at least one
cent, from the `ca/marginal_rate_gate` dataset. A plain figure, not printed on any form."""

MARGINAL_CAREER_EXTENSION_RATE = AmountKind.declare(
    CATALOG, "marginal_career_extension_rate", non_negative=True
)
"""TP-752.PC-V line 39 "7%", the `ca-qc/tp752_pc_line_39_rate` dataset as it is: the fall of line
40 per dollar of net income over the threshold. A rate, with the cent rounding of the printed box
left off."""

MARGINAL_CAREER_EXTENSION_REDUCTION_RATE_OVER_THRESHOLD = AmountKind.declare(
    CATALOG, "marginal_career_extension_reduction_rate_over_threshold", non_negative=True
)
"""The career extension reduction rate where the net income is over the threshold, 0 at or under
it. An exact product, not printed on any form."""

MARGINAL_CAREER_EXTENSION_REDUCTION_RATE = AmountKind.declare(
    CATALOG, "marginal_career_extension_reduction_rate", non_negative=True
)
"""Fall of the career extension credit on a further dollar of net income: the reduction rate where
net income is over the threshold and a credit is still left (line 40 above 0), 0 otherwise. An
exact product, not printed on any form."""

MARGINAL_TP1_CAREER_EXTENSION_CREDIT_RATE = AmountKind.declare(
    CATALOG, "marginal_tp1_career_extension_credit_rate", non_negative=True
)
"""Quebec tax a further dollar of salary adds through the career extension credit: its fall per
dollar of net income times the part of the dollar left in the net income (the credit reduces TP-1
line 399 dollar for dollar, so no credit rate applies). An exact product, not printed on any
form."""

MARGINAL_TP1_RATE_BEFORE_GATE = AmountKind.declare(
    CATALOG, "marginal_tp1_rate_before_gate", non_negative=True
)
"""Quebec tax rate on a further dollar of salary before the line 432 gate: the Work Chart 401 rate
on the taxable income plus the two terms for the credits that fall as net income rises. An exact
sum, not printed on any form."""

MARGINAL_TP1_INCOME_TAX_RATE = AmountKind.declare(
    CATALOG, "marginal_tp1_income_tax_rate", non_negative=True
)
"""Quebec income tax rate on a further dollar of salary (TP-1 line 401, with the fall of the
Schedule B age amount and of the career extension credit added), counted only where the income tax
after credits (line 432) is above zero. The other credits on the lines of TP-1 that a salary-only
filer has are fixed amounts, so they add no rate. An exact product, not printed on any form."""

MARGINAL_PREMIUM_INCOME = AmountKind.declare(CATALOG, "marginal_premium_income", non_negative=True)
"""Schedule K line 48, the income used to calculate the premium, totalled into the return summary's
own artifact, the base of the premium income gate."""

MARGINAL_PREMIUM_INCOME_GATE = AmountKind.declare(
    CATALOG, "marginal_premium_income_gate", non_negative=True
)
"""Premium income gate: 0 where the income used to calculate the premium (Schedule K line 48) is
0.00 and 1 where it is at least one cent, from the `ca/marginal_rate_gate` dataset. A plain figure,
not printed on any form."""

MARGINAL_PREMIUM_COLUMN_RATE = AmountKind.declare(
    CATALOG, "marginal_premium_column_rate", non_negative=True
)
"""Schedule K line 80, the printed rate of the column that line 48 falls in, totalled into the
return summary's own artifact."""

MARGINAL_PREMIUM_LINE_86 = AmountKind.declare(
    CATALOG, "marginal_premium_line_86", non_negative=True
)
"""Schedule K line 86, totalled into the return summary's own artifact."""

MARGINAL_PREMIUM_LINE_89 = AmountKind.declare(
    CATALOG, "marginal_premium_line_89", non_negative=True
)
"""Schedule K line 89, totalled into the return summary's own artifact."""

MARGINAL_PREMIUM_HEADROOM = AmountKind.declare(
    CATALOG, "marginal_premium_headroom", non_negative=True
)
"""What line 86 is below line 89, not below zero: 0 once the premium is at the maximum. Not printed
on any form."""

MARGINAL_PREMIUM_MAXIMUM_GATE = AmountKind.declare(
    CATALOG, "marginal_premium_maximum_gate", non_negative=True
)
"""Premium maximum gate: 1 while Schedule K line 86 is under line 89 and 0 once it is not, from the
`ca/marginal_rate_gate` dataset. A plain figure, not printed on any form."""

MARGINAL_PREMIUM_RATE_ON_INCOME_BEFORE_PAYABLE_GATE = AmountKind.declare(
    CATALOG, "marginal_premium_rate_on_income_before_payable_gate", non_negative=True
)
"""Schedule K premium rate on a further dollar of premium income before the premium payable gate:
the column rate (line 80) counted only above a line 48 of 0 and below the maximum premium. An exact
product, not printed on any form."""

MARGINAL_PREMIUM_PAYABLE_GATE = AmountKind.declare(
    CATALOG, "marginal_premium_payable_gate", non_negative=True
)
"""Premium payable gate: 0 where Schedule K line 86, the premium left after the months covered by a
group plan, is 0.00 and 1 where it is at least one cent, from the `ca/marginal_rate_gate` dataset.
A plain figure, not printed on any form."""

MARGINAL_PREMIUM_RATE_ON_INCOME = AmountKind.declare(
    CATALOG, "marginal_premium_rate_on_income", non_negative=True
)
"""Schedule K premium rate on a further dollar of premium income: the column rate (line 80) counted
only above a line 48 of 0, below the maximum premium and while a premium is payable (line 86 above
0). An exact product, not printed on any form."""

MARGINAL_PREMIUM_RATE_TIMES_MONTHS_NOT_CHECKED = AmountKind.declare(
    CATALOG, "marginal_premium_rate_times_months_not_checked", non_negative=True
)
"""Prescription drug insurance premium (TP-1 line 447) on a further dollar of salary, times the
months not checked: the premium rate on the premium income times the part of a salary dollar left
in the net income, times the months not checked. An exact product, twelve times the premium's share
of the marginal rate when none is checked; not printed on any form."""

MARGINAL_SPOUSE_PREMIUM_MONTHS_CHECKED = AmountKind.declare(
    CATALOG, "marginal_spouse_premium_months_checked", non_negative=True
)
"""Schedule K box 76, the spouse's months checked in the year, totalled into the return summary's
own artifact."""

MARGINAL_SPOUSE_PREMIUM_MONTHS_NOT_CHECKED = AmountKind.declare(
    CATALOG, "marginal_spouse_premium_months_not_checked", non_negative=True
)
"""The months of the year not checked on Schedule K box 76: the months in which the spouse's premium
is payable, so the months a further dollar of premium income is charged for."""

MARGINAL_SPOUSE_PREMIUM_RATE_ON_INCOME_TIMES_MONTHS_NOT_CHECKED = AmountKind.declare(
    CATALOG, "marginal_spouse_premium_rate_on_income_times_months_not_checked", non_negative=True
)
"""Schedule K premium rate on a further dollar of premium income before the maximum premium, times
the spouse's months not checked (line 92 takes the premium for the months checked off line 91, so
line 93 grows by this share once divided by the 12 months of the year). An exact product; the
division by 12 is made once, in the marginal rate. Not printed on any form."""

MARGINAL_SPOUSE_PREMIUM_RATE_ON_INCOME_BELOW_MAXIMUM = AmountKind.declare(
    CATALOG, "marginal_spouse_premium_rate_on_income_below_maximum", non_negative=True
)
"""Schedule K premium rate on a further dollar of premium income, scaled by the spouse's months not
checked and counted only while line 83 is below its printed maximum. An exact product, not printed
on any form."""

MARGINAL_SPOUSE_PREMIUM_LINE_93 = AmountKind.declare(
    CATALOG, "marginal_spouse_premium_line_93", non_negative=True
)
"""Schedule K line 93, totalled into the return summary's own artifact."""

MARGINAL_SPOUSE_PREMIUM_LINE_96 = AmountKind.declare(
    CATALOG, "marginal_spouse_premium_line_96", non_negative=True
)
"""Schedule K line 96, totalled into the return summary's own artifact."""

MARGINAL_SPOUSE_PREMIUM_HEADROOM = AmountKind.declare(
    CATALOG, "marginal_spouse_premium_headroom", non_negative=True
)
"""What Schedule K line 93 is below line 96, not below zero: 0 once the spouse's premium is at the
maximum. Not printed on any form."""

MARGINAL_SPOUSE_PREMIUM_MAXIMUM_GATE = AmountKind.declare(
    CATALOG, "marginal_spouse_premium_maximum_gate", non_negative=True
)
"""Spouse's premium maximum gate: 1 while Schedule K line 93 is under line 96 and 0 once it is not,
from the `ca/marginal_rate_gate` dataset. A plain figure, not printed on any form."""

MARGINAL_SPOUSE_PREMIUM_RATE_ON_INCOME_BEFORE_PAYABLE_GATE = AmountKind.declare(
    CATALOG, "marginal_spouse_premium_rate_on_income_before_payable_gate", non_negative=True
)
"""Schedule K premium rate on a further dollar of premium income before the spouse's payable gate:
the column rate (line 80) counted only above a line 48 of 0 and below the spouse's maximum premium.
An exact product, not printed on any form."""

MARGINAL_SPOUSE_PREMIUM_PAYABLE_GATE = AmountKind.declare(
    CATALOG, "marginal_spouse_premium_payable_gate", non_negative=True
)
"""Spouse's premium payable gate: 0 where Schedule K line 93, the spouse's premium left after the
months covered by a group plan, is 0.00 and 1 where it is at least one cent, from the
`ca/marginal_rate_gate` dataset. A plain figure, not printed on any form."""

MARGINAL_SPOUSE_PREMIUM_RATE_ON_INCOME_BEFORE_CHOICE = AmountKind.declare(
    CATALOG, "marginal_spouse_premium_rate_on_income_before_choice", non_negative=True
)
"""Schedule K spouse's premium rate on a further dollar of premium income before the choice to pay
it: the column rate (line 80) counted only above a line 48 of 0, below the spouse's maximum premium
and while a spouse's premium is payable (line 93 above 0). An exact product, not printed on any
form."""

MARGINAL_PAYS_SPOUSE_PREMIUM_COUNT = CountKind.declare(
    CATALOG, "marginal_pays_spouse_premium_count", non_negative=True
)
"""Whether Schedule K line 97 applies (1 when the filer chose to pay the spouse's premium and had a
spouse on December 31, 0 otherwise), read into the return summary's own artifact."""

MARGINAL_SPOUSE_PREMIUM_RATE_ON_INCOME = AmountKind.declare(
    CATALOG, "marginal_spouse_premium_rate_on_income", non_negative=True
)
"""Schedule K spouse's premium rate on a further dollar of premium income: the column rate (line 80)
counted only above a line 48 of 0, below the spouse's maximum premium, while a spouse's premium is
payable (line 93 above 0) and when the filer pays it. An exact product, not printed on any form."""

MARGINAL_SPOUSE_PREMIUM_RATE_TIMES_MONTHS_NOT_CHECKED = AmountKind.declare(
    CATALOG, "marginal_spouse_premium_rate_times_months_not_checked", non_negative=True
)
"""Spouse's prescription drug insurance premium (Schedule K line 97, carried to TP-1 line 447 by
line 98) on a further dollar of salary, times the spouse's months not checked: the spouse's premium
rate on the premium income times the part of a salary dollar left in the net income, times the
months not checked. An exact product, not printed on any form."""

MARGINAL_MEDICAL_CLAIM_LINE_40 = AmountKind.declare(
    CATALOG, "marginal_medical_claim_line_40", non_negative=True
)
"""Schedule B line 40, totalled into the return summary's own artifact."""

MARGINAL_MEDICAL_CLAIM_GATE = AmountKind.declare(
    CATALOG, "marginal_medical_claim_gate", non_negative=True
)
"""Medical claim gate: 0 where Schedule B line 40 is 0.00 and 1 where it is at least one cent, from
the `ca/marginal_rate_gate` dataset. A plain figure, not printed on any form."""

MARGINAL_MEDICAL_CLAIM_TP1_GATE = AmountKind.declare(
    CATALOG, "marginal_medical_claim_tp1_gate", non_negative=True
)
"""1 while Schedule B line 40 and the TP-1 line 432 tax are both above 0, else 0. An exact product,
not printed on any form."""

MARGINAL_MEDICAL_CLAIM_CREDIT_RATE = AmountKind.declare(
    CATALOG, "marginal_medical_claim_credit_rate", non_negative=True
)
"""TP-1 line 389 "20%", the `ca-qc/tp1_line_389_rate` dataset as it is: the rate at which the line
381 claim is a credit. A rate, with the cent rounding of the printed box left off."""

MARGINAL_MEDICAL_CLAIM_CREDIT_GATED_RATE = AmountKind.declare(
    CATALOG, "marginal_medical_claim_credit_gated_rate", non_negative=True
)
"""The line 389 rate, counted only while Schedule B line 40 and the line 432 tax are above 0. An
exact product, not printed on any form."""

MARGINAL_MEDICAL_CLAIM_SPOUSE_PREMIUM_PAYABLE = AmountKind.declare(
    CATALOG, "marginal_medical_claim_spouse_premium_payable", non_negative=True
)
"""The spouse's premium payable, counted in Schedule B line 36, totalled into the return summary's
own artifact."""

MARGINAL_MEDICAL_CLAIM_SPOUSE_PREMIUM_GATE = AmountKind.declare(
    CATALOG, "marginal_medical_claim_spouse_premium_gate", non_negative=True
)
"""1 where the spouse's premium payable is above 0, and 0 where it is 0.00 (no spouse on December
31 among the cases), from the `ca/marginal_rate_gate` dataset. A plain figure, not printed on any
form."""

MARGINAL_MEDICAL_CLAIM_SPOUSE_PREMIUM_RATE_ON_INCOME = AmountKind.declare(
    CATALOG, "marginal_medical_claim_spouse_premium_rate_on_income", non_negative=True
)
"""Spouse's premium rate on a further dollar of premium income as Schedule B line 36 counts it,
whether or not the filer pays it, times the spouse's months not checked. An exact product, not
printed on any form."""

MARGINAL_MEDICAL_CLAIM_SPOUSE_PREMIUM_RATE_TIMES_MONTHS_NOT_CHECKED = AmountKind.declare(
    CATALOG,
    "marginal_medical_claim_spouse_premium_rate_times_months_not_checked",
    non_negative=True,
)
"""Spouse's premium in Schedule B line 36 on a further dollar of salary, times the spouse's months
not checked. An exact product, not printed on any form."""

MARGINAL_MEDICAL_CLAIM_PREMIUM_RATE_TIMES_MONTHS_NOT_CHECKED = AmountKind.declare(
    CATALOG, "marginal_medical_claim_premium_rate_times_months_not_checked", non_negative=True
)
"""The filer's and the spouse's premiums on a further dollar of salary, each times its months not
checked: twelve times the rise of Schedule B line 36. An exact sum, not printed on any form."""

MARGINAL_MEDICAL_CLAIM_PREMIUM_CREDIT_RATE_TIMES_MONTHS = AmountKind.declare(
    CATALOG, "marginal_medical_claim_premium_credit_rate_times_months", non_negative=True
)
"""The credit on the rise of line 36 with the premiums, times the months of the year; it lowers the
marginal rate. An exact product, not printed on any form."""

MARGINAL_MEDICAL_CLAIM_NET_INCOME_RATE_FIGURE = AmountKind.declare(
    CATALOG, "marginal_medical_claim_net_income_rate_figure", non_negative=True
)
"""Schedule B line 39 "3%", the `ca/medical_net_income_rate` dataset as it is: the fall of the claim
per dollar of line 275. A rate, with the cent rounding of the printed box left off."""

MARGINAL_MEDICAL_CLAIM_LINE_39_RATE = AmountKind.declare(
    CATALOG, "marginal_medical_claim_line_39_rate", non_negative=True
)
"""Schedule B line 39 on a further dollar of salary: 3% of the part of the dollar left in line 275.
An exact product, not printed on any form."""

MARGINAL_MEDICAL_CLAIM_LINE_39_RATE_TIMES_MONTHS_IN_YEAR = AmountKind.declare(
    CATALOG, "marginal_medical_claim_line_39_rate_times_months_in_year", non_negative=True
)
"""The rise of line 39 on a further dollar of salary times the 12 months of the year. An exact
product, not printed on any form."""

MARGINAL_MEDICAL_CLAIM_LINE_39_CREDIT_RATE_TIMES_MONTHS = AmountKind.declare(
    CATALOG, "marginal_medical_claim_line_39_credit_rate_times_months", non_negative=True
)
"""The credit lost as line 39 rises, times the months of the year; it raises the marginal rate. An
exact product, not printed on any form."""

MARGINAL_TAX_RATE_BEFORE_CLAIM_RISE_TIMES_MONTHS_IN_YEAR = AmountKind.declare(
    CATALOG, "marginal_tax_rate_before_claim_rise_times_months_in_year", non_negative=True
)
"""The marginal tax rate times the 12 months of the year before the credit on the rise of the
medical claim is taken off. An exact sum, not printed on any form."""

MARGINAL_CONTRIBUTION_RATE = AmountKind.declare(
    CATALOG, "marginal_contribution_rate", non_negative=True
)
"""The QPP base, first additional, second additional, EI and QPIP rates on a further dollar of
salary (the contributions the take-home subtracts). Not printed on any form."""

MARGINAL_TAX_RATE = AmountKind.declare(CATALOG, "marginal_tax_rate", non_negative=True)
"""Marginal tax rate on the take-home basis: the change in the 5005-R line 43500 income tax, the
TP-1 line 450 income tax and contributions, the QPP (Schedule 8 lines 25, 12 and 22), the EI (T2204
line 16) and the QPIP premium (line 91) per further dollar of salary, the sum of the federal,
Quebec, drug insurance premium, medical expense claim and contribution rates, on the return
summary, rounded once.
Calculated from the forms' rates, not printed on any form."""

MARGINAL_PREMIUM_RATE_ON_INCOME_BEFORE_MAXIMUM = AmountKind.declare(
    CATALOG, "marginal_premium_rate_on_income_before_maximum", non_negative=True
)
"""Schedule K premium rate on a further dollar of premium income before the maximum premium: the
column rate (line 80) counted only above a line 48 of 0. An exact product, not printed on any
form."""

MARGINAL_PREMIUM_MONTHS_CHECKED = AmountKind.declare(
    CATALOG, "marginal_premium_months_checked", non_negative=True
)
"""Schedule K box 62, the months checked in the year, totalled into the return summary's own
artifact."""

MARGINAL_PREMIUM_MONTHS_IN_YEAR = AmountKind.declare(
    CATALOG, "marginal_premium_months_in_year", non_negative=True
)
"""The printed 12 of Schedule K line 85, totalled into the return summary's own artifact."""

MARGINAL_PREMIUM_MONTHS_NOT_CHECKED = AmountKind.declare(
    CATALOG, "marginal_premium_months_not_checked", non_negative=True
)
"""The months of the year not checked on Schedule K box 62: the months in which a premium is
payable, so the months a further dollar of premium income is charged for."""

MARGINAL_PREMIUM_RATE_ON_INCOME_TIMES_MONTHS_NOT_CHECKED = AmountKind.declare(
    CATALOG, "marginal_premium_rate_on_income_times_months_not_checked", non_negative=True
)
"""Schedule K premium rate on a further dollar of premium income before the maximum premium, times
the months not checked (line 85 takes the premium for the months checked off line 84, so line 86
grows by this share once divided by the 12 months of the year). An exact product; the division by
12 is made once, in the marginal rate. Not printed on any form."""

MARGINAL_RATE_BEFORE_PREMIUM_TERMS = AmountKind.declare(
    CATALOG, "marginal_rate_before_premium_terms", non_negative=True
)
"""The federal, Quebec income tax and contribution rates on a further dollar of salary, before the
drug insurance premium terms. An exact sum, not printed on any form."""

MARGINAL_RATE_BEFORE_PREMIUM_TERMS_TIMES_MONTHS_IN_YEAR = AmountKind.declare(
    CATALOG, "marginal_rate_before_premium_terms_times_months_in_year", non_negative=True
)
"""The rates before the premium terms times the 12 months of the year, so they add to the premium
terms, which are times the months not checked. An exact product, not printed on any form."""

MARGINAL_TAX_RATE_TIMES_MONTHS_IN_YEAR = AmountKind.declare(
    CATALOG, "marginal_tax_rate_times_months_in_year", non_negative=True
)
"""The marginal tax rate times the 12 months of the year, before the one division by 12 that rounds
it. An exact difference (the credit on the rise of the medical claim is taken off), not printed on
any form."""

MARGINAL_PREMIUM_BEFORE_MAXIMUM = AmountKind.declare(
    CATALOG, "marginal_premium_before_maximum", non_negative=True
)
"""Schedule K lines 81 and 82 added, before line 83's maximum, totalled into the return summary's
own artifact."""

MARGINAL_PREMIUM_LINE_83_MAXIMUM = AmountKind.declare(
    CATALOG, "marginal_premium_line_83_maximum", non_negative=True
)
"""Schedule K line 83's printed maximum premium, taken whole into the return summary's own
artifact."""

MARGINAL_PREMIUM_ROOM_UNDER_MAXIMUM = AmountKind.declare(
    CATALOG, "marginal_premium_room_under_maximum", non_negative=True
)
"""What is left of line 83's printed maximum above the sum of lines 81 and 82: 0 once the sum is at
the maximum."""

MARGINAL_PREMIUM_UNDER_MAXIMUM_GATE = AmountKind.declare(
    CATALOG, "marginal_premium_under_maximum_gate", non_negative=True
)
"""1 while the sum of lines 81 and 82 is under line 83's printed maximum (a further dollar of
premium income still raises line 83), 0 at the maximum and above."""

MARGINAL_PREMIUM_RATE_ON_INCOME_BELOW_MAXIMUM = AmountKind.declare(
    CATALOG, "marginal_premium_rate_on_income_below_maximum", non_negative=True
)
"""Schedule K premium rate on a further dollar of premium income, scaled by the months not checked
and counted only while line 83 is below its printed maximum. An exact product, not printed on any
form."""

MARGINAL_PPIP_UNDER_THRESHOLD_COUNT = CountKind.declare(
    CATALOG, "marginal_ppip_under_threshold_count"
)
"""The `ppip_premium` form's earnings test (1 while the PPIP insurable earnings are under $2,000),
read into the return summary's own artifact, so the QPIP rate is 0 where line 91 is 0."""
