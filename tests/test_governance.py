from pathlib import Path
import runpy
import tempfile
import unittest

changes = runpy.run_path(str(Path(__file__).resolve().parents[1] / "scripts/sync-governance.py"))["changes"]


class SyncTest(unittest.TestCase):
    def test_preserves_project_and_existing_owners(self):
        for name in ["CODEOWNERS", ".github/CODEOWNERS", "docs/CODEOWNERS"]:
            with tempfile.TemporaryDirectory() as directory:
                root = Path(directory)
                (root / name).parent.mkdir(exist_ok=True)
                (root / name).write_text("* @local")
                agents = root / "AGENTS.md"
                agents.write_bytes(b"local\r\n")
                result = changes(root)
                self.assertEqual(list(result), [agents])
                self.assertTrue(result[agents].startswith(b"local\r\n"))
                agents.write_bytes(result[agents])
                self.assertFalse(changes(root))

    def test_missing_and_malformed(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            self.assertEqual(len(changes(root)), 2)
            (root / "AGENTS.md").write_text("<!-- studio:governance:start -->")
            with self.assertRaises(ValueError):
                changes(root)
            (root / ".github").symlink_to(root)
            with self.assertRaises(ValueError):
                changes(root)
