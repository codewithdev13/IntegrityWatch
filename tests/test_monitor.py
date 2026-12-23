import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import monitor


class MonitorTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        base = Path(self.tmp.name).resolve()
        self.folder = base / "files"
        self.folder.mkdir()
        monitor.DATA = base / "data"
        monitor.BASELINE = monitor.DATA / "baseline.json"
        monitor.STATE = monitor.DATA / "last_scan.json"
        monitor.LOG = monitor.DATA / "activity.log"
        monitor.KEY_FILE = base / "key"
        (self.folder / "a.txt").write_text("one")
        (self.folder / "b.txt").write_text("two")
        monitor.create_baseline(self.folder)

    def tearDown(self):
        self.tmp.cleanup()

    def test_detects_all_change_types(self):
        (self.folder / "a.txt").write_text("changed")
        (self.folder / "b.txt").unlink()
        (self.folder / "c.txt").write_text("new")
        self.assertEqual(monitor.scan()["changes"],
                         [("MODIFIED", "a.txt"), ("DELETED", "b.txt"), ("CREATED", "c.txt")])

    def test_same_change_is_logged_once(self):
        (self.folder / "a.txt").write_text("changed")
        monitor.scan()
        monitor.scan()
        self.assertEqual([r["event"] for r in monitor.read_log()].count("MODIFIED"), 1)

    def test_tampered_baseline_is_rejected(self):
        text = monitor.BASELINE.read_text().replace("a.txt", "z.txt")
        monitor.BASELINE.write_text(text)
        with self.assertRaises(ValueError):
            monitor.scan()


if __name__ == "__main__":
    unittest.main()
