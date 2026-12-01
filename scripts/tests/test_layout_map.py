from __future__ import annotations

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


class LayoutMapIntegrationTests(unittest.TestCase):
    def test_check_all_lists_and_orders_layout_map_gates_after_design_lint(self) -> None:
        text = CHECK_ALL.read_text(encoding="utf-8")
        # Header comment lists both invocations
        header = text.split("#>", 1)[0]
        self.assertIn("python scripts/layout-map.py --self-test", header)
        self.assertIn("python scripts/layout-map.py", header)
        # Executable invocations appear after design-lint baseline
        idx_dl = text.index("Invoke-PythonGate 'design-lint baseline'")
        idx_st = text.index("Invoke-PythonGate 'layout-map self-test' 'layout-map.py' @('--self-test')")
        idx_lm = text.index("Invoke-PythonGate 'layout-map' 'layout-map.py' @()")
        self.assertLess(idx_dl, idx_st)
        self.assertLess(idx_st, idx_lm)

    def test_plan_yml_has_executable_steps_for_both_invocations(self) -> None:
        text = PLAN_YML.read_text(encoding="utf-8")
        self.assertIn("run: python3 scripts/layout-map.py --self-test", text)
        self.assertIn("run: python3 scripts/layout-map.py", text)

    def test_agents_md_documents_layout_map_in_scripts_table_and_validation_block(self) -> None:
        text = AGENTS_MD.read_text(encoding="utf-8")
        self.assertIn("`layout-map.py`", text)
        self.assertIn("python scripts/layout-map.py --self-test", text)
        self.assertIn("python scripts/layout-map.py", text)

    def test_failing_checker_propagates_nonzero_exit_code(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_str:
            tmp = Path(tmp_str)
            maps_dir = tmp / "maps"
            maps_dir.mkdir()
            (maps_dir / "broken.md").write_text("# Broken Map\n", encoding="utf-8")
            proc = subprocess.run(
                [sys.executable, str(SCRIPT), "--maps-dir", str(maps_dir), "--repo-root", str(tmp)],
                capture_output=True,
                text=True,
                check=False,
            )
            self.assertEqual(proc.returncode, 1, f"expected exit 1 on broken map, got {proc.returncode}: {proc.stdout}")
            self.assertIn("missing-part", proc.stdout)


if __name__ == "__main__":
    unittest.main()
