"""NB428 (2025) line 86, from the salary alone, real parts.

Form text: Form NB428, CRA 5004-C (on the ticket, read 26 Nov 2026); the part file's comment
quotes it. Figures hand-computed from the printed form: net income is the salary less the
enhanced CPP deduction, plus the optional UCCB and RDSP income lines where given.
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
LINE_PART = NB_PARTS / "nb428_line_86.yaml"
FEDERAL_FORM_NAMES = (
    "schedule_9",
    "schedule_5",
    "schedule_8",
    "t2204",
    "t1_employment_income",
    "t1_taxable_income",
    "t1_lines_copied_by_provinces",
)
NB_PART_NAMES = (
    "nb428_line_1.yaml",
    "nb428_line_3.yaml",
    "nb428_line_4.yaml",
    "nb428_line_5.yaml",
    "nb428_line_6.yaml",
    "nb428_line_7.yaml",
    "nb428_line_8.yaml",
    "nb428_line_55_input.yaml",
    "nb428_line_56.yaml",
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
    "nb428_line_46_input.yaml",
    "nb428_line_47.yaml",
    "nb428_line_49.yaml",
    "nb428_line_50.yaml",
    "nb428_line_51.yaml",
    "nb428_line_52.yaml",
    "nb428_line_53.yaml",
    "nb428_line_58.yaml",
    "nb428_line_60_input.yaml",
    "nb428_line_61_input.yaml",
    "nb428_line_62.yaml",
    "nb428_line_63.yaml",
    "nb428_line_64_input.yaml",
    "nb428_line_65.yaml",
    "nb428_line_66_input.yaml",
    "nb428_line_67.yaml",
    "nb428_line_70.yaml",
    "nb428_line_71.yaml",
    "nb428_line_71_column_2_inputs.yaml",
    "nb428_line_72.yaml",
    "nb428_line_73.yaml",
    "nb428_line_73_column_2_inputs.yaml",
    "nb428_line_74.yaml",
    "nb428_line_75.yaml",
    "nb428_line_77.yaml",
    "nb428_line_78.yaml",
    "nb428_line_79.yaml",
    "nb428_line_80.yaml",
    "nb428_line_82.yaml",
    "nb428_line_83.yaml",
    "nb428_line_85.yaml",
    "nb428_line_86.yaml",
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
        - ca-nb/nb428_tax_line_67
        - ca-nb/nb428_net_income_line_70
        - ca-nb/nb428_uccb_repayment_line_21300
        - ca-nb/nb428_rdsp_income_repayment_line_23200
        - ca-nb/nb428_uccb_rdsp_repayments_line_71
        - ca-nb/nb428_family_income_line_72
        - ca-nb/nb428_uccb_income_line_11700
        - ca-nb/nb428_rdsp_income_line_12500
        - ca-nb/nb428_uccb_rdsp_income_line_73
        - ca-nb/nb428_adjusted_family_income_line_74
        - ca-nb/low_income_reduction_basic
        - ca-nb/nb428_low_income_reduction_line_80
        - ca-nb/low_income_reduction_base_amount
        - ca-nb/nb428_line_83
        - ca-nb/nb428_line_85
        - ca-nb/nb428_line_86_before_eligibility_test
        - ca-nb/low_income_reduction_single_income_limit
        - ca-nb/nb428_income_under_single_limit
        - ca-nb/nb428_line_86_eligibility_gate
        - ca-nb/nb428_line_86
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


def _values(tmp_path: Path, salary: str, given: dict[str, str]) -> dict[str, Decimal]:
    artifacts = [Artifact(EMPLOYMENT_INCOME, D(salary))]
    artifacts += [Artifact(_kind(name), D(value)) for name, value in given.items()]
    worksheets = _service(tmp_path).compute(
        TaxCalculationRequest(JurisdictionCode("CA-NB"), 2025, tuple(artifacts))
    )
    (sheet,) = worksheets["ca-nb/nb428_tax"]
    return {
        name: D(sheet.get(_kind(name)).value)
        for name in (
            "ca-nb/nb428_line_86_before_eligibility_test",
            "ca-nb/low_income_reduction_single_income_limit",
            "ca-nb/nb428_income_under_single_limit",
            "ca-nb/nb428_line_86_eligibility_gate",
            "ca-nb/nb428_line_86",
        )
    }


CASES: list[tuple[str, dict[str, str], dict[str, str]]] = [
    (
        "20000",
        {},
        {
            "ca-nb/nb428_line_86_before_eligibility_test": "802.00",
            "ca-nb/low_income_reduction_single_income_limit": "48653.00",
            "ca-nb/nb428_income_under_single_limit": "28818.00",
            "ca-nb/nb428_line_86_eligibility_gate": "1.00",
            "ca-nb/nb428_line_86": "802.00",
        },
    ),
    (
        "30000",
        {},
        {
            "ca-nb/nb428_line_86_before_eligibility_test": "567.55",
            "ca-nb/low_income_reduction_single_income_limit": "48653.00",
            "ca-nb/nb428_income_under_single_limit": "18918.00",
            "ca-nb/nb428_line_86_eligibility_gate": "1.00",
            "ca-nb/nb428_line_86": "567.55",
        },
    ),
    (
        "70000",
        {},
        {
            "ca-nb/nb428_line_86_before_eligibility_test": "0.00",
            "ca-nb/low_income_reduction_single_income_limit": "48653.00",
            "ca-nb/nb428_income_under_single_limit": "0.00",
            "ca-nb/nb428_line_86_eligibility_gate": "0.00",
            "ca-nb/nb428_line_86": "0.00",
        },
    ),
    (
        "20000",
        {"ca/uccb_income": "2085"},
        {
            "ca-nb/nb428_line_86_before_eligibility_test": "802.00",
            "ca-nb/low_income_reduction_single_income_limit": "48653.00",
            "ca-nb/nb428_income_under_single_limit": "26733.00",
            "ca-nb/nb428_line_86_eligibility_gate": "1.00",
            "ca-nb/nb428_line_86": "802.00",
        },
    ),
    (
        "40000",
        {"ca/uccb_income": "9017.99"},
        {
            "ca-nb/nb428_line_86_before_eligibility_test": "270.55",
            "ca-nb/low_income_reduction_single_income_limit": "48653.00",
            "ca-nb/nb428_income_under_single_limit": "0.01",
            "ca-nb/nb428_line_86_eligibility_gate": "1.00",
            "ca-nb/nb428_line_86": "270.55",
        },
    ),
    (
        "40000",
        {"ca/uccb_income": "9018"},
        {
            "ca-nb/nb428_line_86_before_eligibility_test": "270.55",
            "ca-nb/low_income_reduction_single_income_limit": "48653.00",
            "ca-nb/nb428_income_under_single_limit": "0.00",
            "ca-nb/nb428_line_86_eligibility_gate": "0.00",
            "ca-nb/nb428_line_86": "0.00",
        },
    ),
    (
        "40000",
        {"ca/uccb_income": "9018.33"},
        {
            "ca-nb/nb428_line_86_before_eligibility_test": "270.55",
            "ca-nb/low_income_reduction_single_income_limit": "48653.00",
            "ca-nb/nb428_income_under_single_limit": "0.00",
            "ca-nb/nb428_line_86_eligibility_gate": "0.00",
            "ca-nb/nb428_line_86": "0.00",
        },
    ),
    (
        "20000",
        {"ca/uccb_repayment": "100", "ca/rdsp_income_repayment": "50"},
        {
            "ca-nb/nb428_line_86_before_eligibility_test": "802.00",
            "ca-nb/low_income_reduction_single_income_limit": "48653.00",
            "ca-nb/nb428_income_under_single_limit": "28968.00",
            "ca-nb/nb428_line_86_eligibility_gate": "1.00",
            "ca-nb/nb428_line_86": "802.00",
        },
    ),
    (
        "20000",
        {"ca/uccb_income": "200", "ca/rdsp_income": "300"},
        {
            "ca-nb/nb428_line_86_before_eligibility_test": "802.00",
            "ca-nb/low_income_reduction_single_income_limit": "48653.00",
            "ca-nb/nb428_income_under_single_limit": "28318.00",
            "ca-nb/nb428_line_86_eligibility_gate": "1.00",
            "ca-nb/nb428_line_86": "802.00",
        },
    ),
]


@pytest.mark.parametrize(("salary", "given", "expected"), CASES)
def test_line_86_figures(
    tmp_path: Path, salary: str, given: dict[str, str], expected: dict[str, str]
) -> None:
    values = _values(tmp_path, salary, given)

    assert values == {name: D(value) for name, value in expected.items()}


def _part() -> dict[str, Any]:
    part = yaml.safe_load(LINE_PART.read_text(encoding="utf-8"))
    assert isinstance(part, dict)
    return part


@pytest.mark.parametrize(
    "identifier",
    (
        "ca-nb/nb428_line_86_before_eligibility_test",
        "ca-nb/low_income_reduction_single_income_limit",
        "ca-nb/nb428_income_under_single_limit",
        "ca-nb/nb428_line_86_eligibility_gate",
        "ca-nb/nb428_line_86",
    ),
)
def test_the_kind_is_a_registered_non_negative_amount_kind(identifier: str) -> None:
    kind = new_brunswick_kinds().kind(identifier)

    assert isinstance(kind, AmountKind)
    assert non_negative(kind)


def test_the_part_names_the_form_and_has_its_steps() -> None:
    part = _part()

    assert list(part) == ["form", "capabilities"]
    assert part["form"] == {"name": "ca-nb/nb428_tax"}
    assert part["capabilities"] == [
        {
            "name": "core/subtract_not_below_zero",
            "title": "Low-income tax reduction before the eligibility test",
            "unit": "ca/cad",
            "params": {"rounding": "ca-nb/cent_rounding"},
            "consumes": {
                "amount": "ca-nb/nb428_low_income_reduction_line_80",
                "less": "ca-nb/nb428_line_85",
            },
            "produces": {"output": "ca-nb/nb428_line_86_before_eligibility_test"},
        },
        {
            "name": "core/credit_amount",
            "title": "Single income limit for the low-income tax reduction",
            "unit": "ca/cad",
            "params": {"amount": "ca-nb/low_income_reduction_single_income_limit"},
            "produces": {"output": "ca-nb/low_income_reduction_single_income_limit"},
        },
        {
            "name": "core/subtract_not_below_zero",
            "title": "Single income limit less net income",
            "unit": "ca/cad",
            "params": {"rounding": "ca-nb/cent_rounding"},
            "consumes": {
                "amount": "ca-nb/low_income_reduction_single_income_limit",
                "less": "ca-nb/nb428_net_income_line_70",
            },
            "produces": {"output": "ca-nb/nb428_income_under_single_limit"},
        },
        {
            "name": "core/credit_amount",
            "title": "Family income limit for the low-income tax reduction",
            "unit": "ca/cad",
            "params": {"amount": "ca-nb/low_income_reduction_family_income_limit"},
            "produces": {"output": "ca-nb/low_income_reduction_family_income_limit"},
        },
        {
            "name": "core/subtract_not_below_zero",
            "title": "Family income limit less adjusted family income",
            "unit": "ca/cad",
            "params": {"rounding": "ca-nb/cent_rounding"},
            "consumes": {
                "amount": "ca-nb/low_income_reduction_family_income_limit",
                "less": "ca-nb/nb428_adjusted_family_income_line_75",
            },
            "produces": {"output": "ca-nb/nb428_income_under_family_limit"},
        },
        {
            "name": "ca/count_by_conditions",
            "title": "Amount claimed on line 78 or line 79, counted as 1 or 0",
            "params": {"conditions": "ca-nb/low_income_reduction_family_conditions"},
            "consumes": {
                "counts": [],
                "amounts": [
                    "ca-nb/nb428_low_income_reduction_spouse_line_78",
                    "ca-nb/nb428_low_income_reduction_dependant_line_79",
                ],
            },
            "blank": {"amounts": "0"},
            "produces": {"output": "ca-nb/nb428_low_income_reduction_family_conditions_count"},
        },
        {
            "name": "core/choose_by_count",
            "title": "Income under the limit that applies",
            "unit": "ca/cad",
            "consumes": {
                "count": "ca-nb/nb428_low_income_reduction_family_conditions_count",
                "when_none": "ca-nb/nb428_income_under_single_limit",
                "when_any": "ca-nb/nb428_income_under_family_limit",
            },
            "produces": {"output": "ca-nb/nb428_income_under_limit"},
        },
        {
            "name": "core/amount_by_band",
            "title": "Multiplier that is 0 when your income is not less than the income limit that "
            "applies",
            "unit": "ca/cad",
            "params": {"table": "ca-nb/low_income_reduction_eligibility_gate"},
            "consumes": {"base": "ca-nb/nb428_income_under_limit"},
            "produces": {"output": "ca-nb/nb428_line_86_eligibility_gate"},
        },
        {
            "name": "core/multiply",
            "title": "New Brunswick low-income tax reduction",
            "reference": "86",
            "unit": "ca/cad",
            "params": {"rounding": "ca-nb/cent_rounding"},
            "consumes": {
                "multiplicand": "ca-nb/nb428_line_86_before_eligibility_test",
                "multiplier": "ca-nb/nb428_line_86_eligibility_gate",
            },
            "produces": {"output": "ca-nb/nb428_line_86"},
        },
    ]


def test_a_net_income_loss_is_under_the_single_limit(tmp_path: Path) -> None:
    # A social benefits repayment of 30,000 against a salary of 20,000: line 70 is -10,165.00, shown
    # in brackets as the form prints it, so the limit less line 70 is 48,653.00 + 10,165.00.
    values = _values(tmp_path, "20000", {"ca/social_benefits_repayment": "30000.00"})

    assert values["ca-nb/nb428_income_under_single_limit"] == D("58818.00")
    assert values["ca-nb/nb428_line_86_eligibility_gate"] == D("1.00")
