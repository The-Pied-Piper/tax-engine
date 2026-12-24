"""English text for the trace lines of `tax_engine.domain.trace.arithmetic`: one renderer class
per line class, each registered with `@english_renderer`.
"""

from __future__ import annotations

from tax_engine.adapters.inbound.trace_english.figures import EnglishFigures
from tax_engine.adapters.inbound.trace_english.names import EnglishNames
from tax_engine.adapters.inbound.trace_english.registry import english_renderer
from tax_engine.domain.trace.arithmetic import (
    AmountIfCountLine,
    AmountLeftBlankLine,
    AmountOrDividedByRateLine,
    AmountWhenMoreLine,
    AtMostLine,
    CappedAmountLine,
    ClaimAtMostLine,
    CountAtLeastFigureLine,
    CountAtLeastLine,
    CountAtMostFigureLine,
    CountAtMostFigureWithOthersLine,
    CountAtMostLine,
    CountNotRefusedLine,
    CountWithoutRecordsLine,
    CreditAmountLine,
    DividedByRateLine,
    FractionAppliedLine,
    GreaterOfLine,
    LesserOfCountsLine,
    LesserOfLine,
    LesserOfRateLine,
    LesserOfWhenPositiveLine,
    LesserOfWithMaximumLine,
    MoreThanPerUnitLine,
    MultipleOverLine,
    MultipliedByRateLine,
    MultiplyCountsLine,
    PercentageAppliedLine,
    PerUnitAmountLine,
    PositivePartOfNegationLine,
    ProductLine,
    QuotientLine,
    RateAppliedLine,
    RateFigureLine,
    RatioAppliedLine,
    RatioTruncatedLine,
    RoundedTotalLine,
    SignChosenDifferenceLine,
    SubtractedCountsNotBelowZeroLine,
    SubtractedLine,
    SubtractedNotBelowZeroLine,
    SumLine,
    SumNotBelowZeroLine,
    ThresholdGateLine,
    TimesCountLine,
    YesOrNoCountLine,
)


@english_renderer
class RoundedTotalRenderer:
    """English text for RoundedTotalLine."""

    line_class = RoundedTotalLine

    def render(self, line: RoundedTotalLine, names: EnglishNames) -> str:
        """The English sentence for `line`."""
        return (
            f"Based on {names.figure(line.base, line.base_amount)} gives "
            f"{names.shown(line.label, line.amount)} ({EnglishFigures.rounding(line.rounding)})"
        )


_MOST_TERMS_WRITTEN_OUT = 8
"""A sum of more terms than this is worded as its first term plus the rest together."""


def _sum_terms(line: SumLine | SumNotBelowZeroLine, names: EnglishNames) -> str:
    """The terms of a sum in English, joined by "plus".

    Up to `_MOST_TERMS_WRITTEN_OUT` terms are each written out. A longer sum is too long to read as
    one sentence, so it is worded as its first term plus the others together: the line's own
    total of those others and the first and last of them, e.g. "line 1 (EX$70,000.00) plus lines 5
    to 64 (EX$1,234.56 in total)". Only the wording is shortened: the figures are the sum's own.
    """
    parts = line.parts
    if len(parts) <= _MOST_TERMS_WRITTEN_OUT:
        return " plus ".join(names.figure(kind, amount) for kind, amount in parts)
    first_kind, first_amount = parts[0]
    others = parts[1:]
    first_other, last_other = names.of(others[0][0]), names.of(others[-1][0])
    if first_other.startswith("line ") and last_other.startswith("line "):
        named = f"lines {first_other.removeprefix('line ')} to {last_other.removeprefix('line ')}"
    else:
        named = f"the other {len(others)} figures"
    return (
        f"{names.figure(first_kind, first_amount)} plus {named} "
        f"({names.shown(others[0][0].label, line.total_after_first)} in total)"
    )


@english_renderer
class SumRenderer:
    """English text for SumLine."""

    line_class = SumLine

    def render(self, line: SumLine, names: EnglishNames) -> str:
        """The English sentence for `line`."""
        terms = _sum_terms(line, names)
        if not line.parts:
            return f"Nothing to add, so {names.shown(line.label, line.total)}"
        return (
            f"{terms} gives {names.shown(line.label, line.total)} "
            f"({EnglishFigures.rounding(line.rounding)})"
        )


