from __future__ import annotations

import importlib.util
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts" / "layout-map.py"
CHECK_ALL = ROOT / "scripts" / "check-all.ps1"
PLAN_YML = ROOT / ".github" / "workflows" / "plan.yml"
AGENTS_MD = ROOT / "AGENTS.md"
REAL_TODO13 = ROOT / "todo" / "01-core" / "TODO-13-isotone-layout-maps.md"

spec = importlib.util.spec_from_file_location("layout_map_mod", SCRIPT)
assert spec is not None and spec.loader is not None
layout_map = importlib.util.module_from_spec(spec)
sys.modules["layout_map_mod"] = layout_map
spec.loader.exec_module(layout_map)


class LayoutMapIntegrationTests(unittest.TestCase):
    def test_check_all_lists_and_orders_layout_map_gates_after_design_lint(self) -> None:
        text = CHECK_ALL.read_text(encoding="utf-8")
        header = text.split("#>", 1)[0]
        self.assertRegex(header, r"python scripts/layout-map\.py --self-test")
        self.assertRegex(header, r"python scripts/layout-map\.py(?![ \t]+--self-test)")
        idx_dl = text.index("Invoke-PythonGate 'design-lint baseline'")
        idx_st = text.index("Invoke-PythonGate 'layout-map self-test' 'layout-map.py' @('--self-test')")
        idx_lm = text.index("Invoke-PythonGate 'layout-map' 'layout-map.py' @()")
        self.assertLess(idx_dl, idx_st)
        self.assertLess(idx_st, idx_lm)

    def test_plan_yml_has_independent_executable_steps_for_both_invocations(self) -> None:
        text = PLAN_YML.read_text(encoding="utf-8")
        self.assertRegex(text, r"(?m)^\s*run:\s*python3 scripts/layout-map\.py --self-test\s*$")
        self.assertRegex(text, r"(?m)^\s*run:\s*python3 scripts/layout-map\.py\s*$")

    def test_agents_md_documents_layout_map_in_scripts_table_and_validation_block(self) -> None:
        text = AGENTS_MD.read_text(encoding="utf-8")
        self.assertIn("`layout-map.py`", text)
        self.assertRegex(text, r"(?m)^python scripts/layout-map\.py --self-test(?:\s+#.*)?$")
        self.assertRegex(text, r"(?m)^python scripts/layout-map\.py(?:\s+#.*)?$")

    def test_real_todo13_implementation_order_table_parses_stamped_maps(self) -> None:
        # Works both before and after §3/§4/§5 are stamped in the live TODO-13 file.
        real_text = REAL_TODO13.read_text(encoding="utf-8")
        with tempfile.TemporaryDirectory() as tmp_str:
            tmp = Path(tmp_str)
            todo_dir = tmp / "todo"
            (todo_dir / "01-core").mkdir(parents=True)
            t13 = todo_dir / "01-core" / "TODO-13-isotone-layout-maps.md"

            # Normalize §3, §4, §5 to [ ] so test stays green after maps ship
            all_open = re.sub(
                r"(\|\s*\d+\s*\|\s*§[345]\s*\|[^|]+\|[^|]+\|\s*)\[[xX ]\](\s*\|)",
                r"\1[ ]\2",
                real_text,
            )
            t13.write_text(all_open, encoding="utf-8")
            self.assertEqual(layout_map.required_maps_from_todo13(todo_dir), set())

            stamped_stilus = re.sub(
                r"(\|\s*\d+\s*\|\s*§3\s*\|[^|]+\|[^|]+\|\s*)\[ \](\s*\|)",
                r"\1[x]\2",
                all_open,
                count=1,
            )
            self.assertNotEqual(stamped_stilus, all_open)
            t13.write_text(stamped_stilus, encoding="utf-8")
            self.assertEqual(layout_map.required_maps_from_todo13(todo_dir), {"stilus.md"})

            stamped_two = re.sub(
                r"(\|\s*\d+\s*\|\s*§4\s*\|[^|]+\|[^|]+\|\s*)\[ \](\s*\|)",
                r"\1[x]\2",
                stamped_stilus,
                count=1,
            )
            t13.write_text(stamped_two, encoding="utf-8")
            self.assertEqual(layout_map.required_maps_from_todo13(todo_dir), {"stilus.md", "gesso.md"})

    def test_enclosing_check_all_wrapper_propagates_layout_map_failure(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_str:
            tmp = Path(tmp_str)
            maps_dir = tmp / "maps"
            maps_dir.mkdir()
            (maps_dir / "broken.md").write_text("# Broken Map\n", encoding="utf-8")

            # Direct CLI exit 1
            proc = subprocess.run(
                [sys.executable, str(SCRIPT), "--maps-dir", str(maps_dir), "--repo-root", str(tmp)],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 1)
            self.assertIn("missing-part", proc.stdout)

            # Execute the ACTUAL production Invoke-Gate, Invoke-PythonGate, and final exit block
            # sliced directly from scripts/check-all.ps1 (no hand-copied mock!).
            pwsh = shutil.which("pwsh")
            if pwsh is not None:
                ps_text = CHECK_ALL.read_text(encoding="utf-8")
                m_funcs = re.search(
                    r"(\$results\s*=.*?function Invoke-PythonGate\([^)]*\)\s*\{.*?\n\})",
                    ps_text,
                    flags=re.DOTALL,
                )
                m_exit = re.search(
                    r"(\$results \| Format-Table -AutoSize.*exit 0)",
                    ps_text,
                    flags=re.DOTALL,
                )
                self.assertIsNotNone(m_funcs, "could not locate production Invoke-Gate / Invoke-PythonGate in check-all.ps1")
                self.assertIsNotNone(m_exit, "could not locate production final exit block in check-all.ps1")
                assert m_funcs is not None and m_exit is not None

                harness = tmp / "run_prod_wrapper.ps1"
                harness.write_text(
                    "\n".join([
                        "$ErrorActionPreference = 'Stop'",
                        f". '{(ROOT / 'scripts' / '_common.ps1').as_posix()}'",
                        m_funcs.group(1),
                        f"$script:Python = '{sys.executable.replace(chr(92), '/')}'",
                        f"Invoke-PythonGate 'layout-map' 'layout-map.py' @('--maps-dir', '{maps_dir.as_posix()}', '--repo-root', '{tmp.as_posix()}')",
                        m_exit.group(1),
                    ]),
                    encoding="utf-8",
                )
                wproc = subprocess.run(
                    [pwsh, "-NoProfile", "-File", str(harness)],
                    capture_output=True,
                    text=True,
                    check=False,
                    creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
                )
                self.assertEqual(wproc.returncode, 1, f"production check-all.ps1 wrapper did not propagate failure: {wproc.stdout} {wproc.stderr}")
                self.assertIn("FAIL (exit 1)", wproc.stdout)
                self.assertIn("check-all: 1 gate(s) failed", wproc.stdout)


if __name__ == "__main__":
    unittest.main()
