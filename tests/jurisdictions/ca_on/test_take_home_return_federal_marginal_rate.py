"""Ontario return summary: the federal marginal rate, the federal rate on a further salary dollar.

5006-R-25E, Step 5 Part A: each column of the federal tax chart prints "Line 73: Rate" with 14.5%,
20.5%, 26%, 29% or 33%. The existing step `ca/federal_bracket_column_rate_line_73` of
`ca/t1_tax_and_credits` is the printed rate of the column that line 70 falls in. The return summary
reads it as a cross-form read: the T1 form exports it, and one `core/record_total` step of the
federal form `ca/take_home_marginal_rates` totals the one amount into its own amount kind
`ca/marginal_federal_bracket_column_rate`. The federal marginal rate (`ca/marginal_federal_rate`,
read into the return as `ca-on/marginal_federal_rate`) is that rate times the part of a dollar
left in the income, plus the fall of the basic personal amount, less the credit on the CPP base
and EI, counted where T1 line 42900 "Basic federal tax" is above 0 (0 where no federal tax is
paid). The step has no printed title and no printed line, and carries
the unit `core/percent`, so the summary shows it untitled, with no reference, and a trace prints
the fraction 0.1957725 as "19.57725%".

The test composes the real salary, Schedule 8, T1 taxable income, T2204, Schedule 6, ON428 parts and
the real T1 parts, as the line 167 test does. The header and the form are the real files:
`manifest.yaml` and `t1_tax_and_credits.yaml`. The salary is the only input. Ontario resident,
single filer, salary the only income, tax withheld 0, basic credits only.
"""

from __future__ import annotations

from decimal import Decimal

import pytest
import yaml

from tax_engine.adapters.inbound.trace_english import EnglishTraceRenderer
from tax_engine.adapters.outbound.yaml_jurisdictions import YamlJurisdictionSource
from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.application.services.tax_computation import TaxComputationService
from tax_engine.domain.artifact import Artifact
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.domain.worksheet import Worksheet
from tax_engine.jurisdictions.ca.catalog.income import EMPLOYMENT_INCOME
from tax_engine.registrations import JURISDICTIONS, parameter_parsers, units
from tests.capabilities import bundled_capabilities
from tests.federal_forms import form_part_names
from tests.jurisdictions.ca_on.conftest import TAKE_HOME, TakeHomeService, header_without_imports
from tests.kinds import bundled_kinds, non_negative

