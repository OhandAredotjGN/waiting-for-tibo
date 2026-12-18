"""Codex Optimal Policy for Exercise (COPE) and historical replay."""

import csv
from functools import lru_cache
from pathlib import Path
from statistics import mean

from backtest import days, fit, hard, intervals, nxt, prob


class Planner:
    def __init__(self, duration, params, restart=False):
        self.duration = duration
        self.restart = restart
        self.chance = lru_cache(None)(lambda age: prob(*params, age, 1))
        self.value = lru_cache(None)(self._value)

    def transition(self, state, redeem, shock):
        n, age, clock, stock, bank = state
        if redeem:
            assert stock == 0 and bank > 0
            stock = self.duration
            bank -= 1
            if self.restart:
                clock = 7
        stock = max(stock - 1, 0)
        if shock or clock == 1:
            stock = self.duration
        if clock == 1 or (shock and self.restart):
            clock = 7
        else:
            clock -= 1
        return (n - 1, 0 if shock else age + 1, clock, stock, bank)

    def future(self, state, redeem):
        p = self.chance(state[1])
        return sum(
            weight * self.value(self.transition(state, redeem, shock))
            for weight, shock in [(p, True), (1 - p, False)]
        )

    def price(self, state):
        """Future days sacrificed by exercising now instead of waiting one day."""
        return self.future(state, False) - self.future(state, True)

    def _value(self, state):
        n, _, _, stock, bank = state
        if n == 0:
            return 0.0
        hold = int(stock > 0) + self.future(state, False)
        if stock or not bank:
            return hold
        return max(hold, 1 + self.future(state, True))

    def action(self, state):
        return state[3] == 0 and state[4] > 0 and self.price(state) <= 1 + 1e-10

    def delay(self, state):
        while state[0] and not state[3] and state[4] and not self.action(state):
            state = self.transition(state, False, False)
        return state


def trials(events, duration=5, bank=1, restart=False):
    # Each origin is an independent hypothetical empty account. Fit once at origin.
    dates = {t.date() for t in events}
    for i in range(84, 139):
        prev = [t for t in events if t < days[i]]
        age = (days[i].date() - prev[-1].date()).days - 1
        planner = Planner(duration, fit(intervals(prev)), restart)
        path = [t.date() in dates for t in days[i : i + 30]]
        for clock in range(1, 8):
            initial = (30, age, clock, 0, bank)
            scores = []
            decisions = []
            for rule in ("now", "tomorrow", "avoid_last_day", "optimal"):
                state = initial
                worked = 0
                history = []
                waited = False
                for shock in path:
                    _, _, c, r, k = state
                    can = r == 0 and k > 0
                    use = can and (
                        rule == "now"
                        or (rule == "tomorrow" and waited)
                        or (rule == "avoid_last_day" and c > 1)
                        or (rule == "optimal" and planner.action(state))
                    )
                    history.append(use)
                    worked += int(bool(r or use))
                    waited = can and not use
                    state = planner.transition(state, use, shock)
                scores.append(worked)
                decisions.append(history)
            yield [days[i].date(), clock, age, *scores, decisions[2] != decisions[3]]


if __name__ == "__main__":
    Path("build").mkdir(exist_ok=True)
    for label, events, d, k, restart in [
        ("Grok", hard, 5, 1, False),
        ("NextReset", nxt, 5, 1, False),
        ("Fast", hard, 3, 1, False),
        ("Two", hard, 5, 2, False),
        ("Restart", hard, 5, 1, True),
    ]:
        rows = list(trials(events, d, k, restart))
        with open("build/replay-" + label + ".csv", "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(
                [
                    "start_date",
                    "refresh_in",
                    "age",
                    "now",
                    "tomorrow",
                    "avoid_last_day",
                    "optimal",
                    "different_actions",
                ]
            )
            w.writerows(rows)
        print(
            label,
            len(rows),
            *[round(mean(col), 4) for col in list(zip(*rows))[3:7]],
            "win tie loss vs now",
            *[
                sum((r[6] > r[3]) - (r[6] < r[3]) == x for r in rows)
                for x in (1, 0, -1)
            ],
        )
