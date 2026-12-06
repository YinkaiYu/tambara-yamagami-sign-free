# Collaborator Correspondence — 2026-12-06 (Zhong-Chao Wei)

- **Date**: 2026-12-06
- **From**: Zhong-Chao Wei (`zcwei@thp.uni-koeln.de`, Qingdao Binhai University) $\to$ Yin-Kai Yu (IOP CAS)
- **Context**: Follow-up on [`Levin_Wen_model_can_be_diagonalized_by_quantum_cellular_automata-3.pdf`](Levin_Wen_model_can_be_diagonalized_by_quantum_cellular_automata-3.pdf) (2026-10-16).

## Message 1 (2026-12-06)

> “汇报一下这个问题的进展：种种迹象表明Levin-Wen模型可以被QCA对角化，但是一般情况下这个对角化用的幺正矩阵的计算代价太高，而不是原先设想的那样低，所以不能用它来去除符号问题。Twisted quantum double模型的无符号问题的模拟靠的是一种可简单计算的QCA，比FDLU(intrinsic sign problem的判据)又推进了一步。寻找一种新的可有效计算的QCA是关键思路。”

## Message 2 (2026-12-06, Supplemental Clarification)

> “也就是说，局域可观测量通过QCA变换映射为新的局域可观测量，这个映射的计算量必须低，才能用这个QCA从stochastic的哈密顿量构造新的哈密顿量。FDLU是最简单的例子，而twisted quantum double模型的文章说明FDLU之外还有其他的可能，我正在思考这些可能。”

## Key Takeaways

1. **Pivot from existence to computability**: Even when a locality-preserving diagonalizer exists in an appropriate sense, its classical computational cost is generically prohibitive for practical sign-problem removal.
2. **Dual requirement for QMC construction**: A useful QCA must preserve operator locality **and** allow low-cost classical evaluation of mapped local observables so that known sign-problem-free (stoquastic) Hamiltonians can be mapped to new sign-problem-free perturbed Hamiltonians.
3. **Core question**: What new classes of efficiently computable transformations beyond FDLUs exist outside Twisted Quantum Doubles?
