# TODO System -- Format Spec

The `todo/` tree is the live execution plan for the Isotone Graphics Suite: Stilus (vector), Gesso (raster), Albumen (darkroom), and the shared `isotone::core` they consume. Markdown is canonical; the graph cache is a derived read-only projection rebuilt by `scripts/todo-graph.py`.

One rule governs everything below: **a TODO section must be implementable by someone with zero conversation context.** A fresh session starts with none, and a session that hits the usage limit resumes cold. If a section only makes sense to someone who was in the room, it is not done.

This system is a port of the Resolute TODO system (2026-09-26), which was itself a port of the ScratchPad and Intelligent Notepad ones. History comments in `scripts/` name sections from those repos (`D00 T04 §21` and the like); those are provenance for why a rule exists, not live references here.

## Tree shape

```
todo/
├── README.md               this file
├── TODO-00-INDEX.md        root index -- domain order + active work
├── implementation-plan.md  phase plan, the front door for a run (boxes derived)
├── budget.json             the budget decisions and their history (no caps since 2026-09-27)
├── backlog.md              deferred ideas, one line each; never sections, never runnable, never dropped silently
├── .warning-baseline       accepted warnings; a NEW warning fails validate
├── .design-baseline        surface sections still exempt from the Design line; only shrinks
├── 00-workspace/
│   ├── INDEX.md            domain index -- every TODO in this domain
│   ├── TODO-01-<short-name>.md
│   └── TODO-02-<short-name>.md
├── 01-core/
└── …
```

Domains are flat-numbered and ordered by allocation sequence. Each maps to a build area; the mapping lives in `TODO-00-INDEX.md` and in each domain's `INDEX.md`. The tooling reads domain names from the tree and never hardcodes them: a directory `NN-kebab-name/` holding an `INDEX.md` is a domain. Numbers are stable addresses: a new domain appends after the last one, because `DNN` cross-references encode them.

