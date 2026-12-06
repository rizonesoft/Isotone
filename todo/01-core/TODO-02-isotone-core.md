---
schema_version: 1
id: isotone-core
domain: 01-core
status: draft
title: "TODO-02 -- isotone::core: Shared Services"
depends_on: []
frozen: true
track: C2
---

# TODO-02 -- isotone::core: Shared Services

> **Goal:** Every non-UI service shared across the native C++23 suite exists once in `isotone::core` (`native/core/`), built on the Phase 1 foundations (`D01 T27 §1`, `D01 T27 §2`, `D01 T19 §1`, `D01 T28 §1`) with zero duplication: suite app-data helpers and shared audit-log helpers, the suite-scoped settings store with locked merge and cross-process change notification, single-instance file-open forwarding over Impossible SDK IPC, one undo history for every editor, and the suite save-over freeze-check proof over `isotone::core::Save`.

> [!IMPORTANT]
> **Current state (verified 2026-12-05):** `native/core/` (`isotone::core`) ships `build_info.h`, `error.h`, `app_paths.h` (including `AppFolders::suite()`), and `log.h` (including `count_log_records_at_or_above`, `count_jsonl_records_at_or_above`, and `count_day_log_records_at_or_above`) (`D01 T27 §1`, `§1`), `atomic_file.h` and `settings.h` (`D01 T27 §2`), and `imaging/premultiply.h` (`D00 T04 §2`). `D01 T19 §1` owns the seven-invariant user-document save sequence (`isotone::core::Save`), and `D01 T28 §1` moves `isotone::core` onto Impossible SDK `base`. What `native/core/` still lacks is the suite-scoped `SuiteSettings` store (`§2`), `SingleInstance` forwarding (`§3`), the shared `UndoHistory` (`§4`), and the suite-wide save-over freeze-check fixtures (`§5`). Per `AGENTS.md`'s two-app sharing rule, `CommandRegistry` stays in `native/stilus/` (`D02 T02 §1`) until Gesso becomes its second shipping app consumer in Phase 14 (`D00 T07 §16`).
<!-- claim: exists native/core/include/isotone/core/app_paths.h -->
<!-- claim: exists native/core/include/isotone/core/log.h -->
<!-- claim: exists native/core/include/isotone/core/atomic_file.h -->
<!-- claim: exists native/core/include/isotone/core/settings.h -->
<!-- claim: absent native/core/include/isotone/core/suite_settings.h -->
<!-- claim: absent native/core/include/isotone/core/single_instance.h -->
<!-- claim: absent native/core/include/isotone/core/undo_history.h -->

## Inputs

