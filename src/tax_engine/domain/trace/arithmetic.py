"""Trace lines for arithmetic and comparisons: totals and sums, rates, fractions and ratios
applied, differences, caps and bounds, the lesser or greater of figures, quotients and
gates.
"""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal

from tax_engine.domain.artifact import ArtifactKind, Money
from tax_engine.domain.kinds import RecordListKind
from tax_engine.domain.parameters.amount import Amount
from tax_engine.domain.parameters.credit import Credit
from tax_engine.domain.parameters.datasets import ParameterDataset
from tax_engine.domain.parameters.factor import Factor
from tax_engine.domain.parameters.fraction import Fraction
from tax_engine.domain.parameters.rate import Rate
from tax_engine.domain.parameters.rounding import RoundingRule
from tax_engine.domain.parameters.threshold_rate import ThresholdRate
from tax_engine.domain.trace.base import TraceLine

__all__ = [
    "RoundedTotalLine",
    "SumLine",
    "SumNotBelowZeroLine",
    "RateAppliedLine",
    "RateFigureLine",
    "LesserOfRateLine",
    "DividedByRateLine",
    "SignChosenDifferenceLine",
    "SubtractedLine",
    "SubtractedNotBelowZeroLine",
    "SubtractedCountsNotBelowZeroLine",
    "CreditAmountLine",
    "CappedAmountLine",
    "LesserOfLine",
    "LesserOfCountsLine",
    "LesserOfWithMaximumLine",
    "GreaterOfLine",
    "PerUnitAmountLine",
    "MultipleOverLine",
    "AtMostLine",
    "ClaimAtMostLine",
    "FractionAppliedLine",
    "PercentageAppliedLine",
    "MultipliedByRateLine",
    "RatioAppliedLine",
    "TimesCountLine",
    "AmountIfCountLine",
    "AmountLeftBlankLine",
    "QuotientLine",
    "ProductLine",
    "MultiplyCountsLine",
    "ThresholdGateLine",
    "AmountOrDividedByRateLine",
    "CountAtLeastLine",
    "CountAtMostLine",
    "CountAtMostFigureLine",
    "CountAtMostFigureWithOthersLine",
    "CountAtLeastFigureLine",
    "CountNotRefusedLine",
    "MoreThanPerUnitLine",
    "YesOrNoCountLine",
    "CountWithoutRecordsLine",
    "AmountWhenMoreLine",
    "RatioTruncatedLine",
    "PositivePartOfNegationLine",
    "LesserOfWhenPositiveLine",
]


@dataclass(frozen=True)
class RoundedTotalLine(TraceLine):
    """The total produced as `output` on `base` (worth `base_amount`), rounded with `rounding`."""

    output: Money
    base: Money
    base_amount: Decimal
    rounding: RoundingRule
    total: Decimal

    @property
    def amount(self) -> Decimal:
        """The rounded total."""
        return self.total

    @property
    def label(self) -> str | None:
        """The label of the figure this line is about."""
        return self.output.label


@dataclass(frozen=True)
class SumLine(TraceLine):
    """The `total` produced as `output` by adding `parts`, each a kind and its value, in order,
    the exact sum rounded once with `rounding`."""

    output: Money
    parts: tuple[tuple[Money, Decimal], ...]
    rounding: RoundingRule
    total: Decimal

    @property
    def amount(self) -> Decimal:
        """The total of the parts."""
        return self.total

    @property
    def total_after_first(self) -> Decimal:
        """The exact sum of every part but the first."""
        return sum((amount for _, amount in self.parts[1:]), Decimal(0))

    @property
    def label(self) -> str | None:
        """The label of the figure this line is about."""
        return self.output.label


@dataclass(frozen=True)
class SumNotBelowZeroLine(TraceLine):
    """The `total` produced as `output` by adding `parts`, taken as 0 when the exact sum is not
    above zero, and rounded once with `rounding`.

    A line type of its own, so a check matching plain `SumLine`s never catches floored ones.
    """

    output: Money
    parts: tuple[tuple[Money, Decimal], ...]
    rounding: RoundingRule
    total: Decimal

    @property
    def amount(self) -> Decimal:
        """The floored total."""
        return self.total

    @property
    def total_after_first(self) -> Decimal:
        """The exact sum of every part but the first."""
        return sum((amount for _, amount in self.parts[1:]), Decimal(0))

    @property
    def label(self) -> str | None:
        """The label of the figure this line is about."""
        return self.output.label


