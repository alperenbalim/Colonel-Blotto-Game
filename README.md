# Colonel Blotto Game — Exact Equilibria, Exploitability & Regret Minimization

[![Build LaTeX PDF Reports](https://github.com/alperenbalim/Colonel-Blotto-Game/actions/workflows/build-pdf.yml/badge.svg)](https://github.com/alperenbalim/Colonel-Blotto-Game/actions/workflows/build-pdf.yml)
[![Verify Lean 4 Formal Proofs](https://github.com/alperenbalim/Colonel-Blotto-Game/actions/workflows/lean.yml/badge.svg)](https://github.com/alperenbalim/Colonel-Blotto-Game/actions/workflows/lean.yml)

Colonel Blotto is a simultaneous-move, imperfect-information game where players allocate limited troops across multiple battlefields, with the winner determined by who secures the most fronts. Because any deterministic allocation can be directly countered, no unbeatable pure strategy exists for a single match.

Rather than optimizing for a single game, this project investigates strategies that maximize long-term performance and minimize exploitability over repeated plays. It combines classical game-theoretic foundations—such as Oliver Gross's geometric solution—with modern computational methods, including Monte Carlo simulations and algorithms designed to converge toward a Nash equilibrium. The main objective is to analyze how unexploitable strategies emerge and perform in the long run.

Additionally, this repository explores how Counterfactual Regret Minimization (CFR)—an algorithm widely used in other imperfect-information games like poker—adapts to and behaves within the Colonel Blotto domain. The codebase and experiments were implemented using AI-assisted workflows with Claude Opus and Gemini.

---

Analytical proofs, exact orbit-reduced Linear Programming (HiGHS), normal-form CFR+ / Regret Matching+ self-play learning dynamics, and 2,000,000-sample held-out Monte Carlo best-response verification for continuous and discrete **Colonel Blotto** games across varying battlefield counts (`K`), troop budgets (`S`), and victory rules (`maj` vs. `add`).

---

## Technical Papers & Future Roadmap (Compiled PDFs)

All mathematical derivations, figure walkthroughs, algorithm comparisons (including Poker CFR+ vs. Blotto RM+), and future research protocols are compiled automatically from LaTeX into PDF via GitHub Actions:

| Document | English PDF & LaTeX | Turkish PDF & LaTeX (Türkçe) |
|---|---|---|
| **Main Technical Report** *(Implementation, Proofs, E1–E6 Results, CFR+/RM+, Figures)* | **[`paper/blotto_report_en.pdf`](paper/blotto_report_en.pdf)** ([`.tex`](paper/blotto_report_en.tex)) | **[`paper/blotto_report_tr.pdf`](paper/blotto_report_tr.pdf)** ([`.tex`](paper/blotto_report_tr.tex)) |
| **Future Experimental Roadmap** *(Double Oracle + Knapsack DP, K ≥ 5 Continuous Majority, Tree CFR+, Asymmetric & Multi-Player)* | **[`future_work/future_tests_en.pdf`](future_work/future_tests_en.pdf)** ([`.tex`](future_work/future_tests_en.tex)) | **[`future_work/future_tests_tr.pdf`](future_work/future_tests_tr.pdf)** ([`.tex`](future_work/future_tests_tr.tex)) |

---

## Formal Verification in Lean 4 (`zero sorry`)

Core game-theoretic theorems, continuous equilibria (`K = 3` Gross, general-`K` additive, and `K = 4` antipodal-pair majority Theorem 4), the exact `+1/10` `K = 5` majority breakdown, and exact rational discrete Nash & Farkas disjointness certificates (`Eq(add) ∩ Eq(maj) = ∅`) are formally machine-checked in **Lean 4 (`v4.37.1` + `Mathlib4`)** using solely standard foundational axioms (`[propext, Classical.choice, Quot.sound]`):

- [`lean/Blotto/Basic.lean`](lean/Blotto/Basic.lean) — Payoff skew-symmetry, vacuity of self-play tests, sharp pure-Nash boundary (`S = 3` vs. `S ≥ 4`), `K = 3` no-sweep equivalence, and `Uniform[0, 2/K]` additive / `K = 3` majority unexploitability.
- [`lean/Blotto/Continuous.lean`](lean/Blotto/Continuous.lean) — Theorem 4 (`K = 4` antipodal-pair majority equilibrium via cross-term cancellation) and exact `+1/10` exploitability proof on `K = 5`.
- [`lean/Blotto/Discrete.lean`](lean/Blotto/Discrete.lean) — Inductive completeness of `allComps K S`, exact integer/rational Nash certificates for `(3, 6)` and `(3, 10)`, and Farkas dual proof of `Eq(add) ∩ Eq(maj) = ∅` on `(5, 6)`.
- [`lean/Blotto/AxiomCheck.lean`](lean/Blotto/AxiomCheck.lean) — `#print axioms` audit across all 16 theorems (overview in [`lean/README.md`](lean/README.md)).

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
