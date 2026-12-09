import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


RENDERER = Path(__file__).resolve().parents[1] / "scripts" / "render-readme.py"
README = """<!-- studio-header:start -->
<!-- studio-header:end -->

## Usage

Project text.

<!-- studio-support:start -->
<!-- studio-support:end -->
"""
BADGES = [
    {"label": "CI", "url": "https://example.com/ci", "image": "https://img.shields.io/badge/ci-passing-green"},
    {"label": "License", "url": "https://example.com/license", "image": "https://img.shields.io/badge/license-MIT-blue"},
]


class RenderReadmeTest(unittest.TestCase):
    def render(self, project, *args):
        return subprocess.run([sys.executable, str(RENDERER), str(project), *args], capture_output=True, text=True)

    def make_project(self, badges):
        project = Path(tempfile.mkdtemp())
        self.addCleanup(shutil.rmtree, project)
        (project / ".github").mkdir()
        config = {"title": "Demo", "description": "Demo project", "navigation": {"Docs": "https://example.com/docs"}, "badges": badges}
        (project / ".github" / "studio-readme.json").write_text(json.dumps(config))
        (project / "README.md").write_text(README)
        self.assertEqual(self.render(project).returncode, 0)
        return project

    def test_output_has_no_consecutive_blank_lines(self):
        for badges in ([], BADGES):
            with self.subTest(badges=len(badges)):
                text = (self.make_project(badges) / "README.md").read_text()
                self.assertNotIn("\n\n\n", text)
                self.assertEqual(self.render(self.make_project(badges), "--check").returncode, 0)

    @unittest.skipUnless(shutil.which("npx"), "npx is not available")
    def test_check_passes_after_prettier(self):
        for badges in ([], BADGES):
            with self.subTest(badges=len(badges)):
                project = self.make_project(badges)
                subprocess.run(["npx", "--yes", "prettier@3", "--write", "README.md"], cwd=project, check=True, capture_output=True)
                result = self.render(project, "--check")
                self.assertEqual(result.returncode, 0, result.stderr)


if __name__ == "__main__":
    unittest.main()
