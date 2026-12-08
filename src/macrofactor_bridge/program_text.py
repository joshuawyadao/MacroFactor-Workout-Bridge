"""Conservative presentation cleanup for exported MacroFactor exercise notes.

The source workbook and parser provenance remain verbatim.  This module only
formats the separate note strings that are written to a generated program.
"""
from __future__ import annotations

import re
from collections.abc import Iterable

from .program_models import CyclePrescription, PrescriptionField


_ALTERNATING_STYLE = re.compile(r"^([AB])\s+weeks?\b", re.IGNORECASE)
_ALTERNATING_POSITION = re.compile(r"(?:compound|move\s*\d+|m\d+)", re.IGNORECASE)


def alternating_style_side(style: str) -> str | None:
    match = _ALTERNATING_STYLE.match(style)
    return match[1].upper() if match else None


_SPELLING_CORRECTIONS = {
    "coutn": "count",
    "convenitonal": "conventional",
    "dumbell": "dumbbell",
    "gased": "gassed",
    "movmement": "movement",
    "parrallell": "parallel",
    "pressdiwn": "pressdown",
    "thorugh": "through",
    "weigth": "weight",
    "weighte": "weighted",
    "zottiman": "zottman",
}

_ABBREVIATIONS = (
    (re.compile(r"\bb\.?\s*s\.?\s*s\.?(?=\s|\(|$)", re.IGNORECASE), "BSS"),
    (re.compile(r"\bamrap\b", re.IGNORECASE), "AMRAP"),
    (re.compile(r"\bghd\b", re.IGNORECASE), "GHD"),
    (re.compile(r"\brir\b", re.IGNORECASE), "RIR"),
    (re.compile(r"\brpe\b", re.IGNORECASE), "RPE"),
    (re.compile(r"\brom\b", re.IGNORECASE), "ROM"),
)

_PHRASE_CORRECTIONS = (
    (re.compile(r"\bchest supported\b", re.IGNORECASE), "chest-supported"),
    (re.compile(r"\bpec dec\b", re.IGNORECASE), "pec deck"),
    (re.compile(r"\bpull down\b", re.IGNORECASE), "pulldown"),
    (re.compile(r"\bsit up\b", re.IGNORECASE), "sit-up"),
    (re.compile(r"\btricep\b", re.IGNORECASE), "triceps"),
)


def _match_case(source: str, replacement: str) -> str:
    if source.isupper():
        return replacement.upper()
    if source[:1].isupper():
        return replacement.capitalize()
    return replacement


def _correct_known_words(text: str) -> str:
    def replace(match: re.Match[str]) -> str:
        replacement = _SPELLING_CORRECTIONS[match.group(0).lower()]
        return _match_case(match.group(0), replacement)

    pattern = r"\b(?:" + "|".join(map(re.escape, _SPELLING_CORRECTIONS)) + r")\b"
    return re.sub(pattern, replace, text, flags=re.IGNORECASE)


def clean_program_note(text: str) -> str:
    """Apply only reviewed, non-semantic spelling and punctuation repairs."""
    cleaned = re.sub(r"\s+", " ", text).strip()
    if not cleaned or re.fullmatch(r"https?://\S+", cleaned, re.IGNORECASE):
        return cleaned
    cleaned = _correct_known_words(cleaned)
    for pattern, replacement in _ABBREVIATIONS:
        cleaned = pattern.sub(replacement, cleaned)
    for pattern, replacement in _PHRASE_CORRECTIONS:
        cleaned = pattern.sub(
            lambda match: _match_case(match.group(0), replacement), cleaned
        )
    cleaned = re.sub(r"\b(\d+(?:-\d+)?)\s+degree\b", r"\1 degrees", cleaned,
                     flags=re.IGNORECASE)
    cleaned = re.sub(r"\b(\d+)\s+count negative\b", r"\1-count negative", cleaned,
                     flags=re.IGNORECASE)
    first_letter = re.search(r"[A-Za-z]", cleaned)
    if first_letter:
        index = first_letter.start()
        cleaned = cleaned[:index] + cleaned[index].upper() + cleaned[index + 1:]
    cleaned = re.sub(
        r"([.!?]\s+|:\s+)([a-z])",
        lambda match: match.group(1) + match.group(2).upper(),
        cleaned,
    )
    if cleaned.count("(") > cleaned.count(")"):
        cleaned += ")" * (cleaned.count("(") - cleaned.count(")"))
    if cleaned and re.search(r"[A-Za-z0-9)]$", cleaned):
        cleaned += "."
    return cleaned