@english_renderer
class SumNotBelowZeroRenderer:
    """English text for SumNotBelowZeroLine."""

    line_class = SumNotBelowZeroLine

    def render(self, line: SumNotBelowZeroLine, names: EnglishNames) -> str:
        """The English sentence for `line`."""
        terms = _sum_terms(line, names)
        if not line.parts:
            return f"Nothing to add, not below 0, so {names.shown(line.label, line.total)}"
        return (
            f"{terms}, not below 0, gives {names.shown(line.label, line.total)} "
            f"({EnglishFigures.rounding(line.rounding)})"
        )


@english_renderer
class RateAppliedRenderer:
    """English text for RateAppliedLine."""

    line_class = RateAppliedLine

    def render(self, line: RateAppliedLine, names: EnglishNames) -> str:
        """The English sentence for `line`."""
        return (
            f"{EnglishFigures.percent(line.rate.value)}% of "
            f"{names.figure(line.base, line.base_amount)} gives "
            f"{names.shown(line.label, line.amount)} ({EnglishFigures.rounding(line.rounding)})"
        )


@english_renderer
class RateFigureRenderer:
    """English text for RateFigureLine."""

    line_class = RateFigureLine

    def render(self, line: RateFigureLine, names: EnglishNames) -> str:
        """The English sentence for `line`."""
        return f"The rate is {names.shown(line.label, line.rate.value)}"


@english_renderer
class LesserOfRateRenderer:
    """English text for LesserOfRateLine."""

    line_class = LesserOfRateLine

    def render(self, line: LesserOfRateLine, names: EnglishNames) -> str:
        """The English sentence for `line`."""
        shown = EnglishFigures.listing(
            [names.figure(kind, amount) for kind, amount, _ in line.parts]
        )
        return (
            f"A further dollar follows the least of {shown}, "
            f"which gives {names.shown(line.label, line.rate)}"
        )


@english_renderer
class DividedByRateRenderer:
    """English text for DividedByRateLine."""

    line_class = DividedByRateLine

    def render(self, line: DividedByRateLine, names: EnglishNames) -> str:
        """The English sentence for `line`."""
        return (
            f"{names.figure(line.dividend, line.dividend_amount)} divided by "
            f"{EnglishFigures.percent(line.rate.value)}% gives "
            f"{names.shown(line.label, line.result)} ({EnglishFigures.rounding(line.rounding)})"
        )


@english_renderer
class SignChosenDifferenceRenderer:
    """English text for SignChosenDifferenceLine."""

    line_class = SignChosenDifferenceLine

    def render(self, line: SignChosenDifferenceLine, names: EnglishNames) -> str:
        """The English sentence for `line`."""
        if line.sign_amount >= 0:
            return (
                f"{names.figure(line.difference, line.difference_amount)}, because "
                f"{names.figure(line.sign, line.sign_amount)} is not negative, "
                f"gives {names.shown(line.label, line.result)}"
            )
        return (
            f"{names.figure(line.sign, line.sign_amount)} is negative, so the lesser of "
            f"{names.figure(line.reference, line.reference_amount)} and the size of "
            f"{names.figure(line.difference, line.difference_amount)}, as a negative, "
            f"gives {names.shown(line.label, line.result)}"
        )


@english_renderer
class SubtractedRenderer:
    """English text for SubtractedLine."""

    line_class = SubtractedLine

    def render(self, line: SubtractedLine, names: EnglishNames) -> str:
        """The English sentence for `line`."""
        return (
            f"{names.figure(line.minuend, line.minuend_amount)} less "
            f"{names.figure(line.subtrahend, line.subtrahend_amount)} gives "
            f"{names.shown(line.label, line.result)} ({EnglishFigures.rounding(line.rounding)})"
        )


