# Isotone -- Implementation Plan to 100%

The order to run every section in, from today to independently distributed releases of Stilus, Gesso, and Albumen and the first Isotone Graphics Suite bundle.

> **Progress:** **49 of 876 sections complete (6%).** 876 sections (8 discovered); backlog 49 entries. Derived from the Implementation Order tables by `python scripts/todo-graph.py plan --sync` -- never edited by hand.
>
> **Plan/graph parity.** Every numbered TODO section, open or shipped, appears in exactly one phase table row. `plan --check` enforces missing, unknown, duplicate, and status parity. Read live totals from the generated Progress line above and `python scripts/todo-graph.py query stats`; never repeat a fixed denominator in prose.

Seeded 2026-09-26 from the imported Bezier and Imago code (now Stilus and Gesso), their legacy roadmaps (kept in [`../docs/legacy/`](../docs/legacy/README.md)), the Photon planning notes (now Isotone), and the operator's decisions recorded in [`../AGENTS.md`](../AGENTS.md).

**How to use this.** The front door is the `process-plan` skill. It audits, then runs `process-phase` on the first phase that has a ready row, then the next ready phase after that closeout or park. One row is `process-todo-section` then `review-todo-section`. Do not invent a side loop.

**Copy a row and paste it.** The skills resolve a reference from whatever shape it arrives in, so this is a complete instruction:

```
process todo section: | [ ] | `D00 T01 §1` | Wire the TODO gate into every clone | 4 |
```

> [!IMPORTANT]
> **The boxes are derived. Never tick one by hand.**
>
> They are a projection of each TODO's Implementation Order table, and those flip in exactly one place: `review-todo-section`, after a `Verified:` stamp exists.
>
> ```bash
> python scripts/todo-graph.py plan --sync     # rewrite the boxes, then re-align every table
> python scripts/todo-graph.py plan --check    # fail if they have gone stale
> ```

**Nothing is capped, and nothing is left behind.** Sections the operator asks for are never capped, and since 2026-09-27 neither is campaign discovery nor the backlog (operator decision: "the cap is worrying me, because I'm worried features will be left behind."; [`budget.json`](./budget.json) records it). A section a campaign files on its own carries an `**Origin:** discovered run=<run id> <YYYY-MM-DD>` line so its provenance can be reported. Discovered work that fails the admission test in [`README.md`](./README.md) ("The budget and the backlog") goes to [`backlog.md`](./backlog.md), which is not in this plan and never runnable; an entry leaves it only by promotion, by a merge that keeps its key, or with the operator's recorded words, and every release section reviews the backlog for its app before it stamps. The Progress line above reports the section count, how many were discovered, and the backlog's entry count.

**How phases are authored.** A phase is a `### Phase <N> -- <Title>` heading, one paragraph on why it runs where it does, and one table. Every section in the tree sits in exactly one phase row; a new TODO file places each of its sections here in the commit that authors it. A section's phase is never earlier than the phase of anything it depends on, and within a phase rows run in dependency order. The format is specified in [`README.md`](./README.md) under "The implementation plan: phases and rows".

---

## The acceptance bar

The finished suite is **three standalone creative applications that behave like one product**: each built by one command from a clean checkout, checked by the same gates, installed by its own installer on a machine that has never seen .NET, versioned and released on its own tag, logging every action that changes a document or a setting, undoing every edit, saving atomically, recovering after a crash, opening and saving its formats with proven fidelity, looking and behaving like its siblings through one theme and one set of shared controls, reachable by keyboard and screen reader, and never needing another Isotone app at runtime. Albumen additionally never writes an original image unless the user opts in, and takes a verified backup by default before any in-place write. The count of sections is deliberately not repeated here: read it from `query stats`.

<!-- no-align -->

| Aim | Owned by |
| --- | --- |
| Every clone refuses a broken plan | `D00 T01 §1` (hook) · `D00 T01 §5` (CI read back) |
| Operator-only work never stalls a runner | `D00 T01 §2` · `D99 T01 §1`-`§10` |
| The review panel works before the first stamp | `D00 T01 §4` |
| No quarantined test, no excused warning | `D00 T05 §3` · `D00 T02 §2` |
| No dependency without a reason and a license | `D00 T02 §4` · `D00 T04 §1` · `D00 T04 §2` · `D02 T02 §2` · `D03 T04 §1` · `D04 T01 §3` · `D01 T04 §1` · `D02 T10 §1` · `D02 T13 §14` · `D02 T14 §2` · `D02 T14 §6` · `D02 T14 §10` · `D03 T15 §5` · `D03 T17 §5` · `D03 T17 §6` · `D03 T17 §7` · `D03 T12 §4` · `D01 T08 §2` · `D01 T09 §1` · `D02 T18 §1` · `D02 T13 §17` · `D03 T14 §13` · `D04 T10 §2` · `D04 T08 §6` · `D04 T08 §7` · `D04 T13 §4` · `D04 T07 §7` · `D04 T12 §8` · `D04 T12 §9` · `D04 T12 §11` · `D00 T03 §3` · `D01 T10 §4` · `D01 T10 §5` · `D01 T10 §6` · `D01 T11 §1` · `D01 T11 §2` · `D01 T12 §1` · `D01 T12 §2` · `D04 T13 §9` · `D04 T13 §10` · `D04 T13 §11` |
| Every surface implements the design 1:1 and is held to it by gates | `D00 T01 §9` (Design line, design-lint, reference renders) · `D01 T25 §1`-`§3` (the goldens environment, compare and approve, repeatability) · `D01 T01 §9` (per-control goldens) · `D00 T03 §2` (before record) |
| The apps carry their own names | `D00 T03 §3` · `D00 T07 §4` (the Stilus native skeleton) · `D00 T07 §16` (the Gesso native skeleton) |
| One composition root per app, logging to disk | `D01 T02 §1` · `D00 T07 §4` (the Stilus native skeleton) · `D00 T07 §16` (the Gesso native skeleton) · `D04 T01 §2` |
| Shared once, never copied | `D01 T01 §1`-`§4` (Isotone.UI) · `D01 T02 §1`-`§5` (`isotone::core`) · `D01 T03 §1` · `D01 T04 §1` · `D01 T05 §1` · `D01 T06 §1` · `D01 T07 §1` · `D03 T16 §1` · `D03 T16 §5` · `D03 T17 §2` · `D03 T18 §6` · `D01 T08 §1` · `D01 T09 §1` · `D03 T10 §6` · `D03 T13 §3` · `D04 T13 §1` · `D04 T13 §6` · `D04 T09 §16` · `D04 T10 §7` · `D04 T10 §8` · `D04 T12 §6` · `D01 T07 §9` · `D01 T10 §1` · `D01 T10 §4` · `D01 T10 §9` · `D01 T11 §1` · `D01 T12 §1` · `D01 T07 §10` · `D04 T13 §9` |
| Every edit has a reverse | `D02 T03 §1` · `D02 T03 §4` · `D01 T02 §4` · `D03 T03 §2` · `D04 T02 §1` · `D04 T05 §6` · `D04 T11 §3` · `D01 T10 §1` · `D01 T10 §4` |
| Saves never damage the user's file | `D01 T19 §1`-`§2` · `D01 T19 §6` · `D02 T04 §1` · `D01 T02 §5` · `D03 T04 §2` |
| A crash loses nothing | `D01 T19 §3`-`§6` · `D01 T26 §1`-`§2` · `D02 T04 §5` · `D03 T04 §6` |
| Formats are proven, not assumed | `D02 T04 §2` · `D03 T02 §4` · `D03 T04 §2`-`§5` · `D04 T01 §4` · `D04 T02 §2` · `D02 T14 §2` · `D02 T14 §6` · `D02 T14 §12` · `D03 T17 §2` · `D03 T17 §4` · `D03 T17 §5` · `D03 T17 §6` · `D01 T08 §1` · `D02 T18 §8` · `D04 T13 §1` · `D04 T13 §2` · `D04 T13 §3` · `D04 T13 §4` · `D04 T13 §6` · `D04 T13 §7` · `D04 T13 §8` · `D04 T08 §9` · `D01 T11 §3` · `D03 T23 §5` · `D04 T13 §9` · `D04 T13 §10` · `D04 T13 §11` · `D04 T13 §12` |
| No menu item silently does nothing | `D02 T03 §5` · `D03 T06 §2` |
| A user of the reference program finds every menu, tool, panel, and button where they expect it (operator requests 2026-10-22) | `D01 T13 §1` · `D02 T03 §6` · `D03 T06 §4` · `D04 T01 §12` |
| Originals are never written unless the user opts in; a verified backup is taken by default | `D04 T01 §6` · `D04 T01 §11` · `D04 T02 §1` · `D04 T11 §1` · `D04 T08 §9` · `D04 T14 §10` · `D04 T04 §11` · `D04 T04 §16` · `D04 T05 §6` · `D04 T08 §8` · `D04 T09 §17` · `D04 T16 §5` · `D04 T17 §1` · `D04 T17 §3` |
| It looks like one suite | `standards/design-contract.md`, `standards/ui.md`, and `docs/design/` · `D00 T01 §9` · `D01 T01 §9` · `D01 T01 §3` · `D01 T01 §5` · `D01 T01 §6` · `D01 T01 §7` · `D01 T01 §8` |
| It works without a mouse or eyes | `D02 T06 §17` · `D03 T07 §16` · `D04 T02 §9` |
| Each app ships alone, proven on a clean machine | `D05 T01 §1` · `D02 T05 §4` · `D03 T06 §3` · `D04 T02 §8` · `D04 T15 §10` · `D02 T17 §12` · `D03 T21 §15` · `D04 T15 §14` |
| The suite ships together without re-versioning | `D05 T01 §6` · `D05 T01 §7` |
| Users can learn it | `D06 T01 §1`-`§4` |
| Stilus covers every CorelDRAW and Illustrator capability in the parity catalog | `D00 T01 §6` (the catalog gate) · `D02 T17 §1`-`§10` (each release reconciles its phase) · `D02 T17 §12` (automation, after the first release) |
| Stilus opens and saves Illustrator and CorelDRAW files | `D02 T14 §3` · `D02 T14 §4` · `D02 T14 §5` · `D02 T14 §6` · `D02 T14 §7` · `D02 T14 §8` |
| Print and PDF output are prepress-grade | `D02 T13 §5` · `D02 T13 §7` · `D02 T13 §14` · `D02 T13 §15` |
| AI results are editable, undoable, and reproducible | `D01 T05 §3` · `D02 T15 §1` · `D02 T15 §2` · `D02 T15 §6` · `D03 T19 §1` · `D03 T19 §2` · `D04 T10 §1` · `D04 T10 §4` · `D04 T10 §7` · `D01 T12 §1` · `D03 T19 §16` |
| Nothing leaves the machine without an explicit user action | `D01 T05 §2` · `D01 T05 §4` · `D03 T19 §1` · `D04 T10 §1` · `D04 T08 §6` · `D01 T10 §6` · `D01 T12 §2` |
| Gesso covers every Photoshop, Affinity Photo, and GIMP capability in its parity catalog | `D00 T01 §7` (the catalog gate) · `D03 T21 §1`-`§12` (each release reconciles its phase) · `D03 T21 §13`-`§15` (automation, video and animation, and on-device models after the first release) |
| Gesso round-trips Photoshop documents: PSD and PSB open and save with layers, masks, adjustments, styles, text, and smart objects live | `D03 T17 §2` · `D03 T17 §13` · `D03 T17 §3` |
| Gesso opens and saves GIMP's XCF | `D03 T17 §4` · `D03 T17 §14` |
| Editing stays non-destructive: adjustment layers, smart and live filters, masks, and linked content never overwrite pixels until the user applies | `D03 T08 §1` · `D03 T09 §3` · `D03 T09 §9` · `D03 T11 §1` · `D03 T14 §1` |
| AI results in Gesso are new layers and masks, undoable, and reproducible | `D03 T19 §1` · `D03 T19 §2` · `D03 T19 §3` · `D03 T19 §6` |
| Albumen covers every Lightroom Classic, ACDSee Photo Studio Ultimate, and IrfanView capability in its parity catalog | `D00 T01 §8` (the catalog gate) · `D04 T15 §1`-`§10` (each release reconciles its phase) · `D04 T15 §11`-`§14` (automation, video and audio, on-device models, and the remaining formats after the first release) |
| Any image opens instantly: the Albumen Viewer paints its first pixel within its recorded startup budgets (cold, warm, hand-off, and next image) and can be the Windows default viewer for every format Albumen reads | `D04 T04 §1` · `D04 T04 §2` · `D04 T04 §3` · `D04 T04 §17` · `D04 T13 §1` |
| Any folder can be browsed without importing it, listed and indexed in the background within its recorded budgets | `D04 T05 §1` · `D04 T05 §2` · `D04 T05 §4` |
| Batch tools are core: rename, convert, resize, edit, develop, and export run with a dry run first and write new files unless the user opted in | `D04 T11 §1` · `D04 T11 §3` · `D04 T11 §4` · `D04 T11 §7` · `D04 T11 §9` · `D04 T11 §10` |
| Faces are detected only on an explicit send with a preview and recorded provenance, and named by hand | `D04 T10 §2` · `D04 T10 §3` |
| Recorded actions and scripts replay as one undo step and never run untrusted code or open a listener silently | `D01 T10 §1` · `D01 T10 §4` · `D01 T10 §6` · `D01 T10 §7` |
| A GPU path produces the CPU path's pixels within 1/255 and falls back cleanly without a device | `D03 T02 §5` · `D01 T07 §10` · `D01 T07 §11` · `D01 T07 §12` |
| Optional external tools (Ghostscript, FFmpeg, GDAL) are never bundled, and what needs them is disabled and explained when they are absent | `D04 T13 §4` · `D01 T11 §1` · `D04 T13 §11` |

---

## Where the project stands

Nothing in this plan has been built, but the tree is not empty.

**Stilus** (imported from Bezier with history under `src/Stilus/`, still named `Bezier.*`) is a working WPF vector editor: a SkiaSharp canvas, SVG import and export, select, pen, shape, text, zoom, and pan tools, an undo history, and 968 test methods. Measured on 2026-09-26, it is also mostly unwired: 25 of 31 Core services are referenced only by tests, 26 Object and Path menu commands only set status text, resize and rotate are not undoable, the composition root registers one type, it never writes a log file, and it builds with 334 warnings excused. Its legacy roadmap claims about 420 items done; many of those are code nobody can reach.

**Gesso** (imported under `src/Gesso/`) has a sound core model (layers, masks, selections, tiles, color, history) with 41 test methods, a WPF shell still built on WPF-UI, a document service that pretends, and no rendering, tools, or codecs. A local branch carries a December 2025 snapshot with a canvas, ruler, and a WPF-UI-free main window that `D03 T01 §2` ports.

**Albumen** has no code; it is planned in full in `todo/04-albumen/`.

