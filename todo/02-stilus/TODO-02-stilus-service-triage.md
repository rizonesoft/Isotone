---
schema_version: 1
id: stilus-service-triage
domain: 02-stilus
status: draft
title: "TODO-02 -- Stilus Native Skeleton, Service Triage, and Core Vector Services"
depends_on: []
track: N2
---

# TODO-02 -- Stilus Native Skeleton, Service Triage, and Core Vector Services

> **Goal:** Stilus exists as a native C++23 executable (`Stilus.exe` under `native/stilus/`) built on `isotone::core`, `isotone::ui`, and Impossible SDK with one composition root, its icon, its F12 debug console, and a complete disposition record for all 31 legacy C# services in `csharp-final`; there is one native vector render path and Suite Card splash; and selection, arrange, boolean path operations, layers, snapping, and one unified keymap are reachable from the rendered app with undo.

> [!IMPORTANT]
> **Current state (verified 2026-12-01):** `native/stilus/` does not exist yet; the imported C# Stilus prototype was retired to Git tag `csharp-final` (`D00 T06 §3`), where `src/Stilus/Bezier.Core/Services/` holds 31 legacy service files used as the behavior reference. `resources/icons/stilus/stilus.ico` and `resources/icons/stilus/PNG/stilus_256.png` are generated (`D00 T03 §3`). `docs/dev/stilus/service-triage.md` does not exist yet.
<!-- claim: absent native/stilus/CMakeLists.txt -->
<!-- claim: exists resources/icons/stilus/stilus.ico -->
<!-- claim: exists resources/icons/stilus/PNG/stilus_256.png -->
<!-- claim: absent docs/dev/stilus/service-triage.md -->

## Inputs

- [`standards/stilus.md`](../../standards/stilus.md) -- one native vector render path; the document model is the single source of truth; every mutation is a command
- [`docs/legacy/stilus-roadmap.md`](../../docs/legacy/stilus-roadmap.md) -- where each legacy service came from (its checked items are unverified)
- `csharp-final:src/Stilus/Bezier.Core/Services/` (31 files) and `csharp-final:src/Stilus/Bezier.Desktop/Views/DebugWindow.xaml.cs` -- behavior references for the service triage record and the F12 debug console
- -> XREF: D02 T06 §11 -- owns the deferred symbol and asset library services
- -> XREF: D02 T06 §12 -- owns the deferred command palette and on-canvas HUD services
- -> XREF: D02 T06 §14 -- owns the deferred import and export-dialog services
- -> XREF: D02 T03 §5 -- the menu sweep that consumes every command this file wires
- -> XREF: D02 T07 §5 -- the Objects panel that §6's layers panel grows into, with selection (§3) extended by `D02 T07 §6` and snapping (§7) by `D02 T07 §11`
- -> XREF: D02 T08 §10 -- Pathfinder and the shape builder on §5's booleans; `D02 T08 §12` and `§14` extend §4's align, arrange, and transform commands
- -> XREF: D02 T10 §4 -- the type sections that register their shortcuts in §8's keymap
- -> XREF: D02 T16 §3 -- the toolbars, menus, and shortcut sets that read §8's one keymap
- -> XREF: D00 T03 §3 -- the app icon raster export (`stilus.ico`, `stilus_256.png`, and `stilus_splash_640.png`)
- -> XREF: D01 T01 §2 -- moves the Suite card splash §2 builds into `isotone::ui` for every app
- -> XREF: D01 T13 §3 -- the Stilus layout map that §1 and its downstream menus, panels, and dialogs follow (`D01 T13 §7`)

## Outcome

- `native/stilus/` builds `isotone_stilus_core` and `Stilus.exe` (with `stilus.ico`, `app.json`, one composition root on `isotone::core` and `isotone::ui` over Impossible SDK, `StilusSettings`, and the F12 debug console).
- `docs/dev/stilus/service-triage.md` reconciles all 31 files in `csharp-final:src/Stilus/Bezier.Core/Services/` to named native owners or explicit retirement reasons, enforced by an automated omission check.
- One native vector render path (`SvgImporter` + `VectorDocument` + native `isotone::ui`/SDK renderer with CPU fallback) and the native Suite Card splash exist.
- Selection has one owner (`SelectionManager`), and every tool and command reads it.
- Arrange, align, distribute, rotate, flip, group, and the four boolean path operations change the document through commands, with undo, from the menus.
- The layers panel reorders, hides, locks, and renames elements with undo; snapping and one keymap work on the canvas.

