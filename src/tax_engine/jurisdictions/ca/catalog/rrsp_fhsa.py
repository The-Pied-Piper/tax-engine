"""The federal catalog: the RRSP and FHSA deductions.

The RPP deduction, the RRSP contribution, limit and deduction lines, and the FHSA contribution,
transfer, limit and deduction lines.
"""

from __future__ import annotations

from tax_engine.domain.kinds import AmountKind, CountKind
from tax_engine.jurisdictions.ca.catalog.base import CATALOG

PENSION_ADJUSTMENT = AmountKind.declare(CATALOG, "pension_adjustment", non_negative=True)
"""Pension adjustment, T1 line 20600 "Pension adjustment (box 52 of all T4 slips and box 034 of all
T4A slips)": a memo carried as entered, which no step reads."""

RPP_DEDUCTION = AmountKind.declare(CATALOG, "rpp_deduction", non_negative=True)
"""Registered pension plan (RPP) deduction, T1 line 35 and line 20700 "Registered pension plan
(RPP) deduction (box 20 of all T4 slips and box 032 of all T4A slips)": the amount claimed, a
starting amount, used as typed. Guide 5000-G line 20700 sends the limit to Guide T4040, which is not
in the repo, for more than $3,500 contributed with a past-service amount for service before 1990 on
the slips, and for a previous-year amount for a period before 1990 not fully deducted; those cases
are not modelled."""

UNUSED_RRSP_CONTRIBUTIONS = AmountKind.declare(
    CATALOG, "unused_rrsp_contributions", non_negative=True
)
"""Unused RRSP contributions, Schedule 7 line 1 "Enter your unused RRSP contributions previously
reported and available to deduct for 2025 as shown on your latest notice of assessment or
reassessment, or Form T1028 for 2025": the contributions previously reported and not yet
deducted, a starting amount."""

RRSP_CONTRIBUTIONS_MARCH_TO_DECEMBER = AmountKind.declare(
    CATALOG, "rrsp_contributions_march_to_december", non_negative=True
)
"""RRSP contributions from March 4 to December 31, Schedule 7 line 2 "Enter contributions made to
your RRSP, SPP or PRPP, or to your spouse's or common-law partner's RRSP or SPP from March 4, 2025,
to December 31, 2025 (attach all receipts).": a starting amount."""

RRSP_CONTRIBUTIONS_JANUARY_TO_MARCH = AmountKind.declare(
    CATALOG, "rrsp_contributions_january_to_march", non_negative=True
)
"""RRSP contributions from January 1 to March 2, Schedule 7 line 3 "Enter contributions made to
your RRSP, SPP or PRPP, or to your spouse's or common-law partner's RRSP or SPP from January 1,
2026, to March 2, 2026 (attach all receipts).": a starting amount."""

RRSP_CONTRIBUTIONS = AmountKind.declare(CATALOG, "rrsp_contributions", non_negative=True)
"""RRSP contributions, Schedule 7 line 4 (line 24500) "Line 2 plus line 3": the contributions made
from March 4, 2025, to March 2, 2026."""

RRSP_TOTAL_CONTRIBUTIONS = AmountKind.declare(
    CATALOG, "rrsp_total_contributions", non_negative=True
)
"""Total RRSP contributions, Schedule 7 line 5 "Line 1 plus line 4 Total contributions": the unused
contributions plus the contributions made from March 4, 2025, to March 2, 2026."""

RRSP_TOTAL_CONTRIBUTIONS_LINE_6 = AmountKind.declare(
    CATALOG, "rrsp_total_contributions_line_6", non_negative=True
)
"""Total RRSP contributions, Schedule 7 line 6 "Total contributions from line 5 of the previous
page": a copy of line 5."""

RRSP_HBP_REPAYMENT = AmountKind.declare(CATALOG, "rrsp_hbp_repayment", non_negative=True)
"""Contribution designated as a Home Buyers' Plan repayment, Schedule 7 line 7 and line 24600
"Contribution designated as a repayment under the HBP (included at line 24500 of Part A)": a
starting amount."""

