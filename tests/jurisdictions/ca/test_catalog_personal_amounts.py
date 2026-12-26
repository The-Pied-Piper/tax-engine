"""Registered and money kinds of the federal catalog family `personal_amounts`."""

from __future__ import annotations

from decimal import Decimal

import pytest

from tax_engine.domain.artifact import ArtifactKind, ArtifactRegistry
from tax_engine.jurisdictions.ca.catalog import (
    AGE_AMOUNT,
    AGE_AMOUNT_BEFORE_COUNT,
    AGE_INCOME_OVER_THRESHOLD,
    AGE_INCOME_THRESHOLD,
    AGE_MAXIMUM,
    AGE_REDUCTION,
    BASIC_PERSONAL_AMOUNT,
    BASIC_PERSONAL_AMOUNT_NET_INCOME_LINE_3,
    CAREGIVER_AMOUNT,
    CAREGIVER_AMOUNT_FOR_SPOUSE_OR_DEPENDANT,
    CCA_ADDITIONS,
    CCA_AIIP_ADDITIONS,
    CCA_CLAIMED,
    CCA_CLASS_NUMBER,
    CCA_DIEP_ADDITIONS,
    CCA_DIEP_PROCEEDS,
    CCA_IMMEDIATE_EXPENSING,
    CCA_PERSONAL_PART_REMAINING,
    CCA_PROCEEDS,
    CCA_RIIP_ADDITIONS,
    CCA_UCC_AT_END,
    CCA_UCC_AT_START,
    DEPENDANT_CARE_EXPENSES,
    DEPENDANT_CAREGIVER_AGED_18_OR_OLDER,
    DEPENDANT_CAREGIVER_AGED_18_OR_OLDER_CHECKED,
    DEPENDANT_CAREGIVER_AMOUNT,
    DEPENDANT_CAREGIVER_AMOUNT_BEFORE_AGE_COUNT,
    DEPENDANT_CAREGIVER_AMOUNT_BEFORE_COUNT,
    DEPENDANT_CAREGIVER_BEFORE_MAXIMUM,
    DEPENDANT_CAREGIVER_ELIGIBLE,
    DEPENDANT_CAREGIVER_ELIGIBLE_CHECKED,
    DEPENDANT_CAREGIVER_LIMIT,
    DEPENDANT_CAREGIVER_WITHOUT_DEPENDANT_AMOUNT,
    DEPENDANT_CAREGIVER_WITHOUT_DEPENDANT_AMOUNT_CHECKED,
    DEPENDANT_CREDIT_AMOUNTS,
    DEPENDANT_INFIRMITY_SUPPLEMENT,
    DEPENDANT_NET_INCOME,
    DEPENDANT_TAXABLE_INCOME,
    DISABILITY_AMOUNT_FOR_SELF,
    DISABILITY_AMOUNT_FOR_SELF_IF_ELIGIBLE,
    DISABILITY_SELF_BASE_AMOUNT,
    DISABILITY_SELF_CARE_EXPENSES,
    DISABILITY_SELF_CARE_OVER_THRESHOLD,
    DISABILITY_SELF_CARE_THRESHOLD,
    DISABILITY_SELF_SUPPLEMENT,
    DISABILITY_SELF_SUPPLEMENT_MAXIMUM,
    DISABILITY_SELF_WORKSHEET_AMOUNT,
    DISABILITY_TRANSFERRED_AMOUNT,
    ELIGIBLE_DEPENDANT_AMOUNT,
    ELIGIBLE_DEPENDANT_AMOUNT_BASIS,
    ELIGIBLE_DEPENDANT_AMOUNT_BEFORE_COUNT,
    ELIGIBLE_DEPENDANT_CLAIM_ALLOWED,
    ELIGIBLE_DEPENDANT_CLAIM_ALLOWED_CHECKED,
    ELIGIBLE_DEPENDANTS,
    ELIGIBLE_DEPENDANTS_CHECKED,
    ELIGIBLE_FOR_DISABILITY_AMOUNT,
    ELIGIBLE_FOR_DISABILITY_AMOUNT_CHECKED,
    FEDERAL_TAX_TAXABLE_INCOME_LINE_70,
    INFIRM_CHILDREN_AMOUNT,
    MEDICAL_CLAIM,
    MEDICAL_EXPENSES,
    MEDICAL_EXPENSES_OVER_THRESHOLD,
    MEDICAL_NET_INCOME_SHARE,
    MEDICAL_THRESHOLD,
    OTHER_DEPENDANT_MEDICAL_EXPENSES,
    OTHER_DEPENDANTS_MEDICAL,
    PARTNER_LIVED_WITH_SUPPORTED_OR_SUPPORTED_BY,
    PARTNER_LIVED_WITH_SUPPORTED_OR_SUPPORTED_BY_CHECKED,
    PRINCIPAL_RESIDENCE_DESIGNATION_BOX,
    PRINCIPAL_RESIDENCE_GAIN,
    PRINCIPAL_RESIDENCE_LINE_27,
    PRINCIPAL_RESIDENCE_LINE_29,
    PRINCIPAL_RESIDENCE_LINE_30,
    PRINCIPAL_RESIDENCE_LINE_32,
    PRINCIPAL_RESIDENCE_LINE_33,
    PRINCIPAL_RESIDENCE_LINE_38,
    PRINCIPAL_RESIDENCE_LINE_39,
    PRINCIPAL_RESIDENCE_LINE_42,
    PRINCIPAL_RESIDENCE_LINE_44,
    PRINCIPAL_RESIDENCE_LINE_45,
    PRINCIPAL_RESIDENCE_LINE_48,
    PRINCIPAL_RESIDENCE_LINE_51,
    PRINCIPAL_RESIDENCE_LINE_53,
    PRINCIPAL_RESIDENCE_LINE_56,
    PRINCIPAL_RESIDENCE_LINE_57,
    PRINCIPAL_RESIDENCE_PROPERTIES,
    PRINCIPAL_RESIDENCE_WORKSHEET_LINE_3,
    PRINCIPAL_RESIDENCE_WORKSHEET_LINE_6,
    PRINCIPAL_RESIDENCE_WORKSHEET_LINE_16,
    PRINCIPAL_RESIDENCE_WORKSHEET_LINE_17,
    PRINCIPAL_RESIDENCE_WORKSHEET_LINE_18,
    PRINCIPAL_RESIDENCE_WORKSHEET_LINE_19,
    PRINCIPAL_RESIDENCE_WORKSHEET_LINE_21,
    PRINCIPAL_RESIDENCE_WORKSHEET_LINE_23,
    PRINCIPAL_RESIDENCE_WORKSHEET_LINE_24,
    PRINCIPAL_RESIDENCE_WORKSHEET_LINE_26,
    PRINCIPAL_RESIDENCE_WORKSHEET_LINE_27,
    PRINCIPAL_RESIDENCE_WORKSHEET_LINE_30,
    PRINCIPAL_RESIDENCE_WORKSHEET_LINE_32,
    PRINCIPAL_RESIDENCE_WORKSHEET_LINE_33,
    PRINCIPAL_RESIDENCE_WORKSHEET_LINE_35,
    PRINCIPAL_RESIDENCE_WORKSHEET_LINE_36,
    PRINCIPAL_RESIDENCE_WORKSHEET_LINE_40,
    PRINCIPAL_RESIDENCE_WORKSHEET_LINE_41,
    PRINCIPAL_RESIDENCE_WORKSHEET_LINE_44,
    PRINCIPAL_RESIDENCE_WORKSHEET_LINE_46,
    PRINCIPAL_RESIDENCE_WORKSHEET_LINE_47,
    PRINCIPAL_RESIDENCE_WORKSHEET_LINE_50,
    PRINCIPAL_RESIDENCE_WORKSHEET_LINE_53,
    PRINCIPAL_RESIDENCE_WORKSHEET_LINE_55,
    PRINCIPAL_RESIDENCE_WORKSHEET_LINE_58,
    PRINCIPAL_RESIDENCE_WORKSHEET_LINE_59,
    PRINCIPAL_RESIDENCE_WORKSHEET_LINE_61,
    PRINCIPAL_RESIDENCE_WORKSHEET_LINE_63,
    PRINCIPAL_RESIDENCE_WORKSHEET_LINE_64,
    PRINCIPAL_RESIDENCE_WORKSHEET_LINE_66,
    RESIDENCE_ADJUSTED_COST_BASE,
    RESIDENCE_ADJUSTED_COST_BASE_DEC_31_1981,
    RESIDENCE_COST_BASE_ADJUSTMENTS_AFTER_1981,
    RESIDENCE_FMV_DEC_31_1981,
    RESIDENCE_OUTLAYS,
    RESIDENCE_PART_2_APPLIES,
    RESIDENCE_PROCEEDS,
    RESIDENCE_T664_FILED,
    RESIDENCE_WS_ADJUSTED_COST_BASE_FEB_22_1994,
    RESIDENCE_WS_COST_BASE_ADJUSTMENTS_TO_FEB_1994,
    RESIDENCE_WS_DESIGNATED_PROCEEDS,
    RESIDENCE_WS_ELECTED_CAPITAL_GAIN,
    RESIDENCE_WS_FMV_FEB_22_1994,
    RESIDENCE_WS_MONTHS_OWNED_AFTER_1971,
    RESIDENCE_WS_MONTHS_OWNED_AFTER_FEB_1992,
    RESIDENCE_WS_YEARS_DESIGNATED_AFTER_1981,
    RESIDENCE_WS_YEARS_OWNED_AFTER_1981,
    SPOUSE_AMOUNT,
    SPOUSE_AMOUNT_BASIS,
    SPOUSE_AMOUNT_BEFORE_COUNT,
    SPOUSE_AND_DEPENDANT_BOTH,
    SPOUSE_AND_DEPENDANT_BOTH_CHECKED,
    SPOUSE_CAREGIVER_AMOUNT,
    SPOUSE_CAREGIVER_AMOUNT_BEFORE_COUNT,
    SPOUSE_CAREGIVER_BASE,
    SPOUSE_CAREGIVER_BEFORE_MAXIMUM,
    SPOUSE_CAREGIVER_ELIGIBLE,
    SPOUSE_CAREGIVER_ELIGIBLE_CHECKED,
    SPOUSE_CAREGIVER_LIMIT,
    SPOUSE_CAREGIVER_WITHOUT_SPOUSE_AMOUNT,
    SPOUSE_CAREGIVER_WITHOUT_SPOUSE_AMOUNT_CHECKED,
    SPOUSE_INFIRMITY_SUPPLEMENT,
    SPOUSE_NET_INCOME,
    SPOUSES_CLAIMED,
    SPOUSES_CLAIMED_CHECKED,
    UNDER_18_AND_AGED_18_OR_OLDER,
    UNDER_18_AND_AGED_18_OR_OLDER_CHECKED,
    UNDER_18_AND_BORN_IN_1960_OR_EARLIER,
    UNDER_18_AND_BORN_IN_1960_OR_EARLIER_CHECKED,
    UNDER_18_ON_DECEMBER_31,
    UNDER_18_ON_DECEMBER_31_CHECKED,
)
from tests.jurisdictions.ca.catalog_snapshot import COUNTS, REGISTERED, SIGNED
from tests.kinds import bundled_kinds, non_negative


