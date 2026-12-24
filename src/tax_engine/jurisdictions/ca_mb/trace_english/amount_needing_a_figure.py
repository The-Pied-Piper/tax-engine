"""English text for the trace lines of
`tax_engine.jurisdictions.ca_mb.trace.amount_needing_a_figure`: one renderer class per line class,
each registered with `@english_renderer`.
"""

from __future__ import annotations

from tax_engine.adapters.inbound.trace_english.figures import EnglishFigures
from tax_engine.adapters.inbound.trace_english.names import EnglishNames
from tax_engine.adapters.inbound.trace_english.registry import english_renderer
from tax_engine.jurisdictions.ca_mb.trace.amount_needing_a_figure import AmountNeedingAFigureLine


@english_renderer
class AmountNeedingAFigureRenderer:
    """English text for AmountNeedingAFigureLine."""

    line_class = AmountNeedingAFigureLine

    def render(self, line: AmountNeedingAFigureLine, names: EnglishNames) -> str:
        """The English sentence for `line`."""
        amount = names.figure(line.amount_kind, line.amount_value)
        result = EnglishFigures.money(line.amount_value)
        if line.given:
            given = EnglishFigures.listing([names.of(kind) for kind in line.given])
            return f"{amount} is claimed with {given} given, gives {result}"
        return f"{amount} claims nothing, so no figure is needed, gives {result}"
