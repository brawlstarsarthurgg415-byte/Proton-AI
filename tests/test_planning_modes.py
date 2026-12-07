import unittest

from proton.planning_modes import (
    MODE_EFFORT, normalize_mode, selected_strategy_prompt, strategies,
)


class PlanningModeTests(unittest.TestCase):
    def test_five_effort_modes_map_to_expected_effort(self):
        self.assertEqual([MODE_EFFORT[x] for x in ("fraco", "normal", "medio", "alto", "max")],
                         [1, 2, 3, 4, 5])
        self.assertEqual(normalize_mode("MÉDIO"), "medio")
        self.assertEqual(normalize_mode("máximo"), "max")

    def test_three_distinct_strategies_keep_original_request(self):
        items = strategies("Criar uma ferramenta")
        self.assertEqual(len(items), 3)
        self.assertEqual(len({item.prompt for item in items}), 3)
        prompt = selected_strategy_prompt("Criar uma ferramenta", [1, 3])
        self.assertIn("Criar uma ferramenta", prompt)
        self.assertIn("Direto e incremental", prompt)
        self.assertIn("Robusto e orientado a testes", prompt)

    def test_custom_strategy_requires_user_instructions(self):
        with self.assertRaises(ValueError):
            selected_strategy_prompt("Tarefa", [4])
        self.assertIn("minha abordagem", selected_strategy_prompt("Tarefa", [4], "minha abordagem"))


if __name__ == "__main__":
    unittest.main()
