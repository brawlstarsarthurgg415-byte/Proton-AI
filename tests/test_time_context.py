import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

from proton.time_context import TimeAwareSession, current_time_context

class TimeContextTests(unittest.TestCase):
    def test_clock_reports_local_date_time_and_offset(self):
        moment = datetime(2026, 12, 7, 14, 5, 9, tzinfo=timezone(timedelta(hours=-3)))
        context = current_time_context(moment)
        self.assertEqual(context["date"], "7 de dezembro de 2026")
        self.assertEqual(context["time"], "14:05:09")
        self.assertEqual(context["utc_offset"], "-0300")

    def test_return_after_one_hour_remembers_what_user_said(self):
        with tempfile.TemporaryDirectory() as folder:
            session = TimeAwareSession(Path(folder) / "time.json")
            start = datetime(2026, 12, 7, 12, 0, tzinfo=timezone.utc)
            first = session.observe("vou ali tomar água", now=start)
            self.assertEqual(first["pending_activity"], "vou ali tomar água")
            returned = session.observe("voltei", now=start + timedelta(hours=1))
            self.assertIn("1 hora", returned["return_notice"])
            self.assertIn("vou ali tomar água", returned["return_notice"])
            self.assertEqual(returned["pending_activity"], "vou ali tomar água")

    def test_short_pause_does_not_trigger_return_comment(self):
        with tempfile.TemporaryDirectory() as folder:
            session = TimeAwareSession(Path(folder) / "time.json")
            start = datetime(2026, 12, 7, 12, 0, tzinfo=timezone.utc)
            session.observe("já volto", now=start)
            returned = session.observe("voltei", now=start + timedelta(minutes=3))
            self.assertEqual(returned["return_notice"], "")

if __name__ == "__main__":
    unittest.main()
