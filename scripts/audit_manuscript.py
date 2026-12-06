#!/usr/bin/env python3
"""Mechanical RSI pre-flight audit for the manuscript, figures, and deterministic data.

Checks:
1. Deterministic data single-source-of-truth verification via `code/ty_hpc/analyze_results.py --verify`.
2. Native PDF MediaBox widths for Figs. 1-4 (7.06 in two-col Fig. 1; 3.40 in single-col Figs. 2-4).
3. LaTeX build log (`paper/main.log`), BibTeX log (`paper/main.blg`), `paper/main.tex` forbidden-pattern
   and notation checks, and APS PRL word-equivalent budget (<= 3,750).
"""

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PAPER_DIR = ROOT / "paper"
FIG_DIR = PAPER_DIR / "figures"

MEDIABOX_SPECS: list[tuple[str, float, float, str]] = [
    ("fig1_schematic.pdf", 500.0, 514.0, "two-column (7.06 in ~ 508.3 pt)"),
    ("fig2_fullspace.pdf", 240.0, 250.0, "single-column (3.40 in ~ 244.8 pt)"),
    ("fig3_transitions.pdf", 240.0, 250.0, "single-column (3.40 in ~ 244.8 pt)"),
    ("fig4_boundaries.pdf", 240.0, 250.0, "single-column (3.40 in ~ 244.8 pt)"),
]

FORBIDDEN_ALL: list[tuple[str, str]] = [
    (r"HPC_PENDING", "unfinished placeholder HPC_PENDING"),
    (r"\bfiber rank\b", "jargon 'fiber rank'"),
    (r"B_p\^\{\\mathrm\{ab\}\}", "undefined/unexplained B_p^{ab}"),
    (r"without freezing", "forbidden phrase 'without freezing'"),
    (r"/mnt/[a-z]/Users/", "local Windows/WSL user path leak"),
    (r"C:\\\\Users\\\\", "local Windows user path leak"),
]

FORBIDDEN_MAIN_ONLY: list[tuple[str, str]] = [
    (r"K\s*>\s*\|h\|\s*-\s*J/2", "refuted converse threshold K > |h|-J/2 in main text"),
    (r"\|h\|\s*>\s*K\s*\+\s*J/2", "symmetric |h| > K + J/2 preemption bound (must be strictly negative h < -(K + J/2))"),
]


def _find_python() -> str:
    venv_win = ROOT / "code" / ".venv" / "Scripts" / "python.exe"
    if venv_win.exists():
        return str(venv_win)
    venv_nix = ROOT / "code" / ".venv" / "bin" / "python"
    if venv_nix.exists():
        return str(venv_nix)
    return sys.executable


def check_data_verification() -> list[str]:
    script = ROOT / "code" / "ty_hpc" / "analyze_results.py"
    if not script.exists():
        return [f"[FAIL] Missing deterministic analysis script: {script}"]
    py = _find_python()
    proc = subprocess.run(
        [py, str(script), "--verify"],
        cwd=str(ROOT),
        capture_output=True,
        text=True,
    )
    if proc.returncode != 0:
        return [
            f"[FAIL] analyze_results.py --verify exited {proc.returncode}:\n{proc.stdout}\n{proc.stderr}"
        ]
    return []


def _extract_mediabox_wh(pdf_path: Path) -> tuple[float, float] | None:
    data = pdf_path.read_bytes()
    matches = re.findall(
        rb"/MediaBox\s*\[\s*([+-]?\d+(?:\.\d+)?)\s+([+-]?\d+(?:\.\d+)?)\s+([+-]?\d+(?:\.\d+)?)\s+([+-]?\d+(?:\.\d+)?)\s*\]",
        data,
    )
    if not matches:
        return None
    # Pick the largest box if multiple Page/Pages objects exist; typically identical on 1-page figures.
    best_w, best_h = 0.0, 0.0
    for x0, y0, x1, y1 in matches:
        w = float(x1) - float(x0)
        h = float(y1) - float(y0)
        if w > best_w:
            best_w, best_h = w, h
    return best_w, best_h


