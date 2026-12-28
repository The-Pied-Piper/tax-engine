"""The federal Canada trace lines: facts in the vocabulary of Canada's own forms.

Amount by count, amount needing a figure, child not the eligible dependant, child under an age,
contribution tier, figure needed for an amount, given amount, maximum taken, months from the month
of birth, months under an age and tapered amount; each line's English text is in
`tax_engine.jurisdictions.ca.trace_english`. The generic lines are in `tax_engine.domain.trace`.
"""

from __future__ import annotations

# Each feature module's `__all__` is re-exported, so a class added to an existing module needs no
# edit here; a new feature module adds its name to each of the three lists below.
from tax_engine.jurisdictions.ca.trace import (
    amount_by_count,
    amount_needing_a_figure,
    child_not_eligible_dependant,
    child_under_age,
    contribution_tier,
    contribution_tier_rate,
    figure_needed_for_amount,
    given_amount,
    maximum_taken,
    months_from_birth_month,
    months_under_age,
    tapered_amount,
    tapered_amount_rate,
)
from tax_engine.jurisdictions.ca.trace.amount_by_count import *  # noqa: F403
from tax_engine.jurisdictions.ca.trace.amount_needing_a_figure import *  # noqa: F403
from tax_engine.jurisdictions.ca.trace.child_not_eligible_dependant import *  # noqa: F403
from tax_engine.jurisdictions.ca.trace.child_under_age import *  # noqa: F403
from tax_engine.jurisdictions.ca.trace.contribution_tier import *  # noqa: F403
from tax_engine.jurisdictions.ca.trace.contribution_tier_rate import *  # noqa: F403
from tax_engine.jurisdictions.ca.trace.figure_needed_for_amount import *  # noqa: F403
from tax_engine.jurisdictions.ca.trace.given_amount import *  # noqa: F403
from tax_engine.jurisdictions.ca.trace.maximum_taken import *  # noqa: F403
from tax_engine.jurisdictions.ca.trace.months_from_birth_month import *  # noqa: F403
from tax_engine.jurisdictions.ca.trace.months_under_age import *  # noqa: F403
from tax_engine.jurisdictions.ca.trace.tapered_amount import *  # noqa: F403
from tax_engine.jurisdictions.ca.trace.tapered_amount_rate import *  # noqa: F403

__all__ = (
    amount_by_count.__all__
    + amount_needing_a_figure.__all__
    + child_not_eligible_dependant.__all__
    + child_under_age.__all__
    + contribution_tier.__all__
    + contribution_tier_rate.__all__
    + figure_needed_for_amount.__all__
    + given_amount.__all__
    + maximum_taken.__all__
    + months_from_birth_month.__all__
    + months_under_age.__all__
    + tapered_amount.__all__
    + tapered_amount_rate.__all__
)
