"""MB479 (2025) line 6, family income (line 5 of column 1 plus line 5 of column 2), from the salary
alone, real parts.

Form MB479 (CRA 5007-TC) prints no sentence for line 6 in the confirmed text: the form's section is
headed "Family income", lines 1 to 5 each have a "Column 1 You" and a "Column 2 Your spouse or
common-law partner" box, and line 6 is only referred to by later lines ("Amount from line 6 above"
and the eligibility bullet "Your family income (line 6) is less than $63,500"). So no line 6
wording is quoted here. Line 6 is one core/sum over line 5 of column 1 (the floored line 5 of the
salary) and line 5 of column 2 (the partner's, calculated from the partner answers; 0 without a
partner).

The test composes the T1 employment income form, the real Schedules 5, 6 and 8, the real T1
taxable income parts, the real lines 1 to 5 of both columns, the parts that count the partner
(lines 7 and 9 and what they read) and the line 6 part. The MB479 form declaration is made up here,
exporting only line 6.

The expected figures are computed here, not typed: net income is the salary less the enhanced CPP
deduction, 1% of the pensionable earnings between the $3,500 basic exemption and the $71,300 year's
maximum pensionable earnings, plus 4% of the earnings between $71,300 and $81,200, each rounded
half-up to the cent. They are hand-computed from the printed forms, not a CRA example.
"""

from __future__ import annotations

import ast
from collections.abc import Iterator
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path
from textwrap import dedent
from typing import Any

import pytest
import yaml

import tax_engine.jurisdictions.ca
import tax_engine.jurisdictions.ca_mb
import tax_engine.jurisdictions.ca_mb.catalog as mb_catalog
from tax_engine.adapters.outbound.yaml_jurisdictions import YamlJurisdictionSource
from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.application.services.tax_computation import TaxComputationService
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.errors import NegativeArtifactError
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.domain.kinds import AmountKind
from tax_engine.domain.registry import Namespace
from tax_engine.domain.worksheet import Worksheet
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME, UCCB_INCOME
from tax_engine.jurisdictions.ca.catalog.other_inputs import (
    SPOUSE_OR_COMMON_LAW_PARTNER_ON_DECEMBER_31,
)
from tax_engine.jurisdictions.ca.catalog.personal_amounts import SPOUSE_NET_INCOME_LINE_4
from tests.federal_forms import FEDERAL_FORMS, form_part_names, form_parts
from tests.jurisdictions.ca_mb.support import (
    manitoba_capabilities,
    manitoba_kinds,
    manitoba_packages,
    manitoba_parameter_parsers,
    manitoba_units,
)
from tests.kinds import non_negative

