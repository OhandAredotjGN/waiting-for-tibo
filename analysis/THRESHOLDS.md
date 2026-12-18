# Reset benefit thresholds and public-data limits

This note is a follow-up to *Waiting for Tibo*. The paper's Theorem 1 and Lean development are unchanged. Here we record arithmetic conditions under which a reset can help, and the public-data gaps that prevent estimating the share of users who benefit.

## 1. Official reset rules used here

OpenAI's Help Center ("How resets work in Codex", accessed 2026-12-18) states:

- free resets are "discretionary promotional benefits, with no guaranteed availability or schedule";
- they "do not permanently increase your plan's limits or add usage credits";
- a banked reset restores covered allowances below 100% to 100% and requires at least one covered allowance below 80% remaining outside the last 48 hours before expiry (below 100% in the final 48 hours);
- a reset can change the next refresh time; when a reset restarts a period, the new schedule replaces the old one;
- resets do not stack to 200%, and "global" does not mean every account or every usage limit.

## 2. Single-reset break-even (clock-restarting reset)

Let:

- \(W\) be one full weekly allowance, normalized to 1;
- \(r\) be the fraction remaining when the reset is delivered;
- \(d\) be days until the next scheduled refresh under the old schedule.

Assume the reset restarts the weekly clock (next refresh 7 days after delivery) and the user consumes all available quota. The cumulative supply difference (reset minus no reset) is:

- \(+(1-r)\) for horizon \(T<d\);
- \(-r\) for \(d\le T<7\);
- repeating every 7 days.

Averaged over the week's phase, the expected difference is:

\[
\frac{d}{7}-r
\]

So the break-even is:

\[
\boxed{r < \frac{d}{7}}
\]

| Days until old refresh \(d\) | Break-even remaining quota |
|---:|---:|
| 1 | 14.3% |
| 2 | 28.6% |
| 3 | 42.9% |
| 4 | 57.1% |
| 5 | 71.4% |
| 6 | 85.7% |
| 7 | 100% |

Caveat: this is a conditional expectation over horizon phase under saturating demand and clock replacement, not empirical proof. For a fixed horizon ending before the old refresh, the reset can be positive even above the threshold; for a horizon ending after the old refresh but before the new one, the loss is up to \(r\). If the reset preserves the old timer, the negative case does not arise.

## 3. Repeated resets and capped users

If resets arrive every \(g\) days and each restarts the weekly clock, a fully cap-constrained user can consume at most one full allowance per \(g\) days, or \(7/g\) allowances per week.

- \(g=7\) days: replaces one ordinary refresh, no long-run extra capacity.
- \(g>7\) days: cannot add long-run capacity over the weekly schedule.
- \(g<7\) days: supply ceiling is \(7/g\) times baseline.

Illustrative ceilings from the public reset log (not measured usage):

| Cadence \(g\) | Source | Ceiling vs baseline |
|---:|---|---:|
| 4.22 days | NextReset confirmed global resets since Jul 2026 | 1.66x |
| 3.17 days | announcement-level automatic resets since Mar 2026 | 2.21x |
| 2.17 days | announcement-level automatic resets since Jul 2026 | 3.23x |

## 4. Majority and aggregate thresholds

Let \(e\) be the share of users whose binding allowance is covered by the reset, \(c\) the share of those users who would otherwise hit their cap, and \(t\) the share at a useful point in their cycle. The share of all users who can get more total usage is at most \(e c t\).

- To help **more than half of all users**, one needs \(e c t > 0.50\). Ignoring timing, if coverage is 100%, more than 50% of covered users must be cap-constrained; at 80% coverage, more than 62.5%; at 60%, more than 83.3%; at 50% or less, impossible.
- To help **everyone**, one would need \(e=c=t=1\), plus no allowance already at 100%. That is essentially impossible by design because "global" is not universal and a full allowance is not restarted.
- For **aggregate usage**, a small minority can matter; the rough model is \(\Delta U/U_0 \approx q(7/g-1)/u_0\), where \(q\) is the share of baseline usage that is cap-constrained and eligible and \(u_0\) is average cap utilization. No public data pin down \(q\) or \(u_0\).

## 5. Who benefits and what public data say

The beneficiary is a heavy, quota-bound user: someone who exhausts the covered limit before the refresh, can consume the restored quota, and receives/redempts the reset at a useful point (already blocked, or below the break-even). A user who never approaches the cap gets zero extra total usage; a user with leftover quota near a clock-restarting reset can see a timing loss.

Public data do not measure the cap-hit share:

- OpenAI Help Center says it expects "the vast majority of people won't need to wait for a reset more often than before" (an expectation, not a measured percentage).
- NextReset's snapshot has 42 confirmed automatic global resets out of 57 automatic records (15 unconfirmed); `affectedPlans` is empty in the records and per-offer reach is not published.
- Johnston et al., *The Shift to Agentic AI: Evidence from Codex* (arXiv:2606.26959, June 2026), reports that among active individual users fewer than 1% used Codex in the last 28 days, while 17.3% of organizational users did; more than 10% of Codex users manage three or more concurrent agents weekly and 26.6% use skills; the median external user is intermittent while the upper tail is much heavier. These are proxies for heavy use, not cap-hitting.
- Public user reports and GitHub issues show capped users exist, but are self-selected and have no denominator.

**Bottom line:** resets are real quota restorations for capped users, but their incremental benefit is concentrated in a heavy, quota-bound tail and their aggregate/majority impact is unmeasured. Claims that resets are "negligible" or "negative" for OpenAI's compute are conditional, not established by the existing paper or public data.

## Sources

- OpenAI Help Center, "How resets work in Codex", accessed 2026-12-18: https://help.openai.com/en/articles/20001498-how-resets-work-in-codex
- OpenAI Help Center, "Understanding ChatGPT and Codex shared usage limits", accessed 2026-12-18: https://help.openai.com/en/articles/20001625-understanding-chatgpt-and-codex-shared-usage-limits
- Johnston et al., *The Shift to Agentic AI: Evidence from Codex*, arXiv:2606.26959, June 2026: https://arxiv.org/abs/2606.26959
- NextReset Codex Public Reset Dataset snapshot in this repository (`data/nextreset.json`), accessed 2026-12-18: https://nextreset.org/developers/#dataset-codex
- `data/announcements.csv` in this repository, accessed 2026-12-18.