RRSP_LLP_REPAYMENT = AmountKind.declare(CATALOG, "rrsp_llp_repayment", non_negative=True)
"""Contribution designated as a Lifelong Learning Plan repayment, Schedule 7 line 8 and line 24620
"Contribution designated as a repayment under the LLP (included at line 24500 of Part A)": a
starting amount."""

RRSP_HBP_LLP_REPAYMENTS = AmountKind.declare(CATALOG, "rrsp_hbp_llp_repayments", non_negative=True)
"""Total repayments under the HBP and the LLP, Schedule 7 line 9 "Line 7 plus line 8 Total
repayments under the HBP and the LLP"."""

RRSP_CONTRIBUTIONS_AVAILABLE = AmountKind.declare(
    CATALOG, "rrsp_contributions_available", non_negative=True
)
"""RRSP contributions available to deduct, Schedule 7 line 10 "Line 6 minus line 9 Contributions
available to deduct": the total contributions less the repayments designated under the HBP and the
LLP. A repayment designated above the total contributions would make it negative, which the kind
refuses."""

RRSP_DEDUCTION_LIMIT = AmountKind.declare(CATALOG, "rrsp_deduction_limit", non_negative=True)
"""RRSP deduction limit, Schedule 7 line 11 "Enter your RRSP deduction limit for 2025 as shown on
your latest notice of assessment or reassessment, or Form T1028 for 2025.": a starting amount. Left
blank, it is read as "the contributions fit": line 13 is blank and line 17 is line 16."""

RRSP_EMPLOYER_PRPP_CONTRIBUTIONS = AmountKind.declare(
    CATALOG, "rrsp_employer_prpp_contributions", non_negative=True
)
"""Employer PRPP contributions, Schedule 7 line 12 "Enter your 2025 employer PRPP contributions
from line 20810 of your return.": a starting amount, since the T1 does not build line 20810."""

RRSP_DEDUCTION_LIMIT_AFTER_PRPP = AmountKind.declare(CATALOG, "rrsp_deduction_limit_after_prpp")
"""RRSP deduction limit after employer PRPP contributions, Schedule 7 line 13 "Line 11 minus line
12". The line prints no floor, so the kind is signed. Blank when line 11 is."""

RRSP_CONTRIBUTIONS_AVAILABLE_LINE_14 = AmountKind.declare(
    CATALOG, "rrsp_contributions_available_line_14", non_negative=True
)
"""RRSP contributions available to deduct, Schedule 7 line 14 "Contributions available to deduct
from line 10 above": a copy of line 10."""

RRSP_TRANSFERS = AmountKind.declare(CATALOG, "rrsp_transfers", non_negative=True)
"""RRSP transfers, Schedule 7 line 15 and line 24640 "Transfers (Note 1)": a starting amount."""

RRSP_TRANSFERS_LINE_15 = AmountKind.declare(CATALOG, "rrsp_transfers_line_15", non_negative=True)
"""Schedule 7 line 15 as the form prints it (`schedule_7_line_15.yaml`): the transfers input, read
as 0 when blank, exported for the forms that read the line (Quebec's TP-1 line 214)."""

RRSP_CONTRIBUTIONS_AFTER_TRANSFERS = AmountKind.declare(
    CATALOG, "rrsp_contributions_after_transfers"
)
"""RRSP contributions after transfers, Schedule 7 line 16 "Line 14 minus line 15". The line prints
no floor, so the kind is signed."""

RRSP_DEDUCTION_MAXIMUM = AmountKind.declare(CATALOG, "rrsp_deduction_maximum")
"""RRSP deduction maximum, Schedule 7 line 17 "Enter whichever is less: amount from line 13 or line
16.": the lesser of the limit after employer PRPP contributions and the contributions after
transfers, the most that may be deducted. A blank line 13 is left out, so line 17 is line 16. The
line prints no floor, so the kind is signed."""

