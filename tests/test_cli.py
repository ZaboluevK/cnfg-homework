"""Run the actual CLI with redirected byte streams."""

import subprocess
import sys
import unittest
import xml.etree.ElementTree as element_tree


def run_cli(source, *arguments):
    """Capture stdout, stderr and exit code from a separate process."""
    return subprocess.run([sys.executable, "-m", "ucfg", *arguments],
                          input=source, capture_output=True)


class CliTests(unittest.TestCase):
    """Verify the standard streams contract and readable failures."""

    def test_standard_streams(self):
        """Emit only XML on success, without diagnostic noise."""
        result = run_cli(b"set A = 0xA $[VALUE: !(A)]")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, b"")
        root = element_tree.fromstring(result.stdout)
        self.assertEqual(root.findtext("dictionary/entry/number"), "10")

    def test_errors_leave_stdout_empty(self):
        """Report syntax, semantic and encoding failures through stderr."""
        for source in (b"", b"$[A 0x1]", b"!(A)", b"\xff"):
            with self.subTest(source=source):
                result = run_cli(source)
                self.assertEqual(result.returncode, 1)
                self.assertEqual(result.stdout, b"")
                self.assertIn(b"Error:", result.stderr)
                self.assertNotIn(b"Traceback", result.stderr)

    def test_unicode_comment_and_bom(self):
        """Accept UTF-8 comments and the optional UTF-8 byte order mark."""
        source = "% Комментарий\n0xB".encode("utf-8-sig")
        result = run_cli(source)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(b"<number>11</number>", result.stdout)

    def test_help_and_bad_arguments(self):
        """Offer help and reject unsupported file arguments."""
        self.assertEqual(run_cli(b"", "--help").returncode, 0)
        self.assertEqual(run_cli(b"", "input.conf").returncode, 2)
