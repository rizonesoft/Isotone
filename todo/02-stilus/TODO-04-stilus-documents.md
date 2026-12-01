---
schema_version: 1
id: stilus-documents
domain: 02-stilus
status: draft
title: "TODO-04 -- Stilus Documents: Save, Fidelity, Export, and Recovery"
depends_on: []
frozen: true
track: N4
---

# TODO-04 -- Stilus Documents: Save, Fidelity, Export, and Recovery

> **Goal:** A Stilus user's drawing is safe and portable: Save and Save As validate serialized SVG before committing through `D01 T19 §1`'s seven-invariant `isotone::core::Save` so a corrupt export or crash never damages the file on disk; closing a changed document asks first; committed SVG fixtures round-trip with Inkscape goldens; native PNG, JPEG, and vector PDF exports render accurately off the UI thread; recent files and encrypted crash-recovery checkpoints protect unsaved work; and double-clicking an `.svg` opens it in the running Stilus instance.

> [!IMPORTANT]
> **Current state (verified 2026-12-01):** `native/stilus/` does not exist yet (`D02 T02 §1` creates the native skeleton). The two sample SVG fixtures carried from the Bezier prototype live under `native/tests/fixtures/stilus/svg/` (`bezier-sample.svg` and `test.svg`, moved by `D00 T03 §1`); no Inkscape goldens or Stilus save/export implementations exist yet.
<!-- claim: absent native/stilus/CMakeLists.txt -->
<!-- claim: exists native/tests/fixtures/stilus/svg/bezier-sample.svg -->
<!-- claim: exists native/tests/fixtures/stilus/svg/test.svg -->
<!-- claim: absent native/tests/fixtures/stilus/svg/goldens -->

## Inputs

- [`standards/shared.md`](../../standards/shared.md) -- atomic saves, autosave never over the user's file, refusal messages
- [`standards/stilus.md`](../../standards/stilus.md) -- SVG is the native format; Inkscape is the fidelity reference
- [`standards/testing.md`](../../standards/testing.md) -- fixtures, goldens, and format-fidelity proofs
- [`todo/README.md`](../README.md) -- the frozen-behavior rules this file's save and autosave sections join
- -> XREF: D01 T02 §5 -- proves the suite-wide save-over freeze check and Stilus SVG byte-identity on `D01 T19 §1`'s `isotone::core::Save`
- -> XREF: D02 T03 §5 -- the menu sweep that needs Close and the exports wired
- -> XREF: D02 T07 §1 -- the live-object contract whose fixtures extend §2's round trip; `D02 T07 §14` reuses §1's save and §5's recent files
- -> XREF: D02 T13 §14 -- the prepress PDF writer that extends §4's vector PDF export, keeping `PdfExporter.*` as a regression
- -> XREF: D02 T14 §1 -- SVG options that extend §2's fixtures; `D02 T14 §12`, `§15`, and `§16` extend §3's raster export
- -> XREF: D02 T16 §5 -- the preferences and welcome screen (`D02 T16 §7`) that drive §5's recent files and recovery

## Outcome

- Save and Save As validate serialized SVG before committing through `D01 T19 §1`'s `isotone::core::Save` (zero app-local atomic writer), and an interrupted or corrupt save leaves the previous file byte-identical and the document open and dirty.
- The title shows `Stilus - name.svg*` while dirty; New, Open, Close, and Exit on a dirty document ask Save, Don't Save, or Cancel.
- Committed SVG fixtures under `native/tests/fixtures/stilus/svg/` round-trip element by element with reproducible Inkscape-rendered goldens and independent first-import oracles.
- PNG and JPEG export render off the UI thread through `VectorRenderer` at a chosen scale and background; PDF export writes pure vector PDF with selectable text and one page per artboard.
- File, Open Recent lists the last 10 files; encrypted crash-recovery checkpoints protect dirty documents via `D01 T19 §3`-`§5` without touching the user's file.
- `Stilus.exe path.svg` opens the file, and a second launch hands the path to the running instance via `D01 T02 §3`.
- `todo/README.md` lists Stilus's save path and autosave in the frozen set.