RRSP_AMOUNT_DEDUCTED = AmountKind.declare(CATALOG, "rrsp_amount_deducted", non_negative=True)
"""RRSP amount deducted, Schedule 7 line 18 "Enter your RRSP, PRPP, or SPP contributions you are
deducting for 2025 (cannot be more than the amount on line 17).": the whole of line 17, the most
the form allows (Umar, 28 Dec 2026), and never below zero."""

RRSP_TRANSFERS_AND_AMOUNT_DEDUCTED = AmountKind.declare(
    CATALOG, "rrsp_transfers_and_amount_deducted", non_negative=True
)
"""Transfers plus the amount deducted, Schedule 7 line 19 "Line 15 plus line 18"."""

RRSP_DEDUCTION = AmountKind.declare(CATALOG, "rrsp_deduction", non_negative=True)
"""RRSP deduction, Schedule 7 line 20 "Enter whichever is less: amount from line 10 or line 19.
Enter this amount on line 20800 of your return. RRSP deduction": the amount deducted, at most the
contributions available to deduct, the T1 line 20800 deduction from total income."""

UNUSED_RRSP_CONTRIBUTIONS_CARRIED_FORWARD = AmountKind.declare(
    CATALOG, "unused_rrsp_contributions_carried_forward", non_negative=True
)
"""Unused RRSP contributions carried forward, Schedule 7 line 23 "Line 21 minus line 22 Your unused
contributions available to carry forward to a future year": the contributions available to deduct
less the RRSP deduction, a product of the return for the next year's line 1.

Line 21 is "Enter your contributions available to deduct from line 10 of the previous page."; line
22 "Enter your RRSP deduction from line 20 of the previous page.". Never negative, as line 20 is
at most line 10.
"""

FHSA_CONTRIBUTIONS_IN_2025 = AmountKind.declare(
    CATALOG, "fhsa_contributions_in_2025", non_negative=True
)
"""Total contributions made to your FHSAs in 2025, Schedule 15 Step 2 line 1 and line 68935 (box
18 of your 2025 T4FHSA slips): a starting amount."""

FHSA_CONTRIBUTIONS_IN_2025_AFTER_FIRST_QUALIFYING_WITHDRAWAL = AmountKind.declare(
    CATALOG, "fhsa_contributions_in_2025_after_first_qualifying_withdrawal", non_negative=True
)
"""Total contributions made to your FHSAs in 2025 after your first qualifying withdrawal,
Schedule 15 Step 2 line 2 and line 68940: a starting amount; line 10 "Amount from line 2" is
this same artifact."""

FHSA_CONTRIBUTIONS_IN_2025_BEFORE_FIRST_QUALIFYING_WITHDRAWAL = AmountKind.declare(
    CATALOG, "fhsa_contributions_in_2025_before_first_qualifying_withdrawal"
)
"""Contributions in 2025 before your first qualifying withdrawal, Schedule 15 Step 2 line 3 "Line 1
minus line 2 =": the 2025 contributions less those made after the first qualifying withdrawal. The
line prints no floor, so the kind is signed."""

FHSA_VARIABLE_B_AMOUNT = AmountKind.declare(CATALOG, "fhsa_variable_b_amount", non_negative=True)
"""Variable "B" amount of your annual FHSA limit for 2024, Schedule 15 Step 2 line 4 (from your
2025 FHSA participation room statement): a starting amount."""

FHSA_CONTRIBUTIONS_PLUS_VARIABLE_B_AMOUNT = AmountKind.declare(
    CATALOG, "fhsa_contributions_plus_variable_b_amount"
)
"""Contributions plus variable "B", Schedule 15 Step 2 line 5 "Line 3 plus line 4 =": line 3 plus
the variable "B" amount of line 4. Signed, as line 3 is."""

FHSA_DESIGNATED_WITHDRAWALS_IN_2025 = AmountKind.declare(
    CATALOG, "fhsa_designated_withdrawals_in_2025", non_negative=True
)
"""Total designated withdrawals from your FHSAs in 2025, Schedule 15 Step 2 line 6 and line
68945 (box 38 of your 2025 T4FHSA slips): a starting amount."""

