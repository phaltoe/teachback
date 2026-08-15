import json
import unittest
from pathlib import Path

ROOT = Path(__file__).parents[1]


class ManifestsTest(unittest.TestCase):
    def test_manifests_parse_and_stay_in_lockstep(self):
        plugin = json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text())
        market = json.loads((ROOT / ".claude-plugin" / "marketplace.json").read_text())
        codex = json.loads((ROOT / ".codex-plugin" / "plugin.json").read_text())

        self.assertEqual(plugin["name"], "explaingate")
        self.assertEqual(market["plugins"][0]["name"], plugin["name"])
        self.assertEqual(
            codex["version"],
            plugin["version"],
            f'version drift: claude {plugin["version"]} vs codex {codex["version"]}',
        )


if __name__ == "__main__":
    unittest.main()