def prepare_program_notes(notes: Iterable[str], policy: str) -> tuple[str, ...]:
    """Return stable, de-duplicated presentation notes under the chosen policy."""
    if policy == "verbatim":
        return tuple(dict.fromkeys(notes))
    if policy != "conservative":
        raise ValueError(f"Unsupported program note-text policy: {policy}")
    return tuple(dict.fromkeys(
        cleaned for note in notes if (cleaned := clean_program_note(note))
    ))


_NUMBER_RANGE = r"(?P<low>\d+)(?:\s*(?:[-–—]|to)\s*(?P<high>\d+))?"
_PER_SIDE = r"(?P<side>\s*(?:(?:ea\.?|each)(?:\s*(?:leg|side))?|per\s+(?:leg|side)))?"
_COUNT_CLAUSE = re.compile(
    rf"{_NUMBER_RANGE}(?:\s+(?:working\s+)?sets?(?:\s+working)?)?{_PER_SIDE}", re.I,
)
_REP_CLAUSE = re.compile(
    rf"(?:(?P<start>start|aim for)\s+)?"
    rf"(?:(?P<intro>(?:(?:medium|higher|lower)\s+)?(?:rep\s+)?range(?:\s+is)?)\s+)?"
    rf"{_NUMBER_RANGE}(?:\s+(?P<unit>reps?(?:\s+range)?|range))?{_PER_SIDE}"
    r"(?:\s+(?:again|here))?(?:\s+and\s+(?P<cue>.+))?", re.I,
)
_RIR_CLAUSE = re.compile(
    rf"(?:(?P<prefix>rir)\s*:?\s*)?{_NUMBER_RANGE}(?:\s*(?P<unit>rir|reps?\s+in\s+reserve))?"
    r"(?:\s+(?:per|each)\s+set)?", re.I,
)
_TIME_UNIT = r"(?P<unit>s|sec(?:ond)?s?|m|min(?:ute)?s?)"
_DURATION_CLAUSE = re.compile(rf"(?P<low>\d+)\s*{_TIME_UNIT}{_PER_SIDE}", re.I)
_REST_CLAUSE = re.compile(
    rf"{_NUMBER_RANGE}\s*{_TIME_UNIT}(?:\s+(?P<label>rest))?(?:\s+max|\s*\(timed\))?",
    re.I,
)
_RANGE_INTRO = re.compile(
    r"\b((?:(?:medium|higher|lower)\s+)?(?:rep\s+)?range(?:\s+is)?)[\s,:]*\(?\s*(?=\d)", re.I,
)
_REP_SEPARATOR = re.compile(
    r"\s*(?:[,;()]|(?<=rir):(?=\s*[a-z])|(?<=each set):|(?<=per set):)\s*", re.I,
)
_TARGET_CONJUNCTION = re.compile(r"\s+and\s+", re.I)
_SCOPED_TARGET_CUE = re.compile(
    r"^(?:(?:only|except|if|unless|when|until|before|after)\b|timed$"
    r"|(?:(?:on|for)\s+)?(?:the\s+)?(?:first|last|final|top|working|warm[ -]?up|back[ -]?off)"
    r"\s+(?:\d+\s+)?sets?\b"
    r"|(?:(?:on|for)\s+)?(?:the\s+)?sets?\s+(?:#\s*)?\d+\b)", re.I,
)


def _bounds(match: re.Match[str]) -> tuple[int, int]:
    low = int(match["low"])
    return low, int(match["high"]) if match["high"] else low


def _in_range(value: int | str | None, bounds: tuple[int, int]) -> bool:
    low, high = bounds
    return type(value) is int and low <= value <= high


