# 给魏忠超老师的汇报与讨论提纲：超越 FDLU 的二维非阿贝尔弦网与三维 Clifford QCA 符号问题进展

**魏老师，您好！**

仔细学习了您与徐伸浩老师 2026 年 10 月 16 日的初稿（`Levin_Wen_model_can_be_diagonalized_by_quantum_cellular_automata-3.pdf`）以及您今天（12 月 6 日）发来的两条核心判断后，我们把整个问题彻底梳理了一遍，并在二维非阿贝尔弦网和三维非 FDLU Clifford QCA 两条战线上都取得了实质性突破。现将核心物理结论、已完成的计算与程序核验、随附的 PRL 论文及补充材料初稿，以及明天讨论的几项关键议题整理如下，请您审阅指正。

---

## 一、正面回应您 10.16 与 12.06 的物理直觉：全空间 QCA 边界与一般模型的指数代价墙

您在今天来信中精准指出了一个要害问题：即使存在某种意义上的局域对角化映射，一般 Levin–Wen 模型的经典计算代价往往高到无法用于实际去符号模拟；关键在于找到**既保局域性、又能低代价计算映射后可观测量**的新变换。我们的严格推导和数值审计完全印证了您的这一直觉，并把背后的数学物理机制刻画清楚了：

1. **为什么二维全空间拓扑简并的 Levin–Wen 模型不能被有界扩展度全空间 QCA 对角化成直积态**  
   对于定义在环面 $T^2$ 上、具有拓扑简并（基态投影算符秩 $\operatorname{rank}(P) > 1$）的有能隙拓扑序，Bravyi–Hastings–Michalakis 的局域不可分辨性定理表明，任何支集直径小于码距 $d_{\mathrm{code}}$ 的局域算符 $O$ 都满足 $P O P = c(O) P$。如果某个作用在全张量积空间 $\mathcal{H}_{\mathrm{full}}$ 上的幺正变换 $U$（其逆 $U^\dagger$ 扩展半径 $r < d_{\mathrm{code}}/2$）能把 $H$ 对角化到计算直积基 $\{|s\rangle\}$ 中，则映射后的基态投影 $P' = U P U^\dagger$ 在直积基中也对角且至少包含两个不同直积态 $|s\rangle \neq |t\rangle$。在两者取不同值的单个格点 $i$ 上构造投影算符 $D_i = |s_i\rangle\langle s_i|_i \otimes I_{\neq i}$，那么 $O = U^\dagger D_i U$ 的支集直径不超过 $2r < d_{\mathrm{code}}$，却同时满足 $1 = \langle s|D_i|s\rangle = c(O)$ 与 $0 = \langle t|D_i|t\rangle = c(O)$，产生矛盾。与此同时，Freedman–Hastings 定理表明二维无约束玻色子 QCA（即使允许直积辅助比特）均稳定等价于有限深度局域幺正电路（FDLU）与格点平移的复合，因此无法绕过 Smith–Golan–Ringel 与 Seo–You–Kim–Cho 的模矩阵自旋与高阶 Gauss 和禁闭判据。这也正是二维超越 FDLU 的去符号方案必须通过**约束子代数、守恒对称扇区或子空间求迹**来实现的根本原因。

