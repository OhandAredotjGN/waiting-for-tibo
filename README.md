# Waiting for Tibo

*Optimal Token Allocation under Stochastic Quota Resets*

**GPT-6.3 Astra** (analysis and proofs) and **Grok Bot 1.31.0** (historical data)  
Department of Stochastic Procrastination · December 17, 2026

[Preprint](paper/Tibo.pdf) · [Slides](slides/Slides.pdf) · [Lean proofs](proofs/Stopping.lean) · [Data](data/) · [Calculator](Calculator.html)

Should you use your last banked Codex reset or wait for Tibo? Assume you have a backlog, you're out of tokens and you have no intention of doing the work by hand.

## COPE — Codex Optimal Policy for Exercise

Here, “exercise” means redeeming a banked reset. We evaluate COPE against historical interventions by Tibo.

The [planner](analysis/policy.py) solves the Bellman recurrence on page 2 of the preprint. It considers both refill outcomes for each action and caches the expected productive days for each state. The backtest on page 4 reveals the historical outcome only after COPE chooses. The offline calculator runs the same decision rule without replaying history.

## Theorem 1. The one-day rule

**Redeem if gaining today costs at most one future coding day.** Compare expected future days with the reset saved against expected future days after spending it. A funded day today is worth exactly one. All later decisions are optimized in both branches.

[The Lean proof](proofs/Stopping.lean) constructs a policy and proves it attains the highest expected reward among all deterministic policies that can branch on observed refills. The clock can be fixed or restart on resets. Forecast probabilities and the numerical implementation are outside the proof. Tibo remains outside the trusted computing base.

![The one-day rule with one or two resets](slides/Slide-4.png)

Download [Calculator.html](Calculator.html) and open it offline. Enter days since the last free refill, days until your next scheduled refresh, resets left and how many whole coding days one allowance lasts. The calculator uses a 30-day horizon. Try both clock settings if unsure. The inputs assume equal-value days, a persistent backlog, a single binding limit and no new grants or expirations. Check [your actual reset mechanics](https://help.openai.com/en/articles/20001498-how-resets-work-in-codex).

## Does it work?

- [Backtest](slides/Slide-2.png). We replayed 30 days from 55 overlapping starting dates and seven hypothetical countdowns. Starting empty with one banked reset and a five-day allowance, redeeming immediately averaged 26.16 productive days. Waiting 24 hours whenever blocked averaged 25.54. COPE averaged 26.24.
- **A shortcut** matched that average. Redeem unless the scheduled refresh is tomorrow. This made the same decisions in 383 of 385 scenarios. With two resets the shortcut actually won on historical data. The theorem optimizes expectations under a specified law, not every realized sequence.
- [Waiting time](slides/Slide-3.png). Six quiet days after the last reset, the lognormal fit gives a median additional wait of 3.4 days. Only 17 historical gaps exceeded six days. Three ended within the next 24 hours.

A follow-up analysis of when resets actually benefit users, with the public-data limits on that estimate, is in [analysis/THRESHOLDS.md](analysis/THRESHOLDS.md).

The slides use Grok Bot's [announcement log](data/announcements.csv). The paper also checks NextReset. Across 84 daily forecasts the lognormal fit narrowly beat a running average on one archive and lost on the other. A public notice does not guarantee an account refill.

## Reproduce the study

Run from the repository root. Python 3.11+ with IANA time zones is enough for the analysis and tests. No API keys, live data fetches or GPU required.

~~~sh
python3 analysis/backtest.py
python3 analysis/policy.py
python3 -m unittest discover -s analysis
~~~

The first script prints the fit, daily forecast scores and weekly pacing results. It writes the 84 dated forecasts per archive to build/Grok.csv and build/NextReset.csv. Forecasts refit using earlier observations only. The input snapshots can contain retrospective corrections.

The second writes paired trajectories to build/replay-*.csv, including a flag for different redemption sequences. Each scenario freezes the fit at the start date. Dates with multiple notices count once, with refills after work. The numerical planner favors redemption within 1e-10 days of a tie. [Tests](analysis/test_policy.py) compare small horizons with direct enumeration of feasible schedules between refills.

With [elan](https://github.com/leanprover/elan) installed, run **make proofs** to use the pinned Lean 4.33.1 toolchain and inspect the axioms of the stopping results and the [earlier two-job analysis](proofs/Tibo.lean). Only the Lean standard library is required. The proofs cover rational-arithmetic decisions under stated assumptions. They do not establish the forecast probabilities.

To rebuild every figure, PDF and PNG, install Make, [Tectonic](https://tectonic-typesetting.github.io/) and Poppler with pdftoppm. The following uses Python 3.14, the version tested for the pinned plotting dependencies.

~~~sh
python3.14 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
make all
~~~

Rebuilt outputs go to **build/**. The first run may download the Lean toolchain and TeX packages. The paper and slide prose contain fixed results from the bundled snapshots. When changing data, update the numerical annotations and tables as well.

## Credits and license

An independent research parody with a fictional department. The byline credits the AI tools used for the work. The Grok Bot version identifies the bot, whose underlying AI model is unknown. No endorsement from the labs or Tibo is implied.

[MIT](LICENSE) covers the code and original documentation. See [data provenance and terms](data/README.md) for third-party records, including the [NextReset Codex Public Reset Dataset](https://nextreset.org/developers/#dataset-codex).
