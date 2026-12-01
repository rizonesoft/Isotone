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
    r"^(?:same|same-in-[A-Za-z0-9._-]+|moved-in-[A-Za-z0-9._-]+|"
    r"renamed-in-[A-Za-z0-9._-]+|removed-in-[A-Za-z0-9._-]+|"
    r"added-in-[A-Za-z0-9._-]+)$"
)
PLANNED_RE = re.compile(r"^planned:\s*(D\d{2}\s+T\d{2}\s+§\d+)$")
GLOSSARY_REF_RE = re.compile(r"\bglossary:([a-z0-9-]+)\b")
BACKLOG_REF_RE = re.compile(r"\b(B-\d{3})\b")
ANALOG_REF_RE = re.compile(r"analog:([^;)]+)")
OVERRIDES_REF_RE = re.compile(r"overrides:([^;)]+)")
OPERATOR_DECISION_RE = re.compile(r"operator decision\s+\d{4}-\d{2}-\d{2}", re.IGNORECASE)
SECTION_REF_RE = re.compile(r"^D(\d{2})\s+T(\d{2})\s+§(\d+)$")

VALID_KEY_NAMES = {
    "Space", "Enter", "Return", "Tab", "Esc", "Escape", "Backspace", "Delete",
    "Del", "Insert", "Ins", "Home", "End", "PageUp", "PageDown", "Up", "Down",
    "Left", "Right", "Plus", "Minus", "Comma", "Period", "Slash", "Backslash",
    "Semicolon", "Quote", "Backtick", "BracketLeft", "BracketRight",
}
FUNC_KEY_RE = re.compile(r"^F(?:[1-9]|1[0-9]|2[0-4])$")
SINGLE_KEY_RE = re.compile(r"^[A-Z0-9\[\]\\;',./`=-]$")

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
    return strip_md(val) in ("", "null", "None", "--")


def parse_positive_int(val: str) -> int | None:
    s = strip_md(val)
    if re.fullmatch(r"[1-9]\d*", s):
        return int(s)
    return None


def validate_shortcut_syntax(shortcut: str) -> bool:
    """Validate canonical Ctrl+Shift+Alt+<Key> modifier order."""
    s = strip_md(shortcut)
    if not s or s == "null":
        return True
    if s == "+":
        return True
    # Handle trailing '+' as key (e.g. Ctrl++)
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
    if key in VALID_KEY_NAMES or FUNC_KEY_RE.match(key) or SINGLE_KEY_RE.match(key) or key == "+":
        return True
    return False


def parse_glossary(path: Path) -> GlossaryData:
    data = GlossaryData()
    if not path.exists():
        return data
    section = 0
    lines = path.read_text(encoding="utf-8").splitlines()
    for line in lines:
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
            terms = [t.strip() for t in re.findall(r"`([^`]+)`", cols[0]) if t.strip()]
            data.kept_verbatim.extend(terms)
        elif section == 3 and len(cols) >= 1:
            if cols[0].lower() == "reference term":
                continue
            terms = [t.strip() for t in re.findall(r"`([^`]+)`", cols[0]) if t.strip()]
            data.omitted_terms.extend(terms)
    return data


def parse_backlog_ids(path: Path) -> set[str]:
    if not path.exists():
        return set()
    return set(BACKLOG_REF_RE.findall(path.read_text(encoding="utf-8")))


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
    todo13 = todo_dir / "01-core" / "TODO-13-isotone-layout-maps.md"
    required: set[str] = set()
    if not todo13.exists():
        return required
    for line in todo13.read_text(encoding="utf-8").splitlines():
        m = re.match(r"^\|\s*§(\d+)\s*\|[^|]+\|\s*\[x\]\s*\|", line, re.IGNORECASE)
        if m:
            sec = int(m.group(1))
            if sec in REQUIRED_MAP_SECTIONS:
                required.add(REQUIRED_MAP_SECTIONS[sec])
    return required


def infer_expected_parts(kind: str, where: str) -> set[str]:
    k = kind.strip().lower()
    w = where.strip().lower()
    parts: set[str] = set()

    if k in ("dialog", "dialog-option", "preference") or "dialog" in w or "preferences" in w:
        parts.add("Dialogs")
    if k == "tool" or "toolbar" in w or "tool rail" in w:
        parts.add("Tools")
    if k == "tool-option" or "options bar" in w or "control bar" in w or "control panel" in w:
        parts.add("Options bar")
    if k in ("panel", "panel-option") or "panel" in w or "properties" in w:
        parts.add("Panels")
    if "shortcuts" in w:
        parts.add("Shortcuts")
    if (
        k in ("command", "adjustment", "filter", "filter-option", "effect")
        or "menu" in w
        or re.search(r"\b(?:file|edit|image|layer|type|select|filter|effect|object|view|window|help|photo|library|develop|metadata|settings)\s*>", w)
    ):
        parts.add("Menus")
    return parts


