from __future__ import annotations

import json
import tempfile
import unittest
from contextlib import redirect_stdout
from copy import deepcopy
from io import StringIO
from pathlib import Path
from xml.etree import ElementTree as ET

from macrofactor_bridge.cli import main
from macrofactor_bridge.config import ConfigError, load_config
from macrofactor_bridge.ooxml import MAIN_NS, WorkbookError, XlsxPackage, file_sha256, make_cell_reference
from macrofactor_bridge.program_output_audit import audit_program_output, inspect_import_contract
from macrofactor_bridge.program_service import build_program_preview, generate_program
from macrofactor_bridge.program_template import inspect_program_template
from tests.test_program_generation import rewrite_zip_member
from tests.test_program_output_audit import change_cell
from tests.xlsx_factory import add_day_header, add_program_name_evidence, write_macrofactor_program_template, write_program_workbook


class ProgramRotationTests(unittest.TestCase):
    weeks = ("Week 1", "Week 2", "Week 3", "Week 4")

    def setUp(self) -> None:
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.template = self.root / "template.xlsx"
        self.coach = self.root / "coach.xlsx"
        self.config_path = self.root / "config.json"
        self.names = ("Press", "Pulldown", "Pendulum Squat", "Leg Press", "Leg Curl")
        write_macrofactor_program_template(self.template, day_row_counts=(3, 2, 2))

    def write_config(self, start=None, *, prescription_source="base") -> None:
        self.config_path.write_text(json.dumps({
            "program": {
                "week_pair_layout": "plan_then_result",
                "prescription_source": prescription_source,
                "preserve_coach_notes": True,
                "resize_template_workouts": True,
                "alternating_week_start": start,
                "defaults": {"rir": 2, "set_type": "standard"},
            },
            "exercises": [
                {"canonical": name, "source_aliases": [name], "coach_aliases": [name]}
                for name in self.names
            ],
        }), encoding="utf-8")
        add_program_name_evidence(self.config_path)

    def write_source(
        self, *, a_style="A week: Pause at the bottom", b_style="b WEEK Move 2",
        planned="Weekly note must stay out of exercise notes",
    ) -> None:
        cells = {}
        merges = []
        rows = zip((6, 7, 11, 12, 13), self.names,
                   ("Straight Sets", "Straight Sets", a_style, b_style, "Straight Sets"))
        for header, day in ((5, "Day 1"), (10, "Day 2")):
            add_day_header(cells, row=header, day=day)
            cells.update({f"N{header}": "Week 3", f"P{header}": "Week 4"})
            merges.extend(f"{plan}{header}:{result}{header}"
                          for plan, result in (("J", "K"), ("L", "M"), ("N", "O"), ("P", "Q")))
        for row, name, style in rows:
            cells.update({f"D{row}": style, f"E{row}": name, f"F{row}": 3,
                          f"G{row}": "8-10", f"H{row}": "90 sec"})
        cells["J11"] = planned
        cells["K11"] = "A Week in a completed-result cell"
        write_program_workbook(self.coach, sheet_name="Program", cells=cells, merges=tuple(merges))

    def preview(self, weeks=None):
        return build_program_preview(
            self.coach, load_config(self.config_path), "Program", "block-1",
            weeks if weeks is not None else self.weeks, template_path=self.template,
        )

    def generate(self, path, weeks=None):
        preview = self.preview(weeks)
        self.assertTrue(preview.generation_safe, preview.blocking_issues)
        return generate_program(preview, self.template, path)

    def test_both_starting_sides_generate_four_native_tables_with_shared_exercises(self):
        self.write_source()
        hashes = file_sha256(self.coach), file_sha256(self.template)
        for start, sides in (("A", "ABAB"), ("B", "BABA")):
            with self.subTest(start=start):
                self.write_config(start)
                output = self.root / f"start-{start}.xlsx"
                report = self.generate(output)
                self.assertEqual("".join(c.alternating_side for c in report.program.cycles), sides)
                self.assertTrue(report.validation["output_audit"]["passed"])
                schema = inspect_program_template(output, allow_explicit_cycles=True)
                snapshot = XlsxPackage(output).sheet_snapshot(schema.sheet_name)
                for number, (table, side) in enumerate(zip(schema.cycle_tables, sides, strict=True), 1):
                    def value(row, column):
                        return snapshot.cells[make_cell_reference(row, column)].value
                    self.assertEqual(value(table.header_row, schema.day_column), f"Cycle {number}")
                    upper, legs = table.days
                    self.assertEqual(tuple(value(row, schema.skipped_column) for row in upper.rows), ("No", "No"))
                    self.assertEqual(tuple(value(row, schema.exercise_column) for row in legs.rows), self.names[2:])
                    self.assertEqual(tuple(value(row, schema.skipped_column) for row in legs.rows),
                                     ("No", "Yes", "No") if side == "A" else ("Yes", "No", "No"))
                    self.assertEqual(tuple(value(row, schema.notes_column) for row in legs.rows),
                                     ("Pause at the bottom", None, None))
                self.assertEqual(hashes, (file_sha256(self.coach), file_sha256(self.template)))
        self.assertNotEqual(inspect_import_contract(self.root / "start-A.xlsx"),
                            inspect_import_contract(self.root / "start-B.xlsx"))

    def test_cli_override_for_one_cycle_starts_with_b_and_keeps_a_rows_skipped(self):
        self.write_source()
        self.write_config("A")
        output = self.root / "one-cycle.xlsx"
        stdout = StringIO()
        with redirect_stdout(stdout):
            status = main([
                "program-generate", "--workbook", str(self.coach), "--config", str(self.config_path),
                "--template", str(self.template), "--sheet", "Program", "--block", "block-1",
                "--week", "Week 3", "--alternating-week-start", "B", "--output", str(output),
            ])
        self.assertEqual(status, 0, stdout.getvalue())
        self.assertIn("A/B workout rotation: B", stdout.getvalue())
        family = inspect_import_contract(output)["family"]
        self.assertEqual(family["cycle_count"], 1)
        self.assertEqual(family["skipped_exercise_positions"], [[[], [1]]])

    def test_invalid_or_disabled_rotation(self):
        self.write_source(b_style="Straight Sets")
        self.write_config("B")
        self.assertIn("incomplete_alternating_workout", {i.code for i in self.preview().blocking_issues})
        self.write_source(a_style="Straight Sets", b_style="Straight Sets", planned="A Week in a weekly plan cell")
        self.assertIn("no_alternating_workout", {i.code for i in self.preview().blocking_issues})
        self.write_source()
        self.write_config()
        output = self.root / "ordinary.xlsx"
        self.generate(output)
        self.assertEqual(len(inspect_program_template(output).cycle_tables), 1)
        self.assertNotIn("skipped_exercise_positions", inspect_import_contract(output)["family"])
        self.write_config("C")
        with self.assertRaisesRegex(ConfigError, "program.alternating_week_start"):
            load_config(self.config_path)

    def test_audit_detects_later_cycle_tampering_and_checks_per_cycle_prescriptions(self):
        self.write_source(planned="3 x 8-10 @ 1 RIR, 90 sec rest")
        self.write_config("B", prescription_source="selected_week")
        output = self.root / "audit.xlsx"
        report = self.generate(output)
        schema = inspect_program_template(output, allow_explicit_cycles=True)
        a_rows = [table.days[1].rows[0] for table in schema.cycle_tables]
        snapshot = XlsxPackage(output).sheet_snapshot(schema.sheet_name)
        self.assertEqual([
            snapshot.cells[make_cell_reference(row, schema.sets[0].rir)].value for row in a_rows
        ], [1, 2, 2, 2])
        reference = make_cell_reference(a_rows[2], schema.skipped_column)
        change_cell(output, reference, "No")
        audit = audit_program_output(report.program, output, self.template)
        self.assertFalse(audit.passed)
        self.assertTrue(any(f"{reference}: skipped flag" in error for error in audit.errors), audit.errors)

    def test_duplicate_worksheet_coordinates_fail_template_and_later_cycle_validation(self):
        self.write_source()
        self.write_config("B")
        namespace = f"{{{MAIN_NS}}}"

        def duplicate_coordinate(data, row_number, kind):
            root = ET.fromstring(data)
            sheet_data = root.find(namespace + "sheetData")
            row = next(row for row in sheet_data if row.get("r") == str(row_number))
            if kind == "row":
                sheet_data.append(deepcopy(row))
            else:
                cell = next(cell for cell in row if cell.get("r") == f"B{row_number}")
                row.append(deepcopy(cell))
            return ET.tostring(root)

        for kind in ("cell", "row"):
            with self.subTest(kind=kind):
                output = self.root / f"duplicate-{kind}-output.xlsx"
                report = self.generate(output)
                schema = inspect_program_template(output, allow_explicit_cycles=True)
                row = schema.cycle_tables[1].days[0].rows[0]
                rewrite_zip_member(output, schema.sheet_path, lambda data: duplicate_coordinate(data, row, kind))
                result = audit_program_output(report.program, output, self.template)
                self.assertFalse(result.passed, f"Duplicate {kind} in Cycle 2 passed the audit")
                self.assertIn(f"duplicate worksheet {kind}", result.errors[0])

                invalid_template = self.root / f"duplicate-{kind}-template.xlsx"
                invalid_template.write_bytes(self.template.read_bytes())
                rewrite_zip_member(invalid_template, schema.sheet_path, lambda data: duplicate_coordinate(data, 4, kind))
                with self.assertRaisesRegex(WorkbookError, f"duplicate worksheet {kind}"):
                    inspect_program_template(invalid_template)