def test_the_personal_amounts_kinds_are_money() -> None:
    for kind in (
        BASIC_PERSONAL_AMOUNT,
        BASIC_PERSONAL_AMOUNT_NET_INCOME_LINE_3,
        FEDERAL_TAX_TAXABLE_INCOME_LINE_70,
        AGE_MAXIMUM,
        AGE_INCOME_THRESHOLD,
        AGE_INCOME_OVER_THRESHOLD,
        AGE_REDUCTION,
        AGE_AMOUNT_BEFORE_COUNT,
        AGE_AMOUNT,
        SPOUSE_NET_INCOME,
        SPOUSE_INFIRMITY_SUPPLEMENT,
        SPOUSE_AMOUNT_BASIS,
        SPOUSE_AMOUNT_BEFORE_COUNT,
        SPOUSE_AMOUNT,
        DEPENDANT_NET_INCOME,
        ELIGIBLE_DEPENDANT_AMOUNT_BEFORE_COUNT,
        ELIGIBLE_DEPENDANT_AMOUNT,
        SPOUSE_CAREGIVER_BASE,
        SPOUSE_CAREGIVER_BEFORE_MAXIMUM,
        SPOUSE_CAREGIVER_LIMIT,
        SPOUSE_CAREGIVER_AMOUNT_BEFORE_COUNT,
        SPOUSE_CAREGIVER_AMOUNT,
        DEPENDANT_INFIRMITY_SUPPLEMENT,
        ELIGIBLE_DEPENDANT_AMOUNT_BASIS,
        DEPENDANT_CAREGIVER_BEFORE_MAXIMUM,
        DEPENDANT_CAREGIVER_LIMIT,
        DEPENDANT_CAREGIVER_AMOUNT_BEFORE_COUNT,
        DEPENDANT_CAREGIVER_AMOUNT_BEFORE_AGE_COUNT,
        DEPENDANT_CAREGIVER_AMOUNT,
        CAREGIVER_AMOUNT_FOR_SPOUSE_OR_DEPENDANT,
        CAREGIVER_AMOUNT,
        OTHER_DEPENDANT_MEDICAL_EXPENSES,
        OTHER_DEPENDANTS_MEDICAL,
        MEDICAL_EXPENSES,
        MEDICAL_NET_INCOME_SHARE,
        MEDICAL_THRESHOLD,
        MEDICAL_EXPENSES_OVER_THRESHOLD,
        MEDICAL_CLAIM,
        DEPENDANT_CARE_EXPENSES,
        DEPENDANT_CREDIT_AMOUNTS,
        DEPENDANT_TAXABLE_INCOME,
        DISABILITY_TRANSFERRED_AMOUNT,
        RESIDENCE_PROCEEDS,
        RESIDENCE_OUTLAYS,
        RESIDENCE_ADJUSTED_COST_BASE,
        PRINCIPAL_RESIDENCE_GAIN,
        CCA_CLASS_NUMBER,
        CCA_UCC_AT_START,
        CCA_ADDITIONS,
        CCA_PROCEEDS,
        CCA_AIIP_ADDITIONS,
        CCA_RIIP_ADDITIONS,
        CCA_DIEP_ADDITIONS,
        CCA_DIEP_PROCEEDS,
        CCA_IMMEDIATE_EXPENSING,
        CCA_CLAIMED,
        CCA_PERSONAL_PART_REMAINING,
        CCA_UCC_AT_END,
        INFIRM_CHILDREN_AMOUNT,
        DISABILITY_AMOUNT_FOR_SELF,
        DISABILITY_SELF_CARE_EXPENSES,
        DISABILITY_SELF_BASE_AMOUNT,
        DISABILITY_SELF_SUPPLEMENT_MAXIMUM,
        DISABILITY_SELF_CARE_THRESHOLD,
        DISABILITY_SELF_CARE_OVER_THRESHOLD,
        DISABILITY_SELF_SUPPLEMENT,
        DISABILITY_SELF_WORKSHEET_AMOUNT,
        DISABILITY_AMOUNT_FOR_SELF_IF_ELIGIBLE,
    ):
        assert kind.value_type is Decimal, kind.identifier


