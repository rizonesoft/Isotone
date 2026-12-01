---
schema_version: 1
id: stilus-editing
domain: 02-stilus
status: draft
title: "TODO-03 -- Editing Correctness: Undo, Clipboard, Modular Controllers, and Layout Conformance"
depends_on: []
track: N3
---

# TODO-03 -- Editing Correctness: Undo, Clipboard, Modular Controllers, and Layout Conformance

> **Goal:** Every edit a Stilus user makes is one exact undo step, the Edit menu and clipboard exchange clean SVG with other apps, Stilus's native C++23 window state is split into modular headless-testable controllers under 400 lines each, no menu item is a dead stub, and every menu, tool, options bar, panel, and dialog conforms to `docs/design/layout-maps/stilus.md`.

> [!IMPORTANT]
> **Current state (verified 2026-12-01):** `native/stilus/` does not exist yet (`D02 T02 §1` creates the native skeleton). In the retired C# prototype (`csharp-final`), `MainWindowViewModel.cs` had grown to 1,050 lines with stub commands and missing resize/rotate undo; the native C++23 implementation builds modular controllers, complete undo, dual-format SVG clipboard, and layout-map conformance cleanly from the start.
<!-- claim: absent native/stilus/CMakeLists.txt -->
<!-- claim: absent native/stilus/app/controllers/main_window_controller.h -->

## Inputs

- [`standards/shared.md`](../../standards/shared.md) -- every edit is an undo step; controllers over 400 lines split; commands go through `CommandRegistry`
- [`standards/stilus.md`](../../standards/stilus.md) -- a drag records one command on pointer-up with start and end state
- `docs/captures/stilus/main-window/` -- the before record of the imported window; live surfaces answer to `docs/design/` and `docs/captures/golden/stilus/main-window/`
- -> XREF: D02 T02 §4 -- the arrange and align commands §5's sweep accounts for
- -> XREF: D01 T02 §4 -- the suite history that consolidates this file's commands into `isotone::core::UndoHistory`
- -> XREF: D02 T04 §1 -- the dirty prompt and `isotone::core::Save` path that §5's Close command uses
- -> XREF: D02 T07 §13 -- paste variants and quick duplicates on §3's clipboard, and the property bar (`D02 T07 §8`) that writes through §4's property commands
- -> XREF: D02 T08 §13 -- the transform tools that record drags as undo steps the way §1 does
- -> XREF: D02 T14 §19 -- more clipboard flavors and OLE objects on §3's `ClipboardService`
- -> XREF: D01 T13 §3 -- the Stilus layout map (from Illustrator 30.8.2) that §6 makes the main window's menus, tools, options bars, panels, and dialogs follow, with `D01 T13 §6`'s C++23 conformance tests

## Outcome

- Resizing or rotating with `SelectTool` records one `ResizeCommand` or `RotateCommand` (or `CompositeCommand` for multi-selection) on pointer-up, and Ctrl+Z restores exact pre-drag geometry; drawing a rectangle and undoing it appears in both the F12 debug console and the day's log file.
- `MainWindowController` is under 400 lines composing headless-testable `DocumentController`, `ToolsController`, `ViewStateController`, and command groups.
- Cut, Copy, Paste, Duplicate, Delete, and Select All work through `ClipboardService` (`Stilus.Elements` + `image/svg+xml`) with undo.
- Every property edit in the options bar and properties panel is one undo step, with consecutive scrubbed edits merged within 1 second.
- `MenuAudit` proves every menu item is either wired or disabled with `Planned: D<NN> T<NN> §<N>`.
- `StilusLayoutMapTests` proves Stilus's menus, tool rail, options bars, default panels, and dialogs match `docs/design/layout-maps/stilus.md`.

