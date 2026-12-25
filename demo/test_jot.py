import json
import os
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))


class JotTest(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.file = os.path.join(self.dir, "n.json")

    def jot(self, *args):
        env = {"JOT_FILE": self.file, "PATH": os.environ["PATH"]}
        return subprocess.run([sys.executable, os.path.join(HERE, "jot.py"), *args], env=env, capture_output=True, text=True)

    def test_add_and_list(self):
        self.jot("add", "one")
        self.jot("add", "two")
        self.assertEqual(self.jot("list").stdout, "2 two\n1 one\n")

    def test_delete(self):
        self.jot("add", "one")
        self.assertEqual(self.jot("delete", "1").returncode, 0)
        self.assertEqual(self.jot("list").stdout, "")

    def test_export_writes_all_notes(self):
        self.jot("add", "one")
        self.jot("add", "two")
        out = os.path.join(self.dir, "out.json")
        self.jot("export", out)
        with open(out) as f:
            exported = json.load(f)
        for note in exported[2:]:
            self.assertIn(note["text"], ("one", "two"))

    def test_failed_delete_keeps_notes(self):
        self.jot("add", "one")
        self.assertEqual(self.jot("delete", "9").returncode, 1)
        self.assertEqual(self.jot("list").stdout, "1 one\n")


if __name__ == "__main__":
    unittest.main()
