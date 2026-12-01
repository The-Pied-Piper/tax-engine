"""What the YT428 Part A line tests (lines 1 to 8, 2025) share: composing the real parts over a
test-local form declaration, the figures the form prints, and the form's arithmetic in Decimal.

Each test composes the T1 employment income form, the real Schedule 8, T1 taxable income and Form
T2222 parts and the real YT428 line parts it needs, and types in the salary and the 365 days (and
365 additional days) of a full-year resident living alone in their own dwelling, with no trips
(the owner's ruling for the territories, 1 Dec 2026). The form declaration is made
up here, exporting the lines read, unless a test passes the real `yt428.yaml`.
"""

from __future__ import annotations

from collections.abc import Iterator
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path
from textwrap import dedent

import tax_engine.jurisdictions.ca_yt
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
from tests.federal_forms import FEDERAL_FORMS, form_part_names, form_parts
from tests.jurisdictions.ca_yt.support import (
    yukon_capabilities,
    yukon_kinds,
    yukon_packages,
    yukon_parameter_parsers,
    yukon_units,
)

D = Decimal
CENT = D("0.01")
YT_PARTS = Path(tax_engine.jurisdictions.ca_yt.__file__).parent / "manifests" / "2025"
FORM_NAME = "ca-yt/yt428"
ROUNDING = "ca-yt/cent_rounding"
BRACKETS = "ca-yt/brackets"
LINE_1 = "ca-yt/yt428_taxable_income_line_1"
LINE_3 = "ca-yt/yt428_bracket_lower_bound_line_3"
LINE_4 = "ca-yt/yt428_taxable_income_over_lower_bound_line_4"
LINE_5 = "ca-yt/yt428_bracket_rate_line_5"
LINE_6 = "ca-yt/yt428_tax_on_excess_line_6"
LINE_7 = "ca-yt/yt428_bracket_tax_at_start_line_7"
LINE_8 = "ca-yt/yt428_tax_on_taxable_income_line_8"
# The real federal parts the T1 taxable-income form needs, beside the salary and line 1.
T1_PARTS = form_part_names(
    "t1_taxable_income", "t1_employment_income", "t1_lines_copied_by_provinces", "t2222"
)

HEADER = dedent("""\
    jurisdiction: CA-YT
    version: 1
    valid_from_tax_year: 2025
    outputs: []
    capabilities: []
    """)

# The five columns as printed (Form YT428, CRA 5011-C, 2025): line 3, line 5 and line 7 of each.
# Column 4's line 3 is 177,882.00 as the PDF prints it (the text version says 117,882.00).
COLUMNS = [
    (D("0.00"), D("0.064"), D("0.00")),
    (D("57375.00"), D("0.09"), D("3672.00")),
    (D("114750.00"), D("0.109"), D("8835.75")),
    (D("177882.00"), D("0.128"), D("15717.14")),
    (D("500000.00"), D("0.15"), D("56948.24")),
]
# The T2222 days of the take-home return: 365 days in the zone and 365 additional days.
DAYS = (365, 365)
# Line 11 of Form T2222: (365 + 365) days at $11.00.
RESIDENCY_DEDUCTION = D("8030.00")

# (salary, line 1): hand-derived taxable income, the salary less the enhanced CPP deduction (net
# income) less the northern residents deduction: the lesser of 8,030.00 and 20% of net income.
CASES = [
    ("20000", "15868.00"),
    ("30000", "23788.00"),
    ("40000", "31708.00"),
    ("66030.30", "57375.00"),
    ("70000", "61305.00"),
    ("100000", "90896.00"),
    ("123854", "114750.00"),
    ("150000", "140896.00"),
    ("186986", "177882.00"),
    ("200000", "190896.00"),
    ("300000", "290896.00"),
    ("509104", "500000.00"),
    ("600000", "590896.00"),
]
# Salaries whose taxable income is exactly a column's upper bound, and one cent more: a line 1 at a
# bound is still in the lower column.
EDGES = [
    ("66030.30", "57375.00"),
    ("66030.31", "57375.01"),
    ("123854", "114750.00"),
    ("123854.01", "114750.01"),
    ("186986", "177882.00"),
    ("186986.01", "177882.01"),
    ("509104", "500000.00"),
    ("509104.01", "500000.01"),
    # One dollar above each bound.
    ("66031.31", "57376.00"),
    ("123855", "114751.00"),
    ("186987", "177883.00"),
    ("509105", "500001.00"),
]
ABOVE_TOP = ["600000", "5000000"]


def cent(amount: Decimal) -> Decimal:
    return amount.quantize(CENT, rounding=ROUND_HALF_UP)


