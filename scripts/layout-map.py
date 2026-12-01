#!/usr/bin/env python3
"""Validate Isotone layout maps against docs/design/layout-maps/README.md,
glossary.md, and the pinned reference inventories under docs/parity/sources/.

Usage:
  python scripts/layout-map.py [--maps-dir DIR] [--inventory-dir DIR]
                               [--glossary FILE] [--backlog FILE]
                               [--todo-dir DIR] [--repo-root DIR]
  python scripts/layout-map.py --self-test
"""

from __future__ import annotations

import argparse
import ast
import json
import re
import subprocess
import sys
import tempfile
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

PARTS_ORDER = [
    "1. Menus",
    "2. Tools",
    "3. Options bar",
    "4. Panels",
    "5. Dialogs",
    "6. Terminology",
    "7. Shortcuts",
]

PART_SHORT = {
    "1. Menus": "Menus",
    "2. Tools": "Tools",
    "3. Options bar": "Options bar",
    "4. Panels": "Panels",
    "5. Dialogs": "Dialogs",
    "6. Terminology": "Terminology",
    "7. Shortcuts": "Shortcuts",
}

PART_REQUIRED_COLS: dict[str, tuple[str, ...]] = {
    "Menus": (
        "Context", "Ref order", "Order", "Ref path", "Inventory id",
        "Our id", "Our label", "Shortcut", "Status", "Availability",
        "Source", "Baseline note", "Notes",
    ),
    "Tools": (
        "Context", "Group", "Ref order", "Order", "Tool", "Default in group",
        "Inventory id", "Our id", "Our label", "Shortcut", "Shift cycle",
        "Status", "Availability", "Source", "Baseline note", "Notes",
    ),
    "Options bar": (
        "Context", "Tool id", "Ref order", "Order", "Control", "Control kind",
        "Inventory id", "Our id", "Our label", "Default", "Status",
        "Availability", "Source", "Baseline note", "Notes",
    ),
    "Panels": (
        "Context", "Panel", "Dock side", "Column", "Tab group", "Ref order",
        "Order", "Collapsed", "Item kind", "Inventory id", "Our id",
        "Our label", "Shortcut", "Status", "Availability", "Source",
        "Baseline note", "Notes",
    ),
    "Dialogs": (
        "Context", "Dialog id", "Dialog", "Group", "Ref order", "Order",
        "Tab order", "Control", "Control kind", "Inventory id", "Our id",
        "Our label", "Default", "Shortcut", "Button order", "Status",
        "Availability", "Source", "Baseline note", "Notes",
    ),
    "Terminology": (
        "Ref term", "Inventory id", "Our id", "Isotone term", "Status",
        "Availability", "Notes",
    ),
    "Shortcuts": (
        "Context", "Profile", "Scope", "Ref order", "Order", "Shortcut",
        "Inventory id", "Our id", "Action", "Status", "Availability",
        "Source", "Baseline note", "Notes",
    ),
}

VALID_STATUSES = {"same", "renamed", "own", "omitted"}
VALID_DOCK_SIDES = {"left", "right", "top", "bottom", "floating"}
VALID_PANEL_KINDS = {"panel", "footer-button", "panel-menu"}
VALID_YES_NO = {"yes", "no"}

BASELINE_NOTE_RE = re.compile(
    r"^(?:same|(same|moved|renamed|removed|added)-in-([A-Za-z0-9._-]+))$"
)
PLANNED_RE = re.compile(r"^planned:\s*(D\d{2}\s+T\d{2}\s+§\d+)$")
GLOSSARY_REF_RE = re.compile(r"\bglossary:([a-z0-9-]+)\b")
BACKLOG_REF_RE = re.compile(r"\b(B-\d{3})\b")
BACKLOG_ENTRY_RE = re.compile(r"^-\s+\[(B-\d{3})\]\s+")
ANALOG_REF_RE = re.compile(r"analog:([^;)]+)")
OVERRIDES_REF_RE = re.compile(r"overrides:([^;)]+)")
OPERATOR_DECISION_RE = re.compile(r"operator decision\s+\d{4}-\d{2}-\d{2}", re.IGNORECASE)

VALID_KEY_NAMES = {
    "Space", "Enter", "Return", "Tab", "Esc", "Escape", "Backspace", "Delete",
    "Del", "Insert", "Ins", "Home", "End", "PageUp", "PageDown", "Up", "Down",
    "Left", "Right", "Plus", "Minus", "Comma", "Period", "Slash", "Backslash",
    "Semicolon", "Quote", "Backtick", "BracketLeft", "BracketRight",
}
KEY_ALIASES = {
    "Esc": "Escape",
    "Return": "Enter",
    "Del": "Delete",
    "Ins": "Insert",
    "+": "Plus",
    "-": "Minus",
    ",": "Comma",
    ".": "Period",
    "/": "Slash",
    "\\": "Backslash",
    ";": "Semicolon",
    "'": "Quote",
    "`": "Backtick",
    "[": "BracketLeft",
    "]": "BracketRight",
}
FUNC_KEY_RE = re.compile(r"^F(?:[1-9]|1[0-9]|2[0-4])$")
SINGLE_KEY_RE = re.compile(r"^[A-Z0-9\[\]\\;',./`=-]$")
SINGLE_LETTER_RE = re.compile(r"^[A-Z]$")

SURFACE_KINDS = {
    "command", "tool", "tool-option", "dialog", "dialog-option",
    "panel", "panel-option", "preference", "adjustment",
    "filter", "filter-option", "effect",
}

REQUIRED_MAP_SECTIONS = {
    3: "stilus.md",
    4: "gesso.md",
    5: "albumen.md",
}

DEFAULT_PROFILE_BY_APP = {
    "stilus": "illustrator",
    "gesso": "default",
    "albumen": "default",
}

APP_REFERENCE_SPEC: dict[str, tuple[str, str]] = {
    "stilus": ("illustrator", "illustrator-"),
    "gesso": ("photoshop", "photoshop-"),
    "albumen": ("lightroom classic", "lightroom-classic-"),
}

MAIN_MENU_NAMES = (
    "file|edit|image|layer|type|select|filter|effect|object|view|window|help|"
    "plugins|3d|photo|library|develop|metadata|settings|tools|mask|map|book|"
    "slideshow|print|web|presets"
)
MAIN_MENU_PREFIX_RE = re.compile(rf"\b(?:{MAIN_MENU_NAMES})\s*>", re.IGNORECASE)
MAIN_MENU_BAR_RE = re.compile(rf"\b(?:{MAIN_MENU_NAMES}|top-level|main)\s+menu\b", re.IGNORECASE)


@dataclass
class Finding:
    file: str
    line: int
    rule: str
    message: str

    def format(self) -> str:
        return f"{self.file}:{self.line}: {self.rule}: {self.message}"


@dataclass
class GlossaryEntry:
    gid: str
    ref_terms: list[str]
    isotone_terms: list[str]
    apps: set[str]


@dataclass
class GlossaryData:
    renamed: dict[str, GlossaryEntry] = field(default_factory=dict)
    kept_verbatim: list[str] = field(default_factory=list)
    omitted_terms: list[str] = field(default_factory=list)


@dataclass
class InventoryRow:
    inv_id: str
    feature: str
    kind: str
    where: str
    expected_parts: set[str]
    parent_panel: str = ""
    recent_panel: str = ""


@dataclass
class TableRow:
    line: int
    part: str
    table_heading: str
    cells: dict[str, str]


@dataclass
class MapTable:
    line: int
    part: str
    heading: str
    headers: list[str]
    rows: list[TableRow] = field(default_factory=list)


def strip_md(cell: str) -> str:
    s = cell.strip()
    if len(s) >= 2 and s.startswith("`") and s.endswith("`"):
        s = s[1:-1].strip()
    return s


def split_pipe_row(line: str) -> list[str]:
    s = line.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|"):
        s = s[:-1]
    cells: list[str] = []
    cur = ""
    in_code = False
    for ch in s:
        if ch == "`":
            in_code = not in_code
            cur += ch
        elif ch == "|" and not in_code:
            cells.append(cur.strip())
            cur = ""
        else:
            cur += ch
    cells.append(cur.strip())
    return cells


def is_null(val: str) -> bool:
    """Strictly check the repository's literal null value (never --, None, or blank)."""
    return strip_md(val) == "null"


def is_empty_or_null(val: str) -> bool:
    s = strip_md(val)
    return s == "" or s == "null"


def parse_positive_int(val: str) -> int | None:
    s = strip_md(val)
    if re.fullmatch(r"[1-9]\d*", s) and len(s) <= 12:
        try:
            return int(s)
        except ValueError:
            return None
    return None


def parse_version_tuple(ver: str) -> tuple[int, ...] | None:
    nums = re.findall(r"\d+", ver)
    if not nums or any(len(x) > 12 for x in nums):
        return None
    try:
        return tuple(int(x) for x in nums)
    except ValueError:
        return None


def validate_shortcut_syntax(shortcut: str) -> bool:
    """Validate canonical Ctrl+Shift+Alt+<Key> modifier order."""
    s = strip_md(shortcut)
    if s == "null":
        return True
    if not s:
        return False
    if s == "+":
        return True
    if s.endswith("++"):
        parts = s[:-2].split("+") + ["+"]
    else:
        parts = s.split("+")
    if not parts or any(p == "" for p in parts):
        return False
    mods = parts[:-1]
    key = parts[-1]
    order = {"Ctrl": 0, "Shift": 1, "Alt": 2}
    last_rank = -1
    for mod in mods:
        if mod not in order:
            return False
        rank = order[mod]
        if rank <= last_rank:
            return False
        last_rank = rank
    return bool(key in VALID_KEY_NAMES or FUNC_KEY_RE.match(key) or SINGLE_KEY_RE.match(key) or key == "+")


def canonicalize_shortcut(shortcut: str) -> str:
    """Normalize equivalent physical key spellings (e.g. Ctrl+Esc == Ctrl+Escape)."""
    s = strip_md(shortcut)
    if s == "+":
        return "Plus"
    if s.endswith("++"):
        parts = s[:-2].split("+") + ["+"]
    else:
        parts = s.split("+")
    if not parts:
        return s
    key = KEY_ALIASES.get(parts[-1], parts[-1])
    return "+".join(parts[:-1] + [key])


def parse_glossary(path: Path) -> GlossaryData:
    data = GlossaryData()
    if not path.exists():
        return data
    section = 0
    for line in path.read_text(encoding="utf-8").splitlines():
        s = line.strip()
        if s.startswith("## 1."):
            section = 1
            continue
        if s.startswith("## 2."):
            section = 2
            continue
        if s.startswith("## 3."):
            section = 3
            continue
        if s.startswith("## "):
            section = 0
            continue
        if not s.startswith("|") or re.match(r"^\|\s*:?-{3,}", s):
            continue
        cols = [c.strip() for c in split_pipe_row(s)]
        if section == 1 and len(cols) >= 4:
            m = GLOSSARY_REF_RE.search(cols[0])
            if not m:
                continue
            gid = m.group(1)
            ref_terms = [t.strip() for t in re.findall(r"`([^`]+)`", cols[1]) if t.strip()]
            if not ref_terms:
                ref_terms = [t.strip() for t in cols[1].split("/") if t.strip()]
            iso_terms = [t.strip() for t in re.findall(r"`([^`]+)`", cols[2]) if t.strip()]
            if not iso_terms:
                iso_terms = [t.strip() for t in cols[2].split("/") if t.strip()]
            apps = {a.strip().lower() for a in cols[3].split(",") if a.strip()}
            data.renamed[gid] = GlossaryEntry(gid=gid, ref_terms=ref_terms, isotone_terms=iso_terms, apps=apps)
        elif section == 2 and len(cols) >= 1:
            if cols[0].lower() == "term":
                continue
            data.kept_verbatim.extend(t.strip() for t in re.findall(r"`([^`]+)`", cols[0]) if t.strip())
        elif section == 3 and len(cols) >= 1:
            if cols[0].lower() == "reference term":
                continue
            data.omitted_terms.extend(t.strip() for t in re.findall(r"`([^`]+)`", cols[0]) if t.strip())
    return data


def parse_backlog_ids(path: Path) -> set[str]:
    """Parse only live '- [B-NNN]' records under '## Entries' (never retired IDs in History prose)."""
    if not path.exists():
        return set()
    ids: set[str] = set()
    in_entries = False
    for line in path.read_text(encoding="utf-8").splitlines():
        s = line.strip()
        if s == "## Entries":
            in_entries = True
            continue
        if in_entries and s.startswith("## "):
            break
        if in_entries:
            m = BACKLOG_ENTRY_RE.match(s)
            if m:
                ids.add(m.group(1))
    return ids


def parse_todo_sections(todo_dir: Path) -> set[str]:
    refs: set[str] = set()
    if not todo_dir.exists():
        return refs
    for domain_dir in sorted(todo_dir.iterdir()):
        if not domain_dir.is_dir():
            continue
        dm = re.match(r"^(\d{2})-", domain_dir.name)
        if not dm:
            continue
        dom = dm.group(1)
        for todo_file in sorted(domain_dir.glob("TODO-*.md")):
            tm = re.match(r"^TODO-(\d{2})-", todo_file.name)
            if not tm:
                continue
            tnum = tm.group(1)
            for line in todo_file.read_text(encoding="utf-8").splitlines():
                sm = re.match(r"^##\s+(\d+)\.", line)
                if sm:
                    refs.add(f"D{dom} T{tnum} §{sm.group(1)}")
    return refs


def required_maps_from_todo13(todo_dir: Path) -> set[str]:
    """Read the real Implementation Order table of TODO-13 by header column name."""
    todo13 = todo_dir / "01-core" / "TODO-13-isotone-layout-maps.md"
    required: set[str] = set()
    if not todo13.exists():
        return required
    lines = todo13.read_text(encoding="utf-8").splitlines()
    in_order = False
    sec_col: int | None = None
    status_col: int | None = None
    for line in lines:
        s = line.strip()
        if s == "## Implementation Order":
            in_order = True
            sec_col = None
            status_col = None
            continue
        if in_order and s.startswith("## "):
            break
        if not in_order or not s.startswith("|"):
            continue
        if re.match(r"^\|\s*:?-{2,}", s):
            continue
        cols = [strip_md(c) for c in split_pipe_row(s)]
        if sec_col is None or status_col is None:
            lower = [c.lower() for c in cols]
            if "section" in lower and "status" in lower:
                sec_col = lower.index("section")
                status_col = lower.index("status")
            continue
        if len(cols) > max(sec_col, status_col):
            sm = re.fullmatch(r"§(\d{1,6})", cols[sec_col])
            if sm and cols[status_col].lower() == "[x]":
                sec = int(sm.group(1))
                if sec in REQUIRED_MAP_SECTIONS:
                    required.add(REQUIRED_MAP_SECTIONS[sec])
    return required


MAIN_MENU_NAME_SET = set(MAIN_MENU_NAMES.split("|"))


def _where_names_declared_panel(where_lower: str, known_panels: set[str]) -> bool:
    if not known_panels:
        return False
    panel_names = {p for p in known_panels if len(p) >= 4}
    singular_panel_names = {p[:-1] for p in panel_names if p.endswith("s") and len(p) >= 5}
    for alt in re.split(r"\s*;\s*|\s+/\s+|\s+or\s+", where_lower):
        alt = alt.strip()
        if not alt:
            continue
        for p in panel_names:
            if p not in MAIN_MENU_NAME_SET:
                if (
                    alt == p
                    or alt.endswith(f"> {p}")
                    or alt.startswith(f"{p} (")
                    or alt.startswith(f"{p} on ")
                    or re.match(
                        rf"^{re.escape(p)}(?:\s+(?:context\s+menus?|menus?|header|footer|button|buttons|icon|bar|list|options|tab|controls?|popup|dropdown|quick\s+actions)\b|\s*>)",
                        alt,
                    )
                ):
                    return True
            elif re.match(rf"^{re.escape(p)}\s+context\s+menus?\b", alt):
                return True
        for sp in singular_panel_names:
            if re.match(rf"^{re.escape(sp)}\s+context\s+menus?\b", alt):
                return True
    return False


def infer_expected_parts(
    kind: str, where: str, known_panels: set[str] | None = None, parent_panel: str = ""
) -> set[str]:
    """Derive mandatory target part(s). Dialogs/Preferences -> Dialogs; Control panel -> Options bar/Panels; panel-only -> Panels."""
    k = kind.strip().lower()
    w = where.strip().lower()

    if k in ("dialog", "dialog-option", "preference") or "dialog" in w or "preferences" in w:
        return {"Dialogs"}
    if k == "tool":
        return {"Tools"}
    if k == "tool-option":
        return {"Options bar"}
    if k in ("panel", "panel-option", "panel-menu"):
        if "control panel" in w or "options bar" in w or "control bar" in w:
            return {"Options bar", "Panels"}
        return {"Panels"}

    has_control_bar = "control panel" in w or "options bar" in w or "control bar" in w
    has_main_menu = bool(MAIN_MENU_PREFIX_RE.search(w)) or bool(MAIN_MENU_BAR_RE.search(w))
    has_panel = (
        "panel" in w
        or "properties" in w
        or (bool(known_panels) and _where_names_declared_panel(w, known_panels))
        or (
            bool(parent_panel)
            and k in SURFACE_KINDS
            and not has_main_menu
            and "context menu" not in w
            and "toolbar" not in w
            and "tool rail" not in w
            and "shortcuts" not in w
        )
    )
    if has_control_bar and not has_main_menu:
        return {"Options bar", "Panels"} if has_panel else {"Options bar"}
    if has_panel and not has_main_menu:
        return {"Panels"}

    parts: set[str] = set()
    if "toolbar" in w or "tool rail" in w:
        parts.add("Tools")
    if has_control_bar:
        parts.add("Options bar")
    if has_panel:
        parts.add("Panels")
    if "shortcuts" in w:
        parts.add("Shortcuts")
    has_other_menu = "menu" in w and "panel menu" not in w and "context menu" not in w
    if has_main_menu or ((has_other_menu or k in ("command", "adjustment", "filter", "filter-option", "effect")) and not parts):
        parts.add("Menus")
    return parts


def parse_inventory(path: Path) -> dict[str, InventoryRow]:
    rows: dict[str, InventoryRow] = {}
    if not path.exists():
        return rows
    current_heading_norm = ""
    current_panel_ctx = ""
    current_panel_from_match = False
    recent_panel_ctx = ""
    declared_panels: set[str] = set()
    parsed_entries: list[tuple[str, str, str, str, str, str]] = []
    for line in path.read_text(encoding="utf-8").splitlines():
        s = line.strip()
        if s.startswith("##"):
            current_heading_norm = ""
            current_panel_ctx = ""
            current_panel_from_match = False
            recent_panel_ctx = ""
            h_txt = re.sub(r"^#+\s*", "", s).strip()
            h_txt = re.sub(r"^(?:[A-Z]\d{2}\s+|\d+(?:\.\d+)*\.?\s*)", "", h_txt).strip()
            current_heading_norm = re.sub(r"\s+", " ", h_txt).strip().lower()
            # Only single-panel headings (singular 'panel' once, no comma-separated multi-panel list) own the whole section
            if (
                "," not in h_txt
                and len(re.findall(r"\bpanels?\b", h_txt, flags=re.IGNORECASE)) == 1
                and not re.search(r"\bpanels\b", h_txt, flags=re.IGNORECASE)
            ):
                hm = re.match(r"^(.+?)\s+panel\b", h_txt, flags=re.IGNORECASE)
                if hm:
                    current_panel_ctx = re.sub(r"\s+", " ", hm.group(1)).strip().lower()
                    if current_panel_ctx:
                        declared_panels.add(current_panel_ctx)
            continue
        if not s.startswith("|"):
            continue
        cols = [strip_md(c) for c in split_pipe_row(s)]
        if len(cols) < 4:
            continue
        inv_id = cols[0]
        if not re.match(r"^(?:PS-[AB]|AI|LR|CD|AF|GP|AC|IV)-\d{3,5}$", inv_id):
            continue
        feature, kind, where = cols[1], cols[2], cols[3]
        kind_l = kind.lower()
        if kind_l == "panel":
            p_clean = re.sub(r"\s*\([^)]*\)\s*$", "", feature).strip()
            p_clean = re.sub(r"\s+panel$", "", p_clean, flags=re.IGNORECASE).strip()
            p_clean = re.sub(r"\s*\([^)]*\)\s*$", "", p_clean).strip()
            if p_clean:
                recent_panel_ctx = re.sub(r"\s+", " ", p_clean).lower()
                declared_panels.add(recent_panel_ctx)
            else:
                recent_panel_ctx = ""
            # A Kind=='panel' row whose name matches its section heading establishes the owning panel
            # for local subgroups/tabs in that section until another distinct panel is declared.
            if (
                recent_panel_ctx
                and not current_panel_ctx
                and current_heading_norm
                and (
                    current_heading_norm == recent_panel_ctx
                    or current_heading_norm.endswith(f": {recent_panel_ctx}")
                    or recent_panel_ctx.startswith(f"{current_heading_norm} ")
                )
            ):
                current_panel_ctx = recent_panel_ctx
                current_panel_from_match = True
            elif current_panel_from_match and recent_panel_ctx != current_panel_ctx:
                current_panel_ctx = ""
                current_panel_from_match = False
        parsed_entries.append((inv_id, feature, kind_l, where, current_panel_ctx, recent_panel_ctx))
    for inv_id, feature, kind_l, where, parent_p, recent_p in parsed_entries:
        expected = infer_expected_parts(kind_l, where, known_panels=declared_panels, parent_panel=parent_p)
        if kind_l in SURFACE_KINDS or expected:
            if not expected:
                expected = {"Menus", "Tools", "Options bar", "Panels", "Dialogs", "Shortcuts"}
            rows[inv_id] = InventoryRow(
                inv_id=inv_id,
                feature=feature,
                kind=kind_l,
                where=where,
                expected_parts=expected,
                parent_panel=parent_p,
                recent_panel=recent_p,
            )
    return rows


def extract_version_token(text: str) -> str | None:
    m = re.search(r"(\d+\.\d+(?:\.\d+)?)", text)
    return m.group(1) if m else None


def normalize_label(text: str) -> str:
    s = strip_md(text)
    if ">" in s:
        s = s.rsplit(">", 1)[-1]
    s = re.sub(r"\.\.\.$", "", s).strip()
    s = re.sub(r"\s*\([^)]*\)\s*$", "", s).strip()
    return s.lower()


def strip_panel_prefix(panel_name: str, feature: str) -> str:
    """Strip a leading parent-panel prefix ('Panel: X', 'Panel options: X', or 'Panel X') from a panel child feature."""
    pn = panel_name.strip()
    ft = feature.strip()
    if not pn or not ft:
        return ft
    colon_m = re.match(rf"^{re.escape(pn)}[^:]*:\s*(.+)$", ft, flags=re.IGNORECASE)
    if colon_m:
        return colon_m.group(1).strip()
    if ft.lower().startswith(f"{pn.lower()} "):
        return ft[len(pn) + 1 :].strip()
    return ft


CONTAINER_BREADCRUMB_PREFIXES = {
    "window", "library", "develop", "map", "book", "slideshow", "print", "web",
    "file", "edit", "object", "filter", "select", "view", "help", "layer",
    "type", "effect", "image", "application bar",
}
GENERIC_PANEL_WORDS = {"panel", "panels", "menu", "menus", "window", "options"}
NON_PANEL_LOCATION_WORDS = CONTAINER_BREADCRUMB_PREFIXES | GENERIC_PANEL_WORDS | {
    "toolbar", "shortcuts", "dialog", "preferences",
}


