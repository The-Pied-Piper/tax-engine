"""Take-home pay: the salary less the figures a jurisdiction declares, read off its return.

The service knows no form or figure by name: the jurisdiction's manifest declares where each
figure is read (`TakeHomeFigures`), the computation runs the forms, and the words and unit text
come through a port. The rules (one sheet, one unit, the sums) are the domain's.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from threading import Lock

from tax_engine.application.models.calculation_request import TaxCalculationRequest
from tax_engine.application.models.take_home import (
    Benefit,
    DeductionFigure,
    FormTrace,
    Rate,
    TakeHomeResult,
    TraceEntry,
)
from tax_engine.application.models.take_home_inputs import (
    InputKind,
    TakeHomeInput,
    TakeHomeInputsRequest,
    TakeHomeInputsResult,
)
from tax_engine.application.models.take_home_request import TakeHomeRequest
from tax_engine.application.ports.jurisdiction_source import JurisdictionSource
from tax_engine.application.ports.take_home_text import TakeHomeText
from tax_engine.application.ports.tax_calculation import TaxCalculation
from tax_engine.domain.artifact import Artifact, ArtifactRegistry
from tax_engine.domain.errors import InvalidManifestError, NotFoundError
from tax_engine.domain.jurisdiction_code import JurisdictionCode
from tax_engine.domain.kinds import AmountKind, CountKind
from tax_engine.domain.manifest import Manifest
from tax_engine.domain.take_home import (
    Bound,
    FigureReference,
    Totals,
    rate_unit,
    shared_unit,
)
from tax_engine.domain.trace import TraceLine
from tax_engine.domain.worksheet import Worksheet


class TakeHomeService:
    """Answers a `TakeHomeRequest` for a jurisdiction that declares its take-home figures.

    Implements the `TakeHomeCalculation` port.
    """

    def __init__(
        self,
        jurisdictions: JurisdictionSource,
        computation: TaxCalculation,
        text: TakeHomeText,
    ) -> None:
        """Find declarations in `jurisdictions`, compute with `computation`, word with `text`."""
        self._jurisdictions = jurisdictions
        self._computation = computation
        self._text = text
        self._manifests: dict[tuple[JurisdictionCode, int], Manifest] = {}
        self._lock = Lock()

    def compute(self, request: TakeHomeRequest) -> TakeHomeResult:
        """The take-home answer for `request`.

        Raises NotFoundError when the jurisdiction's manifest for the tax year declares no take-home
        figures, the engine's own errors for an `inputs` name that is not an input of the return or
        a value of the wrong type, and InvalidManifestError when a declared figure is not a decimal,
        its form has not one worksheet, a rate has no unit or the figures taken off do not share one
        unit.
        """
        who = f"{request.jurisdiction} {request.tax_year}"
        manifest = self._manifest(request.jurisdiction, request.tax_year)
        declared = manifest.take_home
        if declared is None:
            raise NotFoundError(f"no take-home figures for jurisdiction {who}")
        kinds = manifest.kinds
        salary = Artifact(kinds.kind(declared.salary), request.salary)
        answers = tuple(Artifact(kinds.kind(name), value) for name, value in request.inputs.items())
        sheets = self._computation.compute(
            TaxCalculationRequest(request.jurisdiction, request.tax_year, (salary, *answers))
        )
        read = [(name, reference.read(sheets, kinds)) for name, reference in declared.figures]
        unit = shared_unit(who, (value for _, value in read))
        totals = Totals.of(request.salary, ((name, value.amount) for name, value in read))
        return TakeHomeResult(
            salary=totals.salary,
            figures=tuple(DeductionFigure(name, value.amount) for name, value in read),
            total_deductions=totals.total_deductions,
            income_tax=totals.income_tax,
            take_home=totals.take_home,
            unit=self._text.unit(unit),
            average_tax_rate=(
                self._rate(who, sheets, kinds, declared.average_tax_rate)
                if request.include_rates
                else None
            ),
            marginal_tax_rate=(
                self._rate(who, sheets, kinds, declared.marginal_tax_rate)
                if request.include_rates
                else None
            ),
            return_benefits=self._benefits(sheets, kinds, declared.return_benefits),
            other_benefits=self._benefits(sheets, kinds, declared.other_benefits),
            trace=self._trace(sheets) if request.include_trace else None,
        )

    def inputs(self, request: TakeHomeInputsRequest) -> TakeHomeInputsResult:
        """Every input of the take-home return for `request`: the salary, then the optional answers.

        Each is listed with the title, line and unit its form declares, the range the manifest
        declares resolved for the tax year, and whether it is optional (the salary is not).
        Raises NotFoundError when the jurisdiction's manifest for the tax year declares no
        take-home figures, and InvalidManifestError when a declared input is neither a count nor an
        amount.
        """
        manifest = self._manifest(request.jurisdiction, request.tax_year)
        declared = manifest.take_home
        if declared is None:
            raise NotFoundError(
                f"no take-home figures for jurisdiction {request.jurisdiction} {request.tax_year}"
            )
        salary = self._input(manifest, declared.salary, None, None, request.tax_year, False)
        listed = (
            self._input(manifest, e.kind, e.minimum, e.maximum, request.tax_year, True)
            for e in declared.inputs
        )
        return TakeHomeInputsResult((salary, *listed))

    def _input(
        self,
        manifest: Manifest,
        name: str,
        minimum: Bound | None,
        maximum: Bound | None,
        tax_year: int,
        optional: bool,
    ) -> TakeHomeInput:
        declaration = manifest.input_declaration(name)
        kind = manifest.kinds.kind(name)
        if isinstance(kind, CountKind):
            shape = InputKind.COUNT
        elif isinstance(kind, AmountKind):
            shape = InputKind.AMOUNT
        else:
            raise InvalidManifestError(
                f"take_home: input {name!r} is neither a count nor an amount"
            )
        if not declaration.title:
            raise InvalidManifestError(f"take_home: input {name!r} has no title")
        unit = None if declaration.unit is None else manifest.units_by_name[declaration.unit]
        return TakeHomeInput(
            name=name,
            title=declaration.title,
            reference=declaration.reference,
            kind=shape,
            unit=None if unit is None else self._text.unit(unit),
            minimum=None if minimum is None else minimum.at(tax_year),
            maximum=None if maximum is None else maximum.at(tax_year),
            optional=optional,
        )

    def _manifest(self, code: JurisdictionCode, tax_year: int) -> Manifest:
        """The manifest that applies to `tax_year` in `code`, cached per jurisdiction and tax year.

        A lock is held for a whole load, so concurrent callers of a cold key wait.
        """
        with self._lock:
            key = (code, tax_year)
            if key not in self._manifests:
                self._manifests[key] = self._jurisdictions.get_jurisdiction(code).manifest_for(
                    tax_year
                )
            return self._manifests[key]

    def _rate(
        self,
        who: str,
        sheets: Mapping[str, Sequence[Worksheet]],
        kinds: ArtifactRegistry,
        reference: FigureReference | None,
    ) -> Rate | None:
        if reference is None:
            return None
        value = reference.read(sheets, kinds)
        return Rate(value.amount, self._text.unit(rate_unit(who, value)))

    def _benefits(
        self,
        sheets: Mapping[str, Sequence[Worksheet]],
        kinds: ArtifactRegistry,
        references: Sequence[FigureReference],
    ) -> tuple[Benefit, ...]:
        read = (reference.read_benefit(sheets, kinds) for reference in references)
        return tuple(
            Benefit(value.title, value.reference, value.amount, self._text.unit(value.unit))
            for value in read
        )

    def _trace(self, sheets: Mapping[str, Sequence[Worksheet]]) -> tuple[FormTrace, ...]:
        return tuple(
            FormTrace(
                form=form,
                name=sheet.form_title or None,
                lines=tuple(self._entry(sheet, line) for line in sheet.trace),
            )
            for form, form_sheets in sheets.items()
            for sheet in form_sheets
        )

    def _entry(self, sheet: Worksheet, line: TraceLine) -> TraceEntry:
        label = line.label
        unit = None if label is None else sheet.unit(label)
        return TraceEntry(
            label=label,
            name=None if label is None else sheet.title(label) or None,
            reference=None if label is None else sheet.reference(label) or None,
            amount=line.amount,
            text=self._text.sentence(line, sheet),
            unit=None if unit is None else self._text.unit(unit),
        )