@english_renderer
class SubtractedNotBelowZeroRenderer:
    """English text for SubtractedNotBelowZeroLine."""

    line_class = SubtractedNotBelowZeroLine

    def render(self, line: SubtractedNotBelowZeroLine, names: EnglishNames) -> str:
        """The English sentence for `line`."""
        return (
            f"{names.figure(line.minuend, line.minuend_amount)} less "
            f"{names.figure(line.subtrahend, line.subtrahend_amount)}, not below 0, gives "
            f"{names.shown(line.label, line.result)} ({EnglishFigures.rounding(line.rounding)})"
        )


@english_renderer
class SubtractedCountsNotBelowZeroRenderer:
    """English text for SubtractedCountsNotBelowZeroLine."""

    line_class = SubtractedCountsNotBelowZeroLine

    def render(self, line: SubtractedCountsNotBelowZeroLine, names: EnglishNames) -> str:
        """The English sentence for `line`."""
        return (
            f"{names.figure(line.minuend, line.minuend_count)} less "
            f"{names.figure(line.subtrahend, line.subtrahend_count)}, not below 0, gives "
            f"{names.shown(line.label, line.result)}"
        )


@english_renderer
class CreditAmountRenderer:
    """English text for CreditAmountLine."""

    line_class = CreditAmountLine

    def render(self, line: CreditAmountLine, names: EnglishNames) -> str:
        """The English sentence for `line`."""
        return (
            f"Credit amount of {EnglishFigures.money(line.basis.amount)} "
            f"({EnglishFigures.rounding(line.rounding)})"
        )


@english_renderer
class CappedAmountRenderer:
    """English text for CappedAmountLine."""

    line_class = CappedAmountLine

    def render(self, line: CappedAmountLine, names: EnglishNames) -> str:
        """The English sentence for `line`."""
        return (
            f"Lesser of {names.figure(line.base, line.base_amount)} and "
            f"{names.parameter(line.cap)} gives "
            f"{names.shown(line.label, line.amount)} ({EnglishFigures.rounding(line.rounding)})"
        )


@english_renderer
class LesserOfRenderer:
    """English text for LesserOfLine."""

    line_class = LesserOfLine

    def render(self, line: LesserOfLine, names: EnglishNames) -> str:
        """The English sentence for `line`."""
        terms = EnglishFigures.listing([names.figure(kind, amount) for kind, amount in line.parts])
        word = "Lesser" if len(line.parts) == 2 else "Least"
        if len(line.parts) == 1:
            return f"{terms} gives {names.shown(line.label, line.result)}"
        return f"{word} of {terms} gives {names.shown(line.label, line.result)}"


@english_renderer
class LesserOfCountsRenderer:
    """English text for LesserOfCountsLine."""

    line_class = LesserOfCountsLine

    def render(self, line: LesserOfCountsLine, names: EnglishNames) -> str:
        """The English sentence for `line`."""
        terms = EnglishFigures.listing([names.figure(kind, count) for kind, count in line.parts])
        word = "Lesser" if len(line.parts) == 2 else "Least"
        if len(line.parts) == 1:
            return f"{terms} gives {names.shown(line.label, line.result)}"
        return f"{word} of {terms} gives {names.shown(line.label, line.result)}"


@english_renderer
class LesserOfWithMaximumRenderer:
    """English text for LesserOfWithMaximumLine."""

    line_class = LesserOfWithMaximumLine

    def render(self, line: LesserOfWithMaximumLine, names: EnglishNames) -> str:
        """The English sentence for `line`."""
        terms = EnglishFigures.listing(
            [
                *(names.figure(kind, amount) for kind, amount in line.parts),
                names.parameter(line.maximum),
            ]
        )
        word = "Lesser" if len(line.parts) == 1 else "Least"
        return (
            f"{word} of {terms} gives "
            f"{names.shown(line.label, line.result)} ({EnglishFigures.rounding(line.rounding)})"
        )