def check_figures() -> tuple[list[str], list[tuple[str, float, float]]]:
    errors: list[str] = []
    dims: list[tuple[str, float, float]] = []
    for fname, lo, hi, desc in MEDIABOX_SPECS:
        path = FIG_DIR / fname
        if not path.exists():
            errors.append(f"[FAIL] Missing figure PDF: {path}")
            continue
        wh = _extract_mediabox_wh(path)
        if wh is None:
            errors.append(f"[FAIL] Could not parse /MediaBox in {path}")
            continue
        w, h = wh
        dims.append((fname, w, h))
        if not (lo <= w <= hi):
            errors.append(
                f"[FAIL] {fname} width={w:.2f} pt is outside [{lo:.0f}, {hi:.0f}] pt ({desc})"
            )
    return errors, dims


def _strip_tex_comments(tex: str) -> str:
    lines: list[str] = []
    for line in tex.splitlines():
        # Strip unescaped % comments
        cleaned = re.sub(r"(?<!\\)%.*$", "", line)
        lines.append(cleaned)
    return "\n".join(lines)


def _extract_main_body_for_wc(tex: str) -> str:
    # Restrict to \begin{document} ... \begin{acknowledgments} or \bibliography or \end{document}
    m_start = re.search(r"\\begin\{document\}", tex)
    body = tex[m_start.end() :] if m_start else tex
    for end_pat in (
        r"\\runinsection\{Acknowledgments\}",
        r"\\begin\{acknowledgments\}",
        r"\\bibliography\{",
        r"\\end\{document\}",
    ):
        m_end = re.search(end_pat, body)
        if m_end:
            body = body[: m_end.start()]
    # Remove frontmatter \title, \author, \affiliation, \email, \date, abstract, \maketitle
    body = re.sub(r"\\title\*?\{.*?\}", " ", body, flags=re.S)
    body = re.sub(r"\\author\{.*?\}", " ", body, flags=re.S)
    body = re.sub(r"\\affiliation\{.*?\}", " ", body, flags=re.S)
    body = re.sub(r"\\email\{.*?\}", " ", body, flags=re.S)
    body = re.sub(r"\\date\{.*?\}", " ", body, flags=re.S)
    body = re.sub(r"\\begin\{abstract\}.*?\\end\{abstract\}", " ", body, flags=re.S)
    return body