def extract_baseline_panel_names(
    where: str,
    feature: str = "",
    parent_panel: str = "",
    recent_panel: str = "",
    known_panels: set[str] | None = None,
) -> set[str]:
    """Extract normalized complete parent panel name(s) from Where, single-panel heading, and fallback context."""
    declared: set[str] = set()
    if known_panels:
        for kp in known_panels:
            kpn = re.sub(r"\s+", " ", kp).strip().lower()
            if kpn and kpn not in GENERIC_PANEL_WORDS:
                declared.add(kpn)
    for ctx_p in (parent_panel, recent_panel):
        ctx_n = re.sub(r"\s+", " ", ctx_p).strip().lower()
        if ctx_n and ctx_n not in GENERIC_PANEL_WORDS:
            declared.add(ctx_n)
    explicit_out: set[str] = set()
    implicit_out: set[str] = set()
    raw = strip_md(where).strip()
    if raw:
        raw_alts: list[str] = []
        for alt in re.split(r"\s*;\s*|\s+/\s+", raw):
            alt = alt.strip()
            if not alt:
                continue
            # Split 'A and B' into separate alternatives when the whole phrase is not a declared panel
            # (keeps '3D and Materials' intact while splitting 'Properties Quick Actions and Contextual Task Bar').
            if " and " in alt.lower() and not re.search(r"\bpanels\b", alt, flags=re.IGNORECASE):
                alt_norm = re.sub(r"\s+", " ", re.sub(r"\s+panels?\b.*$", "", alt, flags=re.IGNORECASE)).strip().lower()
                if alt_norm not in declared:
                    and_parts = [p.strip() for p in re.split(r"\s+and\s+", alt, flags=re.IGNORECASE) if p.strip()]
                    if len(and_parts) >= 2 and any(
                        re.sub(r"\s+", " ", p).strip().lower() in declared
                        or any(re.sub(r"\s+", " ", p).strip().lower().startswith(f"{d} ") for d in declared if len(d) >= 4)
                        for p in and_parts
                    ):
                        raw_alts.extend(and_parts)
                        continue
            raw_alts.append(alt)
        for alt in raw_alts:
            crumbs = [c.strip() for c in alt.split(">") if c.strip()]
            if not crumbs:
                continue
            chosen = ""
            is_explicit = False
            # Prefer the first breadcrumb explicitly naming a panel (e.g. 'Transform panel > Shape Properties')
            for c in crumbs:
                if re.search(r"\bpanels?\b", c, flags=re.IGNORECASE):
                    chosen = c
                    is_explicit = True
                    break
            if not chosen:
                if len(crumbs) >= 2 and crumbs[0].lower() in CONTAINER_BREADCRUMB_PREFIXES:
                    chosen = crumbs[1]
                    is_explicit = True
                else:
                    chosen = crumbs[0]
                    if len(crumbs) >= 2 and chosen.lower() not in NON_PANEL_LOCATION_WORDS:
                        is_explicit = True
            had_panel_word = bool(re.search(r"\bpanels?\b", chosen, flags=re.IGNORECASE))
            had_menu_word = bool(re.search(r"\bmenus?\b", chosen, flags=re.IGNORECASE))
            has_plural_panels = bool(re.search(r"\bpanels\b", chosen, flags=re.IGNORECASE))
            chosen = re.sub(r"\s*\([^)]*\)\s*$", "", chosen).strip()
            # Strip everything from 'panel'/'panels' onward, including leading generic 'Panel menu' / 'Panel Options'
            chosen = re.sub(r"(?:^|\s+)panels?\b.*$", "", chosen, flags=re.IGNORECASE).strip()
            chosen = re.sub(r"\s+(?:and|or)$", "", chosen, flags=re.IGNORECASE).strip()
            chosen_norm = re.sub(r"\s+", " ", chosen).strip().lower()
            # Never strip a trailing UI word ('bar', 'options', 'menu', etc.) from a declared panel name;
            # keep is_explicit unchanged so a global panel name never overrides an enclosing section parent_panel.
            if chosen_norm not in declared and not had_panel_word:
                chosen = re.sub(
                    r"\s+(?:context\s+menus?|menus?|pane|options|dropdown|footer|bar|tab|controls?)$",
                    "",
                    chosen,
                    flags=re.IGNORECASE,
                ).strip()
            # Split compound panel lists on '/' and ','; split on 'and'/'or' ONLY when plural 'panels' was used
            # so singular proper panel names like '3D and Materials' stay intact.
            split_pat = r"\s*/\s*|\s*,\s*|\s+(?:and|or)\s+" if has_plural_panels else r"\s*/\s*|\s*,\s*"
            target_set = explicit_out if is_explicit else implicit_out
            for piece in re.split(split_pat, chosen, flags=re.IGNORECASE):
                p = re.sub(r"\s+", " ", piece).strip().lower()
                if not p:
                    continue
                if p not in declared:
                    # Strip leading '<X> tool ' context qualifier before a declared panel (e.g. 'Artboard tool Control panel')
                    if had_panel_word:
                        tool_stripped = re.sub(r"^.+?\btool\s+", "", p).strip()
                        if tool_stripped in declared:
                            p = tool_stripped
                    # Strip trailing ' on <context>' or ' quick actions' when prefix is a declared panel
                    if p not in declared:
                        ctx_stripped = re.sub(r"\s+(?:on\s+.+|quick\s+actions)$", "", p).strip()
                        if ctx_stripped in declared:
                            p = ctx_stripped
                    # Strip trailing modifier word before 'menus' (e.g. 'Control font menus' -> 'control')
                    if p not in declared and had_menu_word and " " in p:
                        mod_stripped = p.rsplit(" ", 1)[0].strip()
                        if mod_stripped in declared:
                            p = mod_stripped
                if p in declared:
                    target_set.add(p)
                    continue
                if is_explicit:
                    if p in GENERIC_PANEL_WORDS:
                        continue
                else:
                    if p in NON_PANEL_LOCATION_WORDS or re.search(
                        r"\b(?:section|header|footer|bar|button|icon|toggle|column|row|field|list|area|strip|top|bottom)$",
                        p,
                    ):
                        continue
                target_set.add(p)
    if explicit_out:
        return explicit_out
    if parent_panel:
        pp = re.sub(r"\s+", " ", parent_panel).strip().lower()
        if pp and pp not in GENERIC_PANEL_WORDS:
            return {pp}
    if implicit_out:
        return implicit_out
    if recent_panel:
        rp = re.sub(r"\s+", " ", recent_panel).strip().lower()
        if rp and rp not in GENERIC_PANEL_WORDS:
            return {rp}
    if feature:
        feat_m = re.match(r"^(.+?)\s+panel\b", strip_md(feature).strip(), flags=re.IGNORECASE)
        if feat_m:
            fp = re.sub(r"\s+", " ", feat_m.group(1)).strip().lower()
            if fp and fp not in GENERIC_PANEL_WORDS:
                return {fp}
    return set()


def labels_match_same(part: str, ref_val: str, our_label: str, *, inv_feature: str = "", item_kind: str = "") -> bool:
    on = normalize_label(our_label)
    rn = normalize_label(ref_val)
    if part == "Panels" and item_kind in ("footer-button", "panel-menu"):
        if inv_feature:
            fn = normalize_label(inv_feature)
            if on == fn:
                return True
            # Allow omitting ONLY the leading parent-panel prefix (e.g. 'Magic Wand tolerance' -> 'Tolerance',
            # 'Magic Wand options: Use All Layers' -> 'Use All Layers'), never an arbitrary trailing noun.
            stripped = normalize_label(strip_panel_prefix(ref_val, inv_feature))
            if stripped and stripped != fn and on == stripped:
                return True
            return False
        return bool(on) and on != rn
    if rn == on:
        return True
    if part == "Tools":
        rn_stripped = re.sub(r"\s+tool$", "", rn).strip()
        on_stripped = re.sub(r"\s+tool$", "", on).strip()
        if rn_stripped == on_stripped:
            return True
    if part == "Options bar" and (rn.startswith(on + " ") or on == rn):
        return True
    if part == "Dialogs" and (rn.endswith(" " + on) or rn == on):
        return True
    return False