def test_the_disability_amount_for_self_callers_are_counts_and_the_care_expenses_are_money() -> (
    None
):
    for count in (ELIGIBLE_FOR_DISABILITY_AMOUNT, UNDER_18_ON_DECEMBER_31):
        assert count.value_type is int, count.identifier
        assert non_negative(count) is True, count.identifier
    assert DISABILITY_SELF_CARE_EXPENSES.value_type is Decimal
    assert non_negative(DISABILITY_SELF_CARE_EXPENSES) is True


# --- Form T2091(IND) Part 2: the lines of the pre-1982 and post-1981 gains (lines 27 to 53) -------
#
# One output kind per computed line, each the total over the properties of that line. A line that
# can be negative (a figure of its own, not floored) is signed; the others are never negative.

PART_2_LINE_KINDS: list[tuple[int, ArtifactKind[Decimal]]] = [
    (27, PRINCIPAL_RESIDENCE_LINE_27),
    (29, PRINCIPAL_RESIDENCE_LINE_29),
    (30, PRINCIPAL_RESIDENCE_LINE_30),
    (32, PRINCIPAL_RESIDENCE_LINE_32),
    (33, PRINCIPAL_RESIDENCE_LINE_33),
    (38, PRINCIPAL_RESIDENCE_LINE_38),
    (39, PRINCIPAL_RESIDENCE_LINE_39),
    (42, PRINCIPAL_RESIDENCE_LINE_42),
    (44, PRINCIPAL_RESIDENCE_LINE_44),
    (45, PRINCIPAL_RESIDENCE_LINE_45),
    (48, PRINCIPAL_RESIDENCE_LINE_48),
    (51, PRINCIPAL_RESIDENCE_LINE_51),
    (53, PRINCIPAL_RESIDENCE_LINE_53),
]

