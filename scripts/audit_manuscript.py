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
import os
import re
import shutil
import subprocess
import sys
import zlib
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
    (r"(?i)c:[\\/]+users[\\/]+", "local Windows user path leak"),
    (r"/home/[A-Za-z0-9_.-]+/", "local/cluster /home/<user>/ path leak"),
    (r"(?i)/users/[A-Za-z0-9_.-]+/", "macOS /Users/<user>/ path leak"),
    (r"\bzxli_1\b", "cluster username leak"),
    (r"\biopcas\b", "cluster alias leak"),
    (r"(?i)[\\/]newton[\\/]", "local username path leak"),
]

FORBIDDEN_MAIN_ONLY: list[tuple[str, str]] = [
    (r"K\s*>\s*\|h\|\s*-\s*J/2", "refuted converse threshold K > |h|-J/2 in main text"),
    (r"\|h\|\s*>\s*K\s*\+\s*J/2", "symmetric |h| > K + J/2 preemption bound (must be strictly negative h < -(K + J/2))"),
]


def _find_python() -> str:
    if os.name == "nt":
        venv_py = ROOT / "code" / ".venv" / "Scripts" / "python.exe"
    else:
        venv_py = ROOT / "code" / ".venv" / "bin" / "python"
    if venv_py.exists():
        return str(venv_py)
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
        encoding="utf-8",
        errors="replace",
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


def estimate_aps_word_equivalents(tex: str, fig_dims: list[tuple[str, float, float]]) -> dict[str, int | str]:
    raw_body = _strip_tex_comments(_extract_main_body_for_wc(tex))

    # Determine figure spans directly from TeX environments (figure* vs figure) when available.
    two_col_stems: set[str] = set()
    one_col_stems: set[str] = set()
    for is_star, pat in ((True, r"\\begin\{figure\*\}(.*?)\\end\{figure\*\}"), (False, r"\\begin\{figure\}(.*?)\\end\{figure\}")):
        for fm in re.finditer(pat, raw_body, re.S):
            for stem in re.findall(r"\\includegraphics(?:\[[^\]]*\])?\{(?:figures/)?([^}./]+)(?:\.[^}]+)?\}", fm.group(1)):
                (two_col_stems if is_star else one_col_stems).add(stem)

    # Track widetext spans so double-column equations are weighted at 32 words/row instead of 16.
    eq_words = 0
    wide_blocks: list[str] = []
    def _collect_wide(m: re.Match[str]) -> str:
        wide_blocks.append(m.group(1))
        return " "
    body = re.sub(r"\\begin\{widetext\}(.*?)\\end\{widetext\}", _collect_wide, raw_body, flags=re.S)

    def _count_eqs(chunk: str, per_row: int) -> str:
        nonlocal eq_words
        for env in ("equation", "equation*", "align", "align*", "multline", "multline*"):
            pattern = re.compile(rf"\\begin\{{{re.escape(env)}\}}(.*?)\\end\{{{re.escape(env)}\}}", re.S)
            for m in pattern.finditer(chunk):
                eq_words += per_row * (1 + m.group(1).count(r"\\"))
            chunk = pattern.sub(" ", chunk)
        bracket_eq = re.compile(r"\\\[(.*?)\\\]", re.S)
        for m in bracket_eq.finditer(chunk):
            eq_words += per_row * (1 + m.group(1).count(r"\\"))
        return bracket_eq.sub(" ", chunk)

    body = _count_eqs(body, 16)
    wide_stripped = [_count_eqs(wb, 32) for wb in wide_blocks]
    body_all = body + (" " + " ".join(wide_stripped) if wide_stripped else "")

    # Table word equivalents per APS PRL guidelines: 13 + 6.5*rows (1-col) or 26 + 13*rows (2-col).
    table_words = 0
    for is_star, tpat in ((True, r"\\begin\{table\*\}(.*?)\\end\{table\*\}"), (False, r"\\begin\{table\}(.*?)\\end\{table\}")):
        def _count_table(tm: re.Match[str]) -> str:
            nonlocal table_words
            inner = tm.group(1)
            m_tab = re.search(r"\\begin\{tabular\}(.*?)\\end\{tabular\}", inner, re.S)
            rows = max(1, m_tab.group(1).count(r"\\")) if m_tab else 1
            table_words += int(round((26.0 + 13.0 * rows) if is_star else (13.0 + 6.5 * rows)))
            return " "
        body_all = re.sub(tpat, _count_table, body_all, flags=re.S)

    # Extract captions separately (counted in prose word count in APS guidelines)
    # Remove LaTeX commands while keeping text arguments for common formatting macros
    text = body_all
    text = re.sub(r"\\(includegraphics|label|ref|eqref|cite|nocite|bibliographystyle|input)(\[[^\]]*\])?\{[^}]*\}", " ", text)
    text = re.sub(r"\\begin\{[^}]+\}(\[[^\]]*\])?|\\end\{[^}]+\}", " ", text)
    text = re.sub(r"\$[^$]+\$", " ", text)
    text = re.sub(r"\\[a-zA-Z]+\*?(\[[^\]]*\])?", " ", text)
    text = re.sub(r"[{}\[\]~&]", " ", text)
    prose_words = len(re.findall(r"[A-Za-z0-9]+(?:[-'][A-Za-z0-9]+)*", text))
    counting_backend = "regex_fallback"

    # Prefer official texcount (on native PATH or via WSL on Windows) for exact APS PRL word count (body + captions)
    try:
        texcount_bin = shutil.which("texcount")
        proc = None
        if texcount_bin:
            proc = subprocess.run(
                [texcount_bin, "-brief", "-q", "main.tex"],
                cwd=str(PAPER_DIR),
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=10,
            )
        elif os.name == "nt" and shutil.which("wsl"):
            proc = subprocess.run(
                [
                    "wsl",
                    "bash",
                    "-lc",
                    'export PATH="$HOME/texlive/2026/bin/x86_64-linux:$PATH"; texcount -brief -q main.tex',
                ],
                cwd=str(PAPER_DIR),
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=10,
            )
        m_tc = re.search(r"(\d+)\+(\d+)\+(\d+)", proc.stdout) if proc else None
        if proc and proc.returncode == 0 and m_tc:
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
            counting_backend = "texcount"
    except Exception:
        pass

    # Only count figures included in paper/main.tex via \includegraphics
    included_stems = two_col_stems | one_col_stems | set(
        re.findall(r"\\includegraphics(?:\[[^\]]*\])?\{(?:figures/)?([^}./]+)(?:\.[^}]+)?\}", raw_body)
    )
    fig_words = 0
    for fname, w, h in fig_dims:
        stem = Path(fname).stem
        if stem not in included_stems or h <= 0 or w <= 0:
            continue
        aspect = w / h
        is_two_col = (stem in two_col_stems) or (stem not in one_col_stems and w > 300.0)
        if is_two_col:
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
        "table_words": table_words,
        "figure_words": fig_words,
        "total_words": prose_words + eq_words + table_words + fig_words,
        "abstract_chars": abs_chars,
        "counting_backend": counting_backend,
    }