def estimate_aps_word_equivalents(tex: str, fig_dims: list[tuple[str, float, float]]) -> dict[str, int]:
    body = _strip_tex_comments(_extract_main_body_for_wc(tex))

    # Count display equations (16 words per row, approximate)
    eq_words = 0
    for env in ("equation", "equation*", "align", "align*", "multline", "multline*"):
        pattern = re.compile(rf"\\begin\{{{re.escape(env)}\}}(.*?)\\end\{{{re.escape(env)}\}}", re.S)
        for m in pattern.finditer(body):
            content = m.group(1)
            rows = 1 + content.count(r"\\")
            eq_words += 16 * rows
        body = pattern.sub(" ", body)

    # Also handle \[ ... \]
    bracket_eq = re.compile(r"\\\[(.*?)\\\]", re.S)
    for m in bracket_eq.finditer(body):
        rows = 1 + m.group(1).count(r"\\")
        eq_words += 16 * rows
    body = bracket_eq.sub(" ", body)

    # Extract captions separately (counted in prose word count in APS guidelines)
    # Remove LaTeX commands while keeping text arguments for common formatting macros
    text = body
    text = re.sub(r"\\(includegraphics|label|ref|eqref|cite|nocite|bibliographystyle|input)(\[[^\]]*\])?\{[^}]*\}", " ", text)
    text = re.sub(r"\\begin\{[^}]+\}(\[[^\]]*\])?|\\end\{[^}]+\}", " ", text)
    text = re.sub(r"\$[^$]+\$", " ", text)
    text = re.sub(r"\\[a-zA-Z]+\*?(\[[^\]]*\])?", " ", text)
    text = re.sub(r"[{}\[\]~&]", " ", text)
    prose_words = len(re.findall(r"[A-Za-z0-9]+(?:[-'][A-Za-z0-9]+)*", text))

    # Prefer official texcount (on native PATH or via WSL) for exact APS PRL word count (body + captions)
    try:
        import shutil

        texcount_bin = shutil.which("texcount")
        if texcount_bin:
            proc = subprocess.run(
                [texcount_bin, "-brief", "-q", "main.tex"],
                cwd=str(PAPER_DIR),
                capture_output=True,
                text=True,
                timeout=10,
            )
        else:
            wsl_paper = subprocess.run(
                ["wsl", "wslpath", "-a", str(PAPER_DIR)],
                capture_output=True,
                text=True,
                timeout=5,
            ).stdout.strip()
            proc = subprocess.run(
                [
                    "wsl",
                    "bash",
                    "-lc",
                    f'export PATH="$HOME/texlive/2026/bin/x86_64-linux:$PATH"; cd "{wsl_paper}" && texcount -brief -q main.tex',
                ],
                capture_output=True,
                text=True,
                timeout=10,
            )
        m_tc = re.search(r"(\d+)\+(\d+)\+(\d+)", proc.stdout)
        if proc.returncode == 0 and m_tc:
            # Subtract Abstract + Acknowledgments + Data availability words (excluded by APS PRL)
            excluded = 0
            stripped_full = _strip_tex_comments(tex)
            for pat in (
                r"\\begin\{abstract\}(.*?)\\end\{abstract\}",
                r"\\runinsection\{Acknowledgments\}(.*?)\\bibliography\{",
            ):
                mm = re.search(pat, stripped_full, flags=re.S)
                if mm:
                    cleaned = re.sub(r"\\url\{[^}]*\}", " URL ", mm.group(1))
                    cleaned = re.sub(r"\\[a-zA-Z]+\*?", " ", cleaned)
                    excluded += len(re.findall(r"[A-Za-z0-9]+(?:[-'][A-Za-z0-9]+)*", cleaned))
            prose_words = max(0, int(m_tc.group(1)) + int(m_tc.group(2)) + int(m_tc.group(3)) - excluded)
    except Exception:
        pass

    # Only count figures included in paper/main.tex via \includegraphics
    included_stems = set(re.findall(r"\\includegraphics(?:\[[^\]]*\])?\{(?:figures/)?([^}./]+)(?:\.[^}]+)?\}", body))
    fig_words = 0
    for fname, w, h in fig_dims:
        stem = Path(fname).stem
        if stem not in included_stems or h <= 0 or w <= 0:
            continue
        aspect = w / h
        if w > 300.0:  # two-column
            fig_words += int(round(300.0 / (0.5 * aspect) + 40.0))
        else:
            fig_words += int(round(150.0 / aspect + 20.0))

    # APS PRL Abstract character count check (<= 600 characters plain text)
    m_abs = re.search(r"\\begin\{abstract\}(.*?)\\end\{abstract\}", _strip_tex_comments(tex), flags=re.S)
    abs_chars = 0
    if m_abs:
        abs_clean = m_abs.group(1)
        abs_clean = re.sub(r"\\(mathrm|mathcal|mathbb|text)\{([^}]*)\}", r"\2", abs_clean)
        abs_clean = re.sub(r"\\[a-zA-Z]+", "", abs_clean)
        abs_clean = re.sub(r"[${}]", "", abs_clean)
        abs_clean = re.sub(r"\s+", " ", abs_clean).strip()
        abs_chars = len(abs_clean)

    return {
        "prose_words": prose_words,
        "equation_words": eq_words,
        "figure_words": fig_words,
        "total_words": prose_words + eq_words + fig_words,
        "abstract_chars": abs_chars,
    }


