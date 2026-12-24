# Monetary Policy Surprises and U.S. Business Investment
### Quarterly local projections, 1990 Q2 – 2025 Q4

How does real private nonresidential fixed investment move after unexpected tightening? The baseline four-quarter estimate is **+1.77 log points** per 10 basis points of the policy factor (95% interval 0.44 to 3.11). The positive sign is unexpected. In data ending in 2019 the estimate is +1.33 with an interval of −0.11 to 2.77. This exercise does not establish that raising rates stimulates investment.

![Response and confidence intervals](results/response.png)

## Measurement and design
- Quarterly BEA series via FRED. Real investment equals 100 × nominal PNFI divided by its own implicit price deflator A008RD3Q086SBEA. This aggregate includes structures, equipment and intellectual property. It cannot identify firm leverage effects.
- Sum monthly [Jarociński–Karadi shocks](https://github.com/marekjarocinski/jkshocks_update_fed) within quarters. Use the median rotation separating policy and central-bank information surprises. A 10 bp factor innovation is distinct from an announced 10 bp change in the funds rate. See [Jarociński & Karadi (2020)](https://doi.org/10.1257/mac.20180090).
- For h = 0,…,12 regress 100 × log(I[t+h]/I[t−1]) on current policy and information shocks scaled by 0.10, an intercept and two lags of both shocks and log changes in real investment, real GDP and the GDP deflator. Newey–West lags = h+1 with finite sample adjustment. Normal 95% bounds are pointwise. All 143 input quarters are complete. The four-quarter regression uses 136 observations.

## Sensitivity
| Specification | h = 4 | h = 8 |
|---|---:|---:|
| Baseline | 1.77 | 1.79 |
| Outcomes through 2019 | 1.33 | 1.14 |
| Alternative sign decomposition | 1.41 | 1.43 |
| Four lags | 1.75 | 1.85 |

![Specification paths](results/checks.png)

Dropping shock-to-outcome windows touching each calendar year in turn gives four-quarter coefficients from 0.95 to 2.24. The short sample, quarterly aggregation, anticipation and residual information effects limit structural interpretation. This is an exploratory time-series exercise with revised data.

![Shock history](results/shocks.png)

[Quarterly panel](results/panel.csv) · [52 projections](results/projections.csv) · [Year exclusions](results/year_check.csv)

## Reproduction
Run in this directory using Python 3.12. The archived inputs permit offline analysis after dependency installation.

```bash
python -m pip install -r requirements.txt
python analysis.py
```

[Source manifest](sources.csv) lists publisher URLs and SHA-256 hashes of the exact input files (for archives, the extracted file). Upstream files may change. Source data remain subject to their original terms. All tables and charts are regenerated in [results](results/).
