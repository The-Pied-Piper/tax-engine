"""NB428 (2025) line 38, real parts.

Form text (Form NB428, CRA 5004-C, on the ticket, read 26 Nov 2026):
"Line 38: Add lines 33 to 37.". The step is a core/sum over line 33, line 34 (student loan
interest), line 35 (tuition and education amounts, Schedule NB(S11), 0 here), line 36 (tuition
transferred from a child or grandchild, a blank read as 0) and line 37 (the amounts transferred
from a spouse, 0 here).
Figures hand-computed: line 26, plus the amounts typed in.
"""

from __future__ import annotations

from collections.abc import Iterator
from decimal import Decimal
from pathlib import Path
from textwrap import dedent
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca
import tax_engine.jurisdictions.ca_nb
from tax_engine.adapters.outbound.yaml_jurisdictions import YamlJurisdictionSource
from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.application.services.tax_computation import TaxComputationService
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.domain.kinds import AmountKind
from tax_engine.domain.registry import Namespace
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tests.federal_forms import form_parts
from tests.jurisdictions.ca_nb.support import (
    NB428_S2_FORM,
    NB_S11_FORM,
    TRANSFERRED_LINE_12,
    nb428_first_part_form,
    new_brunswick_capabilities,
    new_brunswick_kinds,
    new_brunswick_packages,
    new_brunswick_parameter_parsers,
    new_brunswick_units,
)
from tests.kinds import non_negative

D = Decimal
NB_PARTS = Path(tax_engine.jurisdictions.ca_nb.__file__).parent / "manifests" / "2025"
LINE_PART = NB_PARTS / "nb428_line_38.yaml"
IDENTIFIER = "ca-nb/nb428_credits_subtotal_line_38"
FEDERAL_FORM_NAMES = (
    "schedule_5",
    "schedule_8",
    "t2204",
    "t1_employment_income",
    "t1_taxable_income",
    "t1_lines_copied_by_provinces",
)
NB_PART_NAMES = (
    "nb428_line_9.yaml",
    "nb428_line_10_worksheet_lines_1_to_3.yaml",
    "nb428_line_10_worksheet_lines_4_to_7.yaml",
    "nb428_line_10.yaml",
    "nb428_line_11.yaml",
    "nb428_line_12.yaml",
    "nb428_line_13.yaml",
    "nb428_line_14.yaml",
    "nb428_line_15.yaml",
    "nb428_line_16.yaml",
    "nb428_line_18.yaml",
    "nb428_line_19.yaml",
    "nb428_line_21.yaml",
    "nb428_line_25.yaml",
    "nb428_line_26.yaml",
    "nb428_line_30.yaml",
    "nb428_line_33.yaml",
    "nb428_line_34.yaml",
    "nb428_line_35.yaml",
    "nb428_line_36_input.yaml",
    "nb428_line_37.yaml",
    "nb428_line_38.yaml",
)

HEADER = dedent("""\
    jurisdiction: CA-NB
    version: 1
    valid_from_tax_year: 2025
    outputs: []
    capabilities: []
    """)
FORM = dedent("""\
    form:
      name: ca-nb/nb428_tax
      required: true
      exports:
        - ca-nb/nb428_credits_subtotal_line_38
    capabilities: []
    """)


def _part_files() -> Iterator[Path]:
    for form in FEDERAL_FORM_NAMES:
        yield from form_parts(form)
    for name in NB_PART_NAMES:
        yield NB_PARTS / name


