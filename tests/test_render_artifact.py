import importlib.util
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).parents[1] / "skills" / "explaingate" / "scripts" / "render_artifact.py"
SPEC = importlib.util.spec_from_file_location("render_artifact", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class RenderArtifactTest(unittest.TestCase):
    def test_renders_self_contained_escaped_document(self):
        document = MODULE.render(
            {
                "title": "Cache <script>alert(1)</script>",
                "subtitle": "A durable explanation",
                "mode": "batch",
                "date": "2026-08-15",
                "source": "main..HEAD",
                "mastery": {"state": "passed", "label": "Ready"},
                "summary": ["Entries are versioned."],
                "metrics": [{"value": 0, "label": "open gaps"}],
                "mechanism": [{"label": "Compare", "detail": "Check versions."}],
                "insights": [{"tag": "Boundary", "title": "Reads", "body": "Batch is unchanged."}],
                "decisions": [{"choice": "Evict", "why": "Immediate", "scope": "Versioned cache"}],
                "questions": [{"question": "What differs?", "answer": "The schema version."}],
                "next_steps": ["Review when due."],
            }
        )

        self.assertIn("<!doctype html>", document)
        self.assertIn("data:image/png;base64,", document)
        self.assertIn("Cache &lt;script&gt;alert(1)&lt;/script&gt;", document)
        self.assertIn("<strong>0</strong><span>open gaps</span>", document)
        self.assertNotIn("<script>alert(1)</script>", document)
        self.assertNotIn("@@", document)
        self.assertNotIn("https://cdn", document)

    def test_rejects_missing_required_fields(self):
        with self.assertRaisesRegex(ValueError, "title and mode are required"):
            MODULE.render({"title": "Untitled"})

    def test_cli_creates_nested_output(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            input_path = root / "artifact.json"
            output_path = root / "nested" / "artifact.html"
            input_path.write_text('{"title":"Flow","mode":"system"}', encoding="utf-8")

            previous_argv = MODULE.sys.argv
            MODULE.sys.argv = [str(SCRIPT), "--input", str(input_path), "--output", str(output_path)]
            try:
                MODULE.main()
            finally:
                MODULE.sys.argv = previous_argv

            self.assertTrue(output_path.is_file())
            self.assertIn("Flow · ExplainGate", output_path.read_text(encoding="utf-8"))

    def test_omits_sections_absent_from_the_data(self):
        document = MODULE.render({"title": "Minimal", "mode": "batch", "summary": ["One line."]})

        self.assertIn("One line.", document)
        for heading in ("How it works", "Ideas worth keeping", "Decisions and boundaries",
                        "Questions to defend", "What happens next"):
            self.assertNotIn(heading, document)

    def test_renders_diagram_from_data(self):
        document = MODULE.render(
            {
                "title": "Flow",
                "mode": "system",
                "diagram": {
                    "caption": "A calls B",
                    "lanes": [
                        {"title": "lane", "nodes": [
                            {"id": "a", "label": "A <tag>", "accent": True},
                            {"id": "b", "label": "B", "detail": "does work"},
                        ]}
                    ],
                    "edges": [{"from": "a", "to": "b", "label": "calls & waits"}],
                },
            }
        )

        self.assertIn("The shape of it", document)
        self.assertIn("A &lt;tag&gt;", document)
        self.assertIn("calls &amp; waits", document)
        self.assertIn('marker-end="url(#eg-arr)"', document)
        self.assertNotIn("<tag>", document)

    def test_diagram_edge_to_unknown_node_is_rejected(self):
        with self.assertRaises(ValueError):
            MODULE.render(
                {
                    "title": "Flow",
                    "mode": "system",
                    "diagram": {
                        "lanes": [{"nodes": [{"id": "a", "label": "A"}]}],
                        "edges": [{"from": "a", "to": "ghost"}],
                    },
                }
            )


if __name__ == "__main__":
    unittest.main()
