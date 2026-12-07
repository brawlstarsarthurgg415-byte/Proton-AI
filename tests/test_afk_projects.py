import unittest

from proton.afk_projects import AfkProjectError, _parse_payload, _validate_files


class AfkProjectTests(unittest.TestCase):
    def test_parse_json_response(self):
        payload = _parse_payload('{"title":"Demo","files":[{"name":"index.html","content":"ok"}]}')
        self.assertEqual(payload["title"], "Demo")

    def test_rejects_parent_paths(self):
        with self.assertRaises(AfkProjectError):
            _validate_files([{"name":"../outside.html","content":"x"}])

    def test_rejects_javascript_network_access(self):
        with self.assertRaises(AfkProjectError):
            _validate_files([
                {"name":"index.html","content":"<html></html>"},
                {"name":"script.js","content":"fetch('https://example.org')"},
            ])

    def test_rejects_inline_html_script(self):
        with self.assertRaises(AfkProjectError):
            _validate_files([{"name":"index.html","content":"<script>alert(1)</script>"}])

    def test_allows_only_local_script_file_reference(self):
        files = _validate_files([
            {"name":"index.html","content":'<script src="script.js"></script>'},
            {"name":"script.js","content":"document.body.textContent = 'ok';"},
        ])
        self.assertEqual(len(files), 2)

    def test_requires_index_html(self):
        with self.assertRaises(AfkProjectError):
            _validate_files([{"name":"README.md","content":"demo"}])


if __name__ == "__main__":
    unittest.main()