def _unescape_pdf_literal(raw: bytes) -> bytes:
    """Decode PDF literal string escapes into raw string bytes."""
    out = bytearray()
    i = 0
    n = len(raw)
    escapes = {ord("n"): 10, ord("r"): 13, ord("t"): 9, ord("b"): 8, ord("f"): 12}
    while i < n:
        b = raw[i]
        if b == 92 and i + 1 < n:  # backslash
            nxt = raw[i + 1]
            if 48 <= nxt <= 55:  # octal \ddd
                j = i + 1
                while j < n and j < i + 4 and 48 <= raw[j] <= 55:
                    j += 1
                out.append(int(raw[i + 1 : j].decode("ascii"), 8) & 0xFF)
                i = j
                continue
            if nxt in (10, 13):  # line continuation
                i += 3 if (nxt == 13 and i + 2 < n and raw[i + 2] == 10) else 2
                continue
            out.append(escapes.get(nxt, nxt))
            i += 2
            continue
        out.append(b)
        i += 1
    return bytes(out)


def _decode_pdf_bytes(data: bytes) -> str:
    """Decode PDF string bytes, handling UTF-16 BOMs and latin-1 text."""
    if data.startswith(b"\xfe\xff"):
        return data[2:].decode("utf-16-be", errors="ignore")
    if data.startswith(b"\xff\xfe"):
        return data[2:].decode("utf-16-le", errors="ignore")
    return data.decode("latin-1", errors="ignore")


def _iter_pdf_literals(buf: bytes) -> list[bytes]:
    """Extract balanced PDF literal string payloads `( ... )`, allowing nested parens and escapes."""
    literals: list[bytes] = []
    n = len(buf)
    i = 0
    while i < n:
        pos = buf.find(b"(", i)
        if pos == -1:
            break
        depth = 1
        j = pos + 1
        limit = min(n, pos + 65536)
        while j < limit and depth > 0:
            b = buf[j]
            if b == 92:  # backslash escape inside PDF literal
                j += 2
                continue
            if b == 40:  # '('
                depth += 1
            elif b == 41:  # ')'
                depth -= 1
                if depth == 0:
                    break
            j += 1
        if depth == 0:
            literals.append(buf[pos + 1 : j])
            i = j + 1
        else:
            i = pos + 1
    return literals