SIGNED_PART_2_LINES = {27, 30, 32, 39, 42, 44}


def test_the_part_2_line_kinds_are_registered_under_their_line(registry: ArtifactRegistry) -> None:
    for line, kind in PART_2_LINE_KINDS:
        assert kind.identifier == f"ca/principal_residence_line_{line}", line
        assert kind.value_type is Decimal, line
        assert registry.get(f"ca/principal_residence_line_{line}") is kind, line


def test_the_part_2_lines_that_can_be_negative_are_signed_kinds() -> None:
    # Line 27 "Line 25 minus line 26" and line 39 "Line 34 minus line 38" print no "(if negative,
    # enter "0")"; lines 30, 32, 42 and 44 multiply or divide them, so they can be negative too.
    for line, kind in PART_2_LINE_KINDS:
        if line in SIGNED_PART_2_LINES:
            assert non_negative(kind) is False, line
        else:
            assert non_negative(kind) is True, line


def test_the_part_2_lines_are_in_the_snapshot_with_their_signs() -> None:
    for line, kind in PART_2_LINE_KINDS:
        assert kind.identifier in REGISTERED, line
        assert (kind.identifier in SIGNED) is (line in SIGNED_PART_2_LINES), line


def test_the_part_2_applies_flag_is_a_count_in_the_snapshot() -> None:
    assert RESIDENCE_PART_2_APPLIES.identifier in COUNTS
    assert RESIDENCE_PART_2_APPLIES.identifier in REGISTERED
    for kind in (
        RESIDENCE_ADJUSTED_COST_BASE_DEC_31_1981,
        RESIDENCE_FMV_DEC_31_1981,
        RESIDENCE_COST_BASE_ADJUSTMENTS_AFTER_1981,
    ):
        assert kind.identifier in REGISTERED
        assert kind.identifier not in COUNTS
        assert kind.identifier not in SIGNED


# --- Form T2091(IND)-WS and Part 4: the worksheet's inputs, its lines, and lines 56 and 57 -------
#
# The election's inputs are a starting figure each, fields of each record of the properties sold:
# a count of years or months, or an amount. The worksheet's lines are one output kind each, the
# total over the properties; a line the form does not floor can be negative.

WORKSHEET_COUNTS = (
    RESIDENCE_T664_FILED,
    RESIDENCE_WS_YEARS_DESIGNATED_AFTER_1981,
    RESIDENCE_WS_YEARS_OWNED_AFTER_1981,
    RESIDENCE_WS_MONTHS_OWNED_AFTER_FEB_1992,
    RESIDENCE_WS_MONTHS_OWNED_AFTER_1971,
)

