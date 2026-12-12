"""Check three domain examples against independently specified results."""

from pathlib import Path
import unittest
import xml.etree.ElementTree as element_tree

from ucfg.xml_writer import translate


examples_dir = Path(__file__).resolve().parents[1] / "examples"


def read_xml_value(node):
    """Decode the output XML in tests to compare its full semantic value."""
    if node.tag == "number":
        return int(node.text)
    return {entry.get("name"): read_xml_value(entry[0]) for entry in node}


def translate_example(name):
    """Translate a checked-in example and decode its resulting XML."""
    source = (examples_dir / name).read_text(encoding="utf-8")
    root = element_tree.fromstring(translate(source))
    return read_xml_value(root[0])


class ExampleTests(unittest.TestCase):
    """Verify configurations from networking, automation and games."""

    def test_server(self):
        """Check web server ports, limits and cache settings."""
        self.assertEqual(translate_example("server.conf"), {
            "HTTP": {"PORT": 8080, "WORKERS": 4,
                     "LIMITS": {"CONNECTIONS": 256, "TIMEOUT": 30}},
            "CACHE": {"SIZE": 1024, "TTL": 60},
        })

    def test_greenhouse(self):
        """Check sensor thresholds, irrigation and empty reserve settings."""
        self.assertEqual(translate_example("greenhouse.conf"), {
            "TEMPERATURE": {"MIN": 18, "MAX": 28},
            "HUMIDITY": {"MIN": 40, "MAX": 80},
            "IRRIGATION": {"PERIOD": 60, "DURATION": 10}, "RESERVE": {},
        })

    def test_game(self):
        """Check chained aliases and nested player, enemy and level data."""
        self.assertEqual(translate_example("game.conf"), {
            "PLAYER": {"HEALTH": 100, "LIVES": 3,
                       "SPAWN": {"X": 10, "Y": 20}},
            "ENEMY": {"HEALTH": 50, "DAMAGE": 15},
            "LEVEL": {"TIME": 300, "REWARD": 255},
        })
