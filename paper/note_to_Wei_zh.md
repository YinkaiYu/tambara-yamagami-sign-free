我昨天把这个问题交给我的 AI 们研究了一下，它们写了个 note，我还没完全看懂，但大概的结论是：

在二维情况，完整希尔伯特空间里局域的 QCA 都等价于 FDLU 加平移，找不到 FDLU 之外的可能（这是 Hastings 文章的结论；AI 在补充材料 Sec. II.D 证明了局域 QCA 无法在环面上对角化 Levin–Wen 固定点）。

twisted quantum double 那篇文章做的是子空间里的非局域相位变换，因为只改对角相位所以计算代价很低，但只限于量子维数为整数的有限群模型，在环面有限温下某些情况也还会出符号问题（见补充材料 Sec. II.D、V）。

关于超出 FDLU 的新思路，AI 在这个 note 里提出了一套 partial-trace QMC 方案，可以无符号问题、低计算量地模拟 doubled Ising 等一大类非阿贝尔弦网模型（包括量子维数为无理数、远超出 twisted quantum double 范围的模型），算了有限温完整希尔伯特空间的热力学和量子相变。
