import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from proton import open_knowledge


class OpenKnowledgeTests(unittest.TestCase):
    def test_catalog_contains_curated_sources_with_allowlisted_licenses(self):
        sources = open_knowledge._catalog()
        self.assertGreaterEqual(len(sources), 4)
        self.assertTrue(all(item["license"] in open_knowledge.ALLOWED_LICENSES for item in sources))

    def test_search_returns_source_and_excerpt(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            source = root / "cognee"
            source.mkdir()
            (source / "README.md").write_text(
                "# Agent memory\nPersistent agent memory and knowledge graph retrieval.",
                encoding="utf-8",
            )
            (source / "source.json").write_text(json.dumps({
                "name": "Cognee", "url": "https://github.com/topoteretes/cognee",
                "license": "Apache-2.0",
            }), encoding="utf-8")
            with patch.object(open_knowledge, "LIBRARY", root):
                results = open_knowledge.search("agent memory")
            self.assertEqual(results[0]["source"], "Cognee")
            self.assertIn("memory", results[0]["excerpt"])


if __name__ == "__main__":
    unittest.main()
