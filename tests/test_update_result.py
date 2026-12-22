import importlib
import os
import tempfile
import unittest
from datetime import datetime, timedelta, timezone

import mundial_2026


class UpdateResultDuplicateTests(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.mdl = importlib.reload(mundial_2026)
        self.mdl.STATE_FILE = os.path.join(self.tmpdir.name, "wc2026_state.json")
        self.mdl.RATINGS_FILE = os.path.join(self.tmpdir.name, "team_ratings.json")

    def tearDown(self):
        self.tmpdir.cleanup()

    def _snapshot(self, *teams):
        return {
            team: (
                self.mdl.TEAMS[team]["attack"],
                self.mdl.TEAMS[team]["defense"],
                self.mdl.TEAM_FORM[team],
            )
            for team in teams
        }

    def test_duplicate_result_is_skipped_even_when_teams_are_reversed(self):
        self.assertTrue(self.mdl.update_result("France", "Norway", 2, 1))
        after_first = self._snapshot("France", "Norway")

        self.assertFalse(self.mdl.update_result("Norway", "France", 1, 2))

        self.assertEqual(after_first, self._snapshot("France", "Norway"))

    def test_old_result_fingerprint_does_not_block_later_rematch(self):
        key = self.mdl._result_update_key("France", "Norway", 2, 1)
        self.mdl.RESULT_UPDATE_HISTORY[key] = (
            datetime.now(timezone.utc)
            - timedelta(hours=self.mdl.RESULT_DUPLICATE_WINDOW_HOURS + 1)
        ).isoformat()

        self.assertTrue(self.mdl.update_result("France", "Norway", 2, 1))
        self.assertIn(key, self.mdl.RESULT_UPDATE_HISTORY)


if __name__ == "__main__":
    unittest.main()