@dataclass(frozen=True)
class RateAppliedLine(TraceLine):
    """The `result` produced as `output` by `base` (worth `base_amount`) × `rate`, rounded."""

    output: Money
    base: Money
    base_amount: Decimal
    rate: Rate
    rounding: RoundingRule
    result: Decimal

    @property
    def amount(self) -> Decimal:
        """The rounded product."""
        return self.result

    @property
    def label(self) -> str | None:
        """The label of the figure this line is about."""
        return self.output.label


@dataclass(frozen=True)
class RateFigureLine(TraceLine):
    """The `output`: the rate of the `rate` dataset, as it is, with no rounding."""

    output: Money
    rate: Rate

    @property
    def amount(self) -> Decimal:
        """The dataset's rate."""
        return self.rate.value

    @property
    def label(self) -> str | None:
        """The label of the figure this line is about."""
        return self.output.label


@dataclass(frozen=True)
class LesserOfRateLine(TraceLine):
    """The `rate` produced as `output`: the rate of the least of `parts`, each an amount kind with
    its value and its rate; of equal least amounts, the smallest of their rates."""

    output: Money
    parts: tuple[tuple[Money, Decimal, Decimal], ...]
    rate: Decimal

    @property
    def amount(self) -> Decimal:
        """The rate of a further dollar of the least amount."""
        return self.rate

    @property
    def label(self) -> str | None:
        """The label of the figure this line is about."""
        return self.output.label


@dataclass(frozen=True)
class DividedByRateLine(TraceLine):
    """The `result` produced as `output` by `dividend` (worth `dividend_amount`) ÷ `rate`."""

    output: Money
    dividend: Money
    dividend_amount: Decimal
    rate: Rate
    rounding: RoundingRule
    result: Decimal

    @property
    def amount(self) -> Decimal:
        """The rounded quotient."""
        return self.result

    @property
    def label(self) -> str | None:
        """The label of the figure this line is about."""
        return self.output.label


@dataclass(frozen=True)
class SignChosenDifferenceLine(TraceLine):
    """The `result` produced as `output` from `difference` (worth `difference_amount`), picked by
    the sign of `sign` (worth `sign_amount`) against `reference` (worth `reference_amount`).

    A non-negative sign amount gives the difference; a negative one gives the lesser of the
    reference and the magnitude of the difference, as a negative number.
    """

    output: Money
    sign: Money
    sign_amount: Decimal
    reference: Money
    reference_amount: Decimal
    difference: Money
    difference_amount: Decimal
    result: Decimal

    @property
    def amount(self) -> Decimal:
        """The chosen, signed figure."""
        return self.result

    @property
    def label(self) -> str | None:
        """The label of the figure this line is about."""
        return self.output.label


@dataclass(frozen=True)
class SubtractedLine(TraceLine):
    """`output` = `minuend` (worth `minuend_amount`) less `subtrahend` (worth `subtrahend_amount`),
    the exact difference rounded once with `rounding`; `result` may be negative."""

    output: Money
    minuend: Money
    minuend_amount: Decimal
    subtrahend: Money
    subtrahend_amount: Decimal
    rounding: RoundingRule
    result: Decimal

    @property
    def amount(self) -> Decimal:
        """The difference."""
        return self.result

    @property
    def label(self) -> str | None:
        """The label of the figure this line is about."""
        return self.output.label


@dataclass(frozen=True)
class SubtractedNotBelowZeroLine(TraceLine):
    """`output` = `minuend` less `subtrahend` (each with its amount), not below zero, rounded once
    with `rounding`: `result` is the difference, or 0 when it is not above zero.

    A line type of its own, so a check matching plain `SubtractedLine`s never catches floored ones.
    """

    output: Money
    minuend: Money
    minuend_amount: Decimal
    subtrahend: Money
    subtrahend_amount: Decimal
    rounding: RoundingRule
    result: Decimal

    @property
    def amount(self) -> Decimal:
        """The floored result."""
        return self.result

    @property
    def label(self) -> str | None:
        """The label of the figure this line is about."""
        return self.output.label