def parse_inventory(path: Path) -> dict[str, InventoryRow]:
    rows: dict[str, InventoryRow] = {}
    if not path.exists():
        return rows
    for line in path.read_text(encoding="utf-8").splitlines():
        s = line.strip()
        if not s.startswith("|"):
            continue
        cols = [strip_md(c) for c in split_pipe_row(s)]
        if len(cols) < 4:
            continue
        inv_id = cols[0]
        if not re.match(r"^(?:PS-[AB]|AI|LR|CD|AF|GP|AC|IV)-\d{3,5}$", inv_id):
            continue
        feature, kind, where = cols[1], cols[2], cols[3]
        expected = infer_expected_parts(kind, where)
        if kind.lower() in SURFACE_KINDS or expected:
            if not expected:
                expected = {"Menus", "Tools", "Options bar", "Panels", "Dialogs", "Shortcuts"}
            rows[inv_id] = InventoryRow(
                inv_id=inv_id,
                feature=feature,
                kind=kind.lower(),
                where=where,
                expected_parts=expected,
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
    text = map_path.read_text(encoding="utf-8")
    lines = text.splitlines()

    def add(line_no: int, rule: str, msg: str) -> None:
        findings.append(Finding(rel, line_no, rule, msg))

    # 1. Parse header metadata and part structure
    header: dict[str, tuple[int, str]] = {}
    part_order_seen: list[tuple[int, str]] = []
    tables: list[MapTable] = []

    current_part: str | None = None
    current_sub: str = ""
    i = 0
    n = len(lines)
    while i < n:
        line = lines[i]
        s = line.strip()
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
                    raw = lines[i].strip()
                    vals = split_pipe_row(raw)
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

    # Validate header fields
    app_name = ""
    if "app" not in header:
        add(1, "missing-header", "missing required '- **App:**' header")
    else:
        app_name = strip_md(header["app"][1]).lower()

    captured_ver = ""
    if "reference program and captured version" not in header:
        add(1, "missing-header", "missing required '- **Reference program and captured version:**' header")
    else:
        captured_ver = extract_version_token(header["reference program and captured version"][1]) or ""

    baseline_path: Path | None = None
    baseline_ver = ""
    if "parity baseline" not in header:
        add(1, "missing-header", "missing required '- **Parity baseline:**' header")
    else:
        bm = re.search(r"([A-Za-z0-9._-]+\.md)", header["parity baseline"][1])
        if not bm:
            add(header["parity baseline"][0], "bad-baseline", "Parity baseline must name a .md inventory file")
        else:
            cand = inventory_dir / bm.group(1)
            if not cand.exists():
                add(header["parity baseline"][0], "missing-baseline", f"baseline inventory not found: {bm.group(1)}")
            else:
                baseline_path = cand
                baseline_ver = extract_version_token(bm.group(1)) or ""

    if "part sources" not in header:
        add(1, "missing-header", "missing required '- **Part sources:**' header")
    else:
        src_line, src_val = header["part sources"]
        for dm in re.finditer(r"driven:\s*([^\s,;)]+)", src_val):
            raw_p = strip_md(dm.group(1))
            p_abs = Path(raw_p) if Path(raw_p).is_absolute() else (repo_root / raw_p)
            if not p_abs.exists():
                add(src_line, "missing-source", f"driven capture source file not found: {raw_p}")
        if not re.search(r"(?:driven:|docs:https?://)", src_val):
            add(src_line, "bad-source", "Part sources must name 'driven: <path>' or 'docs: <https://...>'")

    # Validate 7 parts presence and order
    seen_headings = [h for _, h in part_order_seen]
    for req_h in PARTS_ORDER:
        if req_h not in seen_headings:
            add(1, "missing-part", f"missing required part '## {req_h}'")
    present_expected = [h for h in seen_headings if h in PARTS_ORDER]
    if present_expected != [h for h in PARTS_ORDER if h in present_expected]:
        add(part_order_seen[0][0], "part-order", f"parts out of required order: {present_expected}")

    # Load baseline inventory
    inventory = parse_inventory(baseline_path) if baseline_path else {}
    version_mismatch = bool(captured_ver and baseline_ver and captured_ver != baseline_ver)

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

    # Trackers across rows
    status_counts: Counter[str] = Counter()
    part_counts: Counter[str] = Counter()
    mapped_inv_parts: dict[str, set[str]] = defaultdict(set)

    # For parent references & cross-part checks
    declared_tools: set[str] = set()
    declared_panels: set[str] = set()
    declared_dialogs: set[str] = set()
    non_shortcut_ids: set[str] = set()
    our_id_labels: dict[str, tuple[str, int]] = {}
    our_id_inv: dict[str, tuple[str, int]] = {}
    appearance_keys: set[tuple[str, str, str, str, str]] = set()

    # Pass A: collect declared tools, panels, dialogs, and non-shortcut IDs
    for row in all_rows:
        c = row.cells
        status = c.get("Status", "")
        our_id = c.get("Our id", "")
        if status != "omitted" and not is_null(our_id):
            if row.part != "Shortcuts":
                non_shortcut_ids.add(our_id)
            if row.part == "Tools":
                declared_tools.add(our_id)
            if row.part == "Panels" and c.get("Item kind", "") == "panel":
                declared_panels.add(c.get("Panel", ""))
            if row.part == "Dialogs" and not is_null(c.get("Dialog id", "")):
                declared_dialogs.add(c.get("Dialog id", ""))

    # Container trackers for ordering and placement
    # key -> list[TableRow]
    ordered_containers: dict[tuple[str, ...], list[TableRow]] = defaultdict(list)
    tool_group_defaults: dict[tuple[str, str], list[int]] = defaultdict(list)
    dialog_tab_orders: dict[tuple[str, str], list[tuple[int, int]]] = defaultdict(list)
    dialog_button_orders: dict[tuple[str, str], dict[str, int]] = defaultdict(dict)

    # Shortcut & context tracking
    # list of (row, context, profile, scope, location, shortcut, group)
    raw_bindings: list[tuple[TableRow, str, str, str, str, str, str]] = []
    # For inheritance/override tracking: context -> part -> our_id -> list[(location, row)]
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
        inv_id = c.get("Inventory id", "null")
        our_id = c.get("Our id", "null")
        label_col = "Isotone term" if part == "Terminology" else ("Action" if part == "Shortcuts" else "Our label")
        our_label = c.get(label_col, "null")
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

        if status not in VALID_STATUSES:
            add(row.line, "unknown-status", f"unknown Status '{status}'")
            continue
        status_counts[status] += 1

        # Availability validation
        if status == "omitted":
            if avail != "n/a":
                add(row.line, "invalid-availability", f"omitted row must have Availability 'n/a', got '{avail}'")
        else:
            if avail == "built":
                pass
            else:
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
            if src != "driven" and not re.match(r"^docs:https?://\S+$", src):
                add(row.line, "bad-source", f"Source must be 'driven' or 'docs:https://...', got '{src}'")
            if not BASELINE_NOTE_RE.match(baseline_note):
                add(row.line, "bad-baseline-note", f"invalid Baseline note '{baseline_note}'")
            if baseline_note.startswith("added-in-") and not is_null(inv_id):
                add(row.line, "bad-baseline-note", f"added-in row must have Inventory id 'null', got '{inv_id}'")

        # Field applicability by Status
        if part != "Terminology":
            ref_ord_raw = c.get("Ref order", "null")
            ord_raw = c.get("Order", "null")
            ref_ord = parse_positive_int(ref_ord_raw)
            ord_num = parse_positive_int(ord_raw)

            if status == "same":
                if is_null(ref_ord_raw):
                    if not (is_separator or baseline_note.startswith("removed-in-")):
                        add(row.line, "missing-ref-order", "same row requires numeric Ref order unless separator or removed-in-<ver>")
                elif ref_ord is None:
                    add(row.line, "bad-ref-order", f"Ref order must be positive integer or null, got '{ref_ord_raw}'")
                if ord_num is None:
                    add(row.line, "missing-order", f"same row requires positive integer Order, got '{ord_raw}'")
            elif status == "renamed":
                if is_null(ref_ord_raw):
                    if not baseline_note.startswith("removed-in-"):
                        add(row.line, "missing-ref-order", "renamed row requires numeric Ref order unless removed-in-<ver>")
                elif ref_ord is None:
                    add(row.line, "bad-ref-order", f"Ref order must be positive integer or null, got '{ref_ord_raw}'")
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
                    add(row.line, "bad-ref-order", f"Ref order must be positive integer or null, got '{ref_ord_raw}'")
                if not is_null(ord_raw):
                    add(row.line, "invalid-order", f"omitted row must have Order 'null', got '{ord_raw}'")

        if status == "omitted":
            if not is_null(our_id):
                add(row.line, "invalid-our-id", f"omitted row must have Our id 'null', got '{our_id}'")
            if not is_null(our_label):
                add(row.line, "invalid-our-label", f"omitted row must have {label_col} 'null', got '{our_label}'")
            # Must cite operator decision or existing B-NNN
            has_op = bool(OPERATOR_DECISION_RE.search(notes))
            b_refs = BACKLOG_REF_RE.findall(notes)
            valid_b = [b for b in b_refs if (not backlog_ids or b in backlog_ids)]
            invalid_b = [b for b in b_refs if (backlog_ids and b not in backlog_ids)]
            if invalid_b:
                add(row.line, "unknown-backlog-id", f"omitted row cites unknown backlog entry: {', '.join(invalid_b)}")
            if not has_op and not valid_b:
                add(row.line, "missing-omission-reason", "omitted row Notes must cite an operator decision (YYYY-MM-DD) or an existing backlog entry (B-NNN)")
        else:
            if is_null(our_id):
                add(row.line, "missing-our-id", f"{status} row requires Our id")
            if is_null(our_label):
                add(row.line, "missing-our-label", f"{status} row requires {label_col}")

        # Glossary checks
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
                    ref_norm = normalize_label(ref_val)
                    iso_norm = normalize_label(our_label)
                    ref_ok = any(t.lower() in ref_norm or ref_norm in t.lower() for t in entry.ref_terms)
                    iso_ok = any(t.lower() in iso_norm or iso_norm in t.lower() for t in entry.isotone_terms)
                    if not ref_ok:
                        add(row.line, "glossary-ref-mismatch", f"glossary:{gid} reference terms {entry.ref_terms} do not match '{ref_val}'")
                    if not iso_ok:
                        add(row.line, "glossary-label-mismatch", f"Our label '{our_label}' does not match glossary:{gid} allowed replacements {entry.isotone_terms}")
        elif status == "same" and not is_separator:
            # Ensure a trademarked term from Glossary Section 1 is not marked 'same'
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
        if not is_null(inv_id):
            if inventory:
                inv_row = inventory.get(inv_id)
                if inv_row is None:
                    add(row.line, "unknown-inventory-id", f"inventory id '{inv_id}' not found in baseline inventory")
                else:
                    mapped_inv_parts[inv_id].add(part)
                    # Silent rename/move detection on version mismatch
                    if version_mismatch and baseline_note in ("same", f"same-in-{captured_ver}") and part != "Terminology":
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
                if is_null(did):
                    add(row.line, "missing-dialog-id", "Dialogs row requires Dialog id")
                tab_ord = parse_positive_int(c.get("Tab order", ""))
                if tab_ord is None:
                    add(row.line, "bad-tab-order", f"Tab order must be positive integer, got '{c.get('Tab order', '')}'")
                else:
                    dialog_tab_orders[(ctx, did)].append((tab_ord, row.line))
                btn_ord = c.get("Button order", "").strip()
                if is_null(btn_ord):
                    add(row.line, "missing-button-order", "Dialogs row requires non-empty Button order")
                else:
                    dialog_button_orders[(ctx, did)].setdefault(btn_ord, row.line)
        elif part == "Shortcuts":
            ordered_containers[("Shortcuts", ctx, profile)].append(row)
            sc = c.get("Shortcut", "null")
            loc = f"{scope}:{sc}"
            if scope != "global" and not re.match(r"^dialog:[A-Za-z0-9._-]+$", scope):
                add(row.line, "bad-scope", f"Shortcuts Scope must be 'global' or 'dialog:<Dialog id>', got '{scope}'")
            if status != "omitted" and profile != default_profile:
                if our_id not in non_shortcut_ids:
                    add(row.line, "unknown-override-target", f"alternative-profile shortcut target '{our_id}' not found in Parts 1, 2, 4, or 5")
                if scope.startswith("dialog:"):
                    target_dlg = scope.split(":", 1)[1]
                    if target_dlg not in declared_dialogs:
                        add(row.line, "unknown-dialog-scope", f"alternative-profile dialog scope '{target_dlg}' not found in Part 5 Dialogs")
        else:
            loc = ref_val

        # Appearance key & Our id consistency
        if status != "omitted" and not is_null(our_id):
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
                if not is_null(inv_id):
                    if our_id in our_id_inv and our_id_inv[our_id][0] != inv_id:
                        add(row.line, "conflicting-our-id", f"Our id '{our_id}' bound to different inventory id '{inv_id}' (first '{our_id_inv[our_id][0]}' at line {our_id_inv[our_id][1]})")
                    else:
                        our_id_inv[our_id] = (inv_id, row.line)

            ctx_appearances[ctx][part][our_id].append((loc, row))

        # Shortcut syntax & collection
        if part in ("Menus", "Tools", "Panels", "Dialogs", "Shortcuts") and status != "omitted":
            sc = c.get("Shortcut", "null")
            if not is_null(sc):
                if not validate_shortcut_syntax(sc):
                    add(row.line, "malformed-shortcut", f"shortcut '{sc}' must follow Ctrl+Shift+Alt+<Key> order")
                else:
                    grp = c.get("Group", "") if part == "Tools" else ""
                    raw_bindings.append((row, ctx, profile, scope, loc, sc, grp))

    # Pass C: container ordering, monotonic Ref order, own analog + separator placement
    for ckey, crows in ordered_containers.items():
        part = ckey[0]
        # 1. Contiguous 1..N Order check
        orders = [(parse_positive_int(r.cells.get("Order", "")), r.line) for r in crows if not is_null(r.cells.get("Order", ""))]
        ord_vals = [o for o, _ in orders if o is not None]
        seen_o: set[int] = set()
        for o, lno in orders:
            if o is None:
                continue
            if o in seen_o:
                add(lno, "duplicate-position", f"duplicate Order {o} in {ckey}")
            seen_o.add(o)
        if ord_vals and sorted(ord_vals) != list(range(1, len(ord_vals) + 1)):
            add(crows[0].line, "non-contiguous-order", f"Order values {ord_vals} in {ckey} are not contiguous 1..{len(ord_vals)}")

        # 2. Strictly increasing Ref order among non-null Ref order rows
        last_ref: int | None = None
        for r in crows:
            ro = parse_positive_int(r.cells.get("Ref order", ""))
            if ro is not None:
                if last_ref is not None and ro <= last_ref:
                    add(r.line, "ref-order-violation", f"Ref order {ro} is not strictly greater than previous {last_ref} in {ckey}")
                last_ref = ro

        # 3. Own row placement rules
        if part == "Shortcuts":
            seen_own = False
            for r in crows:
                st = r.cells.get("Status", "")
                if st == "own":
                    seen_own = True
                elif seen_own and not is_null(r.cells.get("Ref order", "")):
                    add(r.line, "own-shortcut-order", f"reference shortcut appears after own shortcut in {ckey}")
        else:
            # Separator-bearing parts: Menus, Tools, Options bar, Panels, Dialogs
            non_own_refs: set[str] = set()
            for r in crows:
                if r.cells.get("Status", "") != "own":
                    for k in ("Ref path", "Tool", "Control", "Panel", "Our id", "Inventory id"):
                        v = r.cells.get(k, "")
                        if not is_null(v):
                            non_own_refs.add(v.strip())
            for idx, r in enumerate(crows):
                if r.cells.get("Status", "") != "own":
                    continue
                is_sep = (part == "Menus" and r.cells.get("Ref path", "") == "---") or r.cells.get("Our label", "") == "---"
                am = ANALOG_REF_RE.search(r.cells.get("Notes", ""))
                if not am:
                    add(r.line, "missing-analog", "own row Notes must cite 'analog:<ref_path_or_id>'")
                else:
                    analog_target = am.group(1).strip()
                    if analog_target not in non_own_refs:
                        add(r.line, "unresolved-analog", f"analog '{analog_target}' not found among non-own rows in {ckey}")
                if not is_sep:
                    # Must sit behind a separator ('---') in this container
                    has_preceding_sep = any(
                        ((part == "Menus" and prev.cells.get("Ref path", "") == "---") or prev.cells.get("Our label", "") == "---")
                        for prev in crows[:idx]
                    )
                    if not has_preceding_sep:
                        add(r.line, "missing-own-separator", f"own row '{r.cells.get('Our id', '')}' must be placed behind a separator ('---') in {ckey}")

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

    # Pass E: Context inheritance, ambiguous overrides, and effective shortcut collisions
    all_contexts = sorted(set(ctx_appearances.keys()) | {b[1] for b in raw_bindings})
    concrete_contexts = [c for c in all_contexts if c != "common"] or ["default"]
    common_apps = ctx_appearances.get("common", {})

    # Check override ambiguity for each mode context
    overridden_common: dict[str, set[tuple[str, str, str]]] = defaultdict(set)  # mode -> {(part, loc, our_id)}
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
                            matching = [cl for cl, _ in common_locs if cl == target_loc]
                            if not matching:
                                add(mrow.line, "unknown-override-location", f"overrides:{target_loc} does not match any common appearance of '{our_id}' in {part}")
                            else:
                                overridden_common[mode].add((part, target_loc, our_id))
                    else:
                        overridden_common[mode].add((part, common_locs[0][0], our_id))

    # Build effective bindings per (mode, profile)
    all_profiles = sorted({b[2] for b in raw_bindings} | {default_profile})
    for mode in concrete_contexts:
        for prof in all_profiles:
            eff_global: dict[str, list[tuple[TableRow, str, str]]] = defaultdict(list)  # sc -> [(row, part, group)]
            eff_dialog: dict[tuple[str, str], list[TableRow]] = defaultdict(list)  # (dlg_id, sc) -> [row]

            # Collect base (default_profile) bindings overridden in prof by Part 7
            alt_rebound_ids: set[tuple[str, str]] = set()  # (scope, our_id)
            if prof != default_profile:
                for row, ctx, p, scope, loc, sc, grp in raw_bindings:
                    if p == prof and ctx in ("common", mode):
                        alt_rebound_ids.add((scope, row.cells.get("Our id", "")))

            for row, ctx, p, scope, loc, sc, grp in raw_bindings:
                if ctx not in ("common", mode):
                    continue
                our_id = row.cells.get("Our id", "")
                if ctx == "common" and (row.part, loc, our_id) in overridden_common[mode]:
                    continue
                # Include bindings for this profile, plus inherited default-profile bindings not rebound in prof
                if p == prof:
                    pass
                elif prof != default_profile and p == default_profile and row.part != "Shortcuts":
                    if (scope, our_id) in alt_rebound_ids:
                        continue
                else:
                    continue

                if scope == "global":
                    for prev_row, prev_part, prev_grp in eff_global[sc]:
                        same_tool_group = (
                            row.part == "Tools"
                            and prev_part == "Tools"
                            and grp == prev_grp
                            and grp != ""
                        )
                        if not same_tool_group and our_id != prev_row.cells.get("Our id", ""):
                            add(
                                row.line,
                                "duplicate-shortcut",
                                f"shortcut '{sc}' in ({mode}, {prof}) collides with '{prev_row.cells.get('Our id', '')}' (line {prev_row.line})",
                            )
                    eff_global[sc].append((row, row.part, grp))
                elif scope.startswith("dialog:"):
                    dlg_id = scope.split(":", 1)[1]
                    for prev_row in eff_dialog[(dlg_id, sc)]:
                        if our_id != prev_row.cells.get("Our id", ""):
                            add(
                                row.line,
                                "duplicate-dialog-shortcut",
                                f"dialog shortcut '{sc}' in ({mode}, {prof}, {dlg_id}) collides with '{prev_row.cells.get('Our id', '')}' (line {prev_row.line})",
                            )
                    eff_dialog[(dlg_id, sc)].append(row)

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
    glossary = parse_glossary(glossary_path)
    backlog_ids = parse_backlog_ids(backlog_path)
    todo_sections = parse_todo_sections(todo_dir)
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
| `glossary:neural-filters` | `Neural Filters` | `AI Filters` | Gesso | 54 / 0 / 0 | Adobe trademark |

## 2. Kept verbatim (`Status: same`)

| Term | Apps | Inventory hits | Disposition |
| --- | --- | :---: | --- |
| `Layers` | Stilus, Gesso | standard | keep-verbatim |

## 3. Omitted (`Status: omitted`)

| Reference term | Inventory hits | Disposition | Reason |
| --- | :---: | --- | --- |
| `Creative Cloud` | 1 | omit-cloud-service | excluded:cloud |
"""

BASE_BACKLOG = """# Backlog
- **B-047** Content Credentials
"""

BASE_TODO13 = """# TODO-13
| §1 | Format | [x] |
| §2 | Checker | [ ] |
| §3 | Stilus | [ ] |
| §4 | Gesso | [ ] |
| §5 | Albumen | [ ] |

## 1. Format
## 2. Checker
## 3. Stilus
"""


def build_valid_map(capture_rel: str, *, cap_ver: str = "30.8", baseline_name: str = "illustrator-30.8.md", baseline_note: str = "same") -> str:
    return f"""# Stilus Layout Map

- **App:** Stilus
- **Reference program and captured version:** Illustrator {cap_ver}
- **Parity baseline:** `{baseline_name}`
- **Part sources:** driven: {capture_rel}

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
| `default` | `Magic Wand` | `right` | 1 | 2 | 2 | 2 | `no` | `panel-menu` | `AI-0107` | `panel.magic_wand.tol` | `Magic Wand tolerance` | `null` | `same` | `built` | `driven` | `{baseline_note}` |  |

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

        capture_file = tmp / "capture.json"
        capture_file.write_text("{}", encoding="utf-8")
        (inv_dir / "illustrator-30.8.md").write_text(BASE_INVENTORY, encoding="utf-8")
        glossary_path = maps_dir / "glossary.md"
        glossary_path.write_text(BASE_GLOSSARY, encoding="utf-8")
        backlog_path = todo_dir / "backlog.md"
        backlog_path.write_text(BASE_BACKLOG, encoding="utf-8")
        todo13_path = todo_dir / "01-core" / "TODO-13-isotone-layout-maps.md"
        todo13_path.write_text(BASE_TODO13, encoding="utf-8")

        def run_on(map_text: str | None, *, todo13_text: str = BASE_TODO13, extra_maps: dict[str, str] | None = None) -> tuple[int, list[str], list[str]]:
            for old in maps_dir.glob("*.md"):
                if old.name != "glossary.md":
                    old.unlink()
            todo13_path.write_text(todo13_text, encoding="utf-8")
            if map_text is not None:
                (maps_dir / "stilus.md").write_text(map_text, encoding="utf-8")
            if extra_maps:
                for fn, txt in extra_maps.items():
                    (maps_dir / fn).write_text(txt, encoding="utf-8")
            return run_check(
                maps_dir=maps_dir,
                inventory_dir=inv_dir,
                glossary_path=glossary_path,
                backlog_path=backlog_path,
                todo_dir=todo_dir,
                repo_root=tmp,
            )

        valid_txt = build_valid_map("capture.json")

        # 1. Empty maps dir before any map section is stamped -> exit 0
        rc, errs, sums = run_on(None)
        check_case("empty-maps-ok", rc == 0 and "0 map(s) present" in sums[0], f"rc={rc} errs={errs} sums={sums}")

        # 2. Valid baseline map -> exit 0 and exact counts (13/13 inventory)
        rc, errs, sums = run_on(valid_txt)
        check_case(
            "valid-map-clean",
            rc == 0 and not errs and "inventory 13/13" in sums[0] and "Menus=6" in sums[0] and "Tools=3" in sums[0] and "Dialogs=2" in sums[0],
            f"rc={rc} errs={errs} sums={sums}",
        )

        # 3. Missing inventory rows across preference, panel-option, panel, dialog, tool
        for inv_id in ("AI-0958", "AI-0107", "AI-0822", "AI-0957", "AI-0100"):
            mod = "\n".join(l for l in valid_txt.splitlines() if f"`{inv_id}`" not in l)
            rc, errs, _ = run_on(mod)
            check_case(f"missing-inv-{inv_id}", rc == 1 and any(inv_id in e and "missing-inventory-id" in e for e in errs), f"errs={errs}")

        # 4. Wrong part for inventory id (put panel-option AI-0107 only in Menus)
        wrong_part = valid_txt.replace("| `AI-0107` |", "| `null` |").replace("`AI-0960`", "`AI-0107`")
        rc, errs, _ = run_on(wrong_part)
        check_case("wrong-inventory-part", rc == 1 and any("wrong-inventory-part" in e and "AI-0107" in e for e in errs), f"errs={errs}")

        # 5. Unknown inventory id
        rc, errs, _ = run_on(valid_txt.replace("`AI-0960`", "`AI-9999`"))
        check_case("unknown-inventory-id", rc == 1 and any("unknown-inventory-id" in e for e in errs), f"errs={errs}")

        # 6. Glossary: wrong label with right citation, unrelated citation, trademark marked same
        rc, errs, _ = run_on(valid_txt.replace("| `Vector Trace` | `null` | `renamed`", "| `Image Trace` | `null` | `renamed`"))
        check_case("glossary-wrong-label", rc == 1 and any("glossary-label-mismatch" in e for e in errs), f"errs={errs}")

        rc, errs, _ = run_on(valid_txt.replace("`glossary:image-trace`", "`glossary:neural-filters`"))
        check_case("glossary-unrelated-citation", rc == 1 and any("glossary-app-mismatch" in e or "glossary-ref-mismatch" in e for e in errs), f"errs={errs}")

        rc, errs, _ = run_on(valid_txt.replace("| `Vector Trace` | `null` | `renamed` | `planned: D01 T13 §3` | `driven` | `same` | `glossary:image-trace` |", "| `Image Trace` | `null` | `same` | `planned: D01 T13 §3` | `driven` | `same` |  |"))
        check_case("trademark-marked-same", rc == 1 and any("trademark-marked-same" in e for e in errs), f"errs={errs}")

        # 7. Placement: broken Ref order (alphabetical swap), own without separator, unresolved analog
        swapped = valid_txt.replace(
            "| `default` | 1 | 1 | `File > New` | `AI-0960` | `file.new` | `New` | `Ctrl+N` | `same` | `built` | `driven` | `same` |  |\n"
            "| `default` | 2 | 2 | `File > Save` | `AI-0961` | `file.save` | `Save` | `Ctrl+S` | `same` | `built` | `driven` | `same` |  |",
            "| `default` | 2 | 1 | `File > Save` | `AI-0961` | `file.save` | `Save` | `Ctrl+S` | `same` | `built` | `driven` | `same` |  |\n"
            "| `default` | 1 | 2 | `File > New` | `AI-0960` | `file.new` | `New` | `Ctrl+N` | `same` | `built` | `driven` | `same` |  |",
        )
        rc, errs, _ = run_on(swapped)
        check_case("ref-order-violation", rc == 1 and any("ref-order-violation" in e for e in errs), f"errs={errs}")

        no_sep = "\n".join(l for l in valid_txt.splitlines() if "sep.file_own" not in l).replace("| `null` | 4 | `null` | `null` | `file.export_webp`", "| `null` | 3 | `null` | `null` | `file.export_webp`")
        rc, errs, _ = run_on(no_sep)
        check_case("missing-own-separator", rc == 1 and any("missing-own-separator" in e for e in errs), f"errs={errs}")

        bad_analog = valid_txt.replace("`analog:File > Save`", "`analog:File > Missing`")
        rc, errs, _ = run_on(bad_analog)
        check_case("unresolved-analog", rc == 1 and any("unresolved-analog" in e for e in errs), f"errs={errs}")

        # 8. Version mismatch: missing capture source & silent rename
        rc, errs, _ = run_on(build_valid_map("missing-capture.json"))
        check_case("missing-source", rc == 1 and any("missing-source" in e for e in errs), f"errs={errs}")

        mismatch_map = build_valid_map("capture.json", cap_ver="31.0", baseline_note="same-in-31.0").replace("`File > New`", "`File > Create Canvas`")
        rc, errs, _ = run_on(mismatch_map)
        check_case("unreconciled-version-change", rc == 1 and any("unreconciled-version-change" in e for e in errs), f"errs={errs}")

        # 9. Cross-field Status x Availability & nonexistent B-NNN
        rc, errs, _ = run_on(valid_txt.replace("| `omitted` | `n/a`", "| `omitted` | `built`"))
        check_case("omitted-bad-avail", rc == 1 and any("invalid-availability" in e for e in errs), f"errs={errs}")

        rc, errs, _ = run_on(valid_txt.replace("`operator decision 2026-09-26`", "`B-999`"))
        check_case("omitted-unknown-backlog", rc == 1 and any("unknown-backlog-id" in e for e in errs), f"errs={errs}")

        rc, errs, _ = run_on(valid_txt.replace("`planned: D01 T13 §3`", "`planned: D99 T99 §9`"))
        check_case("unresolved-planned", rc == 1 and any("unresolved-planned" in e for e in errs), f"errs={errs}")

        # 10. Surface structure: duplicate Tab order, two tool defaults, missing Options bar Tool id
        dup_tab = valid_txt.replace(
            "| `default` | `dlg.new_document` | `New Document` | `Dimensions` | 1 | 1 | 1 | `New Document Width` | `NumberBox` | `AI-0957` | `dlg.new.width` | `Width` | `1920 px` | `Alt+W` | `Cancel, Create` | `same` | `built` | `driven` | `same` |  |",
            "| `default` | `dlg.new_document` | `New Document` | `Dimensions` | 1 | 1 | 1 | `New Document Width` | `NumberBox` | `AI-0957` | `dlg.new.width` | `Width` | `1920 px` | `Alt+W` | `Cancel, Create` | `same` | `built` | `driven` | `same` |  |\n"
            "| `default` | `dlg.new_document` | `New Document` | `Dimensions` | 2 | 2 | 1 | `New Document Height` | `NumberBox` | `null` | `dlg.new.height` | `Height` | `1080 px` | `Alt+H` | `Cancel, Create` | `same` | `built` | `driven` | `same` |  |",
        )
        rc, errs, _ = run_on(dup_tab)
        check_case("duplicate-tab-order", rc == 1 and any("duplicate-tab-order" in e for e in errs), f"errs={errs}")

        two_defs = valid_txt.replace("| `Ellipse tool` | `no` |", "| `Ellipse tool` | `yes` |")
        rc, errs, _ = run_on(two_defs)
        check_case("duplicate-tool-default", rc == 1 and any("duplicate-tool-default" in e for e in errs), f"errs={errs}")

        bad_opt_tool = valid_txt.replace("| `default` | `tool.select` | 1 | 1 | `X coordinate`", "| `default` | `tool.ghost` | 1 | 1 | `X coordinate`")
        rc, errs, _ = run_on(bad_opt_tool)
        check_case("unknown-tool-id", rc == 1 and any("unknown-tool-id" in e for e in errs), f"errs={errs}")

        # 11. Keyboard scopes: malformed shortcut, global collision, same-dialog collision, inherited common collision, ambiguous override, alt-profile bad target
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

        # Inherited common collision
        inh_map = valid_txt.replace("| `default` | 2 | 2 | `File > Save`", "| `common` | 2 | 2 | `File > Save`").replace(
            "| `default` | `Selection` | 1 | 1 | `Selection tool` | `yes` | `AI-0001` | `tool.select` | `Selection` | `V`",
            "| `develop` | `Selection` | 1 | 1 | `Selection tool` | `yes` | `AI-0001` | `tool.select` | `Selection` | `Ctrl+S`",
        )
        rc, errs, _ = run_on(inh_map)
        check_case("inherited-common-collision", rc == 1 and any("duplicate-shortcut" in e for e in errs), f"errs={errs}")

        # Ambiguous override when common has 2 appearances of same Our id in same Part vs location-specific override
        ambig_map = valid_txt.replace(
            "| `default` | 2 | 2 | `File > Save` | `AI-0961` | `file.save` | `Save` | `Ctrl+S` | `same` | `built` | `driven` | `same` |  |",
            "| `common` | 2 | 2 | `File > Save` | `AI-0961` | `file.save` | `Save` | `Ctrl+S` | `same` | `built` | `driven` | `same` |  |\n"
            "| `common` | 4 | 5 | `File > Save Copy` | `AI-0961` | `file.save` | `Save` | `null` | `same` | `built` | `driven` | `same` |  |\n"
            "| `develop` | 1 | 1 | `File > Save` | `AI-0961` | `file.save` | `Save` | `Ctrl+Alt+S` | `same` | `built` | `driven` | `same` |  |",
        )
        rc, errs, _ = run_on(ambig_map)
        check_case("ambiguous-override", rc == 1 and any("ambiguous-override" in e for e in errs), f"errs={errs}")

        resolved_ov = ambig_map.replace(
            "| `develop` | 1 | 1 | `File > Save` | `AI-0961` | `file.save` | `Save` | `Ctrl+Alt+S` | `same` | `built` | `driven` | `same` |  |",
            "| `develop` | 1 | 1 | `File > Save` | `AI-0961` | `file.save` | `Save` | `Ctrl+Alt+S` | `same` | `built` | `driven` | `same` | `overrides:File > Save` |",
        )
        rc, errs, _ = run_on(resolved_ov)
        check_case("location-specific-override-ok", not any("ambiguous-override" in e or "unknown-override-location" in e for e in errs), f"errs={errs}")

        # Alt-profile targeting absent command or absent dialog
        rc, errs, _ = run_on(valid_txt.replace("| `coreldraw` | `global` | 1 | 1 | `F6` | `AI-0099` | `tool.rectangle` | `Rectangle`", "| `coreldraw` | `global` | 1 | 1 | `F6` | `AI-0099` | `tool.missing` | `Missing`"))
        check_case("unknown-override-target", rc == 1 and any("unknown-override-target" in e for e in errs), f"errs={errs}")

        rc, errs, _ = run_on(valid_txt.replace("`dialog:dlg.prefs_general`", "`dialog:dlg.missing`"))
        check_case("unknown-dialog-scope", rc == 1 and any("unknown-dialog-scope" in e for e in errs), f"errs={errs}")

        # 12. Required-map deletion guard (both single required map and one of two required maps)
        todo13_one = BASE_TODO13.replace("| §3 | Stilus | [ ] |", "| §3 | Stilus | [x] |")
        rc, errs, _ = run_on(None, todo13_text=todo13_one)
        check_case("missing-only-required-map", rc == 1 and any("missing-required-map" in e and "stilus.md" in e for e in errs), f"errs={errs}")

        todo13_two = todo13_one.replace("| §4 | Gesso | [ ] |", "| §4 | Gesso | [x] |")
        rc, errs, _ = run_on(valid_txt, todo13_text=todo13_two)
        check_case("missing-one-of-two-required-maps", rc == 1 and any("missing-required-map" in e and "gesso.md" in e for e in errs), f"errs={errs}")

        # 13. Production CLI round-trip: clean -> delete 1 dialog + 1 tool -> restore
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
        check_case("cli-clean-roundtrip", p_clean.returncode == 0 and "inventory 13/13" in p_clean.stdout, p_clean.stdout + p_clean.stderr)

        dropped_two = "\n".join(
            l for l in valid_txt.splitlines()
            if "`AI-0957`" not in l and "`AI-0100`" not in l
        )
        (maps_dir / "stilus.md").write_text(dropped_two, encoding="utf-8")
        p_fail = subprocess.run(cli_base, capture_output=True, text=True, check=False)
        check_case(
            "cli-deleted-two-rows-fails",
            p_fail.returncode == 1 and "AI-0957" in p_fail.stdout and "AI-0100" in p_fail.stdout and "inventory 11/13" in p_fail.stdout,
            p_fail.stdout + p_fail.stderr,
        )

        (maps_dir / "stilus.md").write_text(valid_txt, encoding="utf-8")
        p_restored = subprocess.run(cli_base, capture_output=True, text=True, check=False)
        check_case("cli-restored-passes", p_restored.returncode == 0 and "inventory 13/13" in p_restored.stdout, p_restored.stdout + p_restored.stderr)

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
