"""Check complete XML output and recursive constant expansion."""

import unittest
import xml.etree.ElementTree as element_tree

from ucfg.xml_writer import translate


class XmlTests(unittest.TestCase):
    """Verify XML structure independently from the serializer."""

    def test_root_number(self):
        """Write a decimal number beneath the config root."""
        output = translate("0xFF")
        self.assertTrue(output.startswith("<?xml"))
        root = element_tree.fromstring(output)
        self.assertEqual(root.tag, "config")
        self.assertEqual(root.findtext("number"), "255")

    def test_nested_dictionary(self):
        """Retain keys and distinguish numbers from empty dictionaries."""
        root = element_tree.fromstring(translate("$[A: $[B: 0xA], C: $[]]"))
        path = "dictionary/entry[@name='A']/dictionary/entry/number"
        self.assertEqual(root.findtext(path), "10")
        empty = root.find("dictionary/entry[@name='C']/dictionary")
        self.assertIsNotNone(empty)
        self.assertEqual(len(empty), 0)

    def test_constant_dictionary_used_twice(self):
        """Expand each use instead of emitting declarations or references."""
        source = "set A = $[B: 0xF] $[X: !(A), Y: !(A)]"
        root = element_tree.fromstring(translate(source))
        self.assertEqual([item.text for item in root.iter("number")],
                         ["15", "15"])
        self.assertEqual([item.get("name") for item in root.iter("entry")],
                         ["X", "B", "Y", "B"])