WORKSHEET_MONEY_INPUTS = (
    RESIDENCE_WS_DESIGNATED_PROCEEDS,
    RESIDENCE_WS_ADJUSTED_COST_BASE_FEB_22_1994,
    RESIDENCE_WS_FMV_FEB_22_1994,
    RESIDENCE_WS_ELECTED_CAPITAL_GAIN,
    RESIDENCE_WS_COST_BASE_ADJUSTMENTS_TO_FEB_1994,
)

WORKSHEET_LINE_KINDS: list[tuple[int, ArtifactKind[Decimal]]] = [
    (3, PRINCIPAL_RESIDENCE_WORKSHEET_LINE_3),
    (6, PRINCIPAL_RESIDENCE_WORKSHEET_LINE_6),
    (16, PRINCIPAL_RESIDENCE_WORKSHEET_LINE_16),
    (17, PRINCIPAL_RESIDENCE_WORKSHEET_LINE_17),
    (18, PRINCIPAL_RESIDENCE_WORKSHEET_LINE_18),
    (19, PRINCIPAL_RESIDENCE_WORKSHEET_LINE_19),
    (21, PRINCIPAL_RESIDENCE_WORKSHEET_LINE_21),
    (23, PRINCIPAL_RESIDENCE_WORKSHEET_LINE_23),
    (24, PRINCIPAL_RESIDENCE_WORKSHEET_LINE_24),
    (26, PRINCIPAL_RESIDENCE_WORKSHEET_LINE_26),
    (27, PRINCIPAL_RESIDENCE_WORKSHEET_LINE_27),
    (59, PRINCIPAL_RESIDENCE_WORKSHEET_LINE_59),
    (61, PRINCIPAL_RESIDENCE_WORKSHEET_LINE_61),
    (63, PRINCIPAL_RESIDENCE_WORKSHEET_LINE_63),
    (64, PRINCIPAL_RESIDENCE_WORKSHEET_LINE_64),
    (66, PRINCIPAL_RESIDENCE_WORKSHEET_LINE_66),
]

# Line 18 "Line 14 minus line 17" and the lines after it print no floor; lines 16, 17, 3, 6 and 23
# are never negative (a multiplication of amounts, a floor, or a count of years).
SIGNED_WORKSHEET_LINES = {18, 19, 21, 24, 26, 27, 59, 61, 63, 64, 66}


def test_the_worksheet_counts_are_non_negative_int_counts_in_the_snapshot(
    registry: ArtifactRegistry,
) -> None:
    for kind in WORKSHEET_COUNTS:
        assert kind.value_type is int, kind.identifier
        assert non_negative(kind) is True, kind.identifier
        assert registry.get(kind.identifier) is kind
        assert kind.identifier in COUNTS
        assert kind.identifier in REGISTERED


def test_the_worksheet_money_inputs_are_non_negative_decimals_in_the_snapshot(
    registry: ArtifactRegistry,
) -> None:
    for kind in WORKSHEET_MONEY_INPUTS:
        assert kind.value_type is Decimal, kind.identifier
        assert non_negative(kind) is True, kind.identifier
        assert registry.get(kind.identifier) is kind
        assert kind.identifier in REGISTERED
        assert kind.identifier not in COUNTS
        assert kind.identifier not in SIGNED


def test_the_worksheet_record_fields_are_appended_to_the_properties_record() -> None:
    # Worksheet line 12 is appended last, after the figures the worksheet already read.
    assert PRINCIPAL_RESIDENCE_PROPERTIES.fields[-10:] == (
        RESIDENCE_T664_FILED,
        RESIDENCE_WS_YEARS_DESIGNATED_AFTER_1981,
        RESIDENCE_WS_YEARS_OWNED_AFTER_1981,
        RESIDENCE_WS_DESIGNATED_PROCEEDS,
        RESIDENCE_WS_ADJUSTED_COST_BASE_FEB_22_1994,
        RESIDENCE_WS_FMV_FEB_22_1994,
        RESIDENCE_WS_ELECTED_CAPITAL_GAIN,
        RESIDENCE_WS_MONTHS_OWNED_AFTER_FEB_1992,
        RESIDENCE_WS_MONTHS_OWNED_AFTER_1971,
        RESIDENCE_WS_COST_BASE_ADJUSTMENTS_TO_FEB_1994,
    )


def test_the_worksheet_line_kinds_are_registered_under_their_line(
    registry: ArtifactRegistry,
) -> None:
    for line, kind in WORKSHEET_LINE_KINDS:
        assert kind.identifier == f"ca/principal_residence_worksheet_line_{line}", line
        assert kind.value_type is Decimal, line
        assert registry.get(f"ca/principal_residence_worksheet_line_{line}") is kind, line


def test_the_worksheet_lines_that_can_be_negative_are_signed_kinds() -> None:
    for line, kind in WORKSHEET_LINE_KINDS:
        assert non_negative(kind) is (line not in SIGNED_WORKSHEET_LINES), line


def test_the_worksheet_lines_are_in_the_snapshot_with_their_signs() -> None:
    for line, kind in WORKSHEET_LINE_KINDS:
        assert kind.identifier in REGISTERED, line
        assert (kind.identifier in SIGNED) is (line in SIGNED_WORKSHEET_LINES), line


