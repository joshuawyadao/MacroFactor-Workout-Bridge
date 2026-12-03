from __future__ import annotations

from dataclasses import asdict, dataclass, field
from typing import Any

# Tokens observed in direct Export Program references, not an inferred app catalog.
VERIFIED_PROGRAM_COLORS = ("Orange", "Red")
VERIFIED_PROGRAM_ICONS = ("Chess Pawn", "Rocket")


@dataclass(frozen=True)
class ProgramDefaults:
    rep_min: int | None = None
    rep_max: int | None = None
    rir: int | None = None
    rest_seconds: int | None = None
    set_type: str | None = None


@dataclass(frozen=True)
class ProgramConfig:
    day_label_pattern: str = (
        r"^day\s*(\d+(?:\.\d+)?)(?:\s*(?:[-:]?\s*optional|\(optional\)))?$"
    )
    week_header_pattern: str = r"^week\s*\d+(?:\s*\([^)]*\))?$"
    week_pair_layout: str | None = None
    week_header_coverage_policy: str = "intersection"
    style_header_labels: tuple[str, ...] = ("Style",)
    exercise_header_labels: tuple[str, ...] = ("Variation", "Exercise")
    sets_header_labels: tuple[str, ...] = ("Sets",)
    reps_header_labels: tuple[str, ...] = ("Reps", "Rep Target")
    rest_header_labels: tuple[str, ...] = ("Rest",)
    defaults: ProgramDefaults = field(default_factory=ProgramDefaults)
    variation_header_labels: tuple[str, ...] = ("Variation",)
    sheet_order: str = "left_to_right"
    rest_range_policy: str = "block"
    unitless_rest_policy: str = "block"
    set_count_range_policy: str = "block"
    allow_blank_targets: bool = False
    preserve_coach_notes: bool = False
    exclude_warmups: bool = False
    exclude_cardio: bool = False
    resize_template_workouts: bool = False
    prescription_source: str = "selected_week"
    base_cycle_count: int | None = None
    exclude_empty_days: bool = False
    notes_mode: str = "concise"
    note_text_policy: str = "verbatim"
    notes_source: str = "left_table_row"
    exercise_name_references: tuple[str, ...] = ()
    use_day_designations: bool = False
    minimum_rep_policy: str = "block"
    color: str | None = None
    icon: str | None = None
    alternating_week_start: str | None = None


@dataclass(frozen=True)
class ProgramBlockOption:
    identifier: str
    sheet: str
    start_row: int
    end_row: int
    day_labels: tuple[str, ...]
    week_labels: tuple[str, ...]


@dataclass(frozen=True)
class ProgramCycle:
    label: str
    order: int
    alternating_side: str | None = None


@dataclass(frozen=True)
class PrescriptionField:
    value: int | str | None
    source: str
    source_cell: str | None = None
    raw_text: str | None = None


@dataclass(frozen=True)
class RepTarget:
    minimum: PrescriptionField
    maximum: PrescriptionField


@dataclass(frozen=True)
class BasePrescriptionOverride:
    field: str
    expected: str
    value: str


@dataclass(frozen=True)
class ProgramExpansionExercise:
    canonical: str
    sets: int
    macrofactor_custom: bool = False
    macrofactor_available: bool = True


@dataclass(frozen=True)
class ProgramExpansion:
    expected_variation: str
    expected_sets: str
    exercises: tuple[ProgramExpansionExercise, ...]


@dataclass(frozen=True)
class ExpansionProvenance:
    parent_canonical: str
    child_order: int
    child_count: int
    expected_variation: str
    expected_sets: str
    sets_each: int
    execution: str = "sequential"


@dataclass(frozen=True)
class CyclePrescription:
    cycle: str
    set_count: PrescriptionField
    set_type: PrescriptionField
    rep_min: PrescriptionField
    rep_max: PrescriptionField
    rir: PrescriptionField
    rest_seconds: PrescriptionField
    notes: tuple[str, ...]
    raw_week_text: str | None
    raw_unparsed_text: str | None
    set_types: tuple[PrescriptionField, ...] = ()
    set_rep_targets: tuple[RepTarget, ...] = ()
    duration_seconds: PrescriptionField | None = None
    set_duration_targets: tuple[PrescriptionField, ...] = ()


@dataclass(frozen=True)
class SupersetMembership:
    group: str
    order: int


@dataclass(frozen=True)
class OrderedExercise:
    order: int
    source_row: int
    source_cell: str
    coach_name: str
    macrofactor_name: str | None
    mapping_status: str
    raw_base_fields: dict[str, str]
    prescriptions: tuple[CyclePrescription, ...]
    superset: SupersetMembership | None = None
    excluded: bool = False
    exclusion_reason: str | None = None
    custom_exercise: bool = False
    macrofactor_available: bool = True
    optional: bool = False
    warmup: bool = False
    cardio: bool = False
    expansion: ExpansionProvenance | None = None
    alternating_side: str | None = None


@dataclass(frozen=True)
class WorkoutDay:
    label: str
    order: int
    optional: bool
    exercises: tuple[OrderedExercise, ...]
    designation: str | None = None
    designation_cell: str | None = None
    export_name: str | None = None


@dataclass(frozen=True)
class Program:
    name: str
    cycle_name: str
    cycles: tuple[ProgramCycle, ...]
    days: tuple[WorkoutDay, ...]
    prescription_source: str = "selected_week"
    color: str | None = None
    icon: str | None = None

    @property
    def has_alternating_cycles(self) -> bool:
        return any(cycle.alternating_side is not None for cycle in self.cycles)


@dataclass(frozen=True)
class ProgramIssue:
    severity: str
    code: str
    message: str
    sheet: str
    cell: str | None = None
    day: str | None = None
    exercise: str | None = None
    cycle: str | None = None
    raw_text: str | None = None


@dataclass(frozen=True)
class ProgramParseResult:
    program: Program
    issues: tuple[ProgramIssue, ...]
    skipped_items: tuple[dict[str, Any], ...]


@dataclass
class ProgramPreviewReport:
    input_workbook: str
    sheet: str
    block: str
    included_weeks: tuple[str, ...]
    program: Program | None = None
    issues: list[ProgramIssue] = field(default_factory=list)
    skipped_items: list[dict[str, Any]] = field(default_factory=list)
    source_hash_before: str | None = None
    source_hash_after: str | None = None
    template_workbook: str | None = None
    template_hash: str | None = None
    template_hash_after: str | None = None
    template_schema_verified: bool = False
    resize_template_workouts: bool = False
    manual_import_verified: bool = False
    generation_safe: bool = False
    output_file: str | None = None
    output_hash: str | None = None
    validation: dict[str, Any] = field(default_factory=dict)
    exercise_name_verification: dict[str, Any] = field(default_factory=dict)
    exercise_name_reference_hashes: dict[str, str] = field(default_factory=dict)

    @property
    def blocking_issues(self) -> tuple[ProgramIssue, ...]:
        return tuple(issue for issue in self.issues if issue.severity == "blocking")

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