def net_income(salary: Decimal) -> Decimal:
    """The salary less the enhanced CPP deduction (2025): 1% of the earnings from $3,500 to
    $71,300, plus 4% of the earnings from $71,300 to $81,200, each rounded half-up to the cent."""
    enhanced = cent(max(min(salary, D("71300")) - D("3500"), D(0)) * D("0.01"))
    second = cent(max(min(salary, D("81200")) - D("71300"), D(0)) * D("0.04"))
    return salary - enhanced - second


def taxable_income(salary: Decimal) -> Decimal:
    """Net income less the northern residents deduction (T1 line 25500, Form T2222 line 19): the
    lesser of the residency deduction of 8,030.00 and 20% of net income (rounded half-up to the
    cent), for 365 days and 365 additional days and no trips."""
    net = net_income(salary)
    return net - min(RESIDENCY_DEDUCTION, cent(net * D("0.20")))


def column(line_1: Decimal) -> tuple[Decimal, Decimal, Decimal]:
    """The lower bound (line 3), the rate (line 5) and the tax at the start (line 7) printed for
    the column line 1 falls in; a line 1 at a column's upper bound is in that column."""
    chosen = COLUMNS[0]
    for each in COLUMNS:
        if line_1 > each[0]:
            chosen = each
    return chosen


def derived(salary: Decimal) -> dict[str, Decimal]:
    """Lines 1, 3, 4, 5, 6, 7 and 8 by the form's arithmetic, in Decimal."""
    line_1 = taxable_income(salary)
    lower, rate, line_7 = column(line_1)
    line_4 = max(line_1 - lower, D(0))
    line_6 = cent(line_4 * rate)
    return {
        LINE_1: line_1,
        LINE_3: lower,
        LINE_4: line_4,
        LINE_5: rate,
        LINE_6: line_6,
        LINE_7: line_7,
        LINE_8: line_6 + line_7,
    }


def part_path(number: int) -> Path:
    return YT_PARTS / f"yt428_line_{number}.yaml"


def _form(exports: tuple[str, ...]) -> str:
    listed = "\n".join(f"    - {each}" for each in exports)
    return f"form:\n  name: {FORM_NAME}\n  required: true\n  exports:\n{listed}\ncapabilities: []\n"


def _part_files(lines: tuple[int, ...]) -> Iterator[Path]:
    yield from form_parts("schedule_8")
    for name in T1_PARTS:
        yield next(FEDERAL_FORMS.rglob(name))
    for number in lines:
        yield part_path(number)


def service(
    tmp_path: Path,
    lines: tuple[int, ...],
    exports: tuple[str, ...],
    form_part: Path | None = None,
) -> TaxComputationService:
    folder = tmp_path / "manifests" / "2025"
    folder.mkdir(parents=True)
    (folder / "00_header.yaml").write_text(HEADER, encoding="utf-8")
    declaration = _form(exports) if form_part is None else form_part.read_text(encoding="utf-8")
    (folder / "01_form.yaml").write_text(declaration, encoding="utf-8")
    for number, part in enumerate(dict.fromkeys(_part_files(lines)), start=2):
        (folder / f"{number:02d}_{part.name}").write_text(
            part.read_text(encoding="utf-8"), encoding="utf-8"
        )
    roots = {**yukon_packages().roots(), Namespace("ca-yt"): tmp_path}
    return TaxComputationService(
        YamlJurisdictionSource(roots, yukon_kinds(), yukon_units()),
        parameter_source(),
        yukon_capabilities(),
    )


def parameter_source() -> YamlParameterSource:
    return YamlParameterSource(
        yukon_packages().roots(),
        yukon_parameter_parsers(),
        yukon_units(),
    )


def sheet(
    tmp_path: Path,
    salary: str,
    lines: tuple[int, ...],
    exports: tuple[str, ...],
    form_part: Path | None = None,
) -> Worksheet:
    worksheets = service(tmp_path, lines, exports, form_part).compute(
        TaxCalculationRequest(
            JurisdictionCode("CA-YT"),
            2025,
            (
                Artifact(EMPLOYMENT_INCOME, D(salary)),
                Artifact(yukon_kinds().kind("ca/t2222_line_1_days"), DAYS[0]),
                Artifact(yukon_kinds().kind("ca/t2222_line_2_days"), DAYS[1]),
            ),
        )
    )
    (result,) = worksheets[FORM_NAME]
    return result


def kind(identifier: str) -> AmountKind:
    found = yukon_kinds().kind(identifier)
    assert isinstance(found, AmountKind)
    return found