- [`standards/shared.md`](../../standards/shared.md) -- logging, settings, commands, and atomic-save rules this file implements
- [`docs/dev/architecture.md`](../../docs/dev/architecture.md) -- what belongs in `isotone::core` and when
- [`docs/specs/2026-10-22-native-stack-design.md`](../../docs/specs/2026-10-22-native-stack-design.md), "`isotone::core`" -- shared non-UI responsibilities
- -> XREF: D02 T04 §1 -- the Stilus atomic save on `D01 T19 §1` whose save-over fixtures and byte-identity proof §5 verifies suite-wide
- -> XREF: D03 T04 §2 -- the Gesso save that is §5's second app consumer
- -> XREF: D05 T01 §4 -- the update check that lands in `isotone::core` as a release concern
- -> XREF: D02 T01 §2 -- superseded C# composition root (kept as history; Stilus's native composition root is `D02 T02 §1`)
- -> XREF: D02 T03 §1 -- the Stilus resize and rotate undo that completes the command set §4 consolidates into `isotone::core::UndoHistory`
- -> XREF: D03 T03 §2 -- the Gesso edits that are §4's second app consumer
- -> XREF: D01 T03 §1 -- the pixel engine in `native/core/` consuming §1's core library and §2's suite settings
- -> XREF: D01 T04 §1 -- the color-management engine in `native/core/` keeping its defaults in §2's suite store
- -> XREF: D01 T05 §1 -- the AI core, logging through `D01 T27 §1`, keeping model choices in §2's suite store, and recording applies into §4's history
- -> XREF: D01 T27 §1 -- the core services foundation (`D00 T07 §3`) owns app-data paths, structured logging, app-data atomic writes, and per-app settings; §1 and §2 consume it rather than building a second copy
- -> XREF: D01 T19 §1 -- the document safety foundation (`D00 T07 §3`) owns the seven-invariant save sequence (`isotone::core::Save`); §5 consumes it rather than building a second writer
- -> XREF: D02 T07 §13 -- the History panel that reads §4's suite history
- -> XREF: D02 T08 §1 -- the drawing tools whose defaults go through settings and whose commands record into §4
- -> XREF: D02 T09 §1 -- the color model whose `stilus.*` keys write through settings and whose commands record into §4
- -> XREF: D02 T10 §1 -- the type sections whose `stilus.type.*` keys go through settings and whose text commands record into §4
- -> XREF: D02 T11 §1 -- the effect framework whose settings go through settings and whose commands record into §4
- -> XREF: D02 T12 §1 -- Edit Bitmap in Gesso, which relies on §3's single-instance forwarding
- -> XREF: D02 T13 §1 -- the print, proof, and PDF settings kept in settings and the commands recorded in §4
- -> XREF: D02 T14 §1 -- the format options persisted in settings and the import and slice edits recorded in §4
- -> XREF: D02 T15 §11 -- the suite hand-off inbox that receives files through §3's single-instance forwarding
- -> XREF: D02 T16 §5 -- the preferences that write through settings and set §4's undo limit
- -> XREF: D01 T06 §1 -- the pixel engine extensions cites §2: the suite settings store that holds `isotone.imaging.processing_space`
- -> XREF: D01 T07 §1 -- the suite develop engine cites §1's suite app-data folders and §2's suite settings store for profile favorites, raw defaults, and the presets folder
- -> XREF: D03 T08 §6 -- Gesso parity document and view cites §4's suite history and §5's save-over contract
- -> XREF: D03 T09 §1 -- Gesso parity layers cites §4's suite history and §5's save-over contract
- -> XREF: D03 T17 §1 -- Gesso parity formats cites §3's single-instance file-open forwarding and §5's save-over contract
- -> XREF: D03 T20 §1 -- Gesso parity workspace cites §2's suite settings store
- -> XREF: D04 T04 §1 -- the Albumen Viewer cites §3's single-instance forwarding and §5's save-over contract
- -> XREF: D04 T05 §1 -- Albumen browse without importing cites §4's suite history and §5's save-over contract
- -> XREF: D04 T08 §1 -- Albumen parity metadata cites §5's save-over contract
- -> XREF: D04 T11 §10 -- the Albumen batch tools cites §3's single-instance forwarding, §4's suite history, and §5's save-over contract
- -> XREF: D04 T13 §1 -- Albumen parity formats cites §4's suite history and §5's save-over contract
- -> XREF: D04 T14 §6 -- Albumen parity workspace cites §2's suite settings store for portable and deployment modes
- -> XREF: D01 T10 §1 -- suite automation cites §4's `UndoHistory` transactions and §3's single-instance forwarding
- -> XREF: D01 T11 §1 -- the media layer logs through `D01 T27 §1`, stores `isotone.media.*` settings in §2, and saves through §5's contract
- -> XREF: D01 T12 §1 -- the on-device model runtime stores its backend, device, and models-folder settings in §2

## Outcome