def validate_map(
    map_path: Path,
    *,
    glossary: GlossaryData,
    backlog_ids: set[str],
    todo_sections: set[str],
    inventory_dir: Path,
    repo_root: Path,
) -> tuple[list[Finding], str]:
    findings: list[Finding] = []
    rel = map_path.name

    def add(line_no: int, rule: str, msg: str) -> None:
        findings.append(Finding(rel, line_no, rule, msg))

    try:
        lines = map_path.read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeDecodeError) as exc:
        add(1, "unreadable-map", f"cannot read layout map as UTF-8: {exc}")
        return findings, f"layout-map: {rel} -- unreadable"

    # 1. Parse header metadata and part structure
    header: dict[str, tuple[int, str]] = {}
    part_order_seen: list[tuple[int, str]] = []
    tables: list[MapTable] = []

    current_part: str | None = None
    current_sub: str = ""
    i = 0
    n = len(lines)
    while i < n:
        s = lines[i].strip()
        if current_part is None:
            hm = re.match(r"^-\s+\*\*([^*:]+):\*\*\s*(.+)$", s)
            if hm:
                header[hm.group(1).strip().lower()] = (i + 1, hm.group(2).strip())
        pm = re.match(r"^##\s+(\d+\.\s+.+)$", s)
        if pm:
            heading = pm.group(1).strip()
            part_order_seen.append((i + 1, heading))
            current_part = PART_SHORT.get(heading, heading)
            current_sub = heading
            i += 1
            continue
        sm = re.match(r"^###\s+(.+)$", s)
        if sm and current_part is not None:
            current_sub = sm.group(1).strip()
            i += 1
            continue
        if current_part is not None and s.startswith("|"):
            if i + 1 < n and re.match(r"^\s*\|[\s:|-]+\|\s*$", lines[i + 1]):
                headers = [strip_md(c) for c in split_pipe_row(s)]
                tbl = MapTable(line=i + 1, part=current_part, heading=current_sub, headers=headers)
                i += 2
                while i < n and lines[i].strip().startswith("|"):
                    vals = split_pipe_row(lines[i].strip())
                    if len(vals) != len(headers):
                        add(i + 1, "malformed-table", f"expected {len(headers)} columns, got {len(vals)}")
                    else:
                        row_dict = {h: strip_md(v) for h, v in zip(headers, vals)}
                        tbl.rows.append(TableRow(line=i + 1, part=current_part, table_heading=current_sub, cells=row_dict))
                    i += 1
                tables.append(tbl)
                continue
            else:
                add(i + 1, "malformed-table", "pipe row without valid separator header")
        i += 1

    # Validate header fields & bind filename <-> App <-> Reference program <-> Baseline inventory
    app_name = ""
    if "app" not in header:
        add(1, "missing-header", "missing required '- **App:**' header")
    else:
        app_name = strip_md(header["app"][1]).lower()
        file_stem = map_path.stem.lower()
        if file_stem in APP_REFERENCE_SPEC and app_name != file_stem:
            add(header["app"][0], "app-filename-mismatch", f"map filename '{rel}' requires App '{file_stem}', got '{app_name}'")

    expected_ref_prog, expected_base_prefix = APP_REFERENCE_SPEC.get(app_name, ("", ""))

    captured_ver = ""
    if "reference program and captured version" not in header:
        add(1, "missing-header", "missing required '- **Reference program and captured version:**' header")
    else:
        ref_line, ref_hdr_val = header["reference program and captured version"]
        captured_ver = extract_version_token(ref_hdr_val) or ""
        if not captured_ver:
            add(ref_line, "missing-captured-version", "Reference program and captured version must include a numeric version (for example 30.8.2 or 28.0)")
        if expected_ref_prog and expected_ref_prog not in ref_hdr_val.lower():
            add(ref_line, "app-reference-mismatch", f"App '{app_name}' requires reference program '{expected_ref_prog}', got '{ref_hdr_val}'")

    baseline_path: Path | None = None
    baseline_ver = ""
    if "parity baseline" not in header:
        add(1, "missing-header", "missing required '- **Parity baseline:**' header")
    else:
        base_line, base_hdr_val = header["parity baseline"]
        bm = re.search(r"([A-Za-z0-9._-]+\.md)", base_hdr_val)
        if not bm:
            add(base_line, "bad-baseline", "Parity baseline must name a .md inventory file")
        else:
            base_name = bm.group(1)
            if expected_base_prefix and not base_name.lower().startswith(expected_base_prefix):
                add(base_line, "app-baseline-mismatch", f"App '{app_name}' requires parity baseline '{expected_base_prefix}*.md', got '{base_name}'")
            cand = inventory_dir / base_name
            if not cand.is_file():
                add(base_line, "missing-baseline", f"baseline inventory file not found: {base_name}")
            else:
                baseline_path = cand
                baseline_ver = extract_version_token(base_name) or ""

    # Track whether header declares valid driven capture(s) (global or per-part)
    has_valid_driven_capture = False
    driven_parts_declared: set[str] = set()
    captured_items_by_part: dict[str, set[str]] = defaultdict(set)

    def norm_cap_token(s: str) -> str:
        return re.sub(r"\s+", " ", s.strip().lower())

    def extract_capture_items(part_name: str, val: object) -> set[str]:
        if not isinstance(val, (list, dict)):
            return set()
        out: set[str] = set()

        def extract_dict_record(d: dict[object, object]) -> None:
            keys_l = {str(k).strip().lower() for k in d}
            if part_name == "Shortcuts":
                if keys_l <= {"shortcut", "action"}:
                    sc_v = d.get("shortcut")
                    ac_v = d.get("action")
                    if isinstance(sc_v, str) and isinstance(ac_v, str) and sc_v.strip() and ac_v.strip():
                        out.add(norm_cap_token(f"{sc_v} > {ac_v}"))
                return
            if part_name == "Options bar":
                if keys_l <= {"tool", "control"}:
                    tl_v = d.get("tool")
                    ct_v = d.get("control")
                    if isinstance(tl_v, str) and isinstance(ct_v, str) and tl_v.strip() and ct_v.strip():
                        out.add(norm_cap_token(f"{tl_v} > {ct_v}"))
                    return
                if not (keys_l & {"panel", "dialog", "shortcut", "menu", "term"}):
                    for dk, dv in d.items():
                        if isinstance(dk, str) and dk.strip() and isinstance(dv, list):
                            pk = dk.strip()
                            for child in dv:
                                if isinstance(child, str) and child.strip():
                                    out.add(norm_cap_token(f"{pk} > {child}"))
                return
            if part_name == "Dialogs":
                if keys_l <= {"dialog", "control"}:
                    dg_v = d.get("dialog")
                    ct_v = d.get("control")
                    if isinstance(dg_v, str) and isinstance(ct_v, str) and dg_v.strip() and ct_v.strip():
                        out.add(norm_cap_token(f"{dg_v} > {ct_v}"))
                    return
                if not (keys_l & {"panel", "tool", "shortcut", "menu", "term"}):
                    for dk, dv in d.items():
                        if isinstance(dk, str) and dk.strip() and isinstance(dv, list):
                            pk = dk.strip()
                            for child in dv:
                                if isinstance(child, str) and child.strip():
                                    out.add(norm_cap_token(f"{pk} > {child}"))
                return
            if part_name == "Panels":
                if keys_l <= {"panel", "item", "label", "control"}:
                    pn_v = d.get("panel")
                    it_v = d.get("item") or d.get("label") or d.get("control")
                    if isinstance(pn_v, str) and isinstance(it_v, str) and pn_v.strip() and it_v.strip():
                        out.add(norm_cap_token(f"{pn_v} > {it_v}"))
                    elif isinstance(pn_v, str) and pn_v.strip():
                        out.add(norm_cap_token(pn_v))
                    return
                if not (keys_l & {"tool", "dialog", "shortcut", "menu", "term"}):
                    for dk, dv in d.items():
                        if isinstance(dk, str) and dk.strip() and isinstance(dv, list):
                            pk = dk.strip()
                            for child in dv:
                                if isinstance(child, str) and child.strip():
                                    out.add(norm_cap_token(f"{pk} > {child}"))
                return
            if part_name == "Menus":
                if keys_l <= {"path"}:
                    pv_str = d.get("path")
                    if isinstance(pv_str, str) and pv_str.strip():
                        out.add(norm_cap_token(pv_str))
                elif keys_l <= {"menu", "item"}:
                    mn_v = d.get("menu")
                    it_v = d.get("item")
                    if isinstance(mn_v, str) and isinstance(it_v, str) and mn_v.strip() and it_v.strip():
                        out.add(norm_cap_token(f"{mn_v} > {it_v}"))
                return
            if part_name == "Tools":
                if keys_l <= {"tool", "name"}:
                    tv_str = d.get("tool") or d.get("name")
                    if isinstance(tv_str, str) and tv_str.strip():
                        out.add(norm_cap_token(tv_str))
                return
            if part_name == "Terminology":
                if keys_l <= {"term", "name"}:
                    tm_str = d.get("term") or d.get("name")
                    if isinstance(tm_str, str) and tm_str.strip():
                        out.add(norm_cap_token(tm_str))
                return

        if isinstance(val, list):
            for item in val:
                if isinstance(item, str):
                    t = norm_cap_token(item)
                    if t:
                        out.add(t)
                elif isinstance(item, dict):
                    extract_dict_record(item)
        elif isinstance(val, dict):
            extract_dict_record(val)
        return out
    if "part sources" not in header:
        add(1, "missing-header", "missing required '- **Part sources:**' header")
    else:
        src_line, src_val = header["part sources"]
        repo_resolved = repo_root.resolve()
        for dm in re.finditer(r"driven:\s*([^\s,;)]+)", src_val):
            raw_p = strip_md(dm.group(1))
            raw_path = Path(raw_p)
            if raw_path.is_absolute() or raw_p.startswith("\\\\"):
                add(src_line, "bad-source", f"driven capture source must be a repo-relative file path, got '{raw_p}'")
                continue
            p_abs = (repo_root / raw_path).resolve()
            try:
                p_abs.relative_to(repo_resolved)
            except ValueError:
                add(src_line, "bad-source", f"driven capture source escapes repository root: '{raw_p}'")
                continue
            if not p_abs.is_file():
                add(src_line, "missing-source", f"driven capture source file not found (must be a regular file): {raw_p}")
            else:
                # Must be a .json capture inside a sources/ directory with exact <program>-<captured_ver>.json filename and valid non-empty capture metadata
                fname_l = p_abs.name.lower()
                if p_abs.suffix.lower() != ".json" or "sources" not in [part.lower() for part in raw_path.parts]:
                    add(src_line, "bad-source", f"driven capture source must be a .json file under sources/, got '{raw_p}'")
                    continue
                if expected_base_prefix and captured_ver:
                    expected_fname = f"{expected_base_prefix}{captured_ver.lower()}.json"
                    if fname_l != expected_fname:
                        add(src_line, "bad-source", f"driven capture '{p_abs.name}' must match exact capture filename '{expected_fname}'")
                        continue
                elif expected_base_prefix and not fname_l.startswith(expected_base_prefix):
                    add(src_line, "bad-source", f"driven capture '{p_abs.name}' does not match expected program prefix '{expected_base_prefix}'")
                    continue
                try:
                    cap_obj = json.loads(p_abs.read_text(encoding="utf-8"))
                except (OSError, UnicodeDecodeError, json.JSONDecodeError, ValueError) as exc:
                    add(src_line, "bad-source", f"driven capture '{raw_p}' is not valid JSON: {exc}")
                    continue
                if not isinstance(cap_obj, dict) or not cap_obj:
                    add(src_line, "bad-source", f"driven capture '{raw_p}' must be a non-empty JSON object with program, version, and capture data")
                    continue
                cap_prog = str(cap_obj.get("program", "")).lower()
                cap_json_ver = str(cap_obj.get("version", ""))
                part_lookup = {p.lower(): p for p in PART_SHORT.values()}
                captured_part_items: dict[str, set[str]] = {}
                parts_obj = cap_obj.get("parts")
                if isinstance(parts_obj, dict):
                    for pk, pv in parts_obj.items():
                        pk_l = str(pk).strip().lower()
                        if pk_l in part_lookup:
                            canon_part = part_lookup[pk_l]
                            items_found = extract_capture_items(canon_part, pv)
                            if items_found:
                                captured_part_items.setdefault(canon_part, set()).update(items_found)
                for tk, tv in cap_obj.items():
                    tk_l = str(tk).strip().lower()
                    if tk_l in part_lookup:
                        canon_part = part_lookup[tk_l]
                        items_found = extract_capture_items(canon_part, tv)
                        if items_found:
                            captured_part_items.setdefault(canon_part, set()).update(items_found)
                if expected_ref_prog and expected_ref_prog not in cap_prog:
                    add(src_line, "bad-source", f"driven capture '{raw_p}' program '{cap_obj.get('program')}' does not match '{expected_ref_prog}'")
                    continue
                if captured_ver and cap_json_ver != captured_ver:
                    add(src_line, "bad-source", f"driven capture '{raw_p}' version '{cap_json_ver}' does not match captured version '{captured_ver}'")
                    continue
                if not captured_part_items:
                    add(src_line, "bad-source", f"driven capture '{raw_p}' has no non-empty captured part arrays/objects matching the 7 layout-map parts")
                    continue

                has_valid_driven_capture = True
                # Inspect the segment immediately preceding 'driven:' (after any ';' or ',')
                seg_before = re.split(r"[;,]", src_val[: dm.start()])[-1].strip().lower()
                if not seg_before or re.fullmatch(r"(?:all|default)\s*:?", seg_before):
                    # Credit ONLY parts and captured items actually present in the JSON.
                    for cp_name, cp_items in captured_part_items.items():
                        driven_parts_declared.add(cp_name)
                        captured_items_by_part[cp_name].update(cp_items)
                else:
                    matched_part = False
                    for p_short in PART_SHORT.values():
                        if re.fullmatch(rf"{re.escape(p_short.lower())}\s*[:(]?", seg_before):
                            matched_part = True
                            if p_short in captured_part_items:
                                driven_parts_declared.add(p_short)
                                captured_items_by_part[p_short].update(captured_part_items[p_short])
                            else:
                                add(src_line, "bad-source", f"driven capture '{raw_p}' does not contain captured data for declared part '{p_short}'")
                    if not matched_part:
                        add(src_line, "bad-source", f"unrecognized part scope '{seg_before}' before 'driven:' in Part sources")
        if not re.search(r"(?:driven:|docs:\s*https?://)", src_val):
            add(src_line, "bad-source", "Part sources must name 'driven: <path>' or 'docs: <https://...>'")

    # Validate 7 parts presence and order
    seen_headings = [h for _, h in part_order_seen]
    for req_h in PARTS_ORDER:
        if req_h not in seen_headings:
            add(1, "missing-part", f"missing required part '## {req_h}'")
    present_expected = [h for h in seen_headings if h in PARTS_ORDER]
    if present_expected != [h for h in PARTS_ORDER if h in present_expected]:
        add(part_order_seen[0][0], "part-order", f"parts out of required order: {present_expected}")

    # Load baseline inventory (never silently disable on empty/unreadable inventory)
    inventory: dict[str, InventoryRow] = {}
    inventory_declared_panels: set[str] = set()
    if baseline_path is not None:
        inventory = parse_inventory(baseline_path)
        if not inventory:
            add(header["parity baseline"][0], "empty-inventory", f"baseline inventory parsed to 0 surface rows: {baseline_path.name}")
        else:
            for r in inventory.values():
                if r.kind == "panel" and r.recent_panel:
                    inventory_declared_panels.add(r.recent_panel)
                if r.parent_panel:
                    inventory_declared_panels.add(r.parent_panel)

    version_mismatch = bool(captured_ver and baseline_ver and captured_ver != baseline_ver)
    cap_ver_tuple = parse_version_tuple(captured_ver) if captured_ver else None
    base_ver_tuple = parse_version_tuple(baseline_ver) if baseline_ver else None
    default_profile = DEFAULT_PROFILE_BY_APP.get(app_name, "default")

    # Validate table columns and collect rows
    all_rows: list[TableRow] = []
    for tbl in tables:
        req_cols = PART_REQUIRED_COLS.get(tbl.part)
        if req_cols:
            missing_cols = [c for c in req_cols if c not in tbl.headers]
            if missing_cols:
                add(tbl.line, "missing-columns", f"{tbl.part} table missing columns: {', '.join(missing_cols)}")
                continue
        all_rows.extend(tbl.rows)

    status_counts: Counter[str] = Counter()
    part_counts: Counter[str] = Counter()
    mapped_inv_parts: dict[str, set[str]] = defaultdict(set)

    # Pass A: collect declared targets strictly by owning part
    declared_tools: set[str] = set()
    tool_id_to_ref_name: dict[str, str] = {}
    declared_panels: set[str] = set()
    global_action_ids: set[str] = set()  # Parts 1, 2, 4 only
    dialog_control_ids: dict[str, set[str]] = defaultdict(set)  # Dialog id -> {Our id}

    for row in all_rows:
        c = row.cells
        status = c.get("Status", "")
        our_id = c.get("Our id", "")
        if status != "omitted" and our_id and not is_null(our_id):
            if row.part in ("Menus", "Tools", "Panels"):
                global_action_ids.add(our_id)
            if row.part == "Tools":
                declared_tools.add(our_id)
                t_ref = c.get("Tool", "")
                if t_ref and not is_null(t_ref):
                    tool_id_to_ref_name[our_id] = t_ref
            if row.part == "Panels" and c.get("Item kind", "") == "panel":
                declared_panels.add(c.get("Panel", ""))
            if row.part == "Dialogs" and c.get("Dialog id", "") and not is_null(c.get("Dialog id", "")):
                dialog_control_ids[c["Dialog id"]].add(our_id)

    our_id_labels: dict[str, tuple[str, int]] = {}
    our_id_inv: dict[str, tuple[str, int]] = {}
    appearance_keys: set[tuple[str, str, str, str, str]] = set()

    ordered_containers: dict[tuple[str, ...], list[TableRow]] = defaultdict(list)
    tool_group_defaults: dict[tuple[str, str], list[int]] = defaultdict(list)
    dialog_tab_orders: dict[tuple[str, str], list[tuple[int, int]]] = defaultdict(list)
    dialog_button_orders: dict[tuple[str, str], dict[str, int]] = defaultdict(dict)

    # (row, context, profile, scope, location, shortcut, group, shift_cycle)
    raw_bindings: list[tuple[TableRow, str, str, str, str, str, str, str]] = []
    ctx_appearances: dict[str, dict[str, dict[str, list[tuple[str, TableRow]]]]] = defaultdict(
        lambda: defaultdict(lambda: defaultdict(list))
    )

    # Pass B: per-row validation
    for row in all_rows:
        c = row.cells
        part = row.part
        part_counts[part] += 1
        status = c.get("Status", "")
        avail = c.get("Availability", "")
        notes = c.get("Notes", "")
        inv_id = c.get("Inventory id", "")
        our_id = c.get("Our id", "")
        label_col = "Isotone term" if part == "Terminology" else ("Action" if part == "Shortcuts" else "Our label")
        our_label = c.get(label_col, "")
        ref_col = (
            "Ref path" if part == "Menus" else
            "Tool" if part == "Tools" else
            "Control" if part in ("Options bar", "Dialogs") else
            "Panel" if part == "Panels" else
            "Ref term" if part == "Terminology" else
            "Action"
        )
        ref_val = c.get(ref_col, "")
        is_separator = (part == "Menus" and ref_val == "---") or our_label == "---"
        inv_row = inventory.get(inv_id) if (inventory and not is_empty_or_null(inv_id)) else None
        glossary_ref_val = inv_row.feature if (part == "Panels" and c.get("Item kind", "") != "panel" and inv_row is not None) else ref_val

        if status not in VALID_STATUSES:
            add(row.line, "unknown-status", f"unknown Status '{status}'")
            continue
        status_counts[status] += 1

        # Reject non-literal null placeholders (--, None, blank) in structured cells
        structured_cols = [col for col in c if col != "Notes"]
        for col in structured_cols:
            v = c[col]
            if v in ("", "None", "--") and not (col in ("Ref path", "Our label") and v == "---"):
                add(row.line, "invalid-null", f"column '{col}' uses '{v}' instead of literal 'null'")

        # Availability validation
        if status == "omitted":
            if avail != "n/a":
                add(row.line, "invalid-availability", f"omitted row must have Availability 'n/a', got '{avail}'")
        else:
            if avail != "built":
                pm = PLANNED_RE.match(avail)
                if not pm:
                    add(row.line, "invalid-availability", f"{status} row must have Availability 'built' or 'planned: D<NN> T<NN> §<N>', got '{avail}'")
                else:
                    sec_ref = pm.group(1)
                    if todo_sections and sec_ref not in todo_sections:
                        add(row.line, "unresolved-planned", f"planned section does not resolve: {sec_ref}")

        # Row Source & Baseline note (ordered parts)
        baseline_note = c.get("Baseline note", "same")
        if part != "Terminology":
            src = c.get("Source", "")
            if src == "driven":
                if not has_valid_driven_capture or part not in driven_parts_declared:
                    add(row.line, "unsupported-driven-source", f"row claims Source 'driven' for {part}, but header Part sources declares no valid driven capture for {part}")
                elif status in ("same", "renamed", "omitted") and not baseline_note.startswith("removed-in-"):
                    # Verify this exact bound reference item appears in the captured data for this part
                    cap_set = captured_items_by_part.get(part, set())
                    ref_key = ""
                    if part == "Menus":
                        rp = c.get("Ref path", "")
                        if rp and not is_null(rp) and rp != "---":
                            ref_key = rp
                    elif part == "Tools":
                        tl = c.get("Tool", "")
                        if tl and not is_null(tl):
                            ref_key = tl
                    elif part == "Options bar":
                        tid = c.get("Tool id", "")
                        ct = c.get("Control", "")
                        t_ref = tool_id_to_ref_name.get(tid, tid)
                        if t_ref and ct and not is_null(t_ref) and not is_null(ct):
                            ref_key = f"{t_ref} > {ct}"
                        elif ct and not is_null(ct):
                            ref_key = ct
                    elif part == "Panels":
                        pn = c.get("Panel", "")
                        ik = c.get("Item kind", "")
                        ol = c.get("Our label", "")
                        if ik == "panel" and pn and not is_null(pn):
                            ref_key = pn
                        elif pn and not is_null(pn):
                            # Prefer the reference inventory feature over Our label so glossary-renamed children match the reference capture
                            child_name = ""
                            if inv_id and inv_id in inventory:
                                feat_clean = re.sub(r"\s*\([^)]*\)\s*$", "", inventory[inv_id].feature).strip()
                                child_name = strip_panel_prefix(pn, feat_clean)
                            elif ol and not is_null(ol):
                                child_name = ol
                            ref_key = f"{pn} > {child_name}" if child_name else f"{pn} > {inv_id or '(unknown)'}"
                    elif part == "Dialogs":
                        dg = c.get("Dialog", "")
                        ct = c.get("Control", "")
                        if dg and ct and not is_null(dg) and not is_null(ct):
                            ref_key = f"{dg} > {ct}"
                        elif ct and not is_null(ct):
                            ref_key = ct
                    elif part == "Shortcuts":
                        ac = c.get("Action", "")
                        sc = c.get("Shortcut", "")
                        if sc and ac and not is_null(sc) and not is_null(ac):
                            ref_key = f"{sc} > {ac}"
                    if ref_key and norm_cap_token(ref_key) not in cap_set:
                        add(row.line, "unsupported-driven-source", f"row claims Source 'driven' for '{ref_key}' in {part}, but capture data does not contain it")
            elif not re.match(r"^docs:https?://\S+$", src):
                add(row.line, "bad-source", f"Source must be 'driven' or 'docs:https://...', got '{src}'")

            bn_m = BASELINE_NOTE_RE.match(baseline_note)
            if not bn_m:
                add(row.line, "bad-baseline-note", f"invalid Baseline note '{baseline_note}'")
            else:
                bn_kind, bn_ver = bn_m.group(1), bn_m.group(2)
                if bn_kind == "added" and not is_null(inv_id):
                    add(row.line, "bad-baseline-note", f"added-in row must have Inventory id 'null', got '{inv_id}'")
                if bn_kind in ("same", "moved", "renamed", "added") and captured_ver and bn_ver != captured_ver:
                    add(row.line, "stale-baseline-note", f"Baseline note '{baseline_note}' version '{bn_ver}' does not match captured version '{captured_ver}'")
                if bn_kind == "removed" and bn_ver:
                    rem_t = parse_version_tuple(bn_ver)
                    if rem_t is None:
                        add(row.line, "stale-baseline-note", f"removed-in version '{bn_ver}' is not a valid version")
                    elif cap_ver_tuple is not None and base_ver_tuple is not None:
                        inv_marks_removed = bool(inv_row and ("removed" in inv_row.feature.lower() or "removed" in inv_row.where.lower()))
                        high_t = max(base_ver_tuple, cap_ver_tuple)
                        if inv_marks_removed:
                            if rem_t > high_t:
                                add(row.line, "stale-baseline-note", f"removed-in-{bn_ver} exceeds capture version {captured_ver}")
                        else:
                            # Feature is present in baseline_ver; removal is only valid strictly after baseline_ver up to captured_ver
                            if not (base_ver_tuple < rem_t <= cap_ver_tuple):
                                add(row.line, "stale-baseline-note", f"removed-in-{bn_ver} is invalid for a feature present in baseline {baseline_ver} (capture {captured_ver})")
                if bn_kind in ("moved", "renamed"):
                    if not re.search(r"(?:was:|from:|formerly\s+|baseline:)\s*[A-Za-z0-9`][^,;)]+", notes, re.IGNORECASE):
                        add(row.line, "missing-reconciliation-note", f"{baseline_note} row must record former baseline path or label in Notes (for example 'was: <old>')")

        # Field applicability by Status
        if part != "Terminology":
            ref_ord_raw = c.get("Ref order", "")
            ord_raw = c.get("Order", "")
            ref_ord = parse_positive_int(ref_ord_raw)
            ord_num = parse_positive_int(ord_raw)

            if status == "same":
                if is_null(ref_ord_raw):
                    if not (is_separator or baseline_note.startswith("removed-in-")):
                        add(row.line, "missing-ref-order", "same row requires numeric Ref order unless separator or removed-in-<ver>")
                elif ref_ord is None:
                    add(row.line, "bad-ref-order", f"Ref order must be positive integer or literal 'null', got '{ref_ord_raw}'")
                if ord_num is None:
                    add(row.line, "missing-order", f"same row requires positive integer Order, got '{ord_raw}'")
            elif status == "renamed":
                if is_null(ref_ord_raw):
                    if not baseline_note.startswith("removed-in-"):
                        add(row.line, "missing-ref-order", "renamed row requires numeric Ref order unless removed-in-<ver>")
                elif ref_ord is None:
                    add(row.line, "bad-ref-order", f"Ref order must be positive integer or literal 'null', got '{ref_ord_raw}'")
                if ord_num is None:
                    add(row.line, "missing-order", f"renamed row requires positive integer Order, got '{ord_raw}'")
            elif status == "own":
                if not is_null(ref_ord_raw):
                    add(row.line, "invalid-ref-order", f"own row must have Ref order 'null', got '{ref_ord_raw}'")
                if ord_num is None:
                    add(row.line, "missing-order", f"own row requires positive integer Order, got '{ord_raw}'")
                if not is_null(inv_id):
                    add(row.line, "invalid-inventory-id", f"own row must have Inventory id 'null', got '{inv_id}'")
            elif status == "omitted":
                if is_null(ref_ord_raw):
                    if not baseline_note.startswith("removed-in-"):
                        add(row.line, "missing-ref-order", "omitted row requires numeric Ref order unless removed-in-<ver>")
                elif ref_ord is None:
                    add(row.line, "bad-ref-order", f"Ref order must be positive integer or literal 'null', got '{ref_ord_raw}'")
                if not is_null(ord_raw):
                    add(row.line, "invalid-order", f"omitted row must have Order 'null', got '{ord_raw}'")

        if status == "omitted":
            if not is_null(our_id):
                add(row.line, "invalid-our-id", f"omitted row must have Our id 'null', got '{our_id}'")
            if not is_null(our_label):
                add(row.line, "invalid-our-label", f"omitted row must have {label_col} 'null', got '{our_label}'")
            has_op = bool(OPERATOR_DECISION_RE.search(notes))
            b_refs = BACKLOG_REF_RE.findall(notes)
            valid_b = [b for b in b_refs if b in backlog_ids]
            invalid_b = [b for b in b_refs if b not in backlog_ids]
            if invalid_b:
                add(row.line, "unknown-backlog-id", f"omitted row cites unknown or retired backlog entry: {', '.join(invalid_b)}")
            if not has_op and not valid_b:
                add(row.line, "missing-omission-reason", "omitted row Notes must cite an operator decision (YYYY-MM-DD) or a live backlog entry (B-NNN)")
        else:
            if is_empty_or_null(our_id):
                add(row.line, "missing-our-id", f"{status} row requires Our id")
            if is_empty_or_null(our_label):
                add(row.line, "missing-our-label", f"{status} row requires {label_col}")

            # Enforce Glossary Section 3 (omitted cloud/ecosystem terms cannot be built/planned).
            # When Status == 'renamed' cites an approved Section 1 glossary entry, strip ONLY the
            # matched Section 1 ref_term(s) from ref_norm_check and STILL scan the remainder so a
            # compound label like 'Libraries: Search Adobe Stock' still triggers Adobe Stock omission.
            ref_norm_check = normalize_label(glossary_ref_val)
            lbl_norm_check = normalize_label(our_label)
            if status == "renamed":
                gm_chk = GLOSSARY_REF_RE.findall(notes)
                if gm_chk and gm_chk[0] in glossary.renamed:
                    ent_chk = glossary.renamed[gm_chk[0]]
                    for rt in sorted(ent_chk.ref_terms, key=len, reverse=True):
                        rtl = rt.lower()
                        if rtl in ref_norm_check:
                            ref_norm_check = re.sub(rf"\b{re.escape(rtl)}\b", " ", ref_norm_check)
                            break
            for om_term in glossary.omitted_terms:
                omt = om_term.lower()
                if len(omt) >= 4 and (re.search(rf"\b{re.escape(omt)}\b", ref_norm_check) or re.search(rf"\b{re.escape(omt)}\b", lbl_norm_check)):
                    add(row.line, "glossary-omitted-term", f"term '{om_term}' is omitted in glossary.md Section 3 and cannot have Status '{status}'")
                    break

        # Glossary & exact paired replacement / same-label checks
        if status == "renamed":
            g_matches = GLOSSARY_REF_RE.findall(notes)
            if not g_matches:
                add(row.line, "missing-glossary-ref", "renamed row Notes must cite 'glossary:<id>'")
            else:
                gid = g_matches[0]
                entry = glossary.renamed.get(gid)
                if entry is None:
                    add(row.line, "unknown-glossary-ref", f"glossary:{gid} not found in glossary.md")
                else:
                    if app_name and entry.apps and app_name not in entry.apps:
                        add(row.line, "glossary-app-mismatch", f"glossary:{gid} does not apply to app '{app_name}'")
                    ref_norm = normalize_label(glossary_ref_val)
                    iso_norm = normalize_label(our_label)
                    exact_indices = [idx for idx, t in enumerate(entry.ref_terms) if t.lower() == ref_norm]
                    if exact_indices:
                        matched_indices = exact_indices
                    else:
                        sub_indices = [idx for idx, t in enumerate(entry.ref_terms) if t.lower() in ref_norm]
                        if sub_indices:
                            max_len = max(len(entry.ref_terms[idx]) for idx in sub_indices)
                            matched_indices = [idx for idx in sub_indices if len(entry.ref_terms[idx]) == max_len]
                        else:
                            matched_indices = []
                    if not matched_indices:
                        add(row.line, "glossary-ref-mismatch", f"glossary:{gid} reference terms {entry.ref_terms} do not match '{glossary_ref_val}'")
                    else:
                        if len(entry.ref_terms) == len(entry.isotone_terms) and len(entry.ref_terms) > 1:
                            allowed = [normalize_label(entry.isotone_terms[idx]) for idx in matched_indices]
                        else:
                            allowed = [normalize_label(t) for t in entry.isotone_terms]
                        if iso_norm not in allowed:
                            add(row.line, "glossary-label-mismatch", f"Our label '{our_label}' does not match glossary:{gid} allowed replacement(s) {allowed}")
        elif status == "same" and not is_separator:
            ikind = c.get("Item kind", "").lower() if part == "Panels" else ""
            inv_feat = inv_row.feature if inv_row else ""
            if part != "Shortcuts" and not labels_match_same(part, ref_val, our_label, inv_feature=inv_feat, item_kind=ikind):
                add(row.line, "same-label-mismatch", f"same row {label_col} '{our_label}' does not match reference '{inv_feat or ref_val}'")
            ref_norm = normalize_label(ref_val)
            kept_hit = any(k.lower() in ref_norm for k in glossary.kept_verbatim)
            if not kept_hit:
                for entry in glossary.renamed.values():
                    if app_name and entry.apps and app_name not in entry.apps:
                        continue
                    for rt in entry.ref_terms:
                        rtl = rt.lower()
                        if len(rtl) >= 4 and re.search(rf"\b{re.escape(rtl)}\b", ref_norm):
                            add(row.line, "trademark-marked-same", f"trademarked term '{rt}' (glossary:{entry.gid}) cannot have Status 'same'")
                            break

        # Inventory cross-check & version-mismatch reconciliation
        if not is_empty_or_null(inv_id):
            if inventory:
                if inv_row is None:
                    add(row.line, "unknown-inventory-id", f"inventory id '{inv_id}' not found in baseline inventory")
                else:
                    mapped_inv_parts[inv_id].add(part)
                    if version_mismatch and baseline_note in ("same", f"same-in-{captured_ver}") and part != "Terminology":
                        if part == "Panels" and c.get("Item kind", "") != "panel":
                            panel_norm = normalize_label(ref_val)
                            base_panels = extract_baseline_panel_names(
                                inv_row.where,
                                inv_row.feature,
                                inv_row.parent_panel,
                                inv_row.recent_panel,
                                known_panels=inventory_declared_panels,
                            )
                            if panel_norm and base_panels and panel_norm not in base_panels:
                                add(
                                    row.line,
                                    "unreconciled-version-change",
                                    f"panel '{ref_val}' differs from baseline location '{inv_row.where}' ({inv_id}) under version mismatch; use moved-in-{captured_ver} or renamed-in-{captured_ver}",
                                )
                        else:
                            inv_feat_norm = normalize_label(inv_row.feature)
                            ref_norm = normalize_label(ref_val)
                            if inv_feat_norm and ref_norm and inv_feat_norm not in ref_norm and ref_norm not in inv_feat_norm:
                                add(
                                    row.line,
                                    "unreconciled-version-change",
                                    f"'{ref_val}' differs from baseline '{inv_row.feature}' ({inv_id}) under version mismatch; use moved-in-{captured_ver} or renamed-in-{captured_ver}",
                                )

        # Own row checks in Terminology
        if part == "Terminology" and status == "own":
            if "isotone-only" not in row.table_heading.lower():
                add(row.line, "own-terminology-table", "own Terminology rows must sit in the 'Isotone-only terms' table")
            if not is_null(ref_val):
                add(row.line, "own-terminology-ref", f"own Terminology row must have Ref term 'null', got '{ref_val}'")
            if not notes.strip():
                add(row.line, "own-terminology-notes", "own Terminology row must name its closest domain concept in Notes")

        # Part-specific surface structure
        ctx = c.get("Context", "default")
        profile = c.get("Profile", default_profile) if part == "Shortcuts" else default_profile
        scope = c.get("Scope", "global") if part == "Shortcuts" else (f"dialog:{c.get('Dialog id', '')}" if part == "Dialogs" else "global")

        if part == "Menus":
            top_menu = ref_val.split(">")[0].strip() if ">" in ref_val else row.table_heading
            ordered_containers[("Menus", ctx, top_menu)].append(row)
            loc = ref_val
        elif part == "Tools":
            grp = c.get("Group", "")
            ordered_containers[("Tools", ctx, grp)].append(row)
            loc = grp
            if status != "omitted":
                def_flag = c.get("Default in group", "").lower()
                sc_flag = c.get("Shift cycle", "").lower()
                if def_flag not in VALID_YES_NO:
                    add(row.line, "bad-tool-default", f"Default in group must be yes/no, got '{def_flag}'")
                elif def_flag == "yes":
                    tool_group_defaults[(ctx, grp)].append(row.line)
                else:
                    tool_group_defaults.setdefault((ctx, grp), [])
                if sc_flag not in VALID_YES_NO:
                    add(row.line, "bad-shift-cycle", f"Shift cycle must be yes/no, got '{sc_flag}'")
        elif part == "Options bar":
            tid = c.get("Tool id", "")
            ordered_containers[("Options bar", ctx, tid)].append(row)
            loc = tid
            if status != "omitted" and tid not in declared_tools:
                add(row.line, "unknown-tool-id", f"Options bar Tool id '{tid}' not declared in Part 2 Tools")
        elif part == "Panels":
            dock = c.get("Dock side", "").lower()
            col = c.get("Column", "")
            tgrp = c.get("Tab group", "")
            coll = c.get("Collapsed", "").lower()
            ikind = c.get("Item kind", "").lower()
            pname = c.get("Panel", "")
            ordered_containers[("Panels", ctx, dock, col, tgrp)].append(row)
            loc = pname
            if status != "omitted":
                if dock not in VALID_DOCK_SIDES:
                    add(row.line, "bad-dock-side", f"invalid Dock side '{dock}'")
                if coll not in VALID_YES_NO:
                    add(row.line, "bad-collapsed", f"Collapsed must be yes/no, got '{coll}'")
                if ikind not in VALID_PANEL_KINDS:
                    add(row.line, "bad-panel-item-kind", f"invalid Item kind '{ikind}'")
                elif ikind in ("footer-button", "panel-menu") and pname not in declared_panels:
                    add(row.line, "unknown-panel", f"Panels {ikind} references undeclared Panel '{pname}'")
        elif part == "Dialogs":
            did = c.get("Dialog id", "")
            dgrp = c.get("Group", "")
            ordered_containers[("Dialogs", ctx, did, dgrp)].append(row)
            loc = f"{did} > {dgrp}"
            if status != "omitted":
                if is_empty_or_null(did):
                    add(row.line, "missing-dialog-id", "Dialogs row requires Dialog id")
                tab_ord = parse_positive_int(c.get("Tab order", ""))
                if tab_ord is None:
                    add(row.line, "bad-tab-order", f"Tab order must be positive integer, got '{c.get('Tab order', '')}'")
                else:
                    dialog_tab_orders[(ctx, did)].append((tab_ord, row.line))
                btn_ord = c.get("Button order", "").strip()
                if is_empty_or_null(btn_ord):
                    add(row.line, "missing-button-order", "Dialogs row requires non-empty Button order")
                else:
                    dialog_button_orders[(ctx, did)].setdefault(btn_ord, row.line)
        elif part == "Shortcuts":
            ordered_containers[("Shortcuts", ctx, profile)].append(row)
            sc = c.get("Shortcut", "")
            loc = f"{scope}:{sc}"
            if scope != "global" and not re.match(r"^dialog:[A-Za-z0-9._-]+$", scope):
                add(row.line, "bad-scope", f"Shortcuts Scope must be 'global' or 'dialog:<Dialog id>', got '{scope}'")
            if status != "omitted" and profile != default_profile:
                if scope == "global":
                    if our_id not in global_action_ids:
                        add(row.line, "unknown-override-target", f"alternative-profile global shortcut target '{our_id}' not found in Parts 1, 2, or 4")
                elif scope.startswith("dialog:"):
                    target_dlg = scope.split(":", 1)[1]
                    if target_dlg not in dialog_control_ids:
                        add(row.line, "unknown-dialog-scope", f"alternative-profile dialog scope '{target_dlg}' not found in Part 5 Dialogs")
                    elif our_id not in dialog_control_ids[target_dlg]:
                        add(row.line, "unknown-override-target", f"alternative-profile dialog shortcut target '{our_id}' does not belong to dialog '{target_dlg}'")
        else:
            loc = ref_val

        # Appearance key & Our id consistency
        if status != "omitted" and not is_empty_or_null(our_id):
            akey = (ctx, profile, part, loc, our_id)
            if akey in appearance_keys:
                add(row.line, "duplicate-appearance", f"duplicate appearance key {akey}")
            else:
                appearance_keys.add(akey)

            if part not in ("Shortcuts", "Terminology") and not is_separator:
                if our_id in our_id_labels:
                    prev_lbl, prev_line = our_id_labels[our_id]
                    if prev_lbl.lower() != our_label.lower():
                        add(row.line, "conflicting-our-id", f"Our id '{our_id}' reused with different label '{our_label}' (first '{prev_lbl}' at line {prev_line})")
                else:
                    our_id_labels[our_id] = (our_label, row.line)
                if not is_empty_or_null(inv_id):
                    if our_id in our_id_inv and our_id_inv[our_id][0] != inv_id:
                        add(row.line, "conflicting-our-id", f"Our id '{our_id}' bound to different inventory id '{inv_id}' (first '{our_id_inv[our_id][0]}' at line {our_id_inv[our_id][1]})")
                    else:
                        our_id_inv[our_id] = (inv_id, row.line)

            ctx_appearances[ctx][part][our_id].append((loc, row))

        # Shortcut syntax & collection
        if part in ("Menus", "Tools", "Panels", "Dialogs", "Shortcuts") and status != "omitted":
            sc = c.get("Shortcut", "")
            if not is_null(sc):
                if not validate_shortcut_syntax(sc):
                    add(row.line, "malformed-shortcut", f"shortcut '{sc}' must follow Ctrl+Shift+Alt+<Key> order")
                else:
                    grp = c.get("Group", "") if part == "Tools" else ""
                    sc_cycle = c.get("Shift cycle", "no").lower() if part == "Tools" else "no"
                    raw_bindings.append((row, ctx, profile, scope, loc, sc, grp, sc_cycle))

    # Pass C: container ordering, monotonic Ref order IN DISPLAY ORDER, own analog + immediate separator placement
    for ckey, crows in ordered_containers.items():
        part = ckey[0]
        displayed: list[tuple[int, TableRow]] = []
        seen_o: set[int] = set()
        for r in crows:
            o = parse_positive_int(r.cells.get("Order", ""))
            if o is not None:
                if o in seen_o:
                    add(r.line, "duplicate-position", f"duplicate Order {o} in {ckey}")
                seen_o.add(o)
                displayed.append((o, r))
        ord_vals = [o for o, _ in displayed]
        if ord_vals and sorted(ord_vals) != list(range(1, len(ord_vals) + 1)):
            add(crows[0].line, "non-contiguous-order", f"Order values {ord_vals} in {ckey} are not contiguous 1..{len(ord_vals)}")

        displayed_sorted = [r for _, r in sorted(displayed, key=lambda pair: (pair[0], pair[1].line))]
        last_ref: int | None = None
        for r in displayed_sorted:
            ro = parse_positive_int(r.cells.get("Ref order", ""))
            if ro is not None:
                if last_ref is not None and ro <= last_ref:
                    add(r.line, "ref-order-violation", f"Ref order {ro} is not strictly greater than previous {last_ref} in display Order of {ckey}")
                last_ref = ro

        if part == "Shortcuts":
            seen_own = False
            for r in displayed_sorted:
                st = r.cells.get("Status", "")
                if st == "own":
                    seen_own = True
                elif seen_own and not is_null(r.cells.get("Ref order", "")):
                    add(r.line, "own-shortcut-order", f"reference shortcut appears after own shortcut in {ckey}")
        else:
            def is_sep_row(r: TableRow) -> bool:
                return (part == "Menus" and r.cells.get("Ref path", "") == "---") or r.cells.get("Our label", "") == "---"

            ref_index: dict[str, int] = {}
            for idx, r in enumerate(displayed_sorted):
                if r.cells.get("Status", "") != "own" and not is_sep_row(r):
                    for k in ("Ref path", "Tool", "Control", "Panel", "Our id", "Inventory id"):
                        v = r.cells.get(k, "")
                        if v and not is_null(v):
                            ref_index[v.strip()] = idx

            for idx, r in enumerate(displayed_sorted):
                if r.cells.get("Status", "") != "own":
                    continue
                am = ANALOG_REF_RE.search(r.cells.get("Notes", ""))
                if not am:
                    add(r.line, "missing-analog", "own row Notes must cite 'analog:<ref_path_or_id>'")
                    continue
                analog_target = am.group(1).strip()
                if analog_target not in ref_index:
                    add(r.line, "unresolved-analog", f"analog '{analog_target}' not found among displayed non-own rows in {ckey}")
                    continue
                if is_sep_row(r):
                    continue
                a_idx = ref_index[analog_target]
                if idx <= a_idx:
                    add(r.line, "own-placement-order", f"own row '{r.cells.get('Our id', '')}' must appear after its analog '{analog_target}' in {ckey}")
                    continue
                between = displayed_sorted[a_idx + 1 : idx]
                sep_positions = [j for j, br in enumerate(between) if is_sep_row(br)]
                if not sep_positions:
                    add(r.line, "missing-own-separator", f"own row '{r.cells.get('Our id', '')}' must be placed behind a separator ('---') after its analog '{analog_target}' in {ckey}")
                    continue
                first_sep = sep_positions[0]
                intervening_ref = [
                    br for br in between[:first_sep]
                    if br.cells.get("Status", "") != "own" and not is_sep_row(br)
                ]
                if intervening_ref:
                    add(
                        r.line,
                        "own-placement-displaced",
                        f"own row '{r.cells.get('Our id', '')}' (analog '{analog_target}') is separated from its analog by unrelated reference row '{intervening_ref[0].cells.get('Our id', '')}'",
                    )

    # Pass D: Tool-group defaults & Dialog tab/button orders
    for (ctx, grp), def_lines in tool_group_defaults.items():
        if len(def_lines) == 0:
            add(1, "missing-tool-default", f"tool group '{grp}' in context '{ctx}' has no Default in group = yes")
        elif len(def_lines) > 1:
            add(def_lines[1], "duplicate-tool-default", f"tool group '{grp}' in context '{ctx}' has multiple defaults (lines {def_lines})")

    for (ctx, did), t_list in dialog_tab_orders.items():
        seen_t: set[int] = set()
        for t_ord, lno in t_list:
            if t_ord in seen_t:
                add(lno, "duplicate-tab-order", f"duplicate Tab order {t_ord} in dialog '{did}' ({ctx})")
            seen_t.add(t_ord)
        if seen_t and sorted(seen_t) != list(range(1, len(seen_t) + 1)):
            add(t_list[0][1], "non-contiguous-tab-order", f"Tab order values in dialog '{did}' ({ctx}) are not contiguous 1..{len(seen_t)}")

    for (ctx, did), b_map in dialog_button_orders.items():
        if len(b_map) > 1:
            lines_list = sorted(b_map.values())
            add(lines_list[1], "inconsistent-button-order", f"dialog '{did}' ({ctx}) has inconsistent Button order values: {list(b_map.keys())}")

    # Pass E: Context inheritance, ambiguous overrides, and canonicalized effective shortcut collisions
    all_contexts = sorted(set(ctx_appearances.keys()) | {b[1] for b in raw_bindings})
    concrete_contexts = [c for c in all_contexts if c != "common"] or ["default"]
    common_apps = ctx_appearances.get("common", {})

    overridden_common: dict[str, set[tuple[str, str, str]]] = defaultdict(set)
    for mode in concrete_contexts:
        if mode == "common":
            continue
        mode_parts = ctx_appearances.get(mode, {})
        for part, id_map in mode_parts.items():
            for our_id, entries in id_map.items():
                common_locs = common_apps.get(part, {}).get(our_id, [])
                if not common_locs:
                    continue
                for loc, mrow in entries:
                    ov_m = OVERRIDES_REF_RE.search(mrow.cells.get("Notes", ""))
                    if len(common_locs) > 1:
                        if not ov_m:
                            add(
                                mrow.line,
                                "ambiguous-override",
                                f"mode '{mode}' overrides '{our_id}' in {part}, which has {len(common_locs)} common appearances; specify 'overrides:<inherited Location>' in Notes",
                            )
                        else:
                            target_loc = ov_m.group(1).strip()
                            if not any(cl == target_loc for cl, _ in common_locs):
                                add(mrow.line, "unknown-override-location", f"overrides:{target_loc} does not match any common appearance of '{our_id}' in {part}")
                            else:
                                overridden_common[mode].add((part, target_loc, our_id))
                    else:
                        if ov_m and ov_m.group(1).strip() != common_locs[0][0]:
                            add(mrow.line, "unknown-override-location", f"overrides:{ov_m.group(1).strip()} does not match any common appearance of '{our_id}' in {part}")
                        else:
                            overridden_common[mode].add((part, common_locs[0][0], our_id))

    all_profiles = sorted({b[2] for b in raw_bindings} | {default_profile})
    for mode in concrete_contexts:
        for prof in all_profiles:
            eff_global: dict[str, list[tuple[TableRow, str, str, str]]] = defaultdict(list)
            eff_dialog: dict[tuple[str, str], list[TableRow]] = defaultdict(list)

            alt_rebound_ids: set[tuple[str, str]] = set()
            if prof != default_profile:
                for row, ctx, p, scope, loc, sc, grp, sc_cycle in raw_bindings:
                    if p == prof and ctx in ("common", mode):
                        alt_rebound_ids.add((scope, row.cells.get("Our id", "")))

            for row, ctx, p, scope, loc, sc, grp, sc_cycle in raw_bindings:
                if ctx not in ("common", mode):
                    continue
                our_id = row.cells.get("Our id", "")
                if ctx == "common" and (row.part, loc, our_id) in overridden_common[mode]:
                    continue
                if p == prof:
                    pass
                elif prof != default_profile and p == default_profile:
                    if (scope, our_id) in alt_rebound_ids:
                        continue
                else:
                    continue

                canon_sc = canonicalize_shortcut(sc)
                if scope == "global":
                    for prev_row, prev_part, prev_grp, prev_cycle in eff_global[canon_sc]:
                        same_tool_letter_cycle = (
                            row.part == "Tools"
                            and prev_part == "Tools"
                            and grp == prev_grp
                            and grp != ""
                            and sc_cycle == "yes"
                            and prev_cycle == "yes"
                            and bool(SINGLE_LETTER_RE.match(canon_sc))
                        )
                        if not same_tool_letter_cycle and our_id != prev_row.cells.get("Our id", ""):
                            add(
                                row.line,
                                "duplicate-shortcut",
                                f"shortcut '{sc}' (canonical '{canon_sc}') in ({mode}, {prof}) collides with '{prev_row.cells.get('Our id', '')}' (line {prev_row.line})",
                            )
                    eff_global[canon_sc].append((row, row.part, grp, sc_cycle))
                elif scope.startswith("dialog:"):
                    dlg_id = scope.split(":", 1)[1]
                    for prev_row in eff_dialog[(dlg_id, canon_sc)]:
                        if our_id != prev_row.cells.get("Our id", ""):
                            add(
                                row.line,
                                "duplicate-dialog-shortcut",
                                f"dialog shortcut '{sc}' (canonical '{canon_sc}') in ({mode}, {prof}, {dlg_id}) collides with '{prev_row.cells.get('Our id', '')}' (line {prev_row.line})",
                            )
                    eff_dialog[(dlg_id, canon_sc)].append(row)

    # Pass F: Inventory coverage (zero dialog or Preferences exclusions)
    placed_count = 0
    total_required = len(inventory)
    for inv_id, inv_row in sorted(inventory.items()):
        parts_found = mapped_inv_parts.get(inv_id, set())
        if not parts_found:
            add(
                1,
                "missing-inventory-id",
                f"inventory row {inv_id} ({inv_row.kind}: '{inv_row.feature}', where='{inv_row.where}') missing from map (expected in {sorted(inv_row.expected_parts)})",
            )
        elif not (parts_found & inv_row.expected_parts):
            add(
                1,
                "wrong-inventory-part",
                f"inventory row {inv_id} ({inv_row.kind}: '{inv_row.feature}') placed in {sorted(parts_found)}, expected one of {sorted(inv_row.expected_parts)}",
            )
        else:
            placed_count += 1

    part_summary = ", ".join(f"{p}={part_counts.get(p, 0)}" for p in ("Menus", "Tools", "Options bar", "Panels", "Dialogs", "Terminology", "Shortcuts"))
    status_summary = ", ".join(f"{s}={status_counts.get(s, 0)}" for s in ("same", "renamed", "own", "omitted"))
    summary = f"layout-map: {rel} -- parts({part_summary}); status({status_summary}); inventory {placed_count}/{total_required}"
    return findings, summary


