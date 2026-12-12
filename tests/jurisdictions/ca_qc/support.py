"""The Quebec package list and the registries built over it.

Quebec is listed in `tax_engine.registrations.JURISDICTIONS`; the line tests of this package build
their own package list (core, federal, Quebec) here and take their kinds and capabilities from it,
and the end-to-end tests run the registered engine. Each registry is built once per test process;
never register into one.
"""

from collections.abc import Callable
from decimal import Decimal
from functools import cache
from pathlib import Path
from textwrap import dedent
from typing import Any

import yaml

import tax_engine.jurisdictions.ca
import tax_engine.jurisdictions.ca_qc
import tax_engine.jurisdictions.core
from tax_engine.adapters.outbound.jurisdiction_packages import JurisdictionPackages
from tax_engine.adapters.outbound.parameter_parser import ParameterParserRegistry
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.application.services.tax_computation import TaxComputationService
from tax_engine.domain.artifact import Artifact, ArtifactKind, ArtifactRegistry
from tax_engine.domain.capability import CapabilityRegistry
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.domain.unit import UnitRegistry
from tax_engine.domain.worksheet import Worksheet
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tax_engine.jurisdictions.ca.catalog.refund import T2204_PREMIUMS_DEDUCTED_GIVEN

# The Quebec T1 birth year form, which supplies the year of birth to the federal forms that read it
# (Schedule 8 line A), with the aged 65 or older flag it works out from it.
T1_BIRTH_YEAR_PARTS = (
    "t1_birth_year.yaml",
    "t1_birth_year_inputs.yaml",
    "t1_birth_year_earliest.yaml",
    "t1_birth_year_checked.yaml",
    "t1_birth_year_age_65_or_older.yaml",
    "t1_birth_year_age_19_or_older.yaml",
    "t1_birth_year_age_18_or_older.yaml",
    "t1_birth_year_spouse_or_parent.yaml",
)


@cache
def quebec_packages() -> JurisdictionPackages:
    """The packages a Quebec return needs: core, federal and ca-qc."""
    return JurisdictionPackages(
        (
            tax_engine.jurisdictions.core,
            tax_engine.jurisdictions.ca,
            tax_engine.jurisdictions.ca_qc,
        )
    )


@cache
def quebec_kinds() -> ArtifactRegistry:
    """The artifact kinds of the Quebec package list; never register into it."""
    kinds = ArtifactRegistry()
    quebec_packages().register(kinds)
    return kinds


@cache
def quebec_units() -> UnitRegistry:
    """The units of the Quebec package list; never register into it."""
    registry = UnitRegistry()
    quebec_packages().register_units(registry)
    return registry


@cache
def quebec_capabilities() -> CapabilityRegistry:
    """The capabilities of the Quebec package list; never register into it."""
    registry = CapabilityRegistry()
    quebec_packages().register_capabilities(registry)
    return registry


@cache
def quebec_parameter_parsers() -> ParameterParserRegistry:
    """The parameter parsers of the Quebec list; never register into it."""
    registry = ParameterParserRegistry()
    quebec_packages().register_parameter_parsers(registry)
    return registry


MANIFEST = (
    Path(tax_engine.jurisdictions.ca_qc.__file__).parent / "manifests" / "2025" / "manifest.yaml"
)
T2204_HEADER = dedent("""\
    jurisdiction: CA-QC
    version: 1
    valid_from_tax_year: 2025
    inputs: []
    outputs: []
    capabilities: []
    imports:
    """)
# The T2204 reads T1 line 10100 from the Quebec T1 employment income form, so the test declares that
# form, exporting line 10100 alone under the neutral name the shared form reads, and composes the
# real line 10100 part.
T2204_FORM = dedent("""\
    form:
      name: ca-qc/t1_employment_income
      required: true
      exports:
        - ca-qc/employment_income_line_10100
      supplies:
        ca/t1_employment_income.employment_income_line_10100: ca-qc/employment_income_line_10100
    capabilities: []
    """)
T2204_T1_PARTS = (
    "t1_employment_income_line_10100_inputs.yaml",
    "t1_employment_income_line_10100.yaml",
)


def schedule_6_parts() -> tuple[str, ...]:
    """The file names of Quebec's own Schedule 6 (5005-S6, form `ca-qc/schedule_6`): the form
    declaration and every line part beside the manifest, in file-name order."""
    return tuple(sorted(path.name for path in MANIFEST.parent.glob("schedule_6*.yaml")))


def schedule_p_spouse_parts() -> tuple[str, ...]:
    """The Schedule P parts a filer with a spouse adds (the spouse column, family income, Part E
    section 1 and line 89), with the real Schedule 6 parts that give line 49 the partner's work
    income and the T1 birth year parts that give the spouse answer."""
    return (
        "schedule_p_spouse.yaml",
        "schedule_p_line_49.yaml",
        "schedule_p_line_53.yaml",
        "schedule_p_line_54.yaml",
        *sorted(path.name for path in MANIFEST.parent.glob("schedule_p_with_spouse_line_*.yaml")),
        "schedule_p_line_89.yaml",
        *schedule_6_parts(),
        *T1_BIRTH_YEAR_PARTS,
    )


def schedule_8_parts() -> tuple[str, ...]:
    """The file names of Quebec's own Schedule 8 (5005-S8, form `ca-qc/schedule_8`): the form
    declaration and every line part beside the manifest, in file-name order."""
    return tuple(sorted(path.name for path in MANIFEST.parent.glob("schedule_8*.yaml")))