- `isotone::core` provides `AppFolders::suite()` (extending `D01 T27 §1` with zero duplication, consumed by `SuiteSettings`, color management, AI core, and develop presets across all suite apps) and structured JSON log severity-inspection helpers.
- `isotone::core::SuiteSettings` stores suite-wide preferences in `<suite root>\settings\settings.json` over `D01 T27 §2`'s locked `AtomicFile` merge with zero lost updates and cross-process change notification.
- `isotone::core::SingleInstance` forwards file-open arguments to a running app instance over Impossible SDK IPC with bounded client timeouts.
- `isotone::core::UndoHistory` is the single undo/redo engine for Stilus, Gesso, and Albumen (bounded stack, transactions, `record`, `try_merge`, save-point dirty tracking).
- `native/tests/fixtures/save-over/` and `SaveOver.*` prove the suite save-over freeze check and Stilus SVG byte-identity directly on `D01 T19 §1`'s `isotone::core::Save` with failure injection through the production callers.

**Adjacency:** list=not-applicable (services with no browsable records); document=not-applicable (no printed output); settings=applicable @ D01 T02 §2; reporting=not-applicable (no summaries of its own); notifications=not-applicable (apps own their status strips); permissions=applicable @ D01 T02 §5; audit=applicable @ D01 T02 §1; exchange=not-applicable (no foreign formats); reverse=applicable @ D01 T02 §4

**Adjacency rationale:** The suite settings store is the shared settings adjacency (§2); the save-over contract proves refusal of read-only or locked targets (§5); the suite app-data and structured log audit helpers extend `D01 T27 §1`'s audit trail (§1); the shared undo history is every app's reverse adjacency (§4).

## Implementation Order

| Order | Section | Deliverable                                                  | Depends On                         | Status |
| :---: | :-----: | ------------------------------------------------------------ | ---------------------------------- | :----: |
|   1   |   §1    | Suite app-data helpers and structured audit log checks       | D00 T07 §4, D01 T27 §1, D01 T28 §1 |  [ ]   |
|   2   |   §2    | The suite-scoped settings store                              | §1, D01 T27 §2                     |  [ ]   |
|   3   |   §3    | Single instance and file-open forwarding                     | §1, D01 T28 §1                     |  [ ]   |
|   4   |   §4    | One undo history for the suite                               | D00 T07 §4, D02 T03 §1             |  [ ]   |
|   5   |   §5    | Suite save-over freeze check on isotone::core::Save          | D00 T07 §4, D01 T19 §1, D02 T04 §1 |  [ ]   |

---

## 1. Suite App-Data Helpers and Structured Audit Log Checks

> **Started:** 2026-12-05T22:40:00Z

