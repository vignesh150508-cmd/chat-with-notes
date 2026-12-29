"""Checks for YOUR challenge in learn/6_weak_topics.md.

Two of these fail until you improve weakness() in tracker.py.

    python -m unittest -v test_challenge
"""

import unittest
from datetime import datetime, timedelta

from tracker import weakness


def answer(correct, days_ago):
    time = datetime.now() - timedelta(days=days_ago)
    return {"correct": correct, "time": time.isoformat(timespec="seconds")}


class ChallengeTests(unittest.TestCase):
    def test_recent_mistake_is_weaker_than_old_mistake(self):
        improving = [answer(False, days_ago=30), answer(True, days_ago=0)]
        forgetting = [answer(True, days_ago=30), answer(False, days_ago=0)]
        self.assertGreater(weakness(forgetting), weakness(improving) + 0.1)

    def test_a_mistake_loses_half_its_weight_in_7_days(self):
        # weight 0.5, so (0.5 + 1) / (0.5 + 2) = 0.6
        self.assertAlmostEqual(weakness([answer(False, days_ago=7)]), 0.6, places=2)

    def test_todays_answers_work_as_before(self):
        today = [answer(False, 0), answer(True, 0)]  # (1 + 1) / (2 + 2) = 0.5
        self.assertAlmostEqual(weakness(today), 0.5, places=2)


if __name__ == "__main__":
    unittest.main()
