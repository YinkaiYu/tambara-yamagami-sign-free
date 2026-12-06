# Collaborator Correspondence — 2026-12-26 (Zhong-Chao Wei)

- **Date**: 2026-12-26
- **From**: Zhong-Chao Wei (`zcwei@thp.uni-koeln.de`, Qingdao Binhai University) $\to$ Yin-Kai Yu (IOP CAS)
- **Context**: Follow-up on [`Levin_Wen_model_can_be_diagonalized_by_quantum_cellular_automata-3.pdf`](Levin_Wen_model_can_be_diagonalized_by_quantum_cellular_automata-3.pdf) (2026-10-16).

## Verbatim Message

> “汇报一下这个问题的进展：种种迹象表明Levin-Wen模型可以被QCA对角化，但是一般情况下这个对角化用的幺正矩阵的计算代价太高，而不是原先设想的那样低，所以不能用它来去除符号问题。Twisted quantum double模型的无符号问题的模拟靠的是一种可简单计算的QCA，比FDLU(intrinsic sign problem的判据)又推进了一步。寻找一种新的可有效计算的QCA是关键思路。”

## Key Takeaways & Open Question for Wei

1. **Pivot from existence to computability**: Even when a locality-preserving diagonalizer exists in an appropriate sense, its classical computational cost is generically prohibitive for practical sign-problem removal.
2. **Core question**: What new classes of *efficiently computable* beyond-FDLU QCAs / subspace-QCAs / dualities exist? (See [`notes/00_problem_and_landscape.md`](../notes/00_problem_and_landscape.md) and [`literature/Shackleton_2026_TQD_SPF.md`](../literature/Shackleton_2026_TQD_SPF.md).)
3. **To ask Wei**: What specific construction underlies *"种种迹象表明Levin-Wen模型可以被QCA对角化"* (e.g., constrained excitation/fusion basis, sequential circuit / MERA disentangler, or explicit operator map), and how does he measure the unitary's computational cost?