@dataclass(frozen=True)
class SubtractedCountsNotBelowZeroLine(TraceLine):
    """`output` = `minuend` less `subtrahend` (each a count kind with its count), not below zero:
    `result` is the difference, or 0 when it is not above zero.

    The counts version of `SubtractedNotBelowZeroLine`; whole numbers are exact, so nothing is
    rounded.
    """

    output: ArtifactKind[int]
    minuend: ArtifactKind[int]
    minuend_count: int
    subtrahend: ArtifactKind[int]
    subtrahend_count: int
    result: int

    @property
    def amount(self) -> Decimal:
        """The floored result."""
        return Decimal(self.result)

    @property
    def label(self) -> str | None:
        """The label of the figure this line is about."""
        return self.output.label


@dataclass(frozen=True)
class CreditAmountLine(TraceLine):
    """A credit dataset's amount `basis` produced as `output`, rounded to `value`."""

    output: Money
    basis: Credit
    rounding: RoundingRule
    value: Decimal

    @property
    def amount(self) -> Decimal:
        """The rounded credit amount."""
        return self.value

    @property
    def label(self) -> str | None:
        """The label of the figure this line is about."""
        return self.output.label


@dataclass(frozen=True)
class CappedAmountLine(TraceLine):
    """The `result` produced as `output`: the lesser of `base` (worth `base_amount`) and `cap`,
    rounded with `rounding`."""

    output: Money
    base: Money
    base_amount: Decimal
    cap: ParameterDataset[Amount]
    rounding: RoundingRule
    result: Decimal

    @property
    def amount(self) -> Decimal:
        """The rounded lesser."""
        return self.result

    @property
    def label(self) -> str | None:
        """The label of the figure this line is about."""
        return self.output.label


@dataclass(frozen=True)
class LesserOfLine(TraceLine):
    """The `result` produced as `output`: the least of `parts`, each a kind and its value."""

    output: Money
    parts: tuple[tuple[Money, Decimal], ...]
    result: Decimal

    @property
    def amount(self) -> Decimal:
        """The least of the parts."""
        return self.result

    @property
    def label(self) -> str | None:
        """The label of the figure this line is about."""
        return self.output.label


@dataclass(frozen=True)
class LesserOfCountsLine(TraceLine):
    """The `result` produced as `output`: the least of `parts`, each a count kind and its count."""

    output: ArtifactKind[int]
    parts: tuple[tuple[ArtifactKind[int], int], ...]
    result: int

    @property
    def amount(self) -> Decimal:
        """The least of the counts."""
        return Decimal(self.result)

    @property
    def label(self) -> str | None:
        """The label of the figure this line is about."""
        return self.output.label


@dataclass(frozen=True)
class LesserOfWithMaximumLine(TraceLine):
    """The `result` produced as `output`: the least of `parts` and the `maximum`, rounded with
    `rounding`.

    It compares several amounts and a dataset's figure, unlike `LesserOfLine` or `CappedAmountLine`.
    """

    output: Money
    parts: tuple[tuple[Money, Decimal], ...]
    maximum: ParameterDataset[Amount]
    rounding: RoundingRule
    result: Decimal

    @property
    def amount(self) -> Decimal:
        """The rounded lesser."""
        return self.result

    @property
    def label(self) -> str | None:
        """The label of the figure this line is about."""
        return self.output.label


@dataclass(frozen=True)
class GreaterOfLine(TraceLine):
    """The `result` produced as `output`: the greatest of `parts`, each a kind and its value."""

    output: Money
    parts: tuple[tuple[Money, Decimal], ...]
    result: Decimal

    @property
    def amount(self) -> Decimal:
        """The greatest of the parts."""
        return self.result

    @property
    def label(self) -> str | None:
        """The label of the figure this line is about."""
        return self.output.label


@dataclass(frozen=True)
class PerUnitAmountLine(TraceLine):
    """The `result` produced as `output`: `per_unit` for each of `count` units of `count_kind`,
    rounded once with `rounding`."""

    output: Money
    count_kind: ArtifactKind[int]
    count: int
    per_unit: Amount
    rounding: RoundingRule
    result: Decimal

    @property
    def amount(self) -> Decimal:
        """The rounded product."""
        return self.result

    @property
    def label(self) -> str | None:
        """The label of the figure this line is about."""
        return self.output.label