D = Decimal
ONTARIO = JurisdictionCode("CA-ON")
T1_FORM = "ca/t1_tax_and_credits"
RETURN_FORM = "ca-on/return"
FEDERAL_FORM = "ca/take_home_marginal_rates"
LINE_73 = "ca/federal_bracket_column_rate_line_73"
MARGINAL_RATE = "ca-on/marginal_federal_rate"
BRACKET_RATE_RETURN = "ca/marginal_federal_bracket_column_rate"
BASIC_FEDERAL_TAX = "ca/federal_tax_after_credits"
LINE_167 = "ca/refund_or_balance_owing"
# The real header and form, read from the take-home folder, not test-local: the manifest's header
# and the T1 tax and credits form declaration.
REAL_HEADER = header_without_imports()
REAL_FORM = next(TAKE_HOME.rglob("t1_tax_and_credits.yaml")).read_text(encoding="utf-8")
# The real parts composed beside the real header and form, as the line 167 test composes them: the
# return reads the T1 form's exports, so the chain up to line 167 is composed, then `return.yaml`.
PARTS = (
    *form_part_names("t1_lines_copied_by_provinces"),
    *form_part_names("t691"),
    *form_part_names("schedule_8"),
    *form_part_names("schedule_9", "schedule_9_allowable_donations"),
    *form_part_names("t2204"),
    *form_part_names("take_home_average_rate"),
    *form_part_names("take_home_marginal_rates"),
    *form_part_names("t1_taxable_income", "t1_employment_income"),
    *form_part_names("t1_personal_amounts_copied_by_provinces"),
    *form_part_names("schedule_2"),
    *form_part_names("schedule_5"),
    "t1_tax_and_credits_line_76.yaml",
    "t1_tax_and_credits_line_84.yaml",
    "t1_tax_and_credits_line_96.yaml",
    "t1_tax_and_credits_line_98.yaml",
    "t1_tax_and_credits_line_101.yaml",
    "t1_tax_and_credits_line_105.yaml",
    "t1_tax_and_credits_line_106.yaml",
    "t1_tax_and_credits_line_107.yaml",
    "t1_tax_and_credits_line_108.yaml",
    "t1_tax_and_credits_line_109.yaml",
    "t1_tax_and_credits_line_110.yaml",
    "t1_tax_and_credits_line_111.yaml",
    "t1_tax_and_credits_line_33200.yaml",
    "t1_tax_and_credits_line_33500.yaml",
    "t1_tax_and_credits_line_33800.yaml",
    "t1_tax_and_credits_line_34900.yaml",
    "t1_tax_and_credits_line_34990.yaml",
    "t1_tax_and_credits_line_35000.yaml",
    "t1_tax_and_credits_line_40425.yaml",
    "t1_tax_and_credits_line_125.yaml",
    "t1_tax_and_credits_line_40400.yaml",
    "t1_tax_and_credits_line_42900.yaml",
    "t1_tax_and_credits_line_128.yaml",
    "t1_tax_and_credits_line_40500_inputs.yaml",
    "t1_tax_and_credits_line_130.yaml",
    "t1_tax_and_credits_line_132.yaml",
    "t1_tax_and_credits_line_40600_inputs.yaml",
    "t1_tax_and_credits_line_40600.yaml",
    "t1_tax_and_credits_line_41600.yaml",
    "t1_tax_and_credits_line_41700.yaml",
    "t1_tax_and_credits_line_42000.yaml",
    *(part.name for part in sorted(TAKE_HOME.rglob("on428*.yaml"))),
    *(part.name for part in sorted(TAKE_HOME.rglob("on_s11*.yaml"))),
    *form_part_names("schedule_6"),
    *form_part_names("federal_worksheet_line_45200"),
    "t1_tax_and_credits_line_43500.yaml",
    "t1_tax_and_credits_line_45000.yaml",
    "t1_tax_and_credits_line_45300.yaml",
    "t1_tax_and_credits_line_47900.yaml",
    *form_part_names("t1_refund_or_balance_owing"),
    "return.yaml",
)


def _worksheets(
    take_home_service: TakeHomeService, salary: str
) -> dict[str, tuple[Worksheet, ...]]:
    """The worksheets of one run, keyed by form name, from the real header and form."""
    return take_home_service(REAL_HEADER, REAL_FORM, *PARTS).compute(
        TaxCalculationRequest(ONTARIO, 2025, (Artifact(EMPLOYMENT_INCOME, D(salary)),))
    )


def _summary(take_home_service: TakeHomeService, salary: str) -> Worksheet:
    """The return summary sheet, with the federal marginal rate on it."""
    (sheet,) = _worksheets(take_home_service, salary)[RETURN_FORM]
    return sheet


@pytest.mark.parametrize(
    ("salary", "rate"),
    [
        # $70,000: the 20.5% column x 0.99 less 14.5% x 0.0495 (CPP base; the EI maximum is passed).
        ("70000", "0.1957725"),
        # $20,000: the first bracket's rate, 14.5% x 0.99 less 14.5% x (0.0495 + 0.0164).
        ("20000", "0.1339945"),
        # $275,000: the 33% column; no contributions or credits are left to take off.
        ("275000", "0.33"),
    ],
)
def test_the_federal_marginal_rate_is_the_line_73_rate_less_the_credits_on_the_contributions(
    take_home_service: TakeHomeService, salary: str, rate: str
) -> None:
    summary = _summary(take_home_service, salary)

    assert summary.get(bundled_kinds().kind(MARGINAL_RATE)).value == D(rate)