`D01 T27 §1` already shipped `isotone::core::AppFolders` and `isotone::core::Log` in `native/core/`. This section builds on them without duplication: it adds `AppFolders::suite()` for suite-wide shared data (`%LOCALAPPDATA%\Rizonesoft\Isotone\`, consumed across the suite by `SuiteSettings` in §2, `D01 T04 §1` color management, `D01 T05 §1` AI core, and `D01 T07 §1` develop presets) and adds structured JSON log severity-inspection helpers (`isotone::core::count_log_records_at_or_above` and `isotone::core::count_day_log_records_at_or_above`) so every app and test can assert zero `"level":"Error"`/`"level":"Fatal"` records without text-grepping retired formats. Per `AGENTS.md`'s two-app sharing rule, `CommandRegistry` lives in Stilus (`D02 T02 §1`) first and promotes to `isotone::core` when Gesso becomes its second shipping app consumer in Phase 14 (`D00 T07 §16`). App-level startup log read-back belongs to each app's skeleton (`D02 T02 §1` for Stilus, `D00 T07 §16` for Gesso), so this section's proofs run standalone in `native/tests/core/`. This is non-feature core infrastructure, so it carries no `**Exceed:**` paragraph.

**Fidelity:** no surface of its own (shared C++23 core service).
**Needs:** Windows host (build/test)

**Added 2026-12-05** (plan review, `docs/reviews/01-core/D01-T02-s1.md`): (1) `LogAuditCount` (`matched`, `malformed_lines`, `ok()`) returns explicit parse-failure counts without stopping at a torn record, and unreadable/missing files throw `Error` so only a readable empty/clean file yields a clean zero; (2) exact memory and disk severity counts tested with Warning/Error/Fatal plus a lower-severity event carrying nested `"level":"Error"`/`"level":"Fatal"` text; (3) `count_day_log_records_at_or_above` aggregates all retained rotated parts for an app and date, verified by forced rotation; (4) `SuiteFolders` test asserts exact paths, directory existence for `settings`/`caches`/`presets` in both modes, and typed `Error` on a blocked child and uninspectable portable marker; (5) bounded JSONL line reading (`kLogAuditMaxLineBytes`) and registered `log_jsonl` libFuzzer target (`native/tests/fuzz/log_jsonl/`) with corpus and regressions; (6) unified public API on `count_log_records_at_or_above` and `count_day_log_records_at_or_above`.

**Corrected 2026-12-06:** Added `D01 T28 §1` to `Depends On` after Reconciliation 1 and 2 (`docs/reviews/01-core/D01-T02-s1.md`) confirmed `count_log_records_at_or_above` must read log files through Impossible SDK `parts/base` while preserving sharing-violation error codes rather than calling Win32 `CreateFileW`/`ReadFile` directly (`AGENTS.md:82`); filed Heliograph request `1796562377610476-92ea42` (`sdk-need-isotone-base-file-read`) to `impossible/apps`. All other §1 requirements and tests (`LogAuditSeams` fail-closed `entry_error` + `ERROR_SHARING_VIOLATION` + `log_jsonl` fuzzer + `build.yml` ARM64 tests) are verified green on `c75cfe85318e` and ready for the `parts/base` swap and final stamp once `D01 T28 §1` lands.

- [x] Extend `isotone::core::AppFolders` in `native/core/include/isotone/core/app_paths.h` (`native/core/src/app_paths.cpp`) with `AppFolders::suite(AppFolderSources)` resolving `<local app data>\Rizonesoft\Isotone\` (or `<exe dir>\Isotone\` in portable mode) and its `settings`, `caches`, and `presets` folders without duplicating per-app path resolution. Done when: `AppPaths.SuiteFolderResolvesPerUserAndPortable` passes in `native/tests/core/app_paths_test.cpp`. Done 2026-12-05: added `SuiteFolders` and `AppFolders::suite(const AppFolderSources&)` sharing `is_portable_mode` and `create_folder` with `resolve_app_folders`; `AppPaths.SuiteFolderResolvesPerUserAndPortable` verifies exact per-user/portable paths, directory existence, blocked-child `Error`, and uninspectable-marker `Error`.
- [x] Add structured JSON log severity inspection (`isotone::core::count_log_records_at_or_above` in `native/core/include/isotone/core/log.h` and `native/core/src/log.cpp`) parsing the JSON `"level"` field (`Error`, `Fatal`) from both the in-memory ring buffer and a day's JSONL log file. Done when: `Log.CountsStructuredErrorAndFatalRecords` passes and asserts an injected `LogLevel::Error` increases the count from 0 to 1. Done 2026-12-05: added `LogAuditCount`, `count_log_records_at_or_above` (`const Log&`, `const std::filesystem::path&`), `count_jsonl_records_at_or_above` (`std::string_view`), `count_day_log_records_at_or_above`, and `native/tests/fuzz/log_jsonl/` fuzz target; `Log.CountsStructuredErrorAndFatalRecords` and `fuzz.log_jsonl` pass.
- [ ] Commit: `"core: suite app-data folder and structured audit log severity check"`

**Test checkpoint:** Unit test: `ctest --preset x64-release -R "AppPaths|Log.CountsStructuredError"` (and `x64-asan`, `arm64-release`, `arm64-asan`) exits 0 with `AppPaths.SuiteFolderResolvesPerUserAndPortable` and `Log.CountsStructuredErrorAndFatalRecords` passing; `pwsh scripts/check-all.ps1` exits 0. Cheaper substitute that fails: duplicating `AppFolders` or `Log` from `D01 T27 §1`, or promoting a single-app type into `isotone::core` before a second shipping app consumes it.

## 2. The Suite-Scoped Settings Store

`D01 T27 §2` already shipped `isotone::core::AtomicFile` and per-app `isotone::core::Settings`. Suite-wide preferences (`ai.*`, `brand.*`, `color.default.*`, `isotone.gpu.*`, `isotone.ai.local.*`) are shared across Stilus, Gesso, and Albumen and must never suffer lost updates when two running apps save different preferences concurrently. App-specific typed wrappers (`StilusSettings`) stay in `native/stilus/` (`D02 T02 §1`), never in `isotone::core`. This is non-feature core infrastructure, so it carries no `**Exceed:**` paragraph.

**Fidelity:** no surface of its own (shared C++23 settings service).
**Needs:** Windows host (build/test)

- [ ] Add `isotone::core::SuiteSettings` in `native/core/include/isotone/core/suite_settings.h` (`native/core/src/suite_settings.cpp`) over `<suite root>\settings\settings.json` reusing `isotone::core::Settings` and `AtomicFile`'s locked read-modify-write merge (`D01 T27 §2`) with zero duplicate JSON or replace code, plus a debounced file-change observer (through Impossible SDK `base` file-watch seam, never raw Win32 in new code) that notifies another running consumer when the file changes. Done when: `SuiteSettings.ConcurrentWritersMergeWithoutLostUpdates` spawns two concurrent writer processes/stores updating distinct keys alongside an existing untouched key, reopens from a fresh process/store, and asserts both updated values plus the untouched key are preserved, and `SuiteSettings.CrossProcessChangeNotifiesObserver` asserts the second running consumer receives the change event.
- [ ] Record the suite and app settings key-naming rule (lowercase dot-separated segments, `<app>.*` for per-app keys and `isotone.*` / `ai.*` / `brand.*` / `color.default.*` for suite keys, each key declaring app or suite scope) in `standards/shared.md` in the same commit. Done when: `standards/shared.md` documents the rule and `SuiteSettings.RejectsInvalidKeyNames` enforces it.
- [ ] Commit: `"core: suite-scoped settings store with locked merge and cross-process notification"`

**Test checkpoint:** Unit test: `ctest --preset x64-release -R "SuiteSettings"` (and `x64-asan`, `arm64-release`, `arm64-asan`) exits 0 with `SuiteSettings.ConcurrentWritersMergeWithoutLostUpdates`, `SuiteSettings.CrossProcessChangeNotifiesObserver`, and `SuiteSettings.RejectsInvalidKeyNames` passing; disabling the lock-and-merge path fails `ConcurrentWritersMergeWithoutLostUpdates` (quoted, then restored). Cheaper substitute that fails: asserting only that concurrent writes leave valid JSON, which silently passes lost updates.

## 3. Single Instance and File-Open Forwarding

The installers register file associations (Stilus `.svg`; Gesso `.png`, `.jpg`, `.psd`; Albumen image formats). Double-clicking a second file must forward its path to the running window and exit cleanly. Built in `isotone::core` over Impossible SDK `base` IPC (never calling Win32 mutexes or named pipes directly in new code; if the SDK lacks the IPC primitive, build it in Impossible SDK first per `AGENTS.md`). This is non-feature core infrastructure, so it carries no `**Exceed:**` paragraph.

**Fidelity:** no surface of its own (shared C++23 single-instance IPC service).
**Needs:** Windows host (build/test)

- [ ] Add `isotone::core::SingleInstance` in `native/core/include/isotone/core/single_instance.h` (`native/core/src/single_instance.cpp`) using per-user, per-app Impossible SDK IPC with bounded client connect/write timeouts, a `FilesReceived` callback on the primary instance, and structured logging (`Forwarded {count} file(s)` on client and `Received {count} forwarded file(s)` on server through `isotone::core::Log`). Done when: `SingleInstance.ForwardsPathsToPrimaryAndExits`, `SingleInstance.StaleLockDoesNotHangPastTimeout`, and `SingleInstance.LogsClientAndServerEvents` pass.
- [ ] Fuzz the IPC message framing parser with `isotone_add_fuzz_target(single_instance_ipc ...)` and committed `native/tests/fuzz/single_instance_ipc/corpus/` and `regressions/` (malformed lengths, truncated UTF-8, over-limit argument counts). Done when: `fuzz.single_instance_ipc` passes in `x64-debug`, `x64-asan`, and `x64-fuzz-msvc`.
- [ ] Commit: `"core: single-instance lock and file-open forwarding over SDK IPC"`

**Test checkpoint:** Unit test, input safety, and fuzzing: `ctest --preset x64-release -R "SingleInstance|fuzz.single_instance_ipc"` (and `x64-asan`, `arm64-release`, `arm64-asan`) exits 0 with all three `SingleInstance.*` cases and the fuzz replay passing; `x64-fuzz-msvc` smoke-checks `single_instance_ipc_fuzz`. Cheaper substitute that fails: a lock alone without IPC forwarding, which blocks the second launch and drops the opened file path.

## 4. One Undo History for the Suite

Every editor needs undo/redo with transactions, drag/scrub command merging, record-only push for already-applied drags, and save-point dirty tracking. Rather than letting Stilus, Gesso, and Albumen each grow their own history, `isotone::core::UndoHistory` is the single suite history; Stilus's Phase 2 commands (`D02 T03 §1`) migrate onto it here, and Gesso (`D03 T03 §2`) and Albumen (`D04 T05 §1`) consume it directly from their first edit. This is non-feature core infrastructure, so it carries no `**Exceed:**` paragraph.

**Fidelity:** no surface of its own (shared C++23 undo history engine).
**Needs:** Windows host (build/test)

- [ ] Add `isotone::core::IUndoableCommand`, `CompositeCommand`, and `UndoHistory` in `native/core/include/isotone/core/undo_history.h` (`native/core/src/undo_history.cpp`): bounded stack (configurable limit dropping oldest entry), `execute`, `record` (push already-applied command without calling `execute`, clearing redo), `undo`, `redo`, `begin_transaction`/`commit`/`rollback` (rollback reverses in reverse order), `try_merge` with a configurable merge window for consecutive drags and scrubbed properties, save-point dirty tracking (`mark_saved`, `is_dirty` returning false when undone back to save point), change notifications, and structured audit logging through `isotone::core::Log`. Done when: `UndoHistory.ExecuteUndoRedoAndLimit`, `UndoHistory.RecordDoesNotExecute`, `UndoHistory.TransactionRollbackRestoresState`, `UndoHistory.MergesConsecutiveEditsWithinWindow`, and `UndoHistory.SavePointTracksDirtyAcrossUndo` pass.
- [ ] Migrate Stilus's Phase 2 commands (`D02 T03 §1`) onto `isotone::core::UndoHistory` and delete any app-local history class so `native/` holds exactly one undo history implementation. Done when: `git grep -n "class HistoryManager\|class CommandHistory" native/` prints nothing and all Stilus undo tests pass against `isotone::core::UndoHistory`.
- [ ] Commit: `"core: one undo history for the suite"`

**Test checkpoint:** Unit test: `ctest --preset x64-release -R "UndoHistory|SelectToolUndo"` (and `x64-asan`, `arm64-release`, `arm64-asan`) exits 0 with all five `UndoHistory.*` cases and Stilus's undo tests passing; `git grep -n "class HistoryManager\|class CommandHistory" native/` prints nothing. Cheaper substitute that fails: keeping an app-local history wrapped by an adapter, which leaves two implementations.

## 5. Suite Save-Over Freeze Check on isotone::core::Save

`D01 T19 §1` owns the seven-invariant user-document save sequence (`isotone::core::Save`), and `D02 T04 §1` wires Stilus's Save and Save As directly onto it. This section establishes the suite-wide save-over freeze-check fixtures (`native/tests/fixtures/save-over/`) and proves that every user-document save goes through `D01 T19 §1`'s `isotone::core::Save` (with zero second document writer) and every app-data settings write goes through `D01 T27 §2`'s `isotone::core::AtomicFile`. This is non-feature document-safety verification infrastructure, so it carries no `**Exceed:**` paragraph.

**Fidelity:** no surface of its own (freeze-check fixture suite and contract proof).
**Needs:** Windows host (build/test)

**Freeze check:** Save-over writes through `isotone::core::Save` (`D01 T19 §1`): temp file with fresh random name in the target directory, pre-commit validation, flush of temp/journal/parent directory, non-replacing rename through held handles; killing or failing before commit leaves the original byte-identical, and a read-only, locked, or missing-folder target is refused leaving the document open and dirty. Fixture source: `native/tests/fixtures/save-over/` (small SVG and PNG, created by this section). Stilus saving `native/tests/fixtures/stilus/svg/bezier-sample.svg` through `isotone::core::Save` produces byte-identical output before and after this section.

- [ ] Add `native/tests/fixtures/save-over/` (one small GPL-3.0 SVG and one small PNG with provenance in `native/tests/fixtures/save-over/README.md`) and `native/tests/core/save_over_test.cpp` proving through `isotone::core::Save` (`D01 T19 §1`): interrupted write before commit leaves the original SHA-256 unchanged, read-only target refuses, locked target refuses, and missing folder refuses. Done when: `SaveOver.InterruptedWriteLeavesOriginalByteIdentical`, `SaveOver.ReadOnlyTargetRefuses`, `SaveOver.LockedTargetRefuses`, and `SaveOver.MissingFolderRefuses` pass.
- [ ] Prove Stilus's production Save/Save As path (`D02 T04 §1`) and `SuiteSettings` (§2) actually route through `isotone::core::Save` (`D01 T19 §1`) and `isotone::core::AtomicFile` (`D01 T27 §2`) respectively by injecting a seam failure into `Save` during Stilus's production Save of `native/tests/fixtures/stilus/svg/bezier-sample.svg` and into `AtomicFile` during `SuiteSettings::set`, asserting each production caller refuses cleanly and leaves the original file byte-identical, and proving Stilus's SVG save produces byte-identical output. Done when: `SaveOver.StilusSvgSaveIsByteIdentical`, `SaveOver.ProductionStilusSaveRoutesThroughCoreSaveSeam`, and `SaveOver.ProductionSuiteSettingsRoutesThroughAtomicFileSeam` pass.
- [ ] Commit: `"core: suite save-over freeze check on isotone::core::Save"`

**Test checkpoint:** Unit test: `ctest --preset x64-release -R "SaveOver"` (and `x64-asan`, `arm64-release`, `arm64-asan`) exits 0 with all seven `SaveOver.*` cases passing (including production-caller failure-injection routing proofs for both Stilus Save and `SuiteSettings`); `pwsh scripts/check-all.ps1` exits 0. Cheaper substitute that fails: grepping for a class name instead of proving production callers route through the shared seams.

## Verification

- [ ] `pwsh scripts/check-all.ps1` exits 0 across every native preset, sanitizer lane, and Python TODO gate
- [ ] `ctest --preset x64-release -R "AppPaths|Log.CountsStructuredError|SuiteSettings|SingleInstance|UndoHistory|SaveOver"` (and `x64-asan`, `arm64-release`, `arm64-asan`) exits 0
- [ ] `native/tests/fixtures/save-over/` passes its freeze check on `isotone::core::Save`
- [ ] `python scripts/todo-graph.py validate` clean