def run_check(
    *,
    maps_dir: Path,
    inventory_dir: Path,
    glossary_path: Path,
    backlog_path: Path,
    todo_dir: Path,
    repo_root: Path,
) -> tuple[int, list[str], list[str]]:
    required_maps = required_maps_from_todo13(todo_dir)

    map_files = sorted(
        p for p in maps_dir.glob("*.md")
        if p.name.lower() not in ("readme.md", "glossary.md")
    ) if maps_dir.exists() else []
    present_names = {p.name for p in map_files}

    errors: list[str] = []
    summaries: list[str] = []

    for req_name in sorted(required_maps):
        if req_name not in present_names:
            errors.append(f"{maps_dir.name}/{req_name}:1: missing-required-map: required layout map '{req_name}' is missing (its owning TODO-13 section is stamped)")

    if not map_files:
        if errors:
            return 1, errors, summaries
        summaries.append("layout-map: 0 map(s) present (0 required); nothing to check yet")
        return 0, [], summaries

    glossary = parse_glossary(glossary_path)
    backlog_ids = parse_backlog_ids(backlog_path)
    todo_sections = parse_todo_sections(todo_dir)

    for mp in map_files:
        findings, summary = validate_map(
            mp,
            glossary=glossary,
            backlog_ids=backlog_ids,
            todo_sections=todo_sections,
            inventory_dir=inventory_dir,
            repo_root=repo_root,
        )
        summaries.append(summary)
        for f in findings:
            errors.append(f.format())

    return (1 if errors else 0), errors, summaries


# ------------------------------------------------------------------ self-test

BASE_INVENTORY = """# Synthetic Test Inventory

| ID | Feature | Kind | Where | Notes |
| --- | --- | --- | --- | --- |
| `AI-0001` | Selection tool (V) | tool | Toolbar > Selection group | Selects objects |
| `AI-0099` | Rectangle tool (M) | tool | Toolbar > Shape group | Draws rectangles |
| `AI-0100` | Ellipse tool (M) | tool | Toolbar > Shape group | Draws ellipses |
| `AI-0107` | Magic Wand tolerance | panel-option | Magic Wand panel | Tolerance control |
| `AI-0202` | Make Compound Shape | command | Pathfinder panel menu | Compound shape command |
| `AI-0237` | X coordinate | tool-option | Options bar > Selection | X position |
| `AI-0822` | Layers panel (F7) | panel | Window > Layers | Layer tree |
| `AI-0957` | New Document Width | dialog | File > New | New Document dialog |
| `AI-0958` | General UI Preference | preference | Edit > Preferences > General | Preference |
| `AI-0960` | New (Ctrl+N) | command | File > New | Creates document |
| `AI-0961` | Save (Ctrl+S) | command | File > Save | Saves document |
| `AI-0962` | Image Trace | command | Object > Image Trace | Traces raster |
| `AI-0963` | Share for Review | command | File > Share for Review | Cloud review |
| `AI-0898` | Hand tool (H; Space) | command | Shortcuts > Canvas | Temporary pan |
"""

BASE_GLOSSARY = """# Test Glossary

## 1. Renamed Adobe and third-party trademarks (`Status: renamed`)

| Glossary id | Reference term | Isotone term | Apps | Inventory hits | Reason |
| --- | --- | --- | --- | :---: | --- |
| `glossary:image-trace` | `Image Trace` | `Vector Trace` | Stilus | 0 / 25 / 0 | Adobe trademark |
| `glossary:generative-fill` | `Generative Fill` / `Generative Expand` / `Generative Recolor` | `AI Fill` / `AI Expand` / `AI Recolor` | Gesso, Stilus | 98 / 64 / 14 | Adobe Firefly |
| `glossary:camera-raw` | `Camera Raw` / `Camera Raw Filter` | `RAW Develop` / `Develop Filter` | Gesso, Stilus | 163 / 0 / 6 | Adobe product name |
| `glossary:cc-libraries` | `Creative Cloud Libraries` / `CC Libraries` / `Libraries` | `Brand Kit & Asset Library` | Stilus, Gesso | 27 / 54 / 0 | Adobe CC service |
| `glossary:neural-filters` | `Neural Filters` | `AI Filters` | Gesso | 54 / 0 / 0 | Adobe trademark |

## 2. Kept verbatim (`Status: same`)

| Term | Apps | Inventory hits | Disposition |
| --- | --- | :---: | --- |
| `Layers` | Stilus, Gesso | standard | keep-verbatim |

## 3. Omitted (`Status: omitted`)

| Reference term | Inventory hits | Disposition | Reason |
| --- | :---: | --- | --- |
| `Creative Cloud` | 1 | omit-cloud-service | excluded:cloud |
| `Adobe Stock` | 1 | omit-cloud-service | excluded:cloud |
"""

BASE_BACKLOG = """# Backlog

**History.** B-001 was promoted and retired.

## Entries

- [B-047] Content Credentials -- app: suite -- source: parity-c2pa -- added: 2026-09-26
"""

BASE_TODO13 = """# TODO-13

## Implementation Order

| Order | Section | Deliverable | Depends On | Status |
| :---: | :-----: | --- | --- | :----: |
| 1 | §1 | Format | D00 T07 §4 | [x] |
| 2 | §2 | Checker | §1 | [ ] |
| 3 | §7 | Citations | §1 | [ ] |
| 4 | §3 | Stilus map | §2 | [ ] |
| 5 | §6 | Helpers | §2 | [ ] |
| 6 | §4 | Gesso map | §3 | [ ] |
| 7 | §5 | Albumen map | §2 | [ ] |

## 1. Format
## 2. Checker
## 3. Stilus
"""


def build_valid_map(
    capture_rel: str,
    *,
    ref_prog: str = "Illustrator",
    cap_ver: str = "30.8",
    baseline_name: str = "illustrator-30.8.md",
    baseline_note: str = "same",
    part_sources_override: str | None = None,
) -> str:
    ps_line = part_sources_override if part_sources_override is not None else f"driven: {capture_rel}"
    return f"""# Stilus Layout Map

- **App:** Stilus
- **Reference program and captured version:** {ref_prog} {cap_ver}
- **Parity baseline:** `{baseline_name}`
- **Part sources:** {ps_line}

## 1. Menus

### File

| Context | Ref order | Order | Ref path | Inventory id | Our id | Our label | Shortcut | Status | Availability | Source | Baseline note | Notes |
| --- | :---: | :---: | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `default` | 1 | 1 | `File > New` | `AI-0960` | `file.new` | `New` | `Ctrl+N` | `same` | `built` | `driven` | `{baseline_note}` |  |
| `default` | 2 | 2 | `File > Save` | `AI-0961` | `file.save` | `Save` | `Ctrl+S` | `same` | `built` | `driven` | `{baseline_note}` |  |
| `default` | `null` | 3 | `---` | `null` | `sep.file_own` | `---` | `null` | `own` | `built` | `driven` | `{baseline_note}` | `analog:File > Save` |
| `default` | `null` | 4 | `null` | `null` | `file.export_webp` | `Export WebP` | `null` | `own` | `planned: D01 T13 §3` | `driven` | `{baseline_note}` | `analog:File > Save` |
| `default` | 3 | `null` | `File > Share for Review` | `AI-0963` | `null` | `null` | `null` | `omitted` | `n/a` | `driven` | `{baseline_note}` | `operator decision 2026-09-26` |

### Object

| Context | Ref order | Order | Ref path | Inventory id | Our id | Our label | Shortcut | Status | Availability | Source | Baseline note | Notes |
| --- | :---: | :---: | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `default` | 1 | 1 | `Object > Image Trace` | `AI-0962` | `object.vector_trace` | `Vector Trace` | `null` | `renamed` | `planned: D01 T13 §3` | `driven` | `{baseline_note}` | `glossary:image-trace` |

## 2. Tools

| Context | Group | Ref order | Order | Tool | Default in group | Inventory id | Our id | Our label | Shortcut | Shift cycle | Status | Availability | Source | Baseline note | Notes |
| --- | --- | :---: | :---: | --- | :---: | --- | --- | --- | --- | :---: | --- | --- | --- | --- | --- |
| `default` | `Selection` | 1 | 1 | `Selection tool` | `yes` | `AI-0001` | `tool.select` | `Selection` | `V` | `no` | `same` | `built` | `driven` | `{baseline_note}` |  |
| `default` | `Shape` | 1 | 1 | `Rectangle tool` | `yes` | `AI-0099` | `tool.rectangle` | `Rectangle` | `M` | `yes` | `same` | `built` | `driven` | `{baseline_note}` |  |
| `default` | `Shape` | 2 | 2 | `Ellipse tool` | `no` | `AI-0100` | `tool.ellipse` | `Ellipse` | `M` | `yes` | `same` | `built` | `driven` | `{baseline_note}` |  |

## 3. Options bar

| Context | Tool id | Ref order | Order | Control | Control kind | Inventory id | Our id | Our label | Default | Status | Availability | Source | Baseline note | Notes |
| --- | --- | :---: | :---: | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `default` | `tool.select` | 1 | 1 | `X coordinate` | `NumberBox` | `AI-0237` | `opt.select.x` | `X` | `0 px` | `same` | `built` | `driven` | `{baseline_note}` |  |

## 4. Panels

| Context | Panel | Dock side | Column | Tab group | Ref order | Order | Collapsed | Item kind | Inventory id | Our id | Our label | Shortcut | Status | Availability | Source | Baseline note | Notes |
| --- | --- | --- | :---: | :---: | :---: | :---: | :---: | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `default` | `Layers` | `right` | 1 | 1 | 1 | 1 | `no` | `panel` | `AI-0822` | `panel.layers` | `Layers` | `F7` | `same` | `built` | `driven` | `{baseline_note}` |  |
| `default` | `Magic Wand` | `right` | 1 | 2 | 1 | 1 | `no` | `panel` | `null` | `panel.magic_wand` | `Magic Wand` | `null` | `same` | `built` | `driven` | `{baseline_note}` |  |
| `default` | `Magic Wand` | `right` | 1 | 2 | 2 | 2 | `no` | `panel-menu` | `AI-0107` | `panel.magic_wand.tol` | `Tolerance` | `null` | `same` | `built` | `driven` | `{baseline_note}` |  |
| `default` | `Pathfinder` | `right` | 1 | 3 | 1 | 1 | `no` | `panel` | `null` | `panel.pathfinder` | `Pathfinder` | `null` | `same` | `built` | `driven` | `{baseline_note}` |  |
| `default` | `Pathfinder` | `right` | 1 | 3 | 2 | 2 | `no` | `panel-menu` | `AI-0202` | `panel.pathfinder.compound` | `Make Compound Shape` | `null` | `same` | `built` | `driven` | `{baseline_note}` |  |

## 5. Dialogs

| Context | Dialog id | Dialog | Group | Ref order | Order | Tab order | Control | Control kind | Inventory id | Our id | Our label | Default | Shortcut | Button order | Status | Availability | Source | Baseline note | Notes |
| --- | --- | --- | --- | :---: | :---: | :---: | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `default` | `dlg.new_document` | `New Document` | `Dimensions` | 1 | 1 | 1 | `New Document Width` | `NumberBox` | `AI-0957` | `dlg.new.width` | `Width` | `1920 px` | `Alt+W` | `Cancel, Create` | `same` | `built` | `driven` | `{baseline_note}` |  |
| `default` | `dlg.prefs_general` | `Preferences: General` | `UI` | 1 | 1 | 1 | `General UI Preference` | `CheckBox` | `AI-0958` | `dlg.prefs.ui` | `General UI Preference` | `on` | `Alt+W` | `Cancel, OK` | `same` | `built` | `driven` | `{baseline_note}` |  |

## 6. Terminology

### Core terms

| Ref term | Inventory id | Our id | Isotone term | Status | Availability | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| `Image Trace` | `AI-0962` | `term.image_trace` | `Vector Trace` | `renamed` | `planned: D01 T13 §3` | `glossary:image-trace` |

### Isotone-only terms

| Ref term | Inventory id | Our id | Isotone term | Status | Availability | Notes |
| --- | --- | --- | --- | --- | --- | --- |
| `null` | `null` | `term.iso_grid` | `Isotone Grid` | `own` | `built` | Closest concept: document grid |

## 7. Shortcuts

| Context | Profile | Scope | Ref order | Order | Shortcut | Inventory id | Our id | Action | Status | Availability | Source | Baseline note | Notes |
| --- | --- | --- | :---: | :---: | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `default` | `illustrator` | `global` | 1 | 1 | `Space` | `AI-0898` | `view.temp_pan` | `Hand tool` | `same` | `built` | `driven` | `{baseline_note}` | Hold to pan |
| `default` | `coreldraw` | `global` | 1 | 1 | `F6` | `AI-0099` | `tool.rectangle` | `Rectangle` | `same` | `built` | `docs:https://example.com/corel` | `{baseline_note}` | Alt profile override |
| `default` | `coreldraw` | `dialog:dlg.new_document` | 2 | 2 | `Alt+W` | `AI-0957` | `dlg.new.width` | `Width` | `same` | `built` | `docs:https://example.com/corel` | `{baseline_note}` | Dialog override |
| `default` | `coreldraw` | `dialog:dlg.prefs_general` | 3 | 3 | `Alt+W` | `AI-0958` | `dlg.prefs.ui` | `General UI Preference` | `same` | `built` | `docs:https://example.com/corel` | `{baseline_note}` | Cross-dialog reuse |
"""


