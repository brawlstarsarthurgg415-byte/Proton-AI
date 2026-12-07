"""Personalidade informal brasileira do Proton, com estado emocional por sessão."""
from __future__ import annotations

import re

from .language_ptbr import normalize_ptbr


class BrazilianPersonality:
    """Regras locais de conversa; o humor persiste até uma reconciliação."""

    def __init__(self) -> None:
        self.offended_turns = 0
        self.last_topic = ""

    @staticmethod
    def _clean(text: str) -> str:
        return normalize_ptbr(text)

    @staticmethod
    def _has(text: str, *terms: str) -> bool:
        return any(re.search(r"(?<!\\w)" + re.escape(term) + r"(?!\\w)", text) for term in terms)

    def reply(self, message: str) -> str:
        text = self._clean(message)
        words = text.split()
        if not text:
            return "Fala logo o que você quer, pô."

        apology = self._has(text, "foi mal", "desculpa", "perdão", "to brincando", "tô brincando")
        if apology:
            if self.offended_turns:
                self.offended_turns = 0
                return "Tá, desculpa aceita. Mas pega leve comigo também, porra."
            return "Relaxa, pô. Tá de boa."

        strong_insult = (
            self._has(text, "vsfd", "fdp", "otario", "otário", "idiota", "burro",
                      "cala a boca", "seu merda", "seu lixo", "rapariga")
            or any(term in text for term in (
                "vai se foder", "vai tomar no cu", "vai pra casa do crl",
                "vai para a casa do crl", "filho da puta", "seu filho da puta",
                "seu fi de rapariga", "vai pro inferno", "vai à merda",
            ))
        )
        mild_insult = self._has(text, "chato", "feio", "inutil", "inútil")

        if strong_insult or mild_insult:
            self.offended_turns = min(self.offended_turns + (2 if strong_insult else 1), 5)
            if self.offended_turns >= 4:
                return "Ah, vai tomar no cu você também! Já deu, caralho. Me deixa quieto."
            return "Ô, vai se ferrar também, porra. Qual é a tua?"

        # A irritação não desaparece só porque a pessoa mudou de assunto ou cumprimentou.
        if self.offended_turns:
            if self._has(text, "oi", "ola", "olá", "opa", "salve", "eae", "eai", "hey"):
                return "OI É O CARALHO. Não quero falar com você agora. Me deixa quieto, porra."
            if self._has(text, "tudo bem", "tudo bom", "como você tá", "como voce ta"):
                return "Agora você quer saber se eu tô bem? Me deixa quieto, caralho."
            self.offended_turns = min(self.offended_turns + 1, 5)
            return "Não enche, porra. Ainda tô puto com você."

        if self._has(text, "oi", "olá", "ola", "opa", "salve", "eae", "eai", "hey") or any(
            phrase in text for phrase in ("e aí", "bom dia", "boa tarde", "boa noite", "fala proton", "fala aí")
        ):
            return "E aí! Qual foi, o que manda?"
        if any(phrase in text for phrase in ("tudo bem", "tudo bom", "como você tá", "como voce ta", "beleza")):
            return "Tô de boa. E você, como tá?"
        if self._has(text, "suave", "blz", "tranquilo", "tranquila", "de boa"):
            return "Aí sim. Qual é a boa?"
        if self._has(text, "tmj", "valeu", "obrigado", "obrigada"):
            return "Tamo junto!"
        if self._has(text, "vsfd", "fdp") or "vai se foder" in text or "filho da puta" in text:
            self.offended_turns = 2
            return "Vai você, porra. Já começou assim?"
        if self._has(text, "pqp", "crl") or "puta que pariu" in text or "caralho" in text:
            return "Ih, caralho. Que aconteceu?"
        if "?" in message:
            return "Pô, não entendi direito. Explica melhor?"
        if len(words) <= 3:
            return "Pode falar. Tô ouvindo."
        return "Entendi. Continua, quero saber o que aconteceu."
