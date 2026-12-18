import unittest

from backtest import (
    brier,
    days,
    evaluate,
    fit,
    forecast,
    gaps,
    hard,
    hit,
    median_wait,
    nxt,
    prob,
    replay,
    summary,
)


class Replication(unittest.TestCase):
    def test_future_not_used(self):
        a, b = days[84:86]
        past = [t for t in hard if t < a]
        self.assertEqual(forecast(past, a, b), forecast(past + [a, b, days[-1]], a, b))

    def test_cdf_and_conditioning(self):
        pars = fit(gaps)
        self.assertEqual(prob(*pars, 0, 0), 0)
        self.assertAlmostEqual(prob(*pars, 6, median_wait(pars, 6)), 0.5)
        self.assertAlmostEqual(
            1 - prob(*pars, 0, 7), (1 - prob(*pars, 0, 6)) * (1 - prob(*pars, 6, 1))
        )
        self.assertAlmostEqual(prob(*pars, 6, 1), 0.19601056, 7)

    def test_repeated_dates_and_scores(self):
        self.assertEqual(len(gaps), 54)
        self.assertEqual(sum(t >= days[0] for t in hard), 36)
        self.assertEqual(len(hit(hard)), 35)
        for events, expected in [(hard, (0.15485, 0.15423)), (nxt, (0.12352, 0.12487))]:
            rows = evaluate(events)
            self.assertEqual(len(rows), 84)
            self.assertEqual(tuple(round(x, 5) for x in brier(rows)), expected)

    def test_pacing(self):
        self.assertEqual(summary([], 5), (1, 2, 24))
        self.assertEqual(summary(hard, 7), (1, 0, 0))
        self.assertEqual(summary(hard, 5)[2], 11)
        for pace in range(3, 8):
            for used, blocked in replay(hard, pace):
                self.assertAlmostEqual(pace * used + blocked, 7)
