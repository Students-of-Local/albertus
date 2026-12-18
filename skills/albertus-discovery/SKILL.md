---
name: albertus-discovery
description: >
  Frontier math, P-vs-NP and algorithmic research, formal symbolic verifiers
  (Lean 4, chiefautism/fpexp mod-p exp/log/softmax equivalence), strict zero-cheating
  decontamination, and AARSI zero-regression self-improvement loops across 3B, 14B, and 40B models.
---

# Albertus-Discovery - Frontier Math, P-vs-NP & Zero-Regression AARSI

## 1. Formal & Symbolic Verification Discipline

- **P vs NP & Complexity Research:** Strictly separate empirical finite-instance difficulty gaps (`P2NPCBench` paired P vs NP-Complete controls, `NPHardEval`, `SATLIB`, `TSPLIB95`) from formal proof attempts on the open Millennium question (`Lean 4`, barrier checks for relativization, natural proofs, and algebrization). Never claim an empirical solver decides `P` vs `NP`.
- **Exact Symbolic Oracles:** Use exact algebraic/formal checkers rather than brittle float heuristics:
  - `Lean 4` with zero `sorry`, unchanged theorem statements, and audited axioms.
  - `chiefautism/fpexp` modular finite-field equivalence & zero-testing (`O(|AST|)` for nested `exp`/`log`/`sinh`/`cosh`/`tanh`/`sigmoid`/`softplus`/`logsumexp`/`softmax` and `L`-layer softmax attention stacks).
  - Independent witness checkers + exhaustive brute-force verification on small instances (`n <= 10`) before scaling.
- **End-to-End Formal Verification & TCB Separation:**
  - **Keep `specs/` independent of `proofs/`:** Specifications must never import `proofs/`, and proofs must introduce zero holes (`sorry`) or extra axioms so reviewers audit only the contracts and trusted computing base (TCB).
  - **Independent kernel re-checking & fixed-point self-hosting:** Never trust an unverified binary to certify its own proofs or compiler backend; re-check proof terms independently with the minimal kernel, and require multi-stage bootstrapped compilers to reach byte-identical fixed-point binaries across consecutive optimized builds.
  - **Explicit TCB, FFI axioms & live liveness:** Enumerate every trusted component (kernel, frontend lowering, machine/OS model, build rules) separately from untrusted solvers/optimizers whose outputs are checked. Treat every FFI contract as an unchecked axiom. Because stack overflow or resource exhaustion can vacuously satisfy partial-correctness contracts, always run verified artifacts live to prove progress.
  - **Release-build assertion soundness:** Never guard a soundness-critical check with `debug_assert!`; run dual-build differential tests (release vs debug-assertions-enabled) over real corpora so release builds never emit silent wrong verdicts.

## 2. AARSI Zero-Regression Model Improvement Laws

1. **Zero Distillation, Zero Benchmark Cheating:** Never distill a closed/rival model's outputs or train on any evaluation item. Enforce automated exact + 6-gram decontamination firewalls against all official evaluation suites and holdouts (`0.000%` overlap, logged in an audit JSON).
2. **Base-Reasoning Anchor Law:** Never run un-anchored full-layer SFT on a reasoning backbone. Freeze lower reasoning layers (`0..split-1`), adapt upper layers (`split..N-1`) with **exact full-vocab KL to the untouched reasoning base** on decontaminated Math, PhD Science, and Code anchors on every step.
3. **Token-Efficient Reasoning:** Keep internal reasoning dense, verified, and bounded (telegraphic Caveman style + difficulty-scaled reasoning effort) so hard benchmarks never clip `max_tokens`.
4. **Honest Reporting:** Report greedy `Pass@1` strictly separately from test-time scaling (`SPIRAL@k` majority-vote / honest self-verification). Require zero regressions across all official intelligence and agent gates before promotion.