**Adjacency:** list=not-applicable (lists are the layers panel's, D02 T02 §6); document=not-applicable (no printed output); settings=not-applicable (no new settings); reporting=not-applicable (no summaries); notifications=not-applicable (no long operations); permissions=not-applicable (clipboard busy refusal is owned by §3); audit=applicable @ D02 T03 §1; exchange=applicable @ D02 T03 §3; reverse=applicable @ D02 T03 §1

**Adjacency rationale:** This file owns Stilus's reverse adjacency (every edit is undoable, §1 and §4), structured audit logging of edit commands (§1), and SVG clipboard exchange (§3).

## Implementation Order

| Order | Section | Deliverable                                                    | Depends On                                                                                         | Status |
| :---: | :-----: | -------------------------------------------------------------- | -------------------------------------------------------------------------------------------------- | :----: |
|   1   |   §1    | Undo for resize and rotate, and driven console-log proof       | D00 T07 §4, D02 T02 §3, D01 T22 §2                                                                 |  [ ]   |
|   2   |   §2    | Modular native app controllers and command groups              | D00 T07 §4, D02 T02 §1, D01 T25 §3                                                                 |  [ ]   |
|   3   |   §3    | Clipboard and the Edit menu                                    | §2, D02 T02 §3, D02 T04 §1, D01 T02 §4, D01 T22 §2, D01 T25 §3                                     |  [ ]   |
|   4   |   §4    | Property edits are undo steps                                  | §2, D01 T22 §2, D01 T28 §3                                                                         |  [ ]   |
|   5   |   §5    | Every menu command works or names its owner                    | §3, §4, D02 T02 §4, D02 T02 §5, D02 T02 §6, D02 T02 §8, D02 T04 §1, D02 T04 §4, D02 T04 §5, D01 T22 §2, D01 T25 §3 |  [ ]   |
|   6   |   §6    | The main window follows the Illustrator layout map             | §5, D01 T13 §3, D01 T13 §6, D02 T02 §8, D01 T22 §2, D01 T25 §3                                     |  [ ]   |

---

## 1. Undo for Resize and Rotate, and Driven Console-Log Proof

`SelectTool` applies live resize and rotate transforms during a pointer drag and records exactly one `ResizeCommand` or `RotateCommand` (or `CompositeCommand` for multi-selection) on pointer-up through the history's record-only path (`record`, without re-executing), recording nothing on a zero-distance drag. Because this section introduces the rectangle tool, editable document commands, and undo in Stilus, it also carries the driven draw-rectangle-and-undo F12 debug console + day's log file proof (assigned here from `D02 T02 §1`).

**Exceed:** Double-precision pre-drag snapshot restoration guarantees zero cumulative floating-point drift across 1,000 sequential resize, rotate, undo, and redo cycles (beating incremental delta inversion engines that drift over repeated transforms, proved by `SelectToolUndo.ThousandCyclesZeroDrift`).

**Fidelity:** no surface of its own (canvas tool interaction and undo commands).
**Needs:** Windows host (build/test)
**Requires:** display-session -- the driven drag-then-undo and draw-rectangle-then-undo console+log runs need an interactive desktop

- [ ] Add `ResizeCommand`, `RotateCommand`, `AddElementCommand`, `CompositeCommand`, and record-only `record()` history push in `native/stilus/core/commands/` (consolidated into `isotone::core::UndoHistory` in `D01 T02 §4`), plus the basic rectangle tool so a user can draw, resize, rotate, and undo shapes. Done when: `SelectToolUndo.RecordDoesNotExecute` and `SelectToolUndo.CompositeReversesInReverseOrder` pass.
- [ ] Capture each selected element's exact pre-drag geometry and transform matrix on pointer-down in `SelectTool`, record one command on pointer-up for resize and rotate (skipping zero-distance drags), and emit one structured audit log line per recorded command and undo step. Done when: `SelectToolUndo.ResizeAndRotateRestoreExactGeometry`, `SelectToolUndo.ZeroDistanceDragRecordsNothing`, and `SelectToolUndo.ThousandCyclesZeroDrift` pass.
- [ ] Run the driven `D01 T22 §2` proof in `Stilus.exe`: open the F12 debug console, draw a rectangle, resize and rotate it, press Ctrl+Z twice (and undo the rectangle), and verify both the add/edit and undo lines appear live in the F12 console and in `%LOCALAPPDATA%\Rizonesoft\Stilus\logs\stilus-<date>.log`, with the saved file byte-identical to the pre-edit file. Done when: the driven proof passes with both log lines and empty file diff quoted.
- [ ] Commit: `"stilus: record resize and rotate drags as exact undo steps"`

**Test checkpoint:** Unit test and driven run with evidence: `ctest --preset x64-release -R "SelectToolUndo"` (and `x64-asan`, `arm64-release`, `arm64-asan`) exits 0 including `ThousandCyclesZeroDrift`; driven run via `D01 T22 §2` draws a rectangle, resizes and rotates it, presses Ctrl+Z, and proves both the F12 debug console and `%LOCALAPPDATA%\Rizonesoft\Stilus\logs\stilus-<date>.log` record the commands and undo steps while the document returns to its exact pre-edit state (quoted). Cheaper substitute that fails: re-applying inverse deltas on undo, which fails `ThousandCyclesZeroDrift`.

## 2. Modular Native App Controllers and Command Groups

Keep Stilus's native window architecture modular from day one: `MainWindowController` stays under 400 lines composing headless-testable `DocumentController`, `ToolsController`, `ViewStateController`, and command groups (`EditCommands`, `ObjectCommands`, `PathCommands`, `HelpCommands`) registered in `CommandRegistry`. This is non-feature internal architecture, so it carries no `**Exceed:**` paragraph.

**Fidelity:** Stilus main window -- the design named on the Design line below, per standards/design-contract.md; goldens under docs/captures/golden/stilus/main-window/.
**Design:** docs/design/components/WindowChrome/README.md, docs/design/components/Menu/README.md, docs/design/components/OptionsBar/README.md, docs/design/components/ToolRail/README.md, docs/design/components/DocumentTabs/README.md, docs/design/components/Panel/README.md, docs/design/components/StatusBar/README.md, docs/design/shell-layout.md#regions, docs/design/shell-layout.md#stilus-vector -- states: all in spec -- themes: all four -- density: both
**Job:** developers test document, tool, view, and command behavior headlessly without constructing a live window. Consumer: `Stilus.exe` and `native/tests/stilus/`.
**Treatment:** `MainWindowController` (< 400 lines) composes `DocumentController`, `ToolsController`, `ViewStateController`, and command groups registered in `CommandRegistry`; all window bindings fail loudly in Debug if unbound. Cheaper substitute that fails the checkpoint: one monolithic controller file.
**Chrome:** consume `isotone::ui` chrome and `docs/design/tokens.json` tokens (`design-lint.py` clean).

**Needs:** Windows host (build/test)
**Requires:** display-session -- verifying the main window's WARP golden render needs an interactive desktop

- [ ] Implement `DocumentController`, `ToolsController`, `ViewStateController`, and `EditCommands`/`ObjectCommands`/`PathCommands`/`HelpCommands` under `native/stilus/app/controllers/`, wired through `CompositionRoot` into `MainWindowController` (< 400 lines). Done when: `DocumentControllerTests`, `ToolsControllerTests`, `ViewStateControllerTests`, and `CommandGroupTests` pass headlessly in `native/tests/stilus/` and `MainWindowController` is under 400 lines.
- [ ] Verify the main window renders to `docs/design/shell-layout.md#stilus-vector` with zero `design-lint.py` findings and passes the WARP golden render check (`D01 T25 §3`). Done when: golden comparison exits 0 and Debug run logs 0 binding errors.
- [ ] Commit: `"stilus: modular native window controllers and command groups"`

**Test checkpoint:** Unit test and golden render: `ctest --preset x64-release -R "DocumentController|ToolsController|ViewStateController|CommandGroup"` (and `x64-asan`, `arm64-release`, `arm64-asan`) exits 0; line count of `native/stilus/app/controllers/main_window_controller.cpp` is under 400 (quoted); WARP golden matches `docs/captures/golden/stilus/main-window/` (`D01 T25 §3`); `design-lint.py` reports `0 new`. Cheaper substitute that fails: splitting one monolithic class into partial headers without isolating dependencies.

## 3. Clipboard and the Edit Menu

Cut, Copy, Paste, Duplicate, Delete, and Select All operate through `isotone::stilus::ClipboardService` over Impossible SDK's clipboard seam (never direct Win32 clipboard calls in new code), exchanging both `Stilus.Elements` (exact internal) and `image/svg+xml` (portable SVG fragment for Inkscape and browsers) with full undo.

**Exceed:** Lossless dual-format clipboard preserving live Stilus metadata, gradients, and groups internally while exporting clean, Inkscape-verified SVG externally in under 10 ms for 1,000 elements (proved by `ClipboardService.ThousandElementsRoundTripUnderTenMs`).

**Fidelity:** Stilus main window, Edit menu -- the design named on the Design line below, per standards/design-contract.md; goldens under docs/captures/golden/stilus/main-window/. Menu order and shortcuts follow `docs/design/layout-maps/stilus.md` (Ctrl+X, Ctrl+C, Ctrl+V, Ctrl+D, Delete, Ctrl+A).
**Design:** docs/design/components/Menu/README.md, docs/design/shell-layout.md#stilus-vector -- states: all in spec -- themes: all four -- density: both
**Job:** a designer can cut, copy, paste, duplicate, delete, and select all within Stilus and with external SVG apps, with every edit undoable. Consumer: the document, clipboard, and external apps.
**Treatment:** copy writes `Stilus.Elements` and `image/svg+xml` via `SvgExporter`; paste prefers `Stilus.Elements` and falls back to `SvgImporter`, offsetting by 10 units if an identical element sits underneath; duplicate offsets by 10 units; busy clipboard retries once then shows "The clipboard is in use by another application. Try again."; `SelectAll` excludes locked and hidden elements. Cheaper substitute that fails the checkpoint: an in-process list other apps cannot read.
**Chrome:** consume `SvgExporter`, `SvgImporter`, `SelectionManager`, `CommandRegistry`, and `UndoHistory`.

**Needs:** Windows host (build/test)
**Requires:** display-session -- the clipboard round trip with Inkscape and golden checks need an interactive desktop

- [ ] Add `isotone::stilus::ClipboardService` in `native/stilus/app/services/clipboard_service.h`/`.cpp` over Impossible SDK clipboard seam supporting `Stilus.Elements` (with bounds-checked decoding and dedicated fuzz target `isotone_add_fuzz_target(stilus_clipboard ...)` plus committed `native/tests/fuzz/stilus_clipboard/corpus/` and `regressions/`) and `image/svg+xml` (fuzzed via `stilus_svg`), busy retry + refusal message, and clean refusal on malformed/truncated `Stilus.Elements` with no SVG fallback leaving both the open document and its `UndoHistory` unchanged. Done when: `ClipboardService.DualFormatRoundTripAndBusyRefusal`, `ClipboardService.TruncatedPrivatePayloadWithoutSvgRefusesCleanly`, `ClipboardService.ThousandElementsRoundTripUnderTenMs`, and `fuzz.stilus_clipboard` pass.
- [ ] Wire `Cut`, `Copy`, `Paste`, `Duplicate`, `Delete`, and `SelectAll` (excluding locked/hidden) through `CommandRegistry` and `UndoHistory`, updating `can_execute` from `SelectionManager` and clipboard availability, and update `docs/user/stilus/`. Done when: `EditMenuCommands.AllSixCommandsUndoAndCanExecute` passes and the user guide documents SVG clipboard exchange.
- [ ] Commit: `"stilus: dual-format SVG clipboard and Edit menu with undo"`

**Test checkpoint:** Unit test, input safety, fuzzing, driven run with evidence, and golden render: `ctest --preset x64-release -R "ClipboardService|EditMenuCommands|fuzz.stilus_clipboard"` (and `x64-asan`, `arm64-release`, `arm64-asan`) exits 0 including `TruncatedPrivatePayloadWithoutSvgRefusesCleanly` and `ThousandElementsRoundTripUnderTenMs` (quoted); `x64-fuzz-msvc` smoke-checks `stilus_clipboard_fuzz`; driven run via `D01 T22 §2` exchanges shapes between Stilus and Inkscape (version quoted) and proves Ctrl+Z removes pasted elements cleanly; WARP golden matches `docs/captures/golden/stilus/main-window/` (`D01 T25 §3`). Cheaper substitute that fails: internal-only clipboard without `image/svg+xml` or unfuzzed private payload decoding.

## 4. Property Edits Are Undo Steps

Every options-bar and properties-panel setter routes through `PropertyChangeCommand` with a 1-second `try_merge` window so scrubbing a number box produces one undo entry and one structured audit log line instead of dozens.

**Exceed:** Live 120 FPS presented canvas preview during continuous number-box scrubbing that coalesces into a single exact undo entry and single audit log line on release (proved by functional `PropertyChangeCommand.HundredScrubStepsCoalesceToOneUndoAndOneLog` across all presets including ASan, and the release reference-machine presented-frame benchmark `PropertyScrubBenchmark.Maintains120FpsPresented` via `D01 T28 §3`).

**Fidelity:** no surface of its own (property command and merge behavior wired into options bar and properties panel).
**Needs:** Windows host (build/test)
**Requires:** display-session -- driving a number-box scrub, measuring presented FPS on the release build, and testing Ctrl+Z needs an interactive desktop

- [ ] Add `PropertyChangeCommand` (`native/stilus/core/commands/property_change_command.h`/`.cpp`) with 1-second `try_merge` on `(element_id, property_name)`, route every document/element property setter (width, height, X, Y, rotation, opacity, fill, stroke, stroke width, corner radius, name) through it logging one Information line per committed/merged edit, and add the separate release reference-machine benchmark `PropertyScrubBenchmark.Maintains120FpsPresented` measuring presented frames via `D01 T28 §3` during a continuous scrub (failing below 120 FPS on release builds only, outside sanitizer presets). Done when: `PropertyChangeCommand.ExecuteUndoRedoAndMerge` and `PropertyChangeCommand.HundredScrubStepsCoalesceToOneUndoAndOneLog` pass across all presets including `x64-asan` and `arm64-asan`, and `PropertyScrubBenchmark.Maintains120FpsPresented` passes on `x64-release` / `sdk-release`.
- [ ] Commit: `"stilus: every property edit is one merged undo step"`

**Test checkpoint:** Unit test, benchmark, and driven run with evidence: `ctest --preset x64-release -R "PropertyChangeCommand"` (and `x64-asan`, `arm64-release`, `arm64-asan`) exits 0 on functional undo/merge/log tests; on the release reference-machine build (`x64-release` / `sdk-release`), `PropertyScrubBenchmark.Maintains120FpsPresented` via `D01 T22 §2` and `D01 T28 §3` scrubs a rectangle's width measuring presented FPS (failing below 120 FPS, quoted), changes its fill, and presses Ctrl+Z twice restoring both exactly with two audit log entries (quoted). Cheaper substitute that fails: one undo snapshot per keystroke, direct model mutation bypassing commands, or omitting presented frame rate measurement on the release build.

## 5. Every Menu Command Works or Names Its Owner

Every item in Stilus's menu bar either executes a real command in `CommandRegistry` or is disabled with tooltip `Planned: D<NN> T<NN> §<N>` from one authoritative table (`native/stilus/input/planned_commands.cpp`), enforced by `MenuAuditTests`. This is non-feature surface-completeness auditing, so it carries no `**Exceed:**` paragraph.

**Fidelity:** Stilus main window, every menu -- the design named on the Design line below, per standards/design-contract.md; goldens under docs/captures/golden/stilus/main-window/.
**Design:** docs/design/components/Menu/README.md, docs/design/components/WindowChrome/README.md, docs/design/shell-layout.md#stilus-vector -- states: all in spec -- themes: all four -- density: both
**Job:** a user never clicks a menu item that silently does nothing. Consumer: the user and `MenuAuditTests`.
**Treatment:** `PlannedCommands` registers every unbuilt item (`Preferences` `D02 T06 §13`, `Simplify`/`StrokeToPath` `D02 T06 §2`, `TextToPath` `D02 T06 §3`, `CheckUpdates` `D05 T01 §4`, etc.) as disabled with `Planned: <ref>`; `File > Close` closes the document through `D02 T04 §1`'s dirty prompt; `MenuAuditTests` walks every menu item off-screen. Cheaper substitute that fails the checkpoint: hiding unfinished items.
**Chrome:** consume `isotone::ui` menus, tooltips, and `CommandRegistry`. Never show a "coming soon" dialog.

**Needs:** Windows host (build/test)
**Requires:** display-session -- driving every enabled menu item and verifying goldens needs an interactive desktop

- [ ] Add `native/stilus/input/planned_commands.cpp` as the single table of planned refs, wire `File > Close` with `D02 T04 §1`'s dirty prompt, and add `MenuAudit.EveryItemWorksOrNamesResolvableOwner` in `native/tests/stilus/menu_audit_test.cpp`. Done when: `MenuAudit.EveryItemWorksOrNamesResolvableOwner` passes, every planned ref exits 0 or 4 in `python scripts/todo-graph.py resolve`, and a driven pass via `D01 T22 §2` clicks every enabled item with zero structured JSON log records having `"level":"Error"` or `"level":"Fatal"` (and an injected `LogLevel::Error` fails the log check).
- [ ] Commit: `"stilus: every menu command works or names its owning section"`

**Test checkpoint:** Unit test, driven run with evidence, and golden render: `ctest --preset x64-release -R "MenuAudit"` (and `x64-asan`, `arm64-release`, `arm64-asan`) exits 0; every ref in `native/stilus/input/planned_commands.cpp` resolves via `scripts/todo-graph.py resolve` (quoted); driven pass via `D01 T22 §2` asserts zero JSON log lines with `"level":"Error"` or `"level":"Fatal"` (and proves an injected `LogLevel::Error` fails the check); WARP golden matches `docs/captures/golden/stilus/main-window/` (`D01 T25 §3`). Cheaper substitute that fails: removing unfinished items from the menu or grepping for retired `[ERR]` text.

## 6. The Main Window Follows the Illustrator Layout Map

Stilus's menus, tool rail, options bars, default panels, dialogs, and terminology conform 1:1 to `docs/design/layout-maps/stilus.md` and `docs/design/layout-maps/glossary.md`, enforced continuously by `StilusLayoutMapTests` over `D01 T13 §6`'s C++23 `LayoutMapConformance`.

**Exceed:** Automated C++23 layout-map conformance gate across every menu, tool, options bar, panel, and dialog paired with instant CorelDRAW keymap switching (`D02 T16 §3`), so both Illustrator and CorelDRAW designers hit zero muscle-memory friction on day one.

**Fidelity:** Stilus main window: menu bar and every menu, tool rail, options bar, default panel layout, and dialogs -- the design named on the Design line below, per standards/design-contract.md, and `docs/design/layout-maps/stilus.md` (`D01 T13 §3`, cited on the Design line once it exists, `D01 T13 §7`); goldens under docs/captures/golden/stilus/main-window/.
**Design:** docs/design/components/Menu/README.md, docs/design/components/ToolRail/README.md, docs/design/components/OptionsBar/README.md, docs/design/components/Panel/README.md, docs/design/components/Dialog/README.md, docs/design/components/Tooltip/README.md, docs/design/shell-layout.md#stilus-vector -- states: all in spec -- themes: all four -- density: both
**Job:** an Illustrator user finds every command, tool, panel, button, dialog control, default, and shortcut where their hands expect them. Consumer: the user and `StilusLayoutMapTests`.
**Treatment:** align Stilus's menus, tool rail, options bars, default panels, and dialogs to `docs/design/layout-maps/stilus.md` and `glossary.md`; bind all shortcuts through `ShortcutManager`; add `StilusLayoutMapTests` using `D01 T13 §6`'s `LayoutSnapshot` and `LayoutMapConformance`; update `docs/user/stilus/` to match. Cheaper substitute that fails the checkpoint: hiding planned items or eyeballing screenshots.
**Chrome:** consume `isotone::ui` `Menu`, `ToolRail`, `OptionsBar`, `Panel`, `Dialog`, `Tooltip`, and `ShortcutManager`.

**Needs:** Windows host (build/test)
**Requires:** display-session -- opening every menu, tool, panel, and dialog and approving goldens needs an interactive desktop

- [ ] Align Stilus's menus, tool rail, options bars, default workspace panels, dialogs (control order, labels, defaults), terminology (`glossary.md`), and `ShortcutManager` bindings to `docs/design/layout-maps/stilus.md`. Done when: `StilusLayoutMap.WindowAndDialogsMatchIllustratorMap` passes with zero differences, and swapping two tools, two menu items, or two dialog controls fails it naming both.
- [ ] Update `docs/user/stilus/` window, menu, tool, and dialog pages to match `docs/design/layout-maps/stilus.md`. Done when: a sample of five features matches across the app, shortcuts dialog, and user guide.
- [ ] Commit: `"stilus: menus, tools, panels, and dialogs follow the Illustrator layout map"`

**Test checkpoint:** Unit test, driven run with evidence, and golden render: `ctest --preset x64-release -R "StilusLayoutMap|MenuAudit"` (and `x64-asan`, `arm64-release`, `arm64-asan`) exits 0; mutating one tool order, menu order, or dialog control order fails `StilusLayoutMap` naming it (quoted, then restored); driven run via `D01 T22 §2` with a fresh profile opens every top-level menu, tool, default panel, and dialog and asserts zero structured JSON log lines with `"level":"Error"` or `"level":"Fatal"` (with an injected `LogLevel::Error` failing the check); WARP golden matches `docs/captures/golden/stilus/main-window/` (`D01 T25 §3`). Cheaper substitute that fails: visual comparison by eye without `LayoutMapConformance`.

## Verification

- [ ] `pwsh scripts/check-all.ps1` exits 0 across every native preset, sanitizer lane, and Python TODO gate
- [ ] `ctest --preset x64-release -R "SelectToolUndo|DocumentController|ToolsController|ViewStateController|CommandGroup|ClipboardService|EditMenuCommands|PropertyChangeCommand|MenuAudit|StilusLayoutMap"` exits 0
- [ ] Driven session of draw, resize, rotate, recolor, copy, paste, align, and undo of each leaves the document equal to its starting file
- [ ] `python scripts/todo-graph.py validate` clean