FHSA_CONTRIBUTIONS_IN_2024 = AmountKind.declare(
    CATALOG, "fhsa_contributions_in_2024", non_negative=True
)
"""Total contributions made to your FHSAs in 2024, Schedule 15 Step 2 line 7 (from your 2025
FHSA participation room statement): a starting amount."""

FHSA_CONTRIBUTIONS_IN_2024_BEFORE_FIRST_QUALIFYING_WITHDRAWAL = AmountKind.declare(
    CATALOG, "fhsa_contributions_in_2024_before_first_qualifying_withdrawal", non_negative=True
)
"""Contributions to your FHSAs in 2024 before your first qualifying withdrawal, Schedule 15 Step
2 line 8 (from your 2025 FHSA participation room statement): a starting amount."""

FHSA_CONTRIBUTIONS_IN_2024_AFTER_FIRST_QUALIFYING_WITHDRAWAL = AmountKind.declare(
    CATALOG, "fhsa_contributions_in_2024_after_first_qualifying_withdrawal"
)
"""Contributions in 2024 after your first qualifying withdrawal, Schedule 15 Step 2 line 9 "Line 7
minus line 8 =": the 2024 contributions less those made before the first qualifying withdrawal. The
line prints no floor, so the kind is signed."""

FHSA_CONTRIBUTIONS_AFTER_FIRST_QUALIFYING_WITHDRAWAL = AmountKind.declare(
    CATALOG, "fhsa_contributions_after_first_qualifying_withdrawal"
)
"""Contributions after your first qualifying withdrawal, Schedule 15 Step 2 line 11 "Line 9 plus
line 10 =": line 9 plus line 10 "Amount from line 2", the same artifact as line 2. Signed, as line 9
is."""

FHSA_EXCESS_DESIGNATED_WITHDRAWALS = AmountKind.declare(
    CATALOG, "fhsa_excess_designated_withdrawals", non_negative=True
)
"""Excess designated withdrawals, Schedule 15 Step 2 line 12 "Line 6 minus line 11 (if negative,
enter "0") =": the designated withdrawals in 2025 beyond the contributions after the first
qualifying withdrawal, not below zero."""

FHSA_CONTRIBUTIONS_LIMIT = AmountKind.declare(
    CATALOG, "fhsa_contributions_limit", non_negative=True
)
"""Contributions limit, Schedule 15 Step 2 line 13 "Line 5 minus line 12 (if negative, enter "0")
=": the contributions plus variable "B" less the excess designated withdrawals, not below zero."""

FHSA_ANNUAL_AMOUNT = AmountKind.declare(CATALOG, "fhsa_annual_amount", non_negative=True)
"""Annual FHSA amount, Schedule 15 Step 2 line 14 "8,000.00": the printed amount, from its dataset;
line 30 prints the same figure."""

FHSA_CARRYFORWARD_FOR_2025 = AmountKind.declare(
    CATALOG, "fhsa_carryforward_for_2025", non_negative=True
)
"""Your FHSA carryforward for 2025, Schedule 15 Step 2 line 15 (from your 2025 FHSA
participation room statement): a starting amount."""

FHSA_ANNUAL_AMOUNT_WITH_CARRYFORWARD = AmountKind.declare(
    CATALOG, "fhsa_annual_amount_with_carryforward", non_negative=True
)
"""Annual FHSA amount with carryforward, Schedule 15 Step 2 line 16 "Line 14 plus line 15 =": the
printed amount plus the FHSA carryforward for 2025."""

FHSA_RRSP_TRANSFERS_IN_2024_AND_PRIOR_YEARS = AmountKind.declare(
    CATALOG, "fhsa_rrsp_transfers_in_2024_and_prior_years", non_negative=True
)
"""Total transfers from your RRSPs to your FHSAs in 2024 and prior years, Schedule 15 Step 2
line 17 (from your 2025 FHSA participation room statement): a starting amount; line 25 is this
same artifact."""