**Albumen parity** is planned, not built: on 2026-09-27 the operator decided Albumen gets the features of Lightroom Classic, ACDSee Photo Studio Ultimate, and IrfanView ("Now Lumen. I want features from Lightroom, but I've alwyas been loving ACDSee photo manager and IrfanView"), with three pillars: a fast default image viewer, browsing without importing, and batch tools as core Albumen features. The catalog in [`../docs/parity/albumen-parity.md`](../docs/parity/albumen-parity.md) routes each of their 8,919 inventory rows (Lightroom Classic 15.5.1, ACDSee Photo Studio Ultimate 2027, IrfanView 4.76) to a section, a backlog entry, an exclusion, or another app (ACDSee's layered Edit mode to named Gesso rows), and Phases 30 to 39 run the sections between Albumen 0.1.0 and distribution. Originals stay safe by default with the operator's opt-in writes ("Safe by default, opt-in writes"); tethered capture (B-048), self-running slideshow executables and screen savers (B-049), and an Explorer preview handler (B-051) wait in the backlog.

**Stilus parity** is planned, not built: on 2026-09-26 the operator decided Stilus gets every CorelDRAW and every Illustrator feature, the catalog in [`../docs/parity/stilus-parity.md`](../docs/parity/stilus-parity.md) routes each of their 4,335 inventory rows to a section, a backlog entry, an exclusion, or another app, and Phases 4 to 13 run the sections between Stilus 0.1.0 and Gesso's foundation.

**Gesso parity** is planned, not built: the same day the operator decided Gesso gets every Photoshop feature and those of at least two other popular raster editors, chosen as Affinity Photo (Affinity 3.3) and GIMP 3.2.6; the catalog in [`../docs/parity/gesso-parity.md`](../docs/parity/gesso-parity.md) routes each of their 10,829 inventory rows to a section, a backlog entry, an exclusion, or another app, and Phases 16 to 27 run the sections between Gesso 0.1.0 and Albumen's foundation. Scripting, macros, batch processing, video, and animation run after the first release, in Phases 48 and 49, with scripting and macros as one suite-wide system.

**After the first release** is planned, not built: on 2026-09-27 the operator worried "features will be left behind" and chose to plan the work once deferred to after the first release as real sections rather than backlog entries. Phases 48 to 51 run it after the suite bundle and the shared-decoder imports: suite automation (actions, C# scripting, the automation and MCP servers, extensions, the command line, and batch with droplets), video and audio with frame animation, on-device models beside the OpenRouter default with the GPU develop path, and Albumen's remaining formats (SWF, an optional user-installed GDAL for ECW, MrSID, JPM, and MRC, and clean-room analysis of four undocumented layered formats), each phase ending in app releases and the last in `isotone-v1.1.0`; Albumen's CAD and plotter drawings land earlier, in Phase 30, on Stilus's readers moved to `Isotone.Core`.

**The workspace** has a pinned SDK, one solution, one build configuration, scripts, installers, and CI workflows written on 2026-09-26, committed and running green on GitHub since that day (the first recorded runs are `D00 T01 §5`'s to cite).

Every open section is in scope and appears in exactly one phase. A dependency may park a row; it does not remove it. Completion-first: a row flips only whole, and debt always names its collector.

---

## Prerequisites

**These are not sections. They are things that must be true before certain sections can start.**

### 1. A Windows host with the pinned SDK

Everything builds and runs on Windows only. `pwsh tools/provision.ps1` installs the SDK `global.json` pins and Inno Setup, and wires the commit hook.

### 2. An interactive desktop session

Every section that launches an app, drives a surface, or takes a capture carries `**Requires:** display-session`. A runner without one (a service session, CI, WSL) skips those rows and takes the next runnable one.

### 3. A clean Windows machine

The clean-machine procedure (`D05 T01 §1`) and each app release need a Windows machine with no .NET SDK or runtime. Windows Sandbox or a VM snapshot is sufficient. Rows that need it carry `**Needs:** Clean Windows machine (no .NET SDK)`.

### 4. Reference implementations for fidelity goldens

Inkscape (SVG), GIMP or libvips (raster and blend modes), and LibRaw's `dcraw_emu` or darktable (RAW) produce the goldens the fidelity proofs compare against, each with its version recorded beside the fixtures. Install them on the machine that generates goldens.

### 5. A code-signing certificate

There is none. `D05 T01 §2` carries `**Needs:** Signing certificate (release)` and waits; the operator obtains one through `D99 T01 §3`. Releases ship unsigned until then, and the install guide says so.

### 6. The operator's GitHub session

Repository settings and branch protection (`D99 T01 §1`, `§2`) need the owner's logged-in browser. The agent's `gh` credentials push, tag, and create releases; the one repository setting they changed is the Actions permission to open pull requests, at the operator's request on 2026-10-21 for the daily pins workflow (recorded in `D99 T01 §2`).

### 7. The download storage and the product page

Binaries ship only from rizonesoft.com, through S3-compatible storage behind `download.rizonesoft.com` (operator decision 2026-09-27); GitHub releases carry notes, checksums, and links, never the files. `release.yml` refuses a tag release until the four `ISOTONE_DL_S3_*` secrets exist, which the operator provides through `D99 T01 §8`; the first release, `D02 T05 §4`, depends on that row. A draft dry run works without them and skips the upload with a notice (it was `D00 T02 §7`, which lapsed with the C# release path on 2026-11-12; the native pipeline's dry run is re-planned by `D00 T07 §5`). The product page is one value, `ISOTONE_SITE_URL` (default `https://www.rizonesoft.com/`), decided through `D99 T01 §9`.

### 8. Ownership

The copyright holder is Rizonetech (Pty) Ltd and Rizonesoft is its brand; the repository says so, and the signed assignment from Derick Payne (`D99 T01 §6`), the trademark clearance and filing (`D99 T01 §7`), and the contributor agreement decision (`D99 T01 §10`, before any outside pull request is merged) are the operator's legal steps.

---

## The phases

### Phase 0 -- Workspace spine: gates, CI, import debt, and baselines

Nothing in this plan can be proven until the gates run on every clone and every push, so this phase wires the commit hook, marks operator-only rows, raises the claims ratchet, proves the review panel, and reads back the first green CI runs. It also retires the import debt that belongs to the workspace (the test quarantine, Gesso's excused diagnostics, unused packages, the assertion library's license), records before captures of the imported apps (a record of the legacy look, never a fidelity source), lands the design contract gates (the `**Design:**` line and its shrink-only baseline, design-lint over the UI sources, the design reference renders; operator decisions 2026-09-27) so every later UI section is held to `docs/design/`, and dry-runs the release pipeline as a draft release that is deleted after inspection (operator decision 2026-09-27). Since the operator moved the suite to C++ (2026-10-22) and approved the native stack spec (2026-10-23), this phase also lays the native spine (`D00 T05`: the pinned toolchain, the CMake presets and vcpkg baseline, the C++ gates, native CI for x64 and ARM64, fuzzing, and the proof standard for C++) and writes the C++ standard, the dependency register, the benchmark harness, and the advisory job (`D00 T04`, rewritten in place from the 2026-09-30 native-code policy). The C#-era rows here are parked until the native re-plan reaches them (`docs/plans/2026-10-23-native-replan.md`). Every row here is ready on day one or depends only on another row here.

|  ✔  | Section       | Deliverable                                                                              | Items |
| :-: | ------------- | ---------------------------------------------------------------------------------------- | :---: |
| [x] | `D00 T01 §1`  | Wire the TODO gate into every clone                                                      |   4   |
| [x] | `D00 T01 §2`  | The operator requirement for manual rows                                                 |   6   |
| [x] | `D00 T01 §11` | The manual-row invariant                                                                 |   5   |
| [x] | `D00 T01 §3`  | Raise the claims coverage floor                                                          |   3   |
| [x] | `D00 T01 §4`  | Prove the review panel end to end                                                        |   7   |
| [x] | `D00 T01 §6`  | The parity catalog validator                                                             |  22   |
| [x] | `D00 T01 §12` | Merge dependency PRs at section boundaries                                               |  10   |
| [x] | `D00 T01 §15` | Unattended merges read main's CI back                                                    |   4   |
| [x] | `D00 T01 §13` | Run-guard robustness                                                                     |   8   |
| [x] | `D00 T01 §14` | Retire the unused verify-agent-tiers.mjs                                                 |   5   |
| [x] | `D00 T01 §16` | Unattended merger health                                                                 |   9   |
| [x] | `D00 T01 §17` | Time the guard's deadline cases on the walk                                              |   4   |
| [x] | `D00 T01 §7`  | The validator reads the Gesso parity catalog                                             |  30   |
| [x] | `D00 T01 §8`  | The validator reads the Albumen parity catalog                                           |  29   |
| [x] | `D00 T02 §2`  | Gesso diagnostics to zero                                                                |   5   |
| [x] | `D00 T02 §4`  | Prune packages no code uses                                                              |   7   |
| [x] | `D00 T05 §1`  | The toolchain pin and the developer environment                                          |   8   |
| [x] | `D00 T05 §2`  | The vcpkg manifest, baseline, and triplets                                               |   7   |
| [x] | `D00 T05 §3`  | The CMake build, presets, and the test harness                                           |  11   |
| [x] | `D00 T05 §4`  | The format, clang-tidy, and /analyze gates                                               |   6   |
| [x] | `D00 T05 §5`  | The AddressSanitizer lane                                                                |   4   |
| [x] | `D00 T05 §6`  | The import and size gates                                                                |  11   |
| [x] | `D00 T05 §7`  | The native stages of check-all and the gate card                                         |  21   |
| [x] | `D00 T04 §1`  | The C++ standard, the dependency register, and the register gate                         |  12   |
| [x] | `D00 T05 §8`  | CI for x64 and ARM64                                                                     |  19   |
| [x] | `D00 T05 §9`  | Fuzzing: the qualified toolchain, the corpus layout, and the nightly budget              |   7   |
| [x] | `D00 T05 §10` | The proof standard for C++                                                               |   7   |
| [x] | `D00 T05 §11` | The tidy gate builds only the sources it reads                                           |   7   |
| [x] | `D00 T05 §12` | Standard library hardening in every native target                                        |   7   |
| [x] | `D00 T04 §2`  | The benchmark harness, the reference machine, and the first record                       |  18   |
| [x] | `D00 T04 §3`  | The native advisory job                                                                  |  13   |
| [x] | `D00 T06 §1`  | Retarget the gates that read the C# sources                                              |   4   |
| [x] | `D00 T06 §2`  | Retire the .NET release path, pins, Dependabot ecosystem, and automations                |   9   |
| [x] | `D00 T06 §3`  | Tag csharp-final, remove the C# trees and the .NET build, and guard against managed code |  15   |
| [x] | `D00 T07 §1`  | Re-plan the workspace files                                                              |  12   |
| [x] | `D00 T01 §18` | Superseded sections leave the plan                                                       |  13   |
| [x] | `D00 T07 §2`  | Rewrite the standards and the developer docs for C++                                     |  10   |
| [x] | `D00 T03 §1`  | Fold the per-app docs and samples into the suite                                         |  10   |
| [x] | `D00 T03 §2`  | Before captures of the imported Stilus and Gesso                                         |  10   |
| [x] | `D00 T01 §9`  | The design contract gates                                                                |  14   |
| [x] | `D00 T01 §10` | The drift gates                                                                          |  14   |
| [x] | `D00 T01 §5`  | First push: CI green and read back                                                       |   9   |

> **Superseded:** `D00 T02 §1` -- Fix the quarantined tests and empty the quarantine (lapsed with todo/00-workspace/TODO-02-build-and-test-debt.md, superseded by todo/00-workspace/TODO-06-retire-csharp.md)
> **Superseded:** `D00 T02 §9` -- Point every Stilus test at a temporary app data (lapsed with todo/00-workspace/TODO-02-build-and-test-debt.md, superseded by todo/00-workspace/TODO-06-retire-csharp.md)
> **Superseded:** `D00 T02 §3` -- Quiet the WPF temporary project output (lapsed with todo/00-workspace/TODO-02-build-and-test-debt.md, superseded by todo/00-workspace/TODO-06-retire-csharp.md)
> **Superseded:** `D00 T02 §5` -- The assertion library decision and the decision log (lapsed with todo/00-workspace/TODO-02-build-and-test-debt.md, superseded by todo/00-workspace/TODO-06-retire-csharp.md)
> **Superseded:** `D00 T02 §7` -- Release pipeline dry run as a draft release (lapsed with todo/00-workspace/TODO-02-build-and-test-debt.md, superseded by todo/00-workspace/TODO-06-retire-csharp.md)

### Phase 1 -- Native foundations and suite layout

Every later phase builds on the native stack's foundations, so this phase proves them first, each in the one shared foundation test host with placeholder menus and panels (`docs/specs/2026-10-22-native-stack-design.md`, "The order of work" step 2), on the core services they all write through (app-data paths, structured logging, atomic writes, and the settings store): runtime theming from `docs/design/tokens.json`, a window with the Isotone title bar on the swap chain and partial-redraw contract, device loss and the WARP fallback, the display color pipeline in SDR, Advanced Color SDR, and HDR, the task system and threading, document safety, localization services, the text editing model with TSF, UI Automation with the driven-input runner and the screen reader scenarios, a docked panel that floats and redocks, the GPU canvas meeting the frame cadence and pen latency goals, the goldens environment with its repeatability proof, and crash diagnostics. `D00 T07 §3` authored them, so every entry section waits on its stamp, and a foundation that cannot meet its bar sends the spec back for revision. The icon rasters (`D00 T03 §3`) are exported from the SVG sources the operator chose on 2026-09-27 (Direction C), so each app's native skeleton wires the generated files. The C# structure files (`D02 T01`, `D03 T01`) lapsed with the C# code; what survives of them goes to the Stilus and Gesso native skeletons that `D00 T07 §4` and `§16` author.

|  ✔  | Section      | Deliverable                                                                                         | Items |
| :-: | ------------ | --------------------------------------------------------------------------------------------------- | :---: |
| [x] | `D00 T07 §3` | Author the native foundations and settle the structure files                                        |  10   |
| [x] | `D01 T27 §1` | App-Data Paths and Structured Logging                                                               |   3   |
| [x] | `D01 T27 §2` | Atomic File Writes and the Settings Store                                                           |   6   |
| [x] | `D01 T14 §1` | The isotone::ui Library and the Generated Token Tables                                              |   7   |
| [x] | `D01 T15 §1` | The Window, DPI Layout, and the Foundation Test Host                                                |   5   |
| [ ] | `D00 T08 §1` | The SDK Pin, the App Manifests, and the Runtime Register                                            |   7   |
| [ ] | `D00 T08 §2` | The SDK-Toolchain Release Build and the Boundary Checks in CI                                       |   8   |
| [ ] | `D01 T28 §1` | isotone::core and the Window on the SDK's Base and Window Parts                                     |   6   |
| [ ] | `D01 T28 §2` | The CPU Path Rule for Every GPU Feature                                                             |   4   |
| [ ] | `D01 T15 §2` | The Renderer: Device, Visuals, Flip-Sequential Swap Chains, and Partial Redraw                      |   5   |
| [ ] | `D01 T14 §2` | Run-Time Resolution and Live Switching, Proved in the Host                                          |   5   |
| [ ] | `D01 T15 §3` | The Isotone Title Bar with the Menu Bar, and Snap Layouts                                           |   5   |
| [ ] | `D01 T16 §1` | Rebuild on Device Removal, Reset, and Recreate-Target                                               |   4   |
| [ ] | `D01 T16 §2` | The WARP Fallback with a Notice                                                                     |   4   |
| [ ] | `D01 T17 §1` | Reading Each Monitor's Color Mode and Following Its Changes                                         |   4   |
| [ ] | `D01 T17 §2` | The SDR Path: 8-bit Swap Chain and ICC Conversion with LittleCMS                                    |   3   |
| [ ] | `D01 T17 §3` | Advanced Color SDR and HDR: FP16 scRGB, White Levels, and the EETF                                  |   5   |
| [ ] | `D01 T18 §1` | The Thread Pool in Three Cancellable Priority Classes                                               |   4   |
| [ ] | `D01 T18 §2` | The Render Thread, Immutable Snapshots, and the Bounded GPU Queue                                   |   4   |
| [ ] | `D01 T18 §3` | Version-Checked Results and Weak Document References                                                |   2   |
| [ ] | `D01 T19 §1` | The Save Sequence, Designed, Reviewed, and Journaled                                                |   6   |
| [ ] | `D01 T19 §2` | The File Identity Contract                                                                          |   4   |
| [ ] | `D01 T19 §3` | Encrypted Secondary Copies                                                                          |   3   |
| [ ] | `D01 T19 §4` | Checkpoints and Retirement                                                                          |   4   |
| [ ] | `D01 T19 §5` | Recovery at the Next Start                                                                          |   5   |
| [ ] | `D01 T19 §6` | The Kill-Test Proofs                                                                                |   5   |
| [ ] | `D01 T20 §1` | Messages, Plurals, and Locale Formatting through icu.dll                                            |   4   |
| [ ] | `D01 T22 §1` | The UI Automation Provider for Every Element                                                        |   3   |
| [ ] | `D01 T20 §2` | Right-to-Left Mirroring, Mnemonics, and Shortcuts That Survive Translation                          |   3   |
| [ ] | `D01 T20 §3` | The Pseudo-Localization Build in the Gates                                                          |   4   |
| [ ] | `D01 T21 §1` | The Text Model: Clusters, Bidirectional Caret and Selection, Undo Grouping, and Fallback            |   4   |
| [ ] | `D01 T21 §2` | The TSF Text Store                                                                                  |   3   |
| [ ] | `D01 T22 §2` | The Driven-Input Runner: UI Automation, SendInput, Synthetic Pointer Injection, and IME Composition |   4   |
| [ ] | `D01 T22 §3` | The Narrator and NVDA Scenarios with Recorded Transcripts                                           |   3   |
| [ ] | `D01 T21 §3` | The Text Proofs through Real IMEs and Scripts                                                       |   3   |
| [ ] | `D01 T23 §1` | The Dock Layout: Columns, a Floating Window, and Its JSON                                           |   3   |
| [ ] | `D01 T23 §2` | Float and Redock by Dragging, Proved with Real Pointer Input                                        |   3   |
| [ ] | `D01 T24 §1` | The Canvas Visual, Its Swap Chain, and Pen Input with Every Sample                                  |   3   |
| [ ] | `D01 T28 §3` | The Canvas Frame Benchmark through Presentation                                                     |   5   |
| [ ] | `D01 T24 §2` | Measuring the Frame Cadence and Pen Latency Goals under Load                                        |   4   |
| [ ] | `D01 T25 §1` | Offscreen Rendering on WARP in the Pinned Environment                                               |   3   |
| [ ] | `D01 T25 §2` | Compare and Approve, in the Gates                                                                   |   3   |
| [ ] | `D01 T25 §3` | The Repeatability Proof                                                                             |   3   |
| [ ] | `D01 T26 §1` | The Watcher and Encrypted Minidumps                                                                 |   4   |
| [ ] | `D01 T26 §2` | Sending a Report, the WER Exclusion, and Symbols                                                    |   3   |
| [ ] | `D01 T26 §3` | Packaging the Host for the Three Install Modes                                                      |   4   |
| [ ] | `D01 T26 §4` | The Crash Proofs in Every Install Mode                                                              |   2   |
| [x] | `D00 T03 §3` | Export the app icon rasters from the SVG sources                                                    |  16   |

> **Superseded:** `D02 T01 §1` -- Rename Bezier to Isotone.Stilus (lapsed with todo/02-stilus/TODO-01-stilus-structure.md, superseded by todo/00-workspace/TODO-07-native-replan.md)
> **Superseded:** `D03 T01 §1` -- Restructure and rename Gesso to Isotone.Gesso (lapsed with todo/03-gesso/TODO-01-gesso-structure.md, superseded by todo/00-workspace/TODO-07-native-replan.md)
> **Superseded:** `D03 T01 §4` -- The Gesso icon (lapsed with todo/03-gesso/TODO-01-gesso-structure.md, superseded by todo/00-workspace/TODO-07-native-replan.md)

### Phase 2 -- Stilus foundation: composition, hygiene, triage, correctness

Stilus goes first among the apps on the native C++23 stack (`isotone::core`, `isotone::ui`, and Impossible SDK). This phase establishes the layout-map format, glossary, checker, validator rule, and Stilus's driven Illustrator 30.8.2 layout map (`D01 T13 §1`, `§2`, `§7`, `§3`), adds the suite app-data helper, structured audit-log checks, and locked-merge suite settings store over the Phase 1 core services foundation (`D01 T02 §1`, `§2`), builds Stilus's native skeleton (`native/stilus/`, `Stilus.exe` with `stilus.ico`, one composition root, the F12 debug console, and the reconciled triage of all 31 `csharp-final` legacy services in `D02 T02 §1`), establishes one native vector render path with the Suite Card splash and Stilus's benchmark fixtures (`D02 T02 §2`), puts selection under one owner (`D02 T02 §3`), records resize and rotate as exact undo steps alongside the driven draw-rectangle-and-undo console+log proof (`D02 T03 §1`), structures modular native controllers (`D02 T03 §2`), wires atomic SVG save directly on `D01 T19 §1`'s `isotone::core::Save` with pre-commit full-semantic validation and dirty tracking (`D02 T04 §1`), and proves SVG round-trip fidelity against committed fixtures and Inkscape goldens (`D02 T04 §2`).

|  ✔  | Section      | Deliverable                                                                   | Items |
| :-: | ------------ | ----------------------------------------------------------------------------- | :---: |
| [x] | `D00 T07 §4` | Re-plan Phase 2: Stilus foundation: composition, hygiene, triage, correctness |  14   |
| [ ] | `D01 T13 §1` | The layout-map format, glossary, and binding rule                             |   8   |
| [ ] | `D01 T13 §2` | The layout-map checker                                                        |   5   |
| [ ] | `D01 T13 §7` | Every layout and dialog section cites its map                                 |   4   |
| [ ] | `D01 T13 §3` | The Stilus map from a driven Illustrator run                                  |   6   |
| [ ] | `D01 T02 §1` | Suite app-data helpers and structured audit log checks                        |   3   |
| [ ] | `D01 T02 §2` | The suite-scoped settings store                                               |   3   |
| [ ] | `D02 T02 §1` | Stilus native skeleton, legacy service triage, and debug console              |   5   |
| [ ] | `D02 T02 §2` | One native vector render path and Suite Card splash                           |   5   |
| [ ] | `D02 T02 §3` | Selection has one owner                                                       |   3   |
| [ ] | `D02 T03 §1` | Undo for resize and rotate, and driven console-log proof                      |   4   |
| [ ] | `D02 T03 §2` | Modular native app controllers and command groups                             |   3   |
| [ ] | `D02 T04 §1` | Atomic save on isotone::core::Save and dirty tracking                         |   3   |
| [ ] | `D02 T04 §2` | SVG round-trip fidelity fixtures                                              |   4   |

> **Superseded:** `D02 T01 §2` -- Composition root on the Generic Host (lapsed with todo/02-stilus/TODO-01-stilus-structure.md, superseded by todo/00-workspace/TODO-07-native-replan.md)
> **Superseded:** `D02 T01 §3` -- The debug console reads the Serilog pipeline (lapsed with todo/02-stilus/TODO-01-stilus-structure.md, superseded by todo/00-workspace/TODO-07-native-replan.md)
> **Superseded:** `D02 T01 §4` -- Culture-safe formatting and comparisons (lapsed with todo/02-stilus/TODO-01-stilus-structure.md, superseded by todo/00-workspace/TODO-07-native-replan.md)
> **Superseded:** `D02 T01 §5` -- The rest of the analyzer backlog (lapsed with todo/02-stilus/TODO-01-stilus-structure.md, superseded by todo/00-workspace/TODO-07-native-replan.md)
> **Superseded:** `D02 T01 §6` -- SkiaSharp 4 (lapsed with todo/02-stilus/TODO-01-stilus-structure.md, superseded by todo/00-workspace/TODO-07-native-replan.md)
> **Superseded:** `D02 T01 §7` -- Warnings are errors in Stilus (lapsed with todo/02-stilus/TODO-01-stilus-structure.md, superseded by todo/00-workspace/TODO-07-native-replan.md)

> **Superseded:** `D00 T02 §6` -- xUnit v3 (lapsed with todo/00-workspace/TODO-02-build-and-test-debt.md, superseded by todo/00-workspace/TODO-06-retire-csharp.md)

### Phase 3 -- Stilus 0.1.0: shared UI, complete editing, documents, release

With its foundation sound, Stilus becomes a complete first release: `Isotone.Core` takes the suite undo history and the atomic document writer (`D01 T02 §4` and `§5`, moved here from Phase 15 by operator decision on 2026-09-28, because the parity phases and `Isotone.Core`'s own writers build on them), `Isotone.UI` takes the controls and windows Stilus and Gesso duplicate, the suite theme, the visual regression harness whose review-approved goldens every control and chrome section then earns (`D01 T01 §9`), the implicit control styles, and the shared window chrome (title bar with Snap Layouts, document tabs, dock theme, status bar), single instance moves to `Isotone.Core`, the triaged services are wired (arrange, align, booleans on `SKPath.Op`, layers, snapping, one keymap), the clipboard and property edits are undoable, exports and recovery work, every menu item works or names its owner, the About, shortcuts, and Help surfaces exist, the user guide is written, the SDK pin moves from the .NET 11 release candidate to GA (`D00 T02 §8`, which waits for the November 2026 GA and parks with that blocker named until then), the clean-machine procedure is proven on Windows 11, and `stilus-v0.1.0` ships.

|  ✔  | Section      | Deliverable                                                                    | Items |
| :-: | ------------ | ------------------------------------------------------------------------------ | :---: |
| [ ] | `D00 T07 §5` | Re-plan Phase 3: Stilus 0.1.0: shared UI, complete editing, documents, release |  16   |
| [ ] | `D01 T01 §1` | Create Isotone.UI with the icon catalog                                        |   9   |
| [ ] | `D01 T13 §6` | The shared C++23 layout conformance test helpers                               |   4   |
| [ ] | `D01 T01 §2` | Splash, exception window, and glow move to Isotone.UI                          |   8   |
| [ ] | `D01 T01 §3` | The suite theme resources                                                      |  19   |
| [ ] | `D01 T01 §9` | The visual regression harness and goldens                                      |  13   |
| [ ] | `D01 T01 §5` | Implicit control styles: buttons and inputs                                    |  24   |
| [ ] | `D01 T01 §6` | Implicit control styles: navigation, data, menus, and feedback                 |  27   |
| [ ] | `D01 T01 §7` | Shared window chrome: title bar and caption buttons                            |  16   |
| [ ] | `D01 T01 §8` | Shared window chrome: document tabs, dock theme, and status bar                |  20   |
| [ ] | `D01 T02 §3` | Single instance and file-open forwarding                                       |   3   |
| [ ] | `D01 T02 §4` | One undo history for the suite                                                 |   3   |
| [ ] | `D02 T02 §4` | Arrange, align, distribute, rotate, and flip                                   |   3   |
| [ ] | `D02 T02 §5` | Boolean path operations on native cubic-Bezier geometry                        |   3   |
| [ ] | `D02 T02 §6` | The layers panel on LayerManager                                               |   4   |
| [ ] | `D02 T02 §7` | Snapping on SnapManager                                                        |   3   |
| [ ] | `D02 T02 §8` | One keymap on ShortcutManager                                                  |   3   |
| [ ] | `D02 T03 §3` | Clipboard and the Edit menu                                                    |   3   |
| [ ] | `D02 T03 §4` | Property edits are undo steps                                                  |   2   |
| [ ] | `D02 T04 §3` | PNG and JPEG export                                                            |   3   |
| [ ] | `D02 T04 §4` | PDF export                                                                     |   3   |
| [ ] | `D02 T04 §5` | Recent files, autosave, and crash recovery                                     |   3   |
| [ ] | `D02 T04 §6` | Open from the command line and the .svg association                            |   2   |
| [ ] | `D02 T03 §5` | Every menu command works or names its owner                                    |   2   |
| [ ] | `D02 T03 §6` | The main window follows the Illustrator layout map                             |   3   |
| [ ] | `D02 T05 §1` | The About dialog                                                               |   6   |
| [ ] | `D02 T05 §2` | The keyboard shortcuts dialog                                                  |   4   |
| [ ] | `D02 T05 §3` | The Help menu                                                                  |   3   |
| [ ] | `D06 T01 §1` | The Stilus user guide                                                          |   4   |
| [ ] | `D06 T02 §1` | The architecture page matches the tree                                         |   5   |
| [ ] | `D05 T01 §1` | The clean-machine install procedure                                            |   3   |
| [ ] | `D05 T01 §8` | Third-party notices in every package                                           |   5   |
| [ ] | `D02 T05 §4` | Stilus 0.1.0                                                                   |  11   |
| [ ] | `D01 T02 §5` | Suite save-over freeze check on isotone::core::Save                            |   3   |

> **Superseded:** `D00 T02 §8` -- Pin the .NET 11 GA SDK (lapsed with todo/00-workspace/TODO-02-build-and-test-debt.md, superseded by todo/00-workspace/TODO-06-retire-csharp.md)

### Phase 4 -- Stilus parity I: document model, pages, layers, selection, and view

Parity starts where every later feature stands. This phase fixes how live objects persist in SVG (the `stilus:` namespace with an expanded fallback), gives the canvas a spatial index so documents with thousands of objects stay interactive, unifies CorelDRAW pages and Illustrator artboards into one model with its panel, and completes layers and the Objects panel, selection, isolation and focus mode, the Properties panel and property bar, rulers, guides, grids, snapping, view modes, history, and the New Document dialog with templates. Tabs and nested layers (`D02 T06 §7`) move here first because pages and layers build on them. It ends with `stilus-v0.2.0`.

|  ✔  | Section       | Deliverable                                                                          | Items |
| :-: | ------------- | ------------------------------------------------------------------------------------ | :---: |
| [ ] | `D00 T07 §6`  | Re-plan Phase 4: Stilus parity I: document model, pages, layers, selection, and view |   9   |
| [ ] | `D02 T06 §7`  | Documents in tabs, saved layouts, nested layers                                      |   7   |
| [ ] | `D02 T07 §1`  | The live-object contract in the stilus namespace                                     |  20   |
| [ ] | `D02 T07 §2`  | Spatial index, culling, and dirty-region rendering                                   |  19   |
| [ ] | `D02 T07 §3`  | Pages and artboards: one model, panel, and commands                                  |  22   |
| [ ] | `D02 T07 §4`  | Multipage views, page background, page numbers, navigation                           |  24   |
| [ ] | `D02 T07 §5`  | Layers, master layers, lock and hide, the Objects panel                              |  23   |
| [ ] | `D02 T07 §6`  | Selection: Select menu, Select Same, wand, lasso, saved selections                   |  19   |
| [ ] | `D02 T07 §7`  | Isolation mode and focus mode                                                        |  12   |
| [ ] | `D02 T07 §8`  | The Properties panel and the contextual property bar                                 |  15   |
| [ ] | `D02 T07 §9`  | Rulers, units, drawing scale, and grids                                              |  13   |
| [ ] | `D02 T07 §10` | Guides, the Guides panel, the measure tool, the Info panel                           |  15   |
| [ ] | `D02 T07 §11` | Snapping modes, smart guides, dynamic and alignment guides                           |  19   |
| [ ] | `D02 T07 §12` | View modes, zoom, rotate view, saved views, windows                                  |  18   |
| [ ] | `D02 T07 §13` | History panel, repeat, paste variants, quick duplicates                              |  14   |
| [ ] | `D02 T07 §14` | New Document dialog, presets, templates, document information                        |  20   |
| [ ] | `D02 T17 §1`  | Stilus 0.2.0 (Phase 4)                                                               |  17   |

### Phase 5 -- Stilus parity II: drawing, paths, shapes, shaping, and transform

With the document model settled, the drawing layer catches up: every pen, curve, freehand, and smart-drawing tool, live shapes with editable parameters and live corners, full node editing, cutting and erasing, liquify and shape-editing brushes, Pathfinder and the shape builder, compound paths and clipping masks, precise transforms and Transform Each, align and distribute extensions, and dimensions and connectors. Path editing (`D02 T06 §2`) moves here first because node editing extends it. It ends with `stilus-v0.3.0`.

|  ✔  | Section       | Deliverable                                                                       | Items |
| :-: | ------------- | --------------------------------------------------------------------------------- | :---: |
| [ ] | `D00 T07 §7`  | Re-plan Phase 5: Stilus parity II: drawing, paths, shapes, shaping, and transform |   7   |
| [ ] | `D02 T06 §2`  | Path editing: continue, join, break, reverse, simplify                            |   4   |
| [ ] | `D02 T08 §1`  | Pen, Bezier, and anchor point tools                                               |  14   |
| [ ] | `D02 T08 §2`  | Curvature, B-spline, polyline, 3-point, line and arc tools, parallel drawing      |  14   |
| [ ] | `D02 T08 §3`  | Pencil, freehand, smooth, path eraser, join, and smart drawing                    |  17   |
| [ ] | `D02 T08 §4`  | Live shapes and live corners                                                      |  20   |
| [ ] | `D02 T08 §5`  | Grid, graph paper, flare, common shapes, and impact tools                         |  16   |
| [ ] | `D02 T08 §6`  | Node editing: types, transforms, align, distribute, reduce                        |  20   |
| [ ] | `D02 T08 §7`  | Join curves, average, offset, anchors, clean up, split into grid                  |  14   |
| [ ] | `D02 T08 §8`  | Knife, scissors, eraser, virtual segment delete, crop                             |  15   |
| [ ] | `D02 T08 §9`  | Liquify and shape-editing brushes                                                 |  17   |
| [ ] | `D02 T08 §10` | Pathfinder, shaping, and the shape builder                                        |  18   |
| [ ] | `D02 T08 §11` | Compound paths, clipping masks, draw inside and behind, intertwine                |  14   |
| [ ] | `D02 T08 §12` | The Transform panel, dialogs, Transform Again, Transform Each                     |  17   |
| [ ] | `D02 T08 §13` | Rotate, reflect, scale, shear, reshape, and free transform tools                  |  14   |
| [ ] | `D02 T08 §14` | Align, distribute, arrange, and step and repeat extensions                        |  16   |
| [ ] | `D02 T08 §15` | Dimensions, connectors, and callouts                                              |  17   |
| [ ] | `D02 T17 §2`  | Stilus 0.3.0 (Phase 5)                                                            |  13   |

### Phase 6 -- Stilus parity III: color, fills, strokes, brushes, transparency, styles, and symbols

Appearance comes next because every effect and every format carries it. `Isotone.Core` gains its color-management engine first, then Stilus gets the full color model (CMYK, Lab, spot, global), the color panel and pickers, swatches and palettes, color styles and harmonies, Recolor Artwork, every gradient kind including mesh, pattern and texture fills, complete strokes with arrowheads and variable width, the Appearance stack, graphic and object styles, the brush engine with every brush kind, every blend and merge mode with opacity masks, and symbols with overrides and libraries (after `D02 T06 §11`). It ends with `stilus-v0.4.0`.

|  ✔  | Section       | Deliverable                                                                                                  | Items |
| :-: | ------------- | ------------------------------------------------------------------------------------------------------------ | :---: |
| [ ] | `D00 T07 §8`  | Re-plan Phase 6: Stilus parity III: color, fills, strokes, brushes, transparency, styles, and symbols        |   8   |
| [ ] | `D02 T06 §11` | Symbols and the asset library                                                                                |   5   |
| [ ] | `D01 T04 §1`  | The engine decision, the lcms2 wrapper, profiles, the profile store, and RGB, CMYK, gray, and Lab transforms |  19   |
| [ ] | `D01 T04 §2`  | Rendering intents, black point compensation, proofing transforms, and gamut checks                           |  14   |
| [ ] | `D02 T09 §1`  | The color model: RGB, CMYK, HSB, Lab, grayscale, spot, global, and tints                                     |  13   |
| [ ] | `D02 T09 §2`  | The Color panel, color picker, recent colors, and eyedroppers                                                |  17   |
| [ ] | `D02 T09 §3`  | The Swatches panel, document palette, and color groups                                                       |  14   |
| [ ] | `D02 T09 §4`  | The palette bar, palette editor, color libraries, and palette files                                          |  19   |
| [ ] | `D02 T09 §5`  | Color styles, harmonies, and the color guide                                                                 |  16   |
| [ ] | `D02 T09 §6`  | Recolor Artwork, Edit Colors, and find and replace color                                                     |  15   |
| [ ] | `D02 T09 §7`  | The gradient model: linear, radial, conical, rectangular, stops, repeat, and interpolation                   |  15   |
| [ ] | `D02 T09 §8`  | The gradient tool, interactive fill, stroke gradients, and freeform gradients                                |  15   |
| [ ] | `D02 T09 §9`  | Gradient mesh and mesh fill                                                                                  |  13   |
| [ ] | `D02 T09 §10` | Pattern fills and pattern editing                                                                            |  12   |
| [ ] | `D02 T09 §11` | Texture and procedural fills, and the fill library                                                           |  13   |
| [ ] | `D02 T09 §12` | The Stroke panel: caps, joins, alignment, dashes, arrowheads, and line styles                                |  16   |
| [ ] | `D02 T09 §13` | The width tool and variable outlines                                                                         |  11   |
| [ ] | `D02 T09 §14` | The Appearance panel: stacked fills, strokes, and effects                                                    |  14   |
| [ ] | `D02 T09 §15` | Graphic styles, object styles, style sets, and default properties                                            |  15   |
| [ ] | `D02 T09 §16` | The brush engine, art brushes, and pattern brushes                                                           |  14   |
| [ ] | `D02 T09 §17` | Scatter, sprayer, and calligraphic brushes, the paintbrush, and the blob brush                               |  15   |
| [ ] | `D02 T09 §18` | Bristle and painterly brushes, and brush libraries                                                           |  19   |
| [ ] | `D02 T09 §19` | Opacity and blend modes                                                                                      |  11   |
| [ ] | `D02 T09 §20` | Opacity masks, fountain and pattern transparency, knockout, and feather                                      |  14   |
| [ ] | `D02 T09 §21` | Symbols: dynamic symbols, 9-slice scaling, registration, nesting, and linked libraries                       |  15   |
| [ ] | `D02 T09 §22` | Symbolism tools and the symbol sprayer                                                                       |  11   |
| [ ] | `D02 T17 §3`  | Stilus 0.4.0 (Phase 6)                                                                                       |  13   |

### Phase 7 -- Stilus parity IV: type, tables, and graphs

Type is its own discipline, so it gets its own phase: HarfBuzz shaping with bidirectional and CJK support, the rich text model, fonts and substitution, character, OpenType, and paragraph formatting, frames, threading and wrap, type on a path, text commands, styles, writing tools and text import, then tables and graphs, which are built from text and appearance. Area text and text on a path (`D02 T06 §3`) move here first. It ends with `stilus-v0.5.0`.

|  ✔  | Section       | Deliverable                                                                            | Items |
| :-: | ------------- | -------------------------------------------------------------------------------------- | :---: |
| [ ] | `D00 T07 §9`  | Re-plan Phase 7: Stilus parity IV: type, tables, and graphs                            |   7   |
| [ ] | `D02 T06 §3`  | Text: area text, text on path, text to path                                            |   6   |
| [ ] | `D02 T10 §1`  | The text shaping engine: HarfBuzzSharp, bidi, script runs, and font fallback           |  23   |
| [ ] | `D02 T10 §2`  | The rich text model and text objects: point, area, path, and vertical                  |  24   |
| [ ] | `D02 T10 §3`  | Fonts: the font list, filters, live preview, and the Font Sampler                      |  15   |
| [ ] | `D02 T10 §16` | Missing fonts: substitution, Find Font, and font embedding                             |  15   |
| [ ] | `D02 T10 §4`  | Character formatting                                                                   |  18   |
| [ ] | `D02 T10 §5`  | OpenType features, glyphs, variable fonts, and glyph snapping                          |  27   |
| [ ] | `D02 T10 §6`  | Paragraph formatting, composers, justification, and hyphenation                        |  19   |
| [ ] | `D02 T10 §7`  | Tabs, drop caps, and bullets and numbering                                             |  15   |
| [ ] | `D02 T10 §8`  | Area text frames, columns, threading, and text wrap                                    |  21   |
| [ ] | `D02 T10 §9`  | Type on a path options and effects                                                     |  14   |
| [ ] | `D02 T10 §10` | Vertical, CJK, and right-to-left type                                                  |  17   |
| [ ] | `D02 T10 §11` | Text commands: find and replace, change case, special characters, and placeholder text |  20   |
| [ ] | `D02 T10 §12` | Character, paragraph, and frame styles                                                 |  13   |
| [ ] | `D02 T10 §13` | Writing tools, and text import and export                                              |  25   |
| [ ] | `D02 T10 §14` | Tables                                                                                 |  22   |
| [ ] | `D02 T10 §15` | Graphs                                                                                 |  18   |
| [ ] | `D02 T17 §4`  | Stilus 0.5.0 (Phase 7)                                                                 |  13   |

### Phase 8 -- Stilus parity V: interactive and live effects

Effects sit on the Appearance stack and the live-object contract, both shipped by now. This phase builds the effect framework and then every interactive effect both competitors ship: blend, contour, envelope and warp, distort, shadows and glows and bevels, 3D extrude and 3D and Materials, lenses, PowerClip, symmetry, the perspective grid and perspective objects, puppet warp, Live Paint, repeats and objects on a path, and path effects. It ends with `stilus-v0.6.0`.

|  ✔  | Section       | Deliverable                                                                                  | Items |
| :-: | ------------- | -------------------------------------------------------------------------------------------- | :---: |
| [ ] | `D00 T07 §10` | Re-plan Phase 8: Stilus parity V: interactive and live effects                               |   7   |
| [ ] | `D02 T11 §1`  | The live-effect framework: effect stack, parameters, copy, clone, clear, and expand          |  19   |
| [ ] | `D02 T11 §2`  | Blend: tool, steps, spacing, easing, and color acceleration                                  |  17   |
| [ ] | `D02 T11 §3`  | Blend on a path, node mapping, split, fuse, compound blends, and presets                     |  15   |
| [ ] | `D02 T11 §4`  | Contour                                                                                      |  15   |
| [ ] | `D02 T11 §5`  | Envelope distort and warp                                                                    |  19   |
| [ ] | `D02 T11 §6`  | The distort tool and Distort & Transform effects                                             |  14   |
| [ ] | `D02 T11 §7`  | Drop, inner, perspective, and block shadows                                                  |  17   |
| [ ] | `D02 T11 §8`  | Glows, feather, scribble, round corners, and bevels                                          |  14   |
| [ ] | `D02 T11 §9`  | 3D extrude and revolve: geometry, lighting, bevels, and vanishing points                     |  19   |
| [ ] | `D02 T11 §10` | 3D and Materials: inflate, plane, materials, mapped art, ray-traced rendering, and 3D export |  25   |
| [ ] | `D02 T11 §11` | Lenses                                                                                       |  15   |
| [ ] | `D02 T11 §12` | PowerClip frames                                                                             |  15   |
| [ ] | `D02 T11 §13` | Symmetry drawing mode                                                                        |  14   |
| [ ] | `D02 T11 §14` | The perspective grid and drawing planes                                                      |  16   |
| [ ] | `D02 T11 §15` | Perspective objects and the Add Perspective effect                                           |  17   |
| [ ] | `D02 T11 §16` | Puppet warp                                                                                  |  13   |
| [ ] | `D02 T11 §17` | Live Paint and smart fill                                                                    |  15   |
| [ ] | `D02 T11 §18` | Repeats and objects on a path                                                                |  16   |
| [ ] | `D02 T11 §19` | Path effects: convert to shape, offset, outline, and pathfinder effects                      |  13   |
| [ ] | `D02 T17 §5`  | Stilus 0.6.0 (Phase 8)                                                                       |  13   |

### Phase 9 -- Stilus parity VI: bitmaps, tracing, and the shared pixel engine

Bitmaps arrive once vectors are complete. `Isotone.Core` gains the pixel engine the operator placed there for the whole suite (buffers, resampling, dithering, adjustments, and every bitmap effect family), and Stilus gets bitmap objects, the non-destructive effect stack, the adjustment lab, tracing (Image Trace and PowerTRACE), photo-based artwork, the Links panel, and SVG filters. Placing images (`D02 T06 §14`) moves here first because bitmap objects need it. By operator decision (2026-09-27, "Group 1: plan them all"), `Isotone.Core` also gains the isolated plug-in host (`D01 T09`) that runs third-party Photoshop-compatible 8BF, format, and acquire plug-ins with its plug-in manager, and Stilus hosts 8BF filters in its effect stack (`D02 T12 §10`); Gesso's consumers follow in Phases 21 and 22. It ends with `stilus-v0.7.0`.

|  ✔  | Section       | Deliverable                                                                                | Items |
| :-: | ------------- | ------------------------------------------------------------------------------------------ | :---: |
| [ ] | `D00 T07 §11` | Re-plan Phase 9: Stilus parity VI: bitmaps, tracing, and the shared pixel engine           |  10   |
| [ ] | `D02 T06 §14` | More formats and the export dialog                                                         |   6   |
| [ ] | `D01 T03 §1`  | Pixel buffers, the effect contract, and the golden harness                                 |  25   |
| [ ] | `D01 T03 §2`  | Resampling, rotation, straighten, perspective, and lens correction                         |  14   |
| [ ] | `D01 T03 §3`  | Palette quantization and dithering                                                         |  16   |
| [ ] | `D01 T03 §4`  | Tonal adjustments                                                                          |  16   |
| [ ] | `D01 T03 §5`  | Color adjustments                                                                          |  15   |
| [ ] | `D01 T03 §6`  | Blur, sharpen, and noise                                                                   |  17   |
| [ ] | `D01 T03 §7`  | Distort and 3D-style effects                                                               |  15   |
| [ ] | `D01 T03 §8`  | Artistic and art-stroke effects                                                            |  16   |
| [ ] | `D01 T03 §9`  | Brush-stroke and sketch effects                                                            |  13   |
| [ ] | `D01 T03 §10` | Texture and creative effects                                                               |  15   |
| [ ] | `D01 T03 §11` | Camera, color-transform, edge, custom, pixelate, and video effects                         |  16   |
| [ ] | `D02 T12 §1`  | Bitmap objects: crop, resample, rasterize, convert to bitmap, straighten, and perspective  |  21   |
| [ ] | `D02 T12 §9`  | Bitmap color modes, monochrome coloring, and the bitmap color mask                         |  11   |
| [ ] | `D02 T12 §2`  | The effect stack on objects: FX panel, effect gallery, preview, flatten, and effect lenses |  21   |
| [ ] | `D01 T09 §1`  | The plug-in host decision and the isolated host process                                    |  12   |
| [ ] | `D01 T09 §2`  | 8BF filter plug-ins: discovery, the filter record, suites, and Repeat parameters           |  13   |
| [ ] | `D01 T09 §3`  | Format and acquire plug-ins                                                                |   8   |
| [ ] | `D01 T09 §4`  | The plug-in manager in Isotone.UI                                                          |  13   |
| [ ] | `D02 T12 §10` | Third-party plug-in filters in Stilus                                                      |  13   |
| [ ] | `D02 T12 §3`  | Adjustments in Stilus: the Image Adjustment Lab and adjustment presets                     |  18   |
| [ ] | `D02 T12 §4`  | The tracing engine: outline tracing, color quantization, and stacking                      |  15   |
| [ ] | `D02 T12 §5`  | Centerline tracing, the Image Trace panel, and PowerTRACE                                  |  19   |
| [ ] | `D02 T12 §6`  | Photo artwork: Pointillizer, PhotoCocktail, Object Mosaic, and mockups                     |  17   |
| [ ] | `D02 T12 §7`  | The Links panel and linked sources                                                         |  21   |
| [ ] | `D02 T12 §8`  | SVG filter effects                                                                         |  14   |
| [ ] | `D02 T17 §6`  | Stilus 0.7.0 (Phase 9)                                                                     |  13   |

### Phase 10 -- Stilus parity VII: color management, print, prepress, and PDF

Output comes after everything it has to print exists. Bitmap color modes finish the color engine, then Stilus gets document color settings, the print dialog, marks and bleed, separations, soft proofing, overprint and trapping, flattening, preflight and packaging, PostScript options, imposition and layout styles, print merge with variable data, and its own PDF writer with PDF/X presets and interactivity, including interactive 3D models as U3D annotations (`D02 T13 §17`, operator decision 2026-09-27). It ends with `stilus-v0.8.0`.

|  ✔  | Section       | Deliverable                                                                      | Items |
| :-: | ------------- | -------------------------------------------------------------------------------- | :---: |
| [ ] | `D00 T07 §12` | Re-plan Phase 10: Stilus parity VII: color management, print, prepress, and PDF  |   7   |
| [ ] | `D01 T04 §3`  | Bitmap color modes, duotone, and multichannel, with the Stilus Duotone dialog    |  18   |
| [ ] | `D02 T13 §1`  | Document color settings: profiles, policies, assign, convert, and embed          |  20   |
| [ ] | `D02 T13 §2`  | The print dialog: printers, range, copies, placement, scaling, and preview       |  21   |
| [ ] | `D02 T13 §3`  | Print tiling, print styles, print to file, and print summaries                   |  11   |
| [ ] | `D02 T13 §4`  | Printer's marks and bleed                                                        |  14   |
| [ ] | `D02 T13 §5`  | Separations, halftone screens, and the ink manager                               |  16   |
| [ ] | `D02 T13 §6`  | Soft proofing, gamut warning, overprint preview, and separations preview         |  14   |
| [ ] | `D02 T13 §7`  | Overprint attributes and trapping                                                |  17   |
| [ ] | `D02 T13 §8`  | Transparency flattening and the flattener preview                                |  12   |
| [ ] | `D02 T13 §9`  | Preflight, Package, and Collect for Output                                       |  11   |
| [ ] | `D02 T13 §10` | PostScript output and driver compatibility options                               |  15   |
| [ ] | `D02 T13 §11` | Imposition, binding, and page placement                                          |  10   |
| [ ] | `D02 T13 §12` | Layout styles, labels, and banners                                               |  11   |
| [ ] | `D02 T13 §13` | Print merge and variable data                                                    |  19   |
| [ ] | `D02 T13 §14` | The PDF writer: spot colors, layers, and exact vector output                     |  17   |
| [ ] | `D02 T13 §15` | PDF presets and standards: PDF/X, PDF/A, compatibility, compression, and marks   |  16   |
| [ ] | `D02 T13 §17` | Interactive 3D models in PDF: U3D annotations                                    |  15   |
| [ ] | `D02 T13 §16` | PDF interactivity and security: bookmarks, hyperlinks, tagged PDF, and passwords |  14   |
| [ ] | `D02 T17 §7`  | Stilus 0.8.0 (Phase 10)                                                          |  13   |

### Phase 11 -- Stilus parity VIII: file formats, export, and web

Formats come after the object model they must carry is complete, so each reader and writer maps onto real Stilus objects and owes a fidelity proof: SVG options, PDF import, Illustrator `.ai` import and export, CorelDRAW `.cdr` import and export, EPS, DXF and DWG, metafiles, raster formats, PSD, office documents, Export for Screens and the export list, Export for Web, slices and hyperlinks, pixel-perfect drawing, and clipboard and OLE exchange. It ends with `stilus-v0.9.0`.

|  ✔  | Section       | Deliverable                                                                 | Items |
| :-: | ------------- | --------------------------------------------------------------------------- | :---: |
| [ ] | `D00 T07 §13` | Re-plan Phase 11: Stilus parity VIII: file formats, export, and web         |   7   |
| [ ] | `D02 T14 §1`  | SVG options: SVGZ, styling modes, CSS export, and SVG code                  |  17   |
| [ ] | `D02 T14 §2`  | PDF import                                                                  |  19   |
| [ ] | `D02 T14 §3`  | Illustrator import: PDF-compatible .ai files                                |   9   |
| [ ] | `D02 T14 §4`  | Illustrator import: private data and legacy PostScript .ai                  |   9   |
| [ ] | `D02 T14 §5`  | Illustrator .ai export                                                      |  13   |
| [ ] | `D02 T14 §6`  | CorelDRAW import: containers, pages, layers, and objects                    |  14   |
| [ ] | `D02 T14 §7`  | CorelDRAW import: fills, outlines, text, effects, and bitmaps; CMX          |  10   |
| [ ] | `D02 T14 §8`  | CorelDRAW CDR and CMX export                                                |  12   |
| [ ] | `D02 T14 §9`  | EPS and PostScript import and export                                        |  16   |
| [ ] | `D02 T14 §10` | DXF and DWG import and export                                               |  13   |
| [ ] | `D02 T14 §11` | EMF, WMF, CGM, HPGL, and WPG                                                |  13   |
| [ ] | `D02 T14 §12` | Raster formats: import and export through WIC                               |  26   |
| [ ] | `D02 T14 §13` | Photoshop PSD import and export                                             |  13   |
| [ ] | `D02 T14 §14` | Office and text documents, Export For Office, and font export               |  16   |
| [ ] | `D02 T14 §15` | Export for Screens, asset export, and the export list                       |  21   |
| [ ] | `D02 T14 §16` | Export for Web: optimized preview and web formats                           |  17   |
| [ ] | `D02 T14 §17` | Slices, image maps, hyperlinks, rollovers, and SVG interactivity            |  20   |
| [ ] | `D02 T14 §18` | Pixel-perfect drawing, pixel preview, and object hinting                    |  12   |
| [ ] | `D02 T14 §19` | Clipboard formats, OLE objects, placing multiple files, and scanner acquire |  17   |
| [ ] | `D02 T17 §8`  | Stilus 0.9.0 (Phase 11)                                                     |  13   |

### Phase 12 -- Stilus AI: editable, suite-aware, reproducible

The AI features are Stilus's own and come after the object model, formats, and tracing they produce and consume. `Isotone.Core` and `Isotone.UI` gain the shared AI core (OpenRouter with the user's own key, DPAPI key storage, the explicit-send gate, provenance, and the brand kit), then Stilus maps every competitor AI job to an editable, undoable, reproducible feature: vector generation, patterns and fills, expand and bleed, recolor, the assistant, text rewriting and retyping, image generation and cleanup, concept to vector, and the suite pipeline. It ends with `stilus-v0.10.0`.

|  ✔  | Section       | Deliverable                                                                    | Items |
| :-: | ------------- | ------------------------------------------------------------------------------ | :---: |
| [ ] | `D00 T07 §14` | Re-plan Phase 12: Stilus AI: editable, suite-aware, reproducible               |   8   |
| [ ] | `D01 T05 §1`  | The OpenRouter client: chat, structured output, images, streaming, and models  |  22   |
| [ ] | `D01 T05 §2`  | API keys with DPAPI and the AI settings contract                               |  15   |
| [ ] | `D01 T05 §3`  | The AI provenance record                                                       |  14   |
| [ ] | `D01 T05 §4`  | The explicit-send gate and the shared AI surfaces in Isotone.UI                |  17   |
| [ ] | `D01 T05 §5`  | The suite brand kit: shared palettes and styles                                |  13   |
| [ ] | `D02 T15 §1`  | AI in Stilus: the AI menu, settings, usage, and the provenance panel           |  21   |
| [ ] | `D02 T15 §2`  | Generate vector artwork from a prompt                                          |  18   |
| [ ] | `D02 T15 §3`  | Generate patterns and fill shapes                                              |  11   |
| [ ] | `D02 T15 §4`  | Generative expand and print bleed                                              |  10   |
| [ ] | `D02 T15 §5`  | AI recolor and palettes from the brand kit                                     |   9   |
| [ ] | `D02 T15 §6`  | The AI assistant: prompt to edit with undoable commands                        |  16   |
| [ ] | `D02 T15 §7`  | AI text: rewrite, translate, proofread, fit, and retype                        |  12   |
| [ ] | `D02 T15 §8`  | AI images: generate, remix, and reference images                               |  11   |
| [ ] | `D02 T15 §9`  | AI image cleanup: remove background, upscale, repair, and art style            |  10   |
| [ ] | `D02 T15 §10` | Concept to vector: sketches and images to structured vectors                   |  11   |
| [ ] | `D02 T15 §11` | The suite pipeline: Albumen to Gesso to Stilus hand-offs and shared brand kits |  16   |
| [ ] | `D02 T17 §9`  | Stilus 0.10.0 (Phase 12)                                                       |  13   |

### Phase 13 -- Stilus parity IX: legacy formats, workspace, customization, preferences, and Stilus 1.0.0

The last parity phase first reads and writes the legacy formats the operator asked to plan on 2026-09-27 ("Group 1: plan them all"), which need the complete formats layer of Phase 11: `Isotone.Core` gains the legacy raster codecs Stilus consumes first and Gesso and Albumen reuse (`D01 T08`), and Stilus imports FreeHand, Publisher, Visio, PowerPoint, the Corel and Micrografx legacy files, PICT, MET, GEM, and the other old metafiles and word-processing formats, and imports and exports the legacy rasters (`D02 T18 §1` to `§8`). It then customizes and audits the whole surface once it exists: the command palette and Preferences (`D02 T06 §12`, `§13`) move here, then workspaces, toolbars, menus and shortcut sets, the preference pages, UI appearance and diagnostics, the welcome screen and navigator, pen and touch input, hints and the project timer, object data and find and replace, QR codes and barcodes, and the accessibility and localization audit (`D02 T06 §17`) over every parity surface. It ends with `stilus-v1.0.0`, which declares the parity catalog complete.

|  ✔  | Section       | Deliverable                                                                                                         | Items |
| :-: | ------------- | ------------------------------------------------------------------------------------------------------------------- | :---: |
| [ ] | `D00 T07 §15` | Re-plan Phase 13: Stilus parity IX: legacy formats, workspace, customization, preferences, and Stilus 1.0.0         |   9   |
| [ ] | `D02 T06 §12` | The command palette and the on-canvas HUD                                                                           |   5   |
| [ ] | `D02 T06 §13` | Preferences and shortcut remapping                                                                                  |   4   |
| [ ] | `D02 T16 §1`  | Workspaces: presets, save, reset, import, and export                                                                |  17   |
| [ ] | `D02 T16 §2`  | Toolbox, toolbars, property bar, and status bar customization                                                       |  17   |
| [ ] | `D02 T16 §3`  | Menus, context menus, command search, and shortcut sets                                                             |  17   |
| [ ] | `D02 T16 §4`  | Preferences: general, selection and nodes, display, and units                                                       |  17   |
| [ ] | `D02 T16 §5`  | Preferences: files, backup, performance, GPU, and warnings                                                          |  16   |
| [ ] | `D02 T16 §6`  | UI appearance, scaling, and diagnostics                                                                             |  16   |
| [ ] | `D02 T16 §7`  | The welcome screen and the navigator                                                                                |  14   |
| [ ] | `D02 T16 §8`  | Pen, touch, and Surface Dial input                                                                                  |  14   |
| [ ] | `D02 T16 §9`  | Hints, in-app learning, and the project timer                                                                       |  14   |
| [ ] | `D02 T16 §10` | Object data, the Object Data Manager, and find and replace objects                                                  |  16   |
| [ ] | `D02 T16 §11` | QR codes and barcodes                                                                                               |  13   |
| [ ] | `D01 T08 §1`  | Bitonal and simple legacy codecs: MacPaint, CALS Type 1, GEM IMG, XPM, and Scitex CT                                |  14   |
| [ ] | `D01 T08 §2`  | Kodak Photo CD and FlashPix readers                                                                                 |  13   |
| [ ] | `D01 T08 §3`  | Windows icons, cursors, and executable icon resources                                                               |  12   |
| [ ] | `D01 T08 §4`  | Macintosh PICT: a drawing-operation reader, a writer, and a rasterizer                                              |  12   |
| [ ] | `D01 T08 §5`  | Corel and Painter proprietary rasters: CPT, RIF, and WI                                                             |  13   |
| [ ] | `D02 T18 §1`  | FreeHand import, FXG save, and SWF export                                                                           |  15   |
| [ ] | `D02 T18 §2`  | Microsoft Publisher and Visio import                                                                                |  15   |
| [ ] | `D02 T18 §3`  | PowerPoint PPT import                                                                                               |  13   |
| [ ] | `D02 T18 §4`  | Corel and Micrografx legacy: DESIGNER, Micrografx Designer, ArtShow, Presentations, R.A.V.E., and Picture Publisher |  12   |
| [ ] | `D02 T18 §5`  | Macintosh PICT and OS/2 MET import and export                                                                       |  11   |
| [ ] | `D02 T18 §6`  | GEM, Frame Vector Metafile, Lotus PIC, and NAPLPS                                                                   |  12   |
| [ ] | `D02 T18 §7`  | WordPerfect, Quattro Pro, Lotus 1-2-3, and WordStar                                                                 |  12   |
| [ ] | `D02 T18 §8`  | Legacy raster import and export in Stilus                                                                           |  14   |
| [ ] | `D02 T06 §17` | Accessibility and localization                                                                                      |   4   |
| [ ] | `D02 T17 §10` | Stilus 1.0.0 (Phase 13)                                                                                             |  15   |

### Phase 14 -- Gesso foundation: snapshot port, WPF-UI out, tiles, rendering

Gesso starts once Stilus has shipped `stilus-v1.0.0` at the end of the parity phases. The December 2025 snapshot's canvas, ruler, and container are ported onto `main` and the branch deleted, WPF-UI leaves the suite for good, Gesso starts through the shared logging and settings, its layers become tile-backed, the viewport renders the tiled composite at any zoom, the render graph composites every blend mode against reference goldens, and a ComputeSharp path matches the CPU. The codec decision is made here so file work can start the moment editing exists.

|  ✔  | Section       | Deliverable                                                                     | Items |
| :-: | ------------- | ------------------------------------------------------------------------------- | :---: |
| [ ] | `D00 T07 §16` | Re-plan Phase 14: Gesso foundation: snapshot port, WPF-UI out, tiles, rendering |  10   |
| [ ] | `D01 T13 §4`  | The Gesso map from a driven Photoshop run                                       |   4   |
| [ ] | `D03 T02 §1`  | The tiled image store                                                           |   6   |
| [ ] | `D03 T02 §2`  | The viewport on the tiled document                                              |   6   |
| [ ] | `D03 T02 §3`  | The render graph composites layers                                              |   4   |
| [ ] | `D03 T02 §4`  | Blend modes with golden tests                                                   |   4   |
| [ ] | `D03 T02 §5`  | The ComputeSharp compositing path with CPU parity                               |   5   |
| [ ] | `D03 T04 §1`  | The codec decision                                                              |   4   |

> **Superseded:** `D03 T01 §2` -- Port the snapshot canvas, ruler, and container (lapsed with todo/03-gesso/TODO-01-gesso-structure.md, superseded by todo/00-workspace/TODO-07-native-replan.md)
> **Superseded:** `D03 T01 §3` -- WPF-UI out of Gesso (lapsed with todo/03-gesso/TODO-01-gesso-structure.md, superseded by todo/00-workspace/TODO-07-native-replan.md)
> **Superseded:** `D03 T01 §5` -- Composition root on Isotone.Core (lapsed with todo/03-gesso/TODO-01-gesso-structure.md, superseded by todo/00-workspace/TODO-07-native-replan.md)

### Phase 15 -- Gesso 0.1.0: editing, files, filters, release

Gesso becomes a complete first release: Gesso records into the suite undo history and saves through the atomic document writer, both in `Isotone.Core` since Phase 3 (**Corrected 2026-09-28:** they moved there from this phase by operator decision), the About and shortcuts dialogs move to `Isotone.UI`, documents open in tabs with every edit in the history, the layers panel and core tools work, PNG, JPEG, TIFF, the native layered format, and PSD import are proven by round trips, autosave and recovery work, the core adjustments and blurs match reference goldens, the user guide is written, and `gesso-v0.1.0` ships.

|  ✔  | Section       | Deliverable                                                     | Items |
| :-: | ------------- | --------------------------------------------------------------- | :---: |
| [ ] | `D00 T07 §17` | Re-plan Phase 15: Gesso 0.1.0: editing, files, filters, release |   9   |
| [ ] | `D01 T01 §4`  | About and shortcuts dialogs move to Isotone.UI                  |   7   |
| [ ] | `D03 T03 §1`  | Documents in tabs with dirty tracking                           |   5   |
| [ ] | `D03 T03 §2`  | Every edit in the suite history                                 |   5   |
| [ ] | `D03 T03 §3`  | The layers panel                                                |   4   |
| [ ] | `D03 T03 §4`  | The tool system: move, hand, and zoom                           |   4   |
| [ ] | `D03 T03 §5`  | Selection tools                                                 |   5   |
| [ ] | `D03 T03 §6`  | Brush and eraser                                                |   4   |
| [ ] | `D03 T03 §7`  | Transform, crop, image size, and canvas size                    |   4   |
| [ ] | `D03 T03 §8`  | Fill, gradient, eyedropper, and the color panel                 |   4   |
| [ ] | `D03 T04 §2`  | PNG and JPEG open and save                                      |   8   |
| [ ] | `D03 T04 §3`  | TIFF open and save                                              |   5   |
| [ ] | `D03 T04 §4`  | The native layered format                                       |   6   |
| [ ] | `D03 T04 §5`  | PSD import                                                      |   5   |
| [ ] | `D03 T04 §6`  | Autosave and crash recovery                                     |   5   |
| [ ] | `D03 T05 §1`  | The filter pipeline                                             |   4   |
| [ ] | `D03 T05 §2`  | Core adjustments                                                |   6   |
| [ ] | `D03 T05 §3`  | Blur and sharpen                                                |   5   |
| [ ] | `D03 T06 §1`  | About, shortcuts, and help in Gesso                             |   3   |
| [ ] | `D03 T06 §2`  | Every Gesso menu command works or names its owner               |   3   |
| [ ] | `D03 T06 §4`  | Gesso's window follows the Photoshop layout map                 |   8   |
| [ ] | `D06 T01 §2`  | The Gesso user guide                                            |   4   |
| [ ] | `D03 T06 §3`  | Gesso 0.1.0                                                     |   8   |

### Phase 16 -- Gesso parity I: document, canvas, view, history, and layers

Parity starts where every later feature stands. This phase fixes how live content persists in `.gesso` (the `gesso:` namespace beside a rendered PNG fallback, so GIMP and Krita still open every file), completes the document model (8, 16, and 32-bit float, precision, pixel aspect), new-document presets and templates, every view (zoom, rotate, flip, screen modes, windows, view modes, display filters, the navigator), rulers, guides, grids, snapping, measurement, the info and histogram panels and scopes, snapshots and non-linear history, the Image menu, paste variants, and crop, then the layer model with every layer kind, the Layers panel and Layer menu, masks, clipping and vector masks, blending options with Blend If, and every blend mode the three competitors ship. It ends with `gesso-v0.2.0`.

|  ✔  | Section       | Deliverable                                                                   | Items |
| :-: | ------------- | ----------------------------------------------------------------------------- | :---: |
| [ ] | `D00 T07 §18` | Re-plan Phase 16: Gesso parity I: document, canvas, view, history, and layers |   9   |
| [ ] | `D03 T08 §1`  | The document model and the native-format contract for live content            |  17   |
| [ ] | `D03 T08 §12` | Image properties, document setup, pixel aspect, and duplicate                 |  12   |
| [ ] | `D03 T08 §2`  | New document, presets, and templates                                          |  22   |
| [ ] | `D03 T08 §3`  | Zoom, rotate view, flip view, and screen modes                                |  18   |
| [ ] | `D03 T08 §13` | Navigation gestures, print size, window behaviors, and view preferences       |  14   |
| [ ] | `D03 T08 §10` | Windows, arrangement, view modes, display filters, and the navigator          |  17   |
| [ ] | `D03 T08 §4`  | Rulers, units, and guides                                                     |  16   |
| [ ] | `D03 T08 §14` | Grids, axis grids, and snapping on the shared core                            |  14   |
| [ ] | `D03 T08 §5`  | Measure, protractor, count, and notes                                         |  19   |
| [ ] | `D03 T08 §11` | Info, histogram, sample points, and scopes                                    |  24   |
| [ ] | `D03 T08 §6`  | History extensions: snapshots, non-linear history, and saved history          |  21   |
| [ ] | `D03 T08 §7`  | The Image menu: canvas, rotation, trim, reveal, and resampling                |  25   |
| [ ] | `D03 T08 §8`  | Clipboard and paste variants                                                  |  19   |
| [ ] | `D03 T08 §9`  | Crop and straighten extensions                                                |  19   |
| [ ] | `D03 T09 §1`  | Every layer kind, locks, labels, tags, and panel filtering                    |  20   |
| [ ] | `D03 T09 §2`  | Layers panel selection, linking, visibility, order, and options               |  21   |
| [ ] | `D03 T09 §14` | Merge, stamp, rasterize with revert, matting, and boundaries                  |  21   |
| [ ] | `D03 T09 §3`  | Layer masks, mask stacks, and live masks                                      |  20   |
| [ ] | `D03 T09 §4`  | Clipping masks, child clipping, and vector masks                              |  15   |
| [ ] | `D03 T09 §5`  | Blending options, Blend If, and blend ranges                                  |  18   |
| [ ] | `D03 T09 §6`  | GIMP, Affinity, and Porter-Duff blend modes                                   |  18   |
| [ ] | `D03 T21 §1`  | Gesso 0.2.0 (Phase 16)                                                        |  15   |

### Phase 17 -- Gesso parity II: selection, channels, styles, smart objects, and artboards

With layers and masks in place, selection catches up: soft and saved selections, every marquee and lasso, the magic wand and selection by color, Color Range, the local segmentation engine and Focus Area, quick selection, foreground select and intelligent scissors, Select and Mask, modify and transform selection, and the Channels panel with spot channels and quick mask. The same phase finishes the layer stack's richer content: layer styles, embedded and linked smart objects, layer comps, align and distribute, and artboards. It ends with `gesso-v0.3.0`.

|  ✔  | Section       | Deliverable                                                                                  | Items |
| :-: | ------------- | -------------------------------------------------------------------------------------------- | :---: |
| [ ] | `D00 T07 §19` | Re-plan Phase 17: Gesso parity II: selection, channels, styles, smart objects, and artboards |   7   |
| [ ] | `D03 T10 §1`  | The selection model: soft selections, saved selections, and the selection editor             |  20   |
| [ ] | `D03 T10 §2`  | Marquee and lasso extensions                                                                 |  16   |
| [ ] | `D03 T10 §3`  | Magic wand and select by color                                                               |  16   |
| [ ] | `D03 T10 §4`  | Color Range and tonal selection                                                              |  17   |
| [ ] | `D03 T10 §6`  | The local segmentation engine and Focus Area                                                 |  16   |
| [ ] | `D03 T10 §5`  | Quick selection, selection brush, foreground select, and intelligent scissors                |  13   |
| [ ] | `D03 T10 §7`  | Select and Mask and refine selection                                                         |  22   |
| [ ] | `D03 T10 §8`  | Modify and transform selection                                                               |  15   |
| [ ] | `D03 T10 §9`  | Select menu extensions                                                                       |  10   |
| [ ] | `D03 T10 §10` | The Channels panel, spot channels, and quick mask options                                    |  21   |
| [ ] | `D03 T09 §7`  | Layer styles I: framework, shadows, glows, stroke, satin                                     |  26   |
| [ ] | `D03 T09 §8`  | Layer styles II: bevel, overlays, contours, Styles panel, ASL                                |  22   |
| [ ] | `D03 T09 §9`  | Embedded smart objects                                                                       |  16   |
| [ ] | `D03 T09 §10` | Linked smart objects, link layers, and the Resource Manager                                  |  14   |
| [ ] | `D03 T09 §11` | Layer comps and states                                                                       |  13   |
| [ ] | `D03 T09 §12` | Align, distribute, and move-tool extensions                                                  |  16   |
| [ ] | `D03 T09 §13` | Artboards with constraints                                                                   |  16   |
| [ ] | `D03 T21 §2`  | Gesso 0.3.0 (Phase 17)                                                                       |  15   |

### Phase 18 -- Gesso parity III: adjustment layers, adjustments, modes, and color

Adjustments become non-destructive layers over the suite pixel engine: every tonal and color adjustment of Photoshop, Affinity, and the GIMP Colors menu, auto corrections, analysis, every image mode and bit depth through the suite color engine, channel operations with Apply Image and Calculations, the color panels, pickers, samplers, and swatches with palette files and color libraries from user files. It ends with `gesso-v0.4.0`.

|  ✔  | Section       | Deliverable                                                                                                | Items |
| :-: | ------------- | ---------------------------------------------------------------------------------------------------------- | :---: |
| [ ] | `D00 T07 §20` | Re-plan Phase 18: Gesso parity III: adjustment layers, adjustments, modes, and color                       |   7   |
| [ ] | `D03 T11 §1`  | Adjustment layers and the Adjustments and Properties panels                                                |  26   |
| [ ] | `D03 T11 §2`  | Tonal adjustment extensions: brightness and contrast, light, levels, and curves                            |  16   |
| [ ] | `D03 T11 §11` | Auto corrections, exposure, shadows and highlights, Light EQ, and GIMP tone operations                     |  15   |
| [ ] | `D03 T11 §3`  | Color adjustments I: hue, balance, vibrance, black and white, photo filter, selective color                |  16   |
| [ ] | `D03 T11 §4`  | Color adjustments II: channel mixer, LUTs, gradient map, match and replace color, OCIO                     |  24   |
| [ ] | `D03 T11 §5`  | Color adjustments III: threshold, posterize, invert, desaturate, color to alpha, and the photo effect kind |  17   |
| [ ] | `D03 T11 §12` | GIMP color operations: exchange, rotate, color to gray, mono mixer, dither, extract, clip, and maps        |  14   |
| [ ] | `D03 T11 §6`  | Color analysis                                                                                             |   8   |
| [ ] | `D03 T11 §7`  | Image modes and bit depth                                                                                  |  23   |
| [ ] | `D03 T11 §8`  | Channel operations: split, merge, decompose, compose, apply image, calculations                            |  13   |
| [ ] | `D03 T11 §9`  | Color panels, pickers, eyedroppers, and color samplers                                                     |  21   |
| [ ] | `D03 T11 §10` | Swatches, palettes, and color libraries                                                                    |  20   |
| [ ] | `D03 T21 §3`  | Gesso 0.4.0 (Phase 18)                                                                                     |  15   |

### Phase 19 -- Gesso parity IV: the brush engine, painting, fills, gradients, and patterns

Painting is judged on its brush engine, so it gets its own phase: tips, smoothing, wet media, full dynamics, presets with ABR, Affinity, and GIMP brush import, MyPaint brushes, every painting tool, mixer and smudge, erasers, fill and stroke including GIMP's line-art fill, gradients with an on-canvas editor, patterns, and symmetry painting. It ends with `gesso-v0.5.0`.

|  ✔  | Section       | Deliverable                                                                                   | Items |
| :-: | ------------- | --------------------------------------------------------------------------------------------- | :---: |
| [ ] | `D00 T07 §21` | Re-plan Phase 19: Gesso parity IV: the brush engine, painting, fills, gradients, and patterns |   7   |
| [ ] | `D03 T12 §1`  | The brush engine I: tips, spacing, smoothing, and wet media                                   |  20   |
| [ ] | `D03 T12 §2`  | The brush engine II: dynamics                                                                 |  17   |
| [ ] | `D03 T12 §3`  | Brush presets, libraries, and tool presets                                                    |  24   |
| [ ] | `D03 T12 §4`  | MyPaint brushes                                                                               |  13   |
| [ ] | `D03 T12 §5`  | Painting tools and history brushes                                                            |  19   |
| [ ] | `D03 T12 §6`  | Mixer brush, smudge, and color replacement                                                    |  12   |
| [ ] | `D03 T12 §7`  | Erasers                                                                                       |  11   |
| [ ] | `D03 T12 §8`  | Fill and stroke                                                                               |  18   |
| [ ] | `D03 T12 §9`  | Gradients and the gradient editor                                                             |  25   |
| [ ] | `D03 T12 §10` | Patterns                                                                                      |  17   |
| [ ] | `D03 T12 §11` | Symmetry painting                                                                             |  11   |
| [ ] | `D03 T21 §4`  | Gesso 0.5.0 (Phase 19)                                                                        |  15   |

### Phase 20 -- Gesso parity V: retouching, content-aware tools, transform, warp, and liquify

Retouching builds on painting: clone and the clone source panel, healing, patch, blemish and inpainting, the content-aware engine for fill, scale, and move, toning tools, every transform tool of the three apps, warp, puppet warp and cage, perspective warp, Liquify, and frequency separation. It ends with `gesso-v0.6.0`.

|  ✔  | Section       | Deliverable                                                                                     | Items |
| :-: | ------------- | ----------------------------------------------------------------------------------------------- | :---: |
| [ ] | `D00 T07 §22` | Re-plan Phase 20: Gesso parity V: retouching, content-aware tools, transform, warp, and liquify |   7   |
| [ ] | `D03 T13 §1`  | Clone stamp and the clone source panel                                                          |  16   |
| [ ] | `D03 T13 §2`  | Healing, patch, blemish, inpainting, and red eye                                                |  18   |
| [ ] | `D03 T13 §3`  | The content-aware engine: fill, scale, and move                                                 |  17   |
| [ ] | `D03 T13 §4`  | Toning and focus tools                                                                          |  15   |
| [ ] | `D03 T13 §5`  | Free Transform and move-tool transform extensions                                               |  18   |
| [ ] | `D03 T13 §11` | The GIMP transform tools                                                                        |  16   |
| [ ] | `D03 T13 §6`  | Warp and mesh warp                                                                              |  13   |
| [ ] | `D03 T13 §7`  | Puppet warp, cage transform, and pins                                                           |  14   |
| [ ] | `D03 T13 §8`  | Perspective warp                                                                                |  11   |
| [ ] | `D03 T13 §9`  | Liquify                                                                                         |  19   |
| [ ] | `D03 T13 §10` | Frequency separation and retouching workflows                                                   |  11   |
| [ ] | `D03 T21 §5`  | Gesso 0.6.0 (Phase 20)                                                                          |  15   |

### Phase 21 -- Gesso parity VI: filters I, the filter surfaces and the engine extensions for blur, sharpen, noise, distort, and pixelate

Filters come once the layer stack can host them non-destructively. The relocated filter-catalog section (`D03 T07 §3`) runs first, then `Isotone.Core` gains the engine extensions contract and the blur, lens-blur, sharpen, denoise, distort, map, and pixelate families, and Gesso gets smart filters and live filter layers, the Filter menu with generated dialogs for every engine effect, the Filter Gallery, the Blur Gallery surface, Lens Correction and Adaptive Wide Angle, and Vanishing Point. Third-party Photoshop-compatible filter, format, and acquire plug-ins reach Gesso's Filter menu through the `D01 T09` host (`D03 T14 §11`) once the Filter menu exists. It ends with `gesso-v0.7.0`.

|  ✔  | Section       | Deliverable                                                                                                                                 | Items |
| :-: | ------------- | ------------------------------------------------------------------------------------------------------------------------------------------- | :---: |
| [ ] | `D00 T07 §23` | Re-plan Phase 21: Gesso parity VI: filters I, the filter surfaces and the engine extensions for blur, sharpen, noise, distort, and pixelate |   9   |
| [ ] | `D03 T07 §3`  | The rest of the filter catalog                                                                                                              |   4   |
| [ ] | `D01 T06 §1`  | The extensions contract: float processing, abyss policies, GEGL op ids, and on-canvas controls                                              |  17   |
| [ ] | `D01 T06 §2`  | Blur extensions                                                                                                                             |  18   |
| [ ] | `D01 T06 §3`  | Lens blur, bokeh, and the blur-gallery kernels                                                                                              |  18   |
| [ ] | `D01 T06 §4`  | Sharpen and deconvolution                                                                                                                   |  17   |
| [ ] | `D01 T06 §5`  | Noise and denoise extensions                                                                                                                |  16   |
| [ ] | `D01 T06 §6`  | Distort and projection extensions                                                                                                           |  25   |
| [ ] | `D01 T06 §7`  | Map extensions                                                                                                                              |  16   |
| [ ] | `D01 T06 §14` | Pixelate and halftone extensions                                                                                                            |  12   |
| [ ] | `D03 T14 §1`  | Smart filters, live filter layers, and non-destructive layer filters                                                                        |  25   |
| [ ] | `D03 T14 §2`  | The Filter menu, generated dialogs, presets, and Fade                                                                                       |  22   |
| [ ] | `D03 T14 §11` | Photoshop-compatible plug-in filters, formats, and acquire in Gesso                                                                         |  12   |
| [ ] | `D03 T14 §3`  | The Filter Gallery                                                                                                                          |   9   |
| [ ] | `D03 T14 §4`  | The Blur Gallery surface                                                                                                                    |  14   |
| [ ] | `D03 T14 §6`  | Lens Correction and Adaptive Wide Angle                                                                                                     |  22   |
| [ ] | `D03 T14 §7`  | Vanishing Point and live projections                                                                                                        |  14   |
| [ ] | `D03 T21 §6`  | Gesso 0.7.0 (Phase 21)                                                                                                                      |  15   |

### Phase 22 -- Gesso parity VII: filters II, render, light, stylize, artistic, generic, and GEGL

The second filter phase completes the long tail GIMP and GEGL bring: light and shadow, procedural noise, patterns and fractals, edges and stylize, the artistic set, generic and morphology filters, the lighting and flare surfaces, the GEGL operation tool and filter browser, GIMP's decor and combine effects as native commands, and Affinity's filter extras, then Gesso's own managed extension modules (`D03 T14 §12`) and the G'MIC filter collection running in the plug-in host (`D03 T14 §13`), both planned by operator decision on 2026-09-27. It ends with `gesso-v0.8.0`.

|  ✔  | Section       | Deliverable                                         | Items |
| :-: | ------------- | --------------------------------------------------- | :---: |
| [ ] | `D01 T06 §8`  | Light and shadow                                    |  24   |
| [ ] | `D01 T06 §9`  | Procedural noise and nature                         |  21   |
| [ ] | `D01 T06 §10` | Patterns and fractals                               |  18   |
| [ ] | `D01 T06 §11` | Edges and stylize                                   |  17   |
| [ ] | `D01 T06 §12` | Artistic extensions                                 |  19   |
| [ ] | `D01 T06 §13` | Generic, morphology, and channel math               |  23   |
| [ ] | `D03 T14 §5`  | Lighting and flare surfaces                         |  10   |
| [ ] | `D03 T14 §8`  | The GEGL operation tool and the filter browser      |   8   |
| [ ] | `D03 T14 §9`  | GIMP decor and combine effects as native commands   |  16   |
| [ ] | `D03 T14 §10` | Dedicated filter editors and Affinity filter extras |  17   |
| [ ] | `D03 T14 §12` | Gesso extension modules: managed filter plug-ins    |  10   |
| [ ] | `D03 T14 §13` | The G'MIC filter collection                         |  13   |
| [ ] | `D03 T21 §7`  | Gesso 0.8.0 (Phase 22)                              |  15   |

### Phase 23 -- Gesso parity VIII: the develop engine, Camera Raw, HDR, panorama, stacks, and astrophotography

Photography gets its own phase. `Isotone.Core` gains the scene-referred develop engine that Albumen will reuse, and Gesso gets the Camera Raw filter and Affinity's Develop studio with local masks, 32-bit editing and HDR display, tone mapping, the alignment engine, Merge to HDR, panoramas, image stacks and auto-blend, focus merge, astrophotography stacking, and splitting scanned photos. RAW files themselves open once Albumen's decoder is shared (`D03 T07 §11`, Phase 31). It ends with `gesso-v0.9.0`.

|  ✔  | Section       | Deliverable                                                                                                      | Items |
| :-: | ------------- | ---------------------------------------------------------------------------------------------------------------- | :---: |
| [ ] | `D00 T07 §24` | Re-plan Phase 23: Gesso parity VIII: the develop engine, Camera Raw, HDR, panorama, stacks, and astrophotography |   8   |
| [ ] | `D01 T07 §1`  | The develop pipeline core: white balance, exposure, tone, and curves                                             |  29   |
| [ ] | `D01 T07 §2`  | Presence and color: texture, clarity, dehaze, color mixer, and grading                                           |  18   |
| [ ] | `D01 T07 §3`  | Detail and optics: sharpening, noise, grain, vignette, lens, and geometry                                        |  25   |
| [ ] | `D01 T07 §4`  | The local masking engine                                                                                         |  19   |
| [ ] | `D01 T07 §5`  | Spot removal, red eye, and pet eye                                                                               |  13   |
| [ ] | `D01 T07 §6`  | Presets, snapshots, and XMP settings exchange                                                                    |  16   |
| [ ] | `D01 T07 §7`  | The tone equalizer stage                                                                                         |  18   |
| [ ] | `D03 T15 §1`  | The Camera Raw filter dialog                                                                                     |  17   |
| [ ] | `D03 T15 §13` | Camera Raw reports, overlays, view tools, workflow, presets, and Render to DNG                                   |  14   |
| [ ] | `D03 T15 §12` | The Develop studio and RAW layers                                                                                |  21   |
| [ ] | `D03 T15 §2`  | Develop masking and local adjustments surface                                                                    |  14   |
| [ ] | `D03 T15 §4`  | 32-bit HDR editing and HDR display                                                                               |  19   |
| [ ] | `D03 T15 §3`  | Tone mapping and HDR Toning                                                                                      |  20   |
| [ ] | `D03 T15 §5`  | The image alignment engine and auto-align layers                                                                 |  16   |
| [ ] | `D03 T15 §6`  | Merge to HDR                                                                                                     |  16   |
| [ ] | `D03 T15 §7`  | Panorama                                                                                                         |  18   |
| [ ] | `D03 T15 §8`  | Image stacks and auto-blend layers                                                                               |  19   |
| [ ] | `D03 T15 §9`  | Focus merge                                                                                                      |  13   |
| [ ] | `D03 T15 §10` | Astrophotography stacking                                                                                        |  20   |
| [ ] | `D03 T15 §14` | Astro filters: stretches, background extraction, calibration, color mapping, and separation                      |  10   |
| [ ] | `D03 T15 §11` | Crop and straighten scanned photos                                                                               |  10   |
| [ ] | `D03 T21 §8`  | Gesso 0.9.0 (Phase 23)                                                                                           |  15   |

### Phase 24 -- Gesso parity IX: type, paths, shapes, and vectors

Type and vectors come after the layer stack and styles they live in. The suite text engine moves from Stilus to `Isotone.Core` as Gesso becomes its second consumer, and Gesso gets text layers, character and paragraph formatting, OpenType and glyphs, styles and text commands, paths with geometry shared with Stilus, every pen and shape tool, vector layers, frames, and SVG output. It ends with `gesso-v0.10.0`.

|  ✔  | Section       | Deliverable                                                                            | Items |
| :-: | ------------- | -------------------------------------------------------------------------------------- | :---: |
| [ ] | `D00 T07 §25` | Re-plan Phase 24: Gesso parity IX: type, paths, shapes, and vectors                    |   7   |
| [ ] | `D03 T16 §1`  | Text layers on the shared text engine                                                  |  18   |
| [ ] | `D03 T16 §9`  | Type tools and on-canvas text editing                                                  |  11   |
| [ ] | `D03 T16 §5`  | Paths, the Paths panel, and path geometry in Isotone.Core                              |  20   |
| [ ] | `D03 T16 §10` | Path exchange and path commands: SVG, Illustrator, clipping paths, booleans, and align |  11   |
| [ ] | `D03 T16 §2`  | Character formatting, OpenType, glyphs, and fonts                                      |  26   |
| [ ] | `D03 T16 §3`  | Paragraph formatting and text frames                                                   |  14   |
| [ ] | `D03 T16 §4`  | Type styles and text commands                                                          |  21   |
| [ ] | `D03 T16 §6`  | Pen and path editing tools                                                             |  22   |
| [ ] | `D03 T16 §7`  | Shape layers and shape tools                                                           |  21   |
| [ ] | `D03 T16 §11` | Custom shapes, vector layers, and the Gfig job                                         |  11   |
| [ ] | `D03 T16 §8`  | Frames and vector output                                                               |  15   |
| [ ] | `D03 T21 §9`  | Gesso 0.10.0 (Phase 24)                                                                |  15   |

### Phase 25 -- Gesso parity X: formats, export, color management, and print

Formats come after the document model they must carry is complete, so each reader and writer maps onto real Gesso content and owes a fidelity proof: the File menu, screenshots and scanners, PSD and PSB write with live content and full-fidelity read, XCF read and write, modern web formats, HDR and scientific formats, PDF, EPS, SVG, and metafiles, every common and legacy raster format, format options, and metadata; then export, Save for Web and slices, color settings and soft proofing, and print with its extras. It ends with `gesso-v0.11.0`.

|  ✔  | Section       | Deliverable                                                                                   | Items |
| :-: | ------------- | --------------------------------------------------------------------------------------------- | :---: |
| [ ] | `D00 T07 §26` | Re-plan Phase 25: Gesso parity X: formats, export, color management, and print                |   8   |
| [ ] | `D03 T17 §1`  | File menu extensions: open, revert, close, and save a copy                                    |  21   |
| [ ] | `D03 T17 §15` | Place, export and overwrite semantics, notes import, Load Files into Stack, and watermarks    |  12   |
| [ ] | `D03 T17 §12` | Create from clipboard, screenshots, scanners, URLs, and archives                              |  16   |
| [ ] | `D03 T17 §2`  | PSD and PSB write: structure                                                                  |  18   |
| [ ] | `D03 T17 §13` | PSD write: live content and editability options                                               |  18   |
| [ ] | `D03 T17 §3`  | PSD read fidelity: live adjustments, styles, text, and smart objects                          |  13   |
| [ ] | `D03 T17 §4`  | GIMP XCF read                                                                                 |  16   |
| [ ] | `D03 T17 §14` | GIMP XCF write                                                                                |  11   |
| [ ] | `D03 T17 §5`  | Modern web formats: WebP, AVIF, HEIF, JPEG XL, JPEG 2000, QOI, JPEG XR                        |  21   |
| [ ] | `D03 T17 §6`  | HDR and scientific formats                                                                    |  24   |
| [ ] | `D03 T17 §7`  | Document formats: PDF import, Photoshop PDF, and PDF export                                   |  23   |
| [ ] | `D03 T17 §16` | PostScript, EPS, SVG, and metafiles                                                           |  11   |
| [ ] | `D03 T17 §8`  | Common and legacy raster formats I                                                            |  24   |
| [ ] | `D03 T17 §9`  | Legacy raster formats II and text and resource exports                                        |  24   |
| [ ] | `D03 T17 §11` | JPEG, PNG, and TIFF option extensions                                                         |  18   |
| [ ] | `D03 T17 §10` | Metadata: EXIF, IPTC, XMP, and File Info                                                      |  25   |
| [ ] | `D03 T18 §1`  | Export As and Quick Export                                                                    |  20   |
| [ ] | `D03 T18 §8`  | Layers, artboards, and comps to files and PDF, and generated image assets                     |  12   |
| [ ] | `D03 T18 §2`  | Save for Web, Web filters, and the Image Map editor                                           |  21   |
| [ ] | `D03 T18 §9`  | The Export studio: slices, per-slice formats, naming tokens, continuous export, and app icons |  11   |
| [ ] | `D03 T18 §3`  | Slices                                                                                        |  14   |
| [ ] | `D03 T18 §4`  | Color settings, policies, custom CMYK, and assign and convert                                 |  22   |
| [ ] | `D03 T18 §10` | Display color management per view and OpenColorIO                                             |   9   |
| [ ] | `D03 T18 §5`  | Soft proofing and gamut warning                                                               |  15   |
| [ ] | `D03 T18 §6`  | Print                                                                                         |  20   |
| [ ] | `D03 T18 §7`  | Print output extras, contact sheets, PDF presentation, and preflight                          |  14   |
| [ ] | `D03 T21 §10` | Gesso 0.11.0 (Phase 25)                                                                       |  15   |

### Phase 26 -- Gesso AI: editable, suite-aware, reproducible

The AI features are Gesso's own and come after the layers, masks, selections, retouching, and formats they produce and consume. On the shared AI core, Gesso maps every competitor AI job to a non-destructive, undoable, reproducible feature: the AI menu and provenance panel, the image-generation adapter, generative fill, remove, and expand, image generation, AI selection and masks, neural-filter equivalents, depth and relighting with honest limits, upscaling, distraction removal, the prompt-to-edit assistant, font matching and face landmarks, sky replacement, and the suite pipeline with the brand kit. It ends with `gesso-v0.12.0`.

|  ✔  | Section       | Deliverable                                                          | Items |
| :-: | ------------- | -------------------------------------------------------------------- | :---: |
| [ ] | `D00 T07 §27` | Re-plan Phase 26: Gesso AI: editable, suite-aware, reproducible      |   7   |
| [ ] | `D03 T19 §1`  | AI in Gesso: the AI menu, settings, usage, and the provenance panel  |  22   |
| [ ] | `D03 T19 §2`  | The image-generation adapter                                         |  17   |
| [ ] | `D03 T19 §3`  | Generative fill and generative remove                                |  17   |
| [ ] | `D03 T19 §4`  | Generative expand                                                    |  12   |
| [ ] | `D03 T19 §5`  | Generate image, background, and similar                              |  15   |
| [ ] | `D03 T19 §6`  | AI selection: subject, sky, objects, and people                      |  20   |
| [ ] | `D03 T19 §15` | AI masks everywhere: detections, mask all objects, and develop masks |  14   |
| [ ] | `D03 T19 §7`  | Neural-filter equivalents                                            |  17   |
| [ ] | `D03 T19 §14` | Depth, portrait blur, and relighting                                 |  15   |
| [ ] | `D03 T19 §8`  | Upscale and enhance                                                  |  18   |
| [ ] | `D03 T19 §9`  | Distraction and object removal                                       |  15   |
| [ ] | `D03 T19 §10` | The Gesso assistant: prompt to edit                                  |  16   |
| [ ] | `D03 T19 §11` | AI type and faces                                                    |  15   |
| [ ] | `D03 T19 §12` | Sky replacement                                                      |  12   |
| [ ] | `D03 T19 §13` | The suite pipeline and the brand kit in Gesso                        |  17   |
| [ ] | `D03 T21 §11` | Gesso 0.12.0 (Phase 26)                                              |  15   |

### Phase 27 -- Gesso parity XI: workspace, customization, preferences, and Gesso 1.0.0

The last parity phase customizes and audits the whole surface once it exists: workspaces and Preferences (`D03 T07 §17`) move here first, then workspace presets, the toolbar and options bar, menus, shortcuts, and command search, every preference page, interface appearance and language, pen and touch input, the presets manager and resource libraries, help and diagnostics, the measured performance work (`D03 T07 §18` to `§20`: a benchmark harness with a budget gate, memory, SIMD hot paths, and cold start, promoted from the backlog by operator decision on 2026-09-27), and the accessibility and localization audit (`D03 T07 §16`) over every parity surface. It ends with `gesso-v1.0.0`, which declares the parity catalog complete.

|  ✔  | Section       | Deliverable                                                                               | Items |
| :-: | ------------- | ----------------------------------------------------------------------------------------- | :---: |
| [ ] | `D00 T07 §28` | Re-plan Phase 27: Gesso parity XI: workspace, customization, preferences, and Gesso 1.0.0 |   7   |
| [ ] | `D03 T07 §17` | Workspaces, panels, and preferences                                                       |   3   |
| [ ] | `D03 T20 §1`  | Workspaces, panels, the Properties panel, and the Contextual Task Bar                     |  27   |
| [ ] | `D03 T20 §2`  | The toolbar and the options bar                                                           |  16   |
| [ ] | `D03 T20 §3`  | Menus, shortcuts, and command search                                                      |  15   |
| [ ] | `D03 T20 §4`  | Preferences I: general, tools, cursors, units, guides, and type                           |  23   |
| [ ] | `D03 T20 §9`  | Interface appearance, language, and accessibility display preferences                     |  18   |
| [ ] | `D03 T20 §5`  | Preferences II: files, performance, memory, and resources                                 |  17   |
| [ ] | `D03 T20 §6`  | Pen, touch, and input devices                                                             |  16   |
| [ ] | `D03 T20 §7`  | The presets manager and resource libraries                                                |  15   |
| [ ] | `D03 T20 §8`  | Help, learning, and diagnostics                                                           |  20   |
| [ ] | `D03 T07 §18` | Performance I: the benchmark harness and the Gesso performance budget                     |   9   |
| [ ] | `D03 T07 §19` | Performance II: memory: tile cache, compression, history, and large-document open         |  10   |
| [ ] | `D03 T07 §20` | Performance III: SIMD hot paths, parallel compositing, and cold start                     |  10   |
| [ ] | `D03 T07 §16` | Accessibility and localization                                                            |   4   |
| [ ] | `D03 T21 §12` | Gesso 1.0.0 (Phase 27): the parity catalog complete                                       |  19   |

### Phase 28 -- Albumen foundation: spine, catalog, import, RAW, library

Albumen is planned from nothing with `plan-new-feature` rigor and built on the spine the other two apps proved. The competitor survey is driven first so the plan is corrected by evidence; then the app is created on `Isotone.Core` and `Isotone.UI`, the RAW decoder is chosen with coverage, speed, and license measured, decoding is proven against a reference, the SQLite catalog and safe import land (the original-file guard joins the frozen set), and the preview cache, grid, and loupe make a 50,000-photo library usable.

|  ✔  | Section       | Deliverable                                                                | Items |
| :-: | ------------- | -------------------------------------------------------------------------- | :---: |
| [ ] | `D00 T07 §29` | Re-plan Phase 28: Albumen foundation: spine, catalog, import, RAW, library |   7   |
| [ ] | `D01 T13 §5`  | The Albumen map from Lightroom Classic's documentation                     |   5   |
| [ ] | `D04 T01 §1`  | The competitor survey, driven                                              |   4   |
| [ ] | `D04 T01 §2`  | Create the Albumen app                                                     |   8   |
| [ ] | `D04 T01 §3`  | The RAW decoder decision                                                   |   4   |
| [ ] | `D04 T01 §4`  | RAW decode with fidelity fixtures                                          |   5   |
| [ ] | `D04 T01 §5`  | The catalog database                                                       |   5   |
| [ ] | `D04 T01 §6`  | Import                                                                     |   7   |
| [ ] | `D04 T01 §7`  | Thumbnails and the preview cache                                           |   4   |
| [ ] | `D04 T01 §8`  | The library grid                                                           |   6   |
| [ ] | `D04 T01 §9`  | Loupe, compare, and filmstrip                                              |   6   |

### Phase 29 -- Albumen 0.1.0: develop, export, Edit in Gesso, release

Albumen becomes a complete first release: keywords, collections, culling, and XMP sidecars finish the library; the edit stack, the develop pipeline on the suite develop engine that Phase 23 builds (`D01 T07`), the develop panel, crop, presets, and export make it a darkroom; Edit in Gesso hands photos to Gesso over files, never over assemblies; the user guide is written; and `albumen-v0.1.0` ships with the original-file guard proven on the installed build. The Albumen parity phases (30 to 39) follow before distribution.

|  ✔  | Section       | Deliverable                                                              | Items |
| :-: | ------------- | ------------------------------------------------------------------------ | :---: |
| [ ] | `D00 T07 §30` | Re-plan Phase 29: Albumen 0.1.0: develop, export, Edit in Gesso, release |   7   |
| [ ] | `D04 T01 §10` | Keywords, collections, and smart collections                             |   4   |
| [ ] | `D04 T01 §11` | Ratings, flags, labels, and XMP sidecars                                 |   4   |
| [ ] | `D04 T01 §12` | Albumen's window follows the Lightroom Classic map                       |  10   |
| [ ] | `D04 T02 §1`  | The edit stack                                                           |   4   |
| [ ] | `D04 T02 §2`  | The develop pipeline on the suite develop engine                         |   6   |
| [ ] | `D04 T02 §3`  | The develop panel                                                        |   6   |
| [ ] | `D04 T02 §4`  | Crop and straighten                                                      |   4   |
| [ ] | `D04 T02 §5`  | Presets, copy and paste settings, and sync                               |   3   |
| [ ] | `D04 T02 §6`  | Export                                                                   |   4   |
| [ ] | `D06 T01 §3`  | The Albumen user guide                                                   |   4   |
| [ ] | `D04 T02 §7`  | Edit in Gesso                                                            |   4   |
| [ ] | `D04 T02 §8`  | Albumen 0.1.0                                                            |   8   |

### Phase 30 -- Albumen parity I: shared formats and the fast default viewer

The first pillar comes first. CAD and plotter drawings (DXF, DWG, HPGL, and CGM, the former backlog B-050 row LP-1053) join it on 2026-09-27, when the operator chose to plan the deferred work as real sections: Stilus's own readers (`D02 T14 §10` on ACadSharp, and `D02 T14 §11`) are ready since Phase 11, so they move to `Isotone.Core` here on Albumen as their second consumer (`D04 T13 §9`). Gesso's codec readers move to `Isotone.Core/Formats/` as Albumen becomes their second consumer, Albumen reads every modern, HDR, legacy, rare, document, multi-page, and RAW format the three competitors open (the rare set through the shared `D01 T08` codecs), and the Albumen Viewer ships as a second executable with a recorded startup budget and an optional resident quick-start mode: screen-size decode with prefetch and display color, registration as a capable default viewer for every format it reads, zoom and display options, folder browsing, file operations and hand-offs, image information and viewer tools, multi-page and animated images, fullscreen, and the viewer's own slideshow, with the Albumen library one keystroke away. It ends with `albumen-v0.2.0`.

|  ✔  | Section       | Deliverable                                                                               | Items |
| :-: | ------------- | ----------------------------------------------------------------------------------------- | :---: |
| [ ] | `D00 T07 §31` | Re-plan Phase 30: Albumen parity I: shared formats and the fast default viewer            |   9   |
| [ ] | `D04 T13 §1`  | The shared codec registry in Isotone.Core                                                 |  19   |
| [ ] | `D04 T13 §2`  | Modern and HDR formats in Albumen                                                         |  15   |
| [ ] | `D04 T13 §3`  | Common legacy and special raster formats                                                  |  18   |
| [ ] | `D04 T13 §8`  | Rare and historical raster formats                                                        |  21   |
| [ ] | `D04 T13 §9`  | CAD and plotter drawings: DXF, DWG, HPGL, and CGM                                         |  16   |
| [ ] | `D04 T13 §4`  | Documents and multi-page formats                                                          |  19   |
| [ ] | `D04 T13 §5`  | RAW coverage and RAW+JPEG pairs                                                           |  16   |
| [ ] | `D04 T04 §1`  | The Albumen Viewer: a second executable with a startup budget and the hand-off to Albumen |  22   |
| [ ] | `D04 T04 §17` | Resident quick-start mode                                                                 |  12   |
| [ ] | `D04 T04 §2`  | The viewer decode path: screen-size decode, prefetch, and display color                   |  17   |
| [ ] | `D04 T04 §3`  | Default viewer registration and shell integration                                         |  16   |
| [ ] | `D04 T04 §4`  | Zoom, fit, pan, magnifier, and navigator                                                  |  16   |
| [ ] | `D04 T04 §5`  | Browsing a folder in the viewer                                                           |  16   |
| [ ] | `D04 T04 §14` | Viewer window and display options                                                         |  16   |
| [ ] | `D04 T04 §6`  | File operations and hand-offs in the viewer                                               |  18   |
| [ ] | `D04 T04 §9`  | Image information, histogram, and viewer tools                                            |  18   |
| [ ] | `D04 T04 §10` | Multi-page and animated images in the viewer                                              |  12   |
| [ ] | `D04 T04 §7`  | Fullscreen and presentation                                                               |  15   |
| [ ] | `D04 T04 §8`  | Quick slideshow in the viewer                                                             |  14   |
| [ ] | `D04 T15 §1`  | Albumen 0.2.0 (Phase 30)                                                                  |  17   |

### Phase 31 -- Albumen parity II: batch tools and viewer quick edits

The third pillar follows, because the viewer's quick edits run its operations. Albumen gets its own batch engine with the Activity Manager and the one originals policy (safe by default, with the operator's opt-in in-place writes behind a verified backup taken by default), one token engine that also reads IrfanView's patterns, batch rename with undo, write formats with every per-format option, batch convert, resize, rotate, and color, text overlays and watermarks, the ACDSee and IrfanView batch edit pipeline with the tone equalizer and third-party 8BF filters, the DNG writer, batch develop and export, and the batch dialog reachable from Explorer and the viewer; then the viewer's quick edits (rotate, select, crop, resize, lossless JPEG transforms, color corrections, effects and plug-in filters, text, watermarks, and borders) and captions and info text through the token engine, all saved as new files unless the user opted in. It ends with `albumen-v0.3.0`.

|  ✔  | Section       | Deliverable                                                                      | Items |
| :-: | ------------- | -------------------------------------------------------------------------------- | :---: |
| [ ] | `D00 T07 §32` | Re-plan Phase 31: Albumen parity II: batch tools and viewer quick edits          |   7   |
| [ ] | `D04 T11 §1`  | The batch engine, the original-write policy, and the Activity Manager            |  21   |
| [ ] | `D04 T11 §2`  | The token engine                                                                 |  20   |
| [ ] | `D04 T11 §3`  | Batch rename                                                                     |  18   |
| [ ] | `D04 T13 §6`  | Write formats and per-format save options                                        |  21   |
| [ ] | `D04 T11 §4`  | Batch convert                                                                    |  18   |
| [ ] | `D04 T11 §5`  | Batch resize, rotate, and flip                                                   |  15   |
| [ ] | `D04 T11 §6`  | Batch color: exposure, profiles, and color depth                                 |  12   |
| [ ] | `D04 T11 §8`  | Text overlays and watermarks                                                     |  12   |
| [ ] | `D04 T11 §7`  | The batch edit pipeline                                                          |  22   |
| [ ] | `D04 T13 §7`  | The DNG writer                                                                   |  16   |
| [ ] | `D04 T11 §9`  | Batch develop and batch export                                                   |  10   |
| [ ] | `D04 T11 §10` | The batch dialog: file lists, profiles, and running from Explorer and the viewer |  14   |
| [ ] | `D04 T04 §11` | Quick edits I: rotate, flip, select, crop, resize, and canvas                    |  19   |
| [ ] | `D04 T04 §16` | Lossless JPEG transforms to new files, or in place on opt-in                     |  12   |
| [ ] | `D04 T04 §12` | Quick edits II: color corrections, color depth, and palettes                     |  14   |
| [ ] | `D04 T04 §15` | Quick edits III: the effects browser and viewer effects                          |  14   |
| [ ] | `D04 T04 §13` | Quick edits IV: text, watermarks, borders, and combining images                  |  13   |
| [ ] | `D04 T04 §18` | Captions and info text through the token engine                                  |  11   |
| [ ] | `D04 T15 §2`  | Albumen 0.3.0 (Phase 31)                                                         |  17   |

### Phase 32 -- Albumen parity III: browse without importing

The second pillar: any folder opens in Albumen without an import, with browsed photos cached in the catalog and a background indexer keeping thumbnails and metadata ready, a folder tree with favorites and tabs, file-list views and thumbnails, sorting, grouping, filtering, full file operations with undo, the info palette and compare, the image basket and selective browsing, an encrypted private folder, calendar browsing, a duplicate finder, and archives and folder sync. It ends with `albumen-v0.4.0`.

|  ✔  | Section       | Deliverable                                                          | Items |
| :-: | ------------- | -------------------------------------------------------------------- | :---: |
| [ ] | `D00 T07 §33` | Re-plan Phase 32: Albumen parity III: browse without importing       |   7   |
| [ ] | `D04 T05 §1`  | The browse model: folders without import, browsed and library photos |  17   |
| [ ] | `D04 T05 §2`  | The background indexer                                               |  16   |
| [ ] | `D04 T05 §3`  | The folder tree, favorites, address bar, tabs, and home page         |  14   |
| [ ] | `D04 T05 §4`  | File list views, thumbnails, and the preview pane                    |  15   |
| [ ] | `D04 T05 §5`  | Sort, group, filter, and select in browse                            |   9   |
| [ ] | `D04 T05 §6`  | File operations: copy, move, rename, delete, and undo                |  20   |
| [ ] | `D04 T05 §7`  | Info palette, properties, and compare images                         |  10   |
| [ ] | `D04 T05 §8`  | Image basket and selective browsing                                  |   9   |
| [ ] | `D04 T05 §9`  | The private folder                                                   |   9   |
| [ ] | `D04 T05 §10` | Calendar and timeline browsing                                       |  10   |
| [ ] | `D04 T05 §11` | Duplicate finder                                                     |   9   |
| [ ] | `D04 T05 §12` | Archives and folder sync                                             |  12   |
| [ ] | `D04 T15 §3`  | Albumen 0.4.0 (Phase 32)                                             |  16   |

### Phase 33 -- Albumen parity IV: library, collections, search, and the catalog

Lightroom's and ACDSee's library catches up over both browsed and imported photos: view options, a survey view and a second window, culling extensions, stacks and virtual copies, the extended filter bar, collection sets and the full smart-collection rule editor, ACDSee categories, quick and advanced search, the folders and catalog panels with offline volumes, catalog backup and maintenance, multiple catalogs, smart previews for offline editing, the dashboard, and Painter and Quick Develop. It ends with `albumen-v0.5.0`.

|  ✔  | Section       | Deliverable                                                                                    | Items |
| :-: | ------------- | ---------------------------------------------------------------------------------------------- | :---: |
| [ ] | `D00 T07 §34` | Re-plan Phase 33: Albumen parity IV: library, collections, search, and the catalog             |   7   |
| [ ] | `D04 T06 §1`  | Library view extensions: cell styles, overlays, survey, and a second window                    |  21   |
| [ ] | `D04 T06 §2`  | Culling extensions: label sets, flag and rating cycles, tagging, and auto advance              |  16   |
| [ ] | `D04 T06 §3`  | Stacks, versions, and virtual copies                                                           |  13   |
| [ ] | `D04 T06 §4`  | The filter bar extended: text, attributes, metadata columns, and presets                       |  15   |
| [ ] | `D04 T06 §5`  | Collections extended: sets, target and quick collections, and the smart-collection rule editor |  17   |
| [ ] | `D04 T06 §6`  | Categories and auto categories                                                                 |  13   |
| [ ] | `D04 T06 §7`  | Quick search and advanced search                                                               |  16   |
| [ ] | `D04 T06 §8`  | Folders and catalog panels: synchronize, relocate, missing photos, and offline volumes         |  17   |
| [ ] | `D04 T06 §9`  | Catalog backup and maintenance                                                                 |  16   |
| [ ] | `D04 T06 §10` | Multiple catalogs, catalog settings, and preview management                                    |  16   |
| [ ] | `D04 T06 §11` | Smart previews and offline editing                                                             |  11   |
| [ ] | `D04 T06 §12` | The dashboard and library statistics                                                           |  11   |
| [ ] | `D04 T06 §13` | Painter and Quick Develop                                                                      |  11   |
| [ ] | `D04 T15 §4`  | Albumen 0.5.0 (Phase 33)                                                                       |  16   |

### Phase 34 -- Albumen parity V: metadata, keywords, places, import, and capture

Metadata comes before the import extensions that apply it: every EXIF, IPTC, and XMP field read and tracked, sidecar and exported-copy writing, the opt-in embedding into originals through metadata-only rewriters, the metadata panel and properties pane, metadata presets, capture time editing, and keyword extensions; then the import window, file handling, import presets, phones and cameras over Windows Portable Devices, watched-folder auto import (the tethered workflow; tethering itself is backlog B-048), DNG conversion, scanning, and screen capture; then the map view with offline reverse geocoding and track logs. It ends with `albumen-v0.6.0`.

|  ✔  | Section       | Deliverable                                                                         | Items |
| :-: | ------------- | ----------------------------------------------------------------------------------- | :---: |
| [ ] | `D00 T07 §35` | Re-plan Phase 34: Albumen parity V: metadata, keywords, places, import, and capture |   8   |
| [ ] | `D04 T08 §1`  | The metadata model: every EXIF, IPTC, and XMP field read and tracked                |  18   |
| [ ] | `D04 T08 §8`  | Writing metadata: sidecars, pending writes, and exported copies                     |  21   |
| [ ] | `D04 T08 §9`  | Embedding metadata into originals, opt-in                                           |  23   |
| [ ] | `D04 T08 §2`  | The metadata panel and properties pane                                              |  20   |
| [ ] | `D04 T08 §3`  | Metadata presets and synchronizing metadata                                         |  11   |
| [ ] | `D04 T08 §4`  | Capture time editing                                                                |  12   |
| [ ] | `D04 T08 §5`  | Keyword extensions                                                                  |  17   |
| [ ] | `D04 T07 §1`  | The import window extended                                                          |  16   |
| [ ] | `D04 T07 §2`  | File handling on import: previews, backup copies, renaming, and destination folders |  16   |
| [ ] | `D04 T07 §3`  | Apply during import and import presets                                              |  13   |
| [ ] | `D04 T07 §4`  | Phones and cameras over Windows Portable Devices                                    |  12   |
| [ ] | `D04 T07 §5`  | Auto import from watched folders                                                    |  11   |
| [ ] | `D04 T07 §6`  | Convert to DNG                                                                      |  10   |
| [ ] | `D04 T07 §7`  | Scanning and Copy Shop                                                              |  13   |
| [ ] | `D04 T07 §8`  | Screen capture                                                                      |  12   |
| [ ] | `D04 T08 §6`  | The map view and places                                                             |  20   |
| [ ] | `D04 T08 §7`  | Track logs, geotagging, and offline reverse geocoding                               |  13   |
| [ ] | `D04 T15 §5`  | Albumen 0.6.0 (Phase 34)                                                            |  16   |

### Phase 35 -- Albumen parity VI: develop I, the panels

Develop's panels reach Lightroom and ACDSee on the suite develop engine: the extended workspace with reference view and overlays, history and snapshots, saving develop results as data, new files, or (only on the opt-in) into the original, profiles and white balance, tone curve, color mixer, point color, and color grading, detail, lens corrections, transform and calibration, effects and crop, remove and red eye on the shared content-aware solver, presets and defaults, and sync. It ends with `albumen-v0.7.0`.

|  ✔  | Section       | Deliverable                                                                                  | Items |
| :-: | ------------- | -------------------------------------------------------------------------------------------- | :---: |
| [ ] | `D00 T07 §36` | Re-plan Phase 35: Albumen parity VI: develop I, the panels                                   |   7   |
| [ ] | `D04 T09 §1`  | The develop workspace extended: tool strip, views, reference, and overlays                   |  22   |
| [ ] | `D04 T09 §2`  | History, snapshots, and the before state                                                     |  13   |
| [ ] | `D04 T09 §17` | Saving develop results: leaving develop, new files, sidecars, and opt-in writes to originals |  17   |
| [ ] | `D04 T09 §3`  | Profiles, white balance, presence, and HDR editing                                           |  16   |
| [ ] | `D04 T09 §4`  | Tone curve, color mixer, point color, color grading, and ACDSee color panels                 |  18   |
| [ ] | `D04 T09 §5`  | Detail: sharpening and noise reduction                                                       |  11   |
| [ ] | `D04 T09 §6`  | Lens corrections, DNG opcodes, and flat-field                                                |  16   |
| [ ] | `D04 T09 §7`  | Transform, Upright, calibration, and process versions                                        |  13   |
| [ ] | `D04 T09 §8`  | Effects and crop extensions                                                                  |  10   |
| [ ] | `D04 T09 §10` | Remove, heal, clone, and red eye                                                             |  12   |
| [ ] | `D04 T09 §11` | Presets and defaults extended                                                                |  18   |
| [ ] | `D04 T09 §12` | Sync, copy and paste, and auto sync extended                                                 |  12   |
| [ ] | `D04 T15 §6`  | Albumen 0.7.0 (Phase 35)                                                                     |  16   |

### Phase 36 -- Albumen parity VII: develop II, masking, ACDSee stages, soft proofing, and photo merge

Local work and the stages only ACDSee has: masking with brushes, gradients, range masks, and pixel targeting; two new stages in the suite develop engine (soft focus and skin tune, and LUTs, blend modes, and looks), whose Albumen surfaces are soft focus, skin tune, color LUTs, and develop effects, beside the Light EQ panel over the tone equalizer stage that Phase 23 already built for Gesso (`D01 T07 §7`); soft proofing; and photo merge, which moves Gesso's alignment, HDR, panorama, and focus-merge engines to `Isotone.Core`. It ends with `albumen-v0.8.0`.

|  ✔  | Section       | Deliverable                                                   | Items |
| :-: | ------------- | ------------------------------------------------------------- | :---: |
| [ ] | `D04 T09 §9`  | Masking: brushes, gradients, range masks, and pixel targeting |  21   |
| [ ] | `D01 T07 §8`  | Soft focus, glow, and skin tune stages                        |  15   |
| [ ] | `D01 T07 §9`  | Develop LUTs, blend modes, and looks                          |  15   |
| [ ] | `D04 T09 §13` | Light EQ, soft focus, and skin tune                           |  10   |
| [ ] | `D04 T09 §14` | Color LUTs, develop blend modes, and develop effects          |  10   |
| [ ] | `D04 T09 §15` | Soft proofing                                                 |   8   |
| [ ] | `D04 T09 §16` | Photo merge: HDR, panorama, and focus stacking                |  14   |
| [ ] | `D04 T15 §7`  | Albumen 0.8.0 (Phase 36)                                      |  16   |

### Phase 37 -- Albumen AI: faces, keywords, similarity, culling, and masks

AI comes after the library, metadata, and develop surfaces it feeds. Albumen maps every competitor AI job to a non-destructive, explainable feature on the shared AI core: the AI menu with the send gate and provenance, face detection through the vision model on explicit send with face naming, person keywords, and person search (recognition and the People view are backlog B-052 by the operator's decision of 2026-09-27), faces in the viewer and face regions in XMP, AI keywords, captions, and alt text, similar photos, assisted culling, AI develop masks, Enhance (denoise, raw details, super resolution), generative and distraction removal, lens blur with estimated depth, and adaptive presets with natural-language search. It ends with `albumen-v0.9.0`.

|  ✔  | Section       | Deliverable                                                                   | Items |
| :-: | ------------- | ----------------------------------------------------------------------------- | :---: |
| [ ] | `D00 T07 §37` | Re-plan Phase 37: Albumen AI: faces, keywords, similarity, culling, and masks |   7   |
| [ ] | `D04 T10 §1`  | AI in Albumen: the AI menu, the send gate, provenance, and the AI data store  |  21   |
| [ ] | `D04 T10 §2`  | Face detection through the vision model                                       |  13   |
| [ ] | `D04 T10 §3`  | Face naming, person keywords, and person search                               |  12   |
| [ ] | `D04 T10 §12` | Faces in the viewer and face regions in XMP                                   |  14   |
| [ ] | `D04 T10 §4`  | AI keywords, captions, alt text, and OCR                                      |  14   |
| [ ] | `D04 T10 §5`  | Similar photos and visual duplicates                                          |  15   |
| [ ] | `D04 T10 §6`  | Assisted culling                                                              |  12   |
| [ ] | `D04 T10 §7`  | AI masks in develop                                                           |  15   |
| [ ] | `D04 T10 §8`  | Enhance: denoise, raw details, and super resolution                           |  16   |
| [ ] | `D04 T10 §9`  | Generative and distraction removal                                            |  10   |
| [ ] | `D04 T10 §10` | Lens blur and depth                                                           |  12   |
| [ ] | `D04 T10 §11` | Adaptive presets, AI auto settings, and natural-language search               |   9   |
| [ ] | `D04 T15 §8`  | Albumen 0.9.0 (Phase 37)                                                      |  17   |

### Phase 38 -- Albumen parity VIII: export, print, slideshows, web galleries, and books

Output catches up with Lightroom's modules and ACDSee's creation tools: the extended export dialog, presets, metadata, watermarks, and post-processing, more export formats and DNG output, local publish folders, the print module with packages and templates, contact sheets, slideshows with music and PDF export (self-running EXE and screen-saver shows are backlog B-049), web galleries with upload to the user's own server, books, PDF and PowerPoint creation, and email. It ends with `albumen-v0.10.0`.

|  ✔  | Section       | Deliverable                                                                                | Items |
| :-: | ------------- | ------------------------------------------------------------------------------------------ | :---: |
| [ ] | `D00 T07 §38` | Re-plan Phase 38: Albumen parity VIII: export, print, slideshows, web galleries, and books |   7   |
| [ ] | `D04 T12 §1`  | Export extended: destinations, naming, formats, sizing, and color                          |  16   |
| [ ] | `D04 T12 §13` | Export presets, metadata, watermarks, and post-processing                                  |  19   |
| [ ] | `D04 T12 §2`  | Export formats and DNG output                                                              |  12   |
| [ ] | `D04 T12 §3`  | Publish to local folders                                                                   |  11   |
| [ ] | `D04 T12 §4`  | Print I: the print module, page setup, and the print job                                   |  17   |
| [ ] | `D04 T12 §5`  | Print II: packages, overlays, templates, and document printing                             |  17   |
| [ ] | `D04 T12 §6`  | Contact sheets                                                                             |  14   |
| [ ] | `D04 T12 §7`  | Slideshow I: templates, layout, overlays, and titles                                       |  14   |
| [ ] | `D04 T12 §8`  | Slideshow II: playback, music, transitions, and export                                     |  16   |
| [ ] | `D04 T12 §9`  | Web galleries                                                                              |  17   |
| [ ] | `D04 T12 §10` | Books                                                                                      |  14   |
| [ ] | `D04 T12 §11` | PDF and PowerPoint creation                                                                |  14   |
| [ ] | `D04 T12 §12` | Email and local sharing                                                                    |  11   |
| [ ] | `D04 T15 §9`  | Albumen 0.10.0 (Phase 38)                                                                  |  16   |

### Phase 39 -- Albumen parity IX: workspace, preferences, help, and Albumen 1.0.0

The last parity phase customizes and audits the whole surface once it exists: modes and the module picker, toolbars, menus, pane layout, saved workspaces, and touch, the keymap with its alternative key sets, every preference page with the Originals group over the one opt-in policy, settings storage and portable mode with the administrator overlay that can lock the opt-ins off, help, languages, and updates, themes, external editors (with the suite's opt-in update check, `D05 T01 §4`, moved here from the distribution phase on 2026-09-27 because Albumen's Help menu is its first consumer), and the accessibility and localization audit (`D04 T02 §9`, moved here from the old Phase 32) over every parity surface. It ends with `albumen-v1.0.0`, which declares the parity catalog complete.

|  ✔  | Section       | Deliverable                                                                          | Items |
| :-: | ------------- | ------------------------------------------------------------------------------------ | :---: |
| [ ] | `D00 T07 §39` | Re-plan Phase 39: Albumen parity IX: workspace, preferences, help, and Albumen 1.0.0 |   7   |
| [ ] | `D04 T14 §1`  | Modes, the module picker, and panels                                                 |  12   |
| [ ] | `D04 T14 §2`  | Toolbars, menus, pane layout, saved workspaces, and touch                            |  17   |
| [ ] | `D04 T14 §3`  | The keymap and shortcuts                                                             |  15   |
| [ ] | `D04 T14 §4`  | Preferences I: general, interface, file handling, and the viewer and browse pages    |  15   |
| [ ] | `D04 T14 §5`  | Preferences II: performance, caches, color management, and display                   |  12   |
| [ ] | `D04 T14 §6`  | Settings storage, portable mode, and migration                                       |  13   |
| [ ] | `D04 T14 §10` | Originals: the opt-in write settings                                                 |  12   |
| [ ] | `D05 T01 §4`  | The update check                                                                     |   4   |
| [ ] | `D04 T14 §7`  | Help, learning, languages, and updates                                               |  13   |
| [ ] | `D04 T14 §8`  | Themes and appearance                                                                |   8   |
| [ ] | `D04 T14 §9`  | External editors                                                                     |  15   |
| [ ] | `D04 T02 §9`  | Accessibility and localization                                                       |   3   |
| [ ] | `D04 T15 §10` | Albumen 1.0.0 (Phase 39): the parity catalog complete                                |  19   |

### Phase 40 -- Distribution and the suite bundle

With all three apps released, Albumen at its parity release 1.0.0 (Phase 39), distribution catches up: signing (waiting on the operator's certificate through its `Needs:` line), win-arm64 builds, winget manifests, the install and troubleshooting guides, and the first suite bundle, `isotone-v1.0.0`, which carries each app at its own version. The README shows the real apps and the guides are published as a site. The opt-in update check shared by every app (`D05 T01 §4`) runs earlier, in Phase 39, where Albumen's Help menu consumes it first.

|  ✔  | Section      | Deliverable                         | Items |
| :-: | ------------ | ----------------------------------- | :---: |
| [ ] | `D05 T01 §2` | Sign binaries and installers        |   5   |
| [ ] | `D05 T01 §3` | win-arm64 publish and installers    |   5   |
| [ ] | `D05 T01 §5` | winget manifests                    |   5   |
| [ ] | `D06 T01 §4` | Install and troubleshooting guides  |   4   |
| [ ] | `D05 T01 §6` | The suite bundle: isotone-v1.0.0    |   7   |
| [ ] | `D06 T02 §2` | README images from real captures    |   3   |
| [ ] | `D06 T02 §3` | The user guides as a published site |   4   |

### Phase 41 -- Tinctura foundation: the plan, the identity, and Tinctura 0.1.0

Tinctura, the color picker and color studio, is one of the three apps the operator added on 2026-10-23 ("let's als oinclude planning for 3 more additions to the suite"), after the first suite release and before the post-release phases. Tinctura runs first of the three new apps because it is the smallest and because its system-wide picker is the one Capio moves into `Isotone.Core` next. The campaign plans it here, just ahead of building it (`D07 T01`): the name pre-screen, the job and fence, the competitor survey and parity catalog, the layout map and section design, and the accent, icon, and splash, design first; then `D07 T01 §5` authors this phase's remaining files, from the app spine to `tinctura-v0.1.0`, and places them in this table after it.

|  ✔  | Section      | Deliverable                                                  | Items |
| :-: | ------------ | ------------------------------------------------------------ | :---: |
| [ ] | `D07 T01 §1` | Tinctura: the name, the job, and the identity                |   7   |
| [ ] | `D07 T01 §2` | Tinctura: the competitor survey and the parity catalog       |   6   |
| [ ] | `D07 T01 §3` | Tinctura: the section design and the layout map              |   6   |
| [ ] | `D07 T01 §4` | Tinctura: the accent, the icon, and the splash, design first |   5   |
| [ ] | `D07 T01 §5` | Tinctura: author the foundation and 0.1.0 files              |   9   |

### Phase 42 -- Tinctura parity and Tinctura 1.0.0

With the `tinctura-v0.1.0` release candidate complete (its publication may still wait on the operator's credentials, which never holds this phase), `D07 T01 §6` authors this phase's files against it: every remaining row of `docs/parity/tinctura-parity.md`, the workspace, preferences, and help, the accessibility and localization audit, and the releases through `tinctura-v1.0.0`, which joins the `isotone-v1.1.0` suite bundle (`D05 T01 §7`). The authored sections follow it in this table.

|  ✔  | Section      | Deliverable                                 | Items |
| :-: | ------------ | ------------------------------------------- | :---: |
| [ ] | `D07 T01 §6` | Tinctura: author the parity and 1.0.0 files |   6   |

### Phase 43 -- Capio foundation: the plan, the identity, and Capio 0.1.0

Capio, the screenshot and screen recording app, is one of the three apps the operator added on 2026-10-23 ("let's als oinclude planning for 3 more additions to the suite"), after the first suite release and before the post-release phases. Capio follows Tinctura, whose picker it moves into `Isotone.Core` instead of copying. The campaign plans it here, just ahead of building it (`D08 T01`): the name pre-screen, the job and fence, the competitor survey and parity catalog, the layout map and section design, and the accent, icon, and splash, design first; then `D08 T01 §5` authors this phase's remaining files, from the app spine to `capio-v0.1.0`, and places them in this table after it.

|  ✔  | Section      | Deliverable                                               | Items |
| :-: | ------------ | --------------------------------------------------------- | :---: |
| [ ] | `D08 T01 §1` | Capio: the name, the job, and the identity                |   7   |
| [ ] | `D08 T01 §2` | Capio: the competitor survey and the parity catalog       |   6   |
| [ ] | `D08 T01 §3` | Capio: the section design and the layout map              |   6   |
| [ ] | `D08 T01 §4` | Capio: the accent, the icon, and the splash, design first |   5   |
| [ ] | `D08 T01 §5` | Capio: author the foundation and 0.1.0 files              |   9   |

### Phase 44 -- Capio parity and Capio 1.0.0

With the `capio-v0.1.0` release candidate complete (its publication may still wait on the operator's credentials, which never holds this phase), `D08 T01 §6` authors this phase's files against it: every remaining row of `docs/parity/capio-parity.md`, the workspace, preferences, and help, the accessibility and localization audit, and the releases through `capio-v1.0.0`, which joins the `isotone-v1.1.0` suite bundle (`D05 T01 §7`). The authored sections follow it in this table.

|  ✔  | Section      | Deliverable                              | Items |
| :-: | ------------ | ---------------------------------------- | :---: |
| [ ] | `D08 T01 §6` | Capio: author the parity and 1.0.0 files |   6   |

### Phase 45 -- Folium foundation: the plan, the identity, and Folium 0.1.0

Folium, the page layout and publishing app, is one of the three apps the operator added on 2026-10-23 ("let's als oinclude planning for 3 more additions to the suite"), after the first suite release and before the post-release phases. Folium, the largest of the three, comes last, on the type engine, PDF writer, color management, and decoders the suite already has. The campaign plans it here, just ahead of building it (`D09 T01`): the name pre-screen, the job and fence, the competitor survey and parity catalog, the layout map and section design, and the accent, icon, and splash, design first; then `D09 T01 §5` authors this phase's remaining files, from the app spine to `folium-v0.1.0`, and places them in this table after it.

|  ✔  | Section      | Deliverable                                                | Items |
| :-: | ------------ | ---------------------------------------------------------- | :---: |
| [ ] | `D09 T01 §1` | Folium: the name, the job, and the identity                |   7   |
| [ ] | `D09 T01 §2` | Folium: the competitor survey and the parity catalog       |   6   |
| [ ] | `D09 T01 §3` | Folium: the section design and the layout map              |   6   |
| [ ] | `D09 T01 §4` | Folium: the accent, the icon, and the splash, design first |   5   |
| [ ] | `D09 T01 §5` | Folium: author the foundation and 0.1.0 files              |   9   |

### Phase 46 -- Folium parity and Folium 1.0.0

With the `folium-v0.1.0` release candidate complete (its publication may still wait on the operator's credentials, which never holds this phase), `D09 T01 §6` authors this phase's files against it: every remaining row of `docs/parity/folium-parity.md`, the workspace, preferences, and help, the accessibility and localization audit, and the releases through `folium-v1.0.0`, which joins the `isotone-v1.1.0` suite bundle (`D05 T01 §7`). The authored sections follow it in this table.

|  ✔  | Section      | Deliverable                               | Items |
| :-: | ------------ | ----------------------------------------- | :---: |
| [ ] | `D09 T01 §6` | Folium: author the parity and 1.0.0 files |   6   |

### Phase 47 -- Gesso and Stilus after their releases: imports through shared decoders

After the suite release (Phase 40), Gesso opens camera RAW files through the decoder Albumen shares once it moves to `Isotone.Core` (`D04 T01 §4`), developing them through the suite develop engine (`D01 T07 §1`) into Gesso's Develop studio; until then the Camera Raw filter of Phase 23 works on open layers. Three of this phase's former rows moved into the Gesso parity phases on 2026-09-26 without changing address: the filter catalog (`D03 T07 §3`) to Phase 21, and workspaces (`D03 T07 §17`) and the accessibility and localization audit (`D03 T07 §16`) to Phase 27. The legacy Gesso roadmap's other entries were promoted into the parity phases or wait in [`backlog.md`](./backlog.md). Stilus follows on the same shared code (operator decision 2026-09-27, "Group 1: plan them all"): GIMP XCF import on the XCF core it moves out of Gesso's reader (`D02 T18 §9`) and camera RAW import with the RAW Lab on the moved decoder and the develop engine (`D02 T18 §10`), released as `stilus-v1.1.0` (`D02 T17 §11`); neither can run before Stilus 1.0.0 without copying another app's code, so they wait here rather than in a new phase.

|  ✔  | Section       | Deliverable                                      | Items |
| :-: | ------------- | ------------------------------------------------ | :---: |
| [ ] | `D03 T07 §11` | RAW import through the shared decoder            |   4   |
| [ ] | `D02 T18 §9`  | GIMP XCF import in Stilus on the shared XCF core |   9   |
| [ ] | `D02 T18 §10` | Camera RAW import and the RAW Lab                |  15   |
| [ ] | `D02 T17 §11` | Stilus 1.1.0 (Phase 47)                          |  14   |

### Phase 48 -- Suite automation after the first release: actions, scripting, extensions, the command line, and batch

With every app released, the suite bundled (Phase 40), and the shared-decoder imports shipped (Phase 47), the automation the operator deferred to after the first release on 2026-09-26 runs as real sections, because on 2026-09-27 the operator worried "features will be left behind" and chose to plan it rather than keep it in the backlog. It is one suite-wide system in `Isotone.Core` and `Isotone.UI` (`D01 T10`), built first because all three apps consume it: recorded actions with conditional steps and playback as one undo step, the Actions panel and action files (Photoshop ATN import; Isotone action files are the format), C# scripting through Roslyn (MIT, already referenced by Gesso's scripting project; the one scripting language, chosen over Python through pythonnet and JavaScript through Jint or ClearScript, with every other language driving the apps through the automation server), the script editor and console, the automation server with the MCP server behind per-category permissions, the extension SDK beside the 8BF host of `D01 T09`, the command line, and the batch runner with droplets on Albumen's job engine moved to `Isotone.Core` (Albumen's own batch tools stay in `D04 T11`). Each app then gets its object model and automation surfaces (`D02 T19`, `D03 T22`, `D04 T17`), and the phase ends with `stilus-v1.2.0`, `gesso-v1.1.0`, and `albumen-v1.1.0`.

|  ✔  | Section       | Deliverable                                                                                                             | Items |
| :-: | ------------- | ----------------------------------------------------------------------------------------------------------------------- | :---: |
| [ ] | `D00 T07 §40` | Re-plan Phase 48: Suite automation after the first release: actions, scripting, extensions, the command line, and batch |  11   |
| [ ] | `D01 T10 §1`  | The action model, the recorder, and playback                                                                            |  18   |
| [ ] | `D01 T10 §2`  | The Actions panel in Isotone.UI                                                                                         |  15   |
| [ ] | `D01 T10 §3`  | Action files and the action library                                                                                     |  16   |
| [ ] | `D01 T10 §4`  | The scripting host                                                                                                      |  18   |
| [ ] | `D01 T10 §5`  | The script editor and console                                                                                           |  17   |
| [ ] | `D01 T10 §6`  | The automation server and the MCP server                                                                                |  15   |
| [ ] | `D01 T10 §7`  | The extension SDK and the extension manager                                                                             |  16   |
| [ ] | `D01 T10 §8`  | The command line                                                                                                        |  13   |
| [ ] | `D01 T10 §9`  | The suite batch runner and droplets                                                                                     |  17   |
| [ ] | `D02 T19 §1`  | The Stilus object model and recordable commands                                                                         |  15   |
| [ ] | `D02 T19 §2`  | Scripts, extensions, and macros in Stilus documents                                                                     |  14   |
| [ ] | `D02 T19 §3`  | Batch processing and the command line in Stilus                                                                         |  12   |
| [ ] | `D02 T17 §12` | Stilus 1.2.0 (Phase 48)                                                                                                 |  16   |
| [ ] | `D03 T22 §1`  | The Gesso object model, recordable commands, and actions in Gesso                                                       |  17   |
| [ ] | `D03 T22 §2`  | Scripts in Gesso                                                                                                        |  14   |
| [ ] | `D03 T22 §3`  | Procedures and plug-ins in Gesso                                                                                        |  16   |
| [ ] | `D03 T22 §4`  | Extensions, the MCP server, and remote connections in Gesso                                                             |  12   |
| [ ] | `D03 T22 §5`  | Batch, droplets, the Image Processor, and headless runs                                                                 |  14   |
| [ ] | `D03 T22 §6`  | Variables and data sets                                                                                                 |  10   |
| [ ] | `D03 T21 §13` | Gesso 1.1.0 (Phase 48)                                                                                                  |  18   |
| [ ] | `D04 T17 §1`  | Recorded actions in Albumen                                                                                             |  16   |
| [ ] | `D04 T17 §2`  | Albumen extension points                                                                                                |  14   |
| [ ] | `D04 T17 §3`  | The Albumen command line                                                                                                |  15   |
| [ ] | `D04 T15 §11` | Albumen 1.1.0 (Phase 48)                                                                                                |  19   |

### Phase 49 -- Video, audio, and animation after the first release

Video, audio, and frame animation were deferred with automation and are planned the same way (operator decision 2026-09-27, "features will be left behind"). The suite media stack comes first (`D01 T11`): Windows Media Foundation through Vortice.MediaFoundation (MIT, part of the Vortice.Windows family the operator approved on 2026-09-27) for decoding, encoding, and playback, XAudio2 through Vortice.XAudio2 for mixed audio, and an optional FFmpeg the user installs, run as an external process and never bundled or linked, for the containers Media Foundation cannot read (FLV among them), so either an LGPL or a GPL build is compatible and no patent-encumbered codec ships in Isotone's installers. Gesso then gains video layers, the Timeline, audio tracks, Render Video, frame animation with onion skin and tweening, animated GIF, APNG, WebP, MNG, and FLI authoring, and the animation filters (`D03 T23`); Albumen gains video and audio in the library, browse, the viewer, Media mode, image audio, trimming and frame extraction, and video slideshows, always writing new files unless the originals opt-in is on (`D04 T16`). It ends with `gesso-v1.2.0` and `albumen-v1.2.0`.

|  ✔  | Section       | Deliverable                                                           | Items |
| :-: | ------------- | --------------------------------------------------------------------- | :---: |
| [ ] | `D00 T07 §41` | Re-plan Phase 49: Video, audio, and animation after the first release |   9   |
| [ ] | `D01 T11 §1`  | The media stack decision and decoding                                 |  17   |
| [ ] | `D01 T11 §2`  | Playback, the audio engine, and the media clock                       |  14   |
| [ ] | `D01 T11 §3`  | Encoding: render video and audio                                      |  15   |
| [ ] | `D01 T11 §4`  | The MediaTransport surface in Isotone.UI                              |  13   |
| [ ] | `D03 T23 §1`  | Video layers and opening video                                        |  21   |
| [ ] | `D03 T23 §2`  | The Timeline panel                                                    |  17   |
| [ ] | `D03 T23 §3`  | Audio tracks and render video                                         |  16   |
| [ ] | `D03 T23 §4`  | Frame animation, onion skin, and tweening                             |  18   |
| [ ] | `D03 T23 §5`  | Animated formats: GIF, APNG, WebP, MNG, and FLI authoring             |  16   |
| [ ] | `D03 T23 §6`  | Animation filters and temporal blur                                   |  13   |
| [ ] | `D03 T21 §14` | Gesso 1.2.0 (Phase 49)                                                |  18   |
| [ ] | `D04 T16 §1`  | Video and audio in the library and browse                             |  14   |
| [ ] | `D04 T16 §2`  | Video and audio playback in the viewer and the loupe                  |  16   |
| [ ] | `D04 T16 §3`  | Trim, poster frame, frame extraction, and video export                |  14   |
| [ ] | `D04 T16 §4`  | Media mode                                                            |  14   |
| [ ] | `D04 T16 §5`  | Image audio                                                           |  14   |
| [ ] | `D04 T16 §6`  | Video in slideshows and slideshow video export                        |  12   |
| [ ] | `D04 T15 §12` | Albumen 1.2.0 (Phase 49)                                              |  19   |

### Phase 50 -- On-device models and the GPU develop path

Two accelerations wait for the apps to be complete (operator decision 2026-09-27, "features will be left behind"). On-device models (`D01 T12`) run through ONNX Runtime with the DirectML execution provider (MIT) and a CPU fallback, behind the same AI task seam as the OpenRouter path of `D01 T05`, which stays the default: a model catalog records each model's source, SHA-256, and license, accepts only permissive or GPL-compatible licenses, downloads only on an explicit user action, and tests run on tiny fixture models; Gesso (`D03 T19 §16`, `§17`) and Albumen (`D04 T10 §13`) consume it. The GPU develop path (`D01 T07 §10` to `§12`) moves the ComputeSharp device of `D03 T02 §5` into `Isotone.Core` and runs every develop stage on the GPU with CPU parity within 1/255 and measured budgets. It ends with `gesso-v1.3.0` and `albumen-v1.3.0`.

|  ✔  | Section       | Deliverable                                                                | Items |
| :-: | ------------- | -------------------------------------------------------------------------- | :---: |
| [ ] | `D00 T07 §42` | Re-plan Phase 50: On-device models and the GPU develop path                |   9   |
| [ ] | `D01 T12 §1`  | The local inference runtime                                                |  14   |
| [ ] | `D01 T12 §2`  | The model catalog, downloads, and license records                          |  15   |
| [ ] | `D01 T12 §3`  | The Model Manager surface in Isotone.UI                                    |  14   |
| [ ] | `D01 T12 §4`  | Task adapters: segmentation, inpainting, upscaling, denoise, and depth     |  12   |
| [ ] | `D01 T07 §10` | The GPU compute device in Isotone.Core                                     |  12   |
| [ ] | `D01 T07 §11` | Develop stages on the GPU with CPU parity                                  |  13   |
| [ ] | `D01 T07 §12` | GPU masks, the extended stages, and measured budgets                       |  13   |
| [ ] | `D03 T19 §16` | On-device models in Gesso: remove, selection, star separation, and normals |  17   |
| [ ] | `D03 T19 §17` | On-device photo models: motion blur reduction, mixed light, and SDR to HDR |  13   |
| [ ] | `D03 T21 §15` | Gesso 1.3.0 (Phase 50)                                                     |  19   |
| [ ] | `D04 T10 §13` | On-device models in Albumen: offline denoise, keywords, and similarity     |  16   |
| [ ] | `D04 T15 §13` | Albumen 1.3.0 (Phase 50)                                                   |  19   |

### Phase 51 -- Albumen's remaining formats and the Isotone suite 1.1.0

The last formats IrfanView and ACDSee open that had no GPL-compatible reader are planned by the routes the operator chose on 2026-09-27 ("features will be left behind"): Flash SWF's first frame through an own parser (FLV already plays through Phase 49's media stack), ECW, MrSID, JPM, and MRC through an optional GDAL the user installs with its driver plug-ins, run as an external process and never bundled (the Ghostscript pattern of `D02 T14 §9`), disabled and explained when absent, and the undocumented layered formats of Artweaver, BodyPaint 3D, Gemstone, and ACDSee through clean-room analysis of sample files (operator approval 2026-09-27), each with an exit that reroutes a format whose structure or driver cannot be established; CAD and plotter drawings already landed in Phase 30 (`D04 T13 §9`) on Stilus's moved readers. Albumen releases `albumen-v1.4.0`, and the second suite bundle, `isotone-v1.1.0`, carries Stilus 1.2.0, Gesso 1.3.0, and Albumen 1.4.0 at their own versions.

|  ✔  | Section       | Deliverable                                                                        | Items |
| :-: | ------------- | ---------------------------------------------------------------------------------- | :---: |
| [ ] | `D04 T13 §10` | Flash SWF: the first frame through an own parser                                   |  15   |
| [ ] | `D04 T13 §11` | ECW, MrSID, JPM, and MRC through an optional GDAL                                  |  16   |
| [ ] | `D04 T13 §12` | Artweaver, BodyPaint 3D, Gemstone GSD, and ACDSee ACDC through clean-room analysis |  17   |
| [ ] | `D04 T15 §14` | Albumen 1.4.0 (Phase 51)                                                           |  19   |
| [ ] | `D05 T01 §7`  | The suite bundle: isotone-v1.1.0                                                   |   9   |

### Phase 99 -- Manual: operator-only steps

No agent runner takes rows from this phase. Each row is a click path, a purchase, or a taste call the operator performs from the steps in `todo/99-manual/`; an agent verifies the public proof afterward and review stamps the evidence like any other row. Each row carries `**Requires:** operator` (declared-only since `D00 T01 §2`), so `query ready` lists a row whose dependencies are met as runnable elsewhere and runners skip it; only `query ready --context operator` lists it as runnable. The operator works them alongside the numbered phases, not after them: `D02 T05 §4` (Stilus 0.1.0, Phase 3) depends on the download storage of `D99 T01 §8`, because a tag release fails by design until its secrets exist (operator decisions 2026-09-27 on ownership and distribution added `D99 T01 §6` to `§10`).

|  ✔  | Section       | Deliverable                                  | Items |
| :-: | ------------- | -------------------------------------------- | :---: |
| [ ] | `D99 T01 §1`  | About bar, topics, and social preview        |   7   |
| [ ] | `D99 T01 §2`  | Branch protection with the required checks   |   5   |
| [ ] | `D99 T01 §3`  | A code-signing certificate                   |   6   |
| [ ] | `D99 T01 §4`  | Confirm the icon art licenses                |   3   |
| [ ] | `D99 T01 §5`  | Choose each app's accent color               |   3   |
| [ ] | `D99 T01 §6`  | Assign the copyright to Rizonetech (Pty) Ltd |   6   |
| [ ] | `D99 T01 §7`  | Trademark clearance and CIPC filing          |   6   |
| [ ] | `D99 T01 §8`  | Download storage and the release secrets     |   8   |
| [ ] | `D99 T01 §9`  | Decide the product page URLs                 |   5   |
| [ ] | `D99 T01 §10` | Decide on a CLA before outside contributions |   6   |
