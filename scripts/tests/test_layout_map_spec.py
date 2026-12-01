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


def extract_bullet(markdown_text: str, prefix_pattern: str) -> list[str]:
    """Extract each matching Markdown bullet together with any continuation lines."""
    rx = re.compile(prefix_pattern, re.IGNORECASE)
    lines = markdown_text.splitlines()
    found: list[str] = []
    i = 0
    while i < len(lines):
        if rx.match(lines[i].strip()):
            block = [lines[i].strip()]
            i += 1
            while i < len(lines):
                nxt = lines[i]
                nxt_s = nxt.strip()
                if not nxt_s or nxt_s.startswith("#") or re.match(r"^(?:[-*]|\d+\.)\s+", nxt_s):
                    break
                block.append(nxt_s)
                i += 1
            found.append(" ".join(block))
        else:
            i += 1
    return found


def parse_markdown_tables(section_text: str) -> list[list[dict[str, str]]]:
    tables: list[list[dict[str, str]]] = []
    lines = section_text.splitlines()
    i = 0
    while i < len(lines):
        if lines[i].lstrip().startswith("|") and i + 1 < len(lines) and re.match(r"^\s*\|[\s:|-]+\|\s*$", lines[i + 1]):
            headers = [c.strip() for c in lines[i].strip().strip("|").split("|")]
            rows: list[dict[str, str]] = []
            i += 2
            while i < len(lines) and lines[i].lstrip().startswith("|"):
                cells = [c.strip().strip("`") for c in lines[i].strip().strip("|").split("|")]
                if len(cells) == len(headers):
                    rows.append(dict(zip(headers, cells)))
                i += 1
            tables.append(rows)
        else:
            i += 1
    return tables


