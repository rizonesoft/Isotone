#Requires -Version 7.0
<#
.SYNOPSIS
  Runs every local gate: the plan and review tooling, the design-contract checks, and the native C++23 build and test stages.
.DESCRIPTION
  1. python scripts/todo-graph.py self-test
  2. python scripts/todo-graph.py validate
  3. python scripts/todo-graph.py plan --check
  4. python scripts/todo-claims.py
  5. python scripts/todo-findings.py --check
  6. python scripts/todo-runs.py --check
  7. python scripts/campaign_guard.py --self-test
  8. python scripts/build-design-site.py --check (docs/design/index.html is current), then
     python scripts/build-app-icons.py --check (the app icon SVGs match their generator), the same --check
     of generate-small-icons.py and build-suite-mark.py (the suite icon), python scripts/export-icons.py --check
     (every raster under resources/icons/ is a fresh render of its SVG, D00 T03 §3), and its test; each is a SKIP
     with a warning when scripts/requirements-icons.txt is not installed
  9. python scripts/design-lint.py --self-test
  10. python scripts/design-lint.py --baseline docs/design/.lint-baseline.json, then the layout-map checker
      (D01 T13 §2): python scripts/layout-map.py --self-test, python scripts/layout-map.py, and
      python scripts/tests/test_layout_map.py, then the token tables of
      isotone::ui against the design (D01 T14 §1): python scripts/generate-ui-tokens.py --check and
      python scripts/tests/test_generate_ui_tokens.py, then the drift gate
      (D00 T01 §10): python scripts/drift-check.py --self-test, python scripts/drift-check.py (the tree
      against docs/facts.json), and python scripts/tests/test_drift_check.py
      (no new design-contract violation in the UI sources; standards/design-contract.md)
  11. python scripts/panel_slots.py --self-test
  12. python scripts/panel_slots.py validate (the reviewer pin, the delegate pin,
      and the .claude/agents definitions; standards/delegation.md)
  13. python scripts/review_pin.py --check and python scripts/tests/test_review_pin.py
  14. python scripts/review-dispatch.py --check-pin, then test_review_dispatch.py,
      test_review_prompt.py, test_three_pass.py, test_isotone_three_pass_stamp.py,
      and test_ci_status.py
  15. python scripts/weakening-scan.py --self-test
  16. python scripts/tests/test_automations.py (the scheduled tasks, their
      runner, alert, and installers; .conclave/automations/README.md)
  17. python scripts/tests/test_pin_automations.py (the pin checks and the
      settings hook scripts)
  18. python scripts/tests/test_merge_prs.py (the dependency pull request
      merger, D00 T01 §12) and python scripts/tests/test_render_design_reference.py
      (the design reference renderer: browser ownership, picture checks, the
      self-contained report, the folder re-check; D00 T01 §9)
  19. python scripts/ci_watch.py --self-test and python scripts/completion_check.py --self-test
  20. python scripts/lsp-mcp-server.py --self-test and
      python scripts/tests/test_lsp_mcp_server.py (the Antigravity LSP MCP
      multiplexer and workspace plugin manifest)
  21. python scripts/native-deps-lint.py --self-test (D00 T04 §1) and
      python scripts/check-native-advisories.py --self-test (D00 T04 §3)
  22. The native stages (skipped with -SkipNative), each inside scripts/dev-env.ps1
      where it builds or inspects, its full output in build/check-all/<stage>.log:
      native presets (every non-hidden configure preset in native/CMakePresets.json
      is owned by a build stage, D00-T05-S7-PR7); native toolchain (dev-env.ps1
      -Check for x64 and arm64); native x64-debug, x64-release (with native benchmarks
      smoke), x64-asan, and x64-fuzz-msvc (cmake --workflow: configure, build, test);
      native arm64-debug, arm64-release, and arm64-asan (configure and build: an ARM64
      test runs on ARM64, D00 T05 §8);
      native x64-dist and arm64-dist; native deps (native-deps-lint.py: the register,
      managed-source guard, and the link graphs, D00 T04 §1 and D00 T06 §3); native analyze
      (x64-analyze and arm64-analyze); native std (native-std-check.py over every preset
      folder); native pe (native-pe-check.py over every preset folder); native format
      (native-format.ps1 -Check); native tidy (native-tidy.ps1); native artifacts
      (native-artifact-gate.py --policy shipping --require-built: Debug, Release,
      analyze, and dist); native artifacts asan (--policy asan --require-built);
      native asan-coverage (--asan-coverage --require-built); and the native Python
      gates, the self-tests of native-std-check.py, native-pe-check.py, and
      native-artifact-gate.py, then test_dev_env.py, test_native_format.py,
      test_native_tidy.py, test_native_asan.py, test_native_fuzz.py, and
      test_run_arm64_tests.py.
  A python gate whose script is absent is skipped with a warning. Every gate
  runs even after an earlier failure; the exit code is 1 when any gate failed.

  Where Bosun is installed (the development machine; CI has none), the whole run
  takes one of its build slots, so heavy jobs from every repository and session
  on the machine take turns for memory, and the run and everything it starts
  end together inside Bosun's write budget. A run already inside a slot
  (BOSUN_SLOT) passes straight through.