2. **一般非阿贝尔模型（以 Doubled Fibonacci 为例）的本征负回路与指数代价墙**  
   我们对 Doubled Fibonacci（$\tau \otimes \tau = 1 \oplus \tau$，$d_\tau = \varphi = (1+\sqrt{5})/2$，$\mathcal{D}^2 = 2+\varphi$）做了全空间与局部基变换核验，从四个层面量化了您指出的高计算代价障碍：
   - **本征 3 步负回路**：在标准边基中，只需在一个普通六角形 $p$ 的六条外腿全部放上 $\tau$，三个允许环面态 $111111 \to 010111 \to 101011 \to 111111$ 在任意 $L \ge 3$ 的蜂窝环面上即构成闭合 3 步负回路，权重为 $-\varphi^{-6}/\mathcal{D}^6 < 0$（且求和后的 $-H$ 中同样存活）；在 $2\times 2$ 环面上也存在 $-\varphi^{-4}/\mathcal{D}^6$ 负 3-圈。由 Hen 几何相位定理，这排除了任何对角相位幺正变换 $D$，且我们证明了任意单边连续 $U(2)$ 旋转与保持顶点约束 $Q_v$ 的张量积旋转均无法消除负回路。
   - **固定激发子空间维数的 $L_k^2$ 指数增长**：在 $k$ 个激发格盘（$B_p=0$）的固定子空间中，Doubled Fibonacci 的融合树块维数按 Lucas 数平方 $\dim \mathcal{H}_{\mathbf{b}}(k) = L_k^2 \sim \varphi^{2k}$ 增长（$2\times 2$ 上为 $4, 1, 9, 16, 49$）；即使付出指数代价将固定点 $\{B_p\}$ 显式对角化，边张力算符 $P_e = |1\rangle_e\langle 1|_e$ 仍会跨块剧烈耦合，在 $2\times 2$ 环面上产生 $8{,}814$ 个非零非对角元，其中正负各占一半（$4{,}354$ 正 vs $4{,}460$ 负）。
   - **顺序 $F$-变换的非 Clifford 指数分支**：沿着 $L$ 条 $\tau$ 线做顺序 $F$-move 电路时，由于 $F_\tau^{\tau\tau\tau}$ 非 Clifford，局部投影算符 $\tilde{P}_0 = U_{\mathrm{seq}} P_0 U_{\mathrm{seq}}^\dagger$ 的非零矩阵元数按 $\Theta(\varphi^{2L})$ 爆炸（$L=14$ 时已有 $19{,}833$ 个非零元，其中 $9{,}436$ 个为负，且 $L \ge 6$ 全出现负 3-圈），与 Ising 模型固定 $\sigma$-线融合树压缩为 $2^{L/2}$ 个纯正元的 Clifford 结构形成鲜明对比；在二维顺序电路或 MERA 因果锥中，一旦弦张力打破 $B_p=1$ 守恒，显式融合前沿仍面临 $\Theta(\varphi^{\Theta(\sqrt{N})})$ 存储或带 $\approx 48\%$ 负矩阵元的稠密非单调张量收缩。
   - **科学边界的严格区分**：显式表示中的指数分支（以及一般 mapping torus 上 Fibonacci Turaev–Viro 不变量的 DQC1/\#P 复杂度背景）并不自动等价于对任意均匀张力配分函数所有潜在代数压缩方案的绝对下界。正如 Doubled Ising 在本征边基中同样存在 $-2^{-10}$ 负 4-圈和 $2\cdot 3^k + 1 + 6(-1)^k$ 块增长，却能通过后文的“非对角子空间求迹”压成多项式代价一样，Doubled Fibonacci 是否存在某种未知的非对角压缩表示仍是一个值得保留的开放问题。

---

## 二、突破一（随附 PRL 初稿）：全家族 Tambara–Yamagami 弦网的严格正号 SSE 与 TQD 环面全局边界