@pytest.mark.parametrize("salary", ["10000", "70000"])
def test_the_federal_bracket_column_rate_equals_line_73_read_from_the_t1_sheet(
    take_home_service: TakeHomeService, salary: str
) -> None:
    # The raw line 73 rate, read into its own kind, whatever the tax: the federal marginal
    # rate counts only where T1 line 42900 is above 0, so it differs from it where no tax is paid.
    worksheets = _worksheets(take_home_service, salary)
    (t1_sheet,) = worksheets[T1_FORM]
    (federal,) = worksheets[FEDERAL_FORM]
    kinds = bundled_kinds()

    assert (
        federal.get(kinds.kind(BRACKET_RATE_RETURN)).value
        == t1_sheet.get(kinds.kind(LINE_73)).value
    )


def test_the_federal_marginal_rate_is_zero_at_10000_where_no_federal_tax_is_paid(
    take_home_service: TakeHomeService,
) -> None:
    worksheets = _worksheets(take_home_service, "10000")
    (t1_sheet,) = worksheets[T1_FORM]
    (summary,) = worksheets[RETURN_FORM]
    kinds = bundled_kinds()

    assert t1_sheet.get(kinds.kind(BASIC_FEDERAL_TAX)).value == D("0")
    assert t1_sheet.get(kinds.kind(LINE_73)).value == D("0.145")
    assert summary.get(kinds.kind(MARGINAL_RATE)).value == D("0")


def test_the_return_summary_still_carries_line_167(take_home_service: TakeHomeService) -> None:
    summary = _summary(take_home_service, "70000")

    assert summary.get(bundled_kinds().kind(LINE_167)).value == D("11497.09")


def test_the_federal_marginal_rate_has_no_title_no_reference_and_the_percent_unit(
    take_home_service: TakeHomeService,
) -> None:
    summary = _summary(take_home_service, "70000")
    label = bundled_kinds().kind(MARGINAL_RATE).label

    assert summary.title(label) is None
    assert summary.reference(label) is None
    assert summary.unit(label) == units().get("core/percent")


def test_the_federal_marginal_rate_prints_as_a_percentage(
    take_home_service: TakeHomeService,
) -> None:
    summary = _summary(take_home_service, "70000")

    lines = EnglishTraceRenderer().render_all(summary.trace, summary)

    assert any("gives 19.57725%" in line for line in lines)


def test_the_real_t1_form_exports_include_the_line_73_rate_and_line_42900() -> None:
    exports = yaml.safe_load(REAL_FORM)["form"]["exports"]

    assert {LINE_73, BASIC_FEDERAL_TAX} <= set(exports)


def test_the_real_ontario_manifest_computes_the_federal_marginal_rate_at_70000() -> None:
    # No fixture: the bundled Ontario manifest, with every take-home part, as the calculator loads.
    service = TaxComputationService(
        YamlJurisdictionSource(JURISDICTIONS.roots(), bundled_kinds(), units()),
        YamlParameterSource(JURISDICTIONS.roots(), parameter_parsers(), units()),
        bundled_capabilities(),
    )
    worksheets = service.compute(
        TaxCalculationRequest(ONTARIO, 2025, (Artifact(EMPLOYMENT_INCOME, D("70000")),))
    )
    (sheet,) = worksheets[RETURN_FORM]

    assert sheet.get(bundled_kinds().kind(MARGINAL_RATE)).value == D("0.1957725")


def test_the_federal_marginal_rate_kind_is_registered_non_negative_and_an_amount() -> None:
    kind = bundled_kinds().kind(MARGINAL_RATE)

    assert kind.identifier == MARGINAL_RATE
    assert kind.value_type is Decimal
    assert non_negative(kind) is True