**Adjacency:** list=applicable @ D02 T04 §5; document=applicable @ D02 T04 §4; settings=applicable @ D02 T04 §5; reporting=not-applicable (document info is the status strip's); notifications=applicable @ D02 T04 §3; permissions=applicable @ D02 T04 §1; audit=applicable @ D02 T04 §1; exchange=applicable @ D02 T04 §2; reverse=applicable @ D02 T04 §5

**Adjacency rationale:** Recent files are the list of documents (§5); PDF export is the carried document (§4); the autosave interval is a setting (§5); long exports show progress notifications (§3); read-only/locked targets are the permissions refusal case (§1); every save logs an audit line (§1); SVG is the exchange format (§2); crash recovery is the reverse of a crash (§5).

## Implementation Order

| Order | Section | Deliverable                                            | Depends On                                                          | Status |
| :---: | :-----: | ------------------------------------------------------ | ------------------------------------------------------------------- | :----: |
|   1   |   §1    | Atomic save on isotone::core::Save and dirty tracking  | D00 T07 §4, D01 T19 §1, D02 T02 §2, D01 T22 §2, D01 T25 §3          |  [ ]   |
|   2   |   §2    | SVG round-trip fidelity fixtures                       | D00 T07 §4, §1, D00 T03 §1, D02 T02 §2                              |  [ ]   |
|   3   |   §3    | PNG and JPEG export                                    | §2, D02 T03 §2, D01 T18 §1, D01 T22 §2, D01 T25 §3                  |  [ ]   |
|   4   |   §4    | PDF export                                             | §3, D01 T22 §2, D01 T25 §3                                          |  [ ]   |
|   5   |   §5    | Recent files, autosave, and crash recovery             | §1, D01 T02 §2, D01 T19 §3, D01 T19 §4, D01 T19 §5, D01 T22 §2, D01 T25 §3 |  [ ]   |
|   6   |   §6    | Open from the command line and the .svg association    | §1, D01 T02 §3, D01 T22 §2                                          |  [ ]   |

---

## 1. Atomic Save on isotone::core::Save and Dirty Tracking

Saving over a user's file is the most critical operation Stilus performs. Both Save and Save As serialize the `VectorDocument` via `SvgExporter`, validate the serialized SVG bytes through `SvgImporter` **before** committing (so a corrupt export never displaces a good original), commit through `D01 T19 §1`'s seven-invariant `isotone::core::Save` (building zero app-local atomic writer), and verify read-back. Dirty tracking and the unsaved-changes prompt protect every close path. This section adds Stilus's save path to the frozen set in `todo/README.md`.

**Exceed:** Pre-commit structural SVG validation paired with `D01 T19 §1`'s seven-invariant journaled `isotone::core::Save` guarantees neither a crash, power loss, nor a serialization defect can ever displace a good user SVG on disk (stronger than Illustrator's temp-rename save which lacks pre-commit structural validation and durable recovery journals, proved by `StilusSave.CorruptExportNeverDisplacesOriginal`).

**Freeze check:** Save and Save As serialize via `SvgExporter`, parse-validate full document semantic equality (element count, IDs, types, geometry and transforms within `1e-6`, paint/fill/stroke, text content) through `SvgImporter` before committing through `isotone::core::Save` (`D01 T19 §1`): temp file in target directory, flush of temp/journal/parent directory, non-replacing rename through held handles, and read-back verification; a failed pre-commit validation (including a dropped `transform`), interrupted write, read-only target, locked target, or full disk leaves the original byte-identical and the document open and dirty with a refusal message naming the file and reason. Fixture source: `native/tests/fixtures/stilus/save-over/` (created by this section).