def _extract_pdf_text(raw_pdf: bytes) -> str:
    """Extract searchable text from raw PDF bytes, zlib streams, literals, and UTF-16 annotations."""
    buffers = [raw_pdf]
    for m_stream in re.finditer(rb"stream(?:\r\n|\n|\r)(.*?)endstream", raw_pdf, re.S):
        try:
            buffers.append(zlib.decompress(m_stream.group(1)))
        except zlib.error:
            pass
    chunks: list[str] = []
    for buf in buffers:
        chunks.append(buf.decode("latin-1", errors="ignore"))
        chunks.append(buf.decode("utf-16-be", errors="ignore"))
        chunks.append(buf[1:].decode("utf-16-be", errors="ignore"))
        chunks.append(buf.decode("utf-16-le", errors="ignore"))
        chunks.append(buf[1:].decode("utf-16-le", errors="ignore"))
        for lit in _iter_pdf_literals(buf):
            chunks.append(_decode_pdf_bytes(_unescape_pdf_literal(lit)))
        for hx in re.findall(rb"<([0-9A-Fa-f\s]+)>", buf):
            cleaned = re.sub(rb"\s+", b"", hx)
            if len(cleaned) % 2:
                cleaned += b"0"
            chunks.append(_decode_pdf_bytes(bytes.fromhex(cleaned.decode("ascii"))))
    return "\n".join(chunks)


def scan_tracked_privacy(include_untracked: bool = False) -> list[str]:
    """Scan git-tracked (and optionally untracked non-ignored) files for local user paths or cluster details."""
    errors: list[str] = []
    cmd = ["git", "ls-files", "-z"] if not include_untracked else ["git", "ls-files", "-z", "-c", "-o", "--exclude-standard"]
    proc = subprocess.run(
        cmd,
        cwd=str(ROOT),
        capture_output=True,
    )
    if proc.returncode != 0:
        return ["[FAIL] Unable to list files with git ls-files."]
    for raw_rel in proc.stdout.split(b"\x00"):
        if not raw_rel:
            continue
        rel = raw_rel.decode("utf-8", errors="replace")
        if rel == "scripts/audit_manuscript.py":
            continue
        fpath = ROOT / rel
        if not fpath.is_file() or fpath.suffix.lower() in {".png", ".jpg", ".exe"}:
            continue
        if fpath.suffix.lower() == ".pdf":
            text = _extract_pdf_text(fpath.read_bytes())
        else:
            text = fpath.read_text(encoding="utf-8", errors="ignore")
        for pat, desc in FORBIDDEN_ALL[4:]:
            for m in re.finditer(pat, text):
                line_no = text[: m.start()].count("\n") + 1
                errors.append(f"[FAIL] {rel}:{line_no} privacy leak ({desc}): {m.group(0)!r}")
    return errors


def check_tex_and_logs(fig_dims: list[tuple[str, float, float]]) -> tuple[list[str], list[str], dict[str, int | str]]:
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

    scan_targets: list[tuple[str, str]] = [("paper/main.tex", main_tex), ("paper/SM.tex", sm_tex)]
    for extra in ("main_zh.tex", "SM_zh_part1.tex", "SM_zh_part2.tex"):
        ep = PAPER_DIR / extra
        if ep.exists():
            scan_targets.append((f"paper/{extra}", ep.read_text(encoding="utf-8")))

    for target_name, content in scan_targets:
        if not content:
            continue
        is_main = target_name.startswith("paper/main")
        pats = FORBIDDEN_ALL + (FORBIDDEN_MAIN_ONLY if is_main else [])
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
    if int(wc["total_words"]) > 3750:
        errors.append(
            f"[FAIL] Estimated APS PRL word equivalents = {wc['total_words']} > 3750 "
            f"(prose={wc['prose_words']}, eq={wc['equation_words']}, table={wc['table_words']}, fig={wc['figure_words']})"
        )
    if int(wc["abstract_chars"]) > 600:
        errors.append(f"[FAIL] Abstract length = {wc['abstract_chars']} chars > 600 PRL limit")

    return errors, warnings, wc


def main() -> int:
    parser = argparse.ArgumentParser(description="Run mechanical pre-flight manuscript & figure audit.")
    parser.add_argument("--skip-data", action="store_true", help="Skip analyze_results.py --verify")
    parser.add_argument("--scan-tree", action="store_true", help="Scan all git-tracked files for privacy leaks")
    parser.add_argument("--include-untracked", action="store_true", help="Include untracked non-ignored files when --scan-tree is used")
    args = parser.parse_args()

    all_errors: list[str] = []
    if not args.skip_data:
        all_errors.extend(check_data_verification())
    if args.scan_tree:
        all_errors.extend(scan_tracked_privacy(include_untracked=args.include_untracked))

    fig_errors, fig_dims = check_figures()
    all_errors.extend(fig_errors)

    tex_errors, tex_warnings, wc = check_tex_and_logs(fig_dims)
    all_errors.extend(tex_errors)

    print("=== Manuscript Mechanical Audit ===")
    for fname, w, h in fig_dims:
        print(f"  Figure {fname}: {w:.2f} x {h:.2f} pt ({w/72.0:.2f} x {h/72.0:.2f} in)")
    if wc:
        print(
            f"  APS PRL word estimate ({wc['counting_backend']}): {wc['total_words']} / 3750 "
            f"(prose={wc['prose_words']}, eq={wc['equation_words']}, table={wc['table_words']}, fig={wc['figure_words']}, "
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