FHSA_RRSP_TRANSFERS_IN_2025 = AmountKind.declare(
    CATALOG, "fhsa_rrsp_transfers_in_2025", non_negative=True
)
"""Total transfers from your RRSPs to your FHSAs in 2025, Schedule 15 Step 2 line 18 and line
68950 (boxes 32 and 34 of your 2025 T4FHSA slips): a starting amount."""

FHSA_TOTAL_RRSP_TRANSFERS = AmountKind.declare(
    CATALOG, "fhsa_total_rrsp_transfers", non_negative=True
)
"""Total transfers from your RRSPs to your FHSAs, Schedule 15 Step 2 line 19 "Line 17 plus line 18
=": the transfers of 2024 and prior years plus those of 2025."""

FHSA_DESIGNATED_TRANSFERS_IN_2024_AND_PRIOR_YEARS = AmountKind.declare(
    CATALOG, "fhsa_designated_transfers_in_2024_and_prior_years", non_negative=True
)
"""Total designated transfers from your FHSAs to your RRSPs or RRIFs in 2024 and prior years,
Schedule 15 Step 2 line 20 (from your 2025 FHSA participation room statement): a starting
amount; line 26 is this same artifact."""

FHSA_DESIGNATED_TRANSFERS_IN_2025 = AmountKind.declare(
    CATALOG, "fhsa_designated_transfers_in_2025", non_negative=True
)
"""Total designated transfers from your FHSAs to your RRSPs or RRIFs in 2025, Schedule 15 Step 2
line 21 and line 68955 (box 36 of your 2025 T4FHSA slips): a starting amount."""

FHSA_TOTAL_DESIGNATED_TRANSFERS = AmountKind.declare(
    CATALOG, "fhsa_total_designated_transfers", non_negative=True
)
"""Total designated transfers from your FHSAs to your RRSPs or RRIFs, Schedule 15 Step 2 line 22
"Line 20 plus line 21 =": the transfers of 2024 and prior years plus those of 2025."""

FHSA_NET_RRSP_TRANSFER_AMOUNT = AmountKind.declare(CATALOG, "fhsa_net_rrsp_transfer_amount")
"""Net RRSP-to-FHSA transfer amount, Schedule 15 Step 2 line 23 "Line 19 minus line 22 =": the
transfers to FHSAs less the designated transfers back. The line prints no floor, so the kind is
signed; lines 24 and 49 are this same artifact."""

FHSA_NET_RRSP_TRANSFER_AMOUNT_FOR_2024_AND_PRIOR_YEARS = AmountKind.declare(
    CATALOG, "fhsa_net_rrsp_transfer_amount_for_2024_and_prior_years"
)
"""Net RRSP-to-FHSA transfer amount for 2024 and prior years, Schedule 15 Step 2 line 27 "Line 25
minus line 26 =": the transfers of 2024 and prior years less the designated transfers of those
years. The line prints no floor, so the kind is signed."""

FHSA_VARIABLE_H_AMOUNT = AmountKind.declare(CATALOG, "fhsa_variable_h_amount", non_negative=True)
"""Variable "H" amount of your annual FHSA limit for 2024, Schedule 15 Step 2 line 28 (from your
2025 FHSA participation room statement): a starting amount."""

FHSA_NET_TRANSFER_AMOUNT_LESS_VARIABLE_H_AMOUNT = AmountKind.declare(
    CATALOG, "fhsa_net_transfer_amount_less_variable_h_amount", non_negative=True
)
"""Net transfer amount less variable "H", Schedule 15 Step 2 line 29 "Line 27 minus line 28 (if
negative, enter "0") =": line 27 less the variable "H" amount of line 28, not below zero."""

FHSA_ANNUAL_AMOUNT_FOR_2024 = AmountKind.declare(
    CATALOG, "fhsa_annual_amount_for_2024", non_negative=True
)
"""Annual FHSA amount for 2024, Schedule 15 Step 2 line 30 "8,000.00": the printed amount, from the
same dataset as line 14."""

