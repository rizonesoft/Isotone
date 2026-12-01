from __future__ import annotations

import importlib.util
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts" / "build-design-site.py"

spec = importlib.util.spec_from_file_location("build_design_site", SCRIPT)
assert spec is not None and spec.loader is not None
bds = importlib.util.module_from_spec(spec)
sys.modules["build_design_site"] = bds
spec.loader.exec_module(bds)


class BuildDesignSiteLinkResolutionTests(unittest.TestCase):
    def test_root_relative_link_resolves_under_docs_design(self) -> None:
        self.assertEqual(
            bds.resolve_repo_href("layout-maps/README.md"),
            "https://github.com/rizonesoft/Isotone/blob/main/docs/design/layout-maps/README.md",
        )

    def test_nested_component_readme_normalizes_parent_segments(self) -> None:
        self.assertEqual(
            bds.resolve_repo_href("../../layout-maps/README.md", "docs/design/components/Menu"),
            "https://github.com/rizonesoft/Isotone/blob/main/docs/design/layout-maps/README.md",
        )
        self.assertEqual(
            bds.resolve_repo_href("../../layout-maps/glossary.md#kept", "docs/design/components/Dialog"),
            "https://github.com/rizonesoft/Isotone/blob/main/docs/design/layout-maps/glossary.md#kept",
        )

    def test_parent_escape_to_repo_root_normalizes_cleanly(self) -> None:
        self.assertEqual(
            bds.resolve_repo_href("../../standards/ui.md", "docs/design"),
            "https://github.com/rizonesoft/Isotone/blob/main/standards/ui.md",
        )

    def test_external_and_fragment_links_unchanged(self) -> None:
        self.assertEqual(bds.resolve_repo_href("https://example.com/a"), "https://example.com/a")
        self.assertEqual(bds.resolve_repo_href("mailto:dev@example.com"), "mailto:dev@example.com")
        self.assertEqual(bds.resolve_repo_href("#section"), "#section")

    def test_markdown_passes_base_dir_through_paragraphs_and_lists(self) -> None:
        md = "See [spec](../../layout-maps/README.md).\n\n- Also [glossary](../../layout-maps/glossary.md)."
        rendered = bds.markdown(md, "c-Menu", None, shift=2, base_dir="docs/design/components/Menu")
        self.assertIn("https://github.com/rizonesoft/Isotone/blob/main/docs/design/layout-maps/README.md", rendered)
        self.assertIn("https://github.com/rizonesoft/Isotone/blob/main/docs/design/layout-maps/glossary.md", rendered)
        self.assertNotIn("..", rendered)


if __name__ == "__main__":
    unittest.main()
