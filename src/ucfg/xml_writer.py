"""Serialize evaluated configuration values into a typed XML document."""

import xml.etree.ElementTree as element_tree

from .evaluator import evaluate


def append_value(parent, value):
    """Append a number or recursively append a dictionary to an element."""
    if isinstance(value, dict):
        dictionary = element_tree.SubElement(parent, "dictionary")
        for name, item in value.items():
            entry = element_tree.SubElement(dictionary, "entry", name=name)
            append_value(entry, item)
    else:
        number = element_tree.SubElement(parent, "number")
        number.text = str(value)


def translate(source):
    """Parse and evaluate source, then return a complete UTF-8 XML document."""
    value = evaluate(source)
    root = element_tree.Element("config")
    append_value(root, value)
    element_tree.indent(root, space="  ")
    document = element_tree.tostring(root, encoding="utf-8",
                                     xml_declaration=True)
    return document.decode("utf-8") + "\n"