def check_shortcut_collisions(bindings: list[dict[str, str]]) -> list[str]:
    """Check collision rules from ## Scopes:
    - global bindings: unique per (Context, Profile, Shortcut), except Tools sharing the same Group.
    - dialog bindings: unique per (Context, Profile, Dialog id, Shortcut).
    """
    global_seen: dict[tuple[str, str, str], list[dict[str, str]]] = {}
    dialog_seen: dict[tuple[str, str, str, str], list[dict[str, str]]] = {}
    errors: list[str] = []

    for row in bindings:
        shortcut = row.get("Shortcut", "null")
        if not shortcut or shortcut == "null":
            continue
        ctx = row["Context"]
        profile = row["Profile"]
        scope = row["Scope"]
        if scope == "global":
            key = (ctx, profile, shortcut)
            prev = global_seen.setdefault(key, [])
            for other in prev:
                same_tool_group = (
                    row["Part"] == "Tools"
                    and other["Part"] == "Tools"
                    and row.get("Group") == other.get("Group")
                )
                if not same_tool_group and row["Our id"] != other["Our id"]:
                    errors.append(f"global collision {key}: {other['Our id']} vs {row['Our id']}")
            prev.append(row)
        elif scope.startswith("dialog:"):
            dlg_id = scope.split(":", 1)[1]
            dkey = (ctx, profile, dlg_id, shortcut)
            prev = dialog_seen.setdefault(dkey, [])
            for other in prev:
                if row["Our id"] != other["Our id"]:
                    errors.append(f"dialog collision {dkey}: {other['Our id']} vs {row['Our id']}")
            prev.append(row)
        else:
            errors.append(f"invalid Scope {scope!r} for {row['Our id']}")
    return errors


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

    def test_single_source_of_truth_for_shortcut_collision_scope(self) -> None:
        # The entire "For parts without visual separators:" block up to "## Scopes:" MUST match
        # the exact two-bullet delegation block so nothing (continuation lines, indented paragraphs
        # after blank lines, extra bullets, or prose notes) can restate a conflicting collision rule.
        m = re.search(
            r"For parts without visual separators:\n(.*?)\n## Scopes:",
            self.readme,
            flags=re.DOTALL,
        )
        self.assertIsNotNone(m, "missing 'For parts without visual separators:' .. '## Scopes:' block")
        assert m is not None
        self.assertEqual(
            m.group(1).strip(),
            "\n".join([
                "- **Terminology:** `own` Isotone terms append in a dedicated `Isotone-only terms` table with `Ref term = null` and `Notes` naming the closest domain concept.",
                "- **Shortcuts:** `own` shortcuts append in the profile's table with `Ref order = null` and obey the single collision-scope rule in **Scopes** below.",
            ]),
        )

        # The single authoritative rule in ## Scopes must define both global and dialog-local scopes.
        scope_bullets = extract_bullet(self.readme, r"^-\s+\*\*Shortcut Profiles, Dialog Scope, and Tool-Group Cycling:\*\*")
        self.assertEqual(len(scope_bullets), 1)
        rule = scope_bullets[0]
        self.assertIn("`(Context, Profile)`", rule)
        self.assertIn("`(Context, Profile, Dialog id)`", rule)
        self.assertIn("`Scope = global`", rule)
        self.assertIn("`Scope = dialog:<Dialog id>`", rule)

        # Downstream §2 checker contract must match both scopes.
        self.assertIn("`(Context, Profile)`", self.todo13)
        self.assertIn("`(Context, Profile, Dialog id)`", self.todo13)
        self.assertIn("`Scope = dialog:<Dialog id>`", self.todo13)

    def test_parsed_canonical_tables_and_dialog_override_collision_semantics(self) -> None:
        # Parse actual Part 7 Shortcuts example rows from README.md.
        part7 = self.readme.split("### 7. Shortcuts", 1)[1].split("## Recorded defaults", 1)[0]
        tables = parse_markdown_tables(part7)
        self.assertEqual(len(tables), 1)
        p7_rows = tables[0]
        self.assertTrue(any(r.get("Scope") == "dialog:dlg.new_document" and r.get("Profile") == "coreldraw" for r in p7_rows))

        bindings = [
            {"Context": r["Context"], "Profile": r["Profile"], "Scope": r["Scope"], "Part": "Shortcuts", "Our id": r["Our id"], "Shortcut": r["Shortcut"]}
            for r in p7_rows
        ]
        # Adding an independent CorelDRAW dialog override with the same Alt+W must succeed.
        bindings.append({
            "Context": "default", "Profile": "coreldraw", "Scope": "dialog:dlg.text_wrap",
            "Part": "Shortcuts", "Our id": "dlg.wrap.width", "Shortcut": "Alt+W",
        })
        self.assertEqual(check_shortcut_collisions(bindings), [])

        # Adding a second control in the SAME dialog with Alt+W in coreldraw must collide.
        same_dialog_conflict = bindings + [{
            "Context": "default", "Profile": "coreldraw", "Scope": "dialog:dlg.new_document",
            "Part": "Shortcuts", "Our id": "dlg.new.weight", "Shortcut": "Alt+W",
        }]
        self.assertEqual(len(check_shortcut_collisions(same_dialog_conflict)), 1)

        # Same-group tools sharing M succeed; cross-group tools sharing M collide.
        tools = [
            {"Context": "default", "Profile": "default", "Scope": "global", "Part": "Tools", "Group": "Marquee", "Our id": "tool.marquee_rect", "Shortcut": "M"},
            {"Context": "default", "Profile": "default", "Scope": "global", "Part": "Tools", "Group": "Marquee", "Our id": "tool.marquee_ellipse", "Shortcut": "M"},
        ]
        self.assertEqual(check_shortcut_collisions(tools), [])
        cross_group = tools + [
            {"Context": "default", "Profile": "default", "Scope": "global", "Part": "Tools", "Group": "Shape", "Our id": "tool.rectangle", "Shortcut": "M"},
        ]
        self.assertGreaterEqual(len(check_shortcut_collisions(cross_group)), 1)

    def test_both_omission_definitions_exist_and_require_operator_decision_or_backlog(self) -> None:
        # Match both definitions regardless of backtick vs bold formatting and assert exact count = 1 each.
        omitted_defs = extract_bullet(self.readme, r"^-\s+(?:`|\*\*)omitted(?:`|\*\*)\s*:")
        removed_defs = extract_bullet(self.readme, r"^-\s+(?:`|\*\*)removed-in-<ver>(?:`|\*\*)\s*:")
        self.assertEqual(len(omitted_defs), 1, f"expected 1 omitted definition, found {omitted_defs}")
        self.assertEqual(len(removed_defs), 1, f"expected 1 removed-in-<ver> definition, found {removed_defs}")
        for line in omitted_defs + removed_defs:
            self.assertRegex(line, r"operator decision.*backlog entry \(`B-NNN`\)")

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
