---
schema_version: 1
id: isotone-layout-maps
domain: 01-core
status: draft
title: "TODO-13 -- Layout Maps: Menus, Tools, Panels, Dialogs, and Terminology Where an Adobe User Expects Them"
depends_on: []
frozen: false
track: C13
---

# TODO-13 -- Layout Maps: Menus, Tools, Panels, Dialogs, and Terminology Where an Adobe User Expects Them

> **Goal:** A Photoshop user finds every Gesso command, tool, panel, button, dialog, and term where their hands expect it, an Illustrator user does the same in Stilus, and a Lightroom Classic user does the same in Albumen: the same menus in the same order with the same shortcuts, the same tools in the same groups, the same options bar per tool, the same panels docked in the same places with their buttons in the same order, the same dialog control order, labels, and defaults, and Adobe's terminology except trademarks recorded in a shared glossary. Each app follows a recorded layout map in `docs/design/layout-maps/`, captured from a driven run of the reference program where it is installed and from its documentation where it is not; a checker holds each map to its parity inventory including dialogs and Preferences; shared C++23 GoogleTest helpers fail the build when an app's real menus, tools, options bars, panels, or dialogs drift from its map; and every section that builds one of those surfaces cites its map. Our product names, icons, and artwork stay our own (operator requests 2026-10-22 and 2026-10-23).

> [!IMPORTANT]
> **Current state (verified 2026-12-01):** Principle 2 of `docs/design/README.md` is "Reference-familiar", pointing each app to its layout map in `docs/design/layout-maps/` (`README.md` defines the seven-part format, separated Status/Availability, Ref/Display order placement rule, contexts, shortcut profiles, mixed-source overrides, and baseline reconciliation; `glossary.md` records the three-inventory trademark scan and dispositions). The component specs (`Menu`, `ToolRail`, `OptionsBar`, `Dialog`) and `docs/design/shell-layout.md` link `docs/design/layout-maps/`, and `standards/design-contract.md` carries the binding layout-maps clause. Per-app maps (`stilus.md`, `gesso.md`, `albumen.md`) and `scripts/layout-map.py` are still to be built in `§2` to `§5`. The parity inventories place each competitor feature with a coarse `Where` column: Photoshop 27.10 has 563 `command` rows, Illustrator 30.8 has 347, Lightroom Classic 15.5.1 has 715, and CorelDRAW 2026 has 781. Measured on this development machine on 2026-12-01: Adobe Illustrator 2026 (`30.8.2`, `C:\Program Files\Adobe\Adobe Illustrator 2026\Support Files\Contents\Windows\Illustrator.exe`, plus Illustrator 2027 `31.0.0`) and Adobe Photoshop 2027 (`28.0`, `C:\Program Files\Adobe\Adobe Photoshop 2027\Photoshop.exe`, replacing Photoshop 2026 `27.11`) are installed for driven captures; Lightroom Classic and CorelDRAW are not installed. The apps' main windows are made complete by `D02 T03 §5` (Stilus), `D03 T06 §2` (Gesso), and `D04 T01 §2` (Albumen), and their menus, toolbars, and workspaces become user-editable in `D02 T16 §1`, `D03 T20 §1`, and `D04 T14 §2`.
<!-- claim: count "Reference-familiar" docs/design/README.md = 1 -->
<!-- claim: count "layout-maps" docs/design/components/Menu/README.md = 4 -->
<!-- claim: exists docs/design/layout-maps/README.md -->
<!-- claim: exists docs/design/layout-maps/glossary.md -->
<!-- claim: count "\| command \|" docs/parity/sources/photoshop-27.10.md = 563 -->
<!-- claim: count "\| command \|" docs/parity/sources/illustrator-30.8.md = 347 -->
<!-- claim: count "\| command \|" docs/parity/sources/lightroom-classic-15.5.1.md = 715 -->
<!-- claim: count "\| command \|" docs/parity/sources/coreldraw-2026.md = 781 -->

## Inputs

