"""MB428 (2025) lines 14 to 16, the amount for an eligible dependant, real parts.

Form text (Form MB428, CRA 5007-C, read 2026-12-10): "Line 14: Base amount 9,134.00", "Line 15: Your
eligible dependant's net income from line 23600 of their return" and "Line 16 and line 58160: Line
14 minus line 15 (if negative, enter "0") =". Line 14 is the `ca-mb/eligible_dependant_amount_base`
dataset claimed whole. Line 15 is the figure Schedule 5 line 30400 line 4 asks for, so it is a copy
of that export (core/record_total) and never asked again; it is signed and blank where no figure
is given.
Line 16 is line 14 less line 15 not below 0; the form prints no maximum. A blank line 15 is no
claim, so line 16 is blank.

The test composes the real Schedule 5 and T1 parts and the three real line parts, and types in the
salary and the dependant's net income. The header and the form declaration are made up here,
exporting the lines read, because the shared scaffold owns them.
"""

from __future__ import annotations

from decimal import Decimal
from pathlib import Path
from textwrap import dedent
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca_mb
import tax_engine.jurisdictions.ca_mb.catalog as mb_catalog
from tax_engine.adapters.outbound.yaml_jurisdictions import YamlJurisdictionSource
from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.application.services.tax_computation import TaxComputationService
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.domain.registry import Namespace
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tests.federal_forms import FEDERAL_FORMS, form_part_names
from tests.jurisdictions.ca_mb.support import (
    manitoba_capabilities,
    manitoba_kinds,
    manitoba_packages,
    manitoba_parameter_parsers,
    manitoba_units,
)

D = Decimal
MB_PARTS = Path(tax_engine.jurisdictions.ca_mb.__file__).parent / "manifests" / "2025"
LINE_PARTS = tuple(MB_PARTS / f"mb428_credits_line_{n}.yaml" for n in (14, 15, 16))
FORM_NAME = "ca-mb/mb428_credits"
DEPENDANT = "ca/eligible_dependant_net_income_line_4"
FEDERAL_PARTS = form_part_names(
    "schedule_5",
    "schedule_8",
    "t1_taxable_income",
    "t1_employment_income",
    "t1_lines_copied_by_provinces",
)

HEADER = dedent("""\
    jurisdiction: CA-MB
    version: 1
    valid_from_tax_year: 2025
    outputs: []
    capabilities: []
    """)
FORM = dedent("""\
    form:
      name: ca-mb/mb428_credits
      required: true
      exports:
        - ca-mb/eligible_dependant_amount_base
        - ca-mb/mb428_eligible_dependant_net_income_line_15
        - ca-mb/mb428_eligible_dependant_amount_line_16
    capabilities: []
    """)


def _service(tmp_path: Path) -> TaxComputationService:
    folder = tmp_path / "manifests" / "2025"
    folder.mkdir(parents=True)
    (folder / "00_header.yaml").write_text(HEADER, encoding="utf-8")
    (folder / "01_form.yaml").write_text(FORM, encoding="utf-8")
    parts = [next(FEDERAL_FORMS.rglob(name)) for name in FEDERAL_PARTS] + list(LINE_PARTS)
    for number, part in enumerate(parts, start=2):
        (folder / f"{number:02d}_{part.name}").write_text(
            part.read_text(encoding="utf-8"), encoding="utf-8"
        )
    roots = {**manitoba_packages().roots(), Namespace("ca-mb"): tmp_path}
    return TaxComputationService(
        YamlJurisdictionSource(roots, manitoba_kinds(), manitoba_units()),
        YamlParameterSource(
            manitoba_packages().roots(), manitoba_parameter_parsers(), manitoba_units()
        ),
        manitoba_capabilities(),
    )


def _lines(tmp_path: Path, dependant: str | None) -> tuple[Decimal | None, ...]:
    given: list[Artifact[Any]] = [Artifact(EMPLOYMENT_INCOME, D("70000"))]
    if dependant is not None:
        given.append(Artifact(manitoba_kinds().kind(DEPENDANT), D(dependant)))
    worksheets = _service(tmp_path).compute(
        TaxCalculationRequest(JurisdictionCode("CA-MB"), 2025, tuple(given))
    )
    (sheet,) = worksheets[FORM_NAME]
    found = []
    for kind in (
        mb_catalog.ELIGIBLE_DEPENDANT_AMOUNT_BASE,
        mb_catalog.MB428_ELIGIBLE_DEPENDANT_NET_INCOME_LINE_15,
        mb_catalog.MB428_ELIGIBLE_DEPENDANT_AMOUNT_LINE_16,
    ):
        artifact = sheet.get(kind)
        found.append(None if artifact.is_blank else artifact.value)
    return tuple(found)


@pytest.mark.parametrize(
    ("dependant", "line_16"),
    [
        ("0", "9134.00"),
        ("5000", "4134.00"),
        ("9133.99", "0.01"),
        ("9134", "0.00"),
        ("-500", "9134.00"),
    ],
)
def test_line_16_is_line_14_less_line_15_not_below_zero(
    tmp_path: Path, dependant: str, line_16: str
) -> None:
    assert _lines(tmp_path, dependant) == (D("9134.00"), D(dependant), D(line_16))


def test_lines_15_and_16_are_blank_when_no_dependant_net_income_is_given(tmp_path: Path) -> None:
    assert _lines(tmp_path, None) == (D("9134.00"), None, None)


def _step(name: str) -> dict[str, Any]:
    part = yaml.safe_load(
        (MB_PARTS / f"mb428_credits_line_{name}.yaml").read_text(encoding="utf-8")
    )
    assert isinstance(part, dict)
    assert part["form"] == {"name": FORM_NAME}
    *_, step = part["capabilities"]
    assert isinstance(step, dict)
    return step


def test_line_15_is_an_unnumbered_copy_of_schedule_5_line_4() -> None:
    step = _step("15")

    assert step["name"] == "core/record_total"
    assert "reference" not in step
    assert "title" not in step
    assert step["consumes"] == {"records": "ca/schedule_5.eligible_dependant_net_income_line_4"}


def test_lines_14_and_16_carry_their_printed_references() -> None:
    assert _step("14")["reference"] == "14"
    assert _step("16")["reference"] == "16"
    assert _step("16")["blank"] == {"less": "pass_on"}


def test_line_16_floors_the_net_income_before_subtracting_it() -> None:
    part = yaml.safe_load((MB_PARTS / "mb428_credits_line_16.yaml").read_text(encoding="utf-8"))
    floor, subtract = part["capabilities"]

    assert floor["name"] == "core/sum_not_below_zero"
    assert floor["consumes"] == {"parts": ["ca-mb/mb428_eligible_dependant_net_income_line_15"]}
    assert floor["blank"] == {"ca-mb/mb428_eligible_dependant_net_income_line_15": "pass_on"}
    assert floor["produces"] == {
        "output": "ca-mb/mb428_eligible_dependant_net_income_line_15_not_below_zero"
    }
    assert (
        subtract["consumes"]["less"]
        == "ca-mb/mb428_eligible_dependant_net_income_line_15_not_below_zero"
    )
