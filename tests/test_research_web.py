import unittest

from proton.research_web import needs_online_research


class ResearchTriggerTests(unittest.TestCase):
    def test_explicit_research_request_triggers_web(self):
        self.assertTrue(needs_online_research("Pesquise sobre fotossíntese"))

    def test_uncertainty_triggers_web(self):
        self.assertTrue(needs_online_research("Me explica isso", "Não tenho certeza."))

    def test_normal_chat_does_not_trigger_web(self):
        self.assertFalse(needs_online_research("oi, tudo bem?", "Tudo bem por aqui."))


if __name__ == "__main__":
    unittest.main()