def real_import(form: str) -> str:
    """The real Quebec manifest's `imports` entry for `form`, as indented YAML for a test header."""
    entries: list[Any] = yaml.safe_load(MANIFEST.read_text(encoding="utf-8"))["imports"]
    (entry,) = [e for e in entries if e == form or (isinstance(e, dict) and e["form"] == form)]
    return "".join(f"  {line}\n" for line in yaml.safe_dump([entry]).splitlines())


def t2204_worksheet(
    take_home_service: Callable[..., TaxComputationService],
    salary: str,
    given: str | None = None,
) -> Worksheet:
    """The Quebec T2204 worksheet for a salary, over a temporary manifest that takes the salary and
    imports the shared T2204 exactly as the real Quebec manifest does, with its dataset swap. Line
    4 is left blank unless `given` is passed."""
    service = take_home_service(T2204_HEADER + real_import("ca/t2204"), T2204_FORM, *T2204_T1_PARTS)
    starting = [Artifact(EMPLOYMENT_INCOME, Decimal(salary))]
    if given is not None:
        starting.append(Artifact(T2204_PREMIUMS_DEDUCTED_GIVEN, Decimal(given)))
    (sheet,) = service.compute(
        TaxCalculationRequest(JurisdictionCode("CA-QC"), 2025, tuple(starting))
    )["ca/t2204"]
    return sheet


SCHEDULE_P_HEADER = dedent("""\
    jurisdiction: CA-QC
    version: 1
    valid_from_tax_year: 2025
    outputs: []
    capabilities: []
    """)
# The salary: the Quebec T1 employment income form that owns the input (its declaration, the input
# and lines 10100 and 10400, which the form declaration exports), for a test that reads no line of
# any other form.
T1_SALARY_PARTS = (
    "t1_employment_income.yaml",
    "t1_employment_income_line_10100_inputs.yaml",
    "t1_employment_income_line_10100.yaml",
    "t1_employment_income_line_10400_inputs.yaml",
    "t1_employment_income_line_10400.yaml",
)
TP1_PARTS = (
    *T1_SALARY_PARTS,
    "tp1_income_line_101.yaml",
    "tp1_income.yaml",
    "tp1_income_line_105_input.yaml",
    "tp1_income_line_107_input.yaml",
    "tp1_income_line_box_211_input.yaml",
    "tp1_income_line_97_input.yaml",
    "tp1_income_line_97.yaml",
    "tp1_income_line_98_input.yaml",
    "tp1_income_line_98.yaml",
    "tp1_income_line_98_1_input.yaml",
    "tp1_income_line_98_1.yaml",
    "tp1_income_line_98_2_input.yaml",
    "tp1_income_line_98_2.yaml",
    "tp1_income_line_110_input.yaml",
    "tp1_income_line_111_input.yaml",
    "tp1_income_line_114_input.yaml",
    "tp1_income_line_119_input.yaml",
    "tp1_income_line_122_input.yaml",
    "tp1_income_line_123_input.yaml",
    "tp1_income_line_128_input.yaml",
    "tp1_income_line_130_input.yaml",
    "tp1_income_line_136_input.yaml",
    "tp1_income_line_139_input.yaml",
    "tp1_income_line_142_input.yaml",
    "tp1_income_line_147_input.yaml",
    "tp1_income_line_148_input.yaml",
    "tp1_income_line_154_input.yaml",
    "tp1_income_line_164_input.yaml",
    "tp1_income_line_199.yaml",
)
WORK_CHART_201_PARTS = (
    "work_chart_201.yaml",
    "work_chart_201_line_1.yaml",
    "work_chart_201_line_2_input.yaml",
    "work_chart_201_line_3_input.yaml",
    "work_chart_201_line_4_input.yaml",
    "work_chart_201_line_5.yaml",
    "work_chart_201_line_6.yaml",
    "work_chart_201_line_7_input.yaml",
    "work_chart_201_line_8.yaml",
    "work_chart_201_line_9.yaml",
)
SCHEDULE_P_FIRST_PARTS = (
    *TP1_PARTS,
    *WORK_CHART_201_PARTS,
    "schedule_p_line_10.yaml",
)
SCHEDULE_P_WORK_INCOME_PARTS = (
    *SCHEDULE_P_FIRST_PARTS,
    "schedule_p_line_14_inputs.yaml",
    "schedule_p_line_12.yaml",
    "schedule_p_line_13.yaml",
    "schedule_p_line_15.yaml",
    "schedule_p_line_18.yaml",
    "schedule_p_line_22_inputs.yaml",
    "schedule_p_line_29.yaml",
)


def schedule_p_form(*exports: str) -> str:
    """A Schedule P form declaration that exports only the lines a test builds."""
    lines = "".join(f"    - {export}\n" for export in exports)
    return f"form:\n  name: ca-qc/schedule_p\n  required: true\n  exports:\n{lines}"


def schedule_p_worksheet(
    take_home_service: Callable[..., TaxComputationService],
    form: str,
    parts: tuple[str, ...],
    salary: str,
    *given: tuple[ArtifactKind[Any], str],
) -> Worksheet:
    """The Schedule P worksheet of a salary, over the real TP-1 income parts and the Schedule P
    `parts` of a test; `given` are the optional answers the test passes."""
    starting = [Artifact(EMPLOYMENT_INCOME, Decimal(salary))]
    starting += [Artifact(kind, kind.value_type(value)) for kind, value in given]
    (sheet,) = take_home_service(SCHEDULE_P_HEADER, form, *parts).compute(
        TaxCalculationRequest(JurisdictionCode("CA-QC"), 2025, tuple(starting))
    )["ca-qc/schedule_p"]
    return sheet