@english_renderer
class GreaterOfRenderer:
    """English text for GreaterOfLine."""

    line_class = GreaterOfLine

    def render(self, line: GreaterOfLine, names: EnglishNames) -> str:
        """The English sentence for `line`."""
        terms = EnglishFigures.listing([names.figure(kind, amount) for kind, amount in line.parts])
        word = "Greater" if len(line.parts) == 2 else "Greatest"
        if len(line.parts) == 1:
            return f"{terms} gives {names.shown(line.label, line.result)}"
        return f"{word} of {terms} gives {names.shown(line.label, line.result)}"


@english_renderer
class PerUnitAmountRenderer:
    """English text for PerUnitAmountLine."""

    line_class = PerUnitAmountLine

    def render(self, line: PerUnitAmountLine, names: EnglishNames) -> str:
        """The English sentence for `line`."""
        return (
            f"{EnglishFigures.money(line.per_unit.value)} for each of "
            f"{names.figure(line.count_kind, line.count)} gives "
            f"{names.shown(line.label, line.result)} ({EnglishFigures.rounding(line.rounding)})"
        )


@english_renderer
class MultipleOverRenderer:
    """English text for MultipleOverLine."""

    line_class = MultipleOverLine

    def render(self, line: MultipleOverLine, names: EnglishNames) -> str:
        """The English sentence for `line`."""
        return (
            f"{format(line.factor.value.normalize(), 'f')} × "
            f"{names.figure(line.base, line.base_amount)} less "
            f"{names.figure(line.less, line.less_amount)}, not below 0, gives "
            f"{names.shown(line.label, line.amount)} ({EnglishFigures.rounding(line.rounding)})"
        )


@english_renderer
class AtMostRenderer:
    """English text for AtMostLine."""

    line_class = AtMostLine

    def render(self, line: AtMostLine, names: EnglishNames) -> str:
        """The English sentence for `line`."""
        return (
            f"{names.figure(line.amount_kind, line.amount_value)}, at most "
            f"{names.figure(line.bound, line.bound_value)}"
        )


@english_renderer
class ClaimAtMostRenderer:
    """English text for ClaimAtMostLine."""

    line_class = ClaimAtMostLine

    def render(self, line: ClaimAtMostLine, names: EnglishNames) -> str:
        """The English sentence for `line`."""
        if line.maximum_value < 0:
            return (
                f"{names.figure(line.claim_kind, line.claim_value)}, allowed because "
                f"{names.figure(line.maximum_kind, line.maximum_value)} is negative"
            )
        return (
            f"{names.figure(line.claim_kind, line.claim_value)}, at most "
            f"{names.figure(line.maximum_kind, line.maximum_value)}"
        )


@english_renderer
class FractionAppliedRenderer:
    """English text for FractionAppliedLine."""

    line_class = FractionAppliedLine

    def render(self, line: FractionAppliedLine, names: EnglishNames) -> str:
        """The English sentence for `line`."""
        fraction = line.fraction
        share = (
            f"{fraction.numerator} times"
            if fraction.denominator == 1
            else f"{fraction.numerator}/{fraction.denominator} of"
        )
        return (
            f"{share} {names.figure(line.base, line.base_amount)} gives "
            f"{names.shown(line.label, line.amount)} ({EnglishFigures.rounding(line.rounding)})"
        )


@english_renderer
class PercentageAppliedRenderer:
    """English text for PercentageAppliedLine."""

    line_class = PercentageAppliedLine

    def render(self, line: PercentageAppliedLine, names: EnglishNames) -> str:
        """The English sentence for `line`."""
        return (
            f"{names.of(line.percentage_kind)} "
            f"({format(line.percentage_value.normalize(), 'f')}%) of "
            f"{names.figure(line.amount_kind, line.amount_value)} gives "
            f"{names.shown(line.label, line.result)} ({EnglishFigures.rounding(line.rounding)})"
        )


@english_renderer
class MultipliedByRateRenderer:
    """English text for MultipliedByRateLine."""

    line_class = MultipliedByRateLine

    def render(self, line: MultipliedByRateLine, names: EnglishNames) -> str:
        """The English sentence for `line`."""
        return (
            f"{names.of(line.rate_kind)} ({EnglishFigures.percent(line.rate_value)}%) of "
            f"{names.figure(line.base_kind, line.base_value)} gives "
            f"{names.shown(line.label, line.result)} ({EnglishFigures.rounding(line.rounding)})"
        )