.EXAMPLE
  pwsh scripts/check-all.ps1
  pwsh scripts/check-all.ps1 -SkipNative
#>
[CmdletBinding()]
param(
  [switch]$SkipNative
)
$ErrorActionPreference = 'Stop'

if (-not $env:BOSUN_SLOT -and (Get-Command -Name bosun -CommandType Application -ErrorAction Ignore)) {
  $forward = @()
  if ($SkipNative) { $forward += '-SkipNative' }
  & bosun run -- pwsh -NoProfile -File $PSCommandPath @forward
  exit $LASTEXITCODE
}

. "$PSScriptRoot/_common.ps1"

$results =[System.Collections.Generic.List[object]]::new()

function Invoke-Gate([string]$Name, [scriptblock]$Body) {
  Write-Step $Name
  $sw = [Diagnostics.Stopwatch]::StartNew()
  $status = 'PASS'
  try {
    $global:LASTEXITCODE = 0
    & $Body
    if ($LASTEXITCODE -ne 0) { $status = "FAIL (exit $LASTEXITCODE)" }
  } catch {
    $status = "FAIL ($($_.Exception.Message))"
  }
  $results.Add([pscustomobject]@{ Gate = $Name; Status = $status; Seconds = [math]::Round($sw.Elapsed.TotalSeconds, 1) })
}

function Invoke-PythonGate([string]$Name, [string]$Script, [string[]]$Arguments) {
  $path = Join-Path $RepoRoot "scripts/$Script"
  if (-not (Test-Path $path)) {
    Write-Warning "check-all: $Script not found; skipping '$Name'"
    $results.Add([pscustomobject]@{ Gate = $Name; Status = 'SKIP (script absent)'; Seconds = 0 })
    return
  }
  $py = $script:Python
  Invoke-Gate $Name ({ & $py $path @Arguments }.GetNewClosure())
}

# The icon generators need the packages in scripts/requirements-icons.txt; without them each icon gate is a SKIP with a
# warning naming the file, not a failure, the same as a gate whose script is absent.
function Invoke-IconGate([string]$Name, [string]$Script, [string[]]$Arguments) {
  if ($null -eq $script:IconPackages) {
    & $script:Python -c "import resvg_py, PIL, fontTools" *> $null
    $script:IconPackages = ($LASTEXITCODE -eq 0)
  }
  if (-not $script:IconPackages) {
    Write-Warning "check-all: resvg_py, PIL, or fontTools does not import; install scripts/requirements-icons.txt to run '$Name'"
    $results.Add([pscustomobject]@{ Gate = $Name; Status = 'SKIP (scripts/requirements-icons.txt not installed)'; Seconds = 0 })
    return
  }
  Invoke-PythonGate $Name $Script $Arguments
}

