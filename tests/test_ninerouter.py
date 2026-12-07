import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from io import BytesIO

from proton import online_setup
from proton.providers.ninerouter import NineRouterConfig, NineRouterWorker


class NineRouterSetupTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.config_dir = Path(self.temp.name)
        self.path_patch = patch.object(online_setup, "CONFIG_PATH", self.config_dir / "providers.json")
        self.path_patch.start()

    def tearDown(self):
        self.path_patch.stop()
        self.temp.cleanup()

    def test_save_config_uses_private_permissions_and_loads(self):
        online_setup.save_provider_config("http://127.0.0.1:20128/v1", "auto", "secret-test")
        config = online_setup.load_provider_config()
        self.assertTrue(config["enabled"])
        self.assertEqual(config["model"], "auto")
        self.assertEqual(config["api_key"], "secret-test")
        self.assertEqual(online_setup.CONFIG_PATH.stat().st_mode & 0o777, 0o600)

    def test_local_preference_prevents_first_run_prompt_again(self):
        online_setup.save_local_preference()
        self.assertFalse(online_setup.load_provider_config()["enabled"])

    def test_rejects_invalid_url_and_empty_key(self):
        with self.assertRaises(ValueError):
            online_setup.save_provider_config("ftp://bad", "auto", "key")
        with self.assertRaises(ValueError):
            online_setup.save_provider_config("http://localhost/v1", "auto", " ")

    def test_worker_parses_openai_compatible_response(self):
        response = BytesIO(json.dumps({
            "choices": [{"message": {"content": "Resposta do agente"}}]
        }).encode())
        with patch("urllib.request.urlopen", return_value=response) as mocked:
            worker = NineRouterWorker(NineRouterConfig(api_key="test-key"))
            result = worker("analyst-1", "Revise", {"x": 1})
        self.assertEqual(result, "Resposta do agente")
        request = mocked.call_args.args[0]
        self.assertEqual(request.full_url, "http://127.0.0.1:20128/v1/chat/completions")
        self.assertEqual(request.get_header("Authorization"), "Bearer test-key")

    def test_worker_requires_api_key(self):
        with self.assertRaises(ValueError):
            NineRouterWorker(NineRouterConfig(api_key=""))


if __name__ == "__main__":
    unittest.main()