def _count_note(raw: str, field: PrescriptionField) -> str | None:
    match = _COUNT_CLAUSE.fullmatch(raw)
    if match is not None and (
        _in_range(field.value, _bounds(match))
        or field.value is not None and field.source in {
            "config_reviewed_override", "config_program_expansion",
        } and field.raw_text == raw
    ):
        return "Sets are per side." if match["side"] else None
    return f"Sets: {raw}"


def _rir_match(clause: str) -> re.Match[str] | None:
    match = _RIR_CLAUSE.fullmatch(clause)
    return match if match and (match["prefix"] or match["unit"]) else None


def _rep_clause_spans(text: str) -> list[tuple[int, int]]:
    boundaries = [(separator.start(), separator.end()) for separator in _REP_SEPARATOR.finditer(text)]
    clauses = []
    start = 0
    for stop, next_start in (*boundaries, (len(text), len(text))):
        clause = text[start:stop]
        if conjunction := _TARGET_CONJUNCTION.search(clause):
            first, second = clause[:conjunction.start()], clause[conjunction.end():]
            if (_rir_match(first) and _REP_CLAUSE.fullmatch(second)
                    or _REP_CLAUSE.fullmatch(first) and _rir_match(second)):
                clauses.extend(((start, start + conjunction.start()), (start + conjunction.end(), stop)))
            else:
                clauses.append((start, stop))
        elif clause:
            clauses.append((start, stop))
        start = next_start
    return clauses


def _trim_cut_boundaries(text: str) -> str:
    separators = " \t\r\n,;:"
    text = text.lstrip(separators + ")").rstrip(separators + "(")
    text = re.sub(r"^and(?:\s+|$)|\s+and$", "", text, flags=re.I)
    excess = text.count(")") - text.count("(")
    if excess > 0:
        trailing = len(text) - len(text.rstrip(")"))
        text = text[:len(text) - min(excess, trailing)]
    elif excess < 0:
        leading = len(text) - len(text.lstrip("("))
        text = text[min(-excess, leading):]
    if text.startswith("(") and text.endswith(")") and text.count("(") == text.count(")") == 1:
        text = text[1:-1]
    return text.strip(separators)


def _remaining_cues(text: str, cuts: list[tuple[int, int, str | None]]) -> tuple[str, ...]:
    cues = []
    start = 0
    for left, right, replacement in (*cuts, (len(text), len(text), None)):
        if cue := _trim_cut_boundaries(text[start:left]):
            cues.append(cue)
        if replacement:
            cues.append(replacement)
        start = right
    return tuple(cues)


def _rep_notes(
    raw: str, prescription: CyclePrescription, retain_rep_guidance: bool,
) -> tuple[str, ...]:
    duration = prescription.duration_seconds
    timed = _DURATION_CLAUSE.fullmatch(raw)
    if timed and duration and duration.value is not None and duration.raw_text == raw:
        return ("Duration is per side.",) if timed["side"] else ()
    if prescription.set_rep_targets and re.fullmatch(r"\d+(?:\s*,\s*\d+)+", raw):
        ordered = tuple(int(value) for value in raw.split(","))
        targets = tuple((target.minimum.value, target.maximum.value) for target in prescription.set_rep_targets)
        if targets == tuple((value, value) for value in ordered) or all(
            target.minimum.source == "config_reviewed_override" and target.minimum.raw_text == raw
            for target in prescription.set_rep_targets
        ):
            return ()

    note_text = _RANGE_INTRO.sub(r"\1 ", raw)
    spans = _rep_clause_spans(note_text)
    if any(_SCOPED_TARGET_CUE.match(note_text[start:stop]) for start, stop in spans):
        # A uniform target cannot express conditions or which sets it applies to.
        return (f"Reps: {raw}",)
    resolved_reps = prescription.rep_min.value, prescription.rep_max.value
    reviewed_reps = (
        len(spans) == 1 and prescription.rep_min.source == "config_reviewed_override"
        and prescription.rep_min.raw_text == raw
        and all(value is not None for value in resolved_reps)
    )
    cuts: list[tuple[int, int, str | None]] = []
    per_side = False
    after_rir = False
    for index, (start, stop) in enumerate(spans):
        clause = note_text[start:stop]
        rir = _rir_match(clause)
        if rir:
            if _in_range(prescription.rir.value, _bounds(rir)):
                cuts.append((start, stop, None))
            after_rir = True
            continue
        rest = _REST_CLAUSE.fullmatch(clause)
        if rest and rest["label"] and _written_rest(clause, prescription.rest_seconds, rest):
            cuts.append((start, stop, _rest_qualifier(clause)))
            after_rir = False
            continue
        reps = _REP_CLAUSE.fullmatch(clause)
        # Later bare numbers can be loads or other cues. An adjacent RIR
        # clause is a known mixed target format.
        if (reps and (index == 0 or after_rir or any(reps[key] for key in ("start", "intro", "unit", "side")))
                and (_bounds(reps) == resolved_reps or reviewed_reps)):
            cue = reps["cue"]
            if cue and _SCOPED_TARGET_CUE.match(cue):
                return (f"Reps: {raw}",)
            per_side |= bool(reps["side"])
            cut_end = start + reps.start("cue") if cue else stop
            cuts.append((start, cut_end, None))
        after_rir = False
    if cuts:
        remaining = _remaining_cues(note_text, cuts)
        return (*remaining, "Reps are per side.") if per_side else tuple(remaining)
    # A numeric cell with no usable target can be an Excel date serial.
    if raw.isdecimal() and not retain_rep_guidance and resolved_reps == (None, None):
        return ()
    label = "Duration" if timed else "Reps"
    return (f"{label}: {raw}",)