function Invoke-NativeGate([string]$Name, [string[]]$Command) {
  # The stage's full output goes to build/check-all/<stage>.log; a failing stage prints its last lines.
  $log = Join-Path $RepoRoot "build/check-all/$($Name -replace '[^\w-]+', '-').log"
  New-Item -ItemType Directory -Force (Split-Path $log) | Out-Null
  Invoke-Gate $Name ({
      & $Command[0] @($Command | Select-Object -Skip 1) *> $log
      if ($LASTEXITCODE -ne 0) { Get-Content $log -Tail 15 | Write-Host; Write-Host "check-all: full log $log" }
    }.GetNewClosure())
}

function Invoke-InNative([string]$Name, [string]$Arch, [string]$Block) {
  Invoke-NativeGate $Name @('pwsh', '-NoProfile', '-File', (Join-Path $RepoRoot 'scripts/dev-env.ps1'), '-Arch', $Arch,
    '-Run', $Block)
}

$script:IconPackages = $null
$script:Python = if (Get-Command python -ErrorAction SilentlyContinue) { 'python' } elseif (Get-Command python3 -ErrorAction SilentlyContinue) { 'python3' } else { $null }

Push-Location $RepoRoot
try {
  if ($script:Python) {
    Invoke-PythonGate 'todo-graph self-test' 'todo-graph.py' @('self-test')
    Invoke-PythonGate 'todo-graph validate' 'todo-graph.py' @('validate')
    Invoke-PythonGate 'todo-graph plan --check' 'todo-graph.py' @('plan', '--check')
    Invoke-PythonGate 'todo-claims' 'todo-claims.py' @()
    Invoke-PythonGate 'todo-findings --check' 'todo-findings.py' @('--check')
    Invoke-PythonGate 'todo-runs --check' 'todo-runs.py' @('--check')
    Invoke-PythonGate 'campaign_guard self-test' 'campaign_guard.py' @('--self-test')
    Invoke-PythonGate 'design site --check' 'build-design-site.py' @('--check')
    Invoke-IconGate 'app icons --check' 'build-app-icons.py' @('--check')
    Invoke-IconGate 'small suite icons --check' 'generate-small-icons.py' @('--check')
    Invoke-IconGate 'suite mark --check' 'build-suite-mark.py' @('--check')
    Invoke-IconGate 'export-icons --check' 'export-icons.py' @('--check')
    Invoke-IconGate 'export-icons tests' 'tests/test_export_icons.py' @()
    Invoke-PythonGate 'design-lint self-test' 'design-lint.py' @('--self-test')
    Invoke-PythonGate 'design-lint baseline' 'design-lint.py' @('--baseline', 'docs/design/.lint-baseline.json')
    Invoke-PythonGate 'layout-map self-test' 'layout-map.py' @('--self-test')
    Invoke-PythonGate 'layout-map' 'layout-map.py' @()
    Invoke-PythonGate 'layout-map tests' 'tests/test_layout_map.py' @()
    Invoke-PythonGate 'ui tokens --check' 'generate-ui-tokens.py' @('--check')
    Invoke-PythonGate 'ui tokens tests' 'tests/test_generate_ui_tokens.py' @()
    Invoke-PythonGate 'drift-check self-test' 'drift-check.py' @('--self-test')
    Invoke-PythonGate 'drift-check' 'drift-check.py' @()
    Invoke-PythonGate 'drift-check tests' 'tests/test_drift_check.py' @()
    Invoke-PythonGate 'panel_slots self-test' 'panel_slots.py' @('--self-test')
    Invoke-PythonGate 'panel_slots validate' 'panel_slots.py' @('validate')
    Invoke-PythonGate 'review_pin check' 'review_pin.py' @('--check')
    Invoke-PythonGate 'review_pin tests' 'tests/test_review_pin.py' @()
    Invoke-PythonGate 'reviewer pin' 'review-dispatch.py' @('--check-pin')
    Invoke-PythonGate 'review-dispatch tests' 'tests/test_review_dispatch.py' @()
    Invoke-PythonGate 'review-prompt tests' 'tests/test_review_prompt.py' @()
    Invoke-PythonGate 'three-pass tests' 'tests/test_three_pass.py' @()
    Invoke-PythonGate 'three-pass stamp tests' 'tests/test_isotone_three_pass_stamp.py' @()
    Invoke-PythonGate 'ci_status tests' 'tests/test_ci_status.py' @()
    Invoke-PythonGate 'weakening-scan self-test' 'weakening-scan.py' @('--self-test')
    Invoke-PythonGate 'automations tests' 'tests/test_automations.py' @()
    Invoke-PythonGate 'pin automations tests' 'tests/test_pin_automations.py' @()
    Invoke-PythonGate 'merge prs tests' 'tests/test_merge_prs.py' @()
    Invoke-PythonGate 'design reference renderer tests' 'tests/test_render_design_reference.py' @()
    Invoke-PythonGate 'ci_watch self-test' 'ci_watch.py' @('--self-test')
    Invoke-PythonGate 'completion_check self-test' 'completion_check.py' @('--self-test')
    Invoke-PythonGate 'lsp-mcp-server self-test' 'lsp-mcp-server.py' @('--self-test')
    Invoke-PythonGate 'lsp-mcp-server tests' 'tests/test_lsp_mcp_server.py' @()
    Invoke-PythonGate 'native-deps-lint self-test' 'native-deps-lint.py' @('--self-test')
    Invoke-PythonGate 'check-native-advisories self-test' 'check-native-advisories.py' @('--self-test')
  } else {
    Write-Warning 'check-all: python not found on PATH; skipping plan gates'
    $results.Add([pscustomobject]@{ Gate = 'python gates'; Status = 'SKIP (no python)'; Seconds = 0 })
  }

  if (-not $SkipNative) {
    $devEnv = Join-Path $RepoRoot 'scripts/dev-env.ps1'
    $workflowPresets = @('x64-debug', 'x64-release', 'x64-asan', 'x64-fuzz-msvc', 'arm64-debug', 'arm64-release', 'arm64-asan', 'x64-dist', 'arm64-dist')
    $analyzePresets = @('x64-analyze', 'arm64-analyze')
    $ownedPresets = @($workflowPresets + $analyzePresets)
    $configurePresets = @((Get-Content -Raw (Join-Path $RepoRoot 'native/CMakePresets.json') | ConvertFrom-Json).configurePresets |
      Where-Object { -not ($_.PSObject.Properties['hidden'] -and $_.hidden) } | ForEach-Object { $_.name })
    Invoke-NativeGate 'native presets' @('pwsh', '-NoProfile', '-Command',
      "`$owned = @('$($ownedPresets -join "','")'); `$cfg = @('$($configurePresets -join "','")'); " +
      "`$unowned = @(`$cfg | Where-Object { `$owned -notcontains `$_ }); " +
      "if (`$unowned) { `$unowned | ForEach-Object { `"native-presets: configure preset '`$_' has no owning build stage in scripts/check-all.ps1`" }; exit 1 }; " +
      "`"native-presets: `$(`$cfg.Count) configure preset(s) owned by build stages`"")
    Invoke-NativeGate 'native toolchain' @('pwsh', '-NoProfile', '-Command',
      "& '$devEnv' -Check -Arch x64; `$a = `$LASTEXITCODE; & '$devEnv' -Check -Arch arm64; exit [Math]::Max(`$a, `$LASTEXITCODE)")
    foreach ($preset in $workflowPresets) {
      $arch = $preset.Split('-')[0]
      Invoke-InNative "native $preset" $arch "Push-Location native; cmake --workflow --preset $preset; `$c = `$LASTEXITCODE; Pop-Location; exit `$c"
      if ($preset -eq 'x64-release') {
        Invoke-InNative 'native benchmarks smoke' 'x64' '.\artifacts\native\x64-release\benchmarks\isotone_benchmarks.exe --smoke; exit $LASTEXITCODE'
      }
    }
    if ($script:Python) {
      # The register against what the configures above installed, and the link graph of every architecture (D00 T04 §1).
      Invoke-NativeGate 'native deps' @($script:Python, (Join-Path $RepoRoot 'scripts/native-deps-lint.py'))
    }
    Invoke-NativeGate 'native analyze' @('pwsh', '-NoProfile', '-Command',
      "& '$devEnv' -Arch x64 -Run 'Push-Location native; cmake --preset x64-analyze; `$c = `$LASTEXITCODE; if (-not `$c) { cmake --build --preset x64-analyze; `$c = `$LASTEXITCODE }; Pop-Location; exit `$c'; `$a = `$LASTEXITCODE; " +
      "& '$devEnv' -Arch arm64 -Run 'Push-Location native; cmake --preset arm64-analyze; `$c = `$LASTEXITCODE; if (-not `$c) { cmake --build --preset arm64-analyze; `$c = `$LASTEXITCODE }; Pop-Location; exit `$c'; exit [Math]::Max(`$a, `$LASTEXITCODE)")
    $presetFolders = @($configurePresets | ForEach-Object { "artifacts/native/$_" })
    if ($script:Python) {
      Invoke-NativeGate 'native std' (@($script:Python, (Join-Path $RepoRoot 'scripts/native-std-check.py')) + $presetFolders)
      Invoke-InNative 'native pe' 'x64' ("python scripts/native-pe-check.py $($presetFolders -join ' '); exit `$LASTEXITCODE")
    }
    Invoke-NativeGate 'native format' @('pwsh', '-NoProfile', '-File', (Join-Path $RepoRoot 'scripts/native-format.ps1'), '-Check')
    Invoke-NativeGate 'native tidy' @('pwsh', '-NoProfile', '-File', (Join-Path $RepoRoot 'scripts/native-tidy.ps1'))
    Invoke-InNative 'native artifacts' 'x64' 'python scripts/native-artifact-gate.py --policy shipping --require-built; exit $LASTEXITCODE'
    Invoke-InNative 'native artifacts asan' 'x64' 'python scripts/native-artifact-gate.py --policy asan --require-built; exit $LASTEXITCODE'
    Invoke-InNative 'native asan-coverage' 'x64' 'python scripts/native-artifact-gate.py --asan-coverage --require-built; exit $LASTEXITCODE'
    if ($script:Python) {
      Invoke-PythonGate 'native-std-check self-test' 'native-std-check.py' @('--self-test')
      Invoke-PythonGate 'native-pe-check self-test' 'native-pe-check.py' @('--self-test')
      Invoke-PythonGate 'native-artifact-gate self-test' 'native-artifact-gate.py' @('--self-test')
      Invoke-PythonGate 'dev-env tests' 'tests/test_dev_env.py' @()
      Invoke-PythonGate 'native format tests' 'tests/test_native_format.py' @()
      Invoke-PythonGate 'native tidy tests' 'tests/test_native_tidy.py' @()
      Invoke-PythonGate 'native asan tests' 'tests/test_native_asan.py' @()
      Invoke-PythonGate 'native fuzz tests' 'tests/test_native_fuzz.py' @()
      Invoke-PythonGate 'arm64 test runner tests' 'tests/test_run_arm64_tests.py' @()
    }
  } else {
    $results.Add([pscustomobject]@{ Gate = 'native stages'; Status = 'SKIP (-SkipNative)'; Seconds = 0 })
  }
} finally {
  Pop-Location
}

$results | Format-Table -AutoSize | Out-String | Write-Host
$failed = @($results | Where-Object { $_.Status -like 'FAIL*' })
if ($failed.Count -gt 0) {
  Write-Host "check-all: $($failed.Count) gate(s) failed" -ForegroundColor Red
  exit 1
}
Write-Host 'check-all: all gates passed' -ForegroundColor Green
exit 0