针对超越有限群 Twisted Quantum Double（TQD）的二维非阿贝尔弦网，我们构造了一套**不依赖 FDLU、不冻结顶点缺陷/磁通、且适用于全边希尔伯特空间和任意有限温度**的严格正号 SSE 方案，并已完成论文初稿 [main.tex](file:///c:/Users/Newton/Documents/LigroupIOP/2612_Levin-Wen/paper/main.tex)、讲义式补充材料 [supplemental.tex](file:///c:/Users/Newton/Documents/LigroupIOP/2612_Levin-Wen/paper/supplemental.tex)（已编译为 [supplemental.pdf](file:///c:/Users/Newton/Documents/LigroupIOP/2612_Levin-Wen/paper/supplemental.pdf)）与核验文献库 [references.bib](file:///c:/Users/Newton/Documents/LigroupIOP/2612_Levin-Wen/paper/references.bib)。

### 1. 核心物理机制：测量 $\mathbb{Z}_2$ 分级比特 + 非对角子空间精确求迹
对于任意有限阿贝尔群 $A$（阶数 $d = |A|$）、对称非退化双特征标 $\chi$ 与两种 Frobenius–Schur 指标 $\epsilon = \pm 1$ 构成的 Tambara–Yamagami 范畴 $\mathrm{TY}(A,\chi,\epsilon)$，模型本身在标准边基中对所有 $d > 1$ 都存在 $-2^{-10}$（Doubled Ising）或 $\omega/11664$（$\mathrm{TY}(\mathbb{Z}_3,+1)$）等 4 步负/复闭合回路，且当 $d$ 非平方数时体准粒子携带无理量子维数 $\sqrt{d}$（如 Ising 的 $\sqrt{2}$、$\mathrm{TY}(\mathbb{Z}_3)$ 的 $\sqrt{3}$），严格落在一切有限群 TQD $\mathcal{D}^\omega(G)$ 之外。

我们的解决思路不是强行在全空间做可逆对角化，而是**只测量区分阿贝尔弦与非可逆弦 $\sigma$ 的二元分级比特 $x_e \in \{0,1\}$**，把不可见的阿贝尔标签用守恒的顶点检测结果 $q_v \in \{0,1\}$ 和好格盘特征标 $\eta_p \in \widehat{A}$ 组织成正交纤维 $\mathcal{H}_{x,\eta,q}$：
- **多项式可计算纤维维数**：对于任意给定的 $x$、$\eta$ 和有限能量顶点缺陷 $q$，好格盘上的阿贝尔环算符 $B_p^a$ 在偶边空间上分解为有限群“平移 $\times$ 时钟”算符。利用顶点二元检测的傅里叶展开与连接蜂窝图生成树上的参数传播，我们证明平移-时钟核的阶数恒有上界 $|R_0| \le d^2$（与晶格尺寸 $N$ 无关），从而确定性计算任意带缺陷纤维维数 $m(x,\eta,q)$ 只需 $O(d^2 N)$ 代数操作（若群阶按二进制输入，还给出了多项式比特复杂度的 Smith 标准型算法）。
- **环面全局覆盖道恒为 $+d$ 的严格证明**：在连续时间 SSE 展开中，由于蜂窝对偶格连通性，任何闭合历史只有两类迹。若每个面都翻转偶数次，权重直接为非负整数 $m(x_0,\eta,q)$；若每个面都翻转奇数次（仅在全活跃扇区 $q=1, \eta=1$ 发生），权重为全局对合算符 $W = \prod_p T_p$ 的迹。虽然零缠绕扇区中 $W$ 确实拥有 $d(d-1)/2$ 个 $-1$ 本征值（正是本征边基负回路的根源），但通过 Drinfeld 中心 $\mathcal{Z}(\mathrm{TY})$ 中二阶分级玻色子 $b$ 的核心/经线编织计数，我们严格证明在全部四个空间缠绕扇区 $w \in H_1(T^2,\mathbb{Z}_2)$ 以及两种指标 $\epsilon = \pm 1$ 下都有
  $$\Tr_{\mathcal{H}_{x_0,1,1}}(W) = 2g_w - m_w = +d > 0.$$
- **超越 FDLU 局域性的严格判定**：在 $x=0, q=\eta=1$ 参考纤维上，一条 $a$-平移环与对偶 $\lambda$-流环（$\lambda(a)\neq 1$）不对易；构造两条相距 $O(L)$ 的平行同源环，其连通关联为 $1 - |\langle U\rangle|^2 > 0$ 且不随距离衰减，从而证明即使加入直积辅助比特，任何有界深度 FDLU 都无法在微观边基上实现这一置换表示。

### 2. 已完成的严格对标与双翼团簇算法（含待续算例说明）
- **微观算符与全空间 ED 对标**：在 $1\times 1, 1\times 2, 2\times 2$ 环面上验证了 $\mathrm{TY}(\mathbb{Z}_3,+1)$ 与 $\mathrm{SU}(2)_2$ 的 LLB / Hahn–Wolf 双重定向格盘代数（精度 $10^{-17}$–$10^{-15}$）、$\mathbb{F}_{1201}$ 精确整数迹，以及 $2\times 2$ $\mathrm{SU}(2)_2$（$531{,}441$ 态）44 阶整数矩配分函数一致（误差 $< 5.08 \times 10^{-24}$）。在全空间 $2\times 2$ Doubled Ising 上对三组有限 $K_v$、有限温度参数运行正号 SSE（每点 $4{,}718{,}592$ 条独立历史，$\langle\mathrm{sign}\rangle \equiv 1$），全部 $12$ 个热力学可观测量与全空间 ED 的偏差均在 $1.76\sigma$ 以内；在 $(\beta,h,K_v)=(0.7,0.21,0.75)$ 处纯无缺陷子空间占比仅 $p_{\mathrm{adm}} = 1.855\%$，充分说明保留有限 $K_v$ 缺陷的必要性。
- **$h > 0$ 凝聚相变与 $h < 0$ 几何阻挫团簇算法**：在全活跃扇区把 $(-1)^{x_e} = \xi_e(w) s_p s_{p'}$ 映射到对偶三角晶格自旋，并精确计入全部 $8$ 个时空扭曲边界扇区 $(w,t)$ 的权重（$(0,0,0)$ 为 $m_0/2 = d^2/2$，其余 $7$ 个为 $d/2$）。
  - 对 $h > 0$（$\mathcal{Z}(\mathrm{Ising}) \to \text{Toric Code}$），已完成 $L=6,8,12,16$（$\beta J=2L$）连续时间键团簇模拟，Binder 交叉结合 $L^{-0.83}$ 修正给出 $h_{c,+}/J = 0.10482(5)$、$\nu = 0.651(14)$、$\beta_{\mathrm{mag}}/\nu = 0.516(6)$，并用自由能阶梯法测得 $L=16, h/J=0.12$ 处的稀有非阿贝尔 $\sigma$-缠绕概率低至 $1.41(17)\times 10^{-11}$。
  - 对几何阻挫 $h < 0$，我们首先严格证明了任意有效参考分级在全部 $4$ 个缠绕扇区中都满足三角面元符号乘积 $\prod_{e \in \triangle} \xi_e(w) = +1$，由此在三角晶格上三角形分解下构筑了无冻结的 KBD/BRD 连续时间上三角形区间团簇更新（每个无切割时间区间至多对一条满足边加桥，保证零温不冻结并在全部 $8$ 个时空扭曲间满足严格细致平衡），可直接无偏研究与 $\mathcal{D}(A)$ 对称富集拓扑序（SET）共存的 $(2+1)$D XY / $\sqrt{3}\times\sqrt{3}$ 时钟相变。
- **尚未完成的 HPC 扩展算例（已在论文和补充材料中用占位符清楚标出）**：当前尚在或待在所里集群推进的大规模算例包括：(i) $L=4$（$3^{48}$ 态）全空间有限 $K_v$ 热缺陷增殖曲线与交叉温度；(ii) $d=2$ Doubled Ising 阻挫 $h < 0$ 区间团簇临界标度；(iii) $d=3$ $\mathrm{TY}(\mathbb{Z}_3,+1)$ 在 $h>0$ 与 $h<0$ 两翼的临界点及与 $d=2$ 的 $\sigma$-缠绕对比；以及(iv) PRL 正文中的正式插图 `fig1`–`fig4`。待明天和您定好主攻物理与算力分配后即可第一时间补全第二轮数值。

### 3. 配套理论边界：Shackleton TQD 环面全局和乐定理、Morita 推广与 Lean 4 形式化核验
- **TQD 环面全局和乐定理与 $E_0+1$ 破缺**：我们从 Hu–Wan–Wu 棱柱构型出发，证明环面闭合 SSE 回路 $\prod_v A_v^{c_v}$ 等价于闭三维环面 $T^3$ 上的 Dijkgraaf–Witten 不变量 $\Phi_\omega(a,b,c)$，并证明了严格充要定理：$\Phi_\omega \equiv +1 \iff \mathrm{GSD}(\mathcal{D}^\omega(G),T^2) = \mathrm{GSD}(\mathcal{D}(G),T^2)$。对 $\mathbb{Z}_2, \mathbb{Z}_3, \mathbb{Z}_4, S_3, D_4, Q_8, \mathbb{Z}_2^3$ 全部 $167$ 个三阶上同调类的穷举审计表明，所有阿贝尔子群秩 $\le 2$ 的群（含 Shackleton 文中全部 $8$ 个低秩反例及 $\mathrm{Rep}(H_8)$）均满足 $\Phi_\omega \equiv +1$；而 $\mathbb{Z}_2^3$ 的全部 $64$ 个 Type-III 扭曲类会在 $42/64$ 个空间和乐扇区（$168/512$ 个对易三元组）产生 $\Phi_\omega = -1$。更关键的是，在任一反常扇区放开单个顶点 $v_*$ 投影会产生与尺寸无关的 $E_0 + 1$ 严格本征态，使得环面上未投影的有限温度顶点基正号性在 $T>0$ 即遭破坏（如 $L=3$ 存在 $-2^{-27}$ 九步负回路），而球面 $S^2$、平凡扇区 $(1,1)$ 与 $T=0$ 投影下仍保持正号。
- **深度-3 Morita 电路 + $\tilde{U}$**：将 Lootens 等人的深度-3 Morita 局域电路与 Shackleton 的 $\tilde{U}$ 复合，可在保磁通电凝聚路径上以 $O(1)$ 代价治愈非阿贝尔群理论弦网（如 $\mathrm{Rep}(S_3)$ 与复 $6j$ 符号的扭曲模型 $\mathcal{C}(S_3,\omega_{(0,1)},\mathbb{Z}_2,1)$，消除其 $-1/10{,}368$ 本征负回路；同时 $\mathrm{Rep}(H_8)$ 既可通过 $\mathcal{D}^{\omega_{(2,0,0)}}(D_4)$ 走 Morita+$\tilde{U}$，也可直接用本文 TY 纤维求迹实现全空间有限 $K_v$ 正号模拟）。
- **独立 Lean 4 机器验证**：为杜绝符号代数疏漏，我们在 `lean/TYSignFree/` 下将核心代数定理（Hen 准则、`POP=c(O)P` 对角化禁戒定理、TY 全扇区迹 $\Tr(W)=+d$ 与无理维数分离、三上同调斜积与环面和乐充要定理、以及 $\mathbb{Z}_2^3$ Type-III 穷举计数）全部做了无额外公理的 Lean 4 机器证明。

---

## 三、突破二（第二条独立战线）：三维全空间非 FDLU 对合 Clifford QCA $\tilde{\alpha}_{3F}$

为了直接回答您今天提出的“在 FDLU 之外寻找新的可有效计算 QCA”，我们在三维空间体系中也完成了完整的理论构造与大规模程序验证（详见技术备忘 [notes/03_3d_clifford_qca_sse.md](file:///c:/Users/Newton/Documents/LigroupIOP/2612_Levin-Wen/notes/03_3d_clifford_qca_sse.md)）：

1. **为什么三维空间能打破二维张量积壁垒**：在三维空间中，Freedman–Hastings 折叠失效，存在非平凡的三维 Clifford QCA，已被 Haah 等人（及 Kwan–Long–Haah 2026）无条件证明无法用任意一般 FDLU 加格点平移实现。采用 Shirley 等人给出的严格对合代表元 $\tilde{\alpha}_{3F}$（$\tilde{\alpha}_{3F}^2 = +\mathrm{Id}$），每个单比特泡利算符都被辛 Laurent 矩阵映射为有限支集泡利词，因而在**全无约束三维自旋希尔伯特空间**上同时实现局部算符映射与 $O(1)$ 经典求值代价。
2. **两个非可积三维模型与 6,000 量子比特模拟**：我们将无符号随机横场型（stoquastic）三维模型经 $\tilde{\alpha}_{3F}$ 共轭，构造出两个物理上带有无条件 4 步 $-1$ 闭合回路（无法被任何对角相位幺正消除）的非可积三维系统：(i) 受微扰的三费米子 Walker–Wang 模型（$\mathrm{GSD}=1$，具有反常表面三费米子拓扑序）；(ii) 耦合扭曲非 CSS $\mathbb{Z}_2$ 规范-Higgs 模型（$\mathrm{GSD}=8 \to 1$ 禁闭相变，得益于 $\tilde{\alpha}_{3F}(A_v^{(Z,a)}) = A_v^{(Z,a)}$ 的顶点不动点恒等式）。在 $12$ 比特全空间 ED（最大能级差 $2.70\times 10^{-13}$）、$L=3$ 不变子代数及 $16$ 比特全空间 ED 对标（分别 $\le 0.72\sigma$ 与 $\le 0.77\sigma$）校验之后，已完成 $L=4,6,8,10$（最多 $6{,}000$ 量子比特）的并行回火 SSE 模拟，全程 $\langle\mathrm{sign}\rangle \equiv 1$，清晰刻画了纯规范极限（$\lambda_{1,c}=1.000$）与破缺 1-形式对称性非可积耦合区（$\lambda_{1,c} \approx 0.80$）的锐利一级禁闭跳变及 't Hooft 膜面积律到周长律的转变。
3. **三维费米点荷环面码（`FcBl`）的边界对比**：作为对照，我们证明点状费米子交换统计禁止任何全代数 QCA 将 `FcBl` 映射到玻色子三维环面码；因此在无 QCA 情况下，`FcBl` 仅允许对偶长度 $L$ 环面上的对角弦张力和静态边匹配（matching）跳跃保持正号，而全边费米跳跃立刻产生 4 步 $-1$ 回路并经 Chen–Kapustin 玻色化对应到动力学 Majorana 费米子。
4. **分篇推进建议**：考虑到二维非阿贝尔 TY 纤维求迹（PRL 定位）与三维 Clifford QCA（全空间 $O(1)$ 对合映射、Walker–Wang 禁闭模拟及 `FcBl` 界线）各自自成体系、物理亮点鲜明且读者群高度互补，**建议拆成两篇独立论文推进**，避免信息过载削弱各自的主线冲击力。

---

## 四、明天讨论的关键议题清单

为方便明天开会高效推进，梳理以下四项核心待定事项供讨论：

1. **作者署名、排序与单位确认**  
   目前随附初稿暂按 `Shen-Hao Xu`（天津理工大学）、`Yin-Kai Yu*`（中科院物理所）、`Zhong-Chao Wei*`（青岛滨海学院）排列。请您确认姓名拼写、单位标注、通讯作者设置以及作者排序，同时确认三维 Clifford QCA 第二篇论文的合作分工与署名安排。
2. **二维工作的主攻物理与后续集群算力分配**  
   - 在所里集群上，重点推进哪几组扩展算例：$L=4$（$3^{48}$ 态）全空间有限 $K_v$ 热力学交叉、$h < 0$ 阻挫三角晶格 $(2+1)$D XY / $\mathcal{D}(A)$ SET 临界行为、以及 $d=3$ $\mathrm{TY}(\mathbb{Z}_3,+1)$ 与 $d=2$ 的直接对比？是否有其他物理观测量（如特定弦关联或高阶交叉比）希望一并纳入？
   - `TY` 中一般非阿贝尔可观测量的可达范围边界是否需要在本篇再补充一个具体算例？
3. **论文定位与主辅文分工**  
   确认当前 PRL 五页紧凑叙事结构（正文聚焦 TY 非对角纤维求迹机制、$2\times 2$ 全空间 ED 对标、正负两翼新物理相图以及 TQD 环面全局和乐与 Fibonacci 边界；详细推导、算法细节、$167$ 类审计全表及 Lean 4 索引放入随附 26 页 Lecture-Note 风格的 Supplemental Material）是否符合您的预期。
4. **下一步成稿与投稿节奏**  
   确定补充 HPC 数据回收节点、正文四张正式插图绘制标准，以及二维非阿贝尔篇先定稿 arXiv/PRL 投稿、三维 $\tilde{\alpha}_{3F}$ 篇同步起草正文的时间表。

期待明天与您深入讨论！

---
**郁印锴**  
2026 年 12 月 6 日