def _service(tmp_path: Path) -> TaxComputationService:
    """The engine over a temporary New Brunswick manifest of a test header, a form declaration
    and the real part files, every other namespace being the package list's own. The header and
    the form declaration are made up here, because the shared scaffold owns them."""
    folder = tmp_path / "manifests" / "2025"
    folder.mkdir(parents=True)
    (folder / "00_header.yaml").write_text(HEADER, encoding="utf-8")
    (folder / "01_form.yaml").write_text(FORM, encoding="utf-8")
    (folder / "01_first_part_form.yaml").write_text(
        nb428_first_part_form(NB_PART_NAMES), encoding="utf-8"
    )
    (folder / "01_s2_form.yaml").write_text(NB428_S2_FORM, encoding="utf-8")
    (folder / "01_s11_form.yaml").write_text(NB_S11_FORM, encoding="utf-8")
    for number, found in enumerate(dict.fromkeys(_part_files()), start=2):
        text = found.read_text(encoding="utf-8")
        (folder / f"{number:02d}_{found.name}").write_text(text, encoding="utf-8")
    roots = {**new_brunswick_packages().roots(), Namespace("ca-nb"): tmp_path}
    return TaxComputationService(
        YamlJurisdictionSource(roots, new_brunswick_kinds(), new_brunswick_units()),
        YamlParameterSource(
            new_brunswick_packages().roots(),
            new_brunswick_parameter_parsers(),
            new_brunswick_units(),
        ),
        new_brunswick_capabilities(),
    )


def _kind(identifier: str) -> AmountKind:
    kind = new_brunswick_kinds().kind(identifier)
    assert isinstance(kind, AmountKind)
    return kind


def _value(tmp_path: Path, salary: str, given: dict[str, str] | None = None) -> Decimal:
    artifacts = [Artifact(EMPLOYMENT_INCOME, D(salary))]
    artifacts += [Artifact(_kind(name), D(value)) for name, value in (given or {}).items()]
    worksheets = _service(tmp_path).compute(
        TaxCalculationRequest(JurisdictionCode("CA-NB"), 2025, tuple(artifacts))
    )
    (sheet,) = worksheets["ca-nb/nb428_tax"]
    return D(sheet.get(_kind(IDENTIFIER)).value)


CASES = [("20000", "14540.75"), ("30000", "15199.75"), ("70000", "17765.23")]


@pytest.mark.parametrize(("salary", "expected"), CASES)
def test_line_38_at_the_salary(tmp_path: Path, salary: str, expected: str) -> None:
    assert _value(tmp_path, salary) == D(expected)


def test_line_38_adds_the_amounts_transferred_from_a_spouse(tmp_path: Path) -> None:
    given = {TRANSFERRED_LINE_12: "1234.50"}

    assert _value(tmp_path, "70000", given) == D("18999.73")


def test_line_38_adds_the_student_loan_interest_and_the_tuition_from_a_child(
    tmp_path: Path,
) -> None:
    given = {
        "ca/student_loan_interest": "1000",
        "ca-nb/nb428_tuition_amounts_transferred_from_child_or_grandchild_line_36": "250.25",
        TRANSFERRED_LINE_12: "1234.50",
    }

    assert _value(tmp_path, "70000", given) == D("20249.98")


def _part() -> dict[str, Any]:
    part = yaml.safe_load(LINE_PART.read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    return part


def test_the_kind_is_a_registered_non_negative_amount_kind() -> None:
    kind = new_brunswick_kinds().kind(IDENTIFIER)

    assert isinstance(kind, AmountKind)
    assert non_negative(kind)


def test_the_part_names_the_form_and_has_the_one_step() -> None:
    part = _part()

    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": "ca-nb/nb428_tax"}
    copy, step = part["capabilities"]
    assert copy == {
        "name": "core/record_total",
        "title": "Credits subtotal from line 33",
        "unit": "ca/cad",
        "consumes": {"records": "ca-nb/nb428.nb428_credits_subtotal_line_33"},
        "produces": {"output": "ca-nb/nb428_credits_from_line_33_line_38"},
    }
    assert step == {
        "name": "core/sum",
        "reference": "38",
        "unit": "ca/cad",
        "params": {"rounding": "ca-nb/cent_rounding"},
        "consumes": {
            "parts": [
                "ca-nb/nb428_credits_from_line_33_line_38",
                "ca-nb/nb428_student_loan_interest_line_34",
                "ca-nb/nb428_tuition_and_education_amounts_line_35",
                "ca-nb/nb428_tuition_amounts_transferred_from_child_or_grandchild_line_36",
                "ca-nb/nb428_amounts_transferred_from_spouse_line_37",
            ]
        },
        "blank": {"ca-nb/nb428_tuition_amounts_transferred_from_child_or_grandchild_line_36": "0"},
        "produces": {"output": IDENTIFIER},
    }