def test_the_part_4_lines_are_registered_with_their_signs(registry: ArtifactRegistry) -> None:
    # Line 56 "Reduction ... (line 66 of Form T2091(IND)-WS)" prints no floor; line 57 is floored.
    assert PRINCIPAL_RESIDENCE_LINE_56.identifier == "ca/principal_residence_line_56"
    assert PRINCIPAL_RESIDENCE_LINE_56.value_type is Decimal
    assert non_negative(PRINCIPAL_RESIDENCE_LINE_56) is False
    assert PRINCIPAL_RESIDENCE_LINE_56.identifier in SIGNED
    assert registry.get("ca/principal_residence_line_56") is PRINCIPAL_RESIDENCE_LINE_56

    assert PRINCIPAL_RESIDENCE_LINE_57.identifier == "ca/principal_residence_line_57"
    assert PRINCIPAL_RESIDENCE_LINE_57.value_type is Decimal
    assert non_negative(PRINCIPAL_RESIDENCE_LINE_57) is True
    assert PRINCIPAL_RESIDENCE_LINE_57.identifier not in SIGNED
    assert registry.get("ca/principal_residence_line_57") is PRINCIPAL_RESIDENCE_LINE_57


# --- Form T2091(IND)-WS Part 2: the lines 30 to 58 that are calculated, and their signs --------
#
# Each calculated line of Part 2 is one kind, the total over the properties sold of that line. A
# line the form does not floor can be negative: the differences and the products of a signed
# figure, and the quotients and the lesser amount of them. A sum of non-negative figures, a floored
# difference (area A and area B's line 47, area C's line 50 and area D's line 55) and a count are
# not negative.

PART_2_WORKSHEET_LINE_KINDS: list[tuple[int, ArtifactKind[Decimal]]] = [
    (30, PRINCIPAL_RESIDENCE_WORKSHEET_LINE_30),
    (32, PRINCIPAL_RESIDENCE_WORKSHEET_LINE_32),
    (33, PRINCIPAL_RESIDENCE_WORKSHEET_LINE_33),
    (35, PRINCIPAL_RESIDENCE_WORKSHEET_LINE_35),
    (36, PRINCIPAL_RESIDENCE_WORKSHEET_LINE_36),
    (40, PRINCIPAL_RESIDENCE_WORKSHEET_LINE_40),
    (41, PRINCIPAL_RESIDENCE_WORKSHEET_LINE_41),
    (44, PRINCIPAL_RESIDENCE_WORKSHEET_LINE_44),
    (46, PRINCIPAL_RESIDENCE_WORKSHEET_LINE_46),
    (47, PRINCIPAL_RESIDENCE_WORKSHEET_LINE_47),
    (50, PRINCIPAL_RESIDENCE_WORKSHEET_LINE_50),
    (53, PRINCIPAL_RESIDENCE_WORKSHEET_LINE_53),
    (55, PRINCIPAL_RESIDENCE_WORKSHEET_LINE_55),
    (58, PRINCIPAL_RESIDENCE_WORKSHEET_LINE_58),
]

# Line 30 "Line 28 minus line 29", line 33 and line 35 (from it), line 41 "Line 37 minus line 40",
# lines 44 and 46 (from it) and line 58 "lesser of line 56 or line 57", which may be negative.
PART_2_SIGNED_LINES = {30, 33, 35, 41, 44, 46, 58}


def test_the_worksheet_part_2_line_kinds_are_registered_under_their_line(
    registry: ArtifactRegistry,
) -> None:
    for line, kind in PART_2_WORKSHEET_LINE_KINDS:
        assert kind.identifier == f"ca/principal_residence_worksheet_line_{line}", line
        assert kind.value_type is Decimal, line
        assert registry.get(f"ca/principal_residence_worksheet_line_{line}") is kind, line


def test_the_worksheet_part_2_line_kinds_are_signed_as_the_form_has_them() -> None:
    for line, kind in PART_2_WORKSHEET_LINE_KINDS:
        assert non_negative(kind) is (line not in PART_2_SIGNED_LINES), line


def test_the_worksheet_part_2_line_kinds_are_in_the_snapshot_with_their_signs() -> None:
    for line, kind in PART_2_WORKSHEET_LINE_KINDS:
        assert kind.identifier in REGISTERED, line
        assert (kind.identifier in SIGNED) is (line in PART_2_SIGNED_LINES), line
        assert kind.identifier not in COUNTS, line


def test_the_worksheet_cost_base_adjustments_input_is_a_non_negative_money_field(
    registry: ArtifactRegistry,
) -> None:
    kind = RESIDENCE_WS_COST_BASE_ADJUSTMENTS_TO_FEB_1994

    assert kind.identifier == "ca/residence_ws_cost_base_adjustments_to_feb_1994"
    assert kind.value_type is Decimal
    assert non_negative(kind) is True
    assert registry.get(kind.identifier) is kind
    assert kind.identifier in REGISTERED
    assert kind.identifier not in SIGNED
    assert kind.identifier not in COUNTS