- [The design system's principles](../../docs/design/README.md) -- principle 2 ("Photoshop-familiar"), which §1 extends to each app's own reference program
- [The Menu](../../docs/design/components/Menu/README.md), [ToolRail](../../docs/design/components/ToolRail/README.md), [OptionsBar](../../docs/design/components/OptionsBar/README.md), and [Dialog](../../docs/design/components/Dialog/README.md) specs and [the shell layout](../../docs/design/shell-layout.md) -- how those surfaces look; the maps say what they hold and where
- [The design contract](../../standards/design-contract.md) -- the binding rule §1 adds a clause to
- [The parity inventories](../../docs/parity/sources/) -- every competitor feature with its `Where`, which §2 cross-checks each map against
- [`docs/dev/decisions.md`](../../docs/dev/decisions.md), "2026-10-23: The unattended campaign" -- defaults for dialogs, terminology, trademark glossary, and Isotone feature placement
- -> XREF: D02 T03 §6 -- Stilus's main window brought in line with its map, using §3's map and §6's test helpers
- -> XREF: D03 T06 §4 -- Gesso's main window brought in line with its map, using §4's map and §6's test helpers
- -> XREF: D04 T01 §12 -- Albumen's main window brought in line with its map, using §5's map and §6's test helpers
- -> XREF: D02 T16 §1 -- Stilus's workspaces, whose default workspace and Reset are §3's map
- -> XREF: D03 T20 §1 -- Gesso's workspaces, whose default workspace and Reset are §4's map
- -> XREF: D04 T14 §2 -- Albumen's toolbars, menus, and saved workspaces, whose defaults and Reset are §5's map

## Outcome

- `docs/design/layout-maps/` holds the format (`README.md`), the shared trademark and terminology glossary (`glossary.md`), and one map per app (`stilus.md`, `gesso.md`, `albumen.md`), each naming its reference program and version, and recording every menu item, tool, options-bar control, panel, panel button, panel menu item, dialog (layout, control order, labels, defaults), terminology entry, and shortcut in the reference program's order and position, with what each is in our app (`same`, `renamed`, `planned`, `own`, or `omitted`).
- `python scripts/layout-map.py` passes in `scripts/check-all.ps1` and CI: every map is well formed, adheres to the glossary and placement rule, and covers every competitor feature its parity inventory places in a menu, toolbar, options bar, panel, dialog, or Preferences.
- Shared C++23 GoogleTest helpers in `native/tests/ui/` (`LayoutSnapshot` and `LayoutMapConformance`) compare each app's real `isotone::ui` menus, tool rail, options bars, default panel layout, and dialogs against its map and fail on any missing, extra, misplaced, mislabelled, wrong-default, or wrongly bound item.
- Every TODO section that builds a menu, tool rail, options bar, panel, or dialog cites its app's map on its Design line once the map exists, and `python scripts/todo-graph.py validate` refuses one that does not.

**Adjacency:** list=not-applicable (no records to browse); document=not-applicable (no printed output); settings=not-applicable (the user's own layout changes are the apps' workspace sections, D02 T16 §1, D03 T20 §1, and D04 T14 §2, which treat the map as the default); reporting=applicable @ D01 T13 §2; notifications=not-applicable (no events); permissions=not-applicable (nothing here writes a user file); audit=not-applicable (no history of its own; the maps change through reviewed commits); exchange=not-applicable (the competitor captures are design inputs, not a user import or export); reverse=not-applicable (no user edits)

**Adjacency rationale:** The maps are design data, like the component specs: they say what a surface holds and where, and the apps' workspace sections own what a user changes afterwards, so settings stays with them and each treats the map as the default its Reset returns to. The checker's coverage report (§2) and the test helpers' difference lists (§6) are the only reports, both for developers.

## Implementation Order

| Order | Section | Deliverable                                            | Depends On                 | Status |
| :---: | :-----: | ------------------------------------------------------ | -------------------------- | :----: |
|   1   |   §1    | The layout-map format, glossary, and binding rule      | D00 T07 §4                 |  [x]   |
|   2   |   §2    | The layout-map checker                                 | §1                         |  [ ]   |
|   3   |   §7    | Every layout and dialog section cites its map          | §1                         |  [ ]   |
|   4   |   §3    | The Stilus map from a driven Illustrator run           | §2                         |  [ ]   |
|   5   |   §6    | The shared C++23 layout conformance test helpers       | §2, D01 T01 §1             |  [ ]   |
|   6   |   §4    | The Gesso map from a driven Photoshop run              | §3                         |  [ ]   |
|   7   |   §5    | The Albumen map from Lightroom Classic's documentation | §2                         |  [ ]   |

---

## 1. The Layout-Map Format, Glossary, and Binding Rule

> **Started:** 2026-12-01T09:07:30Z

Design first: before any app's menus, tools, panels, or dialogs are built, `docs/design/` defines the layout-map format, the shared terminology glossary, the Isotone-feature placement rule, and the binding design-contract clause. This is non-feature design infrastructure (no competitor-facing product feature of its own), so it carries no `**Exceed:**` paragraph.

**Fidelity:** no surface of its own (design-system specification and contract rule).
**Needs:** Windows host (build/test)

**Added 2026-12-01** (plan review, `docs/reviews/01-core/D01-T13-s1.md`): (1) resolved conflicting layout prose in `docs/design/shell-layout.md` (Stilus menu bar) and `docs/design/components/OptionsBar/README.md` so each app's layout map is authoritative; (2) separated naming/placement `Status` (`same`, `renamed`, `own`, `omitted`) from `Availability` (`built`, `planned: D<NN> T<NN> §<N>`, `n/a`) with a worked `renamed`+`planned` row and field-applicability table; (3) separated `Ref order` from `Order` (display order) with a worked `own` insertion sequence and rules for non-separator parts (Terminology, Shortcuts); (4) defined `our_id` vs per-surface appearances, `Context` vs `Shortcut profile`, inheritance, and canonical `Ctrl+Shift+Alt+<Key>` modifier order across `Menu/README.md`, `layout-maps/README.md`, and `§2`; (5) added per-row `Source` override and cross-version `Baseline note` reconciliation rules; (6) fixed relative-link resolution for nested component READMEs in `scripts/build-design-site.py`, recorded the full three-inventory term scan in `glossary.md`, and verified all links in source and generated `docs/design/index.html`; (7) updated Current state prose and claims in this commit; (8) scoped the `standards/design-contract.md` binding clause per active app map and shared `isotone::ui` control boundary.

- [x] Write `docs/design/layout-maps/README.md`: one map file per app (`stilus.md`, `gesso.md`, `albumen.md`), each opening with its reference program, exact version, parity baseline version, and how each part was captured (driven with capture file, or from documentation with a URL per part). Define all seven parts, every row carrying the reference program's place, inventory id when one exists, our id, our label, our shortcut, and Status: **Menus** (one table per top-level menu, in menu-bar order: item path, order, separators, shortcut); **Tools** (tool rail top to bottom: group, tools with default first, shortcut, Shift cycle); **Options bar** (per tool, controls left to right); **Panels** (default workspace: dock side, column, tab group, order, collapsed state, panel buttons in order, panel menu items); **Dialogs** (each dialog and Preferences page: dialog id, layout grouping, controls in tab/visual order, labels, defaults, button order); **Terminology** (reference term, Isotone term, glossary ref when renamed); and **Shortcuts** (shortcuts not on a menu item). Done when: `docs/design/layout-maps/README.md` defines all seven parts and their columns with one example row each. Done 2026-12-01: authored `docs/design/layout-maps/README.md` with all seven parts, example rows, mixed-source `Source` override, cross-version `Baseline note` reconciliation, and cost-of-changing defaults.
- [x] Define the Status vocabulary and the recorded placement rule in `docs/design/layout-maps/README.md`: `same` (exact reference label, place, and shortcut), `renamed` (our feature in the same place under our own label, citing an entry in `glossary.md` for an Adobe trademark or product name), `planned` (not built yet: disabled in place with tooltip `Planned: D<NN> T<NN> §<N>`; planned panels listed disabled in Window menu), `own` (an Isotone-only feature, placed beside its nearest Adobe analog behind a separator in the group it fits best, never displacing a reference position, with the nearest analog named), and `omitted` (reference feature we will not offer, citing the operator decision or backlog entry). Done when: each status and the placement rule are specified for every part. Done 2026-12-01: separated `Status` (`same`, `renamed`, `own`, `omitted`) from `Availability` (`built`, `planned: D<NN> T<NN> §<N>`, `n/a`) with a worked `renamed`+`planned` row, field-applicability table, separated `Ref order` vs `Order` placement sequence, and non-separator part rules.
- [x] Write `docs/design/layout-maps/glossary.md`: the shared terminology glossary recording Adobe's own terms used verbatim (such as Layers, Blending Mode, Curves, Artboard, Pathfinder, Mask, Develop) and the recorded near-equivalent for every Adobe trademark or product name (such as Camera Raw, Content-Aware Fill, Neural Filters, Generative Fill, Smart Object, Live Trace, Creative Cloud Libraries), naming the trademark reason for each replacement. Done when: `docs/design/layout-maps/glossary.md` covers every known Adobe product/trademark term across Stilus, Gesso, and Albumen. Done 2026-12-01: authored `docs/design/layout-maps/glossary.md` backed by a 2026-12-01 scan across all three pinned inventories (`photoshop-27.10.md`, `illustrator-30.8.md`, `lightroom-classic-15.5.1.md`), recording 24 renamed trademark rows, kept-verbatim industry terms, and omitted cloud/ecosystem services.
- [x] Define contexts in `docs/design/layout-maps/README.md` for apps whose reference program changes layout by mode (Lightroom Classic's Library, Develop, Map, Book, Slideshow, Print, and Web modules), with common parts listed once. Done when: the README shows a two-context example. Done 2026-12-01: defined `Context` vs `Shortcut profile`, `common` inheritance, `our_id` vs appearance scope, canonical `Ctrl+Shift+Alt+<Key>` order, and a worked multi-context/multi-profile table including a conflict row.
- [x] Extend principle 2 of `docs/design/README.md` from "Photoshop-familiar" to each app's own reference program (Gesso to Photoshop, Stilus to Illustrator, Albumen to Lightroom Classic) covering menus, tools, options bars, panels, dialogs, and terminology; add one line each to `docs/design/components/Menu/README.md`, `ToolRail/README.md`, `OptionsBar/README.md`, `Dialog/README.md`, and `docs/design/shell-layout.md` linking `docs/design/layout-maps/`. Done when: each file links `docs/design/layout-maps/`. Done 2026-12-01: updated all six files, reconciled Stilus's menu bar in `shell-layout.md`, `OptionsBar/README.md` control order, and `Menu/README.md` modifier order (`Ctrl+Shift+Alt+<Key>`).
- [x] Add the binding clause to `standards/design-contract.md`: every surface that builds or changes a menu, tool rail, options bar, panel, or dialog implements its app's map (items, order, places, labels, defaults, shortcuts, statuses) and `glossary.md` terminology exactly, proved by the app's C++23 layout map conformance tests, and any difference needs a `**Design deviation:**` line. Done when: `standards/design-contract.md` names the maps, glossary, placement rule, dialogs, and conformance tests. Done 2026-12-01: added the scoped binding clause to `standards/design-contract.md` section 2 covering active app maps, glossary, placement rule, shared `isotone::ui` control boundary, conformance tests, and deviations.
- [x] Regenerate the design page (`python scripts/build-design-site.py`) as `docs/design/EDITING.md` describes. Done when: `python scripts/build-design-site.py --check` exits 0 and `.github/workflows/pages.yml` passes on the commit. Done 2026-12-01: fixed relative link normalization in `scripts/build-design-site.py`, regenerated `docs/design/index.html`, verified `build-design-site.py --check` exits 0, verified all resolved `layout-maps` links in source and generated HTML, and confirmed `.github/workflows/pages.yml` (`design-pages`) run `46617020547` completed `success` on `480c4d9ba6df11d5965efcf78ed6e8dad46b15cf`.
- [x] Commit: `"design: layout maps, terminology glossary, and binding rule"` This commit.

**Test checkpoint:** Static analysis and driven run with evidence: `docs/design/layout-maps/README.md` (all seven parts, four statuses plus Availability, placement rule, contexts and shortcut profiles) and `docs/design/layout-maps/glossary.md` exist; `git grep -n "layout-maps" docs/design/README.md docs/design/components/Menu/README.md docs/design/components/ToolRail/README.md docs/design/components/OptionsBar/README.md docs/design/components/Dialog/README.md docs/design/shell-layout.md standards/design-contract.md` prints a line in each; `python scripts/build-design-site.py --check` exits 0 and the `pages.yml` CI run is green (quoted). Cheaper substitute that fails: a paragraph saying "follow Photoshop", which no checker or test can hold an app to.

> **Verified:** 2026-12-01 | §1 | a6c054493ce123ea0c67d9fd19b689bb9ade6480
> **Review:** `docs/reviews/d01-t13-s1.json`

## 2. The Layout-Map Checker

> **Started:** 2026-12-01T10:27:00Z

A map nobody checks drifts. `scripts/layout-map.py` (stdlib Python 3, like `scripts/todo-parity.py`) holds each map to its format, glossary, placement rule, and parity inventory, including dialogs and Preferences so no dialog or preference page can silently disappear. This is non-feature tooling infrastructure, so it carries no `**Exceed:**` paragraph.

**Fidelity:** no surface of its own (static validator script).
**Needs:** Windows host (build/test)

- [ ] Add `scripts/layout-map.py`: read every map under `docs/design/layout-maps/` and `glossary.md`, reporting `file:line: rule: message` for a malformed table, missing required part (all seven parts), unknown Status or Availability, duplicate position within a menu, tool group, options bar, dock group, or dialog, malformed shortcut (not `Ctrl`, `Shift`, `Alt` then key), duplicate global shortcut across Parts 1, 2, 4, and Part 7 (`Scope = global`) within one effective `(Context, Profile)` (allowing tools in the same tool `Group` to share a Shift-cycle letter while rejecting cross-group or non-tool collisions) and duplicate dialog-local control mnemonic/accelerator across Part 5 `Dialogs` and Part 7 (`Scope = dialog:<Dialog id>`) within `(Context, Profile, Dialog id)`, `planned` Availability whose owning section does not resolve (`scripts/todo-graph.py resolve`), `renamed` row not referencing an entry in `glossary.md` in `Notes`, `own` row missing its nearest Adobe analog, `omitted` row missing its operator decision or `B-NNN` backlog reference, and duplicate appearance key `(Context, Profile, Part, Location, Our id)` (or conflicting `Our id` reuse across distinct features). Done when: every rule has a failing and a passing fixture in `python scripts/layout-map.py --self-test`.
- [ ] Cross-check each map against its reference program's inventory (`docs/parity/sources/<program>.md`) with zero dialog or Preferences exclusions: every `command`, `tool`, `dialog`, or `Preferences` row whose `Where` places it in a menu, toolbar, options bar, panel, panel menu, dialog, or Preferences appears in the map by its inventory id (in the matching part, including the Dialogs part for dialog and Preferences rows), and any inventory id named in the map that the inventory lacks is reported too. Done when: deleting one mapped dialog row or one mapped toolbar row from a fixture map fails coverage naming that inventory id.
- [ ] Print a per-map summary (rows by part and status, and inventory features placed of the total covered including dialogs and Preferences) and exit 1 on any finding. Done when: a clean run prints one summary line per map and exits 0.
- [ ] Wire `python scripts/layout-map.py` and `--self-test` into `scripts/check-all.ps1` (after design-lint, listed in its header comment), into `.github/workflows/plan.yml`, and into `AGENTS.md` (Validation block and `scripts/` table). Done when: `pwsh scripts/check-all.ps1 -SkipNative` lists both as PASS and `.github/workflows/plan.yml` names the script.
- [ ] Commit: `"design: check every layout map against its reference inventory including dialogs"`

**Test checkpoint:** Unit test and static analysis: `python scripts/layout-map.py --self-test` prints `0 failed` with cases for every rule including dialog and Preferences coverage; with `README.md` and `glossary.md` alone (no maps yet) `python scripts/layout-map.py` exits 0 and says so; a scratch map missing one inventory dialog row and one toolbar row fails naming both ids (quoted, then deleted); `pwsh scripts/check-all.ps1 -SkipNative` lists both gates as PASS. Cheaper substitute that fails: excluding dialogs and Preferences from inventory coverage, which passes a map that silently drops dialogs.

## 3. The Stilus Map from a Driven Illustrator Run

Stilus's reference is Illustrator: the menus, tools, options bar, panels, dialogs, and terminology a vector designer's hands know. Captured from the installed Illustrator 2026 (`30.8.2`) in its Essentials workspace, plus CorelDRAW 2026 shortcuts as an alternative shortcut set. This is non-feature design data capture, so it carries no `**Exceed:**` paragraph.

**Fidelity:** no surface of its own (reference capture and layout map data).
**Needs:** Windows host (build/test)
**Requires:** display-session -- capturing Illustrator's menus, tools, panels, and dialogs drives its user interface on an interactive desktop

- [ ] Write `scripts/capture-ui-tree.ps1`: launch an application by path, wait for its main window, record `VersionInfo.ProductVersion`, and through UI Automation walk its menu bar (each top-level menu and submenu recursively), toolbars, docked panes (names, bounding rectangles, tab groups, buttons in order), and opened dialogs (control order, labels, defaults), writing `docs/design/layout-maps/sources/<program>-<version>.json` and closing without saving; any helper screenshots stay under `build/` and are never committed. Done when: a run against Notepad or Paint writes its menus, toolbar, panes, and one dialog cleanly.
- [ ] Capture Illustrator 2026 (`30.8.2`, `C:\Program Files\Adobe\Adobe Illustrator 2026\Support Files\Contents\Windows\Illustrator.exe`) with a new document open and Essentials workspace reset into `docs/design/layout-maps/sources/illustrator-30.8.2.json`; where UI Automation cannot read a custom-drawn control or dialog, record it from Adobe's Illustrator documentation with a URL marked "from documentation, not driven". Done when: every top-level menu (File, Edit, Object, Type, Select, Effect, View, Window, Help), toolbar groups, Control/Properties options controls, default panels with buttons, and core dialogs (New Document, Export, Save, Preferences, Transform, Align, Pathfinder) are recorded.
- [ ] Write `docs/design/layout-maps/stilus.md` from the capture across all seven parts (Menus, Tools, Options bar, Panels, Dialogs, Terminology, Shortcuts), mapping each row to its Stilus owner (`docs/parity/stilus-parity.md`), recording trademark renames in `glossary.md`, and placing Stilus-only (`own`) features beside their nearest Illustrator analog. Done when: `python scripts/layout-map.py` reports all placed Illustrator inventory features (including dialogs and Preferences) covered.
- [ ] Add the CorelDRAW 2026 shortcut set as a second Shortcuts table in `docs/design/layout-maps/stilus.md` (URL per group, marked "from documentation, not driven") for `D02 T16 §3`. Done when: the table covers every shortcut in the CorelDRAW inventory's shortcut rows.
- [ ] Add `docs/design/layout-maps/stilus.md` to the `**Design:**` line of every open Stilus section that builds a menu, tool rail, options bar, panel, or dialog (per §7's rule), each with a dated correction. Done when: `python scripts/todo-graph.py validate` passes with zero `design-layout-map-missing` findings for Stilus.
- [ ] Commit: `"design: the Stilus layout map, captured from Illustrator 30.8.2"`

**Test checkpoint:** Driven run with evidence: `docs/design/layout-maps/sources/illustrator-30.8.2.json` exists from `scripts/capture-ui-tree.ps1` (run output quoted with Illustrator's `30.8.2` version); `python scripts/layout-map.py` exits 0 with Stilus's summary line showing 100 percent of placed Illustrator inventory features (including dialogs and Preferences) covered; deleting one dialog row or toolbar row from a scratch copy of `stilus.md` fails the checker naming its inventory id. Cheaper substitute that fails: a map typed from memory of Illustrator, which the capture file would contradict.

## 4. The Gesso Map from a Driven Photoshop Run

Gesso's reference is Photoshop. Measured on 2026-12-01, this machine has Adobe Photoshop 2027 (`28.0`) installed (`C:\Program Files\Adobe\Adobe Photoshop 2027\Photoshop.exe`), while the parity inventory pins Photoshop `27.10` (`docs/parity/sources/photoshop-27.10.md`); the driven capture records `28.0` as reported by the launched application and documents every difference against the `27.10` parity baseline. This is non-feature design data capture, so it carries no `**Exceed:**` paragraph.

**Fidelity:** no surface of its own (reference capture and layout map data).
**Needs:** Windows host (build/test)
**Requires:** display-session -- capturing Photoshop's menus, tools, panels, and dialogs drives its user interface on an interactive desktop

- [ ] Capture Photoshop 2027 (`28.0`, `C:\Program Files\Adobe\Adobe Photoshop 2027\Photoshop.exe`) with a layered document open and Essentials workspace reset using §3's `scripts/capture-ui-tree.ps1` into `docs/design/layout-maps/sources/photoshop-28.0.json`, recording the exact version reported by the driven executable; where UI Automation cannot read a custom-drawn part, record it from Adobe's Photoshop documentation with a URL marked "from documentation, not driven". Done when: every top-level menu, toolbar group and default tool, tool options bar, default panel with footer buttons and panel menus, and core dialogs (New Document, Image Size, Canvas Size, Export As, Save, Preferences, Levels, Curves, Hue/Saturation) are recorded.
- [ ] Write `docs/design/layout-maps/gesso.md` across all seven parts (Menus, Tools, Options bar, Panels, Dialogs, Terminology, Shortcuts), mapping each row to its Gesso owner (`docs/parity/gesso-parity.md`), citing `glossary.md` for Adobe trademark renames, and listing every difference between the `27.10` parity baseline and the driven `28.0` capture. Done when: `python scripts/layout-map.py` reports all placed Photoshop `27.10` inventory features (including dialogs and Preferences) covered.
- [ ] Add `docs/design/layout-maps/gesso.md` to the `**Design:**` line of every open Gesso section that builds a menu, tool rail, options bar, panel, or dialog, each with a dated correction. Done when: `python scripts/todo-graph.py validate` passes with zero `design-layout-map-missing` findings for Gesso.
- [ ] Commit: `"design: the Gesso layout map, captured from Photoshop 28.0"`

**Test checkpoint:** Driven run with evidence: `docs/design/layout-maps/sources/photoshop-28.0.json` exists from `scripts/capture-ui-tree.ps1` (run output quoted with Photoshop's reported `28.0` version); `python scripts/layout-map.py` exits 0 with Gesso's summary line showing 100 percent of placed Photoshop `27.10` inventory features (including dialogs and Preferences) covered and the `27.10` to `28.0` differences listed. Cheaper substitute that fails: copying Photoshop's layout from an outdated web page or citing an uninstalled executable path.

## 5. The Albumen Map from Lightroom Classic's Documentation

Albumen's reference is Lightroom Classic `15.5.1`, whose menus, tool strip, panels, and dialogs change by module (Library, Develop, Map, Book, Slideshow, Print, Web). Lightroom Classic is not installed on this machine, so this map comes from Adobe's documentation, every part marked as such, until a driven capture replaces it. This is non-feature design data capture, so it carries no `**Exceed:**` paragraph.

**Fidelity:** no surface of its own (reference layout map data).
**Needs:** Windows host (build/test)

- [ ] Record Lightroom Classic `15.5.1`'s layout per module from Adobe's documentation (a URL per part) using §1's contexts across all seven parts (common and per-module menus, tool strip, left and right panel stacks with controls in order, filmstrip and toolbar, dialogs and Preferences, terminology, shortcuts). Done when: every module's layout is recorded and marked "from documentation, not driven".
- [ ] Write `docs/design/layout-maps/albumen.md`, mapping each row to its Albumen owner (`docs/parity/albumen-parity.md`) and citing `glossary.md` for trademark renames. Done when: `python scripts/layout-map.py` reports all placed Lightroom Classic inventory features (including dialogs and Preferences) covered.
- [ ] File through `add-todo` the driven capture that will replace the documentation once Lightroom Classic is installed on a machine the runner can use (as an operator row in `todo/99-manual/` if the install needs the operator's Adobe account). Done when: the row exists and `albumen.md`'s header names it.
- [ ] Add `docs/design/layout-maps/albumen.md` to the `**Design:**` line of every open Albumen section that builds a menu, tool strip, panel, or dialog, each with a dated correction. Done when: `python scripts/todo-graph.py validate` passes with zero `design-layout-map-missing` findings for Albumen.
- [ ] Commit: `"design: the Albumen layout map from Lightroom Classic 15.5.1"`

**Test checkpoint:** Static analysis and driven run with evidence: `docs/design/layout-maps/albumen.md` exists with a context per Lightroom Classic module, all seven parts, and a URL per part; `python scripts/layout-map.py` exits 0 with Albumen's summary line showing 100 percent of placed Lightroom Classic inventory features (including dialogs and Preferences) covered. Cheaper substitute that fails: one flat layout for all modules, which misplaces every module-specific menu, tool, panel, and dialog.

## 6. The Shared C++23 Layout Conformance Test Helpers

All apps need the same conformance checks, so they are written once in `native/tests/ui/` as a C++23 static test-support library (`isotone_ui_test_support`) over `isotone::ui` and GoogleTest, and each app's tests supply its map and a snapshot of its real window and dialogs. This is non-feature test infrastructure, so it carries no `**Exceed:**` paragraph.

**Fidelity:** no surface of its own (C++23 test support library).
**Needs:** Windows host (build/test)

- [ ] Add `isotone::ui::test::LayoutSnapshot` in `native/tests/ui/include/isotone/ui/test/layout_snapshot.h` (`native/tests/ui/src/layout_snapshot.cpp`): models the menu tree (items, order, separators, enabled state, tooltip, shortcut text), tool rail (groups in order, tools with default first, shortcut, enabled state), per-tool options-bar controls in order, default dock layout (pane id, dock side, tab group, order, collapsed state, buttons in order, panel menu items), and dialogs (dialog id, control groups, control order, labels, default values, button order); add snapshot builders that walk an `isotone::ui` window and dialog element tree off-screen without showing a window. Done when: `LayoutSnapshot.ReadsMenusToolsOptionsPanelsAndDialogs` passes on a fixture `isotone::ui` window and dialog.
- [ ] Add `isotone::ui::test::LayoutMapConformance` in `native/tests/ui/include/isotone/ui/test/layout_map_conformance.h` (`native/tests/ui/src/layout_map_conformance.cpp`): parse a layout map Markdown file (with optional context name) and compare it against a `LayoutSnapshot` across all parts including dialogs, returning every difference: missing, extra, wrong order/position, wrong label, wrong shortcut, wrong dialog control order/label/default, `planned` row that is enabled or lacks `Planned: D<NN> T<NN> §<N>`, `own` row out of placement rule, and `omitted` row present. Done when: `LayoutMapConformance.DetectsEveryDifferenceKind` and `LayoutMapConformance.DetectsDialogOrderLabelAndDefaultDrift` pass, and mutating a dialog control's order, label, or default fails conformance.
- [ ] Format all differences as one readable report (`part | path | expected | actual`) so a failing app test names every drift in one run. Done when: `LayoutMapConformance.FormatsAllDifferencesInOneReport` passes with three differences across menus, panels, and dialogs.
- [ ] Commit: `"ui: shared C++23 layout conformance test helpers for menus, tools, panels, and dialogs"`

**Test checkpoint:** Unit test: `ctest --preset x64-release -R "LayoutSnapshot|LayoutMapConformance"` (and `x64-asan`, `arm64-release`, `arm64-asan`) exits 0 with `LayoutSnapshot.ReadsMenusToolsOptionsPanelsAndDialogs`, `LayoutMapConformance.DetectsEveryDifferenceKind`, `LayoutMapConformance.DetectsDialogOrderLabelAndDefaultDrift`, and `LayoutMapConformance.FormatsAllDifferencesInOneReport` passing; removing the order or dialog-default comparison fails the corresponding test case (quoted, then restored). Cheaper substitute that fails: comparing only label sets or skipping dialogs, which passes a window or dialog with misplaced controls or wrong defaults.

## 7. Every Layout and Dialog Section Cites Its Map

The maps only steer the apps if the sections that build menus, tools, options bars, panels, and dialogs read them. This section makes the citation part of the Design line grammar `scripts/todo-graph.py` enforces, with zero dialog exemption, and orders every such section after the map it needs. This is non-feature TODO-graph tooling, so it carries no `**Exceed:**` paragraph.

**Fidelity:** no surface of its own (validator rule and self-tests).
**Needs:** Windows host (build/test)

- [ ] Add `design-layout-map-missing` (FATAL) to `scripts/todo-graph.py validate`: any section whose `**Fidelity:**` line names a menu bar, named menu, "every menu", tool rail or toolbar, options bar, panel, or dialog of Stilus, Gesso, or Albumen (no exemption for dialogs) must depend, directly or transitively, on the `D01 T13` section that writes `docs/design/layout-maps/<app>.md`, and once that map exists must cite it on its `**Design:**` line. Done when: `python scripts/todo-graph.py self-test` has failing and passing cases for menus, tools, panels, and dialogs (omitting a dialog section's map citation fails with `design-layout-map-missing`).
- [ ] Run the rule over the tree and fix every section it names (adding `D01 T13` dependencies where missing and citing existing maps with dated corrections). Done when: `python scripts/todo-graph.py validate` reports zero `design-layout-map-missing` findings and the commit body lists every section changed.
- [ ] Document the rule in `todo/README.md` (Surface fidelity and FATAL table) and `standards/design-contract.md` beside §1's clause. Done when: both name `design-layout-map-missing` covering menus, tools, options bars, panels, and dialogs.
- [ ] Commit: `"todo: every menu, tool, panel, and dialog section cites its app's layout map"`

**Test checkpoint:** Unit test and static analysis: `python scripts/todo-graph.py self-test` reports `0 failed` with the new menu, tool, panel, and dialog cases; `python scripts/todo-graph.py validate` exits 0; removing the map from one menu section and one dialog section fails `validate` with `design-layout-map-missing` naming each (quoted, then restored). Cheaper substitute that fails: exempting dialogs or leaving map citation as an unchecked README note.

## Verification

- [ ] `pwsh scripts/check-all.ps1` exits 0, with `layout-map self-test` and `layout-map` listed as PASS
- [ ] `python scripts/layout-map.py` prints one summary line per map with 100 percent of placed competitor inventory features (including dialogs and Preferences) covered
- [ ] `ctest --preset x64-release -R "LayoutSnapshot|LayoutMapConformance"` (and `x64-asan`, `arm64-release`, `arm64-asan`) exits 0
- [ ] `python scripts/todo-graph.py validate` clean, with zero `design-layout-map-missing` findings
