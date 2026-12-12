"""Verify values, constant substitution and semantic diagnostics."""

import unittest

from ucfg.evaluator import evaluate
from ucfg.parser import ConfigError


class EvaluationTests(unittest.TestCase):
    """Exercise all value types independently and in combinations."""

    def test_hexadecimal_numbers(self):
        """Convert mixed-case hexadecimal literals without losing precision."""
        for source, expected in [("0x0", 0), ("0XfF", 255),
                                 ("0x10000000000000000", 2**64)]:
            with self.subTest(source=source):
                self.assertEqual(evaluate(source), expected)

    def test_nested_dictionaries(self):
        """Keep empty dictionaries, nested values and insertion order."""
        result = evaluate("$[B: 0x2, A: $[C: $[D: 0xF]], E: $[]]")
        self.assertEqual(result, {"B": 2, "A": {"C": {"D": 15}}, "E": {}})
        self.assertEqual(list(result), ["B", "A", "E"])

    def test_constant_aliases(self):
        """Resolve numeric constants through multiple declarations."""
        result = evaluate("set A = 0xFF set B = !(A) set C = !(B) !(C)")
        self.assertEqual(result, 255)

    def test_dictionary_constants(self):
        """Expand dictionary constants within another constant and root."""
        source = ("set N = 0xA set D = $[VALUE: !(N)] "
                  "set E = $[INNER: !(D)] $[FIRST: !(E), SECOND: !(D)]")
        self.assertEqual(evaluate(source), {
            "FIRST": {"INNER": {"VALUE": 10}}, "SECOND": {"VALUE": 10}
        })

    def test_comments_in_nested_values(self):
        """Ignore both comment types between tokens, including references."""
        source = ("set {name} N = 0xA % value\n"
                  "$[{block\n% still block} A: !( {ref} N),\n"
                  "% nested\nB: $[C: 0Xb] % ignored brace }\n]")
        self.assertEqual(evaluate(source), {"A": 10, "B": {"C": 11}})

    def test_undefined_and_forward_references(self):
        """Reject missing, self and forward references, including cycles."""
        cases = ["!(A)", "$[A: !(B)]", "set A = !(A) !(A)",
                 "set A = !(B) set B = 0x1 !(A)",
                 "set A = !(B) set B = !(A) !(A)"]
        for source in cases:
            with self.subTest(source=source):
                with self.assertRaisesRegex(ConfigError, "Undefined constant"):
                    evaluate(source)

    def test_duplicate_declarations_and_keys(self):
        """Reject overwriting constants and duplicate keys at any depth."""
        cases = ["set A = 0x1 set A = 0x2 !(A)",
                 "$[A: 0x1, A: 0x2]", "$[X: $[A: 0x1, A: 0x2]]"]
        for source in cases:
            with self.subTest(source=source):
                with self.assertRaisesRegex(ConfigError, "Duplicate"):
                    evaluate(source)

    def test_independent_dictionary_namespaces(self):
        """Allow the same name in different dictionaries and constants."""
        self.assertEqual(evaluate("set A = 0x1 $[A: $[A: !(A)]]"),
                         {"A": {"A": 1}})

    def test_constants_do_not_leak_between_calls(self):
        """Start each translation with an empty constant environment."""
        self.assertEqual(evaluate("set A = 0x1 !(A)"), 1)
        with self.assertRaises(ConfigError):
            evaluate("!(A)")

    def test_semantic_error_position(self):
        """Point to the undefined reference in a multiline input."""
        with self.assertRaisesRegex(ConfigError, "line 2, column 4"):
            evaluate("$[\nA: !(MISSING)\n]")
