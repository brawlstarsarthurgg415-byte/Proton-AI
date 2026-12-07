import unittest

from proton.initiative import InitiativeScheduler


class FakeClock:
    def __init__(self):
        self.value = 100.0

    def __call__(self):
        return self.value

    def advance(self, seconds):
        self.value += seconds


class InitiativeSchedulerTests(unittest.TestCase):
    def test_speaks_after_idle_delay(self):
        clock = FakeClock()
        scheduler = InitiativeScheduler(first_delay=60, repeat_delay=300, clock=clock)
        self.assertIsNone(scheduler.poll())
        clock.advance(59)
        self.assertIsNone(scheduler.poll())
        clock.advance(1)
        self.assertIn("E aí", scheduler.poll())

    def test_waits_again_after_user_activity(self):
        clock = FakeClock()
        scheduler = InitiativeScheduler(first_delay=60, repeat_delay=300, clock=clock)
        clock.advance(60)
        self.assertIsNotNone(scheduler.poll())
        clock.advance(240)
        scheduler.activity()
        clock.advance(299)
        self.assertIsNone(scheduler.poll())
        clock.advance(1)
        self.assertIsNotNone(scheduler.poll())

    def test_can_be_paused(self):
        clock = FakeClock()
        scheduler = InitiativeScheduler(first_delay=60, repeat_delay=300, clock=clock)
        scheduler.enabled = False
        clock.advance(600)
        self.assertIsNone(scheduler.poll())


if __name__ == "__main__":
    unittest.main()
