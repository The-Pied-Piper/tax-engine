"""Unit tests for the unit the federal Canada package declares and its English text.

`ca` declares the Canadian dollar, `ca/cad`, written "CA$" against the number, so it never reads
the same as another currency.
"""

from __future__ import annotations

from decimal import Decimal

import tax_engine.registrations
from tax_engine.adapters.inbound.trace_english.unit_text import EnglishUnitTextRegistry
from tax_engine.adapters.inbound.unit_text import Placement
from tax_engine.domain.unit import Unit, UnitRegistry

D = Decimal


def test_ca_declares_the_canadian_dollar_and_nothing_else() -> None:
    registry = UnitRegistry()
    tax_engine.registrations.JURISDICTIONS.register_units(registry)

    declared = {u.identifier for u in registry.units if u.identifier.startswith("ca/")}

    assert declared == {"ca/cad"}


def test_the_english_text_of_the_canadian_dollar() -> None:
    text = EnglishUnitTextRegistry.shared().for_unit(Unit("ca/cad"))

    assert (text.singular, text.plural, text.placement, text.spaced) == (
        "CA$",
        "CA$",
        Placement.BEFORE,
        False,
    )


def test_the_canadian_dollar_is_written_before_the_number_for_any_value() -> None:
    text = EnglishUnitTextRegistry.shared().for_unit(Unit("ca/cad"))

    assert text.write("3500.00", D("3500.00")) == "CA$3500.00"
    assert text.write("1.00", D("1.00")) == "CA$1.00"
    assert text.write("0.00", D("0.00")) == "CA$0.00"


def test_a_negative_canadian_dollar_amount_has_its_sign_first() -> None:
    text = EnglishUnitTextRegistry.shared().for_unit(Unit("ca/cad"))

    assert text.write("-1.00", D("-1.00")) == "-CA$1.00"


def test_every_registered_unit_has_english_text() -> None:
    units = tax_engine.registrations.units().units

    assert len(units) == 5
    EnglishUnitTextRegistry.shared().require(units)


def test_every_bundled_amount_dataset_is_measured_in_the_canadian_dollar() -> None:
    roots = tax_engine.registrations.JURISDICTIONS.roots()
    amounts = [
        path
        for namespace, root in roots.items()
        if namespace.name.startswith("ca")
        for path in (root / "parameters").rglob("*.yaml")
        if "\nkind: amount\n" in path.read_text()
    ]

    assert amounts
    # The figures that are not dollars are whole-number bounds on counts: the 12 months of a year
    # (`ca/cpp_months_in_a_year`, in `core/months`), the latest and earliest year of birth
    # (`ca/latest_birth_year`, `ca/earliest_birth_year`, in `core/years`) and the days of the tax
    # year
    # (`ca/t2222_days_in_year`, in `core/days`), and the one claim of Schedule 5 line 30400 that is
    # allowed (`ca/schedule_5_line_30400_claim_allowed_minimum`, a count with no unit) and the one
    # claim of NT428 line 16 (`ca-nt/nt428_line_16_claim_allowed_minimum`, likewise) and of AB428
    # line 23 (`ca-ab/ab428_line_23_claim_allowed_minimum`, likewise), the one
    # agreement of the situations and months of Quebec Schedule K Part B that is required
    # (`ca-qc/schedule_k_months_and_situations_minimum`, a count with no unit), the one claim of
    # NU428 line 16 that is allowed (`ca-nu/nu428_line_16_claim_allowed_minimum`, a count with
    # no unit), the one claim of SK428 line 16 that is allowed
    # (`ca-sk/eligible_dependant_claim_allowed_minimum`, likewise), and the age
    # under which a child counts for the amount for young children
    # (`ca/young_child_age_limit`, in `core/years`).
    counts = {
        "cpp_months_in_a_year",
        "latest_birth_year",
        "earliest_birth_year",
        "t2222_days_in_year",
        "schedule_5_line_30400_claim_allowed_minimum",
        "ab428_line_23_claim_allowed_minimum",
        "nt428_line_16_claim_allowed_minimum",
        "schedule_k_months_and_situations_minimum",
        "nu428_line_16_claim_allowed_minimum",
        "eligible_dependant_claim_allowed_minimum",
        "solidarity_living_alone_or_with_spouse_maximum",
        "young_child_age_limit",
    }
    assert [
        p
        for p in amounts
        if "\nunit: ca/cad\n" not in p.read_text() and p.parent.name not in counts
    ] == []