FHSA_CARRYFORWARD_FOR_2024 = AmountKind.declare(
    CATALOG, "fhsa_carryforward_for_2024", non_negative=True
)
"""Your FHSA carryforward for 2024, Schedule 15 Step 2 line 31 (from your 2024 FHSA
participation room statement): a starting amount."""

FHSA_ANNUAL_AMOUNT_FOR_2024_WITH_CARRYFORWARD = AmountKind.declare(
    CATALOG, "fhsa_annual_amount_for_2024_with_carryforward", non_negative=True
)
"""Annual FHSA amount for 2024 with carryforward, Schedule 15 Step 2 line 32 "Line 30 plus line 31
=": the printed amount plus the FHSA carryforward for 2024."""

FHSA_TRANSFER_AMOUNT_AT_MOST_LIMIT = AmountKind.declare(
    CATALOG, "fhsa_transfer_amount_at_most_limit", non_negative=True
)
"""Transfer amount at most the 2024 limit, Schedule 15 Step 2 line 33 "Enter whichever is less:
amount from line 29 or line 32.": the lesser of the two."""

FHSA_VARIABLE_F_AMOUNT = AmountKind.declare(CATALOG, "fhsa_variable_f_amount", non_negative=True)
"""Variable "F" amount of your annual FHSA limit for 2024, Schedule 15 Step 2 line 34 (from your
2025 FHSA participation room statement): a starting amount."""

FHSA_TRANSFER_AMOUNT_PLUS_VARIABLE_F_AMOUNT = AmountKind.declare(
    CATALOG, "fhsa_transfer_amount_plus_variable_f_amount", non_negative=True
)
"""Transfer amount plus variable "F", Schedule 15 Step 2 line 35 "Line 33 plus line 34 =": line 33
plus the variable "F" amount of line 34."""

FHSA_NET_TRANSFER_AMOUNT_AFTER_PRIOR_YEARS = AmountKind.declare(
    CATALOG, "fhsa_net_transfer_amount_after_prior_years"
)
"""Net transfer amount after prior years, Schedule 15 Step 2 line 36 "Line 24 minus line 35 =": the
net RRSP-to-FHSA transfer amount less line 35. The line prints no floor, so the kind is signed."""

FHSA_ANNUAL_AMOUNT_AFTER_TRANSFERS = AmountKind.declare(
    CATALOG, "fhsa_annual_amount_after_transfers", non_negative=True
)
"""Annual FHSA amount after transfers, Schedule 15 Step 2 line 39 "Line 37 minus line 38 (if
negative, enter "0") =": line 37 "Amount from line 16" less line 38 "Amount from line 36", not below
zero."""

FHSA_MAXIMUM_PARTICIPATION_PERIOD_ENDED = CountKind.declare(
    CATALOG, "fhsa_maximum_participation_period_ended", non_negative=True
)
"""Whether the maximum participation period (MPP) of your FHSAs ended in a prior year, Schedule
15 Step 2: a count of 0 or 1, a starting amount. At 1 the schedule says "do not complete this
step" and line 40 is "0"."""

FHSA_MAXIMUM_PARTICIPATION_PERIOD_ENDED_CHECKED = CountKind.declare(
    CATALOG, "fhsa_maximum_participation_period_ended_checked", non_negative=True
)
"""Maximum participation period of your FHSAs ended in a prior year, Schedule 15 Step 2: the answer
of `ca/fhsa_maximum_participation_period_ended` after the check that it is 0 or 1
(`ca/yes_or_no_count`), a count of 1 or 0. A count of 2 or more is refused, not capped."""

FHSA_ANNUAL_LIMIT_FROM_STEP_2 = AmountKind.declare(
    CATALOG, "fhsa_annual_limit_from_step_2", non_negative=True
)
"""Annual FHSA limit from Step 2, Schedule 15 Step 2 line 40 "Enter whichever is less: amount from
line 13 of the previous page or line 39. Annual FHSA limit for 2025": the lesser of the two, when
the maximum participation period has not ended."""

