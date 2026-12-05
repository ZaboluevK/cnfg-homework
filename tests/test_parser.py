"""Check every syntax construct and reject unsupported language forms."""

import unittest

from ucfg.parser import ConfigError, parse


class ParserTests(unittest.TestCase):
    """Cover hexadecimal literals, dictionaries, comments and constants."""

    def test_valid_constructs(self):
        """Accept independent constructs and their nested combinations."""
        cases = [
            "0x0", "0XfF", "$[]", "$[A: 0x1]", "$[A: 0x1,]",
            "$[A: $[B: 0xAB], C: $[]]",
            "% comment\n0x1 % final comment",
            "{first\nsecond} $[A: {note} 0x1]",
            "set A = 0xF !(A)",
            "set A = $[B: 0x1] set C = !(A) $[D: !(C)]",
        ]
        for source in cases:
            with self.subTest(source=source):
                self.assertEqual(parse(source).data, "start")

    def test_invalid_constructs(self):
        """Reject wrong tokens, delimiters and incomplete programs."""
        cases = [
            "", "% only a comment", "{}", "{unclosed", "0x", "0xG",
            "12", "-0x1", "0x1.2", '"text"', "true", "[0x1]",
            "$[a: 0x1]", "$[A1: 0x1]", "$[A_B: 0x1]",
            "$[A 0x1]", "$[A: 0x1 B: 0x2]", "$[A: 0x1",
            "$[,A: 0x1]", "$[A: 0x1,,]", "0x1 0x2",
            "set A 0x1 !(A)", "set A = 0x1", "!(a)",
            "!(A", "set a = 0x1 0x2", "0x1 set A = 0x2",
        ]
        for source in cases:
            with self.subTest(source=source):
                with self.assertRaises(ConfigError):
                    parse(source)

    def test_error_position(self):
        """Include a line, column and caret in syntax diagnostics."""
        with self.assertRaisesRegex(ConfigError, "line 2, column") as result:
            parse("$[\n  a: 0x1\n]")
        self.assertIn("^", str(result.exception))
