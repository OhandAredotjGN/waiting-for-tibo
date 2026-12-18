from math import exp
from pathlib import Path
from statistics import mean

import matplotlib as mpl

mpl.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from backtest import days, fit, gaps, hard, hit, median_wait, nxt, prob, summary

Path("build").mkdir(exist_ok=True)
blue, red, ink = "#2056AE", "#C34620", "#192132"
plt.rcParams.update(
    {
        "font.family": "DejaVu Serif",
        "font.size": 10,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.labelcolor": ink,
        "text.color": ink,
        "axes.edgecolor": ink,
        "axes.axisbelow": True,
        "pdf.fonttype": 42,
    }
)


def plot(name, wide=False):
    f, ax = plt.subplots(
        figsize=(7.5, 2.55) if wide else (3.6, 2.45), layout="constrained"
    )
    ax.grid(axis="y", color="#dfe3ea", lw=0.6)
    if name == "counts":
        for ev, c, label, ls in [
            (hard, blue, "Grok (35)", "-"),
            (nxt, red, "NextReset (25)", "--"),
        ]:
            ax.step(
                range(169),
                np.r_[0, np.cumsum([d.date() in hit(ev) for d in days[:-1]])],
                color=c,
                lw=2.2,
                label=label,
                ls=ls,
            )
        ax.set(
            xticks=range(0, 169, 28),
            xticklabels=[days[i].strftime("%b %d") for i in range(0, 169, 28)],
            ylabel="Cumulative reset days",
            ylim=(0, 38),
            xlim=(0, 168),
        )
        ax.legend(frameon=False, loc="upper left")
    if name == "gaps":
        x = np.linspace(0, 36, 501)
        assert prob(*fit(gaps), 0, 0) == 0 and all(
            0 <= prob(*fit(gaps), 0, u) <= 1 for u in x
        )
        ax.step(
            [0] + sorted(gaps),
            np.arange(55) / 54,
            where="post",
            color=ink,
            label="54 gaps",
        )
        ax.plot(x, [prob(*fit(gaps), 0, u) for u in x], color=blue, label="Lognormal")
        ax.plot(
            x, 1 - np.exp(-x / np.mean(gaps)), ls="--", color=red, label="Exponential"
        )
        ax.set(xlabel="Elapsed days", ylabel="Cumulative probability", xlim=(0, 36))
        ax.legend(frameon=False, loc="lower right", fontsize=9)
    if name == "pace":
        for ev, c, label, ls in [
            (hard, blue, "Grok", "-"),
            (nxt, red, "NextReset", "--"),
        ]:
            values = []
            for d in np.arange(7, 1.95, -0.05):
                used, blocked, _ = summary(ev, d)
                values.append((blocked, used))
            ax.plot(*zip(*values), color=c, ls=ls, label=label, lw=2)
            for i in [0, 40, 80, 100]:
                ax.scatter(*values[i], color=c, s=18)
                if ev is hard:
                    ax.annotate(
                        str(7 - i // 20) + "d",
                        values[i],
                        xytext=(-13, 6),
                        textcoords="offset points",
                        fontsize=9,
                    )
        ax.set(
            xlabel="Days blocked per week",
            ylabel="Quota units per week",
            ylim=(0.95, 2.1),
        )
        ax.legend(frameon=False, loc="lower right", fontsize=9)
    f.savefig("build/" + name + ".pdf")


for name in ["counts", "gaps", "pace"]:
    plot(name, name == "counts")

blue, red, ink = "#2056AE", "#BA421E", "#182338"
plt.rcParams.update(
    {
        "font.family": "DejaVu Serif",
        "font.size": 14,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.labelcolor": ink,
        "text.color": ink,
        "axes.edgecolor": ink,
        "axes.axisbelow": True,
        "pdf.fonttype": 42,
    }
)
f, ax = plt.subplots(figsize=(10, 3.12), layout="constrained")
counts = [sum(d.month == i for d in hard) for i in range(3, 13)]
assert sum(counts) == 55
bars = ax.bar(
    ["Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"],
    counts,
    width=0.66,
    color=blue,
)
ax.bar_label(bars, padding=4)
ax.set(ylim=(0, 14.4), yticks=[0, 4, 8, 12], ylabel="Automatic resets")
ax.grid(axis="y", color="#dfe3ea")
f.savefig("build/monthly.pdf")
m, s = fit(gaps)


def pct(k):
    return prob(m, s, 6, k) * 100


additional = median_wait((m, s), 6)
f, ax = plt.subplots(figsize=(10, 3.12), layout="constrained")


def stair(ax, observed, end, survival=False):
    d = sorted(g for g in observed if g <= end)
    x = [0] + d + [end]
    y = [i / len(observed) for i in range(len(d) + 1)] + [len(d) / len(observed)]
    ax.step(
        x,
        [100 * (1 - v if survival else v) for v in y],
        where="post",
        color=ink,
        lw=1.9,
        label=f"Observed ({len(observed)} gaps)",
    )
    ax.grid(axis="y", color="#dfe3ea")
    ax.set(
        yticks=[0, 25, 50, 75, 100],
        yticklabels=["0%", "25%", "50%", "75%", "100%"],
        ylim=(-2, 103),
        xlim=(0, end),
    )


tail = [g - 6 for g in gaps if g > 6]
assert len(tail) == 17 and sum(u <= 1 for u in tail) == 3
x = [i / 100 for i in range(801)]
stair(ax, tail, 8)
ax.plot(x, list(map(pct, x)), lw=3, color=blue, label="Lognormal fit")
ax.set(xlabel="Additional days after day six", ylabel="Share with a reset")
ax.legend(frameon=False, loc="upper left", fontsize=13)
for k, label in [
    (1, "20% by tomorrow"),
    (additional, "50% by day 3.4"),
    (7, "73% by day 7"),
]:
    y = pct(k)
    ax.scatter(k, y, s=50, color=blue, zorder=3)
    ax.annotate(
        label,
        (k, y),
        xytext=(8, -6) if k < 6 else (-4, 10),
        textcoords="offset points",
        ha="left" if k < 6 else "right",
        va="top" if k < 6 else "bottom",
        fontsize=13,
        color=blue,
    )
f.savefig("build/wait.pdf")
f, ax = plt.subplots(figsize=(10, 3.35), layout="constrained")
x = [i / 100 for i in range(2001)]
stair(ax, gaps, 20, True)
ax.plot(
    x,
    [100 * (1 - prob(m, s, 0, k)) for k in x],
    color=blue,
    lw=2.8,
    label="Lognormal fit",
)
ax.plot(
    x,
    [100 * exp(-k / mean(gaps)) for k in x],
    color=red,
    lw=2,
    ls="--",
    label="Constant rate",
)
ax.set(
    xticks=range(0, 21, 2),
    xlabel="Days since the last automatic reset",
    ylabel="Still waiting",
)
ax.legend(loc="upper right", frameon=False, fontsize=13)
y = 100 * len(tail) / len(gaps)
ax.vlines(6, 0, y, color=ink, ls=":")
ax.scatter(6, y, s=44, color=ink, zorder=4)
ax.annotate(
    "17 of 54 exceeded six days",
    (6, y),
    xytext=(15, 13),
    textcoords="offset points",
    fontsize=14,
)
f.savefig("build/survival.pdf")


def policy_map():
    from matplotlib.colors import ListedColormap
    from policy import Planner

    fig, axes = plt.subplots(1, 2, figsize=(7, 2.35), layout="constrained", sharey=True)
    for bank, ax in enumerate(axes, 1):
        matrix = []
        for d in range(2, 7):
            plan = Planner(d, fit(gaps))
            row = []
            for c in range(1, 8):
                stop = plan.delay((30, 6, c, 0, bank))
                wait = 30 - stop[0]
                row.append(-1 if stop[3] else wait)
            matrix.append(row)
        ax.imshow(
            np.sign(matrix) + 1,
            aspect="auto",
            cmap=ListedColormap(["#dbe8fb", "#1c4a8c", "#fbdbba"]),
            vmin=0,
            vmax=2,
        )
        for i, row in enumerate(matrix):
            for j, w in enumerate(row):
                ax.text(
                    j,
                    i,
                    "free" if w < 0 else "now" if not w else f"+{w}d",
                    ha="center",
                    va="center",
                    color="white" if w == 0 else ink,
                    fontsize=8,
                )
        ax.set(
            xticks=range(7),
            xticklabels=range(1, 8),
            yticks=range(5),
            yticklabels=range(2, 7),
            xlabel="Days to weekly refresh",
            title="One reset" if bank == 1 else "Two resets",
        )
    axes[0].set_ylabel("Days per allowance")
    fig.savefig("build/policy.pdf")


policy_map()