FHSA_ANNUAL_LIMIT_AFTER_MAXIMUM_PARTICIPATION_PERIOD = AmountKind.declare(
    CATALOG, "fhsa_annual_limit_after_maximum_participation_period", non_negative=True
)
"""Annual FHSA limit after the maximum participation period, Schedule 15 Step 2 line 40 "Your 2025
annual FHSA limit is "0". Enter "0" on line 40": the printed 0, from its dataset, for a maximum
participation period that ended in a prior year."""

FHSA_ANNUAL_LIMIT = AmountKind.declare(CATALOG, "fhsa_annual_limit", non_negative=True)
"""Annual FHSA limit for 2025, Schedule 15 Step 2 line 41 "Annual FHSA limit from line 40": the
result of Step 2, or the printed 0 when the maximum participation period ended in a prior year."""

FHSA_ANNUAL_LIMITS_FOR_2024_AND_PRIOR_YEARS = AmountKind.declare(
    CATALOG, "fhsa_annual_limits_for_2024_and_prior_years", non_negative=True
)
"""Your total annual FHSA limits for 2024 and prior years, Schedule 15 Step 3 line 42 (from your
2025 FHSA participation room statement): a starting amount."""

FHSA_TOTAL_ANNUAL_LIMITS = AmountKind.declare(
    CATALOG, "fhsa_total_annual_limits", non_negative=True
)
"""Total annual FHSA limits, Schedule 15 Step 3 line 43 "Line 41 plus line 42 =": the limit for 2025
plus the limits for 2024 and prior years."""

FHSA_DEDUCTIONS_FOR_2024_AND_PRIOR_YEARS = AmountKind.declare(
    CATALOG, "fhsa_deductions_for_2024_and_prior_years", non_negative=True
)
"""Your total FHSA deductions for 2024 and prior years, Schedule 15 Step 3 line 44 (from your
2025 FHSA participation room statement): a starting amount; line 47 is this same artifact."""

FHSA_ANNUAL_LIMITS_LESS_DEDUCTIONS = AmountKind.declare(
    CATALOG, "fhsa_annual_limits_less_deductions"
)
"""Annual FHSA limits less deductions, Schedule 15 Step 3 line 45 "Line 43 minus line 44 =": the
total limits less the deductions of 2024 and prior years. The line prints no floor, so the kind is
signed."""

FHSA_LIFETIME_LIMIT = AmountKind.declare(CATALOG, "fhsa_lifetime_limit", non_negative=True)
"""Lifetime FHSA limit, Schedule 15 Step 3 line 46 "40,000.00": the printed amount, from its
dataset."""

FHSA_LIFETIME_LIMIT_LESS_DEDUCTIONS = AmountKind.declare(
    CATALOG, "fhsa_lifetime_limit_less_deductions"
)
"""Lifetime limit less deductions, Schedule 15 Step 3 line 48 "Line 46 minus line 47 =": the
lifetime FHSA limit less the deductions of 2024 and prior years. The line prints no floor, so the
kind is signed."""

FHSA_LIFETIME_LIMIT_LESS_DEDUCTIONS_AND_TRANSFERS = AmountKind.declare(
    CATALOG, "fhsa_lifetime_limit_less_deductions_and_transfers", non_negative=True
)
"""Lifetime limit less deductions and transfers, Schedule 15 Step 3 line 50 "Line 48 minus line 49
(if negative, enter "0") =": line 48 less line 49 "Net RRSP-to-FHSA transfer amount from line 24",
not below zero."""

FHSA_MAXIMUM_DEDUCTION = AmountKind.declare(CATALOG, "fhsa_maximum_deduction")
"""Maximum FHSA deduction available for 2025, Schedule 15 Step 3 line 51 "Enter whichever is less:
amount from line 45 or line 50.": the lesser of the two; signed, as line 45 is."""

FHSA_UNUSED_CONTRIBUTIONS_BROUGHT_FORWARD = AmountKind.declare(
    CATALOG, "fhsa_unused_contributions_brought_forward", non_negative=True
)
"""Your unused FHSA contributions available to deduct in future years, Schedule 15 Step 3 line
52 (from your 2025 FHSA participation room statement): a starting amount."""