@dataclass(frozen=True)
class MultipleOverLine(TraceLine):
    """The `result` produced as `output`: `factor` × `base` (worth `base_amount`) less `less` (worth
    `less_amount`), not below zero, rounded once with `rounding`.
    """

    output: Money
    base: Money
    base_amount: Decimal
    factor: Factor
    less: Money
    less_amount: Decimal
    rounding: RoundingRule
    result: Decimal

    @property
    def amount(self) -> Decimal:
        """The floored, rounded result."""
        return self.result

    @property
    def label(self) -> str | None:
        """The label of the figure this line is about."""
        return self.output.label


@dataclass(frozen=True)
class AtMostLine(TraceLine):
    """`output` = `amount_kind` (worth `amount_value`), unchanged, being at most `bound` (worth
    `bound_value`).

    An amount above its bound is an error and records no line.
    """

    output: Money
    amount_kind: Money
    amount_value: Decimal
    bound: Money
    bound_value: Decimal

    @property
    def amount(self) -> Decimal:
        """The amount, as produced."""
        return self.amount_value

    @property
    def label(self) -> str | None:
        """The label of the figure this line is about."""
        return self.output.label


@dataclass(frozen=True)
class ClaimAtMostLine(TraceLine):
    """`output` = `claim_kind` (worth `claim_value`), unchanged, being at most `maximum_kind` (worth
    `maximum_value`), or being 0 when the maximum is negative.

    A claim above the maximum is an error and records no line.
    """

    output: Money
    claim_kind: Money
    claim_value: Decimal
    maximum_kind: Money
    maximum_value: Decimal

    @property
    def amount(self) -> Decimal:
        """The claim, as produced."""
        return self.claim_value

    @property
    def label(self) -> str | None:
        """The label of the figure this line is about."""
        return self.output.label


@dataclass(frozen=True)
class FractionAppliedLine(TraceLine):
    """The `result` produced as `output` by `base` (worth `base_amount`) × `fraction`, rounded.

    The amount may be unrounded.
    """

    output: Money
    base: Money
    base_amount: Decimal
    fraction: Fraction
    rounding: RoundingRule
    result: Decimal

    @property
    def amount(self) -> Decimal:
        """The rounded product."""
        return self.result

    @property
    def label(self) -> str | None:
        """The label of the figure this line is about."""
        return self.output.label


@dataclass(frozen=True)
class PercentageAppliedLine(TraceLine):
    """The `result` produced as `output` by `amount_kind` (worth `amount_value`) × `percentage_kind`
    (worth `percentage_value`) / 100, rounded once with `rounding`.

    The percentage is an artifact, so the line names its kind.
    """

    output: Money
    amount_kind: Money
    amount_value: Decimal
    percentage_kind: Money
    percentage_value: Decimal
    rounding: RoundingRule
    result: Decimal

    @property
    def amount(self) -> Decimal:
        return self.result

    @property
    def label(self) -> str | None:
        """The label of the figure this line is about."""
        return self.output.label


@dataclass(frozen=True)
class MultipliedByRateLine(TraceLine):
    """The `result` produced as `output` by `base_kind` (worth `base_value`) × `rate_kind` (worth
    `rate_value`, a fraction), rounded once with `rounding`.

    The rate is a Decimal amount artifact, so the line names its kind.
    """

    output: Money
    base_kind: Money
    base_value: Decimal
    rate_kind: Money
    rate_value: Decimal
    rounding: RoundingRule
    result: Decimal

    @property
    def amount(self) -> Decimal:
        return self.result

    @property
    def label(self) -> str | None:
        """The label of the figure this line is about."""
        return self.output.label


@dataclass(frozen=True)
class RatioAppliedLine(TraceLine):
    """The `result` produced as `output` by `amount_kind` (worth `amount_value`) × `numerator_kind`
    (worth `numerator_value`) / `denominator_kind` (worth `denominator_value`), rounded once with
    `rounding`.

    The ratio is two artifacts, so the line names their kinds.
    """

    output: Money
    amount_kind: Money
    amount_value: Decimal
    numerator_kind: Money
    numerator_value: Decimal
    denominator_kind: Money
    denominator_value: Decimal
    rounding: RoundingRule
    result: Decimal

    @property
    def amount(self) -> Decimal:
        """The rounded quotient."""
        return self.result

    @property
    def label(self) -> str | None:
        """The label of the figure this line is about."""
        return self.output.label


