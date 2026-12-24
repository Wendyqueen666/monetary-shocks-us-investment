from pathlib import Path
import os
import numpy as np
import pandas as pd
import matplotlib as mpl

mpl.use("Agg")
import matplotlib.pyplot as plt
from scipy.stats import t

os.chdir(Path(__file__).resolve().parent)
out = Path("results")
out.mkdir(exist_ok=True)


def save(d, f):
    d.to_csv(out / (f + ".csv"), index=False)


navy, teal, amber, gray = "#12304a", "#008278", "#d57930", "#516679"
plt.rcParams.update(
    {
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.spines.left": False,
        "axes.spines.bottom": False,
        "axes.labelcolor": navy,
        "xtick.color": gray,
        "ytick.color": gray,
        "font.size": 11,
        "legend.frameon": False,
        "axes.prop_cycle": mpl.cycler(color=[teal, amber, navy, "#94628f"]),
    }
)


def plot(name, title, sub, source):
    fig, a = plt.subplots(figsize=(10, 5.8))
    fig.subplots_adjust(left=0.13, right=0.96, bottom=0.20, top=0.76)
    fig.text(0.055, 0.93, name.upper(), weight="bold", color=teal, fontsize=10)
    fig.text(0.055, 0.85, title, weight="bold", color=navy, fontsize=18)
    fig.text(0.055, 0.79, sub, color=gray)
    fig.text(0.055, 0.04, source, color=gray, fontsize=9)
    a.grid(axis="y", alpha=0.22)
    a.set_axisbelow(True)
    return a


def end(f):
    plt.savefig(out / (f + ".png"), dpi=185)
    plt.close()


import statsmodels.api as sm

d = pd.concat(
    [
        pd.read_csv(f, index_col=0, parse_dates=True)
        for f in Path("raw").glob("*.csv")
        if f.name != "jk.csv"
    ],
    axis=1,
).sort_index()
d.index = d.index.to_period("Q")
d["I"] = 100 * d.PNFI / d.A008RD3Q086SBEA
s = pd.read_csv("raw/jk.csv")
s.index = pd.to_datetime(s.assign(day=1)[["year", "month", "day"]]).dt.to_period("Q")
q = s.groupby(level=0).sum()
d = d.join(q[["MP_median", "CBI_median", "MP_pm", "CBI_pm"]]).loc["1990Q2":"2025Q4"]
assert len(d) == 143 and not d.isna().any().any()
save(d.reset_index(), "panel")
g = 100 * np.log(d[["I", "GDPC1", "GDPDEF"]]).diff()
rows = []
for spec, shock, L in [
    ("Baseline", "median", 2),
    ("Pre-2020", "median", 2),
    ("Sign split", "pm", 2),
    ("Four lags", "median", 4),
]:
    x = d[["MP_" + shock, "CBI_" + shock]] / 0.1
    x.columns = ["policy", "news"]
    X = sm.add_constant(
        pd.concat(
            [x]
            + [
                pd.concat([x, g], axis=1).shift(j).add_suffix(str(j))
                for j in range(1, L + 1)
            ],
            axis=1,
        )
    )
    for h in range(13):
        Y = 100 * np.log(d.I.shift(-h) / d.I.shift(1))
        sample = pd.concat([Y.rename("y"), X], axis=1).dropna()
        if spec == "Pre-2020":
            sample = sample[sample.index + h < "2020Q1"]
        m = sm.OLS(sample.y, sample.drop(columns="y")).fit(
            cov_type="HAC", cov_kwds={"maxlags": h + 1, "use_correction": True}
        )
        b, se = m.params.policy, m.bse.policy
        rows.append(
            [
                spec,
                h,
                len(sample),
                b,
                se,
                b - 1.96 * se,
                b + 1.96 * se,
                m.pvalues.policy,
            ]
        )
r = pd.DataFrame(rows, columns="spec h n beta se lo hi p".split())
save(r, "projections")
print(r[r.h.isin([4, 8])].round(3))


def chart(i, title, sub):
    return plot(
        "Monetary economics    /    0" + str(i),
        title,
        sub,
        "Sources    BEA via FRED  •  Jarociński & Karadi, updated Fed shocks   |   1990 Q2 – 2025 Q4",
    )


a = chart(
    1,
    "Investment after a monetary tightening",
    "Cumulative change in real nonresidential investment (%) per 10 bp policy shock",
)
u = r.iloc[:13]
a.axhline(0, color=navy, lw=1)
a.fill_between(
    u.h, u.lo, u.hi, color=teal, alpha=0.15, label="Pointwise 95% HAC interval"
)
a.plot(u.h, u.beta, "o-", lw=2.3)
a.set_xlabel("Quarters after shock")
a.legend()
end("response")
a = chart(
    2,
    "How sensitive is the estimated response?",
    "Cumulative investment response (%) per 10 bp shock  •  point estimates only",
)
for k, v in r.groupby("spec", sort=False):
    a.plot(v.h, v.beta, label=k, lw=2)
a.axhline(0, color=gray, lw=1)
a.set_xlabel("Quarters after shock")
a.legend(ncol=2)
end("checks")
a = chart(
    3,
    "Policy surprises across monetary cycles",
    "Quarterly sum of median-rotation monetary shocks (basis points)",
)
a.bar(
    d.index.to_timestamp(),
    100 * d.MP_median,
    width=67,
    color=np.where(d.MP_median > 0, amber, teal),
)
a.axhline(0, color=navy, lw=0.7)
end("shocks")
# How sensitive is the four-quarter response to observations around a single year?
x = d[["MP_median", "CBI_median"]] / 0.1
X = sm.add_constant(
    pd.concat(
        [x] + [pd.concat([x, g], axis=1).shift(j).add_suffix(str(j)) for j in (1, 2)],
        axis=1,
    )
)
sample = pd.concat(
    [(100 * np.log(d.I.shift(-4) / d.I.shift(1))).rename("y"), X], axis=1
).dropna()
res = []
for yr in range(1991, 2026):
    a = sample[(sample.index.year > yr) | ((sample.index + 4).year < yr)]
    res.append([yr, len(a), sm.OLS(a.y, a.drop(columns="y")).fit().params.MP_median])
f = pd.DataFrame(res, columns=["excluded_year", "n", "estimate"])
save(f, "year_check")
print(f.estimate.agg(["min", "max"]))
