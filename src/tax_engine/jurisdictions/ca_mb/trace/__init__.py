"""The Manitoba trace lines: facts in the vocabulary of Manitoba's own forms.

Amount needing a figure, figure needed for an amount and a count less those taken off it; each
line's English text is in `tax_engine.jurisdictions.ca_mb.trace_english`. The generic lines are in
`tax_engine.domain.trace`.
"""

from __future__ import annotations

# Each feature module's `__all__` is re-exported, so a class added to an existing module needs no
# edit here; a new feature module adds its name to each of the three lists below.
from tax_engine.jurisdictions.ca_mb.trace import (
    amount_needing_a_figure,
    figure_needed_for_amount,
    subtract_counts,
)
from tax_engine.jurisdictions.ca_mb.trace.amount_needing_a_figure import *  # noqa: F403
from tax_engine.jurisdictions.ca_mb.trace.figure_needed_for_amount import *  # noqa: F403
from tax_engine.jurisdictions.ca_mb.trace.subtract_counts import *  # noqa: F403

__all__ = [
    *amount_needing_a_figure.__all__,
    *figure_needed_for_amount.__all__,
    *subtract_counts.__all__,
]