**Fidelity:** Stilus main window title and unsaved-changes prompt -- the design named on the Design line below, per standards/design-contract.md; goldens under docs/captures/golden/stilus/main-window/, docs/captures/golden/stilus/save-prompt/.
**Design:** docs/design/components/WindowChrome/README.md, docs/design/components/Dialog/README.md, docs/design/components/Button/README.md -- states: all in spec -- themes: all four -- density: both
**Job:** a designer can save without risk and cannot lose unsaved work by closing. Consumer: the file on disk and the user.
**Treatment:** `SvgExporter` (`native/stilus/core/svg_exporter.h`/`.cpp`) serializes to a memory buffer, validates full semantic equality against `VectorDocument` via `SvgImporter` (element count, IDs, types, geometry and transforms within `1e-6`, fill/stroke, text) before calling `isotone::core::Save` (`D01 T19 §1`), and verifies read-back after commit; title shows `Stilus - <name>*` while dirty; three-button `isotone::ui` dialog ("Save changes to <name> before closing?" Save, Don't Save, Cancel) guards New, Open, Close, Exit, and window close. Cheaper substitute that fails the checkpoint: checking only element counts/IDs or replacing the target before validating the SVG.
**Chrome:** consume `isotone::ui` `Dialog`, `Button`, `WindowChrome`, and `isotone::core::Save` (`D01 T19 §1`).

**Needs:** Windows host (build/test)
**Requires:** display-session -- driving Save, Save As, and the unsaved-changes prompt and checking goldens needs an interactive desktop

- [ ] Implement `isotone::stilus::SvgExporter` in `native/stilus/core/svg_exporter.h`/`.cpp` and wire both Save and Save As through pre-commit full-semantic `SvgImporter` validation (element count, IDs, types, geometry/transforms within `1e-6`, fill/stroke, text) followed by `isotone::core::Save` (`D01 T19 §1`) with post-commit read-back; a validation or save failure shows `"Could not save <name>: <reason>. Your document is still open and has not been changed on disk."`, leaves the original bytes untouched, and keeps `is_dirty()` true. Done when: `StilusSave.PreCommitValidationAndSaveAsProductionPath`, `StilusSave.CorruptExportOrDroppedTransformNeverDisplacesOriginal`, `StilusSave.ReadOnlyLockedAndFullDiskRefuse`, and `StilusSave.PostCommitReadbackMismatchStaysDirty` pass.
- [ ] Wire dirty tracking to history save-point (`is_dirty()` clears on save and on undoing back to save point), bind title `Stilus - <name>*`, guard New/Open/Close/Exit/window-close with the three-button prompt, emit structured audit log lines (`Saved {path} ({bytes} bytes, {elapsed_ms} ms)` / `Save of {path} failed: {reason}`), and add "Stilus document save path" to the frozen set in `todo/README.md`. Done when: `StilusSave.DirtyTrackingAndPromptGuards` passes and `todo/README.md` names `D02 T04 §1`.
- [ ] Commit: `"stilus: atomic SVG save on isotone::core::Save with pre-commit validation and dirty tracking"`

**Test checkpoint:** Unit test, driven run with evidence, and golden render: `ctest --preset x64-release -R "StilusSave"` (and `x64-asan`, `arm64-release`, `arm64-asan`) exits 0 with all five `StilusSave.*` cases passing (mutating `SvgExporter` to drop `transform` on a transformed group is rejected by production Save and Save As before replacement, leaving the original SHA-256 unchanged and the document open and dirty); driven run via `D01 T22 §2` exercises Save and Save As over a read-only copy of `native/tests/fixtures/stilus/svg/bezier-sample.svg` and closes a dirty window showing the prompt (refusal log line quoted); WARP goldens match `docs/captures/golden/stilus/save-prompt/` (`D01 T25 §3`). Cheaper substitute that fails: validating only element counts/IDs or validating after replacing the target, which `CorruptExportOrDroppedTransformNeverDisplacesOriginal` catches.

## 2. SVG Round-Trip Fidelity Fixtures

SVG is Stilus's native format, so `SvgImporter` and `SvgExporter` owe a full format-fidelity proof against committed fixtures and reproducible Inkscape goldens.

**Exceed:** Automated Inkscape-oracle SVG round-trip + region-level render fidelity suite with independent first-import element oracles running on every native preset (catching silent SVG attribute or render drift before release, unlike ad-hoc visual spot checks).

**Fidelity:** no surface of its own (format fidelity fixture set and GoogleTest suite).
**Needs:** Windows host (build/test)

- [ ] Build the fixture set under `native/tests/fixtures/stilus/svg/`: keep `bezier-sample.svg` and `test.svg` with full provenance in `native/tests/fixtures/stilus/svg/README.md` (source, author, license, retained Illustrator 30.0 generator comment), add one small GPL-3.0 file per claimed feature (rect with rx, circle, ellipse, line, polyline, polygon, path with every command including arcs, group with transform, linear/radial gradients, text, data-URI image, `use`+`symbol`, `clipPath`, dashed stroke) plus one composed fixture combining nested transforms, inherited styles, gradient, clip path, and reused symbol. Done when: `README.md` records provenance for every fixture and `SvgRoundTrip` discovers fixtures from the folder failing on any missing golden or orphan golden.
- [ ] Add `native/tests/fixtures/stilus/svg/goldens/render.ps1` and `VERSION.txt` rendering every fixture deterministically with pinned Inkscape (`--export-type=png --export-dpi=96`, fixed size, opaque white background, known fonts) into `native/tests/fixtures/stilus/svg/goldens/`. Done when: re-running `render.ps1` reproduces every committed golden byte for byte.
- [ ] Add `SvgRoundTrip.*` (independent oracle asserting expected element count, types, ids, geometry within `1e-6`, gradient stops, dash patterns, clip refs, `use` targets, and embedded image bytes on first import, then export -> re-import -> element-by-element comparison; zero skips on claimed capabilities) and `SvgRenderFidelity.*` (comparing `VectorRenderer` output against Inkscape goldens within 0.5% pixels differing by > 8/255, plus strict named-region checks for thin-stroke, small-symbol, and clipping; failure writes exported SVG, actual render, and diff PNG under `build/test-results/`). Done when: `ctest --preset x64-release -R "SvgRoundTrip|SvgRenderFidelity"` passes all fixtures, deleting one gradient stop or dropping `transform` fails the corresponding fixture, and removing a clip fails its region check.
- [ ] Commit: `"stilus: prove SVG round trips and rendering against committed fixtures and Inkscape goldens"`

**Test checkpoint:** Format fidelity proof, input safety, and fuzzing: `ctest --preset x64-release -R "SvgRoundTrip|SvgRenderFidelity|fuzz.stilus_svg"` (and `x64-asan`, `arm64-release`, `arm64-asan`) exits 0 printing every fixture with zero skips on claimed capabilities (quoted); mutating `SvgExporter` to drop `transform` fails the group fixture and removing a gradient stop fails the gradient fixture (quoted, then restored). Cheaper substitute that fails: asserting only that the reopened SVG is non-empty.

## 3. PNG and JPEG Export

Off-UI-thread raster export rendering through `VectorRenderer` (`D02 T02 §2`) at 1x, 2x, 3x, or custom width with transparent or white background (JPEG always opaque), encoding PNG via Impossible SDK `png` part and JPEG via a registered GPL-3.0-compatible native library (`docs/dev/native-libraries.md` + `native/vcpkg.json` or SDK part), and writing through `isotone::core::Save` (`D01 T19 §1`).

**Exceed:** Live real-time file-size estimate and 1:1 zoomed quality preview inside the Export dialog rendered asynchronously off the UI thread, plus multi-threaded export faster than Illustrator on `bezier-sample.svg` at 2x (proved by `RasterExporter.TwoXExportBenchmark`).

**Fidelity:** Export raster dialog -- the design named on the Design line below, per standards/design-contract.md, and `docs/design/layout-maps/stilus.md`; goldens under docs/captures/golden/stilus/export-raster/.
**Design:** docs/design/components/Dialog/README.md, docs/design/components/NumberBox/README.md, docs/design/components/ComboBox/README.md, docs/design/components/Slider/README.md, docs/design/components/Checkbox/README.md, docs/design/components/Button/README.md -- states: all in spec -- themes: all four -- density: both
**Job:** a designer can export the document or selection as PNG or JPEG at chosen scale, background, and quality with progress and cancellation. Consumer: the exported image file.
**Treatment:** `File > Export > PNG/JPEG` opens `RasterExportDialog` (scale/width, background, JPEG quality 1 to 100, selection-only toggle, live file-size/quality preview, options persisted in `StilusSettings` under `stilus.export.raster.*`), renders on `D01 T18 §1` background task with progress notification and Cancel (no partial file left), writes via `isotone::core::Save`, and refuses read-only/locked targets leaving original byte-identical. Cheaper substitute that fails the checkpoint: screenshotting the visible zoomed canvas.
**Chrome:** consume `isotone::ui` dialog controls, `VectorRenderer`, `D01 T18 §1` tasks, and `isotone::core::Save`.

**Needs:** Windows host (build/test)
**Requires:** display-session -- driving `RasterExportDialog` and checking goldens needs an interactive desktop

- [ ] Add `isotone::stilus::RasterExporter` in `native/stilus/core/services/raster_exporter.h`/`.cpp` (registering any new native JPEG codec in `docs/dev/native-libraries.md` and `native/vcpkg.json` with `native-deps-lint.py` and `check-native-advisories.py` clean), rendering off the UI thread with cancellation, read-only/locked refusal (`"Could not export <name>: <reason>."`), and structured logging (`Exported {format} {path} ({width}x{height})`). Done when: `RasterExporter.MatchesInkscape192DpiGoldens`, `RasterExporter.CancelLeavesNoFile`, `RasterExporter.ReadOnlyTargetRefuses`, and `RasterExporter.TwoXExportBenchmark` pass.
- [ ] Add `RasterExportDialog` conforming to `docs/design/layout-maps/stilus.md` with live size/quality preview and `StilusSettings` persistence (`stilus.export.raster.*`), wire `ExportPng` and `ExportJpeg` in `CommandRegistry`, and update `docs/user/stilus/`. Done when: options survive restart, WARP golden matches `docs/captures/golden/stilus/export-raster/` (`D01 T25 §3`), and user guide documents every option.
- [ ] Commit: `"stilus: native off-thread PNG and JPEG export"`

**Test checkpoint:** Unit test, driven run with evidence, and golden render: `ctest --preset x64-release -R "RasterExporter"` (and `x64-asan`, `arm64-release`, `arm64-asan`) exits 0 including 192 DPI Inkscape golden comparisons and `TwoXExportBenchmark` (quoted); driven run via `D01 T22 §2` exports `bezier-sample.svg` at 2x verifying exact 2x PNG header dimensions and transparent background; WARP golden matches `docs/captures/golden/stilus/export-raster/` (`D01 T25 §3`). Cheaper substitute that fails: exporting the zoomed viewport bitmap.

## 4. PDF Export

Pure vector PDF export (`isotone::stilus::PdfExporter`) writing one page per artboard (at 1 px = 0.75 pt) with native vector path operators, selectable text objects with embedded font subsets, and Title/Creator metadata, through `isotone::core::Save` (`D01 T19 §1`). `D02 T13 §14` later extends this writer with spot colors, separations, and PDF/X while keeping `PdfExporter.*` as a regression.

**Exceed:** Sub-50 ms pure-vector PDF generation with zero rasterization of vector paths or text and built-in pre-commit verification of page boxes and text objects (proved by `PdfExporter.PureVectorUnder50Ms`).

**Fidelity:** Export PDF dialog -- the design named on the Design line below, per standards/design-contract.md, and `docs/design/layout-maps/stilus.md`; goldens under docs/captures/golden/stilus/export-pdf/.
**Design:** docs/design/components/Dialog/README.md, docs/design/components/ComboBox/README.md, docs/design/components/Checkbox/README.md, docs/design/components/Button/README.md -- states: all in spec -- themes: all four -- density: both
**Job:** a designer can export a multi-artboard document as crisp, selectable-text vector PDF. Consumer: the PDF file and downstream viewers/printers.
**Treatment:** `PdfExporter` writes PDF 1.7 vector content streams (paths as `m/l/c/f/S`, text as `BT/Tj/ET` with embedded subsetted fonts, one page per artboard or document bounds, Title/Creator metadata) via `isotone::core::Save` with cancellation and read-only/locked refusal (`"Could not export <name>: <reason>."`); `PdfExportDialog` selects all or current artboard. Cheaper substitute that fails the checkpoint: wrapping a raster PNG inside a PDF.
**Chrome:** consume `isotone::ui` dialog controls and `isotone::core::Save`.

**Needs:** Windows host (build/test)
**Requires:** display-session -- driving `PdfExportDialog` and checking goldens needs an interactive desktop

- [ ] Add `isotone::stilus::PdfExporter` (`native/stilus/core/services/pdf_exporter.h`/`.cpp`) writing pure vector PDF with one page per artboard, selectable text objects, Title/Creator metadata, cancellation (no partial file), read-only/locked refusal leaving original byte-identical, and structured logging (`Exported PDF {path} ({pages} pages)`). Done when: `PdfExporter.ContainsSelectableTextAndExactPageBoxes`, `PdfExporter.TwoArtboardsExportTwoPages`, `PdfExporter.ReadOnlyRefusesAndCancelWritesNothing`, and `PdfExporter.PureVectorUnder50Ms` pass.
- [ ] Add `PdfExportDialog` conforming to `docs/design/layout-maps/stilus.md`, wire `ExportPdf` in `CommandRegistry`, and update `docs/user/stilus/`. Done when: WARP golden matches `docs/captures/golden/stilus/export-pdf/` (`D01 T25 §3`) and user guide documents PDF export.
- [ ] Commit: `"stilus: pure vector PDF export with one page per artboard"`

**Test checkpoint:** Unit test, driven run with evidence, and golden render: `ctest --preset x64-release -R "PdfExporter"` (and `x64-asan`, `arm64-release`, `arm64-asan`) exits 0 verifying decompressed PDF text objects, artboard page sizes, refusal/cancel safety, and `< 50 ms` speed (quoted); driven run via `D01 T22 §2` exports a multi-artboard document cleanly; WARP golden matches `docs/captures/golden/stilus/export-pdf/` (`D01 T25 §3`). Cheaper substitute that fails: rasterizing pages into PDF images, which the content-stream text assertion catches.

## 5. Recent Files, Autosave, and Crash Recovery

Recent files (`stilus.recent_files`, max 10) and encrypted crash-recovery checkpoints built directly on `D01 T19 §3`-`§5` (`SecondaryStore` AES-GCM encrypted checkpoints, retirement, and startup recovery) and `StilusSettings` (`stilus.autosave.interval_minutes`, default 2), never writing over the user's original file. Joins the frozen set in `todo/README.md`.

**Exceed:** AES-GCM encrypted crash-recovery checkpoints via `D01 T19 §3` that keep zero plaintext artwork on disk in recovery folders and recover cleanly within 200 ms on restart without ever touching the user's original SVG (beating unencrypted temp-file autosave systems, proved by `StilusRecovery.EncryptedCheckpointAndFastRestart`).

**Freeze check:** Autosave writes encrypted checkpoints only under `AppFolders::recovery()` via `D01 T19 §3`-`§4`, never to the user's document path; a checkpoint is retired after a successful save, a clean close with "Don't Save" (after pending checkpoint writes finish or are cancelled, per `D01 T19 §4`), or an explicit Discard in the recovery dialog; killing the process mid-checkpoint leaves the previous checkpoint recoverable and the original file byte-identical. Fixture source: `native/tests/fixtures/stilus/save-over/`.

**Fidelity:** File, Open Recent submenu and Recovery dialog -- the design named on the Design line below, per standards/design-contract.md, and `docs/design/layout-maps/stilus.md`; goldens under docs/captures/golden/stilus/main-window/, docs/captures/golden/stilus/recovery/.
**Design:** docs/design/components/Menu/README.md, docs/design/components/Dialog/README.md, docs/design/components/ListTree/README.md, docs/design/components/Button/README.md -- states: all in spec -- themes: all four -- density: both
**Job:** a designer can reopen recent drawings in two clicks and recover unsaved work safely after a crash. Consumer: the user and the recovery dialog.
**Treatment:** `File > Open Recent` lists up to 10 paths (missing paths shown disabled with "(not found)" and removable, plus Clear Recent) stored in `StilusSettings`; `AutosaveService` writes encrypted checkpoints of dirty documents on `stilus.autosave.interval_minutes` (0 disables) via `D01 T19 §3`-`§4`; startup recovery dialog lists drafts (name, time, size) with Recover, Discard, and Later; adds "Stilus autosave and recovery" to the frozen set in `todo/README.md`. Cheaper substitute that fails the checkpoint: autosaving over the user's document path or storing plaintext drafts.
**Chrome:** consume `isotone::core::AppFolders`, `StilusSettings`, `D01 T19 §3`-`§5`, and `isotone::ui` dialog/menu controls.

**Needs:** Windows host (build/test)
**Requires:** display-session -- the kill-and-recover drive and golden checks need an interactive desktop

- -> XREF: D00 T02 §9 -- superseded C# test app-data isolation row (kept as history; native test root isolation comes from `D01 T27 §1`)
- [ ] Implement `RecentFilesService` (`stilus.recent_files`, max 10, missing-file handling, Clear Recent) and `AutosaveService` over `D01 T19 §3`-`§4` (`SecondaryStore` encrypted checkpoints, `stilus.autosave.interval_minutes` default 2, retiring checkpoints on successful save, clean close with "Don't Save" after cancelling/completing in-flight writes, or explicit Discard, Debug log per checkpoint, Information log per recovery action) and add "Stilus autosave and recovery" to `todo/README.md`. Done when: `RecentFiles.OrderingCapAndMissingFiles`, `StilusRecovery.EncryptedCheckpointAndFastRestart`, `StilusRecovery.CleanDocumentSkippedAndRetiredAfterSave`, and `StilusRecovery.DontSaveCloseRetiresCheckpointAndRestartOffersNoDraft` pass.
- [ ] Add `RecoveryDialog` conforming to `docs/design/layout-maps/stilus.md` shown on startup when unretired crash checkpoints exist; prove kill-and-restart recovery with original file SHA-256 unchanged. Done when: driven kill-and-restart run offers the draft, Recover restores the drawn shape dirty/untitled-with-original-name, and WARP golden matches `docs/captures/golden/stilus/recovery/` (`D01 T25 §3`).
- [ ] Commit: `"stilus: recent files, encrypted autosave checkpoints, and crash recovery"`

**Test checkpoint:** Unit test, driven run with evidence, and golden render: `ctest --preset x64-release -R "RecentFiles|StilusRecovery"` (and `x64-asan`, `arm64-release`, `arm64-asan`) exits 0 confirming zero plaintext on disk and `< 200 ms` recovery; driven run via `D01 T22 §2` draws a shape, waits for the checkpoint log line, terminates `Stilus.exe`, restarts, recovers the shape, and verifies the original file's SHA-256 is unchanged (quoted); WARP golden matches `docs/captures/golden/stilus/recovery/` (`D01 T25 §3`). Cheaper substitute that fails: autosaving onto the document path or writing unencrypted drafts.

## 6. Open from the Command Line and the .svg Association

`Stilus.exe <path.svg>` opens valid `.svg` arguments directly, forwards second-launch paths to the running instance via `D01 T02 §3`'s `isotone::core::SingleInstance` over Impossible SDK IPC, and refuses missing, locked, corrupt, or non-SVG files cleanly without touching the active document.

**Exceed:** Sub-50 ms Explorer double-click hand-off to a running Stilus instance over Impossible SDK IPC with full input validation before touching the open canvas (proved by `StartupArguments.ForwardingLatencyUnder50Ms`).

**Fidelity:** no surface of its own (CLI startup, IPC forwarding, and open refusal path).
**Needs:** Windows host (build/test)
**Requires:** display-session -- the driven second-launch forwarding run needs an interactive desktop

- [ ] Wire `Stilus.exe` command-line argument handling and `isotone::core::SingleInstance` (`D01 T02 §3`): open the first valid `.svg` (listing extra paths with `D02 T06 §7` until document tabs exist), forward second-launch paths to the running window (activating it and prompting if dirty), and refuse missing, locked, truncated, or non-SVG files (both CLI and `File > Open`) with `"Stilus cannot open <path>: <reason>."` and a Warning log line leaving the current document untouched. Done when: `StartupArguments.FiltersAndForwardsPaths`, `StartupArguments.ForwardingLatencyUnder50Ms`, and `OpenFailure.TruncatedLockedAndDisguisedPngRefused` pass.
- [ ] Commit: `"stilus: open SVG files from CLI and single-instance association forwarding"`

**Test checkpoint:** Unit test and driven run with evidence: `ctest --preset x64-release -R "StartupArguments|OpenFailure"` (and `x64-asan`, `arm64-release`, `arm64-asan`) exits 0 including `< 50 ms` forwarding latency (quoted); driven run via `D01 T22 §2` launches `Stilus.exe`, launches it a second time with `native/tests/fixtures/stilus/svg/bezier-sample.svg`, verifies exactly one `Stilus` process remains and the file opened (log line quoted), and verifies a `.txt` path shows the refusal message without disturbing the open document. Cheaper substitute that fails: spawning a second process per file or silently swallowing malformed inputs.

## Verification

- [ ] `pwsh scripts/check-all.ps1` exits 0 across every native preset, sanitizer lane, and Python TODO gate
- [ ] `ctest --preset x64-release -R "StilusSave|SvgRoundTrip|SvgRenderFidelity|RasterExporter|PdfExporter|RecentFiles|StilusRecovery|StartupArguments|OpenFailure"` exits 0
- [ ] The freeze checks of §1 and §5 pass on the committed fixtures
- [ ] `todo/README.md` lists both frozen behaviors
- [ ] `python scripts/todo-graph.py validate` clean