**Adjacency:** list=applicable @ D02 T02 §6; document=not-applicable (printing is owned by D02 T13 §2); settings=applicable @ D02 T02 §7; reporting=not-applicable (document info lives in the status strip, D02 T03 §5); notifications=not-applicable (every operation here is instant on a 0.1.0-sized document); permissions=not-applicable (no user documents are written here; the debug console export writes only to a user-chosen path); audit=applicable @ D02 T02 §4; exchange=not-applicable (formats are D02 T04's); reverse=applicable @ D02 T02 §4

**Adjacency rationale:** The layers panel is the list of a document's elements (§6); snapping options are settings (§7); every arrange, align, boolean, and layers action is a command, so it is both logged (audit) and undoable (reverse, §4).

## Implementation Order

| Order | Section | Deliverable                                                      | Depends On                                        | Status |
| :---: | :-----: | ---------------------------------------------------------------- | ------------------------------------------------- | :----: |
|   1   |   §1    | Stilus native skeleton, legacy service triage, and debug console | D00 T07 §4, D00 T03 §3, D01 T02 §1, D01 T02 §2, D01 T13 §3, D01 T28 §1, D01 T22 §2, D01 T25 §3 |  [ ]   |
|   2   |   §2    | One native vector render path and Suite Card splash              | §1, D00 T03 §3, D01 T24 §1, D01 T25 §3, D01 T28 §3                                 |  [ ]   |
|   3   |   §3    | Selection has one owner                                          | §1, §2, D01 T22 §2                                                                 |  [ ]   |
|   4   |   §4    | Arrange, align, distribute, rotate, and flip                     | §3, D02 T03 §2, D01 T02 §4, D01 T22 §2, D01 T25 §3                                 |  [ ]   |
|   5   |   §5    | Boolean path operations on native cubic-Bezier geometry          | §3, D01 T02 §4, D01 T22 §2, D01 T25 §3                                             |  [ ]   |
|   6   |   §6    | The layers panel on LayerManager                                 | §3, D02 T03 §2, D01 T22 §2, D01 T25 §3            |  [ ]   |
|   7   |   §7    | Snapping on SnapManager                                          | §3, D01 T22 §2, D01 T25 §3                        |  [ ]   |
|   8   |   §8    | One keymap on ShortcutManager                                    | D00 T07 §4, D02 T03 §2, D01 T22 §2                |  [ ]   |

---

## 1. Stilus Native Skeleton, Legacy Service Triage, and Debug Console

This section is the native successor of `D02 T01 §1` to `§3` (superseded in `D00 T07 §3`) while keeping `D02 T02 §1`'s legacy service triage deliverable intact. It creates `native/stilus/` on `isotone::core`, `isotone::ui`, and Impossible SDK (no direct Win32/COM/DirectX calls), wires Stilus's icon, composition root, logging, `StilusSettings`, and the F12 debug console (behavior read from `csharp-final:src/Stilus/Bezier.Core/Services/DebugLogger.cs` and `DebugWindow.xaml.cs`), and reconciles all 31 legacy C# services in `csharp-final:src/Stilus/Bezier.Core/Services/` with an automated omission check. The full driven draw-rectangle-and-undo console+log proof lives in `D02 T03 §1` where editing and undo commands exist. This is non-feature app-skeleton and triage infrastructure, so it carries no `**Exceed:**` paragraph.

**Fidelity:** Stilus main window skeleton and F12 Debug Console -- the design named on the Design line below, per standards/design-contract.md; goldens under docs/captures/golden/stilus/debug-console/.
**Design:** docs/design/components/WindowChrome/README.md, docs/design/components/Dialog/README.md, docs/design/components/ListTree/README.md -- states: all in spec -- themes: all four -- density: both
**Job:** a developer or user launches Stilus natively with its icon, structured log, settings, and live F12 debug console, and can export diagnostic log history cleanly. Consumer: the user, `isotone::core::Log`, and every later Stilus section.
**Treatment:** `native/stilus/` builds `isotone_stilus_core` and `Stilus.exe` (carrying `stilus.ico`) with one `CompositionRoot`, `StilusSettings` in `native/stilus/`, `CommandRegistry` registration, and the F12 `DebugConsole` window streaming live events from `isotone::core::Log`'s bounded ordered ring buffer with Copy and Export to text file; `docs/dev/stilus/service-triage.md` reconciles all 31 `csharp-final` legacy services. Cheaper substitute that fails the checkpoint: an unbounded log list, a static snapshot that never updates after F12, or an empty triage inventory.
**Chrome:** consume `isotone::ui` `WindowChrome`, `Dialog`, `ListTree`, and `docs/design/tokens.json` tokens (`design-lint.py` clean).
**Needs:** Windows host (build/test)
**Requires:** display-session -- proving `Stilus.exe` displays `stilus.ico`, opens the F12 debug console, and exports live log entries needs an interactive desktop

- [ ] Add `native/stilus/CMakeLists.txt`, `native/stilus/app.json` (in Impossible SDK's `app.json` schema, registered in `native/sdk-programs.txt`), `native/stilus/core/` (`isotone_stilus_core`), and `native/stilus/app/` (`Stilus.exe`) with `resources/icons/stilus/stilus.ico` compiled into `native/stilus/app/stilus.rc` and verified on the launched window. Done when: `cmake --workflow --preset sdk-release` and `x64-release` build `Stilus.exe`, `python scripts/sdk-boundary.py --check` passes on it, and `StilusSkeleton.WindowDisplaysStilusIcon` confirms the icon resource and loaded window icon match `resources/icons/stilus/stilus.ico`.
- [ ] Add Stilus's single composition root (`native/stilus/app/composition_root.h`/`.cpp`) constructing `AppFolders("Stilus")`, `Log`, `Settings` (with typed `StilusSettings` in `native/stilus/core/stilus_settings.h`, never in `isotone::core`), `SuiteSettings`, and `isotone::stilus::CommandRegistry` (`native/stilus/core/command_registry.h`, staying in Stilus until Gesso becomes its second shipping app consumer in Phase 14 `D00 T07 §16`, per `AGENTS.md`), writing a structured Information startup event to `%LOCALAPPDATA%\Rizonesoft\Stilus\logs\stilus-<date>.log`. Done when: `StilusSkeleton.CompositionRootLogsStartupAndPersistsSettings` and `StilusCommandRegistry.ExecutesRejectsDuplicatesAndMarksPlanned` pass in `native/tests/stilus/`.
- [ ] Implement the F12 Debug Console (`native/stilus/app/debug_console.h`/`.cpp`) over `isotone::core::Log`'s bounded ordered in-memory buffer (`D01 T27 §1`): toggled by F12, live-updates as new log entries arrive while open, enforces bounded ring-buffer eviction preserving chronological order, provides Copy and Export to a text file whose contents match the retained buffer and the day's log file, and renders to `docs/design/components/Dialog/README.md` and `ListTree/README.md` with zero `design-lint.py` findings and a WARP golden render under `docs/captures/golden/stilus/debug-console/` (`D01 T25 §3`). Done when: `DebugConsole.LiveUpdatesWhileOpen`, `DebugConsole.BoundedBufferEvictsOldestInOrder`, `DebugConsole.ExportMatchesRetainedEntriesAndLogFile`, and the WARP golden render comparison (`D01 T25 §3`) pass.
- [ ] Write `docs/dev/stilus/service-triage.md` reconciling every one of the 31 files in `csharp-final:src/Stilus/Bezier.Core/Services/`: verdict (`wire`, `defer`, or `retire`), native owner ref (`D<NN> T<NN> §<N>` resolving via `scripts/todo-graph.py resolve`) or explicit retirement reason (e.g. `ThemeManager` retired to `D01 T14 §1`, UI effect services retired to `isotone::ui`), and evidence; add `scripts/tests/test_stilus_service_triage.py` comparing `git ls-tree --name-only csharp-final -- src/Stilus/Bezier.Core/Services/` against `docs/dev/stilus/service-triage.md` so omitting any of the 31 services fails the test. Done when: `python -m unittest scripts/tests/test_stilus_service_triage.py` exits 0 and removing one service row from a scratch copy fails the check naming that file.
- [ ] Commit: `"stilus: native skeleton, composition root, F12 debug console, and legacy service triage"`

**Test checkpoint:** Unit test, driven run with evidence, and golden render: `ctest --preset x64-release -R "StilusSkeleton|StilusCommandRegistry|DebugConsole"` (and `x64-asan`, `arm64-release`, `arm64-asan`) exits 0; `python -m unittest scripts/tests/test_stilus_service_triage.py` exits 0 covering all 31 `csharp-final` services; a driven launch of `Stilus.exe` via `D01 T22 §2` confirms `stilus.ico` is displayed, presses F12, emits live log events while the console is open, exercises overflow eviction, exports the console text, verifies read-back against retained entries and `%LOCALAPPDATA%\Rizonesoft\Stilus\logs\stilus-<date>.log`, and asserts zero structured JSON log records with `"level":"Error"` or `"level":"Fatal"` via `D01 T02 §1`'s `count_log_records_at_or_above` (proving an injected `LogLevel::Error` fails the check, quoted); WARP golden render of the F12 Debug Console matches `docs/captures/golden/stilus/debug-console/` (`D01 T25 §3`) and `design-lint.py` reports `0 new`; `python scripts/sdk-boundary.py --check` exits 0. Cheaper substitute that fails: an unbounded log list, grepping for retired `[ERR]` text, a broken console layout with no golden render, a static snapshot that does not update after F12, or enumerating an empty `native/` directory instead of the 31 `csharp-final` services.

## 2. One Native Vector Render Path and Suite Card Splash

Stilus renders every vector document through one native C++23 pipeline: `SvgImporter` parses SVG into `VectorDocument`, and `VectorRenderer` draws it through `isotone::ui` / Impossible SDK `draw` and `gpu` (keeping a CPU path per `D01 T28 §2`). Inkscape is the SVG fidelity oracle (`standards/stilus.md`). Startup shows the native Suite Card splash (`docs/design/components/Splash/README.md`) with `stilus_256.png` at 136 DIP and live status/progress. As Stilus's first performance section, this section also commits Stilus's small, typical, and documented-limit benchmark fixtures under `native/tests/fixtures/stilus/benchmark/` (`docs/plans/2026-10-23-native-replan.md` requirement 8).

**Exceed:** Cold splash-to-first-interactive-canvas under 150 ms and smooth pan/zoom measured through presentation across all three committed benchmark fixtures (`small`, `typical`, and documented-limit `large` under `native/tests/fixtures/stilus/benchmark/`), hitting >= 120 FPS on `small` and `typical` and >= 60 FPS on `large` with zero managed runtime startup overhead (measured on the `D00 T04 §2` benchmark harness and `D01 T28 §3` presentation path).

**Fidelity:** Stilus Suite Card splash -- the design named on the Design line below, per standards/design-contract.md; goldens under docs/captures/golden/stilus/splash/.
**Design:** docs/design/components/Splash/README.md -- states: all in spec -- themes: all four -- density: both
**Job:** a designer opens Stilus cleanly into a responsive vector canvas with one authoritative SVG render path. Consumer: the user, `SvgImporter`, and every vector tool.
**Treatment:** `VectorDocument`, `SvgImporter` (bounds-checked cursor with `stilus_svg` fuzz target), `VectorRenderer` over Impossible SDK `draw`/`gpu` + CPU fallback, committed small/typical/large benchmark fixtures under `native/tests/fixtures/stilus/benchmark/`, and the native Suite Card splash (640 by 360 DIP, radius 8, `accent-stilus` halo, `stilus_256.png` at 136 DIP, live status and 340 by 3 DIP progress bar, 200 ms fade on main-window ready). Cheaper substitute that fails the checkpoint: a second SVG renderer, benchmarking only a small sample, or an unfuzzed SVG parser.
**Chrome:** consume `isotone::ui` tokens (`docs/design/tokens.json`), `stilus_256.png` (`D00 T03 §3`), and Impossible SDK `draw`/`gpu`. `D01 T01 §2` later moves the Suite Card splash into `isotone::ui`.

**Needs:** Windows host (build/test)
**Requires:** display-session -- comparing the rendered Suite Card splash golden and benchmarking presented frames needs an interactive desktop

- [ ] Add `isotone::stilus::VectorDocument` and `isotone::stilus::SvgImporter` in `native/stilus/core/vector_document.h` and `svg_importer.h`/`.cpp` with bounds-checked input parsing and `isotone_add_fuzz_target(stilus_svg ...)` plus committed `native/tests/fuzz/stilus_svg/corpus/` and `regressions/`. Done when: `SvgImporter.ParsesCorePrimitivesAndTransforms` and `fuzz.stilus_svg` pass in `x64-debug`, `x64-asan`, and `x64-fuzz-msvc`.
- [ ] Commit Stilus's `small`, `typical`, and documented-limit `large` benchmark fixture documents under `native/tests/fixtures/stilus/benchmark/` (with provenance and object counts in `README.md`), add `isotone::stilus::VectorRenderer` in `native/stilus/core/vector_renderer.h`/`.cpp` over Impossible SDK `draw` and `gpu` (with CPU path per `D01 T28 §2`), and measure frame timings through presentation (`D01 T28 §3` / `D00 T04 §2`) for all three fixture sizes (`StilusRender.ColdStartAndPanZoom`). Done when: `VectorRenderer.GpuAndCpuPathsMatchWithinOneChannel` passes and `StilusRender.ColdStartAndPanZoom` reports presented frame timings for `small`, `typical`, and `large` meeting the Exceed budgets.
- [ ] Build the native Suite Card splash (`native/stilus/app/splash_window.h`/`.cpp`) to `docs/design/components/Splash/README.md` using `resources/icons/stilus/PNG/stilus_256.png` and `docs/design/tokens.json` tokens (zero raw literals, `design-lint.py` clean). Done when: the splash renders within ±1 DIP of `docs/design/components/Splash/README.md`, matches `stilus_splash_640.png` apart from live status/progress, and passes the WARP golden render comparison (`D01 T25 §3`).
- [ ] Record the single native vector render path decision in `docs/dev/decisions.md` (Inkscape as SVG fidelity oracle). Done when: the decision entry exists.
- [ ] Commit: `"stilus: one native vector render path and Suite Card splash"`

**Test checkpoint:** Unit test, input safety, fuzzing, golden render, and benchmark: `ctest --preset x64-release -R "SvgImporter|VectorRenderer|fuzz.stilus_svg"` (and `x64-asan`, `arm64-release`, `arm64-asan`) exits 0; `StilusRender.ColdStartAndPanZoom` reports presented frame timings across all three committed fixtures (`small`, `typical`, `large` under `native/tests/fixtures/stilus/benchmark/`) meeting `< 150 ms` cold start, `>= 120 FPS` on small/typical, and `>= 60 FPS` on large (all three quoted); WARP golden render of the Suite Card splash matches `docs/captures/golden/stilus/splash/` (`D01 T25 §3`); `python scripts/design-lint.py --baseline docs/design/.lint-baseline.json` reports `0 new`. Cheaper substitute that fails: measuring only `bezier-sample.svg`, skipping the CPU path, or leaving `SvgImporter` unfuzzed.

## 3. Selection Has One Owner

Every tool, panel, command, and clipboard operation reads and writes one document-scoped `isotone::stilus::SelectionManager` (`native/stilus/core/selection_manager.h`), eliminating private tool selection lists.

**Exceed:** Spatial-index-backed hit-testing and zero-allocation selection snapshots sustain sub-1 ms click-select and marquee-select on 50,000 objects (beating Illustrator's selection lag on dense vector artboards, proved by `SelectionManager.FiftyThousandObjectsSelectUnderOneMs`).

**Fidelity:** no surface of its own (core selection service wired into `SelectTool` and `CommandRegistry`).
**Needs:** Windows host (build/test)
**Requires:** display-session -- the driven canvas run proving selection enables `Object > Group` needs an interactive desktop

- [ ] Add `isotone::stilus::SelectionManager` in `native/stilus/core/selection_manager.h`/`.cpp` with a spatial R-tree index for hit-testing, immutable selection snapshots, change observers, and automatic removal of deleted elements (via command or undo). Done when: `SelectionManager.RemovedElementLeavesSelection` and `SelectionManager.FiftyThousandObjectsSelectUnderOneMs` pass.
- [ ] Implement `isotone::stilus::SelectTool` (`native/stilus/core/tools/select_tool.h`/`.cpp`) reading and writing `SelectionManager` directly with no private selection list, and bind `CommandRegistry` `can_execute` predicates (such as `object.group`) to `SelectionManager`. Done when: `SelectTool.UsesSelectionManagerExclusively` passes and selecting/deselecting a rectangle on the canvas enables/disables `Object > Group` via `D01 T22 §2`'s driven-input runner.
- [ ] Commit: `"stilus: one selection owner every tool and command reads"`

**Test checkpoint:** Unit test and driven run with evidence: `ctest --preset x64-release -R "SelectionManager|SelectTool"` (and `x64-asan`, `arm64-release`, `arm64-asan`) exits 0 including `SelectionManager.FiftyThousandObjectsSelectUnderOneMs` (timing quoted); a driven run via `D01 T22 §2` selects and deselects a rectangle on the canvas and verifies `Object > Group` enables and disables with structured log lines quoted. Cheaper substitute that fails: mirroring a tool's private list into `SelectionManager`, which leaves two sources of truth.

## 4. Arrange, Align, Distribute, Rotate, and Flip

All nineteen Object menu commands (`AlignLeft/Center/Right/Top/Middle/Bottom`, `DistributeHorizontally/Vertically`, `BringToFront/Forward`, `SendBackward/ToBack`, `Rotate90Cw/90Ccw/180`, `FlipHorizontal/Vertical`, `Group/Ungroup`) run through `AlignmentService`, `TransformService`, `CommandRegistry`, and `isotone::core::UndoHistory` (`CompositeCommand`), each producing one undo step and one structured audit log line.

**Exceed:** Live non-destructive hover preview of align/distribute target outlines on the canvas before clicking a command, plus sub-1 ms batch transform of 10,000 selected objects in a single undoable composite command (proved by `ArrangeCommand.BatchTenThousandObjectsUnderOneMs`).

**Fidelity:** Stilus main window, Object menu -- the design named on the Design line below, per standards/design-contract.md; goldens under docs/captures/golden/stilus/main-window/. Menu order, wording, and shortcuts follow `docs/design/layout-maps/stilus.md`; commands that need a selection are disabled without one.
**Design:** docs/design/components/Menu/README.md, docs/design/shell-layout.md#stilus-vector -- states: all in spec -- themes: all four -- density: both
**Job:** a designer can align, distribute, reorder, rotate, flip, group, and ungroup selected objects and undo each in one step. Consumer: the document, the canvas, and the history panel.
**Treatment:** each Object menu command builds a `CompositeCommand` from `AlignmentService` / `TransformService`, executes it through `UndoHistory` as one named entry ("Align Left", "Flip Horizontal", etc.), and logs one structured Information event; hovering an align/distribute command renders a token-styled preview overlay without mutating the document. Cheaper substitute that fails the checkpoint: mutating element coordinates directly without undo.
**Chrome:** consume `isotone::ui` menus, `CommandRegistry`, `UndoHistory`, and `SelectionManager`. Do not add a second alignment surface.

**Needs:** Windows host (build/test)
**Requires:** display-session -- driving the Object menu on the canvas and checking goldens needs an interactive desktop

- [ ] Add `AlignmentService` and `TransformService` in `native/stilus/core/services/alignment_service.h` and `transform_service.h`, wiring all 19 commands (`Align*`, `Distribute*`, `Bring*`, `Send*`, `Rotate*`, `Flip*`, `Group`, `Ungroup`) through `CommandRegistry` and `CompositeCommand`, each logging `{action} applied to {count} element(s)`. Done when: `ArrangeCommand.AllNineteenCommandsExecuteUndoAndLog` and `ArrangeCommand.BatchTenThousandObjectsUnderOneMs` pass.
- [ ] Add live hover preview overlay for align and distribute menu items using `guide-smart` token geometry without mutating the document. Done when: `ArrangeCommand.HoverPreviewDoesNotMutateDocument` passes and the golden render matches `docs/captures/golden/stilus/main-window/`.
- [ ] Commit: `"stilus: wire arrange, align, distribute, rotate, flip, and group with undo"`

**Test checkpoint:** Unit test, driven run with evidence, and golden render: `ctest --preset x64-release -R "ArrangeCommand"` (and `x64-asan`, `arm64-release`, `arm64-asan`) exits 0 including `BatchTenThousandObjectsUnderOneMs` (quoted); a driven run via `D01 T22 §2` exercises each of the 19 Object menu items on a three-rectangle document followed by Ctrl+Z and asserts exact restoration of pre-edit geometry (log lines quoted); WARP golden render matches `docs/captures/golden/stilus/main-window/` (`D01 T25 §3`). Cheaper substitute that fails: stub commands that set status text without mutating or recording undo.

## 5. Boolean Path Operations on Native Cubic-Bezier Geometry

Path menu's Union, Subtract, Intersect, and Exclude operate directly on exact cubic-Bezier paths in C++23 (`isotone::stilus::PathOperationsService`), registered in `CommandRegistry` with undo.

**Exceed:** Analytic cubic-Bezier planar boolean engine that preserves native cubic curves without destructive polygon flattening (keeping node counts minimal and matching exact analytic areas within 1e-4, beating flatten-then-boolean engines on curve smoothness and editability, proved by `PathOperations.PreservesCubicCurvesWithoutPolygonBloat`).

**Fidelity:** Stilus main window, Path menu -- the design named on the Design line below, per standards/design-contract.md; goldens under docs/captures/golden/stilus/main-window/. Each boolean operation is disabled unless two or more path-convertible elements are selected.
**Design:** docs/design/components/Menu/README.md, docs/design/shell-layout.md#stilus-vector -- states: all in spec -- themes: all four -- density: both
**Job:** a designer can combine selected shapes into one clean editable path with union, subtract, intersect, or exclude, and undo it. Consumer: the document and the SVG writer.
**Treatment:** `ElementToPathConverter` converts each selected element in document coordinates (rect, ellipse, circle, line, polygon, polyline, path) to cubic-Bezier contours, folds them with `PathOperationsService` in z-order (subtract: bottom minus rest), and replaces inputs with one `SvgPath` carrying the bottom element's fill and stroke as one `UndoHistory` command; `Simplify` and `StrokeToPath` stay disabled with `Planned: D02 T06 §2`. Cheaper substitute that fails the checkpoint: grouping inputs or flattening curves into dense polylines.
**Chrome:** consume `isotone::ui` Path menu, `CommandRegistry`, `SelectionManager`, and `UndoHistory`. Do not add a Pathfinder panel here (`D02 T08 §10` owns Pathfinder).

**Needs:** Windows host (build/test)
**Requires:** display-session -- driving the Path menu and checking goldens needs an interactive desktop

- [ ] Implement `ElementToPathConverter` and `PathOperationsService` (`Union`, `Subtract`, `Intersect`, `Exclude`) in `native/stilus/core/services/path_operations_service.h`/`.cpp` (if a GPL-3.0-compatible third-party C++ library is used, register it in `docs/dev/native-libraries.md` and pass `native-deps-lint.py` and `check-native-advisories.py`; otherwise build in-house with exact cubic-Bezier subdivision/clipping). Done when: `PathOperations.ExactAreasForOverlappingSquares` (two 10x10 squares offset by 5: union 175, intersect 25, subtract 75, exclude 150) and `PathOperations.PreservesCubicCurvesWithoutPolygonBloat` pass.
- [ ] Wire `Union`, `Subtract`, `Intersect`, and `Exclude` through `CommandRegistry` with undo; mark `Simplify` and `StrokeToPath` `Planned: D02 T06 §2`. Done when: a driven run via `D01 T22 §2` unions two overlapping rectangles, saves, reopens, asserts one `<path>` with exact union bounds, and Ctrl+Z restores both rectangles.
- [ ] Commit: `"stilus: native cubic-Bezier boolean path operations with undo"`

**Test checkpoint:** Unit test, driven run with evidence, and golden render: `ctest --preset x64-release -R "PathOperations"` (and `x64-asan`, `arm64-release`, `arm64-asan`) exits 0 with all four area proofs and the cubic-curve preservation proof passing; driven run via `D01 T22 §2` unions two rectangles, saves/reopens, and undoes (saved `<path>` quoted); WARP golden matches `docs/captures/golden/stilus/main-window/` (`D01 T25 §3`). Cheaper substitute that fails: returning the first path or flattening ellipses into hundreds of line segments.

## 6. The Layers Panel on LayerManager

A native `isotone::ui` Layers panel backed by `isotone::stilus::LayerManager` giving find, z-order drag reorder, visibility toggle, lock toggle, inline rename (double-click or F2), two-way selection sync with `SelectionManager`, and full keyboard and UI Automation accessibility.

**Exceed:** Virtualized native list sustaining 60+ FPS scrolling and instant incremental search/filter across 10,000+ layers with zero UI-thread stall, plus single-drag eye/lock scrub-toggling across adjacent rows (proved by `LayersPanel.TenThousandLayersScrollAndFilterWithinFrameBudget`).

**Fidelity:** Stilus main window, layers panel -- the design named on the Design line below, per standards/design-contract.md; goldens under docs/captures/golden/stilus/main-window/. Panel position, header, and row geometry follow `Panel` and `LayersRow` specs and `docs/design/layout-maps/stilus.md`.
**Design:** docs/design/components/Panel/README.md, docs/design/components/LayersRow/README.md, docs/design/components/ListTree/README.md, docs/design/shell-layout.md#stilus-vector -- states: all in spec -- themes: all four -- density: both
**Job:** a designer can find, select, reorder, hide, lock, and rename any element in the Layers panel, with every mutation undoable. Consumer: the document, `SelectionManager`, and the canvas.
**Treatment:** `LayerManager` (`native/stilus/core/services/layer_manager.h`) and virtualized `LayersPanel` (`native/stilus/app/panels/layers_panel.h`/`.cpp`) exposing rows in z-order (top first) with visibility/lock scrub-toggles, inline rename (double-click/F2), drag reorder, filter box, empty state ("No elements yet. Draw a shape to start."), and two-way `SelectionManager` sync; every mutation records an `UndoHistory` command. Cheaper substitute that fails the checkpoint: mutating visibility/lock flags directly without undo.
**Chrome:** consume `isotone::ui` `Panel`, `LayersRow`, `ListTree`, shared icons (`Eye`, `EyeOff`, `LockClosed`, `LockOpen`), and theme tokens. Do not add a second tree control for nested groups (`D02 T06 §7` owns group expansion).

**Needs:** Windows host (build/test)
**Requires:** display-session -- driving the Layers panel and verifying goldens needs an interactive desktop

- [ ] Add `LayerManager` and `LayersPanel` in `native/stilus/` with undoable visibility, lock, rename, and reorder commands, drag-scrub eye/lock toggling, incremental filter, empty state, and full keyboard/UIA access (Tab, arrow keys, Space toggles visibility, F2 renames). Done when: `LayersPanel.CommandsUndoAndSyncSelection` and `LayersPanel.TenThousandLayersScrollAndFilterWithinFrameBudget` pass.
- [ ] Enforce locked elements cannot be selected on canvas and hidden elements are neither rendered nor hit-tested. Done when: `LayersPanel.HiddenAndLockedHitTestRules` passes.
- [ ] Update `docs/user/stilus/` with the Layers panel controls and shortcuts. Done when: the user guide page documents every control.
- [ ] Commit: `"stilus: native virtualized layers panel with reorder, hide, lock, and rename"`

**Test checkpoint:** Unit test, driven run with evidence, and golden render: `ctest --preset x64-release -R "LayersPanel"` (and `x64-asan`, `arm64-release`, `arm64-asan`) exits 0; driven run via `D01 T22 §2` renames, hides, locks, and drags a row then undoes all four in order (log lines quoted); WARP golden render matches `docs/captures/golden/stilus/main-window/` (`D01 T25 §3`); `design-lint.py` reports `0 new`. Cheaper substitute that fails: an unvirtualized list or one-way toggles without undo.

## 7. Snapping on SnapManager

Precise drawing and layout need snapping to grid, guides, and other objects' edges and centers, with screen-space tolerance persisted in `StilusSettings` and visual hints drawn in the `guide-smart` design token.

**Exceed:** R-tree spatial candidate index keeping per-frame snap lookup under 0.2 ms across 10,000 objects, paired with live distance/alignment dimension badges in token-compliant `guide-smart` callouts (proved by `SnapManager.TenThousandObjectsLookupUnder200Us`).

**Fidelity:** Stilus main window, View menu and canvas -- the design named on the Design line below, per standards/design-contract.md; goldens under docs/captures/golden/stilus/main-window/. Snap toggles appear under `View > Snap To` in map order.
**Design:** docs/design/components/Menu/README.md, docs/design/components/Canvas/README.md, docs/design/shell-layout.md#stilus-vector -- states: all in spec -- themes: all four -- density: both
**Job:** a designer can drop and drag shapes onto grid, guides, and objects' edges/centers with visible snap hints and Ctrl suppression. Consumer: select, rectangle, ellipse, line, and pen tools.
**Treatment:** `SnapManager` (`native/stilus/core/services/snap_manager.h`) queried during tool drags within `stilus.snap.tolerance_px` (default 6 DIP); draws smart-guide lines and distance badges on the canvas overlay using the `guide-smart` token; Ctrl suppresses snapping for that drag. Cheaper substitute that fails the checkpoint: grid rounding only, ignoring guides and objects.
**Chrome:** consume the canvas overlay layer and `guide-smart` token (`docs/design/tokens.json`). Never hardcode a color.

**Needs:** Windows host (build/test)
**Requires:** display-session -- dragging with snapping on the canvas and checking goldens needs an interactive desktop

- [ ] Add `isotone::stilus::SnapManager` with R-tree candidate indexing for grid, guides, edges, and centers, wiring it into `SelectTool` (move/resize) and the rectangle, ellipse, line, and pen tools, plus `View > Snap To` toggles persisted via `StilusSettings` (`stilus.snap.grid`, `stilus.snap.guides`, `stilus.snap.objects`, `stilus.snap.tolerance_px`) with audit logging. Done when: `SnapManager.GridGuideEdgeCenterAndTolerance`, `SnapManager.CtrlSuppressesSnap`, and `SnapManager.TenThousandObjectsLookupUnder200Us` pass.
- [ ] Render snap lines and distance badges on the canvas overlay using the `guide-smart` token (`design-lint.py` clean). Done when: the WARP golden render matches `docs/captures/golden/stilus/main-window/` (`D01 T25 §3`).
- [ ] Commit: `"stilus: spatial-indexed snapping to grid, guides, and objects"`

**Test checkpoint:** Unit test, driven run with evidence, and golden render: `ctest --preset x64-release -R "SnapManager"` (and `x64-asan`, `arm64-release`, `arm64-asan`) exits 0 including `TenThousandObjectsLookupUnder200Us` (quoted); driven run via `D01 T22 §2` drags a rectangle within 4 DIP of another's edge and verifies equal saved edges, then toggles Objects off and verifies they stay 4 DIP apart with settings read-back quoted; WARP golden matches `docs/captures/golden/stilus/main-window/` (`D01 T25 §3`). Cheaper substitute that fails: grid rounding only.

## 8. One Keymap on ShortcutManager

One authoritative keymap in `isotone::stilus::ShortcutManager` drives menu accelerator text, tool shortcuts (`V, A, P, R, E, L, T, Z, H, Space` for temporary pan), and `D02 T05 §2`'s shortcuts dialog, with zero hardcoded duplicate gesture strings and automatic conflict detection.

**Exceed:** Instant live keymap switching (Illustrator default vs CorelDRAW alternative set, `D02 T16 §3`) without restarting the app and sub-microsecond table lookup with zero-conflict validation at startup (proved by `DefaultKeymap.ZeroConflictsAndLiveSwitch`).

**Fidelity:** no surface of its own (input dispatch and keymap table consumed by `isotone::ui` menus and tools).
**Needs:** Windows host (build/test)
**Requires:** display-session -- exercising Ctrl+Z, Ctrl+Shift+Z, V, R, and Space-drag on the canvas needs an interactive desktop

- [ ] Add `isotone::stilus::ShortcutManager` and `native/stilus/input/default_keymap.cpp` mapping every command and tool (`V, A, P, R, E, L, T, Z, H, Space`) to its gesture, generating menu accelerator labels from the keymap with zero duplicate gesture literals and supporting live keymap profile switching. Done when: `DefaultKeymap.ZeroConflictsAndLiveSwitch` passes and adding a duplicate gesture fails the test.
- [ ] Dispatch all window and tool shortcuts through `ShortcutManager` and `CommandRegistry`. Done when: driven run via `D01 T22 §2` exercises `Ctrl+Z`, `Ctrl+Shift+Z`, `V`, `R`, and `Space`-drag cleanly.
- [ ] Commit: `"stilus: one keymap drives menus, tools, and gestures"`

**Test checkpoint:** Unit test and driven run with evidence: `ctest --preset x64-release -R "DefaultKeymap|ShortcutManager"` (and `x64-asan`, `arm64-release`, `arm64-asan`) exits 0 with zero conflicts; injecting a duplicate gesture fails the test (quoted, then restored); driven run via `D01 T22 §2` exercises `Ctrl+Z`, `Ctrl+Shift+Z`, `V`, `R`, and `Space`-drag (log lines quoted). Cheaper substitute that fails: maintaining a separate hardcoded list for menus or dialogs.

## Verification

- [ ] `pwsh scripts/check-all.ps1` exits 0 across every native preset, sanitizer lane, and Python TODO gate
- [ ] `python -m unittest scripts/tests/test_stilus_service_triage.py` exits 0 with all 31 `csharp-final` services reconciled
- [ ] `ctest --preset x64-release -R "StilusSkeleton|DebugConsole|SvgImporter|VectorRenderer|SelectionManager|ArrangeCommand|PathOperations|LayersPanel|SnapManager|DefaultKeymap"` exits 0
- [ ] `python scripts/sdk-boundary.py --check` exits 0 on `Stilus.exe`
- [ ] `python scripts/todo-graph.py validate` clean
