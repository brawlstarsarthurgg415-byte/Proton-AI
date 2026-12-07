import unittest

from proton.personality import BrazilianPersonality


class BrazilianPersonalityTests(unittest.TestCase):
    def test_greeting_uses_informal_brazilian_portuguese(self):
        bot = BrazilianPersonality()
        self.assertIn("Qual foi", bot.reply("E aí, Proton?"))

    def test_repeated_insults_make_proton_angry(self):
        bot = BrazilianPersonality()
        first = bot.reply("vsfd")
        second = bot.reply("vai pra casa do crl")
        self.assertTrue(any(word in first.casefold() for word in ("porra", "ferrar", "foder")))
        self.assertTrue(any(word in second.casefold() for word in ("caralho", "porra", "puto")))

    def test_greeting_does_not_reset_anger(self):
        bot = BrazilianPersonality()
        bot.reply("vai tomar no cu")
        answer = bot.reply("oi")
        self.assertTrue(any(term in answer.casefold() for term in ("não quero", "me deixa", "caralho")))
        self.assertGreater(bot.offended_turns, 0)

    def test_apology_resets_anger(self):
        bot = BrazilianPersonality()
        bot.reply("cala a boca")
        answer = bot.reply("foi mal, desculpa")
        self.assertEqual(bot.offended_turns, 0)
        self.assertIn("aceita", answer.casefold())

    def test_neutral_chat_is_not_hostile(self):
        bot = BrazilianPersonality()
        answer = bot.reply("oi")
        self.assertIn("Qual foi", answer)
        self.assertEqual(bot.offended_turns, 0)

    def test_empty_message_gets_reply(self):
        self.assertTrue(BrazilianPersonality().reply("   "))


if __name__ == "__main__":
    unittest.main()