@dataclass(frozen=True)
class TimesCountLine(TraceLine):
    """The `result` produced as `output`: `amount_kind` (worth `amount_value`) for each of `count`
    units of `count_kind`, the exact product rounded once with `rounding`.
    """

    output: Money
    amount_kind: Money
    amount_value: Decimal
    count_kind: ArtifactKind[int]
    count: int
    rounding: RoundingRule
    result: Decimal

    @property
    def amount(self) -> Decimal:
        """The rounded product."""
        return self.result

    @property
    def label(self) -> str | None:
        """The label of the figure this line is about."""
        return self.output.label


@dataclass(frozen=True)
class AmountIfCountLine(TraceLine):
    """The `amount_kind` (worth `amount_value`) produced as `output`, unchanged, because
    `count_kind` is `count`, which is not 0."""

    output: Money
    amount_kind: Money
    amount_value: Decimal
    count_kind: ArtifactKind[int]
    count: int

    @property
    def amount(self) -> Decimal:
        """The amount, as produced."""
        return self.amount_value

    @property
    def label(self) -> str | None:
        """The label of the figure this line is about."""
        return self.output.label


@dataclass(frozen=True)
class AmountLeftBlankLine(TraceLine):
    """`output` is left blank because `count_kind` is 0, so `amount_kind` (worth `amount_value`)
    does not apply."""

    output: Money
    amount_kind: Money
    amount_value: Decimal
    count_kind: ArtifactKind[int]

    @property
    def amount(self) -> Decimal:
        """0: a blank has no figure."""
        return Decimal(0)

    @property
    def label(self) -> str | None:
        """The label of the figure this line is about."""
        return self.output.label


@dataclass(frozen=True)
class QuotientLine(TraceLine):
    """The `result` produced as `output`: `dividend` (worth `dividend_amount`) divided by `divisor`
    (worth `divisor_amount`), the exact quotient rounded once with `rounding`.

    A zero divisor gives 0; `rounding` is still recorded.
    """

    output: Money
    dividend: Money
    dividend_amount: Decimal
    divisor: Money
    divisor_amount: Decimal
    rounding: RoundingRule
    result: Decimal

    @property
    def amount(self) -> Decimal:
        """The rounded quotient."""
        return self.result

    @property
    def label(self) -> str | None:
        """The label of the figure this line is about."""
        return self.output.label


@dataclass(frozen=True)
class ProductLine(TraceLine):
    """The `result` produced as `output`: `multiplicand` (worth `multiplicand_amount`) multiplied by
    `multiplier` (worth `multiplier_amount`), the exact product rounded once with `rounding`.
    """

    output: Money
    multiplicand: Money
    multiplicand_amount: Decimal
    multiplier: Money
    multiplier_amount: Decimal
    rounding: RoundingRule
    result: Decimal

    @property
    def amount(self) -> Decimal:
        """The rounded product."""
        return self.result

    @property
    def label(self) -> str | None:
        """The label of the figure this line is about."""
        return self.output.label


@dataclass(frozen=True)
class MultiplyCountsLine(TraceLine):
    """The `result` produced as `output`: the product of `parts`, each a kind and its count."""

    output: ArtifactKind[int]
    parts: tuple[tuple[ArtifactKind[int], int], ...]
    result: int

    @property
    def amount(self) -> Decimal:
        """The product of the counts."""
        return Decimal(self.result)

    @property
    def label(self) -> str | None:
        """The label of the figure this line is about."""
        return self.output.label


@dataclass(frozen=True)
class ThresholdGateLine(TraceLine):
    """The `result` produced as `output`: `amount_kind` (worth `amount_value`) when `gate_kind`
    (worth `gate_value`) is at least `threshold`, otherwise 0, rounded with `rounding`.
    """

    output: Money
    amount_kind: Money
    amount_value: Decimal
    gate_kind: Money
    gate_value: Decimal
    threshold: Amount
    rounding: RoundingRule
    result: Decimal

    @property
    def amount(self) -> Decimal:
        """The rounded amount, or 0 when gated off."""
        return self.result

    @property
    def label(self) -> str | None:
        """The label of the figure this line is about."""
        return self.output.label


