# TODO — 长期原则与待办审计清单

> **维护规则**：本文件仅在本地研究分支维护（**严禁**进入 `public-release` 公开分支）。
> **关闭红线（Audit-Before-Checkoff Gate）**：任何 `[ ]` 条目均不得由执行者本人直接划掉；勾选 `[x]` 前必须指派**未参与该项具体修改的独立子智能体**（Gemini 或 Codex）核查最终产物、测试日志或实测截图，并在条目末尾附注 `[Audited by <auditor/model> | <evidence>]`。

---

## 1. 长期原则与工作流红线 (Standing Principles)

1. **语言习惯**：始终以简洁、自然的中文与用户沟通。
2. **待办关闭必须独立审计**：严禁执行者自行划掉 `[ ]` 条目；任何 `[x]` 必须附带独立子智能体的核查结论与客观证据引用。
3. **多智能体并行配额与分工**：并行上限严格为 $\le 2$ 个 Codex（GPT-6.2 Astra，思考强度不超过 `xhigh`）与 $\le 3$ 个 Gemini（Neon/Hydrogen）；**严禁将中文翻译或中文润色交给 Codex**，中文翻译仅由 Gemini 完成；**继续由 Codex 负责科学性、数学推导、代码、Lean 4、CI 与隐私审计**；每次实质性修改后均须重新推动各方审稿人收敛至一致。
4. **网页端极简高品位审美**：坚持简约优雅的学术专著视觉风格，**严禁擅自添加括号/导读类元注释**（如“（讲义式完整推导与边界图景）”“本节导读”“注：正文……”等）。
5. **双语、署名与期刊篇幅规范**：
   - 论文中文题名固定为 **`Tambara–Yamagami 弦网是无符号问题的`**；
   - 正文及全部补充材料（含所有 section/subsection 标题、正文、定理/引理/命题/推论、证明、图注与表格）100% 译为地道学术中文，杜绝英文碎片与翻译腔；
   - `paper/main.tex` 的 `Acknowledgments`（第 212 行）必须逐字保留不变；
   - 英文正文严格控制在 PRL 5 页、$\le 3750$ APS 词、摘要 $\le 600$ 字符以内。
6. **公开仓库隐私红线**：`public-release` 孤儿分支必须剔除 `TODO.md`、`STATE.md`、`AGENTS.md`、`notes/`、`archive/`、`paper/note_to_Wei_zh.md`、`paper/review_*.md`、`code/ty_hpc/harvest_overnight.py` 及全部忽略构建产物，保证零本地路径、零集群账号/别名与零内部文档泄漏。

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
