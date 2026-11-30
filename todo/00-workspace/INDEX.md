# 00 Workspace

> **Phases 0 to 3**

Toolchain, solution, gates, CI, and the TODO system every later domain leans on. Nothing here ships to a user; everything later depends on it being boring and green.

## TODOs

| TODO | Title | Status |
| ---- | ----- | :----: |
| [TODO-08](./TODO-08-sdk-platform-build.md) | Impossible SDK as the Build Platform: the Pins, the SDK-Toolchain Release, and the Boundary Checks | draft |
| [TODO-07](./TODO-07-native-replan.md) | The Native Re-plan, Phase by Phase | draft |

## Completed

| TODO | Title | Completed |
| ---- | ----- | :-------: |
| [TODO-04](./TODO-04-native-code-policy.md) | The C++ Standard, the Dependency Register, the Benchmark Harness, and the Advisory Job | 2026-11-09 |
| [TODO-06](./TODO-06-retire-csharp.md) | Retire the C# Code and the .NET Toolchain | 2026-11-12 |
| [TODO-01](./TODO-01-dev-automation.md) | Dev-Automation Wiring | 2026-11-13 |
| [TODO-03](./TODO-03-repo-layout.md) | Repository Layout, Visual Baselines, and App Icon Export | 2026-11-13 |
| [TODO-05](./TODO-05-native-spine.md) | The Native Spine: Toolchain, Build, Gates, and CI | 2026-11-30 |

## Superseded

| TODO | Title | Superseded by |
| ---- | ----- | ------------- |
| [TODO-02](./TODO-02-build-and-test-debt.md) | Build and Test Debt from the Import | [TODO-06](./TODO-06-retire-csharp.md), 2026-11-12: the debt left with the C# code; its two stamped sections stay as shipped |

## In scope

- The pinned native toolchain (`native/toolchain.json`), the CMake presets, and one-command build, test, publish, and package scripts
- Warnings as errors, analyzers, and one command that runs every gate (`scripts/check-all.ps1`)
- CI workflows, the commit hook, and the provisioning script
- The native toolchain pin, the CMake presets, the vcpkg baseline, the C++ gates, and native CI (TODO-05)
- The C++ standard (standards/cpp.md), the dependency register and its gate, the advisory job, and the developer-only benchmark harness
- The checks that keep the plan honest about itself: the TODO graph, claims, the findings ledger, and the campaign guard
- The raster app icons generated from the committed SVG sources under `resources/icons/`, with a check that they match

## Out of scope

- `isotone::core`, `isotone::ui`, and the apps (01 to 04, 07 to 09)
- Release packaging and signing (05), which consumes the build this domain writes
- Developer and user documentation content (06)

---

Format spec: [../README.md](../README.md) · Root index: [../TODO-00-INDEX.md](../TODO-00-INDEX.md)