def run_self_test() -> int:
    passed = 0
    failed = 0

    def check_case(name: str, ok: bool, detail: str = "") -> None:
        nonlocal passed, failed
        if ok:
            passed += 1
        else:
            failed += 1
            print(f"FAIL [{name}]: {detail}")

    with tempfile.TemporaryDirectory() as tmp_str:
        tmp = Path(tmp_str)
        maps_dir = tmp / "maps"
        inv_dir = tmp / "sources"
        todo_dir = tmp / "todo"
        (todo_dir / "01-core").mkdir(parents=True)
        maps_dir.mkdir()
        inv_dir.mkdir()

        cap_dir = tmp / "sources"
        cap_dir.mkdir(exist_ok=True)
        full_capture_parts = {
            "Menus": [
                "File > New",
                "File > Save",
                "File > Share for Review",
                "Object > Image Trace",
                "Object > Creative Cloud Libraries",
                "Edit > Save",
            ],
            "Tools": ["Selection tool", "Rectangle tool", "Ellipse tool"],
            "Options bar": ["Selection tool > X coordinate"],
            "Panels": [
                "Layers",
                "Magic Wand",
                "Magic Wand > Tolerance",
                "Pathfinder",
                "Pathfinder > Make Compound Shape",
            ],
            "Dialogs": [
                "New Document > New Document Width",
                "Preferences: General > General UI Preference",
            ],
            "Terminology": ["Image Trace"],
            "Shortcuts": ["Space > Hand tool"],
        }
        for ver_tag in ("30.8", "31.0", "32.1"):
            (cap_dir / f"illustrator-{ver_tag}.json").write_text(
                json.dumps({"program": "Illustrator", "version": ver_tag, "parts": full_capture_parts}),
                encoding="utf-8",
            )
        (cap_dir / "illustrator-30.8.2.json").write_text(
            json.dumps({"program": "Illustrator", "version": "30.8.2", "parts": full_capture_parts}),
            encoding="utf-8",
        )
        (tmp / "README.md").write_text("# Not a capture\n", encoding="utf-8")
        (inv_dir / "illustrator-30.8.md").write_text(BASE_INVENTORY, encoding="utf-8")
        glossary_path = maps_dir / "glossary.md"
        glossary_path.write_text(BASE_GLOSSARY, encoding="utf-8")
        backlog_path = todo_dir / "backlog.md"
        backlog_path.write_text(BASE_BACKLOG, encoding="utf-8")
        todo13_path = todo_dir / "01-core" / "TODO-13-isotone-layout-maps.md"
        todo13_path.write_text(BASE_TODO13, encoding="utf-8")

        observed_rules: set[str] = set()

        def record_rules(errs_list: list[str]) -> None:
            for e_msg in errs_list:
                m_rule = re.match(r"^.+?:\d+:\s*([a-z0-9-]+):", e_msg)
                if m_rule:
                    observed_rules.add(m_rule.group(1))

        def run_on(map_text: str | None, *, todo13_text: str = BASE_TODO13, inv_text: str = BASE_INVENTORY) -> tuple[int, list[str], list[str]]:
            for old in maps_dir.glob("*.md"):
                if old.name != "glossary.md":
                    old.unlink()
            (inv_dir / "illustrator-30.8.md").write_text(inv_text, encoding="utf-8")
            todo13_path.write_text(todo13_text, encoding="utf-8")
            if map_text is not None:
                (maps_dir / "stilus.md").write_text(map_text, encoding="utf-8")
            rc_v, errs_v, sums_v = run_check(
                maps_dir=maps_dir,
                inventory_dir=inv_dir,
                glossary_path=glossary_path,
                backlog_path=backlog_path,
                todo_dir=todo_dir,
                repo_root=tmp,
            )
            record_rules(errs_v)
            return rc_v, errs_v, sums_v

        valid_txt = build_valid_map("sources/illustrator-30.8.json")

        # 1. Empty maps dir before any map section is stamped -> exit 0
        rc, errs, sums = run_on(None)
        check_case("empty-maps-ok", rc == 0 and "0 map(s) present" in sums[0], f"rc={rc} errs={errs} sums={sums}")

        # 2. Valid baseline map -> exit 0 and EXACT all-7-part + all-4-status + 14/14 inventory counts (with Tolerance panel child!)
        rc, errs, sums = run_on(valid_txt)
        expected_sum = (
            "layout-map: stilus.md -- "
            "parts(Menus=6, Tools=3, Options bar=1, Panels=5, Dialogs=2, Terminology=2, Shortcuts=4); "
            "status(same=17, renamed=2, own=3, omitted=1); inventory 14/14"
        )
        check_case("valid-map-exact-counts", rc == 0 and not errs and sums == [expected_sum], f"rc={rc} errs={errs} sums={sums}")

        # 3. Wrong reference program, wrong baseline, filename/App mismatch, non-capture README.md, unrecognized capture scope, unsupported driven source
        rc, errs, _ = run_on(build_valid_map("sources/illustrator-30.8.json", ref_prog="Photoshop"))
        check_case("app-reference-mismatch", rc == 1 and any("app-reference-mismatch" in e for e in errs), f"errs={errs}")

        (inv_dir / "photoshop-27.10.md").write_text(BASE_INVENTORY, encoding="utf-8")
        rc, errs, _ = run_on(build_valid_map("sources/illustrator-30.8.json", baseline_name="photoshop-27.10.md"))
        check_case("app-baseline-mismatch", rc == 1 and any("app-baseline-mismatch" in e for e in errs), f"errs={errs}")

        rc, errs, _ = run_on(valid_txt.replace("- **App:** Stilus", "- **App:** Gesso"))
        check_case("app-filename-mismatch", rc == 1 and any("app-filename-mismatch" in e for e in errs), f"errs={errs}")

        rc, errs, _ = run_on(build_valid_map("README.md"))
        check_case("non-capture-readme-fails", rc == 1 and any("bad-source" in e for e in errs), f"errs={errs}")

        rc, errs, _ = run_on(build_valid_map("sources/illustrator-30.8.2.json", cap_ver="30.8"))
        check_case("stale-capture-version-filename-fails", rc == 1 and any("bad-source" in e for e in errs), f"errs={errs}")

        (cap_dir / "illustrator-30.8.json").write_text("{}", encoding="utf-8")
        rc, errs, _ = run_on(valid_txt)
        check_case("empty-capture-json-fails", rc == 1 and any("bad-source" in e for e in errs), f"errs={errs}")

        (cap_dir / "illustrator-30.8.json").write_text('{"n": ' + ("9" * 10000) + "}", encoding="utf-8")
        rc, errs, _ = run_on(valid_txt)
        check_case("huge-int-capture-json-fails", rc == 1 and any("bad-source" in e for e in errs), f"errs={errs}")

        # Menu-only capture linked unscoped must NOT credit Tools/Dialogs as driven!
        (cap_dir / "illustrator-30.8.json").write_text(
            json.dumps({"program": "Illustrator", "version": "30.8", "parts": {"Menus": ["File > New"]}}),
            encoding="utf-8",
        )
        rc, errs, _ = run_on(valid_txt)
        check_case("partial-capture-json-unscoped-fails", rc == 1 and any("unsupported-driven-source" in e for e in errs), f"errs={errs}")

        rc, errs, _ = run_on(build_valid_map("sources/illustrator-30.8.json", part_sources_override="Tools: driven: sources/illustrator-30.8.json"))
        check_case("scoped-capture-missing-part-fails", rc == 1 and any("bad-source" in e for e in errs), f"errs={errs}")

        # Boolean / non-collection part payload must be rejected
        (cap_dir / "illustrator-30.8.json").write_text(
            json.dumps({"program": "Illustrator", "version": "30.8", "parts": {"Menus": True}}),
            encoding="utf-8",
        )
        rc, errs, _ = run_on(valid_txt)
        check_case("boolean-part-capture-fails", rc == 1 and any("bad-source" in e for e in errs), f"errs={errs}")

        # Row-level provenance: Menus capture missing 'File > Save' must reject driven 'File > Save' row!
        missing_save_parts = dict(full_capture_parts)
        missing_save_parts["Menus"] = [m for m in full_capture_parts["Menus"] if m != "File > Save"]
        (cap_dir / "illustrator-30.8.json").write_text(
            json.dumps({"program": "Illustrator", "version": "30.8", "parts": missing_save_parts}),
            encoding="utf-8",
        )
        rc, errs, _ = run_on(valid_txt)
        check_case(
            "uncaptured-row-marked-driven-fails",
            rc == 1 and any("unsupported-driven-source" in e and "File > Save" in e for e in errs),
            f"errs={errs}",
        )

        # Bound-pair provenance for Shortcuts, Panels, and Dialogs: split/mismatched halves must NOT certify a driven row!
        bad_sc_parts = dict(full_capture_parts)
        bad_sc_parts["Shortcuts"] = ["Space > Other action", "Hand tool"]
        (cap_dir / "illustrator-30.8.json").write_text(
            json.dumps({"program": "Illustrator", "version": "30.8", "parts": bad_sc_parts}),
            encoding="utf-8",
        )
        rc, errs, _ = run_on(valid_txt)
        check_case(
            "uncaptured-shortcut-binding-fails",
            rc == 1 and any("unsupported-driven-source" in e and "Space > Hand tool" in e for e in errs),
            f"errs={errs}",
        )

        bad_panel_parts = dict(full_capture_parts)
        bad_panel_parts["Panels"] = [p for p in full_capture_parts["Panels"] if p != "Magic Wand > Tolerance"] + ["Layers > Tolerance", "Tolerance"]
        (cap_dir / "illustrator-30.8.json").write_text(
            json.dumps({"program": "Illustrator", "version": "30.8", "parts": bad_panel_parts}),
            encoding="utf-8",
        )
        rc, errs, _ = run_on(valid_txt)
        check_case(
            "uncaptured-panel-child-wrong-parent-fails",
            rc == 1 and any("unsupported-driven-source" in e and "magic wand > tolerance" in e.lower() for e in errs),
            f"errs={errs}",
        )

        bad_dlg_parts = dict(full_capture_parts)
        bad_dlg_parts["Dialogs"] = [d for d in full_capture_parts["Dialogs"] if d != "New Document > New Document Width"] + ["Other Dialog > New Document Width", "New Document Width"]
        (cap_dir / "illustrator-30.8.json").write_text(
            json.dumps({"program": "Illustrator", "version": "30.8", "parts": bad_dlg_parts}),
            encoding="utf-8",
        )
        rc, errs, _ = run_on(valid_txt)
        check_case(
            "uncaptured-dialog-control-wrong-dialog-fails",
            rc == 1 and any("unsupported-driven-source" in e and "New Document > New Document Width" in e for e in errs),
            f"errs={errs}",
        )

        # Options bar bound-pair provenance: Rectangle tool capture must NOT certify Selection tool's X coordinate!
        bad_opt_parts: dict[str, object] = dict(full_capture_parts)
        bad_opt_parts["Options bar"] = [{"tool": "Rectangle tool", "control": "X coordinate"}]
        (cap_dir / "illustrator-30.8.json").write_text(
            json.dumps({"program": "Illustrator", "version": "30.8", "parts": bad_opt_parts}),
            encoding="utf-8",
        )
        rc, errs, _ = run_on(valid_txt)
        check_case(
            "uncaptured-options-bar-wrong-tool-fails",
            rc == 1 and any("unsupported-driven-source" in e and "Selection tool > X coordinate" in e for e in errs),
            f"errs={errs}",
        )

        # Omitted panel child provenance: parent-only capture must NOT certify omitted panel child AI-0107!
        omitted_child_map = valid_txt.replace(
            "| `default` | `Magic Wand` | `right` | 1 | 2 | 2 | 2 | `no` | `panel-menu` | `AI-0107` | `panel.magic_wand.tol` | `Tolerance` | `null` | `same` | `built` | `driven` | `same` |  |",
            "| `default` | `Magic Wand` | `right` | 1 | 2 | 2 | `null` | `no` | `panel-menu` | `AI-0107` | `null` | `null` | `null` | `omitted` | `n/a` | `driven` | `same` | `operator decision 2026-09-26` |",
        )
        parent_only_panels = dict(full_capture_parts)
        parent_only_panels["Panels"] = [p for p in full_capture_parts["Panels"] if p != "Magic Wand > Tolerance"]
        (cap_dir / "illustrator-30.8.json").write_text(
            json.dumps({"program": "Illustrator", "version": "30.8", "parts": parent_only_panels}),
            encoding="utf-8",
        )
        rc, errs, _ = run_on(omitted_child_map)
        check_case(
            "uncaptured-omitted-panel-child-fails",
            rc == 1 and any("unsupported-driven-source" in e and "magic wand > tolerance" in e.lower() for e in errs),
            f"errs={errs}",
        )

        # Wrong structured entity type in Options bar (panel record cannot certify a tool control)
        wrong_entity_opt: dict[str, object] = dict(full_capture_parts)
        wrong_entity_opt["Options bar"] = [{"panel": "Selection tool", "item": "X coordinate"}]
        (cap_dir / "illustrator-30.8.json").write_text(
            json.dumps({"program": "Illustrator", "version": "30.8", "parts": wrong_entity_opt}),
            encoding="utf-8",
        )
        rc, errs, _ = run_on(valid_txt)
        check_case(
            "wrong-entity-type-in-options-bar-fails",
            rc == 1 and any("unsupported-driven-source" in e for e in errs),
            f"errs={errs}",
        )

        # Glossary-renamed panel child must match REFERENCE inventory feature, NOT the Isotone replacement label!
        renamed_panel_inv = BASE_INVENTORY + "| `AI-0969` | Magic Wand: Image Trace | panel-menu | Magic Wand panel |\n"
        renamed_panel_map = valid_txt.replace(
            "| `default` | `Magic Wand` | `right` | 1 | 2 | 2 | 2 | `no` | `panel-menu` | `AI-0107` | `panel.magic_wand.tol` | `Tolerance` | `null` | `same` | `built` | `driven` | `same` |  |",
            "| `default` | `Magic Wand` | `right` | 1 | 2 | 2 | 2 | `no` | `panel-menu` | `AI-0107` | `panel.magic_wand.tol` | `Tolerance` | `null` | `same` | `built` | `driven` | `same` |  |\n"
            "| `default` | `Magic Wand` | `right` | 1 | 2 | 3 | 3 | `no` | `panel-menu` | `AI-0969` | `panel.magic_wand.trace` | `Vector Trace` | `null` | `renamed` | `planned: D01 T13 §3` | `driven` | `same` | `glossary:image-trace` |",
        )
        ref_label_panels = dict(full_capture_parts)
        ref_label_panels["Panels"] = list(full_capture_parts["Panels"]) + ["Magic Wand > Image Trace"]
        (cap_dir / "illustrator-30.8.json").write_text(
            json.dumps({"program": "Illustrator", "version": "30.8", "parts": ref_label_panels}),
            encoding="utf-8",
        )
        rc, errs, _ = run_on(renamed_panel_map, inv_text=renamed_panel_inv)
        check_case("renamed-panel-child-ref-label-passes", rc == 0 and not errs, f"rc={rc} errs={errs}")

        repl_only_panels = dict(full_capture_parts)
        repl_only_panels["Panels"] = list(full_capture_parts["Panels"]) + ["Magic Wand > Vector Trace"]
        (cap_dir / "illustrator-30.8.json").write_text(
            json.dumps({"program": "Illustrator", "version": "30.8", "parts": repl_only_panels}),
            encoding="utf-8",
        )
        rc, errs, _ = run_on(renamed_panel_map, inv_text=renamed_panel_inv)
        check_case(
            "renamed-panel-child-replacement-only-fails",
            rc == 1 and any("unsupported-driven-source" in e and "Magic Wand > Image Trace" in e for e in errs),
            f"errs={errs}",
        )

        # Real inventory pattern 'Magic Wand options: Use All Layers' strips up to ':' -> 'Magic Wand > Use All Layers'
        opt_colon_inv = BASE_INVENTORY + "| `AI-0010` | Magic Wand options: Use All Layers | panel-menu | Magic Wand panel |\n"
        opt_colon_map = valid_txt.replace(
            "| `default` | `Magic Wand` | `right` | 1 | 2 | 2 | 2 | `no` | `panel-menu` | `AI-0107` | `panel.magic_wand.tol` | `Tolerance` | `null` | `same` | `built` | `driven` | `same` |  |",
            "| `default` | `Magic Wand` | `right` | 1 | 2 | 2 | 2 | `no` | `panel-menu` | `AI-0107` | `panel.magic_wand.tol` | `Tolerance` | `null` | `same` | `built` | `driven` | `same` |  |\n"
            "| `default` | `Magic Wand` | `right` | 1 | 2 | 3 | 3 | `no` | `panel-menu` | `AI-0010` | `panel.magic_wand.use_all_layers` | `Use All Layers` | `null` | `same` | `built` | `driven` | `same` |  |",
        )
        opt_colon_panels = dict(full_capture_parts)
        opt_colon_panels["Panels"] = list(full_capture_parts["Panels"]) + ["Magic Wand > Use All Layers"]
        (cap_dir / "illustrator-30.8.json").write_text(
            json.dumps({"program": "Illustrator", "version": "30.8", "parts": opt_colon_panels}),
            encoding="utf-8",
        )
        rc, errs, _ = run_on(opt_colon_map, inv_text=opt_colon_inv)
        check_case("panel-child-options-colon-prefix-passes", rc == 0 and not errs, f"rc={rc} errs={errs}")

        # Foreign panel record in Terminology must be rejected (strict key-set check)
        bad_term_parts: dict[str, object] = dict(full_capture_parts)
        bad_term_parts["Terminology"] = [{"panel": "Libraries", "name": "Libraries"}]
        (cap_dir / "illustrator-30.8.json").write_text(
            json.dumps({"program": "Illustrator", "version": "30.8", "parts": bad_term_parts}),
            encoding="utf-8",
        )
        rc, errs, _ = run_on(build_valid_map("sources/illustrator-30.8.json", part_sources_override="Terminology: driven: sources/illustrator-30.8.json"))
        check_case("foreign-panel-record-in-terminology-fails", rc == 1 and any("bad-source" in e for e in errs), f"errs={errs}")

        # Cross-version panel child: unchanged real-shape AI-0834 ('Reverse Order' in 'Layers panel menu') passes, moving it to Magic Wand fails
        rev_inv = BASE_INVENTORY + "| `AI-0834` | Reverse Order | panel-menu | Layers panel menu |\n"
        v31_panels_ok = dict(full_capture_parts)
        v31_panels_ok["Panels"] = list(full_capture_parts["Panels"]) + ["Layers > Reverse Order", "Magic Wand > Reverse Order"]
        (cap_dir / "illustrator-31.0.json").write_text(
            json.dumps({"program": "Illustrator", "version": "31.0", "parts": v31_panels_ok}),
            encoding="utf-8",
        )
        unchanged_panel_v31 = build_valid_map("sources/illustrator-31.0.json", cap_ver="31.0", baseline_note="same-in-31.0").replace(
            "| `default` | `Layers` | `right` | 1 | 1 | 1 | 1 | `no` | `panel` | `AI-0822` | `panel.layers` | `Layers` | `F7` | `same` | `built` | `driven` | `same-in-31.0` |  |",
            "| `default` | `Layers` | `right` | 1 | 1 | 1 | 1 | `no` | `panel` | `AI-0822` | `panel.layers` | `Layers` | `F7` | `same` | `built` | `driven` | `same-in-31.0` |  |\n"
            "| `default` | `Layers` | `right` | 1 | 1 | 2 | 2 | `no` | `panel-menu` | `AI-0834` | `panel.layers.reverse_order` | `Reverse Order` | `null` | `same` | `built` | `driven` | `same-in-31.0` |  |",
        )
        rc, errs, _ = run_on(unchanged_panel_v31, inv_text=rev_inv)
        check_case("cross-version-panel-child-unchanged-passes", rc == 0 and not errs, f"rc={rc} errs={errs}")

        moved_rev_v31 = build_valid_map("sources/illustrator-31.0.json", cap_ver="31.0", baseline_note="same-in-31.0").replace(
            "| `default` | `Magic Wand` | `right` | 1 | 2 | 2 | 2 | `no` | `panel-menu` | `AI-0107` | `panel.magic_wand.tol` | `Tolerance` | `null` | `same` | `built` | `driven` | `same-in-31.0` |  |",
            "| `default` | `Magic Wand` | `right` | 1 | 2 | 2 | 2 | `no` | `panel-menu` | `AI-0107` | `panel.magic_wand.tol` | `Tolerance` | `null` | `same` | `built` | `driven` | `same-in-31.0` |  |\n"
            "| `default` | `Magic Wand` | `right` | 1 | 2 | 3 | 3 | `no` | `panel-menu` | `AI-0834` | `panel.layers.reverse_order` | `Reverse Order` | `null` | `same` | `built` | `driven` | `same-in-31.0` |  |",
        )
        rc, errs, _ = run_on(moved_rev_v31, inv_text=rev_inv)
        check_case(
            "cross-version-panel-child-parent-move-fails",
            rc == 1 and any("unreconciled-version-change" in e and "AI-0834" in e for e in errs),
            f"errs={errs}",
        )

        # Overlapping panel names: moving AI-0460 from 'Color Guide panel menu' to 'Color' must fail unreconciled-version-change
        cg_inv = BASE_INVENTORY + "| `AI-0460` | Show Tints/Shades | panel-menu | Color Guide panel menu |\n"
        v31_cg_parts = dict(full_capture_parts)
        v31_cg_parts["Panels"] = list(full_capture_parts["Panels"]) + ["Color", "Color > Show Tints/Shades"]
        (cap_dir / "illustrator-31.0.json").write_text(
            json.dumps({"program": "Illustrator", "version": "31.0", "parts": v31_cg_parts}),
            encoding="utf-8",
        )
        moved_cg_v31 = build_valid_map("sources/illustrator-31.0.json", cap_ver="31.0", baseline_note="same-in-31.0").replace(
            "| `default` | `Pathfinder` | `right` | 1 | 3 | 2 | 2 | `no` | `panel-menu` | `AI-0202` | `panel.pathfinder.compound` | `Make Compound Shape` | `null` | `same` | `built` | `driven` | `same-in-31.0` |  |",
            "| `default` | `Pathfinder` | `right` | 1 | 3 | 2 | 2 | `no` | `panel-menu` | `AI-0202` | `panel.pathfinder.compound` | `Make Compound Shape` | `null` | `same` | `built` | `driven` | `same-in-31.0` |  |\n"
            "| `default` | `Color` | `right` | 1 | 4 | 1 | 1 | `no` | `panel` | `null` | `panel.color` | `Color` | `null` | `same` | `built` | `driven` | `same-in-31.0` |  |\n"
            "| `default` | `Color` | `right` | 1 | 4 | 2 | 2 | `no` | `panel-menu` | `AI-0460` | `panel.color.tints` | `Show Tints/Shades` | `null` | `same` | `built` | `driven` | `same-in-31.0` |  |",
        )
        rc, errs, _ = run_on(moved_cg_v31, inv_text=cg_inv)
        check_case(
            "cross-version-overlapping-panel-name-move-fails",
            rc == 1 and any("unreconciled-version-change" in e and "AI-0460" in e for e in errs),
            f"errs={errs}",
        )

        # Unchanged verbatim pinned Illustrator & Lightroom panel-option records (AI-0010, AI-0179, AI-0390, AI-0499, AI-0660, LR-0383/LR-0386/LR-0398, LR-0781) must PASS cross-version validation
        subpath_inv = (
            BASE_INVENTORY
            + "| `AI-0010` | Magic Wand options: Use All Layers | panel-option | Window > Magic Wand menu |\n"
            + "| `AI-0179` | Shape Properties (Transform/Properties panel) | panel-option | Transform panel > Shape Properties |\n"
            + "| `AI-0390` | Middle Eastern and South Asian composers and features | panel-option | Paragraph/Character panels |\n"
            + "| `AI-0499` | Gradient presets (30.0) | panel-option | Gradient panel dropdown |\n"
            + "| `AI-0660` | 3D Lighting: presets Standard, Diffuse, Top Left, Right | panel-option | 3D and Materials > Lighting |\n"
            + "| `LR-0781` | Blending | panel-option | Develop > Color Grading |\n\n"
            + "## Metadata panel and metadata operations\n\n"
            + "| ID | Feature | Kind | Where |\n"
            + "| --- | --- | --- | --- |\n"
            + "| `LR-0383` | Metadata panel | panel | Library right |\n"
            + "| `LR-0386` | Metadata panel view EXIF | panel-option | View menu |\n"
            + "| `LR-0398` | Field Filename | panel-option | File section |\n"
            + "| `LR-0402` | Field Title | panel-option | Basic |\n\n"
            + "## Slideshow module\n\n"
            + "| ID | Feature | Kind | Where |\n"
            + "| --- | --- | --- | --- |\n"
            + "| `LR-1163` | Text style presets | panel-option | Type panel |\n"
            + "| `LR-1179` | Collections in Slideshow | panel | Slideshow left |\n"
            + "| `LR-1183` | Layout guides and margins | panel-option | Layout |\n\n"
            + "## Catalog panel, Folders panel, virtual copies, video\n\n"
            + "| ID | Feature | Kind | Where |\n"
            + "| --- | --- | --- | --- |\n"
            + "| `LR-0485` | Catalog panel | panel | Library left |\n"
            + "| `LR-0493` | Folders panel | panel | Library left |\n"
            + "| `LR-0494` | Volume information display | panel-option | Volume header |\n\n"
            + "## Assisted Culling\n\n"
            + "| ID | Feature | Kind | Where |\n"
            + "| --- | --- | --- | --- |\n"
            + "| `LR-0279` | Assisted Culling | panel | Library |\n"
            + "| `LR-0282` | Subject Focus | panel-option | Select section |\n"
            + "| `LR-0291` | Auto Stack button | panel-option | Organize Results |\n\n"
            + "## B03 Select and Mask workspace\n\n"
            + "| ID | Feature | Kind | Where |\n"
            + "| --- | --- | --- | --- |\n"
            + "| `PS-A-0549` | Select and Mask workspace | panel | Select > Select and Mask |\n"
            + "| `PS-A-0556` | View Mode Onion Skin (O) | panel-option | Properties |\n"
            + "| `PS-A-0581` | Decontaminate Colors | panel-option | Output Settings |\n\n"
            + "## Workspace, UI and Window menu\n\n"
            + "| ID | Feature | Kind | Where |\n"
            + "| --- | --- | --- | --- |\n"
            + "| `PS-B-1331` | Contextual Task Bar | panel | Window > Contextual Task Bar |\n"
            + "| `PS-B-1333` | Prompt field | panel-option | Contextual Task Bar |\n"
            + "| `PS-B-1357` | Properties panel | panel | Window > Properties |\n\n"
            + "## Character and Paragraph Styles\n\n"
            + "| ID | Feature | Kind | Where |\n"
            + "| --- | --- | --- | --- |\n"
            + "| `PS-A-1590` | Paragraph Styles panel | panel | Window > Paragraph Styles |\n"
            + "| `PS-A-1594` | Load Styles / Save Default Type Styles | command | Panel menu |\n\n"
            + "## Workspace and Artboards\n\n"
            + "| ID | Feature | Kind | Where |\n"
            + "| --- | --- | --- | --- |\n"
            + "| `AI-1199` | Control panel | panel | Window > Control |\n"
            + "| `AI-0853` | Move / Copy artwork with artboard | panel-option | Artboard tool Control panel |\n"
            + "| `AI-1284` | Retype prompt | panel-option | Properties on generated art |\n"
            + "| `PS-A-1456` | Remove Background | panel-option | Properties Quick Actions and Contextual Task Bar |\n"
        )
        v31_sub_parts = dict(full_capture_parts)
        v31_sub_parts["Panels"] = list(full_capture_parts["Panels"]) + [
            "Magic Wand > Use All Layers",
            "Transform",
            "Transform > Shape Properties",
            "Paragraph",
            "Paragraph > Middle Eastern and South Asian composers and features",
            "Gradient",
            "Gradient > presets",
            "3D and Materials",
            "3D and Materials > 3D Lighting: presets Standard, Diffuse, Top Left, Right",
            "Metadata",
            "Metadata > panel view EXIF",
            "Metadata > Field Filename",
            "Metadata > Field Title",
            "Metadata > Subject Focus",
            "Basic",
            "Basic > Field Title",
            "Type",
            "Type > Text style presets",
            "Layers > Text style presets",
            "Collections in Slideshow",
            "Layout",
            "Layout > guides and margins",
            "Catalog",
            "Catalog > Volume information display",
            "Folders",
            "Folders > Volume information display",
            "Assisted Culling",
            "Assisted Culling > Subject Focus",
            "Assisted Culling > Auto Stack button",
            "Organize Results",
            "Organize Results > Auto Stack button",
            "Select and Mask workspace",
            "Select and Mask workspace > View Mode Onion Skin",
            "Select and Mask workspace > Decontaminate Colors",
            "Output Settings",
            "Output Settings > Decontaminate Colors",
            "Properties",
            "Properties > View Mode Onion Skin",
            "Properties > Load Styles / Save Default Type Styles",
            "Properties > Move / Copy artwork with artboard",
            "Properties > Retype prompt",
            "Properties > Remove Background",
            "Control",
            "Control > Move / Copy artwork with artboard",
            "Paragraph Styles",
            "Paragraph Styles > Load Styles / Save Default Type Styles",
            "Contextual Task Bar",
            "Contextual Task Bar > Prompt field",
            "Contextual Task",
            "Contextual Task > Prompt field",
            "Color Grading",
            "Color Grading > Blending",
        ]
        (cap_dir / "illustrator-31.0.json").write_text(
            json.dumps({"program": "Illustrator", "version": "31.0", "parts": v31_sub_parts}),
            encoding="utf-8",
        )
        unchanged_sub_v31 = build_valid_map("sources/illustrator-31.0.json", cap_ver="31.0", baseline_note="same-in-31.0").replace(
            "| `default` | `Magic Wand` | `right` | 1 | 2 | 2 | 2 | `no` | `panel-menu` | `AI-0107` | `panel.magic_wand.tol` | `Tolerance` | `null` | `same` | `built` | `driven` | `same-in-31.0` |  |",
            "| `default` | `Magic Wand` | `right` | 1 | 2 | 2 | 2 | `no` | `panel-menu` | `AI-0107` | `panel.magic_wand.tol` | `Tolerance` | `null` | `same` | `built` | `driven` | `same-in-31.0` |  |\n"
            "| `default` | `Magic Wand` | `right` | 1 | 2 | 3 | 3 | `no` | `panel-menu` | `AI-0010` | `panel.magic_wand.use_all_layers` | `Use All Layers` | `null` | `same` | `built` | `driven` | `same-in-31.0` |  |",
        ).replace(
            "| `default` | `Pathfinder` | `right` | 1 | 3 | 2 | 2 | `no` | `panel-menu` | `AI-0202` | `panel.pathfinder.compound` | `Make Compound Shape` | `null` | `same` | `built` | `driven` | `same-in-31.0` |  |",
            "| `default` | `Pathfinder` | `right` | 1 | 3 | 2 | 2 | `no` | `panel-menu` | `AI-0202` | `panel.pathfinder.compound` | `Make Compound Shape` | `null` | `same` | `built` | `driven` | `same-in-31.0` |  |\n"
            "| `default` | `Transform` | `right` | 1 | 4 | 1 | 1 | `no` | `panel` | `null` | `panel.transform` | `Transform` | `null` | `same` | `built` | `driven` | `same-in-31.0` |  |\n"
            "| `default` | `Transform` | `right` | 1 | 4 | 2 | 2 | `no` | `panel-menu` | `AI-0179` | `panel.transform.shape_props` | `Shape Properties` | `null` | `same` | `built` | `driven` | `same-in-31.0` |  |\n"
            "| `default` | `Paragraph` | `right` | 1 | 5 | 1 | 1 | `no` | `panel` | `null` | `panel.paragraph` | `Paragraph` | `null` | `same` | `built` | `driven` | `same-in-31.0` |  |\n"
            "| `default` | `Paragraph` | `right` | 1 | 5 | 2 | 2 | `no` | `panel-menu` | `AI-0390` | `panel.paragraph.me_sa` | `Middle Eastern and South Asian composers and features` | `null` | `same` | `built` | `driven` | `same-in-31.0` |  |\n"
            "| `default` | `Gradient` | `right` | 1 | 6 | 1 | 1 | `no` | `panel` | `null` | `panel.gradient` | `Gradient` | `null` | `same` | `built` | `driven` | `same-in-31.0` |  |\n"
            "| `default` | `Gradient` | `right` | 1 | 6 | 2 | 2 | `no` | `panel-menu` | `AI-0499` | `panel.gradient.presets` | `Gradient presets` | `null` | `same` | `built` | `driven` | `same-in-31.0` |  |\n"
            "| `default` | `3D and Materials` | `right` | 1 | 7 | 1 | 1 | `no` | `panel` | `null` | `panel.3d_materials` | `3D and Materials` | `null` | `same` | `built` | `driven` | `same-in-31.0` |  |\n"
            "| `default` | `3D and Materials` | `right` | 1 | 7 | 2 | 2 | `no` | `panel-menu` | `AI-0660` | `panel.3d_materials.lighting_presets` | `3D Lighting: presets Standard, Diffuse, Top Left, Right` | `null` | `same` | `built` | `driven` | `same-in-31.0` |  |\n"
            "| `default` | `Metadata` | `right` | 1 | 8 | 1 | 1 | `no` | `panel` | `LR-0383` | `panel.metadata` | `Metadata` | `null` | `same` | `built` | `driven` | `same-in-31.0` |  |\n"
            "| `default` | `Metadata` | `right` | 1 | 8 | 2 | 2 | `no` | `panel-menu` | `LR-0386` | `panel.metadata.exif` | `Metadata panel view EXIF` | `null` | `same` | `built` | `driven` | `same-in-31.0` |  |\n"
            "| `default` | `Metadata` | `right` | 1 | 8 | 3 | 3 | `no` | `panel-menu` | `LR-0398` | `panel.metadata.filename` | `Field Filename` | `null` | `same` | `built` | `driven` | `same-in-31.0` |  |\n"
            "| `default` | `Metadata` | `right` | 1 | 8 | 4 | 4 | `no` | `panel-menu` | `LR-0402` | `panel.metadata.title` | `Field Title` | `null` | `same` | `built` | `driven` | `same-in-31.0` |  |\n"
            "| `default` | `Type` | `right` | 1 | 9 | 1 | 1 | `no` | `panel` | `null` | `panel.type` | `Type` | `null` | `same` | `built` | `driven` | `same-in-31.0` |  |\n"
            "| `default` | `Type` | `right` | 1 | 9 | 2 | 2 | `no` | `panel-menu` | `LR-1163` | `panel.type.presets` | `Text style presets` | `null` | `same` | `built` | `driven` | `same-in-31.0` |  |\n"
            "| `default` | `Collections in Slideshow` | `right` | 1 | 10 | 1 | 1 | `no` | `panel` | `LR-1179` | `panel.slideshow.collections` | `Collections in Slideshow` | `null` | `same` | `built` | `driven` | `same-in-31.0` |  |\n"
            "| `default` | `Layout` | `right` | 1 | 11 | 1 | 1 | `no` | `panel` | `null` | `panel.slideshow.layout` | `Layout` | `null` | `same` | `built` | `driven` | `same-in-31.0` |  |\n"
            "| `default` | `Layout` | `right` | 1 | 11 | 2 | 2 | `no` | `panel-menu` | `LR-1183` | `panel.slideshow.layout.guides` | `Layout guides and margins` | `null` | `same` | `built` | `driven` | `same-in-31.0` |  |\n"
            "| `default` | `Catalog` | `right` | 1 | 12 | 1 | 1 | `no` | `panel` | `LR-0485` | `panel.catalog` | `Catalog` | `null` | `same` | `built` | `driven` | `same-in-31.0` |  |\n"
            "| `default` | `Folders` | `right` | 1 | 13 | 1 | 1 | `no` | `panel` | `LR-0493` | `panel.folders` | `Folders` | `null` | `same` | `built` | `driven` | `same-in-31.0` |  |\n"
            "| `default` | `Folders` | `right` | 1 | 13 | 2 | 2 | `no` | `panel-menu` | `LR-0494` | `panel.folders.volume_info` | `Volume information display` | `null` | `same` | `built` | `driven` | `same-in-31.0` |  |\n"
            "| `default` | `Assisted Culling` | `right` | 1 | 14 | 1 | 1 | `no` | `panel` | `LR-0279` | `panel.assisted_culling` | `Assisted Culling` | `null` | `same` | `built` | `driven` | `same-in-31.0` |  |\n"
            "| `default` | `Assisted Culling` | `right` | 1 | 14 | 2 | 2 | `no` | `panel-menu` | `LR-0282` | `panel.assisted_culling.subject_focus` | `Subject Focus` | `null` | `same` | `built` | `driven` | `same-in-31.0` |  |\n"
            "| `default` | `Assisted Culling` | `right` | 1 | 14 | 3 | 3 | `no` | `panel-menu` | `LR-0291` | `panel.assisted_culling.auto_stack` | `Auto Stack button` | `null` | `same` | `built` | `driven` | `same-in-31.0` |  |\n"
            "| `default` | `Select and Mask workspace` | `right` | 1 | 15 | 1 | 1 | `no` | `panel` | `PS-A-0549` | `panel.select_and_mask` | `Select and Mask workspace` | `null` | `same` | `built` | `driven` | `same-in-31.0` |  |\n"
            "| `default` | `Select and Mask workspace` | `right` | 1 | 15 | 2 | 2 | `no` | `panel-menu` | `PS-A-0556` | `panel.select_and_mask.onion_skin` | `View Mode Onion Skin (O)` | `null` | `same` | `built` | `driven` | `same-in-31.0` |  |\n"
            "| `default` | `Select and Mask workspace` | `right` | 1 | 15 | 3 | 3 | `no` | `panel-menu` | `PS-A-0581` | `panel.select_and_mask.decontaminate` | `Decontaminate Colors` | `null` | `same` | `built` | `driven` | `same-in-31.0` |  |\n"
            "| `default` | `Contextual Task Bar` | `right` | 1 | 16 | 1 | 1 | `no` | `panel` | `PS-B-1331` | `panel.contextual_task_bar` | `Contextual Task Bar` | `null` | `same` | `built` | `driven` | `same-in-31.0` |  |\n"
            "| `default` | `Contextual Task Bar` | `right` | 1 | 16 | 2 | 2 | `no` | `panel-menu` | `PS-B-1333` | `panel.contextual_task_bar.prompt` | `Prompt field` | `null` | `same` | `built` | `driven` | `same-in-31.0` |  |\n"
            "| `default` | `Properties` | `right` | 1 | 17 | 1 | 1 | `no` | `panel` | `PS-B-1357` | `panel.properties` | `Properties` | `null` | `same` | `built` | `driven` | `same-in-31.0` |  |\n"
            "| `default` | `Properties` | `right` | 1 | 17 | 2 | 2 | `no` | `panel-menu` | `AI-1284` | `panel.properties.retype_prompt` | `Retype prompt` | `null` | `same` | `built` | `driven` | `same-in-31.0` |  |\n"
            "| `default` | `Properties` | `right` | 1 | 17 | 3 | 3 | `no` | `panel-menu` | `PS-A-1456` | `panel.properties.remove_bg` | `Remove Background` | `null` | `same` | `built` | `driven` | `same-in-31.0` |  |\n"
            "| `default` | `Paragraph Styles` | `right` | 1 | 18 | 1 | 1 | `no` | `panel` | `PS-A-1590` | `panel.paragraph_styles` | `Paragraph Styles` | `null` | `same` | `built` | `driven` | `same-in-31.0` |  |\n"
            "| `default` | `Paragraph Styles` | `right` | 1 | 18 | 2 | 2 | `no` | `panel-menu` | `PS-A-1594` | `panel.paragraph_styles.load_styles` | `Load Styles / Save Default Type Styles` | `null` | `same` | `built` | `driven` | `same-in-31.0` |  |\n"
            "| `default` | `Control` | `right` | 1 | 19 | 1 | 1 | `no` | `panel` | `AI-1199` | `panel.control` | `Control` | `null` | `same` | `built` | `driven` | `same-in-31.0` |  |\n"
            "| `default` | `Control` | `right` | 1 | 19 | 2 | 2 | `no` | `panel-menu` | `AI-0853` | `panel.control.move_copy_artwork` | `Move / Copy artwork with artboard` | `null` | `same` | `built` | `driven` | `same-in-31.0` |  |\n"
            "| `default` | `Color Grading` | `right` | 1 | 20 | 1 | 1 | `no` | `panel` | `null` | `panel.color_grading` | `Color Grading` | `null` | `same` | `built` | `driven` | `same-in-31.0` |  |\n"
            "| `default` | `Color Grading` | `right` | 1 | 20 | 2 | 2 | `no` | `panel-menu` | `LR-0781` | `panel.color_grading.blending` | `Blending` | `null` | `same` | `built` | `driven` | `same-in-31.0` |  |",
        )
        rc, errs, _ = run_on(unchanged_sub_v31, inv_text=subpath_inv)
        check_case("cross-version-panel-subpath-and-window-menu-pass", rc == 0 and not errs, f"rc={rc} errs={errs}")

        # Moving AI-0853 ('Artboard tool Control panel') from Control to Properties must FAIL!
        moved_control_to_props = unchanged_sub_v31.replace(
            "| `default` | `Control` | `right` | 1 | 19 | 2 | 2 | `no` | `panel-menu` | `AI-0853` | `panel.control.move_copy_artwork` | `Move / Copy artwork with artboard` | `null` | `same` | `built` | `driven` | `same-in-31.0` |  |",
            "| `default` | `Properties` | `right` | 1 | 17 | 4 | 4 | `no` | `panel-menu` | `AI-0853` | `panel.control.move_copy_artwork` | `Move / Copy artwork with artboard` | `null` | `same` | `built` | `driven` | `same-in-31.0` |  |",
        )
        rc, errs, _ = run_on(moved_control_to_props, inv_text=subpath_inv)
        check_case(
            "cross-version-tool-qualified-control-panel-move-fails",
            rc == 1 and any("unreconciled-version-change" in e and "AI-0853" in e for e in errs),
            f"errs={errs}",
        )

        # Moving PS-A-1594 (generic 'Panel menu' under Paragraph Styles) to Properties must FAIL!
        moved_panel_menu_to_props = unchanged_sub_v31.replace(
            "| `default` | `Paragraph Styles` | `right` | 1 | 18 | 2 | 2 | `no` | `panel-menu` | `PS-A-1594` | `panel.paragraph_styles.load_styles` | `Load Styles / Save Default Type Styles` | `null` | `same` | `built` | `driven` | `same-in-31.0` |  |",
            "| `default` | `Properties` | `right` | 1 | 17 | 4 | 4 | `no` | `panel-menu` | `PS-A-1594` | `panel.paragraph_styles.load_styles` | `Load Styles / Save Default Type Styles` | `null` | `same` | `built` | `driven` | `same-in-31.0` |  |",
        )
        rc, errs, _ = run_on(moved_panel_menu_to_props, inv_text=subpath_inv)
        check_case(
            "cross-version-generic-panel-menu-move-fails",
            rc == 1 and any("unreconciled-version-change" in e and "PS-A-1594" in e for e in errs),
            f"errs={errs}",
        )

        # Moving PS-A-0556 (Select and Mask workspace's local Properties) to the global Properties panel must FAIL!
        moved_sm_to_props = unchanged_sub_v31.replace(
            "| `default` | `Select and Mask workspace` | `right` | 1 | 15 | 2 | 2 | `no` | `panel-menu` | `PS-A-0556` | `panel.select_and_mask.onion_skin` | `View Mode Onion Skin (O)` | `null` | `same` | `built` | `driven` | `same-in-31.0` |  |",
            "| `default` | `Properties` | `right` | 1 | 17 | 2 | 2 | `no` | `panel-menu` | `PS-A-0556` | `panel.select_and_mask.onion_skin` | `View Mode Onion Skin (O)` | `null` | `same` | `built` | `driven` | `same-in-31.0` |  |",
        )
        rc, errs, _ = run_on(moved_sm_to_props, inv_text=subpath_inv)
        check_case(
            "cross-version-workspace-properties-move-to-global-properties-fails",
            rc == 1 and any("unreconciled-version-change" in e and "PS-A-0556" in e for e in errs),
            f"errs={errs}",
        )

        # Placing PS-B-1333 under truncated 'Contextual Task' instead of declared 'Contextual Task Bar' must FAIL!
        moved_ctb_truncated = unchanged_sub_v31.replace(
            "| `default` | `Contextual Task Bar` | `right` | 1 | 16 | 2 | 2 | `no` | `panel-menu` | `PS-B-1333` | `panel.contextual_task_bar.prompt` | `Prompt field` | `null` | `same` | `built` | `driven` | `same-in-31.0` |  |",
            "| `default` | `Contextual Task` | `right` | 1 | 18 | 1 | 1 | `no` | `panel` | `null` | `panel.contextual_task` | `Contextual Task` | `null` | `same` | `built` | `driven` | `same-in-31.0` |  |\n"
            "| `default` | `Contextual Task` | `right` | 1 | 18 | 2 | 2 | `no` | `panel-menu` | `PS-B-1333` | `panel.contextual_task_bar.prompt` | `Prompt field` | `null` | `same` | `built` | `driven` | `same-in-31.0` |  |",
        )
        rc, errs, _ = run_on(moved_ctb_truncated, inv_text=subpath_inv)
        check_case(
            "cross-version-bar-panel-truncation-fails",
            rc == 1 and any("unreconciled-version-change" in e and "PS-B-1333" in e for e in errs),
            f"errs={errs}",
        )

        # Placing LR-0291 (local 'Organize Results' group inside Assisted Culling) under 'Organize Results' as panel must FAIL!
        moved_organize_as_panel = unchanged_sub_v31.replace(
            "| `default` | `Assisted Culling` | `right` | 1 | 14 | 3 | 3 | `no` | `panel-menu` | `LR-0291` | `panel.assisted_culling.auto_stack` | `Auto Stack button` | `null` | `same` | `built` | `driven` | `same-in-31.0` |  |",
            "| `default` | `Organize Results` | `right` | 1 | 17 | 1 | 1 | `no` | `panel` | `null` | `panel.organize_results` | `Organize Results` | `null` | `same` | `built` | `driven` | `same-in-31.0` |  |\n"
            "| `default` | `Organize Results` | `right` | 1 | 17 | 2 | 2 | `no` | `panel-menu` | `LR-0291` | `panel.assisted_culling.auto_stack` | `Auto Stack button` | `null` | `same` | `built` | `driven` | `same-in-31.0` |  |",
        )
        rc, errs, _ = run_on(moved_organize_as_panel, inv_text=subpath_inv)
        check_case(
            "cross-version-local-group-as-panel-fails",
            rc == 1 and any("unreconciled-version-change" in e and "LR-0291" in e for e in errs),
            f"errs={errs}",
        )

        # Placing PS-A-0581 (local 'Output Settings' group inside Select and Mask workspace) under 'Output Settings' must FAIL!
        moved_output_as_panel = unchanged_sub_v31.replace(
            "| `default` | `Select and Mask workspace` | `right` | 1 | 15 | 3 | 3 | `no` | `panel-menu` | `PS-A-0581` | `panel.select_and_mask.decontaminate` | `Decontaminate Colors` | `null` | `same` | `built` | `driven` | `same-in-31.0` |  |",
            "| `default` | `Output Settings` | `right` | 1 | 19 | 1 | 1 | `no` | `panel` | `null` | `panel.output_settings` | `Output Settings` | `null` | `same` | `built` | `driven` | `same-in-31.0` |  |\n"
            "| `default` | `Output Settings` | `right` | 1 | 19 | 2 | 2 | `no` | `panel-menu` | `PS-A-0581` | `panel.select_and_mask.decontaminate` | `Decontaminate Colors` | `null` | `same` | `built` | `driven` | `same-in-31.0` |  |",
        )
        rc, errs, _ = run_on(moved_output_as_panel, inv_text=subpath_inv)
        check_case(
            "cross-version-workspace-subgroup-as-panel-fails",
            rc == 1 and any("unreconciled-version-change" in e and "PS-A-0581" in e for e in errs),
            f"errs={errs}",
        )

        # Moving LR-0282 (Assisted Culling's Select section) to Metadata under same-in-31.0 must FAIL!
        moved_cull_to_meta = unchanged_sub_v31.replace(
            "| `default` | `Assisted Culling` | `right` | 1 | 14 | 2 | 2 | `no` | `panel-menu` | `LR-0282` | `panel.assisted_culling.subject_focus` | `Subject Focus` | `null` | `same` | `built` | `driven` | `same-in-31.0` |  |",
            "| `default` | `Metadata` | `right` | 1 | 8 | 5 | 5 | `no` | `panel-menu` | `LR-0282` | `panel.assisted_culling.subject_focus` | `Subject Focus` | `null` | `same` | `built` | `driven` | `same-in-31.0` |  |",
        )
        rc, errs, _ = run_on(moved_cull_to_meta, inv_text=subpath_inv)
        check_case(
            "cross-version-assisted-culling-move-to-metadata-fails",
            rc == 1 and any("unreconciled-version-change" in e and "LR-0282" in e for e in errs),
            f"errs={errs}",
        )

        # Moving LR-0494 (Folders panel's Volume header) to Catalog under same-in-31.0 must FAIL!
        moved_vol_to_catalog = unchanged_sub_v31.replace(
            "| `default` | `Folders` | `right` | 1 | 13 | 2 | 2 | `no` | `panel-menu` | `LR-0494` | `panel.folders.volume_info` | `Volume information display` | `null` | `same` | `built` | `driven` | `same-in-31.0` |  |",
            "| `default` | `Catalog` | `right` | 1 | 12 | 2 | 2 | `no` | `panel-menu` | `LR-0494` | `panel.folders.volume_info` | `Volume information display` | `null` | `same` | `built` | `driven` | `same-in-31.0` |  |",
        )
        rc, errs, _ = run_on(moved_vol_to_catalog, inv_text=subpath_inv)
        check_case(
            "cross-version-folders-volume-move-to-catalog-fails",
            rc == 1 and any("unreconciled-version-change" in e and "LR-0494" in e for e in errs),
            f"errs={errs}",
        )

        # Moving LR-1163 (explicitly in 'Type panel') to 'Layers' under same-in-31.0 must FAIL!
        moved_type_to_layers = unchanged_sub_v31.replace(
            "| `default` | `Type` | `right` | 1 | 9 | 2 | 2 | `no` | `panel-menu` | `LR-1163` | `panel.type.presets` | `Text style presets` | `null` | `same` | `built` | `driven` | `same-in-31.0` |  |",
            "| `default` | `Layers` | `right` | 1 | 1 | 2 | 2 | `no` | `panel-menu` | `LR-1163` | `panel.type.presets` | `Text style presets` | `null` | `same` | `built` | `driven` | `same-in-31.0` |  |",
        )
        rc, errs, _ = run_on(moved_type_to_layers, inv_text=subpath_inv)
        check_case(
            "cross-version-type-panel-move-fails",
            rc == 1 and any("unreconciled-version-change" in e and "LR-1163" in e for e in errs),
            f"errs={errs}",
        )

        # Moving LR-0402 (Metadata panel's local 'Basic' group) to the distinct 'Basic' panel under same-in-31.0 must FAIL!
        moved_title_to_basic = unchanged_sub_v31.replace(
            "| `default` | `Metadata` | `right` | 1 | 8 | 4 | 4 | `no` | `panel-menu` | `LR-0402` | `panel.metadata.title` | `Field Title` | `null` | `same` | `built` | `driven` | `same-in-31.0` |  |",
            "| `default` | `Basic` | `right` | 1 | 10 | 1 | 1 | `no` | `panel` | `null` | `panel.basic` | `Basic` | `null` | `same` | `built` | `driven` | `same-in-31.0` |  |\n"
            "| `default` | `Basic` | `right` | 1 | 10 | 2 | 2 | `no` | `panel-menu` | `LR-0402` | `panel.metadata.title` | `Field Title` | `null` | `same` | `built` | `driven` | `same-in-31.0` |  |",
        )
        rc, errs, _ = run_on(moved_title_to_basic, inv_text=subpath_inv)
        check_case(
            "cross-version-metadata-basic-group-move-to-basic-panel-fails",
            rc == 1 and any("unreconciled-version-change" in e and "LR-0402" in e for e in errs),
            f"errs={errs}",
        )

        (cap_dir / "illustrator-31.0.json").write_text(
            json.dumps({"program": "Illustrator", "version": "31.0", "parts": full_capture_parts}),
            encoding="utf-8",
        )

        (cap_dir / "illustrator-30.8.json").write_text(
            json.dumps({"program": "Illustrator", "version": "30.8", "parts": full_capture_parts}),
            encoding="utf-8",
        )

        # Decisive PASSING fixture for explicit per-part scoped driven: declarations
        explicit_scopes = "; ".join(f"{p}: driven: sources/illustrator-30.8.json" for p in PART_SHORT.values())
        rc, errs, _ = run_on(build_valid_map("sources/illustrator-30.8.json", part_sources_override=explicit_scopes))
        check_case("explicit-scoped-part-sources-pass", rc == 0 and not errs, f"rc={rc} errs={errs}")

        rc, errs, _ = run_on(build_valid_map("sources/illustrator-30.8.json", part_sources_override="BogusScope: driven: sources/illustrator-30.8.json"))
        check_case("unrecognized-capture-scope-fails", rc == 1 and any("bad-source" in e for e in errs), f"errs={errs}")

        rc, errs, _ = run_on(build_valid_map("sources/illustrator-30.8.json", part_sources_override="docs: https://example.com/menus"))
        check_case("unsupported-driven-source", rc == 1 and any("unsupported-driven-source" in e for e in errs), f"errs={errs}")

        # 3b. Panel child repeating parent panel name OR arbitrary trailing noun must fail; Control panel allows Options bar
        rc, errs, _ = run_on(valid_txt.replace("| `panel.magic_wand.tol` | `Tolerance` |", "| `panel.magic_wand.tol` | `Magic Wand` |"))
        check_case("panel-child-parent-label-fails", rc == 1 and any("same-label-mismatch" in e for e in errs), f"errs={errs}")

        rc, errs, _ = run_on(valid_txt.replace("| `panel.pathfinder.compound` | `Make Compound Shape` |", "| `panel.pathfinder.compound` | `Shape` |"))
        check_case("panel-child-truncated-noun-fails", rc == 1 and any("same-label-mismatch" in e for e in errs), f"errs={errs}")

        check_case("control-panel-allows-options-bar", "Options bar" in infer_expected_parts("command", "Control panel"), f"got={infer_expected_parts('command', 'Control panel')}")

        # 4. Panel-only command AI-0202 placed ONLY in Menus must fail mandatory Panels coverage
        pfinder_in_menu = "\n".join(l for l in valid_txt.splitlines() if "`AI-0202`" not in l).replace("`AI-0960`", "`AI-0202`")
        rc, errs, _ = run_on(pfinder_in_menu)
        check_case("panel-menu-cmd-in-menus-fails", rc == 1 and any("wrong-inventory-part" in e and "AI-0202" in e for e in errs), f"errs={errs}")

        # 4b. Panel-local 'font menus' (AI-0407) placed ONLY in Menus must fail mandatory Panels coverage
        font_inv = BASE_INVENTORY + "| `AI-0407` | Font browser | behavior | Character / Properties / Control font menus |\n"
        font_in_menu = valid_txt.replace("`AI-0960`", "`AI-0407`")
        rc, errs, _ = run_on(font_in_menu, inv_text=font_inv)
        check_case(
            "panel-font-menus-in-menus-fails",
            rc == 1 and any("wrong-inventory-part" in e and "AI-0407" in e for e in errs),
            f"errs={errs}",
        )

        # 4c. Standalone menu behavior (AI-1250, 'Font menu') still enters coverage and fails if omitted
        font_menu_inv = BASE_INVENTORY + "| `AI-1250` | Adobe Fonts activation | behavior | Font menu |\n"
        rc, errs, _ = run_on(valid_txt, inv_text=font_menu_inv)
        check_case(
            "standalone-font-menu-enters-coverage",
            rc == 1 and any("missing-inventory-id" in e and "AI-1250" in e for e in errs),
            f"errs={errs}",
        )

        # 4d. Panel context-menu command (LR-0455, 'Keyword List context menu') requires Panels and rejects Menus-only
        kw_inv = (
            BASE_INVENTORY
            + "| `LR-0444` | Keyword List panel | panel | Library right |\n"
            + "| `LR-0455` | Put new keywords inside this keyword | command | Keyword List context menu |\n"
        )
        kw_in_menu = valid_txt.replace("`AI-0960`", "`LR-0455`")
        rc, errs, _ = run_on(kw_in_menu, inv_text=kw_inv)
        check_case(
            "panel-context-menu-in-menus-fails",
            rc == 1 and any("wrong-inventory-part" in e and "LR-0455" in e for e in errs),
            f"errs={errs}",
        )
        kw_parts = dict(full_capture_parts)
        kw_parts["Panels"] = list(full_capture_parts["Panels"]) + [
            "Keyword List",
            "Keyword List > Put new keywords inside this keyword",
        ]
        (cap_dir / "illustrator-30.8.json").write_text(
            json.dumps({"program": "Illustrator", "version": "30.8", "parts": kw_parts}),
            encoding="utf-8",
        )
        kw_in_panels = valid_txt.replace(
            "| `default` | `Pathfinder` | `right` | 1 | 3 | 2 | 2 | `no` | `panel-menu` | `AI-0202` | `panel.pathfinder.compound` | `Make Compound Shape` | `null` | `same` | `built` | `driven` | `same` |  |",
            "| `default` | `Pathfinder` | `right` | 1 | 3 | 2 | 2 | `no` | `panel-menu` | `AI-0202` | `panel.pathfinder.compound` | `Make Compound Shape` | `null` | `same` | `built` | `driven` | `same` |  |\n"
            "| `default` | `Keyword List` | `right` | 1 | 4 | 1 | 1 | `no` | `panel` | `LR-0444` | `panel.keyword_list` | `Keyword List` | `null` | `same` | `built` | `driven` | `same` |  |\n"
            "| `default` | `Keyword List` | `right` | 1 | 4 | 2 | 2 | `no` | `panel-menu` | `LR-0455` | `panel.keyword_list.put_inside` | `Put new keywords inside this keyword` | `null` | `same` | `built` | `driven` | `same` |  |",
        )
        rc, errs, _ = run_on(kw_in_panels, inv_text=kw_inv)
        check_case("panel-context-menu-in-panels-passes", rc == 0 and not errs, f"rc={rc} errs={errs}")

        # 4e. Panel tab commands (AI-0657 Materials tab, AI-0659 Graphics tab under 3D and Materials) require Panels and reject Menus-only;
        # neighboring canvas-only behavior (AI-0655, 'Canvas') must NOT enter mandatory coverage.
        tab_inv = (
            BASE_INVENTORY
            + "\n## Effects: 3D and Materials\n\n"
            + "| ID | Feature | Kind | Where |\n"
            + "| --- | --- | --- | --- |\n"
            + "| `AI-0647` | 3D and Materials panel | panel | Window > 3D and Materials |\n"
            + "| `AI-0655` | 3D rotation widget | behavior | Canvas |\n"
            + "| `AI-0657` | Add Adobe Substance material | command | Materials tab |\n"
            + "| `AI-0659` | Add graphic symbol to 3D surface | command | Graphics tab |\n"
        )
        tab_in_menu = valid_txt.replace("`AI-0960`", "`AI-0657`")
        rc, errs, _ = run_on(tab_in_menu, inv_text=tab_inv)
        check_case(
            "panel-tab-commands-in-menus-fails",
            rc == 1 and any("wrong-inventory-part" in e and "AI-0657" in e for e in errs),
            f"errs={errs}",
        )
        tab_parts = dict(full_capture_parts)
        tab_parts["Panels"] = list(full_capture_parts["Panels"]) + [
            "3D and Materials",
            "3D and Materials > Add Adobe Substance material",
            "3D and Materials > Add graphic symbol to 3D surface",
        ]
        (cap_dir / "illustrator-30.8.json").write_text(
            json.dumps({"program": "Illustrator", "version": "30.8", "parts": tab_parts}),
            encoding="utf-8",
        )
        tab_in_panels = valid_txt.replace(
            "| `default` | `Pathfinder` | `right` | 1 | 3 | 2 | 2 | `no` | `panel-menu` | `AI-0202` | `panel.pathfinder.compound` | `Make Compound Shape` | `null` | `same` | `built` | `driven` | `same` |  |",
            "| `default` | `Pathfinder` | `right` | 1 | 3 | 2 | 2 | `no` | `panel-menu` | `AI-0202` | `panel.pathfinder.compound` | `Make Compound Shape` | `null` | `same` | `built` | `driven` | `same` |  |\n"
            "| `default` | `3D and Materials` | `right` | 1 | 4 | 1 | 1 | `no` | `panel` | `AI-0647` | `panel.3d_materials` | `3D and Materials` | `null` | `same` | `built` | `driven` | `same` |  |\n"
            "| `default` | `3D and Materials` | `right` | 1 | 4 | 2 | 2 | `no` | `panel-menu` | `AI-0657` | `panel.3d_materials.add_substance` | `Add Adobe Substance material` | `null` | `same` | `built` | `driven` | `same` |  |\n"
            "| `default` | `3D and Materials` | `right` | 1 | 4 | 3 | 3 | `no` | `panel-menu` | `AI-0659` | `panel.3d_materials.add_graphic` | `Add graphic symbol to 3D surface` | `null` | `same` | `built` | `driven` | `same` |  |",
        )
        rc, errs, _ = run_on(tab_in_panels, inv_text=tab_inv)
        check_case("panel-tab-commands-in-panels-passes", rc == 0 and not errs, f"rc={rc} errs={errs}")
        (cap_dir / "illustrator-30.8.json").write_text(
            json.dumps({"program": "Illustrator", "version": "30.8", "parts": full_capture_parts}),
            encoding="utf-8",
        )

        # 5. Aliased physical shortcuts (Ctrl+Esc vs Ctrl+Escape) collide
        alias_clash = valid_txt.replace("`Ctrl+N`", "`Ctrl+Esc`").replace("`Ctrl+S`", "`Ctrl+Escape`")
        rc, errs, _ = run_on(alias_clash)
        check_case("aliased-shortcut-collision", rc == 1 and any("duplicate-shortcut" in e for e in errs), f"errs={errs}")

        # 6. Stale removed-in-9.9, removed-in-29.0 predating baseline 30.8, future removed-in-30.9, moved-in without former path, bare 'was:' note
        stale_rem = valid_txt.replace("| `omitted` | `n/a` | `driven` | `same` |", "| `omitted` | `n/a` | `driven` | `removed-in-9.9` |")
        rc, errs, _ = run_on(stale_rem)
        check_case("stale-removed-version-fails", rc == 1 and any("stale-baseline-note" in e for e in errs), f"errs={errs}")

        pre_base_rem = build_valid_map("sources/illustrator-31.0.json", cap_ver="31.0", baseline_note="same-in-31.0").replace(
            "| `omitted` | `n/a` | `driven` | `same-in-31.0` |",
            "| `omitted` | `n/a` | `driven` | `removed-in-29.0` |",
        )
        rc, errs, _ = run_on(pre_base_rem)
        check_case("removed-before-baseline-fails", rc == 1 and any("stale-baseline-note" in e for e in errs), f"errs={errs}")

        future_rem = valid_txt.replace("| `omitted` | `n/a` | `driven` | `same` |", "| `omitted` | `n/a` | `driven` | `removed-in-30.9` |")
        rc, errs, _ = run_on(future_rem)
        check_case("future-removed-version-fails", rc == 1 and any("stale-baseline-note" in e for e in errs), f"errs={errs}")

        same_ver_rem = valid_txt.replace("| `omitted` | `n/a` | `driven` | `same` |", "| `omitted` | `n/a` | `driven` | `removed-in-30.8` |")
        rc, errs, _ = run_on(same_ver_rem)
        check_case("removed-in-same-version-fails", rc == 1 and any("stale-baseline-note" in e for e in errs), f"errs={errs}")

        huge_ver_rem = valid_txt.replace(
            "| `omitted` | `n/a` | `driven` | `same` |",
            f"| `omitted` | `n/a` | `driven` | `removed-in-1.{'9' * 4301}` |",
        )
        rc, errs, _ = run_on(huge_ver_rem)
        check_case(
            "oversized-removed-in-version-reports-diagnostic",
            rc == 1 and any("stale-baseline-note" in e for e in errs),
            f"errs={errs}",
        )

        moved_no_note = build_valid_map("sources/illustrator-31.0.json", cap_ver="31.0", baseline_note="same-in-31.0").replace(
            "| `File > New` | `AI-0960` | `file.new` | `New` | `Ctrl+N` | `same` | `built` | `driven` | `same-in-31.0` |  |",
            "| `File > New` | `AI-0960` | `file.new` | `New` | `Ctrl+N` | `same` | `built` | `driven` | `moved-in-31.0` |  |",
        )
        rc, errs, _ = run_on(moved_no_note)
        check_case("moved-without-former-note-fails", rc == 1 and any("missing-reconciliation-note" in e for e in errs), f"errs={errs}")

        bare_was = moved_no_note.replace("| `moved-in-31.0` |  |", "| `moved-in-31.0` | `was:` |")
        rc, errs, _ = run_on(bare_was)
        check_case("bare-was-note-fails", rc == 1 and any("missing-reconciliation-note" in e for e in errs), f"errs={errs}")

        # 7. Glossary Section 3 omitted term marked built, approved CC Libraries rename passes, Libraries + Adobe Stock fails, paired & overlapping replacement mismatches fail
        omitted_built = valid_txt.replace(
            "| `default` | 1 | 1 | `File > New` | `AI-0960` | `file.new` | `New` |",
            "| `default` | 1 | 1 | `File > Creative Cloud` | `AI-0960` | `file.cc` | `Creative Cloud` |",
        )
        rc, errs, _ = run_on(omitted_built)
        check_case("glossary-omitted-term-fails", rc == 1 and any("glossary-omitted-term" in e for e in errs), f"errs={errs}")

        cc_lib_ok = valid_txt.replace(
            "| `Object > Image Trace` | `AI-0962` | `object.vector_trace` | `Vector Trace` | `null` | `renamed` | `planned: D01 T13 §3` | `driven` | `same` | `glossary:image-trace` |",
            "| `Object > Creative Cloud Libraries` | `AI-0962` | `object.brand_kit` | `Brand Kit & Asset Library` | `null` | `renamed` | `planned: D01 T13 §3` | `driven` | `same` | `glossary:cc-libraries` |",
        )
        rc, errs, _ = run_on(cc_lib_ok)
        check_case("glossary-approved-cc-libraries-rename-ok", rc == 0 and not errs, f"rc={rc} errs={errs}")

        cc_stock_fail = valid_txt.replace(
            "| `Object > Image Trace` | `AI-0962` | `object.vector_trace` | `Vector Trace` | `null` | `renamed` | `planned: D01 T13 §3` | `driven` | `same` | `glossary:image-trace` |",
            "| `Object > Libraries: Search Adobe Stock` | `AI-0962` | `object.brand_kit` | `Brand Kit & Asset Library` | `null` | `renamed` | `planned: D01 T13 §3` | `driven` | `same` | `glossary:cc-libraries` |",
        )
        rc, errs, _ = run_on(cc_stock_fail)
        check_case("libraries-with-adobe-stock-fails", rc == 1 and any("glossary-omitted-term" in e and "Adobe Stock" in e for e in errs), f"errs={errs}")

        wrong_pair = valid_txt.replace(
            "| `Object > Image Trace` | `AI-0962` | `object.vector_trace` | `Vector Trace` | `null` | `renamed` | `planned: D01 T13 §3` | `driven` | `same` | `glossary:image-trace` |",
            "| `Object > Generative Fill` | `AI-0962` | `object.ai_fill` | `AI Recolor` | `null` | `renamed` | `planned: D01 T13 §3` | `driven` | `same` | `glossary:generative-fill` |",
        )
        rc, errs, _ = run_on(wrong_pair)
        check_case("glossary-paired-replacement-fails", rc == 1 and any("glossary-label-mismatch" in e for e in errs), f"errs={errs}")

        overlap_pair = valid_txt.replace(
            "| `Object > Image Trace` | `AI-0962` | `object.vector_trace` | `Vector Trace` | `null` | `renamed` | `planned: D01 T13 §3` | `driven` | `same` | `glossary:image-trace` |",
            "| `Object > Camera Raw Filter` | `AI-0962` | `object.dev_filter` | `RAW Develop` | `null` | `renamed` | `planned: D01 T13 §3` | `driven` | `same` | `glossary:camera-raw` |",
        )
        rc, errs, _ = run_on(overlap_pair)
        check_case("glossary-overlapping-pair-fails", rc == 1 and any("glossary-label-mismatch" in e for e in errs), f"errs={errs}")

        # 7b. Remaining required every-rule negative fixtures
        rc, errs, _ = run_on(valid_txt.replace("| `default` | 1 | 1 | `File > New` | `AI-0960` | `file.new` | `New` | `Ctrl+N` | `same` | `built` | `driven` | `same` |  |", "| `default` | 1 | 1 | `File > New` |"))
        check_case("malformed-table-fails", rc == 1 and any("malformed-table" in e for e in errs), f"errs={errs}")

        rc, errs, _ = run_on(valid_txt.replace("## 7. Shortcuts", "## 8. Extra"))
        check_case("missing-part-fails", rc == 1 and any("missing-part" in e for e in errs), f"errs={errs}")

        rc, errs, _ = run_on(valid_txt.replace("| `Ctrl+N` | `same` | `built` |", "| `Ctrl+N` | `bogus` | `built` |"))
        check_case("unknown-status-fails", rc == 1 and any("unknown-status" in e for e in errs), f"errs={errs}")

        rc, errs, _ = run_on(valid_txt.replace("| `Ctrl+N` | `same` | `built` |", "| `Ctrl+N` | `same` | `soon` |"))
        check_case("unknown-availability-fails", rc == 1 and any("invalid-availability" in e for e in errs), f"errs={errs}")

        rc, errs, _ = run_on(valid_txt.replace("| `default` | 2 | 2 | `File > Save`", "| `default` | 2 | 1 | `File > Save`"))
        check_case("duplicate-position-fails", rc == 1 and any("duplicate-position" in e for e in errs), f"errs={errs}")

        rc, errs, _ = run_on(valid_txt.replace("| `default` | 2 | 2 | `File > Save`", "| `default` | 2 | 5 | `File > Save`"))
        check_case("non-contiguous-order-fails", rc == 1 and any("non-contiguous-order" in e for e in errs), f"errs={errs}")

        rc, errs, _ = run_on(valid_txt.replace("| `Selection tool` | `yes` |", "| `Selection tool` | `no` |"))
        check_case("missing-tool-default-fails", rc == 1 and any("missing-tool-default" in e for e in errs), f"errs={errs}")

        rc, errs, _ = run_on(valid_txt.replace("| `default` | `dlg.new_document` | `New Document` | `Dimensions` | 1 | 1 | 1 |", "| `default` | `dlg.new_document` | `New Document` | `Dimensions` | 1 | 1 | 2 |"))
        check_case("non-contiguous-tab-order-fails", rc == 1 and any("non-contiguous-tab-order" in e for e in errs), f"errs={errs}")

        rc, errs, _ = run_on(valid_txt.replace(
            "| `default` | `dlg.new_document` | `New Document` | `Dimensions` | 1 | 1 | 1 | `New Document Width` | `NumberBox` | `AI-0957` | `dlg.new.width` | `Width` | `1920 px` | `Alt+W` | `Cancel, Create` | `same` | `built` | `driven` | `same` |  |",
            "| `default` | `dlg.new_document` | `New Document` | `Dimensions` | 1 | 1 | 1 | `New Document Width` | `NumberBox` | `AI-0957` | `dlg.new.width` | `Width` | `1920 px` | `Alt+W` | `Cancel, Create` | `same` | `built` | `driven` | `same` |  |\n"
            "| `default` | `dlg.new_document` | `New Document` | `Dimensions` | 2 | 2 | 2 | `New Document Height` | `NumberBox` | `null` | `dlg.new.height` | `Height` | `1080 px` | `Alt+H` | `OK, Cancel` | `same` | `built` | `driven` | `same` |  |",
        ))
        check_case("inconsistent-button-order-fails", rc == 1 and any("inconsistent-button-order" in e for e in errs), f"errs={errs}")

        rc, errs, _ = run_on(valid_txt.replace("| `glossary:image-trace` |", "|  |"))
        check_case("missing-glossary-ref-fails", rc == 1 and any("missing-glossary-ref" in e for e in errs), f"errs={errs}")

        rc, errs, _ = run_on(valid_txt.replace("| `analog:File > Save` |", "|  |"))
        check_case("missing-analog-fails", rc == 1 and any("missing-analog" in e for e in errs), f"errs={errs}")

        rc, errs, _ = run_on(valid_txt.replace("| `operator decision 2026-09-26` |", "|  |"))
        check_case("missing-omission-reason-fails", rc == 1 and any("missing-omission-reason" in e for e in errs), f"errs={errs}")

        # 8. Unreadable non-UTF-8 map reported individually while readable map still validates
        for old in maps_dir.glob("*.md"):
            if old.name != "glossary.md":
                old.unlink()
        (maps_dir / "aaa-bad.md").write_bytes(b"\xff\xfe\x80\x81")
        (maps_dir / "stilus.md").write_text(valid_txt, encoding="utf-8")
        rc, errs, sums = run_check(
            maps_dir=maps_dir, inventory_dir=inv_dir, glossary_path=glossary_path,
            backlog_path=backlog_path, todo_dir=todo_dir, repo_root=tmp,
        )
        record_rules(errs)
        check_case(
            "unreadable-map-continues",
            rc == 1 and any("unreadable-map" in e and "aaa-bad.md" in e for e in errs) and any("stilus.md" in s and "inventory 14/14" in s for s in sums),
            f"rc={rc} errs={errs} sums={sums}",
        )

        # 9. Duplicate appearance & conflicting Our id dedicated failing fixtures
        dup_app = valid_txt.replace(
            "| `default` | 2 | 2 | `File > Save` | `AI-0961` | `file.save` | `Save` | `Ctrl+S` | `same` | `built` | `driven` | `same` |  |",
            "| `default` | 2 | 2 | `File > Save` | `AI-0961` | `file.save` | `Save` | `Ctrl+S` | `same` | `built` | `driven` | `same` |  |\n"
            "| `default` | 2 | 2 | `File > Save` | `AI-0961` | `file.save` | `Save` | `null` | `same` | `built` | `driven` | `same` |  |",
        )
        rc, errs, _ = run_on(dup_app)
        check_case("duplicate-appearance-fails", rc == 1 and any("duplicate-appearance" in e for e in errs), f"errs={errs}")

        conflict_id = valid_txt.replace("| `file.save` | `Save` |", "| `file.new` | `Save` |")
        rc, errs, _ = run_on(conflict_id)
        check_case("conflicting-our-id-fails", rc == 1 and any("conflicting-our-id" in e for e in errs), f"errs={errs}")

        # 10. Decisive location-specific override test (rc == 0 on valid map, AND preserved second common appearance still guards collisions!)
        two_ctx_valid = valid_txt.replace(
            "| `default` | 1 | 1 | `File > New` | `AI-0960` | `file.new` | `New` | `Ctrl+N` | `same` | `built` | `driven` | `same` |  |\n"
            "| `default` | 2 | 2 | `File > Save` | `AI-0961` | `file.save` | `Save` | `Ctrl+S` | `same` | `built` | `driven` | `same` |  |\n"
            "| `default` | `null` | 3 | `---` | `null` | `sep.file_own` | `---` | `null` | `own` | `built` | `driven` | `same` | `analog:File > Save` |\n"
            "| `default` | `null` | 4 | `null` | `null` | `file.export_webp` | `Export WebP` | `null` | `own` | `planned: D01 T13 §3` | `driven` | `same` | `analog:File > Save` |\n"
            "| `default` | 3 | `null` | `File > Share for Review` | `AI-0963` | `null` | `null` | `null` | `omitted` | `n/a` | `driven` | `same` | `operator decision 2026-09-26` |",
            "| `common` | 1 | 1 | `File > New` | `AI-0960` | `file.new` | `New` | `Ctrl+N` | `same` | `built` | `driven` | `same` |  |\n"
            "| `common` | 2 | 2 | `File > Save` | `AI-0961` | `file.save` | `Save` | `Ctrl+S` | `same` | `built` | `driven` | `same` |  |\n"
            "| `common` | 3 | 3 | `File > Save` | `AI-0961` | `file.save` | `Save` | `Ctrl+Alt+S` | `same` | `built` | `driven` | `same` |  |\n"
            "| `common` | `null` | 4 | `---` | `null` | `sep.file_own` | `---` | `null` | `own` | `built` | `driven` | `same` | `analog:File > Save` |\n"
            "| `common` | `null` | 5 | `null` | `null` | `file.export_webp` | `Export WebP` | `null` | `own` | `planned: D01 T13 §3` | `driven` | `same` | `analog:File > Save` |\n"
            "| `common` | 4 | `null` | `File > Share for Review` | `AI-0963` | `null` | `null` | `null` | `omitted` | `n/a` | `driven` | `same` | `operator decision 2026-09-26` |\n"
            "| `default` | 1 | 1 | `File > Save` | `AI-0961` | `file.save` | `Save` | `Ctrl+Shift+S` | `same` | `built` | `driven` | `same` | `overrides:File > Save` |",
        ).replace(
            "| `common` | 3 | 3 | `File > Save` | `AI-0961` | `file.save` | `Save` | `Ctrl+Alt+S` |",
            "| `common` | 3 | 3 | `Edit > Save` | `AI-0961` | `file.save` | `Save` | `Ctrl+Alt+S` |",
        ).replace(
            "| `common` | 3 | 3 | `Edit > Save` | `AI-0961` | `file.save` | `Save` | `Ctrl+Alt+S` | `same` | `built` | `driven` | `same` |  |\n"
            "| `common` | `null` | 4 | `---`",
            "| `common` | `null` | 3 | `---`",
        ).replace(
            "| `common` | `null` | 5 | `null`",
            "| `common` | `null` | 4 | `null`",
        ).replace(
            "### Object",
            "### Edit\n\n| Context | Ref order | Order | Ref path | Inventory id | Our id | Our label | Shortcut | Status | Availability | Source | Baseline note | Notes |\n"
            "| --- | :---: | :---: | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |\n"
            "| `common` | 1 | 1 | `Edit > Save` | `AI-0961` | `file.save` | `Save` | `Ctrl+Alt+S` | `same` | `built` | `driven` | `same` |  |\n\n### Object",
        )
        rc, errs, _ = run_on(two_ctx_valid)
        check_case("location-specific-override-valid-rc0", rc == 0 and not errs, f"rc={rc} errs={errs}")

        # Proving the non-overridden second common appearance (Edit > Save, Ctrl+Alt+S) is preserved
        two_ctx_preserved_clash = two_ctx_valid.replace("| `Object > Image Trace` | `AI-0962` | `object.vector_trace` | `Vector Trace` | `null` |", "| `Object > Image Trace` | `AI-0962` | `object.vector_trace` | `Vector Trace` | `Ctrl+Alt+S` |")
        rc, errs, _ = run_on(two_ctx_preserved_clash)
        check_case("preserved-second-appearance-collides", rc == 1 and any("duplicate-shortcut" in e for e in errs), f"errs={errs}")

        # Ambiguous override (drop overrides:File > Save)
        rc, errs, _ = run_on(two_ctx_valid.replace("`overrides:File > Save`", " "))
        check_case("ambiguous-override", rc == 1 and any("ambiguous-override" in e for e in errs), f"errs={errs}")

        # 11. Empty inventory, dir/escape capture, retired vs live backlog, non-literal null
        rc, errs, _ = run_on(valid_txt, inv_text="# Empty\n")
        check_case("empty-inventory-fails", rc == 1 and any("empty-inventory" in e for e in errs), f"errs={errs}")

        rc, errs, _ = run_on(build_valid_map("."))
        check_case("dir-capture-fails", rc == 1 and any("missing-source" in e for e in errs), f"errs={errs}")

        rc, errs, _ = run_on(build_valid_map("../outside.json"))
        check_case("escape-capture-fails", rc == 1 and any("bad-source" in e for e in errs), f"errs={errs}")

        rc, errs, _ = run_on(valid_txt.replace("`operator decision 2026-09-26`", "`B-001`"))
        check_case("retired-backlog-fails", rc == 1 and any("unknown-backlog-id" in e for e in errs), f"errs={errs}")

        rc, errs, _ = run_on(valid_txt.replace("`operator decision 2026-09-26`", "`B-047`"))
        check_case("live-backlog-passes", rc == 0 and not errs, f"errs={errs}")

        rc, errs, _ = run_on(valid_txt.replace("| `default` | `null` | 4 | `null` |", "| `default` | `--` | 4 | `null` |"))
        check_case("non-literal-null-fails", rc == 1 and any("invalid-null" in e for e in errs), f"errs={errs}")

        # 12. Missing inventory rows across preference, panel-option, panel, dialog, tool, and Dialog-in-Menus-only
        for inv_id in ("AI-0958", "AI-0107", "AI-0822", "AI-0957", "AI-0100"):
            mod = "\n".join(l for l in valid_txt.splitlines() if f"`{inv_id}`" not in l)
            rc, errs, _ = run_on(mod)
            check_case(f"missing-inv-{inv_id}", rc == 1 and any(inv_id in e and "missing-inventory-id" in e for e in errs), f"errs={errs}")

        dlg_only_menu = "\n".join(l for l in valid_txt.splitlines() if "`AI-0957`" not in l).replace("`AI-0960`", "`AI-0957`")
        rc, errs, _ = run_on(dlg_only_menu)
        check_case("dialog-in-menus-only-fails", rc == 1 and any("wrong-inventory-part" in e and "AI-0957" in e for e in errs), f"errs={errs}")

        rc, errs, _ = run_on(valid_txt.replace("`AI-0960`", "`AI-9999`"))
        check_case("unknown-inventory-id", rc == 1 and any("unknown-inventory-id" in e for e in errs), f"errs={errs}")

        # 13. Glossary partial label, same-label mismatch, unrelated citation, trademark-marked-same
        rc, errs, _ = run_on(valid_txt.replace("| `Vector Trace` | `null` | `renamed`", "| `Vector` | `null` | `renamed`"))
        check_case("glossary-partial-label-fails", rc == 1 and any("glossary-label-mismatch" in e for e in errs), f"errs={errs}")

        rc, errs, _ = run_on(valid_txt.replace("| `File > Save` | `AI-0961` | `file.save` | `Save` |", "| `File > Save` | `AI-0961` | `file.save` | `Erase` |"))
        check_case("same-label-mismatch-fails", rc == 1 and any("same-label-mismatch" in e for e in errs), f"errs={errs}")

        rc, errs, _ = run_on(valid_txt.replace("`glossary:image-trace`", "`glossary:neural-filters`"))
        check_case("glossary-unrelated-citation", rc == 1 and any("glossary-app-mismatch" in e or "glossary-ref-mismatch" in e for e in errs), f"errs={errs}")

        rc, errs, _ = run_on(valid_txt.replace("| `Vector Trace` | `null` | `renamed` | `planned: D01 T13 §3` | `driven` | `same` | `glossary:image-trace` |", "| `Image Trace` | `null` | `same` | `planned: D01 T13 §3` | `driven` | `same` |  |"))
        check_case("trademark-marked-same", rc == 1 and any("trademark-marked-same" in e for e in errs), f"errs={errs}")

        # 14. Placement: swapped Order cells, displaced own, missing separator, unresolved analog
        swapped_ord = valid_txt.replace("| `default` | 1 | 1 | `File > New`", "| `default` | 1 | 2 | `File > New`").replace("| `default` | 2 | 2 | `File > Save`", "| `default` | 2 | 1 | `File > Save`")
        rc, errs, _ = run_on(swapped_ord)
        check_case("swapped-order-cells-fails", rc == 1 and any("ref-order-violation" in e for e in errs), f"errs={errs}")

        rc, errs, _ = run_on(valid_txt.replace("`analog:File > Save`", "`analog:File > New`"))
        check_case("displaced-own-fails", rc == 1 and any("own-placement-displaced" in e for e in errs), f"errs={errs}")

        no_sep = "\n".join(l for l in valid_txt.splitlines() if "sep.file_own" not in l).replace("| `null` | 4 | `null` | `null` | `file.export_webp`", "| `null` | 3 | `null` | `null` | `file.export_webp`")
        rc, errs, _ = run_on(no_sep)
        check_case("missing-own-separator", rc == 1 and any("missing-own-separator" in e for e in errs), f"errs={errs}")

        rc, errs, _ = run_on(valid_txt.replace("`analog:File > Save`", "`analog:File > Missing`"))
        check_case("unresolved-analog", rc == 1 and any("unresolved-analog" in e for e in errs), f"errs={errs}")

        # 15. Version header, stale baseline note, silent rename, availability, planned, surface structure, shortcuts
        rc, errs, _ = run_on(build_valid_map("sources/illustrator-30.8.json", cap_ver="unknown"))
        check_case("missing-captured-version", rc == 1 and any("missing-captured-version" in e for e in errs), f"errs={errs}")

        rc, errs, _ = run_on(build_valid_map("sources/illustrator-32.1.json", cap_ver="32.1", baseline_note="same-in-9.9"))
        check_case("stale-baseline-note", rc == 1 and any("stale-baseline-note" in e for e in errs), f"errs={errs}")

        mismatch_map = build_valid_map("sources/illustrator-31.0.json", cap_ver="31.0", baseline_note="same-in-31.0").replace("`File > New`", "`File > Create Canvas`").replace("| `New` |", "| `Create Canvas` |")
        rc, errs, _ = run_on(mismatch_map)
        check_case("unreconciled-version-change", rc == 1 and any("unreconciled-version-change" in e for e in errs), f"errs={errs}")

        rc, errs, _ = run_on(valid_txt.replace("| `omitted` | `n/a`", "| `omitted` | `built`"))
        check_case("omitted-bad-avail", rc == 1 and any("invalid-availability" in e for e in errs), f"errs={errs}")

        rc, errs, _ = run_on(valid_txt.replace("`planned: D01 T13 §3`", "`planned: D99 T99 §9`"))
        check_case("unresolved-planned", rc == 1 and any("unresolved-planned" in e for e in errs), f"errs={errs}")

        dup_tab = valid_txt.replace(
            "| `default` | `dlg.new_document` | `New Document` | `Dimensions` | 1 | 1 | 1 | `New Document Width` | `NumberBox` | `AI-0957` | `dlg.new.width` | `Width` | `1920 px` | `Alt+W` | `Cancel, Create` | `same` | `built` | `driven` | `same` |  |",
            "| `default` | `dlg.new_document` | `New Document` | `Dimensions` | 1 | 1 | 1 | `New Document Width` | `NumberBox` | `AI-0957` | `dlg.new.width` | `Width` | `1920 px` | `Alt+W` | `Cancel, Create` | `same` | `built` | `driven` | `same` |  |\n"
            "| `default` | `dlg.new_document` | `New Document` | `Dimensions` | 2 | 2 | 1 | `New Document Height` | `NumberBox` | `null` | `dlg.new.height` | `Height` | `1080 px` | `Alt+H` | `Cancel, Create` | `same` | `built` | `driven` | `same` |  |",
        )
        rc, errs, _ = run_on(dup_tab)
        check_case("duplicate-tab-order", rc == 1 and any("duplicate-tab-order" in e for e in errs), f"errs={errs}")

        rc, errs, _ = run_on(valid_txt.replace("| `Ellipse tool` | `no` |", "| `Ellipse tool` | `yes` |"))
        check_case("duplicate-tool-default", rc == 1 and any("duplicate-tool-default" in e for e in errs), f"errs={errs}")

        rc, errs, _ = run_on(valid_txt.replace("| `default` | `tool.select` | 1 | 1 | `X coordinate`", "| `default` | `tool.ghost` | 1 | 1 | `X coordinate`"))
        check_case("unknown-tool-id", rc == 1 and any("unknown-tool-id" in e for e in errs), f"errs={errs}")

        rc, errs, _ = run_on(valid_txt.replace("| `M` | `yes` |", "| `Ctrl+F7` | `no` |"))
        check_case("non-cycling-tool-collision", rc == 1 and any("duplicate-shortcut" in e for e in errs), f"errs={errs}")

        rc, errs, _ = run_on(valid_txt.replace("| `coreldraw` | `global` | 1 | 1 | `F6` |", "| `coreldraw` | `global` | 1 | 1 | `Space` |"))
        check_case("alt-profile-inherits-part7-space", rc == 1 and any("duplicate-shortcut" in e for e in errs), f"errs={errs}")

        rc, errs, _ = run_on(valid_txt.replace("| `coreldraw` | `global` | 1 | 1 | `F6` | `AI-0099` | `tool.rectangle` |", "| `coreldraw` | `global` | 1 | 1 | `F6` | `AI-0099` | `term.iso_grid` |"))
        check_case("alt-profile-terminology-target-fails", rc == 1 and any("unknown-override-target" in e for e in errs), f"errs={errs}")

        rc, errs, _ = run_on(valid_txt.replace("| `coreldraw` | `dialog:dlg.prefs_general` | 3 | 3 | `Alt+W` | `AI-0958` | `dlg.prefs.ui` |", "| `coreldraw` | `dialog:dlg.prefs_general` | 3 | 3 | `Alt+W` | `AI-0958` | `dlg.new.width` |"))
        check_case("alt-profile-wrong-dialog-control-fails", rc == 1 and any("unknown-override-target" in e for e in errs), f"errs={errs}")

        rc, errs, _ = run_on(valid_txt.replace("`Ctrl+N`", "`Shift+Ctrl+N`"))
        check_case("malformed-shortcut", rc == 1 and any("malformed-shortcut" in e for e in errs), f"errs={errs}")

        rc, errs, _ = run_on(valid_txt.replace("`Ctrl+S`", "`Ctrl+N`"))
        check_case("duplicate-global-shortcut", rc == 1 and any("duplicate-shortcut" in e for e in errs), f"errs={errs}")

        same_dlg_sc = valid_txt.replace(
            "| `default` | `dlg.new_document` | `New Document` | `Dimensions` | 1 | 1 | 1 | `New Document Width` | `NumberBox` | `AI-0957` | `dlg.new.width` | `Width` | `1920 px` | `Alt+W` | `Cancel, Create` | `same` | `built` | `driven` | `same` |  |",
            "| `default` | `dlg.new_document` | `New Document` | `Dimensions` | 1 | 1 | 1 | `New Document Width` | `NumberBox` | `AI-0957` | `dlg.new.width` | `Width` | `1920 px` | `Alt+W` | `Cancel, Create` | `same` | `built` | `driven` | `same` |  |\n"
            "| `default` | `dlg.new_document` | `New Document` | `Dimensions` | 2 | 2 | 2 | `New Document Weight` | `NumberBox` | `null` | `dlg.new.weight` | `Weight` | `1` | `Alt+W` | `Cancel, Create` | `same` | `built` | `driven` | `same` |  |",
        )
        rc, errs, _ = run_on(same_dlg_sc)
        check_case("duplicate-dialog-shortcut", rc == 1 and any("duplicate-dialog-shortcut" in e for e in errs), f"errs={errs}")

        # 16. Required-map deletion guard on 5-column production Implementation Order table
        todo13_one = BASE_TODO13.replace("| 4 | §3 | Stilus map | §2 | [ ] |", "| 4 | §3 | Stilus map | §2 | [x] |")
        rc, errs, _ = run_on(None, todo13_text=todo13_one)
        check_case("missing-only-required-map", rc == 1 and any("missing-required-map" in e and "stilus.md" in e for e in errs), f"errs={errs}")

        todo13_two = todo13_one.replace("| 6 | §4 | Gesso map | §3 | [ ] |", "| 6 | §4 | Gesso map | §3 | [x] |")
        rc, errs, _ = run_on(valid_txt, todo13_text=todo13_two)
        check_case("missing-one-of-two-required-maps", rc == 1 and any("missing-required-map" in e and "gesso.md" in e for e in errs), f"errs={errs}")

        # 17. Production CLI round-trip: clean -> delete 1 dialog + 1 tool (exact 2 diagnostics!) -> restore
        for old in maps_dir.glob("*.md"):
            if old.name != "glossary.md":
                old.unlink()
        (maps_dir / "stilus.md").write_text(valid_txt, encoding="utf-8")
        todo13_path.write_text(BASE_TODO13, encoding="utf-8")
        cli_base = [
            sys.executable, str(Path(__file__).resolve()),
            "--maps-dir", str(maps_dir),
            "--inventory-dir", str(inv_dir),
            "--glossary", str(glossary_path),
            "--backlog", str(backlog_path),
            "--todo-dir", str(todo_dir),
            "--repo-root", str(tmp),
        ]
        p_clean = subprocess.run(cli_base, capture_output=True, text=True, check=False)
        check_case("cli-clean-roundtrip", p_clean.returncode == 0 and p_clean.stdout.strip() == expected_sum, p_clean.stdout + p_clean.stderr)

        # Delete dialog AI-0957 (and its alt-profile ref) + tool AI-0100, keeping remaining Shortcut orders contiguous
        dropped_lines = [
            l for l in valid_txt.splitlines()
            if "`AI-0957`" not in l and "`AI-0100`" not in l
        ]
        dropped_two = "\n".join(dropped_lines).replace(
            "| `default` | `coreldraw` | `dialog:dlg.prefs_general` | 3 | 3 |",
            "| `default` | `coreldraw` | `dialog:dlg.prefs_general` | 2 | 2 |",
        )
        (maps_dir / "stilus.md").write_text(dropped_two, encoding="utf-8")
        p_fail = subprocess.run(cli_base, capture_output=True, text=True, check=False)
        fail_lines = [ln for ln in p_fail.stdout.splitlines() if ln.strip()]
        diag_lines = [ln for ln in fail_lines if not ln.startswith("layout-map: ")]
        check_case(
            "cli-deleted-two-rows-exact-2-diags",
            p_fail.returncode == 1
            and len(diag_lines) == 2
            and any("AI-0957" in d and "missing-inventory-id" in d for d in diag_lines)
            and any("AI-0100" in d and "missing-inventory-id" in d for d in diag_lines)
            and any("inventory 12/14" in ln for ln in fail_lines),
            f"rc={p_fail.returncode} lines={fail_lines}",
        )

        (maps_dir / "stilus.md").write_text(valid_txt, encoding="utf-8")
        p_restored = subprocess.run(cli_base, capture_output=True, text=True, check=False)
        check_case("cli-restored-passes", p_restored.returncode == 0 and p_restored.stdout.strip() == expected_sum, p_restored.stdout + p_restored.stderr)

        # 20. Remaining per-rule decisive negative fixtures (complete 100% rule-code coverage)
        rc, errs, _ = run_on(valid_txt.replace("- **App:** Stilus\n", ""))
        check_case("missing-header-fails", rc == 1 and any("missing-header" in e for e in errs), f"errs={errs}")

        rc, errs, _ = run_on(valid_txt.replace("illustrator-30.8.md", "illustrator-30.8.txt"))
        check_case("bad-baseline-fails", rc == 1 and any("bad-baseline" in e for e in errs), f"errs={errs}")

        rc, errs, _ = run_on(valid_txt.replace("illustrator-30.8.md", "illustrator-99.9.md"))
        check_case("missing-baseline-fails", rc == 1 and any("missing-baseline" in e for e in errs), f"errs={errs}")

        # Swap Part 1 and Part 2 headings for part-order
        p1_idx = valid_txt.index("## 1. Menus")
        p2_idx = valid_txt.index("## 2. Tools")
        p3_idx = valid_txt.index("## 3. Options bar")
        swapped_parts = valid_txt[:p1_idx] + valid_txt[p2_idx:p3_idx] + valid_txt[p1_idx:p2_idx] + valid_txt[p3_idx:]
        rc, errs, _ = run_on(swapped_parts)
        check_case("part-order-fails", rc == 1 and any("part-order" in e for e in errs), f"errs={errs}")

        rc, errs, _ = run_on(valid_txt.replace("| Context | Ref order | Order |", "| Context | Ref order | Extra |"))
        check_case("missing-columns-fails", rc == 1 and any("missing-columns" in e for e in errs), f"errs={errs}")

        rc, errs, _ = run_on(valid_txt.replace("| `driven` | `same` |", "| `driven` | `bogus-note` |", 1))
        check_case("bad-baseline-note-fails", rc == 1 and any("bad-baseline-note" in e for e in errs), f"errs={errs}")

        rc, errs, _ = run_on(valid_txt.replace("| `default` | 1 | 1 | `File > New` |", "| `default` | `null` | 1 | `File > New` |"))
        check_case("missing-ref-order-fails", rc == 1 and any("missing-ref-order" in e for e in errs), f"errs={errs}")

        rc, errs, _ = run_on(valid_txt.replace("| `default` | `null` | 4 | `null` |", "| `default` | 9 | 4 | `null` |"))
        check_case("invalid-ref-order-fails", rc == 1 and any("invalid-ref-order" in e for e in errs), f"errs={errs}")

        rc, errs, _ = run_on(valid_txt.replace("| `default` | 1 | 1 | `File > New` |", "| `default` | `abc` | 1 | `File > New` |"))
        check_case("bad-ref-order-fails", rc == 1 and any("bad-ref-order" in e for e in errs), f"errs={errs}")

        rc, errs, _ = run_on(valid_txt.replace("| `default` | 1 | 1 | `File > New` |", "| `default` | 1 | `null` | `File > New` |"))
        check_case("missing-order-fails", rc == 1 and any("missing-order" in e for e in errs), f"errs={errs}")

        rc, errs, _ = run_on(valid_txt.replace("| `default` | 3 | `null` | `File > Share for Review` |", "| `default` | 3 | 5 | `File > Share for Review` |"))
        check_case("invalid-order-fails", rc == 1 and any("invalid-order" in e for e in errs), f"errs={errs}")

        rc, errs, _ = run_on(valid_txt.replace("| `default` | `null` | 4 | `null` | `null` | `file.export_webp` |", "| `default` | `null` | 4 | `null` | `AI-0960` | `file.export_webp` |"))
        check_case("invalid-inventory-id-fails", rc == 1 and any("invalid-inventory-id" in e for e in errs), f"errs={errs}")

        rc, errs, _ = run_on(valid_txt.replace("| `AI-0960` | `file.new` | `New` |", "| `AI-0960` | `null` | `New` |"))
        check_case("missing-our-id-fails", rc == 1 and any("missing-our-id" in e for e in errs), f"errs={errs}")

        rc, errs, _ = run_on(valid_txt.replace("| `AI-0963` | `null` | `null` |", "| `AI-0963` | `file.share` | `null` |"))
        check_case("invalid-our-id-fails", rc == 1 and any("invalid-our-id" in e for e in errs), f"errs={errs}")

        rc, errs, _ = run_on(valid_txt.replace("| `AI-0960` | `file.new` | `New` |", "| `AI-0960` | `file.new` | `null` |"))
        check_case("missing-our-label-fails", rc == 1 and any("missing-our-label" in e for e in errs), f"errs={errs}")

        rc, errs, _ = run_on(valid_txt.replace("| `AI-0963` | `null` | `null` |", "| `AI-0963` | `null` | `Share` |"))
        check_case("invalid-our-label-fails", rc == 1 and any("invalid-our-label" in e for e in errs), f"errs={errs}")

        rc, errs, _ = run_on(valid_txt.replace("| `glossary:image-trace` |", "| `glossary:no-such-slug` |"))
        check_case("unknown-glossary-ref-fails", rc == 1 and any("unknown-glossary-ref" in e for e in errs), f"errs={errs}")

        rc, errs, _ = run_on(valid_txt.replace(
            "| `default` | 1 | 1 | `File > New` | `AI-0960` | `file.new` | `New` | `Ctrl+N` | `same` | `built` | `driven` | `same` |  |\n"
            "| `default` | 2 | 2 | `File > Save` | `AI-0961` | `file.save` | `Save` | `Ctrl+S` | `same` | `built` | `driven` | `same` |  |\n"
            "| `default` | `null` | 3 | `---` | `null` | `sep.file_own` | `---` | `null` | `own` | `built` | `driven` | `same` | `analog:File > Save` |\n"
            "| `default` | `null` | 4 | `null` | `null` | `file.export_webp` | `Export WebP` | `null` | `own` | `planned: D01 T13 §3` | `driven` | `same` | `analog:File > Save` |",
            "| `default` | `null` | 1 | `---` | `null` | `sep.file_own` | `---` | `null` | `own` | `built` | `driven` | `same` | `analog:File > Save` |\n"
            "| `default` | `null` | 2 | `null` | `null` | `file.export_webp` | `Export WebP` | `null` | `own` | `planned: D01 T13 §3` | `driven` | `same` | `analog:File > Save` |\n"
            "| `default` | 1 | 3 | `File > New` | `AI-0960` | `file.new` | `New` | `Ctrl+N` | `same` | `built` | `driven` | `same` |  |\n"
            "| `default` | 2 | 4 | `File > Save` | `AI-0961` | `file.save` | `Save` | `Ctrl+S` | `same` | `built` | `driven` | `same` |  |",
        ))
        check_case("own-placement-order-fails", rc == 1 and any("own-placement-order" in e for e in errs), f"errs={errs}")

        rc, errs, _ = run_on(valid_txt.replace("| `Selection tool` | `yes` |", "| `Selection tool` | `maybe` |"))
        check_case("bad-tool-default-fails", rc == 1 and any("bad-tool-default" in e for e in errs), f"errs={errs}")

        rc, errs, _ = run_on(valid_txt.replace("| `V` | `no` |", "| `V` | `sometimes` |"))
        check_case("bad-shift-cycle-fails", rc == 1 and any("bad-shift-cycle" in e for e in errs), f"errs={errs}")

        rc, errs, _ = run_on(valid_txt.replace("| `Layers` | `right` |", "| `Layers` | `middle` |"))
        check_case("bad-dock-side-fails", rc == 1 and any("bad-dock-side" in e for e in errs), f"errs={errs}")

        rc, errs, _ = run_on(valid_txt.replace("| 1 | 1 | `no` | `panel` |", "| 1 | 1 | `maybe` | `panel` |", 1))
        check_case("bad-collapsed-fails", rc == 1 and any("bad-collapsed" in e for e in errs), f"errs={errs}")

        rc, errs, _ = run_on(valid_txt.replace("| `no` | `panel` | `AI-0822` |", "| `no` | `widget` | `AI-0822` |"))
        check_case("bad-panel-item-kind-fails", rc == 1 and any("bad-panel-item-kind" in e for e in errs), f"errs={errs}")

        rc, errs, _ = run_on(valid_txt.replace("| `default` | `Magic Wand` | `right` | 1 | 2 | 2 | 2 | `no` | `panel-menu` | `AI-0107` |", "| `default` | `NoSuchPanel` | `right` | 1 | 2 | 2 | 2 | `no` | `panel-menu` | `AI-0107` |"))
        check_case("unknown-panel-fails", rc == 1 and any("unknown-panel" in e for e in errs), f"errs={errs}")

        rc, errs, _ = run_on(valid_txt.replace("| `default` | `dlg.new_document` | `New Document` |", "| `default` | `null` | `New Document` |"))
        check_case("missing-dialog-id-fails", rc == 1 and any("missing-dialog-id" in e for e in errs), f"errs={errs}")

        rc, errs, _ = run_on(valid_txt.replace("| `Dimensions` | 1 | 1 | 1 |", "| `Dimensions` | 1 | 1 | `abc` |"))
        check_case("bad-tab-order-fails", rc == 1 and any("bad-tab-order" in e for e in errs), f"errs={errs}")

        rc, errs, _ = run_on(valid_txt.replace("| `Cancel, Create` |", "| `null` |"))
        check_case("missing-button-order-fails", rc == 1 and any("missing-button-order" in e for e in errs), f"errs={errs}")

        rc, errs, _ = run_on(valid_txt.replace(
            "### Isotone-only terms\n\n| Ref term | Inventory id | Our id | Isotone term | Status | Availability | Notes |\n| --- | --- | --- | --- | --- | --- | --- |\n| `null` | `null` | `term.iso_grid` | `Isotone Grid` | `own` | `built` | Closest concept: document grid |",
            "### Extra terms\n\n| Ref term | Inventory id | Our id | Isotone term | Status | Availability | Notes |\n| --- | --- | --- | --- | --- | --- | --- |\n| `null` | `null` | `term.iso_grid` | `Isotone Grid` | `own` | `built` | Closest concept: document grid |",
        ))
        check_case("own-terminology-table-fails", rc == 1 and any("own-terminology-table" in e for e in errs), f"errs={errs}")

        rc, errs, _ = run_on(valid_txt.replace("| `null` | `null` | `term.iso_grid` |", "| `Grid` | `null` | `term.iso_grid` |"))
        check_case("own-terminology-ref-fails", rc == 1 and any("own-terminology-ref" in e for e in errs), f"errs={errs}")

        rc, errs, _ = run_on(valid_txt.replace("| Closest concept: document grid |", "|  |"))
        check_case("own-terminology-notes-fails", rc == 1 and any("own-terminology-notes" in e for e in errs), f"errs={errs}")

        rc, errs, _ = run_on(valid_txt.replace("| `default` | `illustrator` | `global` |", "| `default` | `illustrator` | `panel:Layers` |"))
        check_case("bad-scope-fails", rc == 1 and any("bad-scope" in e for e in errs), f"errs={errs}")

        rc, errs, _ = run_on(valid_txt.replace("| `dialog:dlg.new_document` |", "| `dialog:dlg.nonexistent` |"))
        check_case("unknown-dialog-scope-fails", rc == 1 and any("unknown-dialog-scope" in e for e in errs), f"errs={errs}")

        rc, errs, _ = run_on(valid_txt.replace(
            "| `default` | `illustrator` | `global` | 1 | 1 | `Space` | `AI-0898` | `view.temp_pan` | `Hand tool` | `same` | `built` | `driven` | `same` | Hold to pan |",
            "| `default` | `illustrator` | `global` | `null` | 1 | `F9` | `null` | `file.export_webp` | `Export WebP` | `own` | `planned: D01 T13 §3` | `driven` | `same` | `analog:File > Save` |\n"
            "| `default` | `illustrator` | `global` | 1 | 2 | `Space` | `AI-0898` | `view.temp_pan` | `Hand tool` | `same` | `built` | `driven` | `same` | Hold to pan |",
        ))
        check_case("own-shortcut-order-fails", rc == 1 and any("own-shortcut-order" in e for e in errs), f"errs={errs}")

        rc, errs, _ = run_on(valid_txt.replace(
            "| `default` | 1 | 1 | `File > New` | `AI-0960` | `file.new` | `New` | `Ctrl+N` | `same` | `built` | `driven` | `same` |  |",
            "| `common` | 1 | 1 | `File > New` | `AI-0960` | `file.new` | `New` | `Ctrl+N` | `same` | `built` | `driven` | `same` |  |",
        ).replace(
            "| `default` | 1 | 1 | `Object > Image Trace` | `AI-0962` | `object.vector_trace` | `Vector Trace` | `null` | `renamed` | `planned: D01 T13 §3` | `driven` | `same` | `glossary:image-trace` |",
            "| `default` | 1 | 1 | `Object > Image Trace` | `AI-0962` | `object.vector_trace` | `Vector Trace` | `null` | `renamed` | `planned: D01 T13 §3` | `driven` | `same` | `glossary:image-trace` |\n"
            "| `default` | 2 | 2 | `Object > New` | `AI-0960` | `file.new` | `New` | `Ctrl+Alt+N` | `same` | `built` | `driven` | `same` | `overrides:NoSuchMenu` |",
        ))
        check_case("unknown-override-location-fails", rc == 1 and any("unknown-override-location" in e for e in errs), f"errs={errs}")

        # 21. Mechanical class invariant: EVERY rule code emitted anywhere in scripts/layout-map.py must be triggered by a failing fixture above!
        src_tree = ast.parse(Path(__file__).read_text(encoding="utf-8"))
        all_emitted_rules: set[str] = set()
        for node in ast.walk(src_tree):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
                if node.func.id == "add" and len(node.args) >= 2 and isinstance(node.args[1], ast.Constant) and isinstance(node.args[1].value, str):
                    all_emitted_rules.add(node.args[1].value)
                elif node.func.id == "fmt_err" and len(node.args) >= 3 and isinstance(node.args[2], ast.Constant) and isinstance(node.args[2].value, str):
                    all_emitted_rules.add(node.args[2].value)
        uncovered_rules = sorted(all_emitted_rules - observed_rules)
        check_case(
            "every-rule-has-failing-fixture",
            not uncovered_rules and len(all_emitted_rules) >= 80,
            f"uncovered={uncovered_rules} total={len(all_emitted_rules)} observed={len(observed_rules)}",
        )

    print(f"layout-map --self-test: {passed} passed, {failed} failed")
    return 0 if failed == 0 else 1


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate Isotone layout maps against format, glossary, and reference inventories.")
    parser.add_argument("--self-test", action="store_true", help="Run built-in passing and failing fixtures.")
    parser.add_argument("--maps-dir", type=Path, default=ROOT / "docs" / "design" / "layout-maps")
    parser.add_argument("--inventory-dir", type=Path, default=ROOT / "docs" / "parity" / "sources")
    parser.add_argument("--glossary", type=Path, default=ROOT / "docs" / "design" / "layout-maps" / "glossary.md")
    parser.add_argument("--backlog", type=Path, default=ROOT / "todo" / "backlog.md")
    parser.add_argument("--todo-dir", type=Path, default=ROOT / "todo")
    parser.add_argument("--repo-root", type=Path, default=ROOT)
    args = parser.parse_args(argv)

    if args.self_test:
        return run_self_test()

    rc, errors, summaries = run_check(
        maps_dir=args.maps_dir,
        inventory_dir=args.inventory_dir,
        glossary_path=args.glossary,
        backlog_path=args.backlog,
        todo_dir=args.todo_dir,
        repo_root=args.repo_root,
    )
    for err in errors:
        print(err)
    for s in summaries:
        print(s)
    return rc


if __name__ == "__main__":
    sys.exit(main())
