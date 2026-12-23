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
- **Quantifier order:** Swapping "for all" and "there exists" changes the claim. Write the order out.

## 2. AARSI training and transfer

1. Split by family before sampling. Keep paraphrases together. Never train on evaluation items or distill rival or closed models. Before training, automatically check exact and six-gram matches against every official suite and holdout. Log measured overlap in JSON and block training on any match.
2. For supervised fine-tuning, freeze lower reasoning layers. Adapt upper layers with exact full-vocabulary KL to the untouched base on clean math, advanced science and code anchors every step.
3. Freeze tasks, seeds, tools, decoding and retry limits. Match adaptive and uniform budgets. Bound generation and count truncations. When randomizing credit, fix eligible decisions, protected states and update size. Check drift after rounding.
4. Reload the export cold. Compare with the untreated base, parent and uniform model on unseen pairs where one fact changes the answer. Independently verify artifacts, identities, splits, budgets and grades.
5. Run `python3 scripts/transfer.py manifest.json rows.json` from the suite root. See `--help` for fields. Separate greedy and sampled first and eventual successes. Reject any lost success or higher policy or executed cost per trial. A new pair must pass both sides across all sampled seeds after retries when no reference did. Require zero regressions on all official intelligence and agent gates before promotion.
