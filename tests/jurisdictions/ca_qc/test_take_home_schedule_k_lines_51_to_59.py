"""Schedule K (2025) lines 51 to 59, the Yes boxes, as the real input and check parts wire them.

Form text (Revenu Quebec TP-1.D.K-V (2025-12), Schedule K, Part B, section 1): "Did any of the
following apply in 2025? If so, check YES for each applicable situation". Each answer is an
optional input, a count of 1 for yes and 0 for no; a request that gives none is read as 0 (owner
ruling 19 Nov 2026). `ca/yes_or_no_count` checks it and refuses a count above 1. Line 50 has its own
module (`test_take_home_schedule_k_line_50.py`); the shapes of the nine input declarations and
check steps are pinned in `test_schedule_k_part_b_situations_and_months.py`.

The real lines 51 to 59 input part and the nine check parts are composed under a test-local header
and form declaration over the Quebec package list of `support.py`.
"""

from __future__ import annotations

import pytest
import yaml

from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.errors import InputAboveBoundError
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tests.jurisdictions.ca_qc.conftest import QUEBEC_PARTS, TakeHomeService
from tests.jurisdictions.ca_qc.schedule_k_support import FORM_NAME, form_part
from tests.jurisdictions.ca_qc.support import quebec_kinds
from tests.jurisdictions.ca_qc.tp1_net_income_support import HEADER

LINES = range(51, 60)
INPUT_PART = "tp1_schedule_k_lines_51_to_59_input.yaml"


def _step(line: int) -> dict[str, object]:
    part = yaml.safe_load((QUEBEC_PARTS / f"tp1_schedule_k_line_{line}.yaml").read_text("utf-8"))
    (step,) = part["capabilities"]
    assert isinstance(step, dict)
    return step


def _checked(take_home_service: TakeHomeService, line: int, answer: int | None) -> int:
    step = _step(line)
    source, checked = step["consumes"]["count"], step["produces"]["output"]  # type: ignore[index]
    given = () if answer is None else (Artifact(quebec_kinds().kind(source), answer),)
    parts = (INPUT_PART, *(f"tp1_schedule_k_line_{n}.yaml" for n in LINES))
    exports = tuple(_step(n)["produces"]["output"] for n in LINES)  # type: ignore[index]
    worksheets = take_home_service(HEADER, form_part(exports), *parts).compute(
        TaxCalculationRequest(JurisdictionCode("CA-QC"), 2025, given)
    )
    (sheet,) = worksheets[FORM_NAME]
    value: int = sheet.get(quebec_kinds().kind(checked)).value
    return value


@pytest.mark.parametrize("line", LINES)
@pytest.mark.parametrize(
    ("answer", "checked"), [(None, 0), (0, 0), (1, 1), (2, None)], ids=["default", "no", "yes", "2"]
)
def test_each_line_reads_the_answer_as_0_or_1_and_refuses_above_1(
    take_home_service: TakeHomeService, line: int, answer: int | None, checked: int | None
) -> None:
    if checked is None:
        with pytest.raises(InputAboveBoundError):
            _checked(take_home_service, line, answer)
    else:
        assert _checked(take_home_service, line, answer) == checked