FHSA_UNUSED_CONTRIBUTIONS_PLUS_CONTRIBUTIONS = AmountKind.declare(
    CATALOG, "fhsa_unused_contributions_plus_contributions"
)
"""Unused FHSA contributions plus contributions, Schedule 15 Step 3 line 54 "Line 52 plus line 53
=": the unused contributions brought forward plus line 53 "Amount from line 3 of page 2", the same
artifact as line 3. Signed, as line 3 is."""

FHSA_CONTRIBUTIONS_AVAILABLE = AmountKind.declare(CATALOG, "fhsa_contributions_available")
"""FHSA contributions available to deduct, Schedule 15 Step 3 line 56 "Line 54 minus line 55 =":
line 54 less line 55 "Amount from line 12 of page 2", the same artifact as line 12. The line prints
no floor, so the kind is signed."""

FHSA_CONTRIBUTIONS_DEDUCTED = AmountKind.declare(
    CATALOG, "fhsa_contributions_deducted", non_negative=True
)
"""FHSA contributions you are deducting for 2025, Schedule 15 Step 3 line 57 "Enter the FHSA
contributions you are deducting for 2025 (cannot be more than the amount on line 51 of the previous
page)": the amount the filer chooses to deduct, blank when not given, and line 57 is then the
maximum the form allows."""

FHSA_CONTRIBUTIONS_AVAILABLE_UP_TO_MAXIMUM = AmountKind.declare(
    CATALOG, "fhsa_contributions_available_up_to_maximum"
)
"""FHSA contributions available, up to the maximum deduction: the lesser of line 56 and line 51,
the most line 57 may be. Signed, as both are."""

FHSA_DEDUCTION = AmountKind.declare(CATALOG, "fhsa_deduction", non_negative=True)
"""FHSA deduction, T1 line 37 and line 20805, Schedule 15 Step 3 line 57 "Enter the FHSA
contributions you are deducting for 2025 (cannot be more than the amount on line 51 of the previous
page). Enter this amount on line 20805 of your return. FHSA deduction for 2025": the amount the
filer gives, or when none is given the most the form allows (the lesser of lines 56 and 51); a
deduction from total income."""

FHSA_UNUSED_CONTRIBUTIONS_CARRIED_FORWARD = AmountKind.declare(
    CATALOG, "fhsa_unused_contributions_carried_forward"
)
"""Your unused FHSA contributions available to deduct in future years, Schedule 15 Step 3 line
58 "Line 56 minus line 57 =": what the return produces for the next year's line 52. The line
prints no floor, so the kind is signed."""

FHSA_FIRST_OPENED_IN_YEAR = CountKind.declare(
    CATALOG, "fhsa_first_opened_in_year", non_negative=True
)
"""First FHSA opened in the year, Schedule 15 Step 1 line 68930 "Tick this box if you opened your
first FHSA in 2025 or became a successor holder in 2025 and did not open another FHSA of your own in
2025 or a prior year.": a 0 or 1 tick, carried as entered, which no step reads."""

FHSA_QUALIFYING_WITHDRAWALS = AmountKind.declare(
    CATALOG, "fhsa_qualifying_withdrawals", non_negative=True
)
"""Qualifying withdrawals from an FHSA, Schedule 15 Step 4 line 59 and line 68960 "Total amount of
qualifying withdrawals made in 2025 (box 20 of your 2025 T4FHSA slips)": a memo carried as entered,
which no step reads."""

FHSA_HOME_ADDRESS_SAME = CountKind.declare(CATALOG, "fhsa_home_address_same", non_negative=True)
"""Home bought or built under the FHSA at the return address, Schedule 15 Step 4 line 68965 "Tick
this box if the address on page 1 of your return is the same as the address of the home that you
bought or built under the FHSA.": a 0 or 1 tick, carried as entered, which no step reads."""
