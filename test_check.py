import subprocess
import sys
import unittest
from pathlib import Path

import check


ROOT = Path(__file__).resolve().parent


class SingleFileTests(unittest.TestCase):
    def test_valid_bom_crlf(self):
        data = (ROOT / "examples/harbor.srt").read_bytes().replace(b"\n", b"\r\n")
        self.assertEqual(check.check(b"\xef\xbb\xbf"+data,42), [])

    def test_overlap_and_width(self):
        data = (ROOT / "examples/harbor-overlap.srt").read_bytes()
        self.assertEqual(check.check(data,42), [(6,"OVERLAP"),(7,"WIDTH")])

    def test_bad_encoding(self):
        self.assertEqual(check.check(b"\xff",42), [(1,"ENCODING")])

    def test_empty(self):
        self.assertEqual(check.check(b"\n\r\n",42), [(1,"EMPTY")])

    def test_negative_reversed_and_missing(self):
        data = (b"4\n-00:00:01,000 --> 00:00:03,000\nA\n\n"
                b"2\n00:00:01,000 --> 00:00:01,000\nB\n\n3\nmissing\nC")
        self.assertEqual(check.check(data,42),[(1,"NUMBER"),(2,"NEGATIVE"),(6,"REVERSED"),(9,"TIMESTAMP")])

    def test_ci_exit_codes(self):
        for name,expected in (("harbor.srt",0),("harbor-overlap.srt",2),("missing.srt",1)):
            with self.subTest(name=name):
                result=subprocess.run([sys.executable,str(ROOT/"check.py"),str(ROOT/"examples"/name)],capture_output=True)
                self.assertEqual(result.returncode,expected,result.stderr)


if __name__ == "__main__":
    unittest.main()
