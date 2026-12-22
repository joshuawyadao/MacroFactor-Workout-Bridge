"""Check the short paths from contributor entry points to safety guidance."""

import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
# PR descriptions render outside the source tree. Check their published links
# against this revision locally without requesting the public page.
MAIN = "https://github.com/joshuawyadao/MacroFactor-Workout-Bridge/blob/main/"


class ProjectGuideTests(unittest.TestCase):
    def assert_guide_link(self, origin: str, link: str) -> None:
        page = ROOT / origin
        links = re.findall(r"\]\(([^)]+)\)", page.read_text(encoding="utf-8"))
        self.assertIn(link, links, origin)
        path, _, fragment = link.removeprefix(MAIN).partition("#")
        destination = (ROOT if link.startswith(MAIN) else page.parent) / path
        self.assertTrue(destination.is_file(), f"{origin} links to missing {path}")
        if fragment:
            # The required sections use simple, unique word headings.
            headings = re.findall(
                r"^#{1,6} (.+)$", destination.read_text(encoding="utf-8"), re.MULTILINE
            )
            self.assertIn(fragment, [h.lower().replace(" ", "-") for h in headings], link)

    def test_readme_and_agent_guide_share_durable_context(self):
        for origin in ("README.md", "AGENTS.md"):
            for guide in ("Status.md", "Architecture.md", "Decisions.md"):
                with self.subTest(origin=origin, guide=guide):
                    self.assert_guide_link(origin, f"docs/{guide}")

    def test_reviewers_can_reach_verification_and_recovery(self):
        for origin, prefix in (
            ("CONTRIBUTING.md", ""),
            ("AGENTS.md", ""),
            (".github/pull_request_template.md", MAIN),
        ):
            for section in ("verification", "recovery"):
                with self.subTest(origin=origin, section=section):
                    self.assert_guide_link(origin, f"{prefix}docs/Development.md#{section}")

    def test_workbook_and_design_checks_are_discoverable(self):
        self.assert_guide_link("README.md", "AGENTS.md")
        self.assert_guide_link("AGENTS.md", "docs/Development.md#workbook-safety")
        self.assert_guide_link("docs/Architecture.md", "Desktop-Guide.md#desktop-design")
        self.assert_guide_link("docs/README.md", "../AGENTS.md")
