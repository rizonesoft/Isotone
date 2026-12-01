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

COLLISION_RULE_RE = re.compile(
    r"(?:collid|collision|uniqueness|unique\s+within|must\s+not\s+(?:bind|share|collide))",
    re.IGNORECASE,
)
SHORTCUT_TOPIC_RE = re.compile(
    r"(?:shortcut|profile|accelerator|mnemonic|binding)",
    re.IGNORECASE,
)
OMISSION_RULE_RE = re.compile(r"^- `(?:omitted|removed-in-<ver>)`:")


def find_unscoped_collision_lines(markdown_text: str) -> list[tuple[int, str]]:
    """Return every prose line that states a shortcut collision/uniqueness rule without both scopes."""
    bad: list[tuple[int, str]] = []
    for lineno, line in enumerate(markdown_text.splitlines(), 1):
        stripped = line.strip()
        if not stripped or stripped.startswith("|") or stripped.startswith("#"):
            continue
        if COLLISION_RULE_RE.search(stripped) and SHORTCUT_TOPIC_RE.search(stripped):
            has_global = "`(Context, Profile)`" in stripped
            has_dialog = "`(Context, Profile, Dialog id)`" in stripped
            lumps_dialog = bool(re.search(r"including\s+dialog|profile-independent", stripped, re.IGNORECASE))
            if not (has_global and has_dialog) or lumps_dialog:
                bad.append((lineno, stripped))
    return bad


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

    def test_every_collision_rule_line_separates_global_and_dialog_scopes(self) -> None:
        # Every prose line in README.md that states a shortcut collision/uniqueness rule
        # must explicitly separate (Context, Profile) global scope from (Context, Profile, Dialog id).
        bad = find_unscoped_collision_lines(self.readme)
        self.assertEqual(bad, [], f"unscoped collision rule lines in README.md: {bad}")

        # Verify the §2 checker contract also names both scopes and Scope = dialog:<Dialog id>.
        self.assertIn("`(Context, Profile)`", self.todo13)
        self.assertIn("`(Context, Profile, Dialog id)`", self.todo13)
        self.assertIn("`Scope = dialog:<Dialog id>`", self.todo13)

    def test_collision_rule_detector_catches_paraphrased_regressions(self) -> None:
        # Prove the class-level detector catches paraphrased unscoped rules even when
        # other lines in the document remain correct.
        mutated = re.sub(
            r"^- \*\*Shortcuts:\*\*.*$",
            "- **Shortcuts:** Every own shortcut must be unique within its context and profile, including dialog overrides.",
            self.readme,
            count=1,
            flags=re.MULTILINE,
        )
        self.assertNotEqual(mutated, self.readme)
        bad = find_unscoped_collision_lines(mutated)
        self.assertEqual(len(bad), 1, f"expected detector to catch mutated placement line, got: {bad}")

        mutated_alt = re.sub(
            r"^- \*\*Shortcuts:\*\*.*$",
            "- **Shortcuts:** `own` shortcuts must not collide with any reference binding in the same `(context, profile)`.",
            self.readme,
            count=1,
            flags=re.MULTILINE,
        )
        bad_alt = find_unscoped_collision_lines(mutated_alt)
        self.assertEqual(len(bad_alt), 1, f"expected detector to catch unscoped collision line, got: {bad_alt}")

    def test_part7_shortcuts_carries_scope_column_and_dialog_override_example(self) -> None:
        part7 = self.readme.split("### 7. Shortcuts", 1)[1]
        self.assertIn("| Context | Profile | Scope |", part7)
        self.assertIn("`dialog:dlg.new_document`", part7)

    def test_every_omission_rule_requires_operator_decision_or_backlog(self) -> None:
        for lineno, line in enumerate(self.readme.splitlines(), 1):
            stripped = line.strip()
            if stripped.startswith("- ") and OMISSION_RULE_RE.search(stripped):
                self.assertRegex(
                    stripped,
                    r"operator decision.*backlog entry \(`B-NNN`\)",
                    f"line {lineno} omission rule lacks operator decision / B-NNN requirement: {stripped}",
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
