# Automated Physics & Math Verification Suite (`tests/`)

Unlike generic software tests, this suite enforces **mathematical and physical invariants** so no sign error, gauge bug, or AI hallucination can survive silently.

## Mandatory Invariant Categories
1. **Categorical & Algebraic Identities**:
   - Pentagon equation for every UFC $F$-symbol table (residual $< 10^{-13}$).
   - 3-cocycle condition for every finite-group TQD cocycle $\omega$.
   - Unitarity of $F$-matrices and QCA/duality operators ($U^\dagger U = I$).
2. **Microscopic Hamiltonian Invariants**:
   - Hermiticity ($B_p^\dagger = B_p$), idempotency ($B_p^2 = B_p$), and mutual commutation ($[B_p, B_{p'}] = 0$, $[A_v, B_p] = 0$) to machine precision ($< 10^{-14}$).
   - Exact degeneracy spectra on small tori matched against Vidal (2022) / Ritz-Zwilling et al. (2024).
3. **Sign-Problem & QCA Checks**:
   - Independent verification of `C-006` (Fibonacci negative 3-step loop $a \to b \to c \to a$).
   - Exact phase cancellation ($+1$) on all closed SSE loops in Shackleton's Double Semion / TQD sectors.
   - Locality radius check for any candidate EC-QCA / EC-sQCA on small lattices.

Run with:
```powershell
uv run pytest
```
