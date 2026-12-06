# Collaborator Correspondence Log — 2026-12-26

- **Date**: 2026-12-26
- **From**: Zhong-Chao Wei (`zcwei@thp.uni-koeln.de`, Qingdao Binhai University)
- **To**: Yin-Kai Yu (IOP CAS)
- **Context**: Follow-up progress report on the 2026-10-16 note [`Levin_Wen_model_can_be_diagonalized_by_quantum_cellular_automata-3.pdf`](../collaborator_notes/Levin_Wen_model_can_be_diagonalized_by_quantum_cellular_automata-3.pdf).

---

## Verbatim Message

> “汇报一下这个问题的进展：种种迹象表明Levin-Wen模型可以被QCA对角化，但是一般情况下这个对角化用的幺正矩阵的计算代价太高，而不是原先设想的那样低，所以不能用它来去除符号问题。Twisted quantum double模型的无符号问题的模拟靠的是一种可简单计算的QCA，比FDLU(intrinsic sign problem的判据)又推进了一步。寻找一种新的可有效计算的QCA是关键思路。”

---

## Structured Technical Takeaways & Actionable Follow-Ups

1. **Bottleneck Re-Diagnosis (Existence vs. Computational Cost)**:
   - The Oct 16 draft conjectured that because $A_v$ and $B_p$ are commuting local projectors, the simultaneous diagonalizing unitary $U$ would have *low* computational cost.
   - Wei's Dec 26 conclusion updates this: even if a locality-preserving diagonalizer exists in an appropriate sense, its **classical computational cost is generically prohibitive**, preventing it from serving as a practical sign-problem cure in QMC/SSE.
2. **Re-Interpreting Shackleton (PRL 136, 186503, 2026)**:
   - Wei views Shackleton's sign-problem-free simulation of Twisted Quantum Doubles (TQDs) as powered by a **simply computable QCA** going one step beyond FDLU (which defines the intrinsic sign-problem obstruction of Smith–Golan–Ringel 2020).
   - **Important Mathematical Clarification to Discuss with Wei** (see [`literature/notes/Shackleton_2026_TQD_SPF.md`](../../literature/notes/Shackleton_2026_TQD_SPF.md) and [`theory/taxonomy/QCA_and_Sign_Problem_Taxonomy.md`](../../theory/taxonomy/QCA_and_Sign_Problem_Taxonomy.md)):
     - In Shackleton (2026), the gauged SPT entangler $\tilde{U}$ is **highly non-local on the full unconstrained Hilbert space** (Appendix A), yet **diagonal in the computational basis** AND **locality-preserving on the locally flux-free gauge-invariant operator algebra**.
     - Moreover, by Freedman–Hastings (2020), every 2D QCA on an unconstrained tensor-product lattice Hilbert space is stably $\text{FDLU} \times \text{shift}$. Thus, any *genuinely beyond-FDLU* 2D transformation must act as a **subspace/algebra-restricted QCA (sQCA)**, a **non-tensor-product/categorical duality (MPO / sequential circuit)**, or live in **3D** (where non-FDLU Clifford QCAs exist!).
3. **Strategic Pivot**:
   - Core research objective shifts from *"prove arbitrary Levin-Wen can be diagonalized cheaply by QCA"* $\longrightarrow$ ***"characterize and discover new families of Efficiently Computable QCAs / generalized locality-preserving dualities (EC-QCA / EC-sQCA) beyond FDLU that yield sign-problem-free local Hamiltonians (including perturbed non-integrable regimes)."***
4. **Open Questions to Clarify with Zhong-Chao Wei**:
   - What exact construction/evidence underlies *"种种迹象表明Levin-Wen模型可以被QCA对角化"* (e.g., constrained syndrome/fusion-tree basis, sequential circuit / MERA disentangler, or operator-algebra automorphism)?
   - How does he formalize "computational cost of the unitary" (e.g., evaluating $\langle z' | U H_{\text{pert}} U^\dagger | z \rangle$ or $\langle z | U^\dagger O U | z \rangle$)?
