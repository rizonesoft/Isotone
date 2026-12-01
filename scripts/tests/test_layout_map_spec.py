from __future__ import annotations

import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
README = ROOT / "docs" / "design" / "layout-maps" / "README.md"
GLOSSARY = ROOT / "docs" / "design" / "layout-maps" / "glossary.md"
TODO_13 = ROOT / "todo" / "01-core" / "TODO-13-isotone-layout-maps.md"
SOURCES = {
    "PS-": ROOT / "docs" / "parity" / "sources" / "photoshop-27.10.md",
    "AI-": ROOT / "docs" / "parity" / "sources" / "illustrator-30.8.md",
    "LR-": ROOT / "docs" / "parity" / "sources" / "lightroom-classic-15.5.1.md",
}


class LayoutMapSpecContractTests(unittest.TestCase):
    def setUp(self) -> None:
        self.readme = README.read_text(encoding="utf-8")
        self.glossary = GLOSSARY.read_text(encoding="utf-8")
        self.todo13 = TODO_13.read_text(encoding="utf-8")

    def test_all_seven_parts_present(self) -> None:
        for heading in (
            "### 1. Menus",
            "### 2. Tools",
            "### 3. Options bar",
            "### 4. Panels",
            "### 5. Dialogs",
            "### 6. Terminology",
            "### 7. Shortcuts",
        ):
            self.assertIn(heading, self.readme)

    def test_collision_scope_separates_global_and_dialog_everywhere(self) -> None:
        # Regression for the class of twice-reopened collision-scope contradictions:
        # no rule may impose an unscoped (context, profile) collision check on dialog overrides.
        self.assertNotRegex(
            self.readme,
            r"must not collide with any reference binding in the same `\(context, profile\)`",
        )
        self.assertNotIn("profile-independent", self.readme)
        # Both global and dialog-local scopes must be present in README and §2 checker contract.
        self.assertIn("`(Context, Profile)`", self.readme)
        self.assertIn("`(Context, Profile, Dialog id)`", self.readme)
        self.assertIn("`Scope = dialog:<Dialog id>`", self.readme)
        self.assertIn("`(Context, Profile)`", self.todo13)
        self.assertIn("`(Context, Profile, Dialog id)`", self.todo13)
        self.assertIn("`Scope = dialog:<Dialog id>`", self.todo13)

    def test_part7_shortcuts_carries_scope_column_and_dialog_override_example(self) -> None:
        part7 = self.readme.split("### 7. Shortcuts", 1)[1]
        self.assertIn("| Context | Profile | Scope |", part7)
        self.assertIn("`dialog:dlg.new_document`", part7)

    def test_omitted_and_removed_rules_require_operator_decision_or_backlog(self) -> None:
        self.assertNotIn("citing the parity catalog decision", self.readme)
        self.assertRegex(
            self.readme,
            r"`removed-in-<ver>`:.*operator decision or backlog entry \(`B-NNN`\)",
        )
        self.assertRegex(
            self.readme,
            r"`omitted`:.*`Notes` MUST cite an operator decision.*or a backlog entry \(`B-NNN`\)",
        )

    def test_all_glossary_refs_and_inventory_ids_in_readme_resolve(self) -> None:
        glossary_ids = set(re.findall(r"`(glossary:[a-z0-9-]+)`", self.glossary))
        readme_glossary_refs = set(re.findall(r"`(glossary:[a-z0-9-]+)`", self.readme))
        self.assertTrue(readme_glossary_refs, "expected at least one glossary reference in README")
        missing_glossary = readme_glossary_refs - glossary_ids
        self.assertEqual(missing_glossary, set(), f"unresolved glossary refs: {missing_glossary}")

        source_texts = {prefix: path.read_text(encoding="utf-8") for prefix, path in SOURCES.items()}
        for inv_id in sorted(set(re.findall(r"`((?:PS-[AB]|AI|LR)-\d{4})`", self.readme))):
            prefix = inv_id[:3]
            self.assertIn(f"| {inv_id} |", source_texts[prefix], f"unknown inventory id {inv_id}")


if __name__ == "__main__":
    unittest.main()
