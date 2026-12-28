"""Unit tests for the layout of the federal Canada trace package: each line class's home module.

The federal Canada line classes live in `tax_engine.jurisdictions.ca.trace`, one module per
feature
group, each with an `__all__`; its `__init__` re-exports every module's `__all__`. Every exported
line class appears in `HOMES`, so a new one is placed deliberately. Each has a renderer in the
matching module of `tax_engine.jurisdictions.ca.trace_english`.
"""

from __future__ import annotations

import importlib
import inspect

import pytest

import tax_engine.jurisdictions.ca.trace_english  # noqa: F401  (registers the renderers)
from tax_engine.adapters.inbound.trace_english.registry import EnglishRendererRegistry
from tax_engine.domain.trace import TraceLine

PACKAGE = "tax_engine.jurisdictions.ca.trace"
RENDERERS = "tax_engine.jurisdictions.ca.trace_english"

HOMES: dict[str, tuple[str, ...]] = {
    "amount_by_count": ("AmountByCountLine",),
    "amount_needing_a_figure": ("AmountNeedingAFigureLine",),
    "child_not_eligible_dependant": ("ChildNotEligibleDependantLine",),
    "child_under_age": ("ChildUnderAgeLine",),
    "contribution_tier": ("ContributionTierLine",),
    "contribution_tier_rate": ("ContributionTierRateLine",),
    "figure_needed_for_amount": ("FigureNeededForAmountLine",),
    "given_amount": ("GivenAmountLine",),
    "maximum_taken": ("MaximumTakenLine",),
    "months_from_birth_month": ("MonthsFromBirthMonthLine",),
    "months_under_age": ("MonthsUnderAgeLine",),
    "tapered_amount": ("TaperedAmountLine",),
    "tapered_amount_rate": ("TaperedAmountRateLine",),
}

PLACED = [(module, name) for module, names in HOMES.items() for name in names]


def test_trace_is_a_package() -> None:
    assert hasattr(importlib.import_module(PACKAGE), "__path__")


@pytest.mark.parametrize(("module", "name"), PLACED, ids=[name for _, name in PLACED])
def test_each_class_lives_in_its_feature_module(module: str, name: str) -> None:
    home = importlib.import_module(f"{PACKAGE}.{module}")

    assert getattr(home, name).__module__ == f"{PACKAGE}.{module}"
    assert name in home.__all__


@pytest.mark.parametrize(("module", "name"), PLACED, ids=[name for _, name in PLACED])
def test_the_package_re_exports_each_class(module: str, name: str) -> None:
    home = importlib.import_module(f"{PACKAGE}.{module}")

    assert getattr(importlib.import_module(PACKAGE), name) is getattr(home, name)


@pytest.mark.parametrize("module", list(HOMES))
def test_each_feature_module_exports_exactly_its_classes(module: str) -> None:
    home = importlib.import_module(f"{PACKAGE}.{module}")

    assert set(home.__all__) == set(HOMES[module])


def test_every_exported_line_class_is_placed() -> None:
    exported = {
        name
        for name, found in vars(importlib.import_module(PACKAGE)).items()
        if inspect.isclass(found) and issubclass(found, TraceLine)
    }
    placed = {name for _, name in PLACED}

    assert exported - {"TraceLine"} == placed - {"TraceLine"}


def test_the_package_exports_every_placed_name() -> None:
    placed = {name for _, name in PLACED}

    assert set(importlib.import_module(PACKAGE).__all__) == placed


def _line_classes() -> list[type[TraceLine]]:
    homes = [(importlib.import_module(f"{PACKAGE}.{module}"), name) for module, name in PLACED]
    found = [getattr(home, name) for home, name in homes]
    return [cls for cls in found if inspect.isclass(cls) and issubclass(cls, TraceLine)]


@pytest.mark.parametrize("line_class", _line_classes(), ids=lambda cls: cls.__name__)
def test_every_line_class_has_a_shared_english_renderer(line_class: type[TraceLine]) -> None:
    found = EnglishRendererRegistry.shared().for_line_class(line_class)

    assert getattr(found, "line_class") is line_class  # noqa: B009
    assert callable(getattr(found, "render", None))


@pytest.mark.parametrize("line_class", _line_classes(), ids=lambda cls: cls.__name__)
def test_each_renderer_lives_in_the_adapter_module_matching_its_line_classs_module(
    line_class: type[TraceLine],
) -> None:
    feature = line_class.__module__.rsplit(".", 1)[1]
    found = EnglishRendererRegistry.shared().for_line_class(line_class)

    assert type(found).__module__ == f"{RENDERERS}.{feature}"