The domains are `00-workspace` (toolchain, gates, CI, this system), `01-core` (`isotone::core` and `isotone::ui`, only what two apps need), `02-stilus`, `03-gesso`, `04-albumen`, `05-release` (per-app packaging, signing, tags, and the suite bundle), `06-docs` (developer and user documentation), and `99-manual` (operator-only rows, numbered apart from the allocation sequence as ScratchPad's is). `TODO-00-INDEX.md` is the authority for which exist today.

**Naming:** `TODO-NN-short-name.md`, where `NN` is the next free number *within that domain*. Numbers are local to the domain and never reused. Renaming a file is safe: the stable `id` in frontmatter is what cross-references resolve against.

## Frontmatter

Every TODO file opens with YAML frontmatter. Five required fields, four optional. That is the whole schema: resist adding more.

```yaml
---
schema_version: 1
id: stilus-path-editing               # stable, kebab-case, globally unique, survives renames
domain: 02-stilus                     # must match the containing directory
status: draft                        # draft | active | blocked | done | superseded
title: "TODO-01 -- Path Editing"
depends_on: []                       # optional -- whole-TODO edges; prefer section edges
frozen: false                        # optional -- true when the file touches a frozen behavior
track: N1                            # optional -- build-area reference
superseded_by: other-todo-id         # optional -- set with status: superseded
---
```

`id` rules: lowercase `a-z0-9-`, 2-60 chars, starts with a letter, no trailing dash. It is the key every cross-reference and the graph cache resolve against, so it must not change once other files point at it.

## File anatomy

```markdown
---
(frontmatter)
---

# TODO-01 -- Toolchain and Gates

> **Goal:** One paragraph. What is true when this file is finished, in plain terms.

> [!IMPORTANT]
> **Current state (verified YYYY-MM-DD):** What exists RIGHT NOW, before this TODO runs. Without this the implementer has to grep the repo to find the starting line. Name real files and real gaps. The `## Current state` heading is optional and exists for addressability: sections that must cite the block name the heading, and files that need no citation keep the unheaded shape.

## Inputs

- [`native/core/CMakeLists.txt`](…) -- exists; §2 adds the compiler hardening flags
- [`standards/cpp.md`](…) -- the C++23 conventions this file builds to
- -> XREF: [`03-gesso/TODO-01 §4`](…) -- consumes the gate this section builds

## Outcome

- Bullet list. Each bullet is an observable end state, not an activity.
- "Every native target builds Debug, Release, and dist for x64 and ARM64 with `/W4 /WX /permissive-`" -- good.
- "Improve code quality" -- bad.

**Adjacency:** list=not-applicable (a gate script has no records to browse); document=not-applicable (no printed output in this file); settings=applicable @ D00 T01 §4; reporting=applicable @ D00 T01 §5; notifications=not-applicable (a local gate notifies nobody); permissions=not-applicable (single-user desktop toolchain, no roles); audit=not-applicable (git history is the audit for a script); exchange=not-applicable (nothing imports or exports here); reverse=applicable @ D00 T01 §6

## Implementation Order

| Order | Section | Deliverable                               | Depends On | Status |
| :---: | :-----: | ----------------------------------------- | ---------- | :----: |
|   1   |   §1    | Toolchain pin and presets                 | --         |  [x]   |
|   2   |   §2    | Warnings-as-errors over every target      | §1         |  [ ]   |
|   3   |   §3    | One-command build for every preset        | §1         |  [ ]   |

---

## 1. Toolchain Pin and Presets

One paragraph of context: why this section exists and what it must not break.

- [ ] `native/toolchain.json` pins the Visual Studio toolset and `native/CMakePresets.json` lists every preset. Done when: `pwsh scripts/dev-env.ps1 -Check -Arch x64` exits 0 and `cmake --workflow --preset x64-release` inside `dev-env.ps1` exits 0. Cheaper substitute: unpinned ambient compiler tools.
- [ ] Another concrete item. Max 30 per section. See Work items below.
- [ ] Commit: `"build(workspace): pin the native toolchain and presets"`

**Test checkpoint:** `pwsh scripts/dev-env.ps1 -Arch x64 -Run 'Push-Location native; cmake --workflow --preset x64-release; Pop-Location'` exits 0 on a configured machine; editing `native/toolchain.json` to an absent toolset version makes `dev-env.ps1 -Check` exit non-zero naming the mismatch.

> **Verified:** 2026-10-23 | §1 | x64-release 0 · toolchain 14.52.37025 · negative probe exit 1

## 2. …

## Verification

- [ ] `pwsh scripts/check-all.ps1` -- exits 0: native presets build and test clean, TODO gates green
- [ ] `python scripts/todo-graph.py validate` clean
```

### Sections appear in numerical order, and `## Verification` comes last

`## 1.` through `## N.` run in order down the file, with `## Verification` after all of them. New sections go in numerical position, not appended after `## Verification`: appending is what strands a section where no top-to-bottom reader finds it. The validator does not check this yet, so check it by eye when you add a section.

### The Implementation Order table IS the dependency graph

Every `## N.` body section has exactly one table row, and every row has exactly one body section. The graph script enforces both directions. `Depends On` uses the cross-reference notation below; `--` means no dependency.

`Status` is the section's own completion state and flips to `[x]` **only** when a `Verified:` stamp covering that section exists. The two are checked together.

## Cross-reference notation

| Form         | Means                                 | Example      |
| ------------ | ------------------------------------- | ------------ |
| `§N`         | Section N of this same file           | `§3`         |
| `TNN §N`     | TODO-NN in the same domain, section N | `T02 §1`     |
| `DNN TNN §N` | Domain NN, TODO-NN, section N         | `D03 T01 §4` |

Never a bare number, and never a cross-TODO reference without a section. `D03 T01` alone is not a dependency: it is a vague gesture at one.

**Cross-references are bidirectional.** If this file's Inputs point at `D03 T01 §4`, then `03-gesso/TODO-01-….md` must point back at this file. One-sided XREFs are broken XREFs, and the validator flags them FATAL.

Skills under `.claude/skills/` may cite only full `DNN TNN §N` refs, and only to live sections: `validate` fails a skill that cites a short form or a dead section.

## Proof: what a Test checkpoint may cite

What counts as proof is defined for the native C++23 suite on Windows, built with CMake and Ninja from `native/CMakePresets.json` inside `scripts/dev-env.ps1`'s pinned Visual Studio environment and tested with GoogleTest through CTest and libFuzzer (`D00 T05 §1` to `§9`, `standards/cpp.md`). Every proof kind in the C++ standard maps to the `check-all.ps1` stage or CI job that runs it in the `Runner` column below, and any proof or sub-runner whose gate does not exist yet is marked `unusable for a stamp until <DNN TNN §N> lands`, which `python scripts/todo-graph.py validate` enforces so a checkpoint never cites a gate that does not exist:

| Proof | What it is | Runner | What it cannot prove |
| ----- | ---------- | ------ | -------------------- |
| **Builds clean** | The touched targets build clean across Debug, Release, and distribution for x64 and ARM64 (`x64-debug`, `x64-release`, `arm64-debug`, `arm64-release`, `x64-dist`, `arm64-dist`) with `/W4 /WX /permissive-`, the pinned standard switch (`scripts/native-std-check.py`), `/guard:cf` and `/cetcompat` (`scripts/native-pe-check.py`), static CRT and Windows system-DLL-only imports (`scripts/native-artifact-gate.py --policy shipping --require-built`), MSVC `/analyze` (`x64-analyze`, `arm64-analyze`), and `clang-tidy` (`scripts/native-tidy.ps1`) clean. The baseline gate every code section owes. | `pwsh scripts/check-all.ps1` stages `native presets`, `native toolchain`, `native x64-debug`, `native x64-release`, `native arm64-debug`, `native arm64-release`, `native x64-dist`, `native arm64-dist`, `native analyze`, `native std`, `native pe`, `native tidy`, and `native artifacts`; `.github/workflows/build.yml` job `native`. | That the code does the right thing. It is a compile and binary-policy gate, nothing more. |
| **Static analysis clean** | The format gate (`pwsh scripts/native-format.ps1 -Check` over `native/.clang-format`) and the tidy gate (`pwsh scripts/native-tidy.ps1` over `native/.clang-tidy`) report zero findings on the touched files, and MSVC `/analyze` (`x64-analyze`, `arm64-analyze`), `python scripts/native-deps-lint.py`, and `python scripts/design-lint.py --baseline docs/design/.lint-baseline.json` are clean. | `pwsh scripts/check-all.ps1` stages `native format`, `native tidy`, `native analyze`, `native std`, `native deps`, and `design-lint baseline`; `.github/workflows/build.yml` job `native`. | Runtime behavior. Clean analysis over wrong logic is still wrong logic. |
| **Unit test** | A GoogleTest case registered through `isotone_add_test`, cited as `Suite.Case` (for example `BuildInfo.BuildIdShape`), run through CTest across Debug and Release (`x64-debug`, `x64-release`, `arm64-debug`, `arm64-release`) and the AddressSanitizer lane (`x64-asan`, `arm64-asan`, verified by `python scripts/native-artifact-gate.py --policy asan --require-asan`). | `pwsh scripts/check-all.ps1` stages `native x64-debug`, `native x64-release`, `native x64-asan`, `native arm64-debug`, `native arm64-release`, `native arm64-asan`, `native artifacts asan`, and `native asan-coverage` (`ctest --preset x64-debug`, `x64-release`, `x64-asan`, and `pwsh -File scripts/run-arm64-tests.ps1` over `arm64-debug`, `arm64-release`, `arm64-asan`); `.github/workflows/build.yml` jobs `native` and `native-arm64-tests`. | Anything on the rendered surface. A unit test over a UI section is a supplement, not a substitute. |
| **Driven run with evidence** | UI Automation for reading and invoking the interface, `SendInput` and synthetic pointer injection (`CreateSyntheticPointerDevice` and `InjectSyntheticPointerInput`) for the keyboard, pointer, pen, and IME paths, or launching the built target or script and recording the observable result: a structured log line, a settings value read back, or a saved file inspected. | `pwsh scripts/dev-env.ps1 -Arch x64` and `-Arch arm64`, `ctest --preset <preset>`, and `pwsh scripts/check-all.ps1` gate stages for CLI, log, settings, and file-inspection runs; native UI Automation, `SendInput`, and synthetic pointer injection (`CreateSyntheticPointerDevice` / `InjectSyntheticPointerInput`) surface runner unusable for a stamp until `D01 T22 §2` lands. | Repeatability across unexercised states. A driven run is evidence of one run, so the section says what was driven and what it produced. |
| **Format fidelity proof** | A committed fixture file is opened, saved, and reopened, and the result is compared against the original or a golden output: element by element for vector documents, pixel by pixel within a stated tolerance for raster and RAW output, run as a GoogleTest `Suite.Case` through CTest (`x64-debug`, `x64-release`, `arm64-debug`, `arm64-release`), plus, for every native file reader, its fuzz target and regression corpus under **Input safety** and **Fuzzing** below. **Every file-format reader or writer owes format-fidelity round-trip comparison, and every native file reader also owes input-safety and fuzzing proof; both obligations apply to file readers and neither substitutes for the other (`D00 T05 §9`).** | `pwsh scripts/check-all.ps1` stages `native x64-debug`, `native x64-release`, `native arm64-debug`, and `native arm64-release` (`ctest --preset x64-debug` and `x64-release`, and `pwsh -File scripts/run-arm64-tests.ps1` over `arm64-debug` and `arm64-release`); `.github/workflows/build.yml` jobs `native` and `native-arm64-tests`. | Anything about a surface, or parser safety on malformed inputs. Fidelity proves content preservation on valid documents, not hostility resistance on untrusted bytes. |
| **Input safety** | For native file readers, parsing through bounds-checked spans and a reader cursor that refuses a read past the end, checking every size and count read from the input against remaining input and a stated limit before allocating, checked integer arithmetic (`standards/cpp.md`, Untrusted input), and running the reader's GoogleTest cases and malformed-input regression inputs clean under AddressSanitizer (`x64-asan`, `arm64-asan`) and static analysis (`x64-analyze`, `arm64-analyze`, `clang-tidy`). Both format-fidelity round-trip comparison and input-safety and fuzzing proof apply to file readers, and neither substitutes for the other (`D00 T05 §9`). | `pwsh scripts/check-all.ps1` stages `native x64-asan`, `native arm64-asan`, `native artifacts asan`, `native asan-coverage`, `native analyze`, and `native tidy` (`ctest --preset x64-asan`, `pwsh -File scripts/run-arm64-tests.ps1` over `arm64-asan`, and `python scripts/native-artifact-gate.py --policy asan --require-asan`); `.github/workflows/build.yml` jobs `native` and `native-arm64-tests`. | Content-preservation round-trip accuracy on valid documents (which **Format fidelity proof** proves) or open-ended input exploration beyond fixed test cases (which **Fuzzing** proves). |
| **Fuzzing** | Every native file reader's proof requires its `isotone_add_fuzz_target` registration (`<name>_fuzz` in `isotone-fuzz-targets.txt` and `fuzz.<name>` in CTest) and its committed `native/tests/fuzz/<name>/corpus/` and `regressions/` directories (`D00 T05 §9`). Normal test presets replay every seed and regression input through `fuzz.<name>` (`native/tests/fuzz/fuzz_replay_main.cpp`, tested by `scripts/tests/test_native_fuzz.py`) under Debug, Release, and AddressSanitizer, `x64-fuzz-msvc` builds the libFuzzer binary and verifies `-runs=0`, and nightly CI runs `.github/workflows/fuzz.yml`. Both format-fidelity round-trip comparison and input-safety and fuzzing proof apply to file readers, and neither substitutes for the other. | `pwsh scripts/check-all.ps1` stages `native x64-debug`, `native x64-release`, `native x64-asan`, `native x64-fuzz-msvc`, `native arm64-debug`, `native arm64-release`, `native arm64-asan`, and `native fuzz tests` (`fuzz.<name>` in CTest via `native/tests/fuzz/fuzz_replay_main.cpp`, `python scripts/tests/test_native_fuzz.py`, and the generated `isotone-fuzz-targets.txt` manifest in `artifacts/native/x64-fuzz-msvc/`); `.github/workflows/build.yml` jobs `native` and `native-arm64-tests`; `.github/workflows/fuzz.yml` job `fuzz`. | Content-preservation round-trip comparison on valid documents (which **Format fidelity proof** proves). Fuzzing proves the reader survives hostile bytes without memory errors, crashes, leaks, or hangs. |
| **Golden render** | Approved golden PNGs per `standards/design-contract.md`: controls and surfaces rendered offscreen on the WARP software device in the pinned reference environment (`docs/specs/2026-10-22-native-stack-design.md`, Testing and the gates) and compared against `docs/captures/golden/<area>/<Comp>/` within the contract's stated tolerance across every state, theme, Highlight, density, and scale. | unusable for a stamp until `D01 T25 §3` lands (`D01 T25 §2` builds the compare and approve paths on the offscreen WARP renderer of `D01 T25 §1`, with their `check-all.ps1` stage and `.github/workflows/build.yml` step, and `D01 T25 §3` proves every golden repeatable before the proof activates). | Live presentation, swap-chain composition, docking window transitions, or hardware input paths, which require their own **Driven run with evidence** proofs on real hardware. |

Until a proof's runner section lands, that proof is marked `unusable for a stamp until <DNN TNN §N> lands` in the table above and `python scripts/todo-graph.py validate` refuses any checkpoint that cites it (`checkpoint-proof-unusable`). A checkpoint that cites a gate which does not exist is unfalsifiable, which is the one thing a checkpoint may never be. One exception lets a foundation plan the proof it builds (`D00 T07 §3`): an open section may declare the proof in its Test checkpoint when it is the section the marker names or depends on it, directly or through other sections; an unrelated open section citing it, and any stamped section citing it, are still refused. The marker names its owner until the owner's own stamp: the owner carries an activation item naming the runner command (`... the runner command `<command>` ...`), and `python scripts/todo-graph.py stamp` on that section rewrites every marker naming it to ``<command>` (landed in `DNN TNN §N`)` in the same write as the stamp, refusing the stamp when the section's items name no runner command or more than one. `python scripts/todo-graph.py unstamp` on the owner restores the markers, so a reopened owner's proof is unusable again.

**Every code section owes a clean build.** A section that changes a C++ source or header and cites only a screenshot has skipped the cheapest gate it had.

### Format fidelity and input safety are distinct load-bearing proofs for documents

A user's document is the product. A reader that drops an element, a writer that rounds a coordinate, or a color pipeline that shifts a channel damages work somebody cannot recreate. A format-fidelity proof names the committed fixture, runs the open-save-reopen round trip, and compares the resulting document within a stated tolerance rather than checking exit codes. "It opened without an exception" is not fidelity.

At the same time, parsing a file the user opens is the suite's largest attack surface (`standards/cpp.md`, Untrusted input). Every native file reader therefore owes both obligations, and neither substitutes for the other (`D00 T05 §9`):
- **Format fidelity proof:** a committed fixture opened, saved, reopened, and compared element by element or pixel by pixel within a stated tolerance.
- **Input safety and fuzzing proof:** bounds-checked parsing with a reader cursor, checked sizes, counts, and integer arithmetic, clean AddressSanitizer execution (`x64-asan`, `arm64-asan`), and the reader's `isotone_add_fuzz_target` registration (`<name>_fuzz` in `isotone-fuzz-targets.txt` and `fuzz.<name>` in CTest) with its committed `native/tests/fuzz/<name>/corpus/` and `regressions/` directories replayed on every test preset and fuzzed nightly in `.github/workflows/fuzz.yml`.

Where a reference implementation exists (Inkscape for SVG, GIMP or libvips for raster formats, darktable or LibRaw for RAW decoding), the golden output is produced by it and committed beside the fixture with the version that produced it.

## Stamps

A stamp is a blockquote recording verified work, written **at the end of the section it covers**: after the test checkpoint, with that section's deferrals beneath it. It is the section's conclusion: you read what was asked, then what was actually proven.

```
## 3. Layer Blend Modes

One paragraph of context, then the checklist.

**Test checkpoint:** …

> **Verified:** 2026-09-26 | §3 | build clean Debug+Release · analyzers 0 new · 24 blend-mode tests pass · golden diff max 0.4/255
> **Deferred:** per-layer blend in the export dialog -> XREF: D03 T02 §6 (item: "…") -- needs the export pipeline first
> **Review:** round 1, fingerprint `a3f91c2e5b04` -- `adversarial` approve · `consistency` approve · `integration` needs-attention (1). Raw findings: docs/reviews/03-gesso/D03-T01-s3.md
> **Plan review:** gpt high, no findings (run 20260926-D03-T01-S3-gpt)
> **CRUD:** applicable | driven run: set a layer to Multiply, save, reopen, mode survived
> **Implementer:** assistant name (model-id)
```

Stamp prose cites full `DNN TNN §N` refs, including the section's own: no same-section exemption, and multi-commit Review lines tag every candidate `` `oid`(round N) ``. Ownership pointers (`Deferred:`, `Resolved:`, `Depends On`, `-> XREF:`) keep their short XREF grammar.

Alternative markers, one per stamp (the last marker line governs, so these never stack):

```md
> **Plan review:** gpt high, filed D00 T01 §16 (run 20260926-D00-T01-S16-gpt)
> **Plan review:** gpt outage, outage: gpt rung (owner ann, due 2026-10-03)
> **Plan review:** gpt high, filed D00 T01 §16 (run 20260926-D00-T01-S16-gpt-r2, supersedes 20260926-D00-T01-S16-gpt)
```

- `Verified:` -- date, sections covered, and the *evidence*: real command output, not "it works".
- `Deferred:` -- one line per deferral, each naming a concrete owner via XREF. A deferral without an owner is an abandonment.
- `Review:` -- under the three-pass review schedule (`.conclave/reviewers.toml`), the backticked path to the section's JSON review receipt (`` `docs/reviews/d<nn>-t<nn>-s<n>.json` ``) written by `python scripts/todo-graph.py stamp`, binding the pre-build plan review, the implementation review round(s), the completion review, any reconciliation passes, and the exact 40-character implementation commit SHA on `Verified:`. Historical pre-import stamps retain their inline `Review:` summary (`round N, fingerprint ... Raw findings: docs/reviews/...`).
- `Unstamped:` -- `<YYYY-MM-DD>: <what regressed> (revoked receipt \`docs/reviews/<slug>.revoked-<date>.json\`)`, written by `python scripts/todo-graph.py unstamp` when an audit reopens a JSON-receipt stamped section while preserving its prior receipt on disk.
- `Plan review:` -- the plan-review round's completion marker: which family ran it and the filings it produced, `no findings`, `outage: <rung> (owner <name>, due <YYYY-MM-DD>)` when the runner failed, or the legacy `retry-owed` and `partial:` forms the validator still parses. Lineage: every marker over a review record carries `(run <YYYYMMDD-DNN-TNN-SN-family[-rN]>)` minted by `python scripts/review_prompt.py run-id`, the run's date prefix is its timestamp; within one date base the bare base is run 1 and `-rN` is run N for N >= 2 (`-r1` is run 1's synonym, `-r0` is outside the shape); genesis is a singleton marker, and a rerun marker chains with `supersedes <prior-run>` or with `follows-outage` when the immediately preceding marker is an outage marker; runs never repeat within a section and the last run is one the manifest carries. A rerun opens a new `Plan review` record (ledger rows number past the file max across records). Grammar: the last marker line governs; `no findings` never sits beside filings; `outage:` never sits beside filings or `no findings`.
- `Reopened:` -- `<YYYY-MM-DD> | <finding ref> | <reason>`, naming the audit locus whose finding voids the stamp. A reopened section reads as unverified everywhere downstream: its row must be `[ ]` and its stamped dependents park until it re-stamps.
- `Retired:` -- `<YYYY-MM-DD> | <section ref> | <reason>`, migrating a grandfathered stamp without asserting a review that never ran. Validator-silent prose by design.
- `CRUD:` -- behavioral evidence for the section: the write path exercised and read back, not just checked for syntax. Either `applicable | <what ran and what it proved>` or `not applicable (<reason>)`. A section with a `**Job:**` cannot claim not applicable.
- `Started:` -- optional UTC instant written when implementation starts. Do not overwrite on resume.
- `Duration:` -- optional minutes or instant range from `Started:` to stamp (implement, review, and stamp): either integer minutes (`7`, `45m`) or `<start> to <end>` Zulu instants (`2026-09-26T14:54:33Z to 2026-09-26T16:35:19Z`). The range end orders clearance: when both reviews carry ends the target must complete strictly after the finding's review, else day stamps rule and same-day fails closed.
- Clearance tokens -- a section clearing a filed critical names `fix <sha>` (or `fix <base>..<tip>` for a multi-commit loop, base excluded) and `proof <finding-id> <path>[::<test>]` in its own text; the query proves the fix against git and the proof against the fix tree, and a clearance missing either stays listed.
- `Implementer:` -- optional `Name (model-id)` recording who built the section.
- `Resolved:` -- a deferral that has been closed. Replaces the `Deferred:` marker **in place**, keeping the original text and XREF and adding the date and what closed it. Closure is a state change, not a deletion: what was owed, and who paid it, both stay on the record.

### A deferral cannot be left to rot

A deferral hands work to another section, and the parser resolves the owner and notices when the owner ships. Four rules close the loop, and the important one is **fatal**:

| Condition                                                                                                   | Severity    |
| ----------------------------------------------------------------------------------------------------------- | ----------- |
| The `-> XREF:` owner does not resolve to a real section                                                     | `FATAL`     |
| The `(item: "…")` names a checklist item the owner does not have                                            | `FATAL`     |
| **The owner has shipped it -- item `[x]`, or the section's row `[x]` -- and the line still says `Deferred:`** | **`FATAL`** |
| Marked `Resolved:` while the owner has *not* shipped it                                                     | `WARN`      |
| No `-> XREF:` owner at all                                                                                  | `FATAL`     |

The stale case is fatal because advisory is what lets rot happen. The moment a section ships, any deferral waiting on it turns the build red until someone closes it: so **the section that resolves a deferral is the section that closes it**, which is also the only moment anyone has the information to write the closure line.

A deferral whose owner has *not* shipped is not stale; it is pending, and it stays open silently. Name the `(item: "…")` always: without it closure can only be detected when the whole target section completes, which is much later and much coarser.

Write a closure as:

```
> **Resolved:** 2026-09-26 | <the original text> -> XREF: D03 T02 §6 (item: "…") | closed by `ac90135`
```

`query deferred` lists open and resolved separately. Staleness is not reported there, because a stale deferral cannot reach that list: `validate` fails first.

### The struck-item deferral contract

A struck checklist item (`- [ ] ~~…~~`) hands its work to an owner section, and three rules make the handoff checkable, all FATAL under the partial-flip family. A stamp line matches by containment, but a deferred item must match word for word, because a containment match would bless a reworded item as the same debt.

1. The forward `-> XREF:` names the item: `(item: "…")` rides the XREF line. A bare XREF fails: the handoff names no debt.
2. The owner carries those exact words in order and consecutively, as whole words. `net` inside `network`, or the same words shuffled, fails: the item was reworded or removed.
3. A shipped owner records the debt done: `> **Resolved:**` citing the deferrer with `(item: ...)` matching the deferred item verbatim after stripping. The closure lives in the owner, beside the shipped work.

**Two kinds of rot the validator cannot see**, both owned by `process-todo-section`'s fact-check: a deferral whose *description* has drifted while its owner is still legitimately open, and one whose work was quietly done by someone who never ticked the owning box. Closing the second means ticking the owner's item too; leaving it unticked moves the rot up a level rather than removing it.

**The stamp lives with its section, not in a block at the top of the file.** The parser finds stamps anywhere in the file and maps each to its section by the `§N` in the body, so the `§N` stays in the text even though the heading above it already says so. That redundancy is what lets one stamp cover a range (`§1-§3`) and what keeps the format position-independent.

For the whole file at a glance, read the Implementation Order table: `[x]` cannot exist without a stamp covering it, and the validator makes that a FATAL. Re-verification replaces the stamp line in place. Never accumulate duplicates.

## Frozen behavior

Some behaviors are dangerous to get wrong because they write somebody's work: saving over a user's document, autosave and crash recovery, and anything that touches an original image in Albumen's library (non-destructive editing means an original is never written unless the user opts in, operator decision 2026-09-27: "Safe by default, opt-in writes"). A writer that computes the wrong bytes there does not fail a test, it destroys a user's file.

Any TODO touching one sets `frozen: true` in frontmatter, and every section that changes a frozen behavior carries a freeze check alongside its test checkpoint:

```
**Freeze check:** Save-over writes to a temp file in the target directory, flushes, and replaces atomically; killing the process mid-save leaves the original byte-identical. Fixture source: tests/fixtures/save-over/.
```

Restructuring frozen code is allowed. Changing what it *writes* requires operator approval: the TODO records the approval, it does not grant it.

The frozen set as of this file is empty, because none of those paths has shipped under this plan yet. A behavior joins the set by being listed here and setting the flag in the same commit; the document save path of each app, autosave and recovery, and Albumen's original-file guard are expected to join as they ship. Albumen's guard joins as `standards/albumen.md` states it: safe by default, with four in-place opt-ins (`Albumen.Originals.InPlace.EmbedMetadata`, `.Rotate`, `.Save`, and `.Convert`), all off by default, owned by one policy and writer (`D04 T11 §1`), embedding metadata only through the metadata-only rewriters of `D04 T08 §9`, and set on the Originals preferences group (`D04 T14 §10`); every in-place write takes a verified backup first unless the user confirmed turning backups off, and every freeze check that proves originals unchanged runs with every `Albumen.Originals.*` opt-in at its default.

## Surface fidelity

The freeze check has a visual twin. Isotone is not a clone of somebody else's product, so fidelity here means **the design**: the Isotone Interface design system in `docs/design/` is the source, and each surface implements it 1:1. The binding rules are [`standards/design-contract.md`](../standards/design-contract.md) (operator decisions 2026-09-27: pixel perfect is "Exact tokens + ±1 DIP geometry + approved goldens"; legacy code is "Record existing violations, fail new ones"; goldens are signed off by the review panel only). A section never restates a rule from the contract, it points at it.

**Every section that builds or changes a user-facing surface carries a `Fidelity:` line** naming the surface, the design it answers to, and the golden folder its approved renders land in:

```
**Fidelity:** isotone::ui buttons and inputs -- docs/design/components/ (Button, Checkbox, TextBox cards) per standards/design-contract.md; goldens under docs/captures/golden/isotone-ui/.
**Fidelity:** Stilus main window chrome -- docs/design/shell-layout.md (Regions) and docs/design/components/WindowChrome/; goldens under docs/captures/golden/stilus/main-window/.
```

The captures of the imported apps under `docs/captures/<app>/` (recorded by `D00 T03 §2`) are a **before** record of the legacy surfaces, useful to show what changed. They are never the fidelity source: a surface is compared with the design and its approved goldens, not with what Bezier or the old Gesso looked like, and a section never cites them as the thing to match.

### The Design line

The same sections carry one more line, the machine-checked half of the Fidelity line. It names every spec the surface implements:

```
**Design:** <ref>[, <ref>...] -- states: <all in spec | state, state, ...> -- themes: <all four | n/a (<reason>)> -- density: <both | n/a (<reason>)>
```

- A `<ref>` is a repository-relative path, optionally in backticks, one of: a file under `docs/design/` (`docs/design/components/Button/README.md`, `docs/design/tokens.json`), optionally with a heading anchor (`docs/design/components/Button/README.md#states`); a shell-layout region by its heading anchor (`docs/design/shell-layout.md#regions`, `#stilus-vector`, `#splash-and-home`); or a UI-standard rule by its heading anchor (`standards/ui.md#focus`), where the anchor is required. Anchors are GitHub's: the heading lower-cased, punctuation other than hyphens dropped, spaces turned into hyphens, a repeated heading suffixed `-1`, `-2`.
- `new surface: docs/design/<path>.md` names a spec that does not exist yet. It is allowed only together with a checklist item in the same section that adds that spec to `docs/design/` (with its preview card, the page regenerated) before any UI code is written. Several sections may name the same new spec: the first to ship writes it, and once it exists the others read `new surface:` as "extend this spec" (they add their states and parts to it before building), so one section shipping never invalidates another. A shipped section's stamp cites the spec directly.
- `states:` is `all in spec` (every state the cited component READMEs list) or a comma list of lower-case state names (`rest, hover, pressed, focus, disabled`).
- `themes:` is `all four` (Darkest, Dark, Medium Gray, Light, each with the Blue and Isotone orange Highlight) or `n/a (<reason>)` for a surface the spec draws the same in every theme (the splash card). `density:` is `both` (Compact and Comfortable) or `n/a (<reason>)` for a fixed-size surface.
- One line per section, directly under the Fidelity line, with every ref comma-separated. Example:

```
**Design:** docs/design/components/Button/README.md, docs/design/components/FocusRing/README.md, standards/ui.md#focus -- states: all in spec -- themes: all four -- density: both
```

`validate` enforces it: a surface section (its Fidelity line names a surface) without a Design line is `design-missing`, a line outside the grammar or a near miss is `design-malformed`, and a ref whose file or anchor does not exist is `design-dead-ref`, all FATAL. In addition, any app surface section (Stilus `02`, Gesso `03`, Albumen `04`, Tinctura `07`, Capio `08`, Folium `09`; shared `01-core` `isotone::ui` controls are exempt) that builds or changes a menu, tool rail, toolbar, tool strip, options or property bar, panel, dialog, or Preferences page (zero dialog or Preferences exemption) must depend directly or transitively on its app's layout-map producer (`D01 T13 §3` for Stilus, `D01 T13 §4` for Gesso, `D01 T13 §5` for Albumen, `D07 T01 §3` for Tinctura, `D08 T01 §3` for Capio, `D09 T01 §3` for Folium) and cite `docs/design/layout-maps/<app>.md` on its `**Design:**` line once that map exists, or `validate` fails with `design-layout-map-missing` (FATAL). The surface sections that had no Design line when the rule landed (2026-09-27) are listed in `todo/.design-baseline` and exempt until they get one. The list only shrinks: a listed ref that now has its Design line, is stamped, is no longer a surface, or is gone is `design-baseline-stale`, and a ref HEAD does not list is `design-baseline-grown`, both FATAL. Shrink it in the commit that adds the Design lines with `python scripts/todo-graph.py design-baseline`, which only ever removes refs. `python scripts/todo-graph.py query design` counts surfaces, Design lines, the baseline, and deviations.

### Design deviations

A surface that cannot match its spec now says so, directly under its Design line, and names who fixes it:

```
**Design deviation:** opened YYYY-MM-DD -- spec: <design ref> -- reason: <why the code cannot match now> -- follow-up: DNN TNN §N (fix design|fix code)
```

The deviation is open until the follow-up's row is `[x]`; the follow-up either changes the design or fixes the code. A malformed line is `design-malformed`, a dead spec ref or follow-up is `design-dead-ref`, and an open deviation in a Stilus, Gesso, or Albumen file (an `isotone::ui` one counts for all three) while that app's release section (the one that pushes its tag) is stamped on or after the day it opened is `design-deviation-open-at-release`, all FATAL. There is no deviation without the line.

### Gates and goldens

`scripts/design-lint.py` fails any literal color, literal geometry, or literal font family or size outside the generated token tables in the native UI sources (`native/ui/` and each app's UI folders), checked against `docs/design/.lint-baseline.json`. The commit hook, `scripts/check-all.ps1`, and the `build` workflow run it. The native offscreen WARP visual harness (`D00 T07 §3`) renders each control and surface per state, theme, Highlight, density, and scale into `build/ui-renders/`; `python scripts/render-design-reference.py` renders the design's own previews into `build/design-reference/` with a side-by-side report; `review-todo-section` compares the two in its `design-fidelity` lens and alone approves the goldens under `docs/captures/golden/<area>/`, which CI then pixel-diffs against.

**The same sections carry the documentation duty:** shipping or changing a user-facing surface updates that app's user guide under `docs/user/` in the same commit; review checks it before stamping. `process-todo-section` refuses to build a surface whose Design line does not validate, or whose spec is named `new surface:` without the item that writes it first: building from a one-line description freezes a guess instead of the design. `review-todo-section` compares the rendered surface against the design reference renders and the approved goldens before stamping. A genuinely new surface with no spec yet says `new surface:` on its Design line, so silence is never ambiguous.

### Surface completeness: what a UI section owes beyond looking right

A `Fidelity:` block governs how a surface **looks and is laid out**. It says nothing about whether the surface **works**. So a section that builds a user-facing surface owes an account of **every control, menu item, dialog, and command** on it, each resolved to one of two states:

- **Working** -- proven on the rendered surface, with real data. For anything that lists data, the evidence is the **content beside the source it was read from**.
- **Deferred to a named section** -- and the name must resolve. `python scripts/todo-graph.py resolve '<ref>'` must not exit 1 or 2. **A control disabled with a reason that names no section is not deferred, it is missing.**

Deferral is legitimate and expected. What is not legitimate is deferral that names nobody, because it is indistinguishable from an oversight. `review-todo-section` refuses the stamp for an unaccounted control, and `process-todo-section` requires the decision at build time so it is not discovered at review.

### The second layer the runner reads

Every section that builds or changes a user-facing surface carries three blocks next to `Fidelity:`:

```
**Job:** <the user> can <the verb this surface exists for>. Consumer: <what reads the write, or "none: this surface is the consumer">.
**Treatment:** <the asked treatment, named so a substitute can fail>. Cheaper substitute that fails the checkpoint: <the wrong thing>.
**Chrome:** consume <named shared styles, controls, or services from the app's theme or isotone::core>. Do not invent a second <pattern>.
```

`Chrome:` is load-bearing in this repo. Three apps grow side by side, and the failure mode is an app growing its own color picker, its own undo stack, or its own settings writer when another app already has one that belongs in `isotone::core`. A second implementation of a shared control is a defect, not a shortcut; equally, code moves into `isotone::core` only when a second app needs it.

A section whose Fidelity line says the work has no surface of its own ("no surface of its own", "not a surface", "the library is not a surface") skips these three and the Design line.

A section that cannot run without a live host or device the plan cannot otherwise see carries one more line, anywhere in its body:

```
**Needs:** Windows host (build/test)
```

The value comes from a closed list (`todo-graph.py` `NEEDS_ALLOWED`; `validate` refuses any other): `Windows host (build/test)`, `.NET SDK (build/test)`, `Signing certificate (release)`, `Clean Windows machine (no .NET SDK)`. `resolve` prints it as `needs`, so a runner can skip the row while the host is not reachable and take the next unblocked row instead.

A section that cannot run without an environment capability the plan cannot otherwise see carries one more line, anywhere in its body:

`**Requires:** display-session -- convicted by <measurement pointer>`

Values are comma-separated closed vocabulary (`todo-graph.py` `REQUIRES_ALLOWED`); the reason after ` -- ` is required and cites the measurement that convicted the section. `validate` refuses an unknown value (`requires-unknown`) and a mark without its reason (`requires-no-reason`), both FATAL. `query ready` splits dependency-ready rows into runnable-now (requirements met by the runner's context) versus runnable-elsewhere (requirements named per row); `resolve` prints the line with the local verdict. `query ready --context` evaluates a declared set instead, for planning. `Needs:` (host) keeps its own closed list and its pre-start host check; the two lines compose, never merge.

| Value | Means | Detected how (local context) |
| ----- | ----- | ---------------------------- |
| `display-session` | A Windows interactive session able to show windows: driven runs of the built apps, eyeball checks, captures instead of black frames | `sys.platform == "win32"` with `SESSIONNAME` naming an interactive session (not `Services`, never empty); every other context evaluates False |
| `operator` | An operator at the keyboard with the owner's accounts: a click path behind the owner's login, a purchase, a signature, or a taste call; every section of `todo/99-manual/` carries it | Declared-only, never detected: no runner's context satisfies it, so `query ready` lists the row as runnable elsewhere and only `--context operator` lists it as runnable |

A section whose open work is worked OUTSIDE this tree carries a `Moved:` marker under its heading:

```
> **Moved:** 2026-09-26 to docs/plans/<plan>.md (operator instruction); worked there by its named owner.
```

The section keeps its Implementation Order row (`[ ]`, never ticked without a stamp) and every cross-reference, so addresses stay stable and `validate`'s reciprocity still holds. `query ready` and `query blocked` skip it, `query stats` counts it on its own `moved` line, `resolve` prints a `moved` line and exits 5, a dependency ON a moved section counts as met, and `plan --sync` replaces its plan row with one `> **Moved:** \`DNN TNN §N\` -- ...` line at the end of the table the row sat in, which `plan --check` requires and the progress arithmetic never counts. The body's first `path/to/file.md` must exist, or `validate` is FATAL (`moved-target-missing`).

A section **lapses** when its file's frontmatter is `status: superseded` and its Implementation Order row is not `[x]`: the file's purpose went to the successor `superseded_by` names, and the section is never built and never stamped. A stamped section of a superseded file is not lapsed and stays `[x]` everywhere. The file's body is kept as history: its claims are no longer measured, its `Started:` lines mark work that ended with the file (the dependency merger does not read them as sections in progress), and its `-> XREF:` pairs stay, so reciprocity holds. `query ready` and `query blocked` skip a lapsed section, `query stats` and the progress JSON count it on their own `lapsed` line and in no other total, `query budget` and `query growth` do not count it as a section, `query plan` reports it as `deferred`, and `resolve` prints a `lapsed` line naming the successor file and exits 6. `plan --sync` replaces its plan row with one ``> **Superseded:** `DNN TNN §N` -- <deliverable> (lapsed with <file>, superseded by <successor file>)`` line at the end of the table the row sat in, which `plan --check` requires and the progress arithmetic never counts; when the file goes back to `draft` or `active`, the next sync turns each line back into its row at the end of the table the line followed. A lapsed section with neither a row nor a line cannot be placed (nothing in the plan remembers its phase), so `--check` and `--sync` refuse it and name the repair: write the line under the table of the phase `todo/supersession-2026-10.md` gives for it, then sync. A dependency ON a lapsed section is never met, and from a file that is neither `blocked` nor `superseded` it is FATAL (`depends-on-lapsed`): re-point the edge at the successor.

The Job line is what completion measures. The Treatment line is what a cheaper substitute fails against. The Chrome line is what shared-style review gates. Naming them on the section is how the runner does not have to reconstruct them from a Goal paragraph.

## Section sizing

Max 30 checklist items per section. The validator warns above that; it is a ceiling, not a target.

Size a section by what holds together, not by a number. Two forces pull in opposite directions and both are real:

- **Too large** exhausts a fresh worker's context halfway through, and gives review more surface than it can cover well in one pass.
- **Too small** multiplies cost. A section is the unit the review contract prices, so three thin sections cost three review cycles where one coherent section costs one.

Split where the work genuinely divides: a different app, a different project, a dependency boundary, `isotone::core` separate from the app that consumes it. Split at **authoring** time, not during implementation: splitting mid-flight costs a wasted context.

This guidance is not derived from measurement. `python scripts/todo-graph.py query calibration` compares each stamped section's item count against what it actually cost, and refuses to quote a correlation until enough sections have stamped; when it stops refusing, this paragraph is the thing to revisit.

### Feature adjacency: the surfaces a domain owes beyond its record

Section sizing above decides how work is split. This decides whether the work is *all there*, and it is answered **before the Implementation Order table is final**, not at review.

So a TODO file's `## Outcome` carries an **Adjacency** line naming which of these apply, and which do not, with a one-line reason:

- **List and filters** (`list`) -- can somebody find one of these without knowing its identifier? Layers, swatches, brushes, library assets, recent files.
- **Document or print** (`document`) -- what does a user carry, send, or file? A printed page, an exported PDF, a contact sheet.
- **Settings with a named consumer** (`settings`) -- every tunable value. A value that needs a reinstall to change is a defect, and a setting nothing reads is worse than none.
- **Reporting** (`reporting`) -- summaries and exports over the domain's own data: document info, histogram, library statistics.
- **Lifecycle notifications** (`notifications`) -- in a desktop app this is the status strip, the progress indicator, and the completion toast of a long export or batch.
- **Permissions, exercised on refusal** (`permissions`) -- a read-only file, a locked folder, a document another process holds. The app proves what it does when it is refused. A hidden button is not a refusal.
- **Audit and history** (`audit`) -- the undo history and the log. A destructive action that writes no log line and cannot be undone is unaudited.
- **Import or export** (`exchange`) -- wherever the app reads or writes a file somebody else authored: SVG, PSD, TIFF, RAW, a palette, a preset.
- **The reverse of every create** (`reverse`) -- undo, delete, revert to saved. An edit nobody can roll back is the most expensive defect class a creative tool has.

**"Not applicable" is a declaration, not silence.** A gate script has no list; say so in one line. The check is advisory (`query adjacency`), because the tool cannot know which kinds a domain genuinely lacks: but a file that stays silent and a file that decided are not the same thing, and only one of them is a plan.

**Executable declaration:** place one `**Adjacency:**` line inside `## Outcome`. Write every key exactly once, separated by semicolons: `key=applicable`, `key=applicable @ DNN TNN §N` for an explicit cross-domain owner, or `key=not-applicable (source-backed reason)`. A narrow non-feature file may instead declare `all=not-applicable (reason covering its entire scope)`. It cannot mix the blanket form with individual entries. Preserve substantive decisions in an `**Adjacency rationale:**` paragraph; that prose is evidence for human review, not a second machine declaration. A missing/unknown/duplicate key, missing NA reason or declaration outside Outcome remains visible and prevents explicit closeout.

`python scripts/todo-graph.py query adjacency --json` derives owner candidates from positive Job, checklist and Build-order clauses, retaining source anchors. A reference must uniquely identify a real, non-Moved section with the claimed capability. These semantic matches require source review and do not prove runtime completeness.

Ordinary query and `validate` print `WARN [adjacency advisory]` without entering the structural warning ratchet. Before closing a file, run `python scripts/todo-graph.py query adjacency --file 'todo/NN-domain/TODO-NN-name.md' --require-owned`; refuse closure on missing/undeclared/unowned obligations and name the diagnostic.

## Work items: one checkbox is one buildable step

A section that only names an outcome ("clean up the canvas") leaves a cold agent to invent the class, the view model, the settings key, and the cheaper substitute. That is how three apps end up with three copies of one bug, and how a setting ships that nothing reads.

Each checklist item except `Commit:` is a **micro-step**. Required on new work:

1. **One action.** One file, class, method, command, or control. If you need "and then" to describe it, it is two items, or one item with numbered sub-steps.
2. **A named path** in backticks (`native/core/include/isotone/core/undo/undo_stack.h`, `LayerModel::MergeDown()`, `ctest --preset x64-debug`). A verb with no object ("improve logging") is not an item.
3. **Done when.** The observable end state in the same bullet. Example: "Done when: reopening the saved file restores every layer's blend mode, and the round-trip test asserts it."
4. **The cheaper substitute** on any UI or write item, so the Test checkpoint can fail on it.
5. **A source cite** when behavior is copied: a file and line, a `csharp-final:<path>` reference in the imported tag, an existing app that already does it, a Microsoft Learn URL for a Win32, Direct2D, DirectWrite, or Direct3D API, or the format specification for a reader or writer.

Numbered sub-steps (`1.` `2.` `3.`) under an item are the **procedure** for that one checkbox. They are not extra Implementation Order rows and they do not get their own review cycle. Use them when the action has a fixed order (interface, then implementation, then test, then wiring).

**Build order** (a numbered list of files above the checklist) is the allowed retrofit on an already-written open section: it directs a cold agent without rewriting item text a deferral may name. Every numbered Build-order stage carries the same two non-negotiable anchors as a new micro-step: at least one intended implementation path, class, method, runnable command, or concrete source/evidence artifact in backticks, plus a literal observable `Done when:` in that stage. Put the cheaper substitute in the relevant UI/write stage. Prefer micro-step items on new work.

Split into a new `## N.` when the work has a different dependency, a different app, or would push the parent past 30 items. **Split into a new FILE at 55 sections**, which `validate` enforces as FATAL: a section number is a permanent address, so a file only ever grows and can never be renumbered to tidy up. Split by subject, and leave every existing section exactly where it is. Do not split a stamped section.

**Do not rewrite a `[x]` section's checklist.** That is the contract the stamp covers. New granularity on shipped work is a new section.

## Measured claims

`validate` proves the tree is internally consistent. It cannot tell whether a `Current state` block is still **true**. So a TODO that measures something records it as a claim, an HTML comment on its own line (`exists`, `absent`, `lines`, and `count` forms; grammar and examples in `AGENTS.md` and the `scripts/todo-claims.py` docstring), and `python scripts/todo-claims.py` re-measures every claim under `todo/`, fenced or not, so this spec carries no literal example.

Claims are invisible in rendered Markdown and inert to every other parser. When a claim goes stale the TODO is wrong, not the repository: fix the claim and the sentence it supports in the same commit.

Write the block as `**Current state (verified YYYY-MM-DD):**` so `python scripts/todo-claims.py --coverage` can find it, count whether it carries a claim, and flag a block whose cited files changed after the date it states. Coverage is ratcheted by `COVERAGE_FLOOR` in `scripts/todo-claims.py`: raise it deliberately as coverage grows, never lower it to pass.

## Completion-first

A section ships whole or it does not ship. Complete means every micro-step `[x]`, the Test checkpoint quoted from a real run, and a `Verified:` stamp written by `review-todo-section`: a `[x]` row with an open checklist reads as done while work remains, so it is a defect, not a head start. The `Commit:` micro-step is the one exception to the ticked rule: it is ticked in the implementation commit, and the row determines the reading of an unticked one (`[ ]` means doing, `[x]` means excused by syntax, the commit being proven by history rather than by the checkbox).

What cannot ship now is filed, not dropped: through `add-todo` with an owner, as a new section, an item on an open section, or a deferral the owner closes. Waiting is never a strategy: a blocked row parks with its blocker named, and work that can proceed does.

Reviewers refuse stamps on partial scope. The mechanical check (a `[x]` row with an open checklist fails `validate`) is `partial-flip-shipped` below.

## Tooling

```bash
python scripts/todo-graph.py build      # parse todo/ -> build/todo-cache.json
python scripts/todo-graph.py validate   # structural + graph integrity checks
python scripts/todo-graph.py self-test  # the script's own suite; must stay green
python scripts/todo-graph.py query ready        # sections with all deps met in files neither blocked nor superseded, split into runnable-now versus runnable-elsewhere by the runner's context
python scripts/todo-graph.py query blocked      # sections waiting on something
python scripts/todo-graph.py query stats        # tree health
python scripts/todo-graph.py query plan-health  # review-loop governance: --json for machines; --check/--fail-on gate automation
python scripts/todo-graph.py query summary      # operator digest: incomplete runs, blocked clearances, overdue owners, next action, gate verdict
python scripts/todo-graph.py query run <id>     # one run ID resolves to candidate, scope, findings, lineage, outage, artifacts
python scripts/todo-graph.py query budget       # sections and discovered sections per phase, discovered sections per run (provenance), the backlog count, the budget history
python scripts/todo-graph.py query backlog      # every backlog entry: id, date, app, title, needs
python scripts/todo-graph.py query growth --since <ref>   # sections (discovered ones with their run) and backlog entries added or removed since a commit; reports, never fails
python scripts/todo-graph.py render             # mermaid dependency graph
python scripts/todo-graph.py plan --sync        # re-derive the checkboxes AND re-align every table (except one under <!-- no-align -->)
python scripts/todo-graph.py plan --check       # fail if the boxes are stale or a section has no row
python scripts/todo-graph.py resolve 'D03 T01 §3'   # ref -> file, section, deps, status
```

A table whose preceding line is `<!-- no-align -->` (blank lines between are fine) is left exactly as written, so wide prose tables such as the plan's acceptance bar wrap naturally instead of being padded to their longest cell; `plan --check` never fails on alignment either way.

The scripts are stdlib-only by design: no install step stands between a fresh clone and validating the plan. On Windows, `python` is the interpreter; use `python3` where that is what your shell has.

`resolve` is the front door for the two section skills, and it takes whatever you already had in front of you: a `DNN TNN §N` reference, a `<path> §N` pair, or a row pasted straight out of `implementation-plan.md`, backticks, pipes and all. Its exit code carries the verdict: `3` means the section is already `[x]` (audit stance, not implementation), `4` means a dependency is unmet, `5` means the section moved out of the tree. So

```
process todo section: | [ ] | `D00 T01 §1` | Wire the TODO gate into every clone | 4 |
```

is a complete instruction: nobody has to translate domain `00` and TODO `01` into a filename, which is the step that gets done wrong at 3am.

`build/` is gitignored: the cache is always reproducible from the markdown.

### The implementation plan: phases and rows

[`implementation-plan.md`](./implementation-plan.md) is the second derived artefact, and the only one that is committed: it is prose a person reads, so it cannot live in `build/`. Its structure is authored; its boxes, item counts, and progress line are derived.

- A phase is a level-3 heading of exactly the shape `### Phase <N> -- <Title>`, numbered from 0 in run order, followed by one paragraph saying why it runs where it does, then one table.
- The table header is `| ✔ | Section | Deliverable | Items |`. Each row is `| [ ] | \`DNN TNN §N\` | <deliverable> | <items> |`: the box and the items cell are rewritten by `plan --sync`, the deliverable is prose you author (usually the Implementation Order row's deliverable).
- **Every section in the tree appears in exactly one row of exactly one phase.** Phases have no size limit (see "The budget and the backlog" below). Authoring a TODO file therefore includes placing each of its sections in a phase table; `plan --check` fails on a section with no row, a row naming no section, a duplicated row, or a stale box.
- A section's phase is chosen so every `Depends On` edge points at a section in the same or an earlier phase, and within a phase rows run in table order; `groom-plan` checks both.
- The `> **Progress:**` line under the title is rewritten by `plan --sync`, including the tree's size (sections, and how many of them a campaign discovered) and the backlog's entry count, in the form `<N> sections (<M> discovered); backlog <K> entries.`, and `plan --check` fails when the line is stale. Never type a total into prose.

The boxes **are never ticked by hand**; `plan --check` runs in CI and in the pre-commit hook's validate path, so a stale projection fails instead of quietly misinforming whoever reads it next. Run `plan --sync` after any row flips.

**CI enforces exactly this contract and nothing more.** The plan workflow runs `self-test`, `validate`, and `plan --check` on every push touching `todo/`, `scripts/`, or the workflow itself, so a FATAL (or a NEW warning) fails the build like any other defect.

### The budget and the backlog

Nothing in the plan is capped. Planning the operator asks for was never capped (operator decisions, 2026-09-26 and 2026-09-27: "Why is there a phase limit on planning, should the limit not only be on new sections beign created automatically, but even then that shoiuld not be a small limit"), and on 2026-09-27 the operator removed the last two caps, the 15 discovered sections per run and the 500-entry backlog: "the cap is worrying me, because I'm worried features will be left behind." The safeguards chosen in their place are "No drop without operator approval", "Remove the backlog cap", "Release-time backlog gate", and "Remove the 15-per-run cap too". So the rules here are about provenance and loss, not size: every discovered section says which run filed it, nothing leaves the backlog without a trace, and no release ships without reviewing the backlog for its app. `validate` enforces all of it as FATAL, so the commit hook and CI refuse a breach. The structural limits (30 items per section, 55 sections per file) are separate and unchanged.

**Operator-directed and discovered sections.** A section written in an attended session at the operator's request is operator-directed: it carries nothing extra. A section an agent files on its own during a campaign (a `process-phase` gap audit, a `review-todo-section` research or plan-review finding, a `groom-plan` gap scan, an adjacent defect or prerequisite filed through `add-todo` mid-run) is discovered, and carries one line in its body, directly under its heading:

```
**Origin:** discovered run=<run id> <YYYY-MM-DD> -- <what found it>
```

The run id is the 12-hex-digit id `campaign_guard.py` minted for the run (the one its run file's `run=<id>` markers carry); a groom outside a campaign mints one with `python scripts/campaign_guard.py mint-generation` and records it in the groom record. The ` -- <what found it>` note is optional. No line means operator-directed. The line is provenance, not a quota: `query growth` and `query budget` report discovered sections by run so the operator can see what a campaign added, and no count of them fails anything. `validate` refuses a near miss (a malformed id or date, a missing word, `**Origin:** operator`), a second Origin line in one section, and one outside a numbered section (`origin-malformed`), so a discovered section cannot pass as operator-directed.

**`todo/budget.json`** (schema 3) records the budget decisions:

- `backlog_cap` and `per_run_discovered_sections`: both `null`, meaning no cap. A whole number here is `budget-malformed`.
- `history`: an append-only list of `{date, change, reason, approved_by, snapshot}` entries. Entries 1 to 3 (2026-09-26) are schema 1 snapshots with the retired phase ceilings, entry 4 is the schema 2 snapshot with the 15-per-run and 500-entry caps, and entry 5 (2026-09-27) is the schema 3 snapshot with both caps `null`. Old entries stay as written and readable; a history only moves forward (no schema 1 or 2 snapshot after a schema 3 one), and it must hold a schema 3 entry.

The live values must equal the latest entry's `snapshot` (`budget-unrecorded-change` otherwise). The history is checked against the committed file (`git show HEAD:todo/budget.json`): an entry edited or removed fails. An entry that raises a cap (removing one counts as a raise) must say `approved_by: operator` and quote the operator's words in `reason`. No skill changes the budget on its own initiative.

**`todo/backlog.md`** is a flat list of ideas worth keeping that are not planned work. It is not in the plan, never runnable, never counted by plan parity, never capped, and nothing may defer to it. One entry per line:

```
- [B-NNN] <title> -- source: <key> -- added: YYYY-MM-DD -- why deferred: <text> -- promote when: <text>
```

with optional `app:` (`stilus`, `gesso`, `albumen`, or `suite`; no field reads as `suite`), `summary:`, and `needs:` fields (`needs:` cites full `DNN TNN §N` refs to live sections, or other backlog ids), and the repeatable `merged:` and `reviewed:` fields below. `source` is one key token: a legacy key, a finding ID, or the `-> SOURCE:` key the section would carry, so a scan that runs twice finds its own entry. Ids are taken in order and never reused. `validate` refuses a malformed line, a line that reads as a section, a dead or short ref, a duplicate id or source, and an entry whose source a live section already carries. `query backlog` lists it.

**The admission test** applies to discovered work only. A campaign files a discovered section only when the work is one of:

1. a defect in shipped or in-flight work;
2. something an aim in the plan's acceptance bar requires;
3. a prerequisite of an existing planned row.

Everything else (a competitor feature, a premium win, a nice-to-have from a review) goes to the backlog, where it is kept, not lost. Work the operator asks for skips the test: the operator's request is the admission. A discovered item that passes the test lands where it fits best: an item on an open section whose scope holds it, or a new section with its Origin line. There is no overflow, because there is no cap.

**No drop without operator approval.** Every source key HEAD's `todo/backlog.md` holds (an entry's `source`, a merge marker, or a removal record) must still be accounted for in the working file, or `validate` fails with `backlog-dropped` (checked against `git show HEAD:todo/backlog.md`, skipped when HEAD has no such file). An entry leaves the backlog in exactly three ways:

1. **Promotion**: `add-todo` on the entry. The promoting commit writes the section with the entry's source as its `-> SOURCE:` line and deletes the entry. A promotion the operator asks for is operator-directed; one a campaign makes on its own passes the admission test and carries an Origin line.
2. **Merge**: two entries for one real-world thing become one. The survivor (the lower id) keeps the absorbed entry's key as a merge marker, in its `summary:` or as its own `merged:` field, and keeps it for as long as it lives:

   ```
   merged: `<source-key>` (B-NNN, YYYY-MM-DD)
   ```

   The backticks are required; the parenthesis (the absorbed id and the day) is recommended. A marker naming a key a live entry still carries is `backlog-duplicate`: the merge deletes the absorbed entry.
3. **Operator removal**: only when the operator says so, in words. The removing commit deletes the entry and appends one line under `## Removed with operator approval` at the end of `todo/backlog.md`:

   ```
   - B-NNN <source> -- removed YYYY-MM-DD -- operator: "<the operator's words, verbatim>"
   ```

   A record's id and source are never reused, and the record itself is never deleted (deleting it is `backlog-dropped` too). No skill removes an entry on its own judgement that it is stale; it asks the operator.

**The release-time backlog gate.** Every release section (one whose checklist pushes an app tag, ``Push the tag `<app>-vX.Y.Z` ``, the same test `design-deviation-open-at-release` uses; `isotone-vX.Y.Z` is the suite release) carries the item

```
- [ ] Run the backlog review for `<app>-vX.Y.Z`: ...
```

or `validate` fails with `release-backlog-review-missing`. Running it means walking every backlog entry whose `app:` is that app or `suite` (every entry, for an `isotone` release) and, for each, either promoting it into a section (through `add-todo`; a full promotion deletes the entry) or asking the operator whether it may wait and recording the answer on the entry:

```
-- reviewed: <app>-vX.Y.Z YYYY-MM-DD promoted DNN TNN §N
-- reviewed: <app>-vX.Y.Z YYYY-MM-DD deferred by operator: "<the operator's words>"
```

`promoted` is for an entry only part of which became a section (the rest stays); the ref must be live. The words must not contain ` -- `. One `reviewed:` field per release per entry, appended after the entry's other fields; fields already committed are never edited or removed (`backlog-review-rewritten`). Once a release section is stamped `[x]`, every in-scope entry added on or before the stamp day must carry a `reviewed:` field for that tag, or `validate` fails with `release-backlog-unreviewed`. Release sections stamped before 2026-09-27 are not rewritten.

### FATAL blocks; WARN is ratcheted

`validate` reports two severities under a **two-layer contract**: a FATAL always exits `1` and is never ackable; a WARN is ratchet-managed, so one already in `todo/.warning-baseline` or the ack ledger exits `0`, while a NEW one prints as `WARN*` and exits `1` until it is fixed or deliberately accepted with `warnings --accept`. "Advisory" therefore describes only warnings that are already baselined or acked, never a new one.

| Severity | Exit code | Meaning |
| -------- | :-------: | ------- |
| `FATAL`  |    `1`    | The graph or the format is broken: a `Depends On` that does not resolve, a section without its Implementation Order row, a row without its section, a one-sided XREF, a deferral with no owner, a `superseded` TODO with no successor, and every other structural class in the per-class table below. Fix it before doing anything else. |
| `WARN`   | see below | Ratchet-managed: a warning already in `todo/.warning-baseline` or the ack ledger exits `0`; a NEW one prints as `WARN*` and exits `1` until fixed or deliberately accepted with `warnings --accept`. |

**The per-class map, mirrored from `SEVERITY_MAP` in `scripts/todo-graph.py`: the self-test compares this table to the map row-for-row, so editing one without the other fails `self-test`.** The rule is push-time actionability: FATAL where the fix is mechanical and the defect is a structural-integrity break; WARN where the fix is a judgement call a red build cannot resolve.

| Class | Severity | Why |
| ----- | -------- | --- |
| `over-section-cap` | FATAL | A TODO file may hold at most **55** sections. Past that the next work opens a NEW file in the same domain, split by subject. Section numbers are permanent addresses, so a file can never be renumbered or made smaller. |
| `duplicate-source-key` | FATAL | Two sections claim the same `-> SOURCE: <key>`. An automated filer stamps what it filed FROM, so a scanner that runs twice cannot open a second row for one build failure. |
| `evidence-citation-short-form` | FATAL | New evidence cites full `DNN TNN §N` refs on stamps, findings files, and attestations. |
| `review-citation-role-less` | FATAL | A multi-commit Review line tags every candidate with its round; round-to-commit mapping must be mechanical. |
| `review-citation-role-mismatch` | FATAL | A round tag matching no recorded panel round, or two candidates sharing one round; the mapping must correspond, not merely exist. |
| `superseded-no-successor` | FATAL | A superseded TODO must name where its work went; mechanical. |
| `depends-on-lapsed` | FATAL | An open section of a file that is neither `blocked` nor `superseded` depends (by its row or by the file's `depends_on`) on a section that lapsed with its superseded file. That section is never stamped, so the dependent would wait for ever with no other sign; the edge is re-pointed at the successor. |
| `filter-overclaim-open` | FATAL | An open checkpoint that cannot detect its promised regression; naming the tests or scripts is a two-minute fix. |
| `filter-overclaim-stamped` | WARN | The stamp must not be reopened; the fix-forward channel owns it. |
| `no-commit-item` | FATAL | One section = one commit is the format's core contract. |
| `partial-flip-shipped` | FATAL | An unticked micro-step outside the exemptions inside a `[x]` section breaks the shipped claim itself. |
| `commit-history-unreadable` | WARN | History the `Commit:` binding cannot read is unverified, not broken; a bare-tree export must still validate. |
| `fidelity-missing-lines-open` | FATAL | A Fidelity surface with no Job/Treatment/Chrome is unimplementable in house style. |
| `fidelity-missing-lines-stamped` | WARN | Fix-forward: the gap is real, the stamp stays. |
| `no-checklist-items` | FATAL | An empty section is unimplementable (co-emits `no-commit-item`). |
| `over-30-items` | WARN | Sizing is a judgement call; a red build cannot split a section. |
| `frozen-no-freeze-check` | FATAL | A frozen TODO without its check is a safety-marker mismatch; mechanical either way. |
| `freeze-check-not-frozen` | FATAL | A Freeze check in a TODO whose frontmatter does not say `frozen: true` is the same safety-marker mismatch in the other direction; mechanical fix. |
| `bare-todo-ref` | WARN | Prose legitimately mentions a TODO file without a section. |
| `one-sided-xref` | FATAL | This spec calls it broken; the validator agrees. |
| `deferral-no-owner` | FATAL | A deferral with no owner is an abandonment. |
| `resolved-owner-unshipped` | WARN | Recording early resolution is evidence, not a defect. |
| `missing-from-index` | FATAL | Two-line mechanical fix; discoverability is structural. |
| `malformed-stamp` | FATAL | A `Verified:` line the parser refused. It reads as evidence while verifying nothing, so it is worse than a missing stamp; the fix is to write the line correctly. |
| `needs-unknown` | FATAL | A `**Needs:**` value outside the closed list in `todo-graph.py` (`NEEDS_ALLOWED`). The list is closed so a misspelt host cannot silently unmark a section that cannot run without it. |
| `moved-target-missing` | FATAL | A `> **Moved:**` marker that names no file, or a file that does not exist. The marker takes the section out of `query ready`, the plan and the progress totals on the strength of that pointer, so a dead pointer would hide work. |
| `review-pending-verified` | FATAL | A `[x]` row whose section carries `> **Review pending:**`. A parked review means the stamp never landed (`review-todo-section` unwinds a staged stamp and row flip before writing the marker), so a verified row carrying it is a stamp nobody reviewed. |
| `review-pending-malformed` | FATAL | A `> **Review pending:**` marker whose body is not `<UTC> candidate <base>..<head>: <reason>`. It still parks the section (a blank marker included), but nobody can tell when or why it parked, so it blocks until rewritten. |
| `pending-control-contract` | FATAL | Reserved: the coming-soon inspector is not ported yet, so this class cannot fire until it lands. |
| `stamp-no-opus-panel` | FATAL | A stamp whose findings carry no panel verdicts. It reads as reviewed evidence while verifying nothing. The governing record is the last `GPT panel` section; a last `Claude panel` (or legacy `Opus panel`) section fails, because the writer never reviews. The class keeps its historical name and the legacy date rules the ported validator carries. |
| `requires-unknown` | FATAL | A `**Requires:**` value outside the closed list in `todo-graph.py` (`REQUIRES_ALLOWED`). The list is closed so a misspelt capability cannot silently unmark a section. |
| `requires-no-reason` | FATAL | A `**Requires:**` mark without its `-- reason`. The citation is what makes the mark auditable instead of vibes. |
| `manual-unmarked` | FATAL | A section of `todo/99-manual/` without `**Requires:** operator`. Without the mark an operator-only row reads as dependency-ready, and a runner takes it the moment its dependency ships (D00 T01 §11). |
| `stamp-no-plan-review` | FATAL | A stamp that carries no `Plan review:` completion marker. The plan-review round is required procedure. |
| `plan-review-malformed` | FATAL | A plan-review record the query cannot parse: a `Plan review` section without its Manifest line or its Ledger block, a non-row line inside the block, or a content-illegal row. |
| `filed-target-no-backlink` | FATAL | A filed ledger row whose target file carries no back-link. The filing is untraceable from the target side, so remediation cannot be attributed to the finding. |
| `stamp-reopened` | FATAL | A `> **Reopened:**` line outside its shape, on a still-checked row, or with a still-stamped dependent. A reopen that does not void proof downstream lets work continue on invalid evidence. |
| `plan-review-duplicate-id` | FATAL | A finding ID appearing twice in one ledger. Multi-target findings ride one row with every target, never split rows. |
| `plan-review-no-lineage` | FATAL | A `Plan review:` marker without run lineage: no run ID, a reused run ID, a rerun marker naming no superseded run, or a run the manifest does not carry. |
| `ledger-history-violation` | FATAL | A ledger row whose disposition moved the forbidden way against the committed record, or a row that vanished. Later evidence amends via a new row, never by rewriting the old one. |
| `provenance-malformed` | FATAL | A findings file without a well-formed `Provenance:` line, or a provenance line outside the field shape, without a shaped run ID, with an unresolving candidate, a missing path, or a run no marker of its section carries. |
| `ledger-supersession-broken` | FATAL | A ledger row whose `supersedes` link names no row of its block, crosses review namespaces, or closes a cycle. |
| `risk-acceptance-malformed` | FATAL | A `Risk accepted:` line outside the record shape, with an uncoverable target, expiring before it is recorded, or reviewed outside its record-expiry window. |
| `risk-acceptance-silent-edit` | FATAL | A risk acceptance whose owning record changed after the evidence commit without a superseding record. |
| `risk-acceptance-chain-broken` | FATAL | A `supersedes <date>` link that names no earlier record on its target, points forward, branches, or cycles. |
| `skill-citation-unresolved` | FATAL | A skill citing a full section ref (`DNN TNN §N`) that resolves to no live section. |
| `skill-citation-short-form` | FATAL | A skill citing a short section form (a bare section mark, `TNN` plus a section, or a file plus a section) instead of a full `DNN TNN §N` ref. |
| `budget-malformed` | FATAL | `todo/budget.json` missing, unparseable, or outside schema 3: an unknown key (a phase ceiling included), a live cap that is not `null`, a history entry out of shape, out of date order, or older in schema than the one before it, or a history with no schema 3 entry. |
| `budget-unrecorded-change` | FATAL | A live value that differs from the latest history snapshot, a history entry edited or removed against the committed file, or a raise (removing a cap included) of `backlog_cap` or `per_run_discovered_sections` without `approved_by: operator` and the operator's quoted words. |
| `origin-malformed` | FATAL | A `**Origin:**` line outside the grammar `**Origin:** discovered run=<12-hex run id> <YYYY-MM-DD>` (optional ` -- <note>`), a second Origin line in one section, or one outside a numbered section: a discovered section whose provenance nobody can read. |
| `backlog-malformed` | FATAL | A `todo/backlog.md` line outside the entry grammar, a line that reads as a section (checkbox, numbered heading, stamp, XREF), an entry citing a dead or short section ref, or a merge marker, `reviewed:` field, or operator removal record outside its grammar (or a record outside its heading). |
| `backlog-duplicate` | FATAL | A backlog id or source key used twice (entries, merge markers, and removal records share the namespace), or a source key a live section already carries: a promoted entry leaves the backlog in the promoting commit. |
| `backlog-dropped` | FATAL | A source key HEAD's backlog holds (an entry, a merge marker, or a removal record) that the working file no longer accounts for: not carried by a live section's `-> SOURCE:` line, a surviving entry's merge marker, or an operator removal record. Nothing leaves the backlog without the operator's approval. |
| `backlog-review-rewritten` | FATAL | A `reviewed:` field HEAD's entry carries that the working entry lost or changed: a release's backlog review is append-only. |
| `release-backlog-review-missing` | FATAL | A release section (it pushes an app tag) without its ``Run the backlog review for `<tag>` `` checklist item. |
| `release-backlog-unreviewed` | FATAL | A release section stamped `[x]` while a backlog entry in its scope (its app or `suite`; every entry for `isotone`), added on or before the stamp, has no `reviewed:` field for that tag. |
| `parity-id-missing` | FATAL | A competitor source id under `docs/parity/sources/` that no catalog row places: a capability with no owner, the gap the parity acceptance-bar aim exists to refuse. |
| `parity-id-duplicate` | FATAL | A source id two catalog rows place: one capability with two owners, so neither status can be trusted. |
| `parity-id-unknown` | FATAL | A catalog cell naming an id its source file does not define, or a token that is no id: a placement pointing at nothing. |
| `parity-np-duplicate` | FATAL | A catalog feature id (`NP-`) on two rows: ids are stable addresses, never reused. |
| `parity-ip-duplicate` | FATAL | A Gesso catalog feature id (`IP-`) on two rows: the Gesso counterpart of `parity-np-duplicate`, since ids are stable addresses, never reused. |
| `parity-lp-duplicate` | FATAL | An Albumen catalog feature id (`LP-`) on two rows: the Albumen counterpart of `parity-np-duplicate`, since ids are stable addresses, never reused. |
| `parity-ip-route-dead` | FATAL | A catalog row routed to another catalog (`other-app: Gesso IP-####` in the Albumen catalog) whose target row is missing, or is not planned, shipped, in the backlog, or excluded: a feature routed to a row that does not exist, routes onward, or loops back has no owner, and the release of the app it was sent to would never see it. |
| `parity-orphan-row` | FATAL | A catalog row with no source id in any column whose Notes name no row that routes to it: a row no competitor inventory explains exists only because another catalog routed a feature there, and it must say which row did, or it is a feature nobody asked for and no coverage count reaches. |
| `parity-status-malformed` | FATAL | A catalog status outside the grammar of `docs/parity/README.md`: `plan` or `shipped-scope` with a full `DNN TNN §N` ref, `backlog B-NNN`, `excluded: <reason>` (`cloud`, `platform`, `removed`, or `scope`), `other-app:` naming Stilus, Gesso, Albumen, Tinctura, Capio, Folium, or none, then a reason, or `to-author` with a full `DNN TNN §N` ref. |
| `parity-ref-dead` | FATAL | A `plan` or `shipped-scope` ref naming no section in `todo/`, a section carrying `> **Moved:**`, or a section that lapsed with its superseded file (never built): the row's owner is gone. A stamped section of a superseded file stays a valid owner. |
| `parity-backlog-dead` | FATAL | A `backlog B-NNN` status naming no live entry in `todo/backlog.md`, for example an entry promoted without its catalog rows following. |
| `parity-input-damaged` | FATAL | A catalog or inventory file missing while `docs/parity/` exists, a row whose cell count differs from its table header, or a source id defined twice in one file: a damaged input fails naming the file and line instead of quietly shrinking the count. |
| `parity-totals-drift` | FATAL | A catalog's Totals table (features and source rows per status kind and in all) or Areas list (`- [Name](#anchor) (N)`) disagrees with its rows, or a part of it is missing, repeated, or malformed: the summary a reader trusts must be the one the rows add up to. |
| `parity-to-author-stale` | FATAL | A planned app's catalog row `to-author <DNN TNN §N>` whose ref names no open section: the authoring section it waits on is missing, moved, or stamped without rerouting the row to `plan` (`docs/parity/README.md`, Status grammar). |
| `design-missing` | FATAL | A section whose Fidelity line names a surface carries no `**Design:**` line and is not listed in `todo/.design-baseline`: a surface built from a guess instead of the spec it implements 1:1. |
| `design-malformed` | FATAL | A `**Design:**` or `**Design deviation:**` line outside its grammar (near misses included), a second Design line in one section, a line outside a numbered section, or `new surface:` without the item that adds the spec to `docs/design/` first. |
| `design-dead-ref` | FATAL | A Design ref whose file does not exist or whose anchor matches no heading (slugged GitHub-style) or HTML id, or a deviation whose follow-up names no live section. |
| `design-baseline-stale` | FATAL | A `todo/.design-baseline` ref that now has its Design line, is stamped, is no longer a surface, names no section, is listed twice, or is not a ref: the list only shrinks, in the commit that makes the entry unnecessary. |
| `design-baseline-grown` | FATAL | A `todo/.design-baseline` ref HEAD does not list: the baseline records the gaps of 2026-09-27, and a new gap is never exempted. |
| `design-deviation-open-at-release` | FATAL | A `**Design deviation:**` still open (its follow-up row not `[x]`) in a file whose app has a release section (the one that pushes its tag) stamped on or after the day the deviation opened. |
| `design-layout-map-missing` | FATAL | An app surface section (Stilus, Gesso, Albumen, Tinctura, Capio, or Folium; shared `01-core` controls exempt) that builds or changes a menu, tool rail, toolbar, tool strip, options or property bar, panel, dialog, or Preferences page (zero dialog or Preferences exemption) lacks a direct or transitive dependency on its app's layout-map producer (`D01 T13 §3`/`§4`/`§5`, `D07 T01 §3`, `D08 T01 §3`, `D09 T01 §3`) or omits `docs/design/layout-maps/<app>.md` from its `**Design:**` line once that map exists (`D01 T13 §7`). |
| `proof-table-malformed` | FATAL | `todo/README.md`'s proof table under `## Proof: what a Test checkpoint may cite` is missing, lacks its four columns (`Proof`, `What it is`, `Runner`, `What it cannot prove`), omits or duplicates one of the eight proof kinds, leaves a `Runner` cell blank or placeholder, or marks a runner unusable outside `unusable for a stamp until DNN TNN §N lands` with a live open section ref (`D00 T05 §10`). |
| `checkpoint-proof-unusable` | FATAL | A section's `**Test checkpoint:**` cites a proof kind or sub-runner that `todo/README.md`'s proof table marks `unusable for a stamp until DNN TNN §N lands` (`D00 T05 §10`): a checkpoint may never cite a gate that does not exist yet. The one exception is an open section that is the marker's owner or depends on it, directly or through other sections, which may declare the proof it will use (`D00 T07 §3`); the owner's stamp rewrites the marker to its runner command. |
| `stamp-receipt-invalid` | FATAL | A JSON-receipt `Review:` stamp (`docs/reviews/<slug>.json`) whose receipt is missing, unreadable, or disagrees with `.conclave/reviewers.toml`, the recorded `scripts/review-dispatch.py` envelopes, the section's 40-character commit SHA, or a filed completion-gap target. |

Treat a warning as a decision to make rather than noise to clear. The tree starts at zero FATAL and zero non-baselined warnings, and it is worth keeping there.

## Skills

| Skill                   | Use                                                                              |
| ----------------------- | -------------------------------------------------------------------------------- |
| `add-todo`              | **Front door.** Route new work to the right domain, file, and section            |
| `create-todo`           | Author a whole new TODO file, wire XREFs, update indexes                         |
| `plan-new-feature`      | Plan a new app feature or a new app from idea to a distribution-ready TODO file  |
| `groom-plan`            | Harden the tree for a weaker executor: sequence, drift, gaps, complete features  |
| `process-todo-section`  | **Fact-check the plan, correct what has drifted, then ship exactly one section** |
| `review-todo-section`   | Quality gate after implementation; writes the stamp                              |
| `process-todo-file`     | Loose-end sweep and closure when every section is `[x]`                          |
| `process-phase`         | Attended phase runner: repair + gap-audit the phase, then ship it to 100%        |
| `process-plan`          | Front door for `implementation-plan.md`; chains ready phases                     |

When something needs doing, start at `add-todo`: it decides whether the work belongs in an existing section, needs a new one, warrants a whole new file (delegating to `create-todo`), or is already covered. Reaching for `create-todo` directly tends to produce a second TODO over an existing one.
