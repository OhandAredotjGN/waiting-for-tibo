import itertools
import unittest

from backtest import fit, gaps, hard
from policy import Planner, trials


class PolicyTests(unittest.TestCase):
    def test_full_path_enumeration(self):
        # Independent oracle: optimize all feasible exercise schedules until
        # the first free refill. After a refill start a new stopping problem.
        def oracle(n, c, r, k):
            if n == 0:
                return 0

            def score(schedule):
                total = 0
                for j in range(1, min(c, n) + 1):
                    w = 0.75 ** (j - 1) * (0.25 if j < min(c, n) else 1)
                    total += w * (
                        min(r, j)
                        + sum(min(max(0, j - t), 2) for t in schedule)
                        + oracle(
                            n - j,
                            7 if j == c else c - j,
                            2,
                            k - sum(t < j for t in schedule),
                        )
                    )
                return total

            return max(
                score(schedule)
                for length in range(k + 1)
                for schedule in itertools.combinations(range(r, min(n, c)), length)
                if all(y - x >= 2 for x, y in itertools.pairwise(schedule))
            )

        plan = Planner(2, fit(gaps))
        plan.chance = lambda age: 0.25
        for n, c, r, k in itertools.product(
            range(1, 7), range(1, 4), range(3), range(3)
        ):
            self.assertAlmostEqual(plan.value((n, 0, c, r, k)), oracle(n, c, r, k))

    def test_weekly_collision(self):
        plan = Planner(5, fit(gaps))
        self.assertEqual(
            plan.transition((30, 6, 1, 0, 1), True, False), (29, 7, 7, 5, 0)
        )
        self.assertEqual(
            plan.transition((30, 6, 1, 0, 1), False, False), (29, 7, 7, 5, 1)
        )
        moving = Planner(5, fit(gaps), True)
        self.assertEqual(
            moving.transition((30, 6, 1, 0, 1), True, False), (29, 7, 6, 4, 0)
        )

    def test_one_more_reset_changes_the_answer(self):
        plan = Planner(5, fit(gaps))
        self.assertFalse(plan.action((30, 6, 1, 0, 1)))
        self.assertTrue(plan.action((30, 6, 1, 0, 2)))
        self.assertTrue(plan.action((30, 6, 2, 0, 1)))
        self.assertTrue(plan.action((1, 6, 1, 0, 1)))

    def test_paired_replay(self):
        rows = list(trials(hard))
        self.assertEqual(len(rows), 385)
        self.assertEqual(sum(r[6] - r[3] for r in rows), 32)
        self.assertEqual(sum(r[6] - r[5] for r in rows), 0)
