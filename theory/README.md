# Theory Directory Standards

This directory holds rigorous analytical derivations, taxonomies, explicit constructions, and counterexamples.

## Structure
- [`taxonomy/`](taxonomy/) — High-level conceptual classifications and theorem maps (updated via RSI as our understanding deepens).
- [`derivations/`](derivations/) — Dated or numbered technical notes (`NNN_topic_slug.md`), each self-contained with:
  1. **Epistemic Status Badge** (`[PROVEN]`, `[CONJECTURE]`, `[HYPOTHESIS]`, `[REFUTED]`) and corresponding Claim ID(s) from `docs/CLAIMS_LEDGER.md`.
  2. **Explicit Hypotheses & Conventions** (Hilbert space, lattice geometry, $F$-symbol / cocycle gauge, boundary conditions).
  3. **Clean Derivation / Proof / Counterexample** with verifiable intermediate steps.
  4. **Verification Hook** (link to `tests/` or `experiments/` script if numerically checkable).