@dataclass(frozen=True)
class AmountOrDividedByRateLine(TraceLine):
    """The figure `result` for `output`: the tested amount passed through, or a figure divided.

    At or below the `limit`'s threshold the tested amount (`amount_kind`, `amount_value`) is the
    result; over it the result is `dividend_value` of `dividend_kind` divided by the limit's rate.
    Either way it is rounded with `rounding`.
    """

    output: Money
    amount_kind: Money
    amount_value: Decimal
    dividend_kind: Money
    dividend_value: Decimal
    limit: ThresholdRate
    rounding: RoundingRule
    result: Decimal

    @property
    def amount(self) -> Decimal:
        """The figure chosen."""
        return self.result

    @property
    def label(self) -> str | None:
        """The label of the figure this line is about."""
        return self.output.label


@dataclass(frozen=True)
class CountAtLeastLine(TraceLine):
    """`output` = `count_kind` (worth `count`), unchanged, being at least `minimum_kind` (worth
    `minimum`).

    A count below its minimum is an error and records no line.
    """

    output: ArtifactKind[int]
    count_kind: ArtifactKind[int]
    count: int
    minimum_kind: ArtifactKind[int]
    minimum: int

    @property
    def amount(self) -> Decimal:
        """The count, as produced."""
        return Decimal(self.count)

    @property
    def label(self) -> str | None:
        """The label of the figure this line is about."""
        return self.output.label


@dataclass(frozen=True)
class MoreThanPerUnitLine(TraceLine):
    """`output` = `total_kind` (worth `total`), unchanged, being more than `minimum_total`:
    `per_unit` for each of `count` units of `count_kind`, rounded once with `rounding`.

    A total not more than the minimum is an error and records no line.
    """

    output: Money
    total_kind: Money
    total: Decimal
    count_kind: ArtifactKind[int]
    count: int
    per_unit: Amount
    rounding: RoundingRule
    minimum_total: Decimal

    @property
    def amount(self) -> Decimal:
        """The total, as produced."""
        return self.total

    @property
    def label(self) -> str | None:
        """The label of the figure this line is about."""
        return self.output.label


@dataclass(frozen=True)
class CountAtMostLine(TraceLine):
    """`output` = `count_kind` (worth `count`), unchanged, being at most `maximum_kind` (worth
    `maximum`).

    A count above its maximum is an error and records no line.
    """

    output: ArtifactKind[int]
    count_kind: ArtifactKind[int]
    count: int
    maximum_kind: ArtifactKind[int]
    maximum: int

    @property
    def amount(self) -> Decimal:
        """The count, as produced."""
        return Decimal(self.count)

    @property
    def label(self) -> str | None:
        """The label of the figure this line is about."""
        return self.output.label


@dataclass(frozen=True)
class CountAtMostFigureLine(TraceLine):
    """`output` = `count_kind` (worth `count`), unchanged, being at most the `maximum` dataset's
    figure.

    A count above the figure is an error and records no line.
    """

    output: ArtifactKind[int]
    count_kind: ArtifactKind[int]
    count: int
    maximum: ParameterDataset[Amount]

    @property
    def amount(self) -> Decimal:
        """The count, as produced."""
        return Decimal(self.count)

    @property
    def label(self) -> str | None:
        """The label of the figure this line is about."""
        return self.output.label


@dataclass(frozen=True)
class CountAtMostFigureWithOthersLine(TraceLine):
    """`output` = `count_kind` (worth `count`), unchanged, its total with the `others` (each a kind
    and its count) being at most the `maximum` dataset's figure.

    A total above the figure is an error and records no line.
    """

    output: ArtifactKind[int]
    count_kind: ArtifactKind[int]
    count: int
    others: tuple[tuple[ArtifactKind[int], int], ...]
    maximum: ParameterDataset[Amount]

    @property
    def amount(self) -> Decimal:
        """The count, as produced."""
        return Decimal(self.count)

    @property
    def label(self) -> str | None:
        """The label of the figure this line is about."""
        return self.output.label


@dataclass(frozen=True)
class CountAtLeastFigureLine(TraceLine):
    """`output` = `count_kind` (worth `count`), unchanged, being at least the `minimum` dataset's
    figure.

    A count below the figure is an error and records no line.
    """

    output: ArtifactKind[int]
    count_kind: ArtifactKind[int]
    count: int
    minimum: ParameterDataset[Amount]

    @property
    def amount(self) -> Decimal:
        """The count, as produced."""
        return Decimal(self.count)

    @property
    def label(self) -> str | None:
        """The label of the figure this line is about."""
        return self.output.label


