"""MB479 (2025) line 19, personal tax credit, from the salary alone, real parts.

Form text (Form MB479, CRA 5007-TC): "Line 19: Line 17 minus line 18 (if negative, enter "0") Enter
this amount on line 54. Personal tax credit =". The printed label "Personal tax credit" is the step
title, as "Total credits" is line 17's. Line 19 is one core/subtract_not_below_zero step over
line 17 (total credits) less line 18 (the reduction), rounded to the cent, floored at 0. Both
inputs are always produced, so the step needs no blank rows.

The test composes the T1 employment income form, the real Schedule 8 parts, the real T1 taxable
income parts, the real line 1, line 2 input, line 3, line 4 input, line 5, the column 2 parts,
line 6, line 7, line 17 inputs, line 17 and line 18 parts and the new line 19 part, and types in
only the salary (and, in some tests, the partner's net income). A salary-only filer leaves every
optional credit blank, so line 17 is the 195.00 basic credit. The MB479 form declaration is made up
here, exporting only line 19.

The expected figures are computed here, not typed: line 6 is the salary less the enhanced CPP
deduction (plus the partner's net income when given), line 18 is 1% of it half-up to the cent, and
line 19 is max(0, 195.00 - line 18), or 390.00 - line 18 with a partner. They are hand-computed
from the printed forms, not a CRA example.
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
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.domain.kinds import AmountKind
from tax_engine.domain.registry import Namespace
from tax_engine.domain.worksheet import Worksheet
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tax_engine.jurisdictions.ca.catalog.other_inputs import (
    SPOUSE_OR_COMMON_LAW_PARTNER_ON_DECEMBER_31,
)
from tax_engine.jurisdictions.ca.catalog.personal_amounts import SPOUSE_NET_INCOME_LINE_4
from tests.federal_forms import FEDERAL_FORMS, form_part_names, form_parts
from tests.jurisdictions.ca_mb.support import (
    MB428_LINE_16_STUB,
    manitoba_capabilities,
    manitoba_kinds,
    manitoba_packages,
    manitoba_parameter_parsers,
    manitoba_units,
)
from tests.kinds import non_negative

D = Decimal
CENT = D("0.01")
ZERO = D(0)
MB_PARTS = Path(tax_engine.jurisdictions.ca_mb.__file__).parent / "manifests" / "2025"
LINE_PART = MB_PARTS / "mb479_line_19.yaml"
FORM_NAME = "ca-mb/mb479"
KIND = "ca-mb/mb479_personal_tax_credit_line_19"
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
        - ca-mb/mb479_personal_tax_credit_line_19
        - ca-mb/mb479_homeowners_affordability_credit_line_28
    capabilities: []
    """)