def test_the_eligible_dependants_checked_is_a_non_negative_count(
    registry: ArtifactRegistry,
) -> None:
    # `ca/yes_or_no_count` checks the caller's 0 or 1 before the eligible dependant amount is
    # multiplied by it (T1 line 30400); the raw count stays beside it.
    assert registry.get("ca/eligible_dependants_checked") is ELIGIBLE_DEPENDANTS_CHECKED
    assert registry.get("ca/eligible_dependants") is ELIGIBLE_DEPENDANTS
    assert ELIGIBLE_DEPENDANTS_CHECKED.value_type is int
    assert non_negative(ELIGIBLE_DEPENDANTS_CHECKED) is True


def test_the_spouse_and_dependant_both_counts_are_registered_non_negative_int_counts(
    registry: ArtifactRegistry,
) -> None:
    # T1 lines 30300 and 30400 claimed together (Schedule 5): the count of the spouse amount and the
    # eligible dependant amount both above 0, and its checked count, which refuses a 1 (an input
    # error, not capped).
    for identifier, kind in (
        ("ca/spouse_and_dependant_both", SPOUSE_AND_DEPENDANT_BOTH),
        ("ca/spouse_and_dependant_both_checked", SPOUSE_AND_DEPENDANT_BOTH_CHECKED),
    ):
        assert registry.get(identifier) is kind
        assert kind.value_type is int, identifier
        assert non_negative(kind) is True, identifier
        assert identifier in COUNTS
    assert SPOUSE_AND_DEPENDANT_BOTH_CHECKED is not SPOUSE_AND_DEPENDANT_BOTH


def test_the_eligible_dependant_claim_allowed_counts_are_registered_non_negative_int_counts(
    registry: ArtifactRegistry,
) -> None:
    # Schedule 5 line 30400 "If you did not claim an amount on line 30300": the count of whether the
    # claim is allowed, and its checked count, which refuses a 0 (an input error, not capped).
    for identifier, kind in (
        ("ca/eligible_dependant_claim_allowed", ELIGIBLE_DEPENDANT_CLAIM_ALLOWED),
        ("ca/eligible_dependant_claim_allowed_checked", ELIGIBLE_DEPENDANT_CLAIM_ALLOWED_CHECKED),
    ):
        assert registry.get(identifier) is kind
        assert kind.value_type is int, identifier
        assert non_negative(kind) is True, identifier
        assert identifier in COUNTS
    assert ELIGIBLE_DEPENDANT_CLAIM_ALLOWED_CHECKED is not ELIGIBLE_DEPENDANT_CLAIM_ALLOWED


def test_the_partner_lived_with_counts_are_registered_non_negative_int_counts(
    registry: ArtifactRegistry,
) -> None:
    # Schedule 5 line 30400 "you were not living with them, supporting them, or being supported by
    # them": the optional answer, and its checked count, which refuses a 2 (an input error, not
    # capped).
    for identifier, kind in (
        (
            "ca/partner_lived_with_supported_or_supported_by",
            PARTNER_LIVED_WITH_SUPPORTED_OR_SUPPORTED_BY,
        ),
        (
            "ca/partner_lived_with_supported_or_supported_by_checked",
            PARTNER_LIVED_WITH_SUPPORTED_OR_SUPPORTED_BY_CHECKED,
        ),
    ):
        assert registry.get(identifier) is kind
        assert kind.value_type is int, identifier
        assert non_negative(kind) is True, identifier
        assert identifier in COUNTS
    assert (
        PARTNER_LIVED_WITH_SUPPORTED_OR_SUPPORTED_BY_CHECKED
        is not PARTNER_LIVED_WITH_SUPPORTED_OR_SUPPORTED_BY
    )


def test_the_caregiver_without_its_base_counts_are_registered_non_negative_int_counts(
    registry: ArtifactRegistry,
) -> None:
    # T1 line 30425 (Schedule 5): the Canada caregiver amount claimed on line 51090 or line 51100
    # without the spouse or eligible dependant amount it builds on (line 30300 or line 30400), a
    # count of 1, and its checked count, which refuses a 1 (an input error, not capped).
    for identifier, kind in (
        ("ca/spouse_caregiver_without_spouse_amount", SPOUSE_CAREGIVER_WITHOUT_SPOUSE_AMOUNT),
        (
            "ca/spouse_caregiver_without_spouse_amount_checked",
            SPOUSE_CAREGIVER_WITHOUT_SPOUSE_AMOUNT_CHECKED,
        ),
        (
            "ca/dependant_caregiver_without_dependant_amount",
            DEPENDANT_CAREGIVER_WITHOUT_DEPENDANT_AMOUNT,
        ),
        (
            "ca/dependant_caregiver_without_dependant_amount_checked",
            DEPENDANT_CAREGIVER_WITHOUT_DEPENDANT_AMOUNT_CHECKED,
        ),
    ):
        assert registry.get(identifier) is kind
        assert kind.value_type is int, identifier
        assert non_negative(kind) is True, identifier
        assert identifier in COUNTS
    assert (
        SPOUSE_CAREGIVER_WITHOUT_SPOUSE_AMOUNT_CHECKED is not SPOUSE_CAREGIVER_WITHOUT_SPOUSE_AMOUNT
    )
    assert (
        DEPENDANT_CAREGIVER_WITHOUT_DEPENDANT_AMOUNT_CHECKED
        is not DEPENDANT_CAREGIVER_WITHOUT_DEPENDANT_AMOUNT
    )