@dataclass(frozen=True)
class YesOrNoCountLine(TraceLine):
    """`output` = `count_kind` (worth `count`), unchanged, being a yes or no answer of 0 or 1.

    A count above 1 is an error and records no line.
    """

    output: ArtifactKind[int]
    count_kind: ArtifactKind[int]
    count: int

    @property
    def amount(self) -> Decimal:
        """The count, as produced."""
        return Decimal(self.count)

    @property
    def label(self) -> str | None:
        """The label of the figure this line is about."""
        return self.output.label


@dataclass(frozen=True)
class CountWithoutRecordsLine(TraceLine):
    """`output` = `count_kind` (worth `count`), unchanged, checked against `record_count` records of
    `records_kind`: the count is 0, or no record is held.

    A count above 0 with a record is an error and records no line.
    """

    output: ArtifactKind[int]
    count_kind: ArtifactKind[int]
    count: int
    records_kind: RecordListKind
    record_count: int

    @property
    def amount(self) -> Decimal:
        """The count, as produced."""
        return Decimal(self.count)

    @property
    def label(self) -> str | None:
        """The label of the figure this line is about."""
        return self.output.label


@dataclass(frozen=True)
class CountNotRefusedLine(TraceLine):
    """`output` = `count_kind` (worth `count`), unchanged, no listed condition refusing it.

    A refused count is an error and records no line.
    """

    output: ArtifactKind[int]
    count_kind: ArtifactKind[int]
    count: int

    @property
    def amount(self) -> Decimal:
        """The count, as produced."""
        return Decimal(self.count)

    @property
    def label(self) -> str | None:
        """The label of the figure this line is about."""
        return self.output.label


@dataclass(frozen=True)
class AmountWhenMoreLine(TraceLine):
    """The `result` produced as `output`: `amount_kind` (worth `amount_value`) if `more_kind` (worth
    `more_value`) is more than `than_kind` (worth `than_value`), else 0.

    The figure compared with is an artifact; nothing is rounded.
    """

    output: Money
    amount_kind: Money
    amount_value: Decimal
    more_kind: Money
    more_value: Decimal
    than_kind: Money
    than_value: Decimal
    result: Decimal

    @property
    def amount(self) -> Decimal:
        """The amount passed through, or 0."""
        return self.result

    @property
    def label(self) -> str | None:
        """The label of the figure this line is about."""
        return self.output.label


@dataclass(frozen=True)
class RatioTruncatedLine(TraceLine):
    """The `result` (a rate, 0 to 1) produced as `output` by `dividend` (worth `dividend_amount`)
    divided by `divisor` (worth `divisor_amount`), rounded once with `rounding`.

    `cap_at_one` is whether a dividend above the divisor gives 1; a zero divisor gives 0.
    """

    output: ArtifactKind[Rate]
    dividend: Money
    dividend_amount: Decimal
    divisor: Money
    divisor_amount: Decimal
    rounding: RoundingRule
    cap_at_one: bool
    result: Decimal

    @property
    def amount(self) -> Decimal:
        """The rounded ratio."""
        return self.result

    @property
    def label(self) -> str | None:
        """The label of the figure this line is about."""
        return self.output.label


@dataclass(frozen=True)
class PositivePartOfNegationLine(TraceLine):
    """The `result` produced as `output`: the negation of `amount_kind` (worth `amount_value`), not
    below zero.
    """

    output: Money
    amount_kind: Money
    amount_value: Decimal
    result: Decimal

    @property
    def amount(self) -> Decimal:
        """The negation, or 0 when the amount is not negative."""
        return self.result

    @property
    def label(self) -> str | None:
        """The label of the figure this line is about."""
        return self.output.label


@dataclass(frozen=True)
class LesserOfWhenPositiveLine(TraceLine):
    """The `result` produced as `output` by the least of `parts`, each a kind and its value, only
    when every part is above zero (`all_positive`), else 0.

    `bracket` is whether the least is shown negated ("in brackets").
    """

    output: Money
    parts: tuple[tuple[Money, Decimal], ...]
    all_positive: bool
    bracket: bool
    result: Decimal

    @property
    def amount(self) -> Decimal:
        """The least (negated when shown in brackets), or 0."""
        return self.result

    @property
    def label(self) -> str | None:
        """The label of the figure this line is about."""
        return self.output.label