def check_tex_and_logs(fig_dims: list[tuple[str, float, float]]) -> tuple[list[str], list[str], dict[str, int]]:
    errors: list[str] = []
    warnings: list[str] = []

    main_tex_path = PAPER_DIR / "main.tex"
    sm_tex_path = PAPER_DIR / "SM.tex"
    log_path = PAPER_DIR / "main.log"
    blg_path = PAPER_DIR / "main.blg"

    if not main_tex_path.exists():
        errors.append(f"[FAIL] Missing {main_tex_path}")
        return errors, warnings, {}

    main_tex = main_tex_path.read_text(encoding="utf-8")
    sm_tex = sm_tex_path.read_text(encoding="utf-8") if sm_tex_path.exists() else ""

    for target_name, content in (("paper/main.tex", main_tex), ("paper/SM.tex", sm_tex)):
        if not content:
            continue
        pats = FORBIDDEN_ALL + (FORBIDDEN_MAIN_ONLY if target_name == "paper/main.tex" else [])
        for pat, desc in pats:
            for m in re.finditer(pat, content):
                line_no = content[: m.start()].count("\n") + 1
                errors.append(f"[FAIL] {target_name}:{line_no} matched forbidden pattern ({desc}): {m.group(0)!r}")

    if not log_path.exists():
        errors.append(f"[FAIL] Missing LaTeX log: {log_path}")
    else:
        log_text = log_path.read_text(encoding="utf-8", errors="replace")
        for line in log_text.splitlines():
            if line.startswith("! "):
                errors.append(f"[FAIL] main.log LaTeX error: {line}")
            elif "LaTeX Warning: Reference" in line and "undefined" in line:
                errors.append(f"[FAIL] main.log undefined reference: {line}")
            elif "LaTeX Warning: Citation" in line and "undefined" in line:
                errors.append(f"[FAIL] main.log undefined citation: {line}")
            elif "Overfull \\hbox" in line:
                m_pt = re.search(r"\((\d+(?:\.\d+)?)pt too wide\)", line)
                if m_pt and float(m_pt.group(1)) >= 2.0:
                    errors.append(f"[FAIL] main.log significant Overfull \\hbox: {line}")
                else:
                    warnings.append(f"[WARN] main.log minor Overfull \\hbox: {line}")
            elif "Underfull \\hbox" in line:
                m_bad = re.search(r"badness\s+(\d+)", line)
                if m_bad and int(m_bad.group(1)) >= 5000:
                    errors.append(f"[FAIL] main.log severe Underfull \\hbox (badness >= 5000): {line}")

    if not blg_path.exists():
        errors.append(f"[FAIL] Missing BibTeX log: {blg_path}")
    else:
        blg_text = blg_path.read_text(encoding="utf-8", errors="replace")
        for line in blg_text.splitlines():
            if line.startswith("Warning--") and "jnrlst" not in line and "REVTEX 4.2" not in line:
                errors.append(f"[FAIL] main.blg BibTeX warning: {line}")
            if "error message" in line.lower() and not line.strip().startswith("(There"):
                errors.append(f"[FAIL] main.blg BibTeX error: {line}")

    wc = estimate_aps_word_equivalents(main_tex, fig_dims)
    if wc["total_words"] > 3750:
        errors.append(
            f"[FAIL] Estimated APS PRL word equivalents = {wc['total_words']} > 3750 "
            f"(prose={wc['prose_words']}, eq={wc['equation_words']}, fig={wc['figure_words']})"
        )
    if wc["abstract_chars"] > 600:
        errors.append(f"[FAIL] Abstract length = {wc['abstract_chars']} chars > 600 PRL limit")

    return errors, warnings, wc


def main() -> int:
    parser = argparse.ArgumentParser(description="Run mechanical pre-flight manuscript & figure audit.")
    parser.add_argument("--skip-data", action="store_true", help="Skip analyze_results.py --verify")
    args = parser.parse_args()

    all_errors: list[str] = []
    if not args.skip_data:
        all_errors.extend(check_data_verification())

    fig_errors, fig_dims = check_figures()
    all_errors.extend(fig_errors)

    tex_errors, tex_warnings, wc = check_tex_and_logs(fig_dims)
    all_errors.extend(tex_errors)

    print("=== Manuscript Mechanical Audit ===")
    for fname, w, h in fig_dims:
        print(f"  Figure {fname}: {w:.2f} x {h:.2f} pt ({w/72.0:.2f} x {h/72.0:.2f} in)")
    if wc:
        print(
            f"  APS PRL word estimate: {wc['total_words']} / 3750 "
            f"(prose={wc['prose_words']}, eq={wc['equation_words']}, fig={wc['figure_words']}, "
            f"abstract_chars={wc['abstract_chars']} / 600)"
        )
    for w in tex_warnings:
        print(w)

    if all_errors:
        print("\nAUDIT FAILED:")
        for err in all_errors:
            print(" ", err)
        return 1

    print("\nAUDIT PASSED: all mechanical RSI gates green.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
