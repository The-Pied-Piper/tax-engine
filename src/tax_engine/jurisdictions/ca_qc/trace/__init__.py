"""The Quebec trace lines: facts in the vocabulary of Quebec's own
forms.

Feature modules: divide_by_count, given_or_fallback. Each line's English text is
in `tax_engine.jurisdictions.ca_qc.trace_english`. The generic lines are in
`tax_engine.domain.trace`.
"""

from __future__ import annotations

# Each feature module's `__all__` is re-exported, so a class added to an existing module needs no
# edit here; a new feature module adds its name to each of the two lists below.
from tax_engine.jurisdictions.ca_qc.trace import divide_by_count, given_or_fallback
from tax_engine.jurisdictions.ca_qc.trace.divide_by_count import *  # noqa: F403
from tax_engine.jurisdictions.ca_qc.trace.given_or_fallback import *  # noqa: F403

__all__ = [*divide_by_count.__all__, *given_or_fallback.__all__]