@english_renderer
class RatioAppliedRenderer:
    """English text for RatioAppliedLine."""

    line_class = RatioAppliedLine

    def render(self, line: RatioAppliedLine, names: EnglishNames) -> str:
        """The English sentence for `line`."""
        return (
            f"{names.figure(line.amount_kind, line.amount_value)} × "
            f"{names.figure(line.numerator_kind, line.numerator_value)} / "
            f"{names.figure(line.denominator_kind, line.denominator_value)} gives "
            f"{names.shown(line.label, line.amount)} ({EnglishFigures.rounding(line.rounding)})"
        )


@english_renderer
class TimesCountRenderer:
    """English text for TimesCountLine."""

    line_class = TimesCountLine

    def render(self, line: TimesCountLine, names: EnglishNames) -> str:
        """The English sentence for `line`."""
        return (
            f"{names.figure(line.amount_kind, line.amount_value)} for each of "
            f"{names.figure(line.count_kind, line.count)} gives "
            f"{names.shown(line.label, line.result)} ({EnglishFigures.rounding(line.rounding)})"
        )


@english_renderer
class AmountIfCountRenderer:
    """English text for AmountIfCountLine."""

    line_class = AmountIfCountLine

    def render(self, line: AmountIfCountLine, names: EnglishNames) -> str:
        """The English sentence for `line`."""
        return (
            f"{names.figure(line.count_kind, line.count)} is not 0, so "
            f"{names.figure(line.amount_kind, line.amount_value)} gives "
            f"{names.shown(line.label, line.amount)}"
        )


@english_renderer
class AmountLeftBlankRenderer:
    """English text for AmountLeftBlankLine."""

    line_class = AmountLeftBlankLine

    def render(self, line: AmountLeftBlankLine, names: EnglishNames) -> str:
        """The English sentence for `line`."""
        return (
            f"{names.figure(line.count_kind, 0)} is 0, so "
            f"{names.figure(line.amount_kind, line.amount_value)} does not apply and the "
            f"result is left blank"
        )


@english_renderer
class QuotientRenderer:
    """English text for QuotientLine."""

    line_class = QuotientLine

    def render(self, line: QuotientLine, names: EnglishNames) -> str:
        """The English sentence for `line`."""
        dividend = names.figure(line.dividend, line.dividend_amount)
        divisor = names.figure(line.divisor, line.divisor_amount)
        result = names.shown(line.label, line.result)
        if line.divisor_amount == 0:
            return f"{dividend} divided by {divisor}, which is zero, gives {result}"
        return (
            f"{dividend} divided by {divisor} gives {result} "
            f"({EnglishFigures.rounding(line.rounding)})"
        )


@english_renderer
class ProductRenderer:
    """English text for ProductLine."""

    line_class = ProductLine

    def render(self, line: ProductLine, names: EnglishNames) -> str:
        """The English sentence for `line`."""
        multiplicand = names.figure(line.multiplicand, line.multiplicand_amount)
        multiplier = names.figure(line.multiplier, line.multiplier_amount)
        result = names.shown(line.label, line.result)
        return (
            f"{multiplicand} multiplied by {multiplier} gives {result} "
            f"({EnglishFigures.rounding(line.rounding)})"
        )


@english_renderer
class MultiplyCountsRenderer:
    """English text for MultiplyCountsLine."""

    line_class = MultiplyCountsLine

    def render(self, line: MultiplyCountsLine, names: EnglishNames) -> str:
        """The English sentence for `line`."""
        terms = EnglishFigures.listing([names.figure(kind, count) for kind, count in line.parts])
        return f"{terms} multiplied give {names.shown(line.label, line.result)}"


