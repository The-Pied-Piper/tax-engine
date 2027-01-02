"""Fixtures of the Quebec tests."""

from __future__ import annotations

from pathlib import Path
from typing import Protocol

import pytest

import tax_engine.jurisdictions.ca_qc
from tax_engine.adapters.outbound.yaml_jurisdictions import YamlJurisdictionSource
from tax_engine.adapters.outbound.yaml_parameters import YamlParameterSource
from tax_engine.application.services.tax_computation import TaxComputationService
from tax_engine.domain.registry import Namespace
from tests.jurisdictions.ca_qc.support import (
    T1_BIRTH_YEAR_PARTS,
    T1_SALARY_PARTS,
    quebec_capabilities,
    quebec_kinds,
    quebec_packages,
    quebec_parameter_parsers,
    quebec_units,
    schedule_8_parts,
)

QUEBEC_PARTS = Path(tax_engine.jurisdictions.ca_qc.__file__).parent / "manifests" / "2025"


SCHEDULE_U_MONTHS_READERS = (
    "tp1_schedule_u_line_13.yaml",
    "tp1_schedule_u_line_14_1.yaml",
    "tp1_schedule_u_line_18_8.yaml",
)
SCHEDULE_8_READERS = ("tp1_income_line_98", *SCHEDULE_U_MONTHS_READERS)


class TakeHomeService(Protocol):
    """Builds the engine over a temporary Quebec manifest made of a test header, a form
    declaration and real part files of the Quebec take-home folder."""

    def __call__(self, header: str, form: str, *parts: str) -> TaxComputationService: ...


def _with_schedule_5(header: str, form: str, parts: tuple[str, ...]) -> tuple[str, tuple[str, ...]]:
    """The shared Schedule 6 line 7 (column 2) reads the partner's net income that Schedule 5 owns,
    so a test that composes it gets the real Schedule 5 import, as the Quebec manifest has it. So
    does a test of Schedule B line 12, Schedule K line 37, Schedule P line 53 or the solidarity
    credit's family income: they read the spouse's line 275, not Schedule 5, but the requests of
    those tests also give the partner's line 4 with the spouse answer, which Schedule 5 declares.
    It gets the real Quebec parts that give its line 1 the basic personal amount (the Step 3 and
    Step 4 chain to line 23600 and the form that works out line 30000)."""
    from tests.jurisdictions.ca_qc.basic_personal_amount_support import STEP_3_PARTS, STEP_4_PARTS
    from tests.jurisdictions.ca_qc.support import real_import

    if "ca/schedule_5" not in header:
        entry = real_import("ca/schedule_5")
        header = header + entry if "imports:" in header else header + "imports:\n" + entry
    needed = (
        *(() if "ca-qc/t1_taxable_income" in form else ("t1_taxable_income.yaml",)),
        *STEP_3_PARTS,
        *STEP_4_PARTS,
        "t1_basic_personal_amount.yaml",
        "t1_tax_and_credits_line_30000_line_3.yaml",
        "t1_tax_and_credits_line_30000.yaml",
    )
    # A test that already composes some of these chains (and its own form declaration) keeps them.
    return header, (*parts, *(part for part in needed if part not in parts))


# The parts that read Schedule 7 or Schedule 15 (T1 lines 20800 and 20805 and the TP-1 lines 214
# and 215 that equal them), and the shared form each needs, imported as the Quebec manifest has it.
FEDERAL_SCHEDULE_READERS = {
    "t1_taxable_income_line_20800.yaml": "ca/schedule_7",
    "tp1_net_income_line_214.yaml": "ca/schedule_7",
    "t1_taxable_income_line_20805.yaml": "ca/schedule_15",
    "tp1_net_income_line_215.yaml": "ca/schedule_15",
}


def _with_schedules(header: str, parts: tuple[str, ...]) -> str:
    """The header with the real import of each shared schedule that a composed part reads."""
    from tests.jurisdictions.ca_qc.support import real_import

    for form in dict.fromkeys(
        FEDERAL_SCHEDULE_READERS[part] for part in parts if part in FEDERAL_SCHEDULE_READERS
    ):
        if form not in header:
            entry = real_import(form)
            header = header + entry if "imports:" in header else header + "imports:\n" + entry
    return header


SPOUSE_LINE_275_READERS = (
    "schedule_b_line_12.yaml",
    "tp1_schedule_k_line_37.yaml",
    "schedule_p_line_53.yaml",
    "solidarity_credit_family_income.yaml",
)
SPOUSE_LINE_275_PARTS = (
    "schedule_b_line_12_input.yaml",
    "schedule_b_spouse.yaml",
    "schedule_b_spouse_line_275.yaml",
)


def _form_declaration(name: str, *exports: str) -> str:
    lines = "".join(f"    - {kind}\n" for kind in exports)
    return f"form:\n  name: {name}\n  required: true\n  exports:\n{lines}capabilities: []\n"