BASIC_CREDIT = D("195.00")
# salary, line 6 (as the line 6 test pins), line 19
CASES = [
    ("10000", "9935.00", "95.65"),
    ("20000", "19835.00", "0.00"),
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
    yield MB_PARTS / "mb479_line_6.yaml"
    # Line 7 reads line 26 and the aged-16 flag, so the lines 20 to 28 parts it needs come too.
    yield MB_PARTS / "mb479_lines_20_21_24_inputs.yaml"
    yield MB_PARTS / "mb479_line_22.yaml"
    yield MB_PARTS / "mb479_line_23.yaml"
    yield MB_PARTS / "mb479_line_24.yaml"
    yield MB_PARTS / "mb479_line_25.yaml"
    yield MB_PARTS / "mb479_line_26.yaml"
    yield MB_PARTS / "mb479_line_28.yaml"
    yield MB_PARTS / "mb479_line_7_inputs.yaml"
    yield MB_PARTS / "mb479_line_7.yaml"
    yield MB_PARTS / "mb479_line_8.yaml"
    yield MB_PARTS / "mb479_line_13_dependants_inputs.yaml"
    yield MB_PARTS / "mb479_line_14_dependants_inputs.yaml"
    yield MB_PARTS / "mb479_line_15_dependants_inputs.yaml"
    yield MB_PARTS / "mb479_line_16_dependants_inputs.yaml"
    yield MB_PARTS / "mb479_line_13.yaml"
    yield MB428_LINE_16_STUB
    yield MB_PARTS / "mb479_line_9_inputs.yaml"
    yield MB_PARTS / "mb479_line_9.yaml"
    yield MB_PARTS / "mb479_line_12_inputs.yaml"
    yield MB_PARTS / "mb479_line_10.yaml"
    yield MB_PARTS / "mb479_line_11.yaml"
    yield MB_PARTS / "mb479_line_12.yaml"
    for n in ("14", "15", "16"):
        for suffix in ("_inputs", "_amount", ""):
            yield MB_PARTS / f"mb479_line_{n}{suffix}.yaml"
    yield MB_PARTS / "mb479_lines_15_and_16_higher_net_income.yaml"
    yield MB_PARTS / "mb479_line_17.yaml"
    yield MB_PARTS / "mb479_line_18.yaml"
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


def _line_19(tmp_path: Path, *artifacts: Artifact[Any]) -> Decimal:
    return D(_sheet(tmp_path, *artifacts).get(manitoba_kinds().kind(KIND)).value)


def _expected(salary: Decimal, partner: Decimal | None = None) -> Decimal:
    # A partner adds line 9's 195.00 to line 17.
    line_17 = BASIC_CREDIT if partner is None else BASIC_CREDIT * 2
    line_18 = _cent((_net_income(salary) + (partner or ZERO)) * D("0.01"))
    return _cent(max(line_17 - line_18, D(0)))


@pytest.mark.parametrize(("salary", "line_6", "expected"), CASES)
def test_line_19_is_line_17_minus_line_18_floored_at_zero(
    tmp_path: Path, salary: str, line_6: str, expected: str
) -> None:
    assert _net_income(D(salary)) == D(line_6)
    assert _expected(D(salary)) == D(expected)
    assert _line_19(tmp_path, Artifact(EMPLOYMENT_INCOME, D(salary))) == D(expected)


def test_line_19_is_floored_at_zero_when_the_partner_income_drives_line_18_above_line_17(
    tmp_path: Path,
) -> None:
    # Line 6 is 2,069,335, so line 18 is 20,693.35, far above the 195.00 of line 17.
    line_19 = _line_19(
        tmp_path,
        Artifact(EMPLOYMENT_INCOME, D("70000")),
        *_partner("2000000"),
    )

    assert _expected(D("70000"), D("2000000")) == D(0)
    assert line_19 == D("0.00")
    assert line_19 >= 0


def test_line_19_is_zero_when_line_18_equals_line_17(tmp_path: Path) -> None:
    # Line 6 is 39,000.00, so line 18 is exactly the 390.00 of line 17.
    line_19 = _line_19(
        tmp_path,
        Artifact(EMPLOYMENT_INCOME, D("10000")),
        *_partner("29065"),
    )

    assert line_19 == D("0.00")


def test_line_19_takes_line_6_with_the_partner_net_income(tmp_path: Path) -> None:
    # Line 6 is 9,935 + 500 = 10,435, line 18 is 104.35, line 17 is 390.00.
    line_19 = _line_19(
        tmp_path,
        Artifact(EMPLOYMENT_INCOME, D("10000")),
        *_partner("500"),
    )

    assert line_19 == _expected(D("10000"), D("500"))
    assert line_19 == D("285.65")


@pytest.mark.parametrize("salary", ["10000", "20000"])
def test_line_19_is_produced_non_negative(tmp_path: Path, salary: str) -> None:
    assert _line_19(tmp_path, Artifact(EMPLOYMENT_INCOME, D(salary))) >= 0


def _part() -> dict[str, Any]:
    part = yaml.safe_load(LINE_PART.read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    return part


def test_the_part_is_one_titled_subtract_not_below_zero_step_over_lines_17_and_18() -> None:
    part = _part()

    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": FORM_NAME}
    (step,) = part["capabilities"]
    assert list(step) == ["name", "title", "reference", "unit", "params", "consumes", "produces"]
    assert "blank" not in step
    assert step == {
        "name": "core/subtract_not_below_zero",
        "title": "Personal tax credit",
        "reference": "19",
        "unit": "ca/cad",
        "params": {"rounding": "ca-mb/cent_rounding"},
        "consumes": {
            "amount": "ca-mb/mb479_total_credits_line_17",
            "less": "ca-mb/mb479_reduction_line_18",
        },
        "produces": {"output": KIND},
    }


def test_the_kind_is_a_registered_non_negative_decimal_amount() -> None:
    kinds = manitoba_kinds()

    assert KIND in kinds.identifiers()
    kind = kinds.kind(KIND)
    assert kind is mb_catalog.MB479_PERSONAL_TAX_CREDIT_LINE_19
    assert isinstance(kind, AmountKind)
    assert kind.value_type is Decimal
    assert non_negative(kind)


def test_the_docstring_names_the_form_and_the_lines_and_quotes_the_form_text() -> None:
    doc = squashed(docstring_of(KIND))

    assert "MB479" in doc
    assert "line 19" in doc
    assert "line 17" in doc
    assert "line 18" in doc
    assert 'Line 17 minus line 18 (if negative, enter "0")' in doc
