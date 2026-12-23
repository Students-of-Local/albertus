---
name: albertus-hillclimb
description: >
  Autonomous 10x performance, algorithm, and local LLM inference hill-climbing:
  compute theoretical ceilings first (bandwidth, FLOPs, complexity bounds), run
  noise-controlled [control, candidate, control] median benchmarks, enforce 4-level
  lossless parity, and iterate relentlessly until approaching the hardware ceiling.
---

# Albertus-Hillclimb - Ceiling-First Autonomous Optimization

Built on disciplined empirical engineering (aligned with `sybil-solutions/inference-optimisation-skill` for LLM serving and roofline profiling for general code).
For one known slow path, use `kolbe-perf` from `kolbe`.

## 1. Measure Reality & Compute Ceilings First (`THEORY.md`)

Never guess bottlenecks or trust marketing spec sheets:
- **Inventory & isolate:** Confirm no competing process shares the GPU or CPU cores (`nvidia-smi`, `flock` lock).
- **Measure real hardware:** Actual device-copy memory bandwidth (`GB/s`), large GEMM throughput (`TFLOP/s`), and clocks under sustained load.
- **Compute exact ceilings:**
  - **LLM decode (memory-bandwidth bound):** `measured_BW / (active_weight_bytes + kv_read_bytes_at_context)`. For speculative decoding, divide target bytes by mean emitted tokens per cycle and add `k * draft_bytes` (including draft LM head).
  - **LLM prefill (compute bound):** `~2 * active_params + 4 * layers * hidden * pos` FLOPs/token vs ~50% practical peak GEMM.
  - **General code:** Compute minimum bytes touched / algorithmic lower bound (`O(N log N)` vs `O(N^2)`), capture a golden reference output checksum, and profile with `cProfile` / `perf` / `samply`.

## 2. Noise-Controlled Iteration Ledger (`PLAN.md` + `ledger.jsonl`)

1. **One change per experiment** with its own config/diff.
2. **Sandwich A/B controls:** Run `[control, candidate, control]` with `>= 6` samples per run and compare medians. Accept only if the candidate beats BOTH flanking controls on the target metric with `< 3%` regression elsewhere.
3. **4-level lossless check:** Output/weights parity -> layer/function parity vs reference -> graph vs eager parity -> full end-to-end eval/test suite with zero skipped checks.
4. **Work until done:** Keep climbing (`algorithm -> memory layout -> SIMD/vectorization -> parallelism -> compiled Rust/C/CUDA/Triton kernel -> speculative/graph/KV levers`) until within reach of the theoretical ceiling or hitting a genuine user-only blocker.
5. **Multi-Corner Pareto Margin Gate (`scripts/hill.py`):** Score every candidate across all operating corners and hard limits (`python3 scripts/hill.py <atlas-or-dummy.json> <candidate-table.json>`). Require `feasible = checks_passed and min_margin >= 0` (zero regressions on any corner) and advance only when `margin` beats the noise floor `min_gain`.
6. **Full-Forcing & Fresh-Process Workload Hygiene:** Separate lazy or short-circuiting benchmark cases from full-forcing workloads so evaluator shortcuts never masquerade as throughput wins. Run fresh processes reporting both wall time and peak RSS (plus exact deterministic step/op counts where available), and pair synthetic microbenchmarks with realistic natural programs.