D = Decimal
CENT = D("0.01")
MB_PARTS = Path(tax_engine.jurisdictions.ca_mb.__file__).parent / "manifests" / "2025"
LINE_PART = MB_PARTS / "mb479_line_6.yaml"
FORM_NAME = "ca-mb/mb479"
COLUMN_1_LINE_5 = "ca-mb/mb479_family_income_column_1_line_5"
COLUMN_2_LINE_5 = "ca-mb/mb479_family_income_column_2_line_5"
KIND = "ca-mb/mb479_family_income_line_6"
T1_PARTS = form_part_names(
    "t1_taxable_income", "t1_employment_income", "t1_lines_copied_by_provinces"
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
      name: ca-mb/mb479
      required: true
      exports:
        - ca-mb/mb479_family_income_line_6
        - ca-mb/mb479_basic_credit_line_7
        - ca-mb/mb479_basic_credit_spouse_line_9
        - ca-mb/mb479_homeowners_affordability_credit_line_28
    capabilities: []
    """)

CASES = [
    ("10000", "9935.00"),
    ("200000", "198926.00"),
]


def squashed(text: str) -> str:
    return " ".join(text.split())


def docstring_of(identifier: str) -> str:
    """The string right after the declaration of the kind `identifier` in the Manitoba catalog."""
    path = Path(mb_catalog.__file__)
    body = ast.parse(path.read_text(encoding="utf-8")).body
    for statement, following in zip(body, body[1:], strict=False):
        if not (isinstance(statement, ast.Assign) and isinstance(statement.value, ast.Call)):
            continue
        constants = [each.value for each in statement.value.args if isinstance(each, ast.Constant)]
        if (
            identifier.rpartition("/")[2] in constants
            and isinstance(following, ast.Expr)
            and isinstance(following.value, ast.Constant)
        ):
            return str(following.value.value)
    raise AssertionError(f"no declaration of {identifier!r} followed by a docstring")


def _part_files() -> Iterator[Path]:
    yield from form_parts("schedule_8")
    yield from form_parts("schedule_5", "schedule_6")
    for name in T1_PARTS:
        yield next(FEDERAL_FORMS.rglob(name))
    yield MB_PARTS / "mb479_line_1.yaml"
    yield MB_PARTS / "mb479_line_2.yaml"
    yield MB_PARTS / "mb479_line_3.yaml"
    yield MB_PARTS / "mb479_line_4.yaml"
    yield MB_PARTS / "mb479_line_5.yaml"
    yield MB_PARTS / "mb479_line_1_column_2.yaml"
    yield MB_PARTS / "mb479_line_2_column_2.yaml"
    yield MB_PARTS / "mb479_line_3_column_2.yaml"
    yield MB_PARTS / "mb479_line_4_column_2.yaml"
    yield MB_PARTS / "mb479_line_5_column_2.yaml"
    yield MB_PARTS / "mb479_column_2_inputs.yaml"
    yield MB_PARTS / "mb479_column_2_completed.yaml"
    yield MB_PARTS / "mb479_lines_20_21_24_inputs.yaml"
    yield MB_PARTS / "mb479_line_22.yaml"
    yield MB_PARTS / "mb479_line_23.yaml"
    yield MB_PARTS / "mb479_line_24.yaml"
    yield MB_PARTS / "mb479_line_25.yaml"
    yield MB_PARTS / "mb479_line_26.yaml"
    yield MB_PARTS / "mb479_line_28.yaml"
    yield MB_PARTS / "mb479_line_7_inputs.yaml"
    yield MB_PARTS / "mb479_line_7.yaml"
    yield MB_PARTS / "mb479_line_9_inputs.yaml"
    yield MB_PARTS / "mb479_line_9.yaml"
    yield LINE_PART


def _service(tmp_path: Path) -> TaxComputationService:
    folder = tmp_path / "manifests" / "2025"
    folder.mkdir(parents=True)
    (folder / "00_header.yaml").write_text(HEADER, encoding="utf-8")
    (folder / "01_form.yaml").write_text(FORM, encoding="utf-8")
    for number, part in enumerate(dict.fromkeys(_part_files()), start=2):
        (folder / f"{number:02d}_{part.name}").write_text(
            part.read_text(encoding="utf-8"),
            encoding="utf-8",
        )
    roots = {**manitoba_packages().roots(), Namespace("ca-mb"): tmp_path}
    return TaxComputationService(
        YamlJurisdictionSource(roots, manitoba_kinds(), manitoba_units()),
        YamlParameterSource(
            manitoba_packages().roots(), manitoba_parameter_parsers(), manitoba_units()
        ),
        manitoba_capabilities(),
    )


def _sheet(tmp_path: Path, *artifacts: Artifact[Any]) -> Worksheet:
    worksheets = _service(tmp_path).compute(
        TaxCalculationRequest(JurisdictionCode("CA-MB"), 2025, tuple(artifacts))
    )
    (sheet,) = worksheets[FORM_NAME]
    return sheet


def _partner(net_income: str) -> tuple[Artifact[Any], ...]:
    return (
        Artifact(SPOUSE_OR_COMMON_LAW_PARTNER_ON_DECEMBER_31, 1),
        Artifact(SPOUSE_NET_INCOME_LINE_4, D(net_income)),
    )


def _cent(amount: Decimal) -> Decimal:
    return amount.quantize(CENT, rounding=ROUND_HALF_UP)


def _net_income(salary: Decimal) -> Decimal:
    """The salary less the enhanced CPP deduction (2025): 1% of the earnings from $3,500 to
    $71,300, plus 4% of the earnings from $71,300 to $81,200."""
    enhanced = _cent(max(min(salary, D("71300")) - D("3500"), D(0)) * D("0.01"))
    second = _cent(max(min(salary, D("81200")) - D("71300"), D(0)) * D("0.04"))
    return salary - enhanced - second


@pytest.mark.parametrize(("salary", "expected"), CASES)
def test_line_6_is_line_5_column_1_without_a_partner(
    tmp_path: Path, salary: str, expected: str
) -> None:
    sheet = _sheet(tmp_path, Artifact(EMPLOYMENT_INCOME, D(salary)))

    assert _net_income(D(salary)) == D(expected)
    assert sheet.get(manitoba_kinds().kind(KIND)).value == _net_income(D(salary))
    assert sheet.get(manitoba_kinds().kind(KIND)).value == D(expected)


def test_line_6_adds_column_2_to_the_floored_column_1(tmp_path: Path) -> None:
    # Line 4 exceeds line 3, so line 5 of column 1 is floored at 0.00. Line 6 adds column 2 to that
    # floored line 5, not to line 3: 0.00 + 500.00, where line 3 (-10,065.00 after a social benefits
    # repayment of 30,000 on the 10,000 salary and 10,000 UCCB) would have given -9,565.00.
    kinds = manitoba_kinds()
    sheet = _sheet(
        tmp_path,
        Artifact(EMPLOYMENT_INCOME, D("10000")),
        Artifact(UCCB_INCOME, D("10000")),
        Artifact(kinds.kind("ca/social_benefits_repayment"), D("30000")),
        *_partner("500"),
    )

    assert sheet.get(manitoba_kinds().kind(KIND)).value == D("500.00")


def _part() -> dict[str, Any]:
    part = yaml.safe_load(LINE_PART.read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    return part


def test_the_part_names_the_form_and_has_one_untitled_sum_step() -> None:
    part = _part()

    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": FORM_NAME}
    (step,) = part["capabilities"]
    assert list(step) == ["name", "reference", "unit", "params", "consumes", "produces"]
    assert "title" not in step
    assert step == {
        "name": "core/sum",
        "reference": "6",
        "unit": "ca/cad",
        "params": {"rounding": "ca-mb/cent_rounding"},
        "consumes": {"parts": [COLUMN_1_LINE_5, COLUMN_2_LINE_5]},
        "produces": {"output": KIND},
    }


def test_line_6_is_a_registered_non_negative_amount_kind() -> None:
    kinds = manitoba_kinds()

    assert KIND in kinds.identifiers()
    kind = kinds.kind(KIND)
    assert isinstance(kind, AmountKind)
    assert kind.value_type is Decimal
    assert non_negative(kind)
    assert kind is mb_catalog.MB479_FAMILY_INCOME_LINE_6
    with pytest.raises(NegativeArtifactError):
        Artifact(kind, D("-0.01"))


def test_the_docstring_names_the_form_line_and_both_columns_and_quotes_no_line_6_wording() -> None:
    doc = squashed(docstring_of(KIND))

    assert "MB479" in doc
    assert "line 6" in doc
    assert "column 1" in doc
    assert "column 2" in doc
    assert "Add the amounts" not in doc