def _with_spouse_line_275(
    form: str, parts: tuple[str, ...]
) -> tuple[tuple[str, ...], tuple[str, ...]]:
    """Schedule K line 37, Schedule P line 53 and the solidarity credit's family income read the
    spouse's line 275 that Schedule B owns, so a test that composes any of them gets Schedule B's
    real parts for the figure, the T1 birth year parts that give the spouse answer, and a form
    declaration of Schedule B that exports only what is read, unless the test declares that form
    itself or composes the real one. Returns the extra form declarations and the parts."""
    from tests.jurisdictions.ca_qc.support import T1_BIRTH_YEAR_PARTS

    reads_line_12 = "tp1_schedule_k_line_37.yaml" in parts or "schedule_b_line_12.yaml" in parts
    extra: list[str] = []
    if "ca-qc/schedule_b" not in form and "schedule_b.yaml" not in parts:
        exports = ["ca-qc/spouse_line_275"]
        if "tp1_schedule_k_line_37.yaml" in parts:
            exports.append("ca-qc/schedule_b_spouse_net_income_line_12_not_below_zero")
        extra.append(_form_declaration("ca-qc/schedule_b", *exports))
    needed = (
        *SPOUSE_LINE_275_PARTS,
        *(("schedule_b_line_12.yaml",) if reads_line_12 else ()),
        *T1_BIRTH_YEAR_PARTS,
    )
    return tuple(extra), (*parts, *(part for part in needed if part not in parts))


FAMILY_ALLOWANCE_CHILDREN_PARTS = (
    "tp1_schedule_k_line_44.yaml",
    "solidarity_credit.yaml",
    "solidarity_credit_answers.yaml",
    "solidarity_credit_maximum.yaml",
    "solidarity_credit_amounts.yaml",
)


def _with_family_allowance_children(
    form: str, parts: tuple[str, ...]
) -> tuple[tuple[str, ...], tuple[str, ...]]:
    """The solidarity credit owns the Family Allowance children, which its maximum and Schedule K
    line 44 read, so a test that composes any of these gets the real children inputs part. One that
    composes line 44 alone also gets a form declaration of the solidarity credit that exports
    them."""
    children = "solidarity_credit_children_inputs.yaml"
    extra: tuple[str, ...] = ()
    if "ca-qc/solidarity_credit" not in form and "solidarity_credit.yaml" not in parts:
        if "tp1_schedule_k_line_44.yaml" in parts:
            extra = (
                _form_declaration(
                    "ca-qc/solidarity_credit",
                    "ca-qc/solidarity_children",
                    "ca-qc/solidarity_shared_custody_children",
                ),
            )
    return extra, (*parts, *(() if children in parts else (children,)))


@pytest.fixture
def take_home_service(tmp_path: Path) -> TakeHomeService:
    """A builder of services over a temporary Quebec take-home manifest.

    The builder writes `header` and `form` to the temporary folder, copies each named part file
    (once; for example "solidarity_credit_amounts.yaml") from the package's manifest folder beside
    them, and points the Quebec namespace at that folder. The two texts sort ahead of the parts,
    because the folder is composed in file-name order.
    Quebec is not yet in the registered engine, so
    the service is built over the Quebec package list of `support.py`.
    """

    def build(header: str, form: str, *parts: str) -> TaxComputationService:
        # TP-1 lines 98, 98.1 and 98.2 and Schedule U lines 13, 14.1 and 18.8 read Schedule 8 (the
        # months of line A), so a test that composes them gets Quebec's real Schedule 8 parts and
        # the birth year parts it reads.
        if any(part.startswith(SCHEDULE_8_READERS) for part in parts):
            parts = (*parts, *schedule_8_parts(), *T1_BIRTH_YEAR_PARTS)
        if any(part in SCHEDULE_U_MONTHS_READERS for part in parts):
            parts = (*parts, *T1_SALARY_PARTS, "tp1_schedule_u_months_base.yaml")
        if (
            "schedule_b_line_12.yaml" in parts
            or "tp1_schedule_k_line_37.yaml" in parts
            or "schedule_p_line_53.yaml" in parts
            or "solidarity_credit_family_income.yaml" in parts
            or "ca/schedule_6" in header
            or "schedule_6_line_7_column_2.yaml" in parts
        ):
            header, parts = _with_schedule_5(header, form, parts)
        header = _with_schedules(header, parts)
        extra_forms: tuple[str, ...] = ()
        if any(part in SPOUSE_LINE_275_READERS for part in parts):
            extra_forms, parts = _with_spouse_line_275(form, parts)
        if any(part in FAMILY_ALLOWANCE_CHILDREN_PARTS for part in parts):
            children_forms, parts = _with_family_allowance_children(form, parts)
            extra_forms = (*extra_forms, *children_forms)
        folder = tmp_path / "manifests" / "2025"
        folder.mkdir(parents=True)
        (folder / "00_header.yaml").write_text(header, encoding="utf-8")
        (folder / "01_form.yaml").write_text(form, encoding="utf-8")
        for index, declaration in enumerate(extra_forms):
            (folder / f"01_{index}_form.yaml").write_text(declaration, encoding="utf-8")
        # A part named twice (a chain that several lists of a test share) is copied once.
        for number, part in enumerate(dict.fromkeys(parts), start=2):
            (folder / f"{number:02d}_{part}").write_text(
                (QUEBEC_PARTS / part).read_text(encoding="utf-8"), encoding="utf-8"
            )
        roots = {**quebec_packages().roots(), Namespace("ca-qc"): tmp_path}
        return TaxComputationService(
            YamlJurisdictionSource(roots, quebec_kinds(), quebec_units()),
            YamlParameterSource(
                quebec_packages().roots(), quebec_parameter_parsers(), quebec_units()
            ),
            quebec_capabilities(),
        )

    return build