@english_renderer
class ThresholdGateRenderer:
    """English text for ThresholdGateLine."""

    line_class = ThresholdGateLine

    def render(self, line: ThresholdGateLine, names: EnglishNames) -> str:
        """The English sentence for `line`."""
        amount = names.figure(line.amount_kind, line.amount_value)
        gate = names.figure(line.gate_kind, line.gate_value)
        threshold = EnglishFigures.money(line.threshold.value)
        rounded = EnglishFigures.rounding(line.rounding)
        if line.gate_value >= line.threshold.value:
            return (
                f"{amount}, because {gate} is at least {threshold}, gives "
                f"{names.shown(line.label, line.result)} ({rounded})"
            )
        return (
            f"{names.shown(line.label, line.result)}, because {gate} is below {threshold}, "
            f"so {amount} does not apply"
        )


@english_renderer
class AmountOrDividedByRateRenderer:
    """English text for AmountOrDividedByRateLine."""

    line_class = AmountOrDividedByRateLine

    def render(self, line: AmountOrDividedByRateLine, names: EnglishNames) -> str:
        """The English sentence for `line`."""
        amount = names.figure(line.amount_kind, line.amount_value)
        rounded = EnglishFigures.rounding(line.rounding)
        limit = EnglishFigures.money(line.limit.threshold)
        if line.amount_value <= line.limit.threshold:
            return (
                f"{amount} is {limit} or less, so it stands as "
                f"{names.shown(line.label, line.result)} ({rounded})"
            )
        return (
            f"{amount} is over {limit}, so "
            f"{names.figure(line.dividend_kind, line.dividend_value)} divided by "
            f"{EnglishFigures.percent(line.limit.rate.value)}% gives "
            f"{names.shown(line.label, line.result)} ({rounded})"
        )


@english_renderer
class CountAtLeastRenderer:
    """English text for CountAtLeastLine."""

    line_class = CountAtLeastLine

    def render(self, line: CountAtLeastLine, names: EnglishNames) -> str:
        """The English sentence for `line`."""
        return (
            f"{names.figure(line.count_kind, line.count)}, at least "
            f"{names.figure(line.minimum_kind, line.minimum)}"
        )


@english_renderer
class MoreThanPerUnitRenderer:
    """English text for MoreThanPerUnitLine."""

    line_class = MoreThanPerUnitLine

    def render(self, line: MoreThanPerUnitLine, names: EnglishNames) -> str:
        """The English sentence for `line`."""
        if line.count == 0:
            return (
                f"{names.figure(line.total_kind, line.total)}, with no {names.of(line.count_kind)}"
            )
        return (
            f"{names.figure(line.total_kind, line.total)}, more than "
            f"{EnglishFigures.money(line.minimum_total)} "
            f"({EnglishFigures.money(line.per_unit.value)} for each of "
            f"{names.figure(line.count_kind, line.count)}, "
            f"{EnglishFigures.rounding(line.rounding)})"
        )


@english_renderer
class CountAtMostRenderer:
    """English text for CountAtMostLine."""

    line_class = CountAtMostLine

    def render(self, line: CountAtMostLine, names: EnglishNames) -> str:
        """The English sentence for `line`."""
        return (
            f"{names.figure(line.count_kind, line.count)}, at most "
            f"{names.figure(line.maximum_kind, line.maximum)}"
        )


@english_renderer
class CountAtMostFigureRenderer:
    """English text for CountAtMostFigureLine."""

    line_class = CountAtMostFigureLine

    def render(self, line: CountAtMostFigureLine, names: EnglishNames) -> str:
        """The English sentence for `line`."""
        return (
            f"{names.figure(line.count_kind, line.count)}, at most {names.parameter(line.maximum)}"
        )


@english_renderer
class CountAtMostFigureWithOthersRenderer:
    """English text for CountAtMostFigureWithOthersLine."""

    line_class = CountAtMostFigureWithOthersLine

    def render(self, line: CountAtMostFigureWithOthersLine, names: EnglishNames) -> str:
        """The English sentence for `line`."""
        shared = EnglishFigures.listing([names.figure(kind, count) for kind, count in line.others])
        return (
            f"{names.figure(line.count_kind, line.count)}, together with {shared}, "
            f"at most {names.parameter(line.maximum)}"
        )


