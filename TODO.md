# TODO — 长期原则与待办审计清单

> **关闭红线（Audit-Before-Checkoff Gate）**：任何 `[ ]` 条目均不得由执行者本人直接划掉；勾选 `[x]` 前必须指派**未参与该项具体修改的独立子智能体**（Gemini 或 Codex）核查最终产物、测试日志或实测截图，并在条目末尾附注 `[Audited by <auditor/model> | <evidence>]`。

---

## 1. 长期原则与工作流红线 (Standing Principles)

1. **语言习惯**：始终以简洁、自然的中文与用户沟通。
2. **待办关闭必须独立审计**：严禁执行者自行划掉 `[ ]` 条目；任何 `[x]` 必须附带独立子智能体的核查结论与客观证据引用。
3. **多智能体并行配额与分工**：并行上限严格为 $\le 2$ 个 Codex（GPT-6.2 Astra，思考强度不超过 `xhigh`）与 $\le 3$ 个 Gemini（Neon/Hydrogen）；**严禁将中文翻译或中文润色交给 Codex**，中文翻译仅由 Gemini 完成；**由 Codex 负责科学性、数学推导、代码、Lean 4 与 CI 事实审计**；每次实质性修改后均须重新推动各方审稿人收敛至一致。若经两轮审稿后，Codex 在第三轮终审仍未能与多轨审稿达成一致，则直接要求 Codex 针对争议的科学/数学/事实条目提交精确补丁或独立分支 PR（严禁改动中文或文风），由调度者审阅后派发 Gemini 写手/翻译子智能体按物理优先原则润色并合并，再继续多轨收敛直至 Codex 与全部审稿人一致同意发表。
4. **网页端极简高品位审美**：坚持简约优雅的学术专著视觉风格，**严禁擅自添加括号/导读类元注释**（如“（讲义式完整推导与边界图景）”“本节导读”“注：正文……”等）。
5. **中文化完整度**：正文与全部补充材料（含所有 section/subsection 标题、正文、定理/证明、图注与表格）均须译为地道中文，由 Gemini 完成，不用 Codex。
6. **全量透明开源**：完整保留并直接从 `main` 推送多智能体协作轨迹（含完整 Git 历史、`TODO.md`、`STATE.md`、`AGENTS.md`、`notes/`、`archive/`、`paper/note_to_Wei_zh.md`、`code/ty_hpc/harvest_overnight.py` 等），不再维护脱敏孤儿分支 `public-release`（仅按 `.gitignore` 常规忽略第三方 PDF 缓存 `literature/cache/` 与编译缓存）。
7. **物理优先、面向广泛读者的顶刊写作红线**：
   - **引言与学术重要性说服（对标方辰知乎回答）**：参考方辰关于论文引言的建议（`https://www.zhihu.com/question/566922845/answer/2112981167137990365`）及作者代表作 [`arXiv:2610.31541`](https://arxiv.org/abs/2610.31541)、[`arXiv:2410.18854`](https://arxiv.org/abs/2410.18854)，引言背景充分、动机鲜明，用自然语言（压低公式与数据密度）正面回应并说服广泛读者。正文需讲清文章做出了什么新东西、发现了什么新物理、是否解决了重要且广受关注的开放问题、Tambara--Yamagami 为何广受关注而绝非小众特例、无符号判据是否好用且适用面广（不过分严苛），以及对拓扑量子计算等重大方向有何潜在深远影响；
   - **正文极简核心标准**：正文只讲清最重要的核心结论，会做减法，不当实验报告或说明书。真正重要的物理结果必须能用最简单的语言向广泛物理读者讲明白，凡难以在正文中对广泛读者讲清楚、无法吸引广泛兴趣的技术细节、序参量定义、次级统计、参数清单与防御性边界，一律交由图表或下沉至讲义式补充材料；
   - **零门槛基线与李自翔对标**：默认广泛凝聚态与 QMC 理论读者（以中科院物理所李自翔研究员 `https://www.iop.cas.cn/rcjy/tpyjy/?id=4443` 的知识结构为具体对标）事先并不了解 Levin--Wen 模型、弦网或融合范畴。无论正文还是补充材料，必须先讲清为何引入这些概念及其物理图像，如非必要勿增实体，减少新记号与未铺垫缩写，逻辑循循善诱、严禁跳跃，绝不堆砌黑话吓退读者；
   - **补充材料低门槛讲义写法（对标魏忠超草稿）**：补充材料在讲述 QCA、为何二维局域 QCA/FDLU 对角化失效以及 FDLU 之外的出路时，须从“什么是 QCA”讲起，参考魏忠超草稿 `Levin_Wen_model_can_be_diagonalized_by_quantum_cellular_automata-3.pdf` 与 `2026-12-06_Wei_update.md` 的循循善诱风格，把前因后果与物理动机一步步讲透，不用堆砌数学代替讲物理；
   - **专属角色模拟审读门禁（全范围含图表）**：每次大规模写作重构后，必须指派独立子智能体扮演李自翔研究员（凝聚态与 QMC 理论视角）通读**全文、补充材料、全部图片与全部表格**，逐条指出看不懂之处并迭代修改，直至明确判定“能够轻松读懂”；
   - **自信行文、防 Codex 带偏与禁 AIGC 腔调**：正文需自信阐述物理图像与科学意义，禁止 Codex 式的过度防御弱化与括号补丁，**Codex 仅做科学性/数值/代码事实核查，严禁主导正文文风**。杜绝“不是……而是……” / `Instead of ...` / `not ... but ...`，大幅压减分号串接、冒号解释句与括号插注，禁止出现迎合作者提问的元表述，潜移默化地在正文中自然回应广泛读者的核心物理疑问，且不为了机械压字数牺牲故事感、背景铺垫与可读性。
8. **纯调度者 RSI 协作红线（Pure-Orchestrator Discipline）**：调度者（Coordinator）严格作为调度、汇总与验收把关者，**严禁亲自直接修改论文正文、补充材料、图表脚本或 `TODO.md`**。一切具体编辑、编译、测试、清理与发布操作均须并行派发给专业子智能体（$\le 3$ 个 Gemini + $\le 2$ 个 Codex 且思考强度 $\le$ `xhigh`）完成，并持续复盘协作流程痛点以迭代优化。每次结束回合等待子智能体或后台长任务时，调度者必须挂设一次性看门狗定时器（`schedule(DurationSeconds=300, TimerCondition="any")`），正常回信自动取消，超时未归即主动巡检卡死或孤儿进程，且派发任务时禁止在单条 Windows 命令中串接多个 `wsl` 调用。

---

## 2. 短期 Issue 与发布验收清单 (Active Issues)

- [x] **ISS-01** 网页中文表述全面符合中文学术习惯（无翻译腔、无 `Eq./Sec./Table/Proof.` 碎片、题名准确）。 `[Audited by Gemini Track B 87f8a95b (R5-R8 ACCEPT) & Playwright 5e78592c (PASS)]`
- [x] **ISS-02** 补充材料 Sec. I–VII 全部 7 个 section、23 个 subsection 标题及全文 100% 中文化并与英文 1-to-1 对齐。 `[Audited by Gemini Track B 87f8a95b (R5-R8 ACCEPT) | export_paper.py --check: 8+7/23 EN=ZH, main.html 483,742 chars]`
- [x] **ISS-03** 网页极简高审美重构（去除所有冗余括号/导读注释、目录与折叠栏 KaTeX 渲染、顶部 BibTeX 弹窗仅提供本论文引用条目、移动端 `390x844` 零横向溢出、流畅加载）。 `[Audited by Track B 87f8a95b, Track C 92bb2ca7 (ACCEPT) & Playwright 5e78592c (PASS, scrollWidth=375.2<=390)]`
- [x] **ISS-04** 修复公式 (2)–(3) 与定理 1 附近严重排版错位（展示公式 HTML `<` 转义），实测中英文截图无错位。 `[Audited by Playwright 5e78592c (PASS, step_12/16_shot_1.png visual check)]`
- [x] **ISS-05** 修复点击图像无法真正放大的问题（Lightbox 按视口比例真正放大 SVG，提供 `+`/`-`/`Fit` 控件）。 `[Audited by Playwright 5e78592c (PASS, final_step_41.png Fig.1 1.56x->1.95x)]`
- [x] **ISS-06** 整合远端 HPC 全部 178 组过夜算例（`xy30`、`fm24`、`fs_d3`、`fs_L6`），修复 `code/ty_hpc/analyze_results.py` 多链均值误差合成公式（$\sqrt{\sum_i s_i^2}/n$）与 `--verify` 显式校验，同步更新图 2/3 与全部中英文稿件、致魏老师说明及 `README.md`。 `[Audited by Codex xhigh task-2293 (R8 VERDICT: PRL, 178 runs, --verify<1e-7, 204 FM JSONs 32768-131072 verified)]`
- [x] **ISS-07** 修复 Codex 仓库审计（`paper/review_round4_repo.md`）列出的 HIGH/MEDIUM 工程项：`code/qca3d/sse_driver.py` 支持干净克隆按需构建并新增 CI 科学回归测试作业；`scripts/audit_manuscript.py` 修复 WSL 解码异常与全仓隐私扫描正则；`.github/workflows/lean.yml` 强制校验 69 定理索引与公理白名单；同步 `literature/bibliography.bib` 与 `paper/references.bib` 的 DOI / arXiv `primaryClass`；加固 `code/ty_hpc/harvest_overnight.py` 传输校验（同时仍排除出公开分支）。 `[Audited by Codex xhigh task-2293 (R8 VERDICT: PRL, UTF-16 PDF + /home/<user>/ + Lean dup + 33 DOIs verified)]`
- [x] **ISS-08** 全部改动落地后，重新与各方审稿人（Codex `xhigh`、Codex `low`、Gemini Track B 可读性、Track C 视觉艺术总监、Track D2 PRL 编辑、浏览器实测）完成新一轮 6 轨收敛至 `ACCEPT`/`PRL`/`PASS`。 `[Audited by Codex xhigh task-2293 (PRL), Codex low task-2252 (PRL), Track B 87f8a95b (ACCEPT), Track C 92bb2ca7 (ACCEPT), Track D2 087e4f80 (ACCEPT), Playwright 5e78592c (PASS)]`
- [x] **ISS-09** 全套验证通过（`pytest`、Lean 4 `scripts/check.sh`、`export_paper.py --check`、`audit_manuscript.py`），脱敏构建并推送 `public-release:main` 至 `YinkaiYu/tambara-yamagami-sign-free`，验证 GitHub Actions 全绿与 `https://www.yykspace.com/tambara-yamagami-sign-free/` HTTP 200。 `[Audited by Independent Release Auditor bb3d61b3 (Gemini Flash, PASS): all 4 Actions runs 47702430741/30810/30903/31004 success, 1001 public tree entries with 0 leaks, HTTP 200 live reader & Algebra.lean, local main clean + L216 Ack intact; plus pytest 92 passed (472.23s) & WSL Lean 69/69 axioms verified]`
- [x] **ISS-10** 复盘多智能体科研流程痛点并汇报已落地的 RSI 改进。 `[Audited by Independent Release Auditor bb3d61b3 (Gemini Flash, PASS): TODO.md/AGENTS.md Checkoff Gate, Codex<=2/Gemini<=3 split, & scripts/workflows persisted and ISS-01..08 checkoffs verified]`
- [x] **ISS-11** 面向无范畴论背景的广泛凝聚态/QMC 理论读者对全文与补充材料开展大规模写作重构（对标方辰引言指南 `https://www.zhihu.com/question/566922845/answer/2112981167137990365`、魏忠超草稿 `Levin_Wen_model_can_be_diagonalized_by_quantum_cellular_automata-3.pdf` / `2026-12-06_Wei_update.md` 及代表作 [`arXiv:2610.31541`](https://arxiv.org/abs/2610.31541)、[`arXiv:2410.18854`](https://arxiv.org/abs/2410.18854)）：正文聚焦核心物理发现与广泛意义、压低公式/小数密度并下沉技术细节；补充材料新增零门槛 `Sec. I.A` 物理导引（从 Kitaev 环面码与 Wigner $6j$-符号出发并配词典 `tab:S1_glossary`）、按魏忠超思路重写低门槛 QCA/FDLU 推导 `Sec. II.D`，并补齐各节物理开篇导引；通过独立扮演李自翔研究员（`https://www.iop.cas.cn/rcjy/tpyjy/?id=4443`）的全范围模拟审读门禁（正文、补充材料、全部 4 张图与全部 15 张表），完成 Gemini 可读性/编辑核查与 Codex 仅限科学事实核查，删除 `public-release` 孤儿分支并从 `main` 全量透明推送至 GitHub 及更新在线阅读器。 `[Audited by Codex xhigh R1–R5 (task-2482/2784/2883/2902/2962/3005: core theorems, 5 numerical datasets <1e-7, Fig. 1b, & main.tex verified; final 2 R5 items SM.tex:532 & main.md anchors resolved), Independent Adversarial Referee 62349dee (R6 PASS: SM.tex:532 & 0/334 missing MD anchors verified), Prof. Zi-Xiang Li Reader 7a543989 (R6 EASY_TO_READ across text+4 figs+15 tables), Gemini Track B 87f8a95b (R6 ACCEPT), & Gemini Track D2 087e4f80 (R5 ACCEPT on final main.tex/fig1) | export_paper.py --check: main.html 521,501 chars (362 IDs/764 links/0 broken), main.md 258,012 chars (191 IDs/334 links/0 broken), 8+7/24 EN=ZH, 38 cites; audit_manuscript.py: 3636/3750 APS words, 559/600 Abstract, 44 pp PDF 0 errors]`