def test_the_under_18_with_another_age_counts_are_registered_non_negative_int_counts(
    registry: ArtifactRegistry,
) -> None:
    # Worksheet ON428 line 58440 (under 18 on December 31) entered with Form ON428 line 10 (born in
    # 1960 or earlier) or with 18 or older at the end of 2025, a count of 1, and its checked count,
    # which refuses a 1 (an input error, not capped).
    for identifier, kind in (
        ("ca/under_18_and_born_in_1960_or_earlier", UNDER_18_AND_BORN_IN_1960_OR_EARLIER),
        (
            "ca/under_18_and_born_in_1960_or_earlier_checked",
            UNDER_18_AND_BORN_IN_1960_OR_EARLIER_CHECKED,
        ),
        ("ca/under_18_and_aged_18_or_older", UNDER_18_AND_AGED_18_OR_OLDER),
        ("ca/under_18_and_aged_18_or_older_checked", UNDER_18_AND_AGED_18_OR_OLDER_CHECKED),
    ):
        assert registry.get(identifier) is kind
        assert kind.value_type is int, identifier
        assert non_negative(kind) is True, identifier
        assert identifier in COUNTS
    assert UNDER_18_AND_BORN_IN_1960_OR_EARLIER_CHECKED is not UNDER_18_AND_BORN_IN_1960_OR_EARLIER
    assert UNDER_18_AND_AGED_18_OR_OLDER_CHECKED is not UNDER_18_AND_AGED_18_OR_OLDER


def test_the_principal_residence_designation_box_is_a_non_negative_int_count(
    registry: ArtifactRegistry,
) -> None:
    kind = PRINCIPAL_RESIDENCE_DESIGNATION_BOX

    assert kind.identifier == "ca/principal_residence_designation_box"
    assert kind.value_type is int
    assert non_negative(kind) is True
    assert registry.get(kind.identifier) is kind
    assert kind.identifier in REGISTERED
    assert kind.identifier in COUNTS
    assert kind.identifier not in SIGNED


YES_OR_NO_CHECKED = (
    (SPOUSES_CLAIMED, SPOUSES_CLAIMED_CHECKED),
    (SPOUSE_CAREGIVER_ELIGIBLE, SPOUSE_CAREGIVER_ELIGIBLE_CHECKED),
    (DEPENDANT_CAREGIVER_ELIGIBLE, DEPENDANT_CAREGIVER_ELIGIBLE_CHECKED),
    (DEPENDANT_CAREGIVER_AGED_18_OR_OLDER, DEPENDANT_CAREGIVER_AGED_18_OR_OLDER_CHECKED),
    (ELIGIBLE_FOR_DISABILITY_AMOUNT, ELIGIBLE_FOR_DISABILITY_AMOUNT_CHECKED),
    (UNDER_18_ON_DECEMBER_31, UNDER_18_ON_DECEMBER_31_CHECKED),
)


@pytest.mark.parametrize(("raw", "checked"), YES_OR_NO_CHECKED, ids=lambda kind: kind.identifier)
def test_each_yes_or_no_checked_kind_is_a_non_negative_count_named_after_its_input(
    raw: ArtifactKind[int], checked: ArtifactKind[int], registry: ArtifactRegistry
) -> None:
    # `ca/yes_or_no_count` checks the caller's 0 or 1 before the steps that read it; a count of 2 or
    # more is refused, not capped.
    assert checked.identifier == f"{raw.identifier}_checked"
    assert registry.get(checked.identifier) is checked
    assert checked.value_type is int
    assert non_negative(checked) is True


# T1 General 2025 Step 5 Part A, lines 71 to 75, the printed column figures of line 76 ("Federal tax
# on taxable income"). Each is a non-negative money kind in the snapshot; line 76 is checked with
# the family's other kinds.
T1_PART_A_LINE_KINDS = (
    (71, "ca/federal_bracket_lower_bound_line_71"),
    (72, "ca/federal_taxable_income_over_lower_bound_line_72"),
    (73, "ca/federal_bracket_column_rate_line_73"),
    (74, "ca/federal_excess_times_column_rate_line_74"),
    (75, "ca/federal_tax_at_column_start_line_75"),
)


def test_the_part_a_lines_71_to_75_are_registered_non_negative_money_kinds() -> None:
    for line, identifier in T1_PART_A_LINE_KINDS:
        kind = bundled_kinds().kind(identifier)

        assert kind.identifier == identifier, line
        assert kind.value_type is Decimal, line
        assert non_negative(kind) is True, line
        assert identifier in REGISTERED, line
