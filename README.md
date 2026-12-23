# Colonel Blotto Game — Exact Equilibria, Exploitability & Regret Minimization

[![Build LaTeX PDF Reports](https://github.com/alperenbalim/Colonel-Blotto-Game/actions/workflows/build-pdf.yml/badge.svg)](https://github.com/alperenbalim/Colonel-Blotto-Game/actions/workflows/build-pdf.yml)

Analytical proofs, exact orbit-reduced Linear Programming (HiGHS), normal-form CFR+ / Regret Matching+ self-play learning dynamics, and 2,000,000-sample held-out Monte Carlo best-response verification for continuous and discrete **Colonel Blotto** games across varying battlefield counts (`K`), troop budgets (`S`), and victory rules (`maj` vs. `add`).

---

## Technical Papers & Future Roadmap (Compiled PDFs)

All mathematical derivations, figure walkthroughs, algorithm comparisons (including Poker CFR+ vs. Blotto RM+), and future research protocols are compiled automatically from LaTeX into PDF via GitHub Actions:

| Document | English PDF & LaTeX | Turkish PDF & LaTeX (Türkçe) |
|---|---|---|
| **Main Technical Report** *(Implementation, Proofs, E1–E6 Results, CFR+/RM+, Figures)* | **[`paper/blotto_report_en.pdf`](paper/blotto_report_en.pdf)** ([`.tex`](paper/blotto_report_en.tex)) | **[`paper/blotto_report_tr.pdf`](paper/blotto_report_tr.pdf)** ([`.tex`](paper/blotto_report_tr.tex)) |
| **Future Experimental Roadmap** *(Double Oracle + Knapsack DP, K ≥ 5 Continuous Majority, Tree CFR+, Asymmetric & Multi-Player)* | **[`future_work/future_tests_en.pdf`](future_work/future_tests_en.pdf)** ([`.tex`](future_work/future_tests_en.tex)) | **[`future_work/future_tests_tr.pdf`](future_work/future_tests_tr.pdf)** ([`.tex`](future_work/future_tests_tr.tex)) |

---

## Repository Structure

- [`paper/`](paper/) — Main technical papers in English and Turkish (`.tex` sources and auto-compiled `.pdf` files).
- [`future_work/`](future_work/) — Separate roadmap of six testable algorithmic and game-theoretic extensions in English and Turkish (`.tex` and `.pdf`).
- [`blotto/`](blotto/) — Core Python package:
  - [`samplers.py`](blotto/samplers.py) — Legacy heuristic samplers + exact Archimedes Hat-Box sphere projection (`gross_exact_k3`) and block-antipodal copula (`uniform_marginal_general`).
  - [`exact_k3.py`](blotto/exact_k3.py) — Exact Monte-Carlo-free quadrature exploitability solver for `K = 3`.
  - [`discrete.py`](blotto/discrete.py) — Exact symmetry-reduced orbit Linear Programming solver, equilibrium polytope uniqueness solver, Regret Matching+ (1-stage CFR+), and Fictitious Play.
  - [`mc.py`](blotto/mc.py) — Two-sample held-out Monte Carlo best-response engine with Bonferroni 95% lower bounds.
- [`experiments/run_all.py`](experiments/run_all.py) — Reproducible runner for Experiments E1–E6 (`SEED = 20261223`).
- [`results/`](results/) — Generated plots (`e1`–`e5`), raw metrics [`results.json`](results/results.json), and tabular summary [`RESULTS.md`](results/RESULTS.md).
- [`docs/PROOFS.md`](docs/PROOFS.md) — Concise proof notes and scope boundaries.
- [`tests/test_blotto.py`](tests/test_blotto.py) — 29 automated `pytest` verification checks.
- [`legacy/`](legacy/README.md) — Archived initial scripts and audit correction notes.

---

## Quickstart

```powershell
# Run all 29 verification tests
python -m pytest -q tests

# Fast verification pass
python -m experiments.run_all --quick

# Full benchmark suite (2,000,000 held-out MC samples + 21 exact LPs + 20,000-step RM+/FP)
python -m experiments.run_all
```