def _written_rest(raw: str, field: PrescriptionField, match: re.Match[str] | None) -> bool:
    if type(field.value) is not int:
        return False
    # The prescription parser also accepts repeated units and configured unitless rests.
    if field.raw_text == raw and field.source.startswith("coach"):
        return True
    if not match:
        return False
    unit = 60 if match["unit"].lower().startswith("m") else 1
    low, high = _bounds(match)
    return _in_range(field.value, (low * unit, high * unit))


def _rest_qualifier(raw: str) -> str | None:
    if re.search(r"\s+max$", raw, re.I):
        return "Rest is a maximum."
    if re.search(r"\(timed\)$", raw, re.I):
        return "Time the rest interval."
    return None


def _rest_note(raw: str, field: PrescriptionField) -> str | None:
    if _written_rest(raw, field, _REST_CLAUSE.fullmatch(raw)):
        return _rest_qualifier(raw)
    return f"Rest: {raw}"


def left_table_row_notes(
    raw: dict[str, str], canonical: str | None, *, mode: str,
    prescription: CyclePrescription, retain_rep_guidance: bool = False,
    remove_rotation_labels: bool = False,
) -> tuple[str, ...]:
    """Keep literal own-row guidance that the resolved program fields do not convey."""
    if mode == "full":
        return tuple(f"Coach {key}: {value}" for key, value in raw.items() if value)
    notes: list[str] = []
    generic_styles = {
        "standard", "standard set", "standard sets", "straight set", "straight sets",
        "myo", "myo set", "myo sets", "superset", "super set", "warmup", "warm up",
    }
    canonical_name = (canonical or "").casefold()
    own_names = {canonical_name}
    for key in ("style", "variation"):
        value = raw.get(key, "")
        if key == "style" and remove_rotation_labels and (match := _ALTERNATING_STYLE.match(value)):
            value = value[match.end():].lstrip(" :-")
            if _ALTERNATING_POSITION.fullmatch(value):
                continue
        name = value.casefold()
        if not value or name in own_names:
            continue
        if key == "style" and (name in generic_styles or f" {name} " in f" {canonical_name} "):
            continue
        if canonical and (qualified := re.fullmatch(rf"{re.escape(canonical)}\s*\((.+)\)", value, re.I)):
            value = qualified[1]
        notes.append(value)
        own_names.add(name)
    if raw.get("sets") and (sets := _count_note(raw["sets"], prescription.set_count)):
        notes.append(sets)
    if raw.get("reps"):
        notes.extend(_rep_notes(raw["reps"], prescription, retain_rep_guidance))
    if raw.get("rest") and (rest := _rest_note(raw["rest"], prescription.rest_seconds)):
        notes.append(rest)
    return tuple(dict.fromkeys(notes))