@english_renderer
class CountAtLeastFigureRenderer:
    """English text for CountAtLeastFigureLine."""

    line_class = CountAtLeastFigureLine

    def render(self, line: CountAtLeastFigureLine, names: EnglishNames) -> str:
        """The English sentence for `line`."""
        return (
            f"{names.figure(line.count_kind, line.count)}, at least {names.parameter(line.minimum)}"
        )


@english_renderer
class YesOrNoCountRenderer:
    """English text for YesOrNoCountLine."""

    line_class = YesOrNoCountLine

    def render(self, line: YesOrNoCountLine, names: EnglishNames) -> str:
        """The English sentence for `line`."""
        return f"{names.figure(line.count_kind, line.count)}, a yes or no answer of 0 or 1"


@english_renderer
class CountWithoutRecordsRenderer:
    """English text for CountWithoutRecordsLine."""

    line_class = CountWithoutRecordsLine

    def render(self, line: CountWithoutRecordsLine, names: EnglishNames) -> str:
        """The English sentence for `line`."""
        head = f"{names.figure(line.count_kind, line.count)}, "
        if line.record_count == 0:
            return f"{head}with no {names.of(line.records_kind)} (0 records)"
        noun = "record" if line.record_count == 1 else "records"
        return f"{head}with {line.record_count} {noun} of {names.of(line.records_kind)}"


@english_renderer
class CountNotRefusedRenderer:
    """English text for CountNotRefusedLine."""

    line_class = CountNotRefusedLine

    def render(self, line: CountNotRefusedLine, names: EnglishNames) -> str:
        """The English sentence for `line`."""
        return f"{names.figure(line.count_kind, line.count)}, not refused by the listed conditions"


@english_renderer
class RatioTruncatedRenderer:
    """English text for RatioTruncatedLine."""

    line_class = RatioTruncatedLine

    def render(self, line: RatioTruncatedLine, names: EnglishNames) -> str:
        """The English sentence for `line`."""
        cap = ", capped at 1," if line.cap_at_one else ""
        return (
            f"{names.figure(line.dividend, line.dividend_amount)} divided by "
            f"{names.figure(line.divisor, line.divisor_amount)}{cap} gives "
            f"{names.shown(line.label, line.result)} ({EnglishFigures.rounding(line.rounding)})"
        )


@english_renderer
class PositivePartOfNegationRenderer:
    """English text for PositivePartOfNegationLine."""

    line_class = PositivePartOfNegationLine

    def render(self, line: PositivePartOfNegationLine, names: EnglishNames) -> str:
        """The English sentence for `line`."""
        return (
            f"Negation of {names.figure(line.amount_kind, line.amount_value)}, not below 0, "
            f"gives {names.shown(line.label, line.result)}"
        )


@english_renderer
class LesserOfWhenPositiveRenderer:
    """English text for LesserOfWhenPositiveLine."""

    line_class = LesserOfWhenPositiveLine

    def render(self, line: LesserOfWhenPositiveLine, names: EnglishNames) -> str:
        """The English sentence for `line`."""
        terms = EnglishFigures.listing([names.figure(kind, amount) for kind, amount in line.parts])
        word = "Lesser" if len(line.parts) == 2 else "Least"
        lesser = f"{word} of {terms}" if len(line.parts) > 1 else terms
        brackets = ", shown in brackets" if line.bracket else ""
        gate = "" if line.all_positive else ", not all positive"
        separator = "," if brackets or gate else ""
        return f"{lesser}{brackets}{gate}{separator} gives {names.shown(line.label, line.result)}"


@english_renderer
class AmountWhenMoreRenderer:
    """English text for AmountWhenMoreLine."""

    line_class = AmountWhenMoreLine

    def render(self, line: AmountWhenMoreLine, names: EnglishNames) -> str:
        """The English sentence for `line`."""
        more = names.figure(line.more_kind, line.more_value)
        than = names.figure(line.than_kind, line.than_value)
        if line.more_value > line.than_value:
            return (
                f"{names.figure(line.amount_kind, line.amount_value)}, because {more} is more "
                f"than {than}, gives {names.shown(line.label, line.result)}"
            )
        return f"{names.shown(line.label, line.result)}, because {more} is not more than {than}"
