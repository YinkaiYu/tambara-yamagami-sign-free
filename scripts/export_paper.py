#!/usr/bin/env python3
"""Pure Python 3.12 stdlib static bilingual reader exporter for the manuscript.

Symmetrically parses:
  EN: paper/main.tex + paper/SM.tex (anchor prefix "")
  ZH: paper/main_zh.tex + paper/SM_zh_part1.tex + paper/SM_zh_part2.tex (anchor prefix "zh-")
  Bibliography & metadata: paper/references.bib, scripts/paper_zh.py

Outputs:
  - paper/main.html  (Distill/Monograph bilingual HTML, scoped KaTeX v0.16, vector SVG lightbox)
  - paper/main.md    (Clean Markdown with relative figures/*.svg links and bibliography)

Usage:
  python scripts/export_paper.py          # regenerate paper/main.html & paper/main.md
  python scripts/export_paper.py --check  # verify sync, HTML balance, math escaping, parity, anchors
"""

from __future__ import annotations

import argparse
from collections import Counter
from html.parser import HTMLParser
import html
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parent.parent
PAPER_DIR = ROOT / "paper"
MAIN_TEX = PAPER_DIR / "main.tex"
SM_TEX = PAPER_DIR / "SM.tex"
MAIN_ZH_TEX = PAPER_DIR / "main_zh.tex"
SM_ZH_PART1_TEX = PAPER_DIR / "SM_zh_part1.tex"
SM_ZH_PART2_TEX = PAPER_DIR / "SM_zh_part2.tex"
BIB_FILE = PAPER_DIR / "references.bib"
OUT_HTML = PAPER_DIR / "main.html"
OUT_MD = PAPER_DIR / "main.md"
FIG_DIR = PAPER_DIR / "figures"

sys.path.insert(0, str(ROOT / "scripts"))
import paper_zh  # noqa: E402

ROMAN_SECTIONS = ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X"]
ALPHA_SUBSECTIONS = list("ABCDEFGHIJKLMNOPQRSTUVWXYZ")

CALLOUT_LABELS: dict[bool, dict[str, str]] = {
    False: {
        "theorem": "Theorem",
        "lemma": "Lemma",
        "proposition": "Proposition",
        "corollary": "Corollary",
        "remark": "Remark",
        "proof": "Proof",
    },
    True: {
        "theorem": "定理",
        "lemma": "引理",
        "proposition": "命题",
        "corollary": "推论",
        "remark": "注",
        "proof": "证明",
    },
}

FORBIDDEN_LEAK_RE = re.compile(
    r"\\(?:runinsection|Eq|Fig|subref|texorpdfstring|orcidlink|ror|colrule|ruledtabular|"
    r"tikzpicture|parbox|setlength|toprule|midrule|bottomrule|raggedright|centering|"
    r"phantomsection|tabcolsep|multicolumn|cite|ref|eqref|label)\b"
)

BANNED_CLUTTER_STRINGS = (
    "（讲义式完整推导与边界图景）",
    "Lecture-Note Derivations",
    "sm-zh-guide",
    "本节导读",
    "补充材料中的详细分步公式推导保留英文讲义原文",
    "backdrop-filter",
)

TEXT_MACRO_ACCENTS: dict[str, dict[str, str]] = {
    "'": {"a": "á", "e": "é", "i": "í", "o": "ó", "u": "ú", "c": "ć", "s": "ś", "z": "ź", "A": "Á", "E": "É", "I": "Í", "O": "Ó", "U": "Ú"},
    "`": {"a": "à", "e": "è", "i": "ì", "o": "ò", "u": "ù"},
    '"': {"a": "ä", "e": "ë", "i": "ï", "o": "ö", "u": "ü", "A": "Ä", "O": "Ö", "U": "Ü"},
    "^": {"a": "â", "e": "ê", "i": "î", "o": "ô", "u": "û"},
    "~": {"a": "ã", "n": "ñ", "o": "õ"},
    "v": {"c": "č", "s": "š", "z": "ž", "r": "ř", "C": "Č", "S": "Š", "Z": "Ž"},
    "c": {"c": "ç", "C": "Ç"},
    "u": {"a": "ă", "g": "ğ"},
    "H": {"o": "ő", "u": "ű"},
}

TEXT_SYMBOLS: dict[str, str] = {
    "S": "§",
    "P": "¶",
    "dag": "†",
    "ddag": "‡",
    "dots": "…",
    "ldots": "…",
    "textbullet": "•",
    "textemdash": "—",
    "textendash": "–",
    "textdegree": "°",
    "copyright": "©",
    "LaTeX": "LaTeX",
    "TeX": "TeX",
}

IGNORED_TEXT_CMDS = {
    "raggedright",
    "centering",
    "raggedleft",
    "noindent",
    "small",
    "footnotesize",
    "scriptsize",
    "tiny",
    "normalsize",
    "large",
    "Large",
    "huge",
    "itshape",
    "bfseries",
    "rmfamily",
    "ttfamily",
    "sffamily",
    "ignorespaces",
    "nobreak",
    "hfill",
    "protect",
    "smallskip",
    "medskip",
    "bigskip",
    "clearpage",
    "newpage",
    "onecolumngrid",
    "twocolumngrid",
    "widetext",
    "tableofcontents",
    "phantomsection",
}


# ---------------------------------------------------------------------------
# Low-level balanced LaTeX helpers
# ---------------------------------------------------------------------------

def strip_comments(tex: str) -> str:
    """Remove unescaped TeX comments line by line."""
    return "\n".join(re.sub(r"(?<!\\)%.*$", "", ln) for ln in tex.splitlines())


def _strip_directive_wrappers(text: str) -> str:
    """Strip LaTeX CJK wrappers and pdfbookmark directives while preserving inner text."""
    text = re.sub(r"\\begin\{CJK\*?\}(?:\[[^\]]*\])?(?:\{[^}]*\})*", "", text)
    text = re.sub(r"\\end\{CJK\*?\}", "", text)
    text = re.sub(r"\\CJKfamily\{[^}]*\}", "", text)
    while r"\pdfbookmark" in text:
        idx = text.find(r"\pdfbookmark")
        pos = idx + len(r"\pdfbookmark")
        try:
            _, pos = try_extract_bracket(text, pos)
            _, pos = extract_braced(text, pos)
            _, pos = extract_braced(text, pos)
            text = text[:idx] + text[pos:]
        except ValueError:
            break
    return text


def skip_ws(text: str, pos: int) -> int:
    """Advance index past ASCII whitespace."""
    while pos < len(text) and text[pos] in " \t\r\n":
        pos += 1
    return pos


def extract_braced(text: str, pos: int, open_ch: str = "{", close_ch: str = "}") -> tuple[str, int]:
    """Extract balanced {...} or [...] group starting at or after pos."""
    pos = skip_ws(text, pos)
    if pos >= len(text) or text[pos] != open_ch:
        raise ValueError(f"Expected '{open_ch}' at offset {pos}: {text[pos:pos+40]!r}")
    depth = 0
    i = pos
    while i < len(text):
        ch = text[i]
        if ch == "\\" and i + 1 < len(text):
            i += 2
            continue
        if ch == open_ch:
            depth += 1
        elif ch == close_ch:
            depth -= 1
            if depth == 0:
                return text[pos + 1 : i], i + 1
        i += 1
    raise ValueError(f"Unclosed '{open_ch}' starting at offset {pos}")


def try_extract_bracket(text: str, pos: int) -> tuple[str | None, int]:
    """Extract optional [...] group if present immediately after whitespace."""
    p = skip_ws(text, pos)
    if p < len(text) and text[p] == "[":
        return extract_braced(text, p, "[", "]")
    return None, pos


def extract_bracketed(text: str, pos: int) -> tuple[str, int]:
    """Extract required [...] group starting at or after whitespace."""
    return extract_braced(text, pos, "[", "]")


def parse_cite_args(text: str, pos: int) -> tuple[list[str], str, int]:
    """Parse \\cite[note1][note2]{keys} starting right after \\cite."""
    notes: list[str] = []
    cur = pos
    for _ in range(2):
        opt, nxt = try_extract_bracket(text, cur)
        if opt is None:
            break
        notes.append(opt.strip())
        cur = nxt
    keys_arg, end_pos = extract_braced(text, cur)
    return notes, keys_arg, end_pos


def decode_latex_accents(s: str) -> str:
    """Convert common LaTeX text accents, dashes, and escapes to Unicode."""
    def repl_braced(m: re.Match[str]) -> str:
        acc, ch = m.group(1), m.group(2)
        return TEXT_MACRO_ACCENTS.get(acc, {}).get(ch, ch)

    s = re.sub(r"\\(['`\"^~vcuH])\{([A-Za-z])\}", repl_braced, s)
    s = re.sub(r"\{\\(['`\"^~vcuH])\{([A-Za-z])\}\}", repl_braced, s)
    s = re.sub(r"\{\\(['`\"^~])([A-Za-z])\}", repl_braced, s)
    s = re.sub(r"\\o(?![A-Za-z]) ?", "ø", s)
    s = re.sub(r"\\l(?![A-Za-z]) ?", "ł", s)
    s = re.sub(r"\\ss(?![A-Za-z]) ?", "ß", s)
    s = s.replace(r"\&", "&").replace(r"\%", "%").replace(r"\#", "#").replace(r"\_", "_")
    s = s.replace(r"\textasciicircum", "^").replace("~", " ")
    s = s.replace("---", "—").replace("--", "–")
    return s


def strip_braces_keep_text(s: str) -> str:
    """Remove non-math protective braces {Ising} -> Ising cleanly."""
    out: list[str] = []
    i = 0
    in_math = False
    while i < len(s):
        ch = s[i]
        if ch == "\\" and i + 1 < len(s):
            out.append(s[i : i + 2])
            i += 2
            continue
        if ch == "$":
            in_math = not in_math
            out.append(ch)
            i += 1
            continue
        if not in_math and ch in "{}":
            i += 1
            continue
        out.append(ch)
        i += 1
    return "".join(out)


def preprocess_texorpdfstring(s: str) -> str:
    """Keep the rich TeX branch of \\texorpdfstring{tex}{pdf}."""
    while r"\texorpdfstring" in s:
        idx = s.find(r"\texorpdfstring")
        try:
            first, p1 = extract_braced(s, idx + len(r"\texorpdfstring"))
            _second, p2 = extract_braced(s, p1)
            s = s[:idx] + first + s[p2:]
        except ValueError:
            break
    return s


def normalize_math(m: str) -> str:
    """Expand paper-specific math macros into standard KaTeX-compatible LaTeX."""
    m = m.replace(r"\hc", r"\dagger").replace(r"\trans", r"\mathsf{T}")
    m = re.sub(r"\\mc\{", r"\\mathcal{", m)
    m = re.sub(r"\\bb\{", r"\\bm{", m)
    while r"\avg{" in m or re.search(r"\\avg\s*\{", m):
        mm = re.search(r"\\avg\s*\{", m)
        if not mm:
            break
        try:
            inner, end_p = extract_braced(m, mm.end() - 1)
            m = m[: mm.start()] + r"\left\langle " + inner + r"\right\rangle" + m[end_p:]
        except ValueError:
            break
    return m


# ---------------------------------------------------------------------------
# BibTeX parsing & formatting
# ---------------------------------------------------------------------------

def parse_bib(bib_path: Path) -> tuple[dict[str, dict[str, str]], dict[str, str]]:
    """Parse BibTeX file into structured field dicts and raw entries."""
    text = bib_path.read_text(encoding="utf-8")
    entries: dict[str, dict[str, str]] = {}
    raw_entries: dict[str, str] = {}
    i = 0
    n = len(text)
    while i < n:
        m = re.search(r"@([A-Za-z]+)\s*\{", text[i:])
        if not m:
            break
        start = i + m.start()
        brace_pos = i + m.end() - 1
        try:
            body, end_pos = extract_braced(text, brace_pos, "{", "}")
        except ValueError:
            break
        i = end_pos
        if "," not in body:
            continue
        key, rest = body.split(",", 1)
        key = key.strip()
        raw_entries[key] = text[start:end_pos].strip()
        fields: dict[str, str] = {"_type": m.group(1).lower()}
        j = 0
        m_rest = len(rest)
        while j < m_rest:
            while j < m_rest and rest[j] in " \t\r\n,":
                j += 1
            if j >= m_rest:
                break
            fm = re.match(r"([A-Za-z_][A-Za-z0-9_-]*)\s*=\s*", rest[j:])
            if not fm:
                break
            fname = fm.group(1).lower()
            j += fm.end()
            if j >= m_rest:
                break
            if rest[j] == "{":
                val, j = extract_braced(rest, j, "{", "}")
            elif rest[j] == '"':
                k = j + 1
                while k < m_rest:
                    if rest[k] == "\\" and k + 1 < m_rest:
                        k += 2
                        continue
                    if rest[k] == '"':
                        break
                    k += 1
                val = rest[j + 1 : k]
                j = k + 1
            else:
                k = j
                while k < m_rest and rest[k] not in ",\r\n":
                    k += 1
                val = rest[j:k].strip()
                j = k
            fields[fname] = re.sub(r"\s+", " ", val.strip())
        entries[key] = fields
    return entries, raw_entries


def format_authors_bib(raw: str) -> str:
    """Format BibTeX author field into readable prose order."""
    parts = [p.strip() for p in re.split(r"\s+and\s+", raw) if p.strip()]
    formatted: list[str] = []
    for p in parts:
        p = strip_braces_keep_text(decode_latex_accents(p))
        if "," in p:
            last, first = [x.strip() for x in p.split(",", 1)]
            formatted.append(f"{first} {last}".strip())
        else:
            formatted.append(p)
    if len(formatted) > 2:
        return ", ".join(formatted[:-1]) + ", and " + formatted[-1]
    if len(formatted) == 2:
        return f"{formatted[0]} and {formatted[1]}"
    return formatted[0] if formatted else ""


def format_bib_html(key: str, fields: dict[str, str], num: int) -> str:
    """Render one bibliography item as an HTML list entry."""
    authors = html.escape(format_authors_bib(fields.get("author", "")))
    title = strip_braces_keep_text(decode_latex_accents(fields.get("title", "")))
    title_html = inline_tex_to_html(title, {}, {})
    journal = strip_braces_keep_text(decode_latex_accents(fields.get("journal", fields.get("booktitle", ""))))
    vol = html.escape(fields.get("volume", ""))
    pages = html.escape(decode_latex_accents(fields.get("pages", "")))
    year = html.escape(fields.get("year", ""))
    doi = fields.get("doi", "").strip()
    eprint = fields.get("eprint", "").strip()
    pclass = fields.get("primaryclass", "").strip()

    venue_bits: list[str] = []
    if journal:
        v = f"<em>{html.escape(journal)}</em>"
        if vol:
            v += f" <strong>{vol}</strong>"
        if pages:
            v += f", {pages}"
        if year:
            v += f" ({year})"
        venue_bits.append(v)
    elif year:
        venue_bits.append(f"({year})")

    links: list[str] = []
    if doi:
        links.append(f"<a href='https://doi.org/{html.escape(doi)}' target='_blank' rel='noopener'>DOI</a>")
    if eprint:
        label = f"arXiv:{html.escape(eprint)}" + (f" [{html.escape(pclass)}]" if pclass else "")
        links.append(f"<a href='https://arxiv.org/abs/{html.escape(eprint)}' target='_blank' rel='noopener'>{label}</a>")

    link_str = (" · " + " · ".join(links)) if links else ""
    venue_str = (", " + " ".join(venue_bits)) if venue_bits else ""
    return (
        f"<li id='ref-{html.escape(key)}' data-bib-key='{html.escape(key)}'>"
        f"<span class='ref-num'>[{num}]</span> "
        f"<span class='ref-body'>{authors}, {title_html}{venue_str}{link_str}.</span>"
        f"</li>"
    )


def format_bib_md(key: str, fields: dict[str, str], num: int) -> str:
    """Render one bibliography item as Markdown."""
    authors = format_authors_bib(fields.get("author", ""))
    title = strip_braces_keep_text(decode_latex_accents(fields.get("title", "")))
    journal = strip_braces_keep_text(decode_latex_accents(fields.get("journal", fields.get("booktitle", ""))))
    vol = fields.get("volume", "")
    pages = decode_latex_accents(fields.get("pages", ""))
    year = fields.get("year", "")
    doi = fields.get("doi", "").strip()
    eprint = fields.get("eprint", "").strip()
    parts = [f"<a id='ref-{key}'></a>**[{num}]** {authors}, *{title}*"]
    if journal:
        v = journal
        if vol:
            v += f" **{vol}**"
        if pages:
            v += f", {pages}"
        if year:
            v += f" ({year})"
        parts.append(v)
    elif year:
        parts.append(f"({year})")
    links: list[str] = []
    if doi:
        links.append(f"[DOI](https://doi.org/{doi})")
    if eprint:
        links.append(f"[arXiv:{eprint}](https://arxiv.org/abs/{eprint})")
    line = ", ".join(parts) + "."
    if links:
        line += " (" + ", ".join(links) + ")"
    return line


# ---------------------------------------------------------------------------
# First-pass label & citation indexer
# ---------------------------------------------------------------------------

def make_anchor(lbl: str, anchor_prefix: str = "") -> str:
    """Normalize a LaTeX label into a unique DOM anchor ID."""
    return f"{anchor_prefix}{lbl.replace(':', '-')}"


def strip_nested_math_envs(inner: str) -> str:
    """Remove nested equation/align environments when searching for an enclosing theorem's own label."""
    return re.sub(
        r"\\begin\{(equation\*?|align\*?)\}.*?\\end\{\1\}",
        "",
        inner,
        flags=re.S,
    )


def _index_math_block_labels(
    env: str,
    inner: str,
    prefix: str,
    anchor_prefix: str,
    eq_idx: int,
    labels: dict[str, tuple[str, str]],
) -> int:
    """Index labels inside an equation/align block and return updated eq_idx."""
    if env == "equation*":
        return eq_idx
    if env == "equation":
        eq_idx += 1
        num = f"{prefix}{eq_idx}"
        lm = re.search(r"\\label\{([^}]+)\}", inner)
        if lm:
            labels[lm.group(1).strip()] = (num, f"{anchor_prefix}eq-{num}")
        return eq_idx
    if env == "align*":
        return eq_idx
    # align
    for ln in re.split(r"\\\\(?:\[[^\]]*\])?", inner):
        lm = re.search(r"\\label\{([^}]+)\}", ln)
        if r"\nonumber" not in ln:
            eq_idx += 1
            num = f"{prefix}{eq_idx}"
            if lm:
                labels[lm.group(1).strip()] = (num, f"{anchor_prefix}eq-{num}")
    return eq_idx


def build_label_and_cite_index(
    main_body: str,
    sm_body: str,
    bib_entries: dict[str, dict[str, str]],
    anchor_prefix: str = "",
) -> tuple[dict[str, tuple[str, str]], dict[str, int]]:
    """Return (labels: label -> (display_num, anchor_id), cite_order: key -> 1-based idx)."""
    labels: dict[str, tuple[str, str]] = {}
    cite_order: dict[str, int] = {}

    def record_cites(txt: str) -> None:
        pos = 0
        while True:
            cm = re.search(r"\\cite(?![A-Za-z])", txt[pos:])
            if not cm:
                break
            after_cite = pos + cm.end()
            try:
                _notes, arg, nxt = parse_cite_args(txt, after_cite)
            except ValueError:
                pos = after_cite
                continue
            for k in arg.split(","):
                kk = k.strip()
                if kk and kk not in cite_order:
                    cite_order[kk] = len(cite_order) + 1
            pos = nxt

    def index_doc(doc: str, is_sm: bool) -> None:
        sec_idx = 0
        sub_idx = 0
        eq_idx = 0
        fig_idx = 0
        tab_idx = 0
        counts_thm = {"theorem": 0, "lemma": 0, "proposition": 0, "corollary": 0, "remark": 0}
        prefix = "S" if is_sm else ""
        token_re = re.compile(
            r"\\(?P<sec>section|subsection|subsubsection)\*?\{|"
            r"\\runinsection(?:\[[^\]]*\])?\{|"
            r"\\phantomsection\s*\\label\{(?P<ph>[^}]+)\}|"
            r"\\begin\{(?P<env>equation\*?|align\*?|figure\*?|table|theorem|lemma|proposition|corollary|remark)\}|"
            r"\\label\{(?P<lbl>[^}]+)\}|"
            r"(?P<cite>\\cite)(?![A-Za-z])"
        )
        i = 0
        last_num = ""
        pending_ph: str | None = None

        while i < len(doc):
            m = token_re.search(doc, i)
            if not m:
                break
            if doc[i : m.start()].strip():
                pending_ph = None
            i = m.end()
            if m.group("cite"):
                _notes, arg, endp = parse_cite_args(doc, i)
                for k in arg.split(","):
                    kk = k.strip()
                    if kk and kk not in cite_order:
                        cite_order[kk] = len(cite_order) + 1
                i = endp
                pending_ph = None
                continue
            if m.group("ph"):
                lbl = m.group("ph").strip()
                pending_ph = lbl
                labels[lbl] = (lbl, make_anchor(lbl, anchor_prefix))
                continue
            if m.group("sec"):
                kind = m.group("sec")
                starred = doc[m.start() : m.end()].endswith("*{")
                title, endp = extract_braced(doc, m.end() - 1)
                record_cites(title)
                i = endp
                if is_sm and not starred:
                    if kind == "section":
                        sec_idx += 1
                        sub_idx = 0
                        num = ROMAN_SECTIONS[sec_idx - 1]
                    elif kind == "subsection":
                        sub_idx += 1
                        num = f"{ROMAN_SECTIONS[sec_idx - 1]}.{ALPHA_SUBSECTIONS[sub_idx - 1]}"
                    else:
                        num = f"{ROMAN_SECTIONS[sec_idx - 1]}.{ALPHA_SUBSECTIONS[sub_idx - 1]}"
                    last_num = num
                    peek = skip_ws(doc, i)
                    lm = re.match(r"\\label\{([^}]+)\}", doc[peek:])
                    if lm:
                        lbl = lm.group(1).strip()
                        labels[lbl] = (num, make_anchor(lbl, anchor_prefix))
                        i = peek + lm.end()
                    elif pending_ph:
                        labels[pending_ph] = (num, make_anchor(pending_ph, anchor_prefix))
                pending_ph = None
                continue
            if doc[m.start() : m.end()].startswith(r"\runinsection"):
                title, endp = extract_braced(doc, m.end() - 1)
                record_cites(title)
                i = endp
                pending_ph = None
                continue
            if m.group("env"):
                pending_ph = None
                env = m.group("env")
                end_tag = f"\\end{{{env}}}"
                end_pos = doc.find(end_tag, i)
                if end_pos == -1:
                    continue
                inner = doc[i:end_pos]
                i = end_pos + len(end_tag)
                record_cites(inner)
                if env in ("equation", "equation*", "align", "align*"):
                    eq_idx = _index_math_block_labels(env, inner, prefix, anchor_prefix, eq_idx, labels)
                elif env in ("figure", "figure*"):
                    fig_idx += 1
                    num = f"{prefix}{fig_idx}"
                    lm = re.search(r"\\label\{([^}]+)\}", inner)
                    if lm:
                        labels[lm.group(1).strip()] = (num, f"{anchor_prefix}fig-{num}")
                elif env == "table":
                    tab_idx += 1
                    num = f"{prefix}{tab_idx}"
                    lm = re.search(r"\\label\{([^}]+)\}", inner)
                    if lm:
                        labels[lm.group(1).strip()] = (num, f"{anchor_prefix}tab-{num}")
                elif env in counts_thm:
                    counts_thm[env] += 1
                    num = f"{prefix}{counts_thm[env]}"
                    outer_only = strip_nested_math_envs(inner)
                    lm = re.search(r"\\label\{([^}]+)\}", outer_only)
                    if lm:
                        labels[lm.group(1).strip()] = (num, f"{anchor_prefix}{env}-{num}")
                    for em in re.finditer(r"\\begin\{(equation\*?|align\*?)\}(.*?)\\end\{\1\}", inner, flags=re.S):
                        eq_idx = _index_math_block_labels(em.group(1), em.group(2), prefix, anchor_prefix, eq_idx, labels)
                continue
            if m.group("lbl"):
                pending_ph = None
                lbl = m.group("lbl").strip()
                if lbl not in labels:
                    labels[lbl] = (last_num or lbl, make_anchor(lbl, anchor_prefix))

    index_doc(main_body, is_sm=False)
    index_doc(sm_body, is_sm=True)
    for k in cite_order:
        if k not in bib_entries:
            raise KeyError(f"Citation key '{k}' missing from {BIB_FILE}")
    return labels, cite_order


# ---------------------------------------------------------------------------
# Inline LaTeX -> HTML and Markdown converters
# ---------------------------------------------------------------------------

def _convert_text_macros(
    seg: str,
    labels: dict[str, tuple[str, str]],
    cite_order: dict[str, int],
    mode: str,
    is_zh: bool = False,
) -> str:
    """Convert inline LaTeX text + $...$ math without splitting braces across $."""
    seg = seg.replace("\r\n", "\n")

    def resolve_ref(lbl: str) -> str:
        num, anc = labels.get(lbl, (lbl, make_anchor(lbl)))
        if mode == "html":
            return f"<a href='#{html.escape(anc)}'>{html.escape(num)}</a>"
        return f"[{num}](#{anc})"

    def flush_plain(raw_plain: str) -> str:
        txt = decode_latex_accents(raw_plain)
        txt = txt.replace("``", "“").replace("''", "”")
        txt = re.sub(r"(?<![\\A-Za-z])`([^`']+)'", r"‘\1’", txt)
        txt = txt.replace("{", "").replace("}", "")
        if mode == "html":
            txt = html.escape(txt, quote=False)
        return txt

    out: list[str] = []
    plain_buf: list[str] = []
    i = 0
    n = len(seg)

    def push_rendered(s: str) -> None:
        if plain_buf:
            out.append(flush_plain("".join(plain_buf)))
            plain_buf.clear()
        out.append(s)

    while i < n:
        ch = seg[i]
        if ch == "\\" and i + 1 < n and seg[i + 1] == "$":
            plain_buf.append("$")
            i += 2
            continue
        if ch == "$":
            j = i + 1
            while j < n:
                if seg[j] == "\\" and j + 1 < n:
                    j += 2
                    continue
                if seg[j] == "$":
                    break
                j += 1
            math_body = normalize_math(seg[i + 1 : j].strip())
            if mode == "html":
                math_body = html.escape(math_body, quote=False)
            push_rendered(f"${math_body}$")
            i = j + 1 if j < n else n
            continue

        if ch == "\\" and i + 1 < n:
            m_cmd = re.match(r"\\([A-Za-z]+)\*?", seg[i:])
            if m_cmd:
                cmd = m_cmd.group(1)
                after = i + m_cmd.end()
                if cmd in ("Eq", "Fig", "ref", "eqref"):
                    arg, nxt = extract_braced(seg, after)
                    link = resolve_ref(arg.strip())
                    if cmd == "Eq":
                        push_rendered(f"式 ({link})" if is_zh else f"Eq. ({link})")
                    elif cmd == "Fig":
                        push_rendered(f"图 {link}" if is_zh else f"Fig. {link}")
                    elif cmd == "eqref":
                        push_rendered(f"({link})")
                    else:
                        push_rendered(link)
                    i = nxt
                    continue
                if cmd == "cite":
                    notes, arg, nxt = parse_cite_args(seg, after)
                    keys = [k.strip() for k in arg.split(",") if k.strip()]
                    pre_note = notes[0] if len(notes) == 2 else ""
                    post_note = notes[1] if len(notes) == 2 else (notes[0] if len(notes) == 1 else "")
                    pre_conv = _convert_text_macros(pre_note, labels, cite_order, mode, is_zh=is_zh) if pre_note else ""
                    post_conv = _convert_text_macros(post_note, labels, cite_order, mode, is_zh=is_zh) if post_note else ""
                    pre_pfx = f"{pre_conv} " if pre_conv else ""
                    post_sfx = f", {post_conv}" if post_conv else ""
                    if len(keys) == 1 and (pre_conv or post_conv):
                        k = keys[0]
                        num = cite_order[k]
                        if mode == "html":
                            push_rendered(f"<a class='cite' href='#ref-{html.escape(k)}'>[{pre_pfx}{num}{post_sfx}]</a>")
                        else:
                            push_rendered(f"[[{pre_pfx}{num}{post_sfx}]](#ref-{k})")
                    elif pre_conv or post_conv:
                        if mode == "html":
                            bare = ", ".join(
                                f"<a class='cite' href='#ref-{html.escape(k)}'>{cite_order[k]}</a>" for k in keys
                            )
                            push_rendered(f"[{pre_pfx}{bare}{post_sfx}]")
                        else:
                            cites = [f"[{cite_order[k]}](#ref-{k})" for k in keys]
                            push_rendered(f"[{pre_pfx}{', '.join(cites)}{post_sfx}]")
                    else:
                        cites = [
                            f"<a class='cite' href='#ref-{html.escape(k)}'>[{cite_order[k]}]</a>"
                            if mode == "html"
                            else f"[[{cite_order[k]}]](#ref-{k})"
                            for k in keys
                        ]
                        push_rendered(", ".join(cites))
                    i = nxt
                    continue
                if cmd == "href":
                    url, nxt = extract_braced(seg, after)
                    txt, nxt = extract_braced(seg, nxt)
                    txt_conv = _convert_text_macros(txt, labels, cite_order, mode, is_zh=is_zh)
                    if mode == "html":
                        push_rendered(f"<a href='{html.escape(url.strip())}' target='_blank' rel='noopener'>{txt_conv}</a>")
                    else:
                        push_rendered(f"[{txt_conv}]({url.strip()})")
                    i = nxt
                    continue
                if cmd == "url":
                    url, nxt = extract_braced(seg, after)
                    u = url.strip()
                    if mode == "html":
                        push_rendered(f"<a href='{html.escape(u)}' target='_blank' rel='noopener'>{html.escape(u)}</a>")
                    else:
                        push_rendered(f"[{u}]({u})")
                    i = nxt
                    continue
                if cmd == "subref":
                    arg, nxt = extract_braced(seg, after)
                    a = arg.strip()
                    push_rendered(f"<span class='subref'>({html.escape(a)})</span>" if mode == "html" else f"({a})")
                    i = nxt
                    continue
                if cmd in ("textbf", "emph", "textit", "texttt", "textrm", "text", "mbox", "textsf", "textsc", "underline", "paragraph"):
                    arg, nxt = extract_braced(seg, after)
                    inner = _convert_text_macros(arg, labels, cite_order, mode, is_zh=is_zh)
                    if cmd == "textbf":
                        push_rendered(f"<strong>{inner}</strong>" if mode == "html" else f"**{inner}**")
                    elif cmd in ("emph", "textit"):
                        push_rendered(f"<em>{inner}</em>" if mode == "html" else f"*{inner}*")
                    elif cmd == "texttt":
                        push_rendered(f"<code>{inner}</code>" if mode == "html" else f"`{inner}`")
                    elif cmd == "underline":
                        push_rendered(f"<u>{inner}</u>" if mode == "html" else inner)
                    elif cmd == "paragraph":
                        push_rendered(f"<strong>{inner}</strong> " if mode == "html" else f"**{inner}** ")
                    else:
                        push_rendered(inner)
                    i = nxt
                    continue
                if cmd == "textcolor":
                    _col, nxt = extract_braced(seg, after)
                    arg, nxt = extract_braced(seg, nxt)
                    push_rendered(_convert_text_macros(arg, labels, cite_order, mode, is_zh=is_zh))
                    i = nxt
                    continue
                if cmd == "parbox":
                    _, nxt = try_extract_bracket(seg, after)
                    _w, nxt = extract_braced(seg, nxt)
                    arg, nxt = extract_braced(seg, nxt)
                    push_rendered(_convert_text_macros(arg, labels, cite_order, mode, is_zh=is_zh))
                    i = nxt
                    continue
                if cmd in ("vspace", "hspace", "addvspace"):
                    _val, nxt = extract_braced(seg, after)
                    if cmd == "hspace":
                        plain_buf.append(" ")
                    i = nxt
                    continue
                if cmd == "setlength":
                    _var, nxt = extract_braced(seg, after)
                    _val, nxt = extract_braced(seg, nxt)
                    i = nxt
                    continue
                if cmd == "footnote":
                    arg, nxt = extract_braced(seg, after)
                    inner = _convert_text_macros(arg, labels, cite_order, mode, is_zh=is_zh)
                    push_rendered(f" <span class='footnote-inline'>({inner})</span>" if mode == "html" else f" (Note: {inner})")
                    i = nxt
                    continue
                if cmd == "label":
                    _lbl, nxt = extract_braced(seg, after)
                    i = nxt
                    continue
                if cmd in ("quad", "qquad", "par"):
                    plain_buf.append(" ")
                    i = after
                    continue
                if cmd in IGNORED_TEXT_CMDS:
                    i = after
                    continue
                if cmd == "textasciicircum":
                    plain_buf.append("^")
                    i = after
                    continue
                if cmd in TEXT_SYMBOLS:
                    plain_buf.append(TEXT_SYMBOLS[cmd])
                    i = after
                    continue
                if len(cmd) == 1 and cmd in TEXT_MACRO_ACCENTS and after < n and seg[after] == "{":
                    arg, nxt = extract_braced(seg, after)
                    plain_buf.append(TEXT_MACRO_ACCENTS[cmd].get(arg.strip(), arg.strip()))
                    i = nxt
                    continue

            ch2 = seg[i + 1]
            if ch2 == "\\":
                j = i + 2
                while j < n and seg[j] in " \t":
                    j += 1
                if j < n and seg[j] == "[":
                    _, j = extract_braced(seg, j, "[", "]")
                push_rendered("<br/>" if mode == "html" else " ")
                i = j
                continue
            if ch2 in "{}":
                push_rendered(html.escape(ch2, quote=False) if mode == "html" else ch2)
                i += 2
                continue
            if ch2 in "-/":
                i += 2
                continue
            if ch2 in TEXT_MACRO_ACCENTS and i + 2 < n:
                if seg[i + 2] == "{":
                    arg, nxt = extract_braced(seg, i + 2)
                    plain_buf.append(TEXT_MACRO_ACCENTS[ch2].get(arg.strip(), arg.strip()))
                    i = nxt
                    continue
                plain_buf.append(TEXT_MACRO_ACCENTS[ch2].get(seg[i + 2], seg[i + 2]))
                i += 3
                continue
            if ch2 in "%&_#":
                plain_buf.append(ch2)
                i += 2
                continue
            if ch2 in ",!;: ":
                plain_buf.append(" " if ch2 in (" ", ";") else "")
                i += 2
                continue
        plain_buf.append(ch)
        i += 1

    if plain_buf:
        out.append(flush_plain("".join(plain_buf)))
    res = "".join(out)
    return re.sub(r"[ \t]{2,}", " ", res).strip()


def inline_tex_to_html(
    s: str,
    labels: dict[str, tuple[str, str]],
    cite_order: dict[str, int],
    is_zh: bool = False,
) -> str:
    """Convert inline LaTeX segment to HTML."""
    return _convert_text_macros(preprocess_texorpdfstring(s), labels, cite_order, mode="html", is_zh=is_zh)


def inline_tex_to_md(
    s: str,
    labels: dict[str, tuple[str, str]],
    cite_order: dict[str, int],
    is_zh: bool = False,
) -> str:
    """Convert inline LaTeX segment to Markdown."""
    return _convert_text_macros(preprocess_texorpdfstring(s), labels, cite_order, mode="md", is_zh=is_zh)


# ---------------------------------------------------------------------------
# Block parser for Figures, Tables, Equations, Theorems, Lists, Paragraphs
# ---------------------------------------------------------------------------

def render_table_block(
    inner: str,
    labels: dict[str, tuple[str, str]],
    cite_order: dict[str, int],
    is_zh: bool = False,
    anchor_prefix: str = "",
) -> tuple[str, str]:
    """Return (html_str, md_str) for a LaTeX table environment or standalone tabular."""
    cap_m = re.search(r"\\caption\{", inner)
    cap_html = ""
    cap_md = ""
    tab_id = ""
    tab_num = ""
    lbl_m = re.search(r"\\label\{([^}]+)\}", inner)
    if lbl_m:
        lbl = lbl_m.group(1).strip()
        tab_num, tab_id = labels.get(lbl, ("", make_anchor(lbl, anchor_prefix)))
    if cap_m:
        cap_raw, _ = extract_braced(inner, cap_m.end() - 1)
        if is_zh:
            prefix_lbl = f"表 {tab_num}." if tab_num else "表."
        else:
            prefix_lbl = f"Table {tab_num}." if tab_num else "Table."
        cap_html = f"<figcaption><strong>{html.escape(prefix_lbl)}</strong> {inline_tex_to_html(cap_raw, labels, cite_order, is_zh=is_zh)}</figcaption>"
        cap_md = f"**{prefix_lbl}** {inline_tex_to_md(cap_raw, labels, cite_order, is_zh=is_zh)}"

    tab_m = re.search(r"\\begin\{tabular\}", inner)
    if not tab_m:
        return "", ""
    _, spec_end = extract_braced(inner, tab_m.end())
    tab_end = inner.find(r"\end{tabular}", spec_end)
    tab_body = inner[spec_end:tab_end]
    tab_body = re.sub(r"\\(?:hline|colrule|toprule|midrule|bottomrule)\b", "", tab_body)
    tab_body = re.sub(r"\\(?:cline|cmidrule)(?:\([^)]*\))?\{[^}]*\}", "", tab_body)

    rows: list[str] = []
    cur: list[str] = []
    depth = 0
    in_math = False
    i = 0
    while i < len(tab_body):
        if tab_body[i] == "\\" and i + 1 < len(tab_body) and tab_body[i + 1] == "\\" and depth == 0 and not in_math:
            j = i + 2
            while j < len(tab_body) and tab_body[j] in " \t":
                j += 1
            if j < len(tab_body) and tab_body[j] == "[":
                _, j = extract_braced(tab_body, j, "[", "]")
            rows.append("".join(cur).strip())
            cur.clear()
            i = j
            continue
        ch = tab_body[i]
        if ch == "\\" and i + 1 < len(tab_body):
            cur.append(tab_body[i : i + 2])
            i += 2
            continue
        if ch == "$":
            in_math = not in_math
        elif ch == "{":
            depth += 1
        elif ch == "}":
            depth = max(0, depth - 1)
        cur.append(ch)
        i += 1
    if "".join(cur).strip():
        rows.append("".join(cur).strip())

    parsed_rows: list[list[tuple[int, str]]] = []
    for r in rows:
        if not r.strip():
            continue
        cells_raw: list[str] = []
        cbuf: list[str] = []
        d = 0
        im = False
        k = 0
        while k < len(r):
            c = r[k]
            if c == "\\" and k + 1 < len(r):
                cbuf.append(r[k : k + 2])
                k += 2
                continue
            if c == "$":
                im = not im
            elif c == "{":
                d += 1
            elif c == "}":
                d = max(0, d - 1)
            elif c == "&" and d == 0 and not im:
                cells_raw.append("".join(cbuf).strip())
                cbuf.clear()
                k += 1
                continue
            cbuf.append(c)
            k += 1
        cells_raw.append("".join(cbuf).strip())

        row_cells: list[tuple[int, str]] = []
        for c in cells_raw:
            mm = re.match(r"\\multicolumn\{(\d+)\}\{[^}]*\}\{(.*)\}$", c.strip(), flags=re.S)
            if mm:
                row_cells.append((int(mm.group(1)), mm.group(2).strip()))
            else:
                row_cells.append((1, c.strip()))
        parsed_rows.append(row_cells)

    if not parsed_rows:
        return "", ""

    hdr_rows = 2 if (len(parsed_rows) > 1 and any(cs > 1 for cs, _ in parsed_rows[0])) else 1
    html_rows: list[str] = []
    for r_i, r_cells in enumerate(parsed_rows):
        tag = "th" if r_i < hdr_rows else "td"
        tds = []
        for cs, raw in r_cells:
            attr = f" colspan='{cs}'" if cs > 1 else ""
            tds.append(f"<{tag}{attr}>{inline_tex_to_html(raw, labels, cite_order, is_zh=is_zh)}</{tag}>")
        html_rows.append("<tr>" + "".join(tds) + "</tr>")

    thead_html = "<thead>" + "".join(html_rows[:hdr_rows]) + "</thead>"
    tbody_html = "<tbody>" + "".join(html_rows[hdr_rows:]) + "</tbody>"
    id_attr = f" id='{html.escape(tab_id)}'" if tab_id else ""
    table_html = (
        f"<figure class='table-card'{id_attr}>"
        f"<div class='table-scroll'><table>{thead_html}{tbody_html}</table></div>"
        f"{cap_html}</figure>"
    )

    md_lines: list[str] = []
    if tab_id:
        md_lines.append(f"\n<a id='{tab_id}'></a>")
    if cap_md:
        md_lines.append(f"\n{cap_md}\n")
    elif tab_id:
        md_lines.append("")
    flat_rows: list[list[str]] = []
    for r_cells in parsed_rows:
        flat: list[str] = []
        for cs, raw in r_cells:
            txt = inline_tex_to_md(raw, labels, cite_order, is_zh=is_zh).replace("|", "\\|")
            flat.append(txt)
            for _ in range(cs - 1):
                flat.append("")
        flat_rows.append(flat)
    ncols = max(len(r) for r in flat_rows)
    for r in flat_rows:
        while len(r) < ncols:
            r.append("")
    md_lines.append("| " + " | ".join(flat_rows[0]) + " |")
    md_lines.append("| " + " | ".join(["---"] * ncols) + " |")
    for r in flat_rows[1:]:
        md_lines.append("| " + " | ".join(r) + " |")
    return table_html, "\n".join(md_lines)


def render_display_math(
    env: str,
    inner: str,
    eq_counter: list[int],
    prefix: str,
    anchor_prefix: str = "",
) -> tuple[str, str]:
    """Render equation/align blocks with HTML-escaped display math for safe DOM parsing."""
    clean = inner.strip()
    if env in ("equation", "equation*"):
        numbered = env == "equation"
        clean = re.sub(r"\\label\{[^}]+\}", "", clean).strip()
        clean = normalize_math(clean)
        clean_html = html.escape(clean, quote=False)
        if numbered:
            eq_counter[0] += 1
            num = f"{prefix}{eq_counter[0]}"
            eq_id = f"{anchor_prefix}eq-{num}"
            html_out = (
                f"<div class='eq-row' id='{eq_id}'>"
                f"<div class='math-scroll'>$$ {clean_html} $$</div>"
                f"<span class='eq-num'>({num})</span>"
                f"</div>"
            )
            md_out = f"\n<a id='{eq_id}'></a>\n\n$$\n{clean} \\tag{{{num}}}\n$$\n"
        else:
            html_out = f"<div class='eq-row'><div class='math-scroll'>$$ {clean_html} $$</div></div>"
            md_out = f"\n$$\n{clean}\n$$\n"
        return html_out, md_out

    numbered = env == "align"
    raw_lines = re.split(r"\\\\(?:\[[^\]]*\])?", clean)
    nums: list[str] = []
    ids: list[str] = []
    cleaned_lines: list[str] = []
    for ln in raw_lines:
        has_nonum = (not numbered) or (r"\nonumber" in ln)
        ln2 = re.sub(r"\\nonumber|\\label\{[^}]+\}", "", ln).strip()
        if ln2:
            cleaned_lines.append(normalize_math(ln2))
        if not has_nonum:
            eq_counter[0] += 1
            num = f"{prefix}{eq_counter[0]}"
            nums.append(f"({num})")
            ids.append(f"{anchor_prefix}eq-{num}")
    aligned_tex = "\\begin{aligned}\n" + " \\\\\n".join(cleaned_lines) + "\n\\end{aligned}"
    aligned_html = html.escape(aligned_tex, quote=False)
    anchor_id = ids[0] if ids else ""
    extra_anchors = "".join(f"<span id='{aid}'></span>" for aid in ids[1:])
    num_badge = ", ".join(nums)
    id_attr = f" id='{anchor_id}'" if anchor_id else ""
    html_out = (
        f"<div class='eq-row'{id_attr}>{extra_anchors}"
        f"<div class='math-scroll'>$$ {aligned_html} $$</div>"
        + (f"<span class='eq-num'>{num_badge}</span>" if num_badge else "")
        + "</div>"
    )
    tag_str = f" \\tag{{{', '.join(x.strip('()') for x in nums)}}}" if nums else ""
    anchors_md = "".join(f"<a id='{aid}'></a>" for aid in ids)
    anchor_prefix_md = f"{anchors_md}\n\n" if anchors_md else ""
    md_out = f"\n{anchor_prefix_md}$$\n{aligned_tex}{tag_str}\n$$\n"
    return html_out, md_out


def pdf_to_web_svg(pdf_rel: str) -> str:
    """Map PDF figure path to web SVG figure path."""
    return f"figures/{Path(pdf_rel).stem}.svg"


def render_figure_block(
    inner: str,
    is_sm: bool,
    labels: dict[str, tuple[str, str]],
    cite_order: dict[str, int],
    is_zh: bool = False,
    anchor_prefix: str = "",
) -> tuple[str, str]:
    """Render a figure environment as an interactive SVG card."""
    inc_m = re.search(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}", inner)
    cap_m = re.search(r"\\caption\{", inner)
    lbl_m = re.search(r"\\label\{([^}]+)\}", inner)
    if not inc_m:
        return "", ""
    img_src = pdf_to_web_svg(inc_m.group(1).strip())
    lbl = lbl_m.group(1).strip() if lbl_m else ""
    if lbl and lbl in labels:
        fig_num, fig_id = labels[lbl]
    else:
        fig_num, fig_id = ("", make_anchor(lbl, anchor_prefix) if lbl else "")
    if is_zh:
        fig_title = f"图 {fig_num}." if fig_num else "图."
        zoom_label = "放大图像"
        zoom_title = f"图 {fig_num}" if fig_num else "图"
    else:
        fig_title = f"FIG. {fig_num}." if fig_num else "Figure."
        zoom_label = "Zoom SVG"
        zoom_title = f"Figure {fig_num}" if fig_num else "Figure"

    cap_raw = ""
    if cap_m:
        cap_raw, _ = extract_braced(inner, cap_m.end() - 1)
    cap_html = inline_tex_to_html(cap_raw, labels, cite_order, is_zh=is_zh)
    cap_md = inline_tex_to_md(cap_raw, labels, cite_order, is_zh=is_zh)

    alt_text = html.escape(zoom_title, quote=True)
    lazy_attr = " loading='lazy'" if is_sm else ""
    id_attr = f" id='{html.escape(fig_id)}'" if fig_id else ""
    html_out = (
        f"<figure class='fig-card'{id_attr}>"
        f"<div class='fig-img-wrap'>"
        f"<img class='svg-zoomable' src='{html.escape(img_src)}' alt='{alt_text}'{lazy_attr} "
        f"data-zoom-src='{html.escape(img_src)}' data-zoom-title='{html.escape(zoom_title, quote=True)}' />"
        f"<button type='button' class='zoom-pill' data-zoom-target='{html.escape(img_src)}' "
        f"data-zoom-title='{html.escape(zoom_title, quote=True)}'>"
        f"{zoom_label}"
        f"</button>"
        f"</div>"
        f"<figcaption><strong>{html.escape(fig_title)}</strong> {cap_html}</figcaption>"
        f"</figure>"
    )
    anchor_md = f"<a id='{fig_id}'></a>\n\n" if fig_id else ""
    md_out = f"\n{anchor_md}![{zoom_title}]({img_src})\n\n**{fig_title}** {cap_md}\n"
    return html_out, md_out


def split_list_items(inner: str) -> list[str]:
    """Split enumerate/itemize body on top-level \\item tokens."""
    items: list[str] = []
    depth = 0
    cur: list[str] = []
    i = 0
    tok_re = re.compile(r"\\begin\{(?:enumerate|itemize)\}|\\end\{(?:enumerate|itemize)\}|\\item(?![A-Za-z])")
    started = False
    while i < len(inner):
        m = tok_re.search(inner, i)
        if not m:
            if started:
                cur.append(inner[i:])
            break
        if started:
            cur.append(inner[i : m.start()])
        tok = m.group(0)
        if tok.startswith(r"\begin"):
            depth += 1
            if started:
                cur.append(tok)
        elif tok.startswith(r"\end"):
            depth = max(0, depth - 1)
            if started:
                cur.append(tok)
        elif tok == r"\item" and depth == 0:
            if started:
                items.append("".join(cur).strip())
                cur.clear()
            started = True
        else:
            if started:
                cur.append(tok)
        i = m.end()
    if cur and started:
        items.append("".join(cur).strip())
    return items


def render_prose_chunk(
    txt: str,
    labels: dict[str, tuple[str, str]],
    cite_order: dict[str, int],
    is_zh: bool = False,
) -> tuple[list[str], list[str]]:
    """Split text into blank-line separated paragraphs cleanly."""
    paras = [p.strip() for p in re.split(r"\n\s*\n+", txt) if p.strip()]
    h_list: list[str] = []
    m_list: list[str] = []
    skip_directives = {
        r"\clearpage",
        r"\onecolumngrid",
        r"\newpage",
        r"\widetext",
        r"\thispagestyle{empty}",
        r"\tableofcontents",
    }
    for p in paras:
        if p in skip_directives:
            continue
        conv_h = inline_tex_to_html(p, labels, cite_order, is_zh=is_zh)
        conv_m = inline_tex_to_md(p, labels, cite_order, is_zh=is_zh)
        if conv_h:
            h_list.append(f"<p>{conv_h}</p>")
        if conv_m:
            m_list.append(conv_m)
    return h_list, m_list


def _render_tikz_block(is_zh: bool) -> tuple[str, str]:
    """Render the SM plaquette orientation TikZ schematic via its pre-exported SVG."""
    img_src = "figures/sm_plaquette_orient.svg"
    if is_zh:
        alt_txt = "格面边界与内部环流定向示意图"
        zoom_title = "格面定向核示意图"
    else:
        alt_txt = "Plaquette rim and inner loop orientation diagram"
        zoom_title = "Plaquette Orientation Kernel"
    html_out = (
        "<div class='tikz-figure'>"
        f"<img class='svg-zoomable sm-tikz-img' src='{img_src}' alt='{alt_txt}' loading='lazy' "
        f"data-zoom-src='{img_src}' data-zoom-title='{zoom_title}' />"
        "</div>"
    )
    return html_out, f"\n![{zoom_title}]({img_src})\n"


def render_env_sequence(
    body: str,
    is_sm: bool,
    labels: dict[str, tuple[str, str]],
    cite_order: dict[str, int],
    eq_counter: list[int],
    thm_counters: dict[str, int],
    is_zh: bool = False,
    anchor_prefix: str = "",
) -> tuple[list[str], list[str]]:
    """Render mixed prose + equations + figures + tables + lists + theorems preserving exact order."""
    prefix = "S" if is_sm else ""
    html_parts: list[str] = []
    md_parts: list[str] = []
    pos = 0
    block_re = re.compile(
        r"\\begin\{(?P<env>equation\*?|align\*?|figure\*?|table|enumerate|itemize|theorem|lemma|proposition|corollary|remark|proof|center|tikzpicture)\}"
    )

    while pos < len(body):
        m = block_re.search(body, pos)
        if not m:
            h_p, m_p = render_prose_chunk(body[pos:], labels, cite_order, is_zh=is_zh)
            html_parts.extend(h_p)
            md_parts.extend(m_p)
            break

        if m.start() > pos:
            h_p, m_p = render_prose_chunk(body[pos : m.start()], labels, cite_order, is_zh=is_zh)
            html_parts.extend(h_p)
            md_parts.extend(m_p)

        env = m.group("env")
        depth = 1
        scan = m.end()
        open_pat = re.compile(rf"\\begin\{{{re.escape(env)}\}}|\\end\{{{re.escape(env)}\}}")
        end_pos = -1
        while scan < len(body):
            mm = open_pat.search(body, scan)
            if not mm:
                break
            if mm.group(0).startswith(r"\begin"):
                depth += 1
            else:
                depth -= 1
                if depth == 0:
                    end_pos = mm.start()
                    pos = mm.end()
                    break
            scan = mm.end()
        if end_pos == -1:
            pos = m.end()
            continue

        inner = body[m.end() : end_pos]

        if env in ("equation", "equation*", "align", "align*"):
            eh, em = render_display_math(env, inner, eq_counter, prefix, anchor_prefix=anchor_prefix)
            html_parts.append(eh)
            md_parts.append(em)
        elif env in ("figure", "figure*"):
            fh, fm = render_figure_block(inner, is_sm, labels, cite_order, is_zh=is_zh, anchor_prefix=anchor_prefix)
            html_parts.append(fh)
            md_parts.append(fm)
        elif env == "table":
            th, tm = render_table_block(inner, labels, cite_order, is_zh=is_zh, anchor_prefix=anchor_prefix)
            html_parts.append(th)
            md_parts.append(tm)
        elif env == "tikzpicture":
            th, tm = _render_tikz_block(is_zh=is_zh)
            html_parts.append(th)
            md_parts.append(tm)
        elif env == "center":
            if r"\begin{tikzpicture}" in inner:
                th, tm = _render_tikz_block(is_zh=is_zh)
                html_parts.append(th)
                md_parts.append(tm)
            elif r"\begin{tabular}" in inner:
                th, tm = render_table_block(inner, labels, cite_order, is_zh=is_zh, anchor_prefix=anchor_prefix)
                html_parts.append(th)
                md_parts.append(tm)
            else:
                ch, cm = render_env_sequence(
                    inner, is_sm, labels, cite_order, eq_counter, thm_counters,
                    is_zh=is_zh, anchor_prefix=anchor_prefix,
                )
                html_parts.extend(ch)
                md_parts.extend(cm)
        elif env in ("enumerate", "itemize"):
            tag = "ol" if env == "enumerate" else "ul"
            items = split_list_items(inner)
            li_html: list[str] = []
            li_md: list[str] = []
            for idx, item in enumerate(items, 1):
                ih, im = render_env_sequence(
                    item, is_sm, labels, cite_order, eq_counter, thm_counters,
                    is_zh=is_zh, anchor_prefix=anchor_prefix,
                )
                joined_h = "\n".join(ih)
                if len(ih) == 1 and ih[0].startswith("<p>") and ih[0].endswith("</p>"):
                    joined_h = ih[0][3:-4]
                li_html.append(f"<li>{joined_h}</li>")
                bullet = f"{idx}." if env == "enumerate" else "-"
                im_lines = [line for block in im if block.strip() for line in block.strip().splitlines()]
                md_txt = "\n   ".join(im_lines)
                li_md.append(f"{bullet} {md_txt}")
            html_parts.append(f"<{tag}>" + "".join(li_html) + f"</{tag}>")
            md_parts.append("\n".join(li_md))
        elif env in ("theorem", "lemma", "proposition", "corollary", "remark"):
            thm_counters[env] += 1
            num = f"{prefix}{thm_counters[env]}"
            title_opt, start_off = try_extract_bracket(inner, 0)
            body_raw = inner[start_off:]
            outer_only = strip_nested_math_envs(body_raw)
            lbl_m = re.search(r"\\label\{([^}]+)\}", outer_only)
            thm_id = f"{anchor_prefix}{env}-{num}"
            if lbl_m:
                thm_id = labels.get(lbl_m.group(1).strip(), (num, thm_id))[1]
            kind_lbl = CALLOUT_LABELS[is_zh][env]
            if title_opt:
                t_html = inline_tex_to_html(title_opt, labels, cite_order, is_zh=is_zh)
                t_md = inline_tex_to_md(title_opt, labels, cite_order, is_zh=is_zh)
                title_html = f"（{t_html}）" if is_zh else f" ({t_html})"
                title_md = f"（{t_md}）" if is_zh else f" ({t_md})"
            else:
                title_html = ""
                title_md = ""
            bh, bm = render_env_sequence(
                body_raw, is_sm, labels, cite_order, eq_counter, thm_counters,
                is_zh=is_zh, anchor_prefix=anchor_prefix,
            )
            html_parts.append(
                f"<div class='callout callout-{env}' id='{html.escape(thm_id)}'>"
                f"<div class='callout-title'>{html.escape(kind_lbl)} {html.escape(num)}{title_html}</div>"
                + "".join(bh)
                + "</div>"
            )
            bm_lines = [line for block in bm if block.strip() for line in block.strip().splitlines()]
            md_parts.append(
                f"\n<a id='{thm_id}'></a>\n\n> **{kind_lbl} {num}{title_md}.** "
                + "\n> ".join(bm_lines)
                + "\n"
            )
        elif env == "proof":
            kind_lbl = CALLOUT_LABELS[is_zh]["proof"]
            bh, bm = render_env_sequence(
                inner, is_sm, labels, cite_order, eq_counter, thm_counters,
                is_zh=is_zh, anchor_prefix=anchor_prefix,
            )
            html_parts.append(
                f"<div class='callout callout-proof'>"
                f"<div class='callout-title'>{html.escape(kind_lbl)}</div>"
                + "".join(bh)
                + "</div>"
            )
            bm_lines = [line for block in bm if block.strip() for line in block.strip().splitlines()]
            md_parts.append(
                f"\n> **{kind_lbl}.** "
                + "\n> ".join(bm_lines)
                + "\n"
            )

    return html_parts, md_parts


# ---------------------------------------------------------------------------
# High-level Main Text & SM parser (symmetric EN and ZH)
# ---------------------------------------------------------------------------

def extract_abstract(
    raw: str,
    labels: dict[str, tuple[str, str]],
    cite_order: dict[str, int],
    is_zh: bool = False,
) -> tuple[str, str]:
    """Extract and convert the LaTeX abstract environment into (html, md)."""
    a_m = re.search(r"\\begin\{abstract\}(.*?)\\end\{abstract\}", raw, flags=re.S)
    if not a_m:
        return "", ""
    inner = a_m.group(1).strip()
    h_paras, m_paras = render_prose_chunk(inner, labels, cite_order, is_zh=is_zh)
    return "".join(h_paras), "\n\n".join(m_paras)


def _infer_main_sec_key(lbl: str | None, sec_title_raw: str, idx: int) -> str:
    """Resolve canonical Main Text section key across EN and ZH manuscripts."""
    if lbl:
        return lbl
    if "Acknow" in sec_title_raw or "致谢" in sec_title_raw:
        return "Acknowledgments"
    if "Data" in sec_title_raw or "数据" in sec_title_raw or "代码" in sec_title_raw:
        return "DataAvailability"
    return f"sec-main-{idx + 1}"


def parse_main_tex(
    raw: str,
    labels: dict[str, tuple[str, str]],
    cite_order: dict[str, int],
    is_zh: bool = False,
    anchor_prefix: str = "",
) -> tuple[str, str, str, list[dict[str, object]]]:
    """Parse main.tex or main_zh.tex symmetrically into (title, abs_html, abs_md, sections)."""
    t_m = re.search(r"\\title\{", raw)
    if t_m:
        title_raw, _ = extract_braced(raw, t_m.end() - 1)
        title_txt = decode_latex_accents(strip_braces_keep_text(title_raw)).strip()
    else:
        title_txt = ""

    abs_html, abs_md = extract_abstract(raw, labels, cite_order, is_zh=is_zh)

    m_start = raw.find(r"\maketitle")
    if m_start != -1:
        body_start = m_start + len(r"\maketitle")
    else:
        b_doc = raw.find(r"\begin{document}")
        body_start = b_doc + len(r"\begin{document}") if b_doc != -1 else 0

    m_end = raw.find(r"\bibliography{", body_start)
    if m_end == -1:
        m_end = raw.find(r"\begin{thebibliography}", body_start)
    if m_end == -1:
        m_end = raw.find(r"\end{document}", body_start)
    if m_end == -1:
        m_end = len(raw)

    body = _strip_directive_wrappers(raw[body_start:m_end])

    sec_re = re.compile(
        r"(?:\\phantomsection\s*\\label\{(?P<lbl>[^}]+)\}\s*)?\\runinsection(?:\[[^\]]*\])?\{"
    )
    matches: list[tuple[str | None, int, str, int]] = []
    pos = 0
    while True:
        m = sec_re.search(body, pos)
        if not m:
            break
        title_arg, after = extract_braced(body, m.end() - 1)
        lbl = m.group("lbl")
        if not lbl:
            peek = skip_ws(body, after)
            lm = re.match(r"\\label\{([^}]+)\}", body[peek:])
            if lm:
                lbl = lm.group(1).strip()
                after = peek + lm.end()
        matches.append((lbl, m.start(), title_arg, after))
        pos = after

    eq_counter = [0]
    thm_counters = {"theorem": 0, "lemma": 0, "proposition": 0, "corollary": 0, "remark": 0}
    sections: list[dict[str, object]] = []

    for idx, (lbl, _st, sec_title_raw, after) in enumerate(matches):
        chunk_end = matches[idx + 1][1] if idx + 1 < len(matches) else len(body)
        chunk = body[after:chunk_end].strip()
        sec_key = _infer_main_sec_key(lbl, sec_title_raw, idx)
        sec_id = make_anchor(sec_key, anchor_prefix)
        title_html = inline_tex_to_html(sec_title_raw, labels, cite_order, is_zh=is_zh)
        title_md = inline_tex_to_md(sec_title_raw, labels, cite_order, is_zh=is_zh)
        html_blocks, md_blocks = render_env_sequence(
            chunk, False, labels, cite_order, eq_counter, thm_counters,
            is_zh=is_zh, anchor_prefix=anchor_prefix,
        )
        sections.append(
            {
                "key": sec_key,
                "id": sec_id,
                "title_html": title_html,
                "title_md": title_md,
                "html_blocks": html_blocks,
                "md_blocks": md_blocks,
            }
        )

    return title_txt, abs_html, abs_md, sections


def parse_sm_tex(
    raw: str,
    labels: dict[str, tuple[str, str]],
    cite_order: dict[str, int],
    is_zh: bool = False,
    anchor_prefix: str = "",
) -> list[dict[str, object]]:
    """Parse SM.tex or combined SM_zh_part{1,2}.tex symmetrically into structured SM sections."""
    toc_pos = raw.find(r"\tableofcontents")
    if toc_pos != -1:
        body = raw[toc_pos + len(r"\tableofcontents") :]
    elif (bd := raw.find(r"\begin{document}")) != -1:
        body = raw[bd + len(r"\begin{document}") :]
    else:
        body = raw
    end_doc = body.find(r"\end{document}")
    if end_doc != -1:
        body = body[:end_doc]
    body = _strip_directive_wrappers(body)

    sec_re = re.compile(r"(?:\\phantomsection\s*\\label\{(?P<ph>[^}]+)\}\s*)?\\section\{")
    sec_matches: list[tuple[str, str, int, int]] = []
    pos = 0
    while True:
        m = sec_re.search(body, pos)
        if not m:
            break
        title_raw, after = extract_braced(body, m.end() - 1)
        lbl = (m.group("ph") or "").strip()
        peek = skip_ws(body, after)
        lm = re.match(r"\\label\{([^}]+)\}", body[peek:])
        if lm:
            lbl = lm.group(1).strip()
            after = peek + lm.end()
        sec_matches.append((lbl, title_raw, m.start(), after))
        pos = after

    eq_counter = [0]
    thm_counters = {"theorem": 0, "lemma": 0, "proposition": 0, "corollary": 0, "remark": 0}
    sections: list[dict[str, object]] = []

    for s_idx, (lbl, title_raw, _st, after) in enumerate(sec_matches, 1):
        chunk_end = sec_matches[s_idx][2] if s_idx < len(sec_matches) else len(body)
        chunk = body[after:chunk_end].strip()
        roman = ROMAN_SECTIONS[s_idx - 1]
        base_id = lbl.replace(":", "-") if lbl else f"sec-S{s_idx}"
        sec_id = f"{anchor_prefix}{base_id}"
        title_html = inline_tex_to_html(title_raw, labels, cite_order, is_zh=is_zh)
        title_md = inline_tex_to_md(title_raw, labels, cite_order, is_zh=is_zh)

        sub_re = re.compile(
            r"(?:\\phantomsection\s*\\label\{(?P<ph>[^}]+)\}\s*)?\\(?P<kind>subsection|subsubsection)(?P<star>\*?)\{"
        )
        sub_matches: list[tuple[str, bool, str, str, int, int]] = []
        spos = 0
        sub_alpha = 0
        while True:
            sm = sub_re.search(chunk, spos)
            if not sm:
                break
            stitle, safter = extract_braced(chunk, sm.end() - 1)
            starred = bool(sm.group("star"))
            slbl = (sm.group("ph") or "").strip()
            speek = skip_ws(chunk, safter)
            slm = re.match(r"\\label\{([^}]+)\}", chunk[speek:])
            if slm:
                slbl = slm.group(1).strip()
                safter = speek + slm.end()
            sub_matches.append((sm.group("kind"), starred, slbl, stitle, sm.start(), safter))
            spos = safter

        html_blocks: list[str] = []
        md_blocks: list[str] = []
        lead_end = sub_matches[0][4] if sub_matches else len(chunk)
        if lead_end > 0:
            hb, mb = render_env_sequence(
                chunk[:lead_end], True, labels, cite_order, eq_counter, thm_counters,
                is_zh=is_zh, anchor_prefix=anchor_prefix,
            )
            html_parts_lead = hb
            html_blocks.extend(html_parts_lead)
            md_blocks.extend(mb)

        sub_toc: list[dict[str, str]] = []
        for k, (kind, starred, slbl, stitle, _sst, safter) in enumerate(sub_matches):
            nxt_start = sub_matches[k + 1][4] if k + 1 < len(sub_matches) else len(chunk)
            sub_body = chunk[safter:nxt_start].strip()
            sh_html = inline_tex_to_html(stitle, labels, cite_order, is_zh=is_zh)
            sh_md = inline_tex_to_md(stitle, labels, cite_order, is_zh=is_zh)
            if kind == "subsection" and not starred:
                sub_alpha += 1
                num_str = f"{roman}.{ALPHA_SUBSECTIONS[sub_alpha - 1]}"
                base_sid = slbl.replace(":", "-") if slbl else f"{base_id}-{ALPHA_SUBSECTIONS[sub_alpha - 1]}"
                sid = f"{anchor_prefix}{base_sid}"
                html_blocks.append(f"<h3 id='{html.escape(sid)}'>{html.escape(num_str)} {sh_html}</h3>")
                md_blocks.append(f"\n<a id='{sid}'></a>\n\n### {num_str} {sh_md}\n")
                sub_toc.append({"id": sid, "label": f"{num_str} {sh_html}"})
            else:
                sid = f"{anchor_prefix}{slbl.replace(':', '-')}" if slbl else ""
                id_attr = f" id='{html.escape(sid)}'" if sid else ""
                anchor_md = f"<a id='{sid}'></a>\n\n" if sid else ""
                html_blocks.append(f"<h4{id_attr}>{sh_html}</h4>")
                md_blocks.append(f"\n{anchor_md}#### {sh_md}\n")
            hb, mb = render_env_sequence(
                sub_body, True, labels, cite_order, eq_counter, thm_counters,
                is_zh=is_zh, anchor_prefix=anchor_prefix,
            )
            html_blocks.extend(hb)
            md_blocks.extend(mb)

        sections.append(
            {
                "key": lbl,
                "base_id": base_id,
                "id": sec_id,
                "roman": roman,
                "title_html": f"{roman}. {title_html}",
                "title_md": f"Sec. {roman}. {title_md}",
                "html_blocks": html_blocks,
                "md_blocks": md_blocks,
                "sub_toc": sub_toc,
            }
        )

    return sections


# ---------------------------------------------------------------------------
# Assemble final HTML and Markdown documents
# ---------------------------------------------------------------------------

def _format_zh_authors_and_affils() -> tuple[str, str]:
    """Render Chinese authors and affiliations cleanly from scripts/paper_zh.py."""
    authors_meta = paper_zh.META_ZH["authors"]
    author_chunks: list[str] = []
    for a in authors_meta:  # type: ignore[attr-defined]
        sup_parts = list(a["affils"])
        if a.get("note"):
            sup_parts.append(str(a["note"]))
        sup_html = f"<sup>{','.join(html.escape(x) for x in sup_parts)}</sup>"
        meta_links = [
            f"<a href='https://orcid.org/{html.escape(a['orcid'])}' target='_blank' rel='noopener'>ORCID</a>"
        ]
        if a.get("email"):
            em = html.escape(str(a["email"]))
            meta_links.append(f"<a href='mailto:{em}'>{em}</a>")
        author_chunks.append(f"{html.escape(str(a['name']))}{sup_html} ({', '.join(meta_links)})")

    affils_zh = " · ".join(
        f"<sup>{html.escape(str(k))}</sup>{html.escape(str(v))}"
        for k, v in paper_zh.META_ZH["affiliations"]  # type: ignore[attr-defined]
    )
    return "，".join(author_chunks), affils_zh


def render_html(
    title_en: str,
    abs_en_html: str,
    abs_zh_html: str,
    main_sections_en: list[dict[str, object]],
    main_sections_zh: list[dict[str, object]],
    sm_sections_en: list[dict[str, object]],
    sm_sections_zh: list[dict[str, object]],
    bib_entries: dict[str, dict[str, str]],
    cite_order: dict[str, int],
) -> str:
    """Render complete minimalist Distill/Monograph bilingual HTML document."""
    title_zh = str(paper_zh.META_ZH["title"])
    ref_count = len(cite_order)

    toc_main_items = [
        (
            f"<li><a href='#{se['id']}'>"
            f"<span class='only-en'>{se['title_html']}</span>"
            f"<span class='only-zh'>{sz['title_html']}</span>"
            f"</a></li>"
        )
        for se, sz in zip(main_sections_en, main_sections_zh)
    ]

    toc_sm_items: list[str] = []
    for se, sz in zip(sm_sections_en, sm_sections_zh):
        sub_links = "".join(
            f"<li><a class='only-en' href='#{ste['id']}'>{ste['label']}</a>"
            f"<a class='only-zh' href='#{stz['id']}'>{stz['label']}</a></li>"
            for ste, stz in zip(se["sub_toc"], sz["sub_toc"])  # type: ignore[arg-type]
        )
        sub_ul = f"<ul class='toc-sub'>{sub_links}</ul>" if sub_links else ""
        toc_sm_items.append(
            f"<li><a href='#{se['id']}'>"
            f"<span class='only-en'>{se['title_html']}</span>"
            f"<span class='only-zh'>{sz['title_html']}</span>"
            f"</a>{sub_ul}</li>"
        )

    toc_inner = (
        "<div class='toc-group-label'>"
        "<span class='only-en'>Main Text</span>"
        f"<span class='only-zh'>{html.escape(paper_zh.UI_ZH['toc_main'])}</span></div>"
        f"<ul>{''.join(toc_main_items)}</ul>"
        "<div class='toc-group-label'>"
        "<span class='only-en'>Supplemental Material</span>"
        f"<span class='only-zh'>{html.escape(paper_zh.UI_ZH['toc_sm'])}</span></div>"
        f"<ul>{''.join(toc_sm_items)}</ul>"
        "<div class='toc-group-label'>"
        "<span class='only-en'>References</span>"
        f"<span class='only-zh'>{html.escape(paper_zh.UI_ZH['toc_refs'])}</span></div>"
        "<ul><li><a href='#references'>"
        f"<span class='only-en'>Bibliography ({ref_count} entries)</span>"
        f"<span class='only-zh'>参考文献（{ref_count} 篇）</span></a></li></ul>"
    )

    authors_en = (
        "Shen-Hao Xu<sup>1</sup> (<a href='https://orcid.org/0009-0009-7186-9321' target='_blank' rel='noopener'>ORCID</a>), "
        "Yin-Kai Yu<sup>2,3,*</sup> (<a href='https://orcid.org/0009-0006-2589-2772' target='_blank' rel='noopener'>ORCID</a>, "
        "<a href='mailto:yuyinkai@iphy.ac.cn'>yuyinkai@iphy.ac.cn</a>), and "
        "Zhong-Chao Wei<sup>4,†</sup> (<a href='https://orcid.org/0000-0002-1708-4306' target='_blank' rel='noopener'>ORCID</a>, "
        "<a href='mailto:zcwei@thp.uni-koeln.de'>zcwei@thp.uni-koeln.de</a>)"
    )
    affils_en = (
        "<sup>1</sup>Tianjin University of Technology, Tianjin 300384, China · "
        "<sup>2</sup>Beijing National Laboratory for Condensed Matter Physics &amp; Institute of Physics, CAS, Beijing 100190, China · "
        "<sup>3</sup>University of Chinese Academy of Sciences, Beijing 100049, China · "
        "<sup>4</sup>Qingdao Binhai University, Qingdao 266555, China"
    )
    authors_zh, affils_zh = _format_zh_authors_and_affils()

    main_html_parts: list[str] = []
    for se, sz in zip(main_sections_en, main_sections_zh):
        en_content = "\n".join(se["html_blocks"])  # type: ignore[arg-type]
        zh_content = "\n".join(sz["html_blocks"])  # type: ignore[arg-type]
        main_html_parts.append(
            f"<section class='paper-sec' id='{se['id']}'>"
            f"<h2>"
            f"<span class='only-en'>{se['title_html']}</span>"
            f"<span class='only-zh' id='{sz['id']}'>{sz['title_html']}</span>"
            f"</h2>"
            f"<div class='only-en'>\n{en_content}\n</div>"
            f"<div class='only-zh'>\n{zh_content}\n</div>"
            f"</section>"
        )

    sm_html_parts: list[str] = []
    for se, sz in zip(sm_sections_en, sm_sections_zh):
        en_content = "\n".join(se["html_blocks"])  # type: ignore[arg-type]
        zh_content = "\n".join(sz["html_blocks"])  # type: ignore[arg-type]
        sm_html_parts.append(
            f"<details class='sm-accordion sm-sec' id='{se['id']}'>"
            f"<summary class='sm-summary'>"
            f"<h2>"
            f"<span class='only-en'>{se['title_html']}</span>"
            f"<span class='only-zh' id='{sz['id']}'>{sz['title_html']}</span>"
            f"</h2>"
            f"<span class='sm-chevron' aria-hidden='true'>"
            f"<span class='lbl-closed'><span class='only-en'>Expand</span><span class='only-zh'>展开</span></span>"
            f"<span class='lbl-open'><span class='only-en'>Collapse</span><span class='only-zh'>收起</span></span>"
            f"</span>"
            f"</summary>"
            f"<div class='sm-body'>"
            f"<div class='only-en'>\n{en_content}\n</div>"
            f"<div class='only-zh'>\n{zh_content}\n</div>"
            f"</div>"
            f"</details>"
        )

    ordered_keys = [k for k, _n in sorted(cite_order.items(), key=lambda kv: kv[1])]
    refs_html = "\n".join(format_bib_html(k, bib_entries[k], cite_order[k]) for k in ordered_keys)
    cite_paper_bib = (
        "@article{XuYuWei2026TambaraYamagami,\n"
        "  author  = {Xu, Shen-Hao and Yu, Yin-Kai and Wei, Zhong-Chao},\n"
        "  title   = {{Tambara--Yamagami} String-Nets Are Sign Problem-Free},\n"
        "  year    = {2026},\n"
        "  url     = {https://www.yykspace.com/tambara-yamagami-sign-free/},\n"
        "  note    = {Code, datasets, and Lean~4 formalization at https://github.com/YinkaiYu/tambara-yamagami-sign-free}\n"
        "}"
    )
    bib_json = json.dumps(cite_paper_bib)

    return f"""<!DOCTYPE html>
<html lang="en" data-lang="en" data-theme="light">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>{html.escape(title_en)}</title>
<link rel="stylesheet" href="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.css" crossorigin="anonymous" />
<style>
:root {{
  --bg: #fafaf8;
  --surface: #ffffff;
  --surface-alt: #f4f5f7;
  --text: #191c22;
  --muted: #586170;
  --border: #e4e7ec;
  --accent: #25346b;
  --accent-soft: #eef1f7;
  --callout-bg: #f7f8fb;
  --code-bg: #f1f3f6;
}}
html[data-theme="dark"] {{
  --bg: #101217;
  --surface: #161920;
  --surface-alt: #1d212b;
  --text: #e6e9ef;
  --muted: #98a2b3;
  --border: #282e3b;
  --accent: #8ab4f8;
  --accent-soft: #1b2436;
  --callout-bg: #191e29;
  --code-bg: #202531;
}}
html[data-lang="en"] .only-zh {{ display: none !important; }}
html[data-lang="zh"] .only-en {{ display: none !important; }}
* {{ box-sizing: border-box; }}
html {{ scroll-behavior: smooth; max-width: 100%; overflow-x: clip; }}
body {{
  margin: 0;
  max-width: 100%;
  overflow-x: clip;
  background: var(--bg);
  color: var(--text);
  font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", sans-serif;
  line-height: 1.76;
  font-size: 16.5px;
  -webkit-font-smoothing: antialiased;
}}
a {{ color: var(--accent); text-decoration: none; overflow-wrap: anywhere; }}
a:hover {{ text-decoration: underline; }}
code {{
  background: var(--code-bg);
  padding: 0.12em 0.36em;
  border-radius: 4px;
  font-size: 0.88em;
  overflow-wrap: anywhere;
}}
p {{ margin: 0 0 1.05rem; }}
p:last-child {{ margin-bottom: 0; }}
.topbar {{
  position: sticky;
  top: 0;
  z-index: 40;
  background: var(--surface);
  border-bottom: 1px solid var(--border);
}}
.topbar-inner {{
  max-width: 1260px;
  margin: 0 auto;
  padding: 0.65rem 1.15rem;
  display: flex;
  flex-wrap: wrap;
  gap: 0.5rem 0.9rem;
  align-items: center;
  justify-content: space-between;
}}
.brand {{
  font-family: Georgia, "Noto Serif", "Noto Serif SC", serif;
  font-weight: 700;
  font-size: 0.98rem;
  letter-spacing: -0.01em;
  color: var(--text);
  max-width: 460px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}}
.controls {{
  display: flex;
  flex-wrap: wrap;
  gap: 0.4rem;
  align-items: center;
}}
.btn, .pill-link {{
  display: inline-flex;
  align-items: center;
  gap: 0.3rem;
  border: 1px solid var(--border);
  background: var(--surface);
  color: var(--text);
  padding: 0.32rem 0.72rem;
  border-radius: 999px;
  font-size: 0.81rem;
  font-weight: 600;
  cursor: pointer;
  line-height: 1.25;
  transition: border-color 0.15s ease, color 0.15s ease, background-color 0.15s ease;
}}
.btn:hover:not(:disabled), .pill-link:hover {{
  border-color: var(--accent);
  color: var(--accent);
  text-decoration: none;
}}
.btn:disabled {{
  opacity: 0.42;
  cursor: default;
}}
.layout {{
  max-width: 1260px;
  margin: 0 auto;
  padding: 1.75rem 1.15rem 4.5rem;
  display: grid;
  grid-template-columns: 268px minmax(0, 1fr);
  gap: 2.2rem;
  align-items: start;
}}
.toc-sidebar {{
  position: sticky;
  top: 4.35rem;
  max-height: calc(100vh - 5.2rem);
  overflow-y: auto;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 10px;
  padding: 1rem 1.05rem 1.2rem;
  font-size: 0.83rem;
}}
.toc-sidebar ul {{ list-style: none; padding-left: 0; margin: 0.35rem 0 0.95rem; }}
.toc-sidebar ul.toc-sub {{ padding-left: 0.8rem; margin: 0.25rem 0 0.45rem; font-size: 0.79rem; }}
.toc-sidebar li {{ margin: 0.26rem 0; line-height: 1.42; }}
.toc-sidebar a {{ color: var(--muted); }}
.toc-sidebar a:hover {{ color: var(--accent); }}
.toc-group-label {{
  font-size: 0.7rem;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.08em;
  color: var(--accent);
  margin-top: 0.45rem;
}}
.mobile-toc {{
  display: none;
  margin-bottom: 1.25rem;
  background: var(--surface-alt);
  border: 1px solid var(--border);
  border-radius: 8px;
  padding: 0.65rem 0.9rem;
}}
.mobile-toc summary {{
  cursor: pointer;
  font-weight: 600;
  font-size: 0.9rem;
  color: var(--accent);
}}
.mobile-toc ul {{ list-style: none; padding-left: 0.45rem; margin: 0.45rem 0; font-size: 0.85rem; }}
.mobile-toc ul.toc-sub {{ padding-left: 0.85rem; margin: 0.2rem 0 0.35rem; font-size: 0.8rem; }}
.article-wrap {{
  min-width: 0;
  max-width: 100%;
  overflow-wrap: anywhere;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 12px;
  padding: 2.3rem 2.75rem;
}}
header.paper-header {{
  border-bottom: 1px solid var(--border);
  padding-bottom: 1.6rem;
  margin-bottom: 1.85rem;
}}
h1, h2 {{
  font-family: Georgia, "Noto Serif", "Noto Serif SC", "Source Han Serif SC", serif;
}}
h1 {{
  font-size: clamp(1.6rem, 2.7vw, 2.2rem);
  line-height: 1.24;
  letter-spacing: -0.015em;
  margin: 0 0 0.9rem;
  font-weight: 700;
}}
.authors {{ font-size: 0.97rem; margin-bottom: 0.45rem; }}
.affils {{ font-size: 0.84rem; color: var(--muted); margin-bottom: 1.25rem; line-height: 1.55; }}
.abstract-box {{
  background: var(--surface-alt);
  border-left: 3px solid var(--accent);
  border-radius: 6px;
  padding: 1rem 1.2rem;
  font-size: 0.96rem;
}}
.abstract-label {{
  font-size: 0.78rem;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.06em;
  color: var(--accent);
  margin-bottom: 0.35rem;
}}
.abstract-box p {{ margin: 0.45rem 0 0; }}
.abstract-box p:first-child {{ margin-top: 0; }}
h2 {{
  font-size: 1.34rem;
  font-weight: 700;
  color: var(--accent);
  border-bottom: 1px solid var(--border);
  padding-bottom: 0.35rem;
  margin: 2.15rem 0 1.05rem;
  scroll-margin-top: 4.6rem;
}}
h3 {{ font-size: 1.08rem; margin: 1.65rem 0 0.7rem; scroll-margin-top: 4.6rem; }}
h4 {{ font-size: 0.97rem; margin: 1.25rem 0 0.55rem; color: var(--muted); scroll-margin-top: 4.6rem; }}
section[id], details[id], span[id] {{ scroll-margin-top: 4.6rem; }}
.paper-sec, .sm-sec {{
  margin-bottom: 1.65rem;
  min-width: 0;
  max-width: 100%;
  content-visibility: auto;
  contain-intrinsic-size: auto 500px;
}}
.sm-accordion {{
  border: 1px solid var(--border);
  border-radius: 10px;
  background: var(--surface);
  margin-bottom: 0.9rem;
  scroll-margin-top: 4.6rem;
  overflow: clip;
}}
.sm-summary {{
  list-style: none;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 0.75rem;
  padding: 0.88rem 1.1rem;
  cursor: pointer;
  background: var(--surface-alt);
  user-select: none;
}}
.sm-summary::-webkit-details-marker {{ display: none; }}
.sm-summary h2 {{
  margin: 0;
  padding: 0;
  border: none;
  font-size: 1.07rem;
  line-height: 1.4;
  flex: 1 1 auto;
  min-width: 0;
}}
.sm-chevron {{
  flex: 0 0 auto;
  font-size: 0.75rem;
  font-weight: 600;
  color: var(--accent);
  border: 1px solid var(--border);
  background: var(--surface);
  border-radius: 999px;
  padding: 0.2rem 0.65rem;
}}
.sm-accordion[open] > .sm-summary {{
  border-bottom: 1px solid var(--border);
}}
.sm-accordion[open] > .sm-summary .lbl-closed {{ display: none; }}
.sm-accordion:not([open]) > .sm-summary .lbl-open {{ display: none; }}
.sm-body {{
  padding: 0.95rem 1.2rem 1.25rem;
  min-width: 0;
  max-width: 100%;
}}
.sm-divider {{
  margin: 2.8rem 0 1.25rem;
  padding-top: 1.5rem;
  border-top: 1px solid var(--border);
}}
.sm-divider-head {{
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 0.75rem;
}}
.sm-divider-head h2 {{
  margin: 0;
  padding: 0;
  border-bottom: none;
}}
.sm-toolbar {{
  display: flex;
  flex-wrap: wrap;
  gap: 0.45rem;
}}
.eq-row {{
  display: flex;
  align-items: center;
  gap: 0.75rem;
  margin: 1rem 0;
  min-width: 0;
  max-width: 100%;
  scroll-margin-top: 4.8rem;
}}
.math-scroll {{
  flex: 1 1 auto;
  min-width: 0;
  max-width: 100%;
  overflow-x: auto;
  overflow-y: hidden;
  padding: 0.2rem 0;
}}
.eq-num {{
  flex: 0 0 auto;
  font-size: 0.9rem;
  color: var(--muted);
  font-variant-numeric: tabular-nums;
}}
.fig-card {{
  margin: 1.65rem 0;
  padding: 1rem;
  min-width: 0;
  max-width: 100%;
  border: 1px solid var(--border);
  border-radius: 10px;
  background: var(--surface-alt);
  scroll-margin-top: 4.6rem;
}}
.fig-img-wrap {{
  position: relative;
  text-align: center;
  background: #ffffff;
  border: 1px solid var(--border);
  border-radius: 6px;
  padding: 0.75rem;
}}
.fig-card img, .sm-tikz-img {{
  max-width: 100%;
  height: auto;
  display: inline-block;
  cursor: zoom-in;
}}
.tikz-figure {{
  text-align: center;
  margin: 1.2rem auto;
  background: #ffffff;
  padding: 0.9rem;
  border: 1px solid var(--border);
  border-radius: 8px;
  max-width: 340px;
}}
.zoom-pill {{
  position: absolute;
  right: 0.65rem;
  bottom: 0.65rem;
  border: 1px solid #d0d5dd;
  background: rgba(255, 255, 255, 0.94);
  color: #191c22;
  border-radius: 999px;
  padding: 0.22rem 0.62rem;
  font-size: 0.74rem;
  font-weight: 600;
  cursor: pointer;
}}
.zoom-pill:hover {{
  border-color: #25346b;
  color: #25346b;
}}
.fig-card figcaption, .table-card figcaption {{
  margin-top: 0.85rem;
  font-size: 0.9rem;
  line-height: 1.64;
  color: var(--text);
}}
.table-card {{
  margin: 1.5rem 0;
  padding: 0.95rem;
  max-width: 100%;
  min-width: 0;
  border: 1px solid var(--border);
  border-radius: 10px;
  background: var(--surface-alt);
  scroll-margin-top: 4.6rem;
}}
.table-scroll {{
  width: 100%;
  max-width: 100%;
  overflow-x: auto;
  -webkit-overflow-scrolling: touch;
}}
table {{
  width: max-content;
  min-width: 100%;
  border-collapse: collapse;
  font-size: 0.86rem;
  font-variant-numeric: tabular-nums;
  background: var(--surface);
}}
th, td {{
  border: 1px solid var(--border);
  padding: 0.44rem 0.65rem;
  text-align: left;
  vertical-align: top;
}}
thead th {{
  background: var(--accent-soft);
  font-weight: 700;
}}
.callout {{
  margin: 1.2rem 0;
  padding: 0.9rem 1.15rem;
  min-width: 0;
  max-width: 100%;
  border-left: 3px solid var(--accent);
  background: var(--callout-bg);
  border-radius: 6px;
  scroll-margin-top: 4.6rem;
}}
.callout-title {{
  font-family: Georgia, "Noto Serif", "Noto Serif SC", serif;
  font-weight: 700;
  color: var(--accent);
  margin-bottom: 0.4rem;
}}
.refs-head {{
  display: flex;
  flex-wrap: wrap;
  align-items: baseline;
  justify-content: space-between;
  gap: 0.75rem;
  margin-top: 2.2rem;
  margin-bottom: 0.9rem;
  border-bottom: 1px solid var(--border);
  padding-bottom: 0.35rem;
}}
.refs-head h2 {{
  margin: 0;
  padding: 0;
  border-bottom: none;
  flex: 1 1 auto;
}}
ol.ref-list {{
  list-style: none;
  padding-left: 0;
  font-size: 0.88rem;
  line-height: 1.62;
}}
ol.ref-list li {{
  margin: 0.48rem 0;
  display: flex;
  gap: 0.55rem;
  scroll-margin-top: 4.6rem;
}}
.ref-num {{ font-weight: 700; color: var(--accent); flex: 0 0 2.35rem; font-variant-numeric: tabular-nums; }}
.modal-backdrop {{
  position: fixed;
  inset: 0;
  z-index: 90;
  background: rgba(16, 18, 23, 0.74);
  display: none;
  align-items: center;
  justify-content: center;
  padding: 1rem;
}}
.modal-backdrop.open {{ display: flex; }}
.modal-card {{
  background: var(--surface);
  color: var(--text);
  border: 1px solid var(--border);
  border-radius: 10px;
  max-width: 96vw;
  max-height: 93vh;
  overflow: auto;
  padding: 0.95rem 1.15rem;
}}
.lightbox-card {{
  display: flex;
  flex-direction: column;
  overflow: hidden;
  max-width: 95vw;
  max-height: 93vh;
}}
.lightbox-header {{
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: center;
  gap: 0.65rem 1rem;
  margin-bottom: 0.65rem;
  flex: 0 0 auto;
}}
.lightbox-controls {{
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 0.35rem;
}}
.zoom-pct {{
  min-width: 3.1rem;
  text-align: center;
  font-size: 0.8rem;
  font-weight: 600;
  color: var(--muted);
  font-variant-numeric: tabular-nums;
}}
.lightbox-img-box {{
  background: #ffffff;
  border: 1px solid var(--border);
  padding: 0.75rem;
  border-radius: 6px;
  overflow: auto;
  max-width: 90vw;
  max-height: 80vh;
  flex: 1 1 auto;
}}
.lightbox-img-box img {{
  display: block;
  margin: 0 auto;
  max-width: none;
  max-height: none;
}}
pre.bib-pre {{
  background: var(--code-bg);
  border: 1px solid var(--border);
  padding: 0.9rem;
  border-radius: 6px;
  overflow-x: auto;
  font-size: 0.8rem;
  max-width: 82vw;
  max-height: 60vh;
  margin: 0;
}}
@media (max-width: 1039px) {{
  .layout {{ grid-template-columns: minmax(0, 1fr); padding: 0.75rem 0.5rem 2.5rem; gap: 0; }}
  .toc-sidebar {{ display: none; }}
  .mobile-toc {{ display: block; }}
  .article-wrap {{ padding: 1.1rem 0.85rem; border-radius: 8px; }}
  .sm-summary {{ padding: 0.75rem 0.85rem; }}
  .sm-body {{ padding: 0.55rem 0.8rem 1rem; }}
  .brand {{ max-width: 165px; }}
  .topbar-inner {{ padding: 0.55rem 0.7rem; }}
}}
</style>
</head>
<body>
<nav class="topbar">
  <div class="topbar-inner">
    <div class="brand">
      <span class="only-en">Tambara–Yamagami String-Nets</span>
      <span class="only-zh">{html.escape(title_zh)}</span>
    </div>
    <div class="controls">
      <button type="button" id="langToggle" class="btn" aria-label="Toggle language">EN / 中文</button>
      <button type="button" id="themeToggle" class="btn" aria-label="Toggle color theme">Dark</button>
      <button type="button" id="bibOpenBtn" class="btn">BibTeX</button>
      <a class="pill-link" href="main.pdf" target="_blank" rel="noopener">PDF</a>
      <a class="pill-link" href="https://github.com/YinkaiYu/tambara-yamagami-sign-free" target="_blank" rel="noopener">GitHub</a>
    </div>
  </div>
</nav>

<div class="layout">
  <aside class="toc-sidebar" aria-label="Table of Contents">
    {toc_inner}
  </aside>

  <main class="article-wrap">
    <details class="mobile-toc">
      <summary>
        <span class="only-en">Table of Contents</span>
        <span class="only-zh">{html.escape(paper_zh.UI_ZH['toc_summary'])}</span>
      </summary>
      {toc_inner}
    </details>

    <header class="paper-header">
      <h1>
        <span class="only-en">{html.escape(title_en)}</span>
        <span class="only-zh">{html.escape(title_zh)}</span>
      </h1>
      <div class="authors">
        <span class="only-en">{authors_en}</span>
        <span class="only-zh">{authors_zh}</span>
      </div>
      <div class="affils">
        <span class="only-en">{affils_en}</span>
        <span class="only-zh">{affils_zh}</span>
      </div>
      <div class="abstract-box">
        <div class="abstract-label">
          <span class="only-en">Abstract</span>
          <span class="only-zh">{html.escape(paper_zh.UI_ZH['abstract_label'])}</span>
        </div>
        <div class="only-en">{abs_en_html}</div>
        <div class="only-zh">{abs_zh_html}</div>
      </div>
    </header>

    <article id="main-text">
      {''.join(main_html_parts)}
    </article>

    <section class="sm-divider" id="supplemental-material">
      <div class="sm-divider-head">
        <h2>
          <span class="only-en">Supplemental Material</span>
          <span class="only-zh">{html.escape(paper_zh.UI_ZH['sm_label'])}</span>
        </h2>
        <div class="sm-toolbar">
          <button type="button" id="smExpandAll" class="btn">
            <span class="only-en">Expand All</span><span class="only-zh">全部展开</span>
          </button>
          <button type="button" id="smCollapseAll" class="btn">
            <span class="only-en">Collapse All</span><span class="only-zh">全部收起</span>
          </button>
        </div>
      </div>
    </section>

    <article id="sm-text">
      {''.join(sm_html_parts)}
    </article>

    <section id="references">
      <div class="refs-head">
        <h2>
          <span class="only-en">References</span>
          <span class="only-zh">{html.escape(paper_zh.UI_ZH['refs_label'])}</span>
        </h2>
        <a class="pill-link" href="references.bib" download="references.bib">
          <span class="only-en">Download cited references (.bib)</span>
          <span class="only-zh">下载参考文献 (.bib)</span>
        </a>
      </div>
      <ol class="ref-list">
        {refs_html}
      </ol>
    </section>
  </main>
</div>

<div class="modal-backdrop" id="lightboxModal" role="dialog" aria-modal="true" aria-label="Figure Lightbox">
  <div class="modal-card lightbox-card">
    <div class="lightbox-header">
      <strong id="lightboxTitle">Figure</strong>
      <div class="lightbox-controls">
        <button type="button" id="lightboxZoomOut" class="btn" aria-label="Zoom out">−</button>
        <span id="lightboxZoomPct" class="zoom-pct">100%</span>
        <button type="button" id="lightboxZoomIn" class="btn" aria-label="Zoom in">+</button>
        <button type="button" id="lightboxZoomFit" class="btn">
          <span class="only-en">Fit</span><span class="only-zh">{html.escape(paper_zh.UI_ZH['fit'])}</span>
        </button>
        <button type="button" id="lightboxClose" class="btn">
          <span class="only-en">Close</span><span class="only-zh">{html.escape(paper_zh.UI_ZH['close'])}</span>
        </button>
      </div>
    </div>
    <div class="lightbox-img-box" id="lightboxImgBox">
      <img id="lightboxImg" src="" alt="Zoomed figure" />
    </div>
  </div>
</div>

<div class="modal-backdrop" id="bibModal" role="dialog" aria-modal="true" aria-label="Cite This Paper (BibTeX)">
  <div class="modal-card">
    <div style="display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:0.75rem;margin-bottom:0.65rem;">
      <strong>
        <span class="only-en">Cite This Paper (BibTeX)</span>
        <span class="only-zh">引用本文（BibTeX）</span>
      </strong>
      <div style="display:flex;gap:0.4rem;">
        <button type="button" id="bibCopyBtn" class="btn">
          <span class="only-en">Copy BibTeX</span><span class="only-zh">{html.escape(paper_zh.UI_ZH['copy_bib'])}</span>
        </button>
        <button type="button" id="bibCloseBtn" class="btn">
          <span class="only-en">Close</span><span class="only-zh">{html.escape(paper_zh.UI_ZH['close'])}</span>
        </button>
      </div>
    </div>
    <pre class="bib-pre" id="bibPre"></pre>
  </div>
</div>

<script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/katex.min.js" crossorigin="anonymous"></script>
<script defer src="https://cdn.jsdelivr.net/npm/katex@0.16.11/dist/contrib/auto-render.min.js" crossorigin="anonymous"></script>
<script>
(function() {{
  const root = document.documentElement;
  const savedLang = localStorage.getItem("ty_lang");
  const savedTheme = localStorage.getItem("ty_theme");
  if (savedLang === "zh" || savedLang === "en") root.setAttribute("data-lang", savedLang);
  if (savedTheme === "dark" || savedTheme === "light") root.setAttribute("data-theme", savedTheme);

  const langBtn = document.getElementById("langToggle");
  const themeBtn = document.getElementById("themeToggle");
  function syncBtnLabels() {{
    const isZh = root.getAttribute("data-lang") === "zh";
    const isDark = root.getAttribute("data-theme") === "dark";
    langBtn.textContent = isZh ? "EN" : "中文";
    themeBtn.textContent = isZh ? (isDark ? "浅色" : "深色") : (isDark ? "Light" : "Dark");
  }}
  syncBtnLabels();

  const KATEX_MACROS = {{
    "\\\\Tr": "\\\\operatorname{{Tr}}",
    "\\\\diag": "\\\\operatorname{{diag}}",
    "\\\\dd": "\\\\mathrm{{d}}",
    "\\\\ee": "\\\\mathrm{{e}}",
    "\\\\ii": "\\\\mathrm{{i}}",
    "\\\\sgn": "\\\\operatorname{{sgn}}",
    "\\\\nnz": "\\\\operatorname{{nnz}}",
    "\\\\Hom": "\\\\operatorname{{Hom}}",
    "\\\\Var": "\\\\operatorname{{Var}}",
    "\\\\GL": "\\\\operatorname{{GL}}",
    "\\\\dist": "\\\\operatorname{{dist}}",
    "\\\\trans": "\\\\mathsf{{T}}",
    "\\\\hc": "\\\\dagger"
  }};
  const KATEX_DELIMS = [
    {{left: "$$", right: "$$", display: true}},
    {{left: "$", right: "$", display: false}}
  ];

  function renderMathInContainer(el) {{
    if (!el || typeof renderMathInElement !== "function") return;
    const lang = root.getAttribute("data-lang") === "zh" ? "zh" : "en";
    const key = lang === "zh" ? "katexZh" : "katexEn";
    if (el.dataset[key] === "1") return;
    const hiddenCls = lang === "zh" ? "only-en" : "only-zh";
    renderMathInElement(el, {{
      delimiters: KATEX_DELIMS,
      macros: KATEX_MACROS,
      output: "html",
      ignoredClasses: ["katex", hiddenCls],
      throwOnError: false
    }});
    el.dataset[key] = "1";
  }}

  function renderActiveVisibleMath() {{
    [
      document.querySelector(".toc-sidebar"),
      document.querySelector("details.mobile-toc"),
      document.querySelector("header.paper-header"),
      document.getElementById("main-text"),
      document.getElementById("supplemental-material"),
      document.getElementById("references")
    ].forEach(renderMathInContainer);
    document.querySelectorAll("details.sm-accordion > summary.sm-summary").forEach(renderMathInContainer);
    document.querySelectorAll("details.sm-accordion[open] > .sm-body").forEach(renderMathInContainer);
  }}

  function ensureTargetLanguage(target) {{
    const inZh = Boolean(target.closest(".only-zh"));
    const inEn = Boolean(target.closest(".only-en"));
    const cur = root.getAttribute("data-lang") === "zh" ? "zh" : "en";
    if (inZh && cur !== "zh") {{
      root.setAttribute("data-lang", "zh");
      localStorage.setItem("ty_lang", "zh");
      syncBtnLabels();
      renderActiveVisibleMath();
    }} else if (inEn && cur !== "en") {{
      root.setAttribute("data-lang", "en");
      localStorage.setItem("ty_lang", "en");
      syncBtnLabels();
      renderActiveVisibleMath();
    }}
  }}

  function openAndJumpToHash(hashStr) {{
    if (!hashStr || hashStr.length < 2) return false;
    const id = decodeURIComponent(hashStr.slice(1));
    const target = document.getElementById(id);
    if (!target) return false;
    ensureTargetLanguage(target);
    const acc = target.closest("details.sm-accordion");
    if (acc) {{
      if (!acc.open) acc.open = true;
      renderMathInContainer(acc.querySelector(".sm-body"));
    }}
    const mobileToc = document.querySelector("details.mobile-toc");
    if (mobileToc && mobileToc.open && !mobileToc.contains(target)) {{
      mobileToc.open = false;
    }}
    target.scrollIntoView({{ block: "start" }});
    return true;
  }}

  langBtn.addEventListener("click", () => {{
    const nxt = root.getAttribute("data-lang") === "zh" ? "en" : "zh";
    root.setAttribute("data-lang", nxt);
    localStorage.setItem("ty_lang", nxt);
    syncBtnLabels();
    renderActiveVisibleMath();
  }});
  themeBtn.addEventListener("click", () => {{
    const nxt = root.getAttribute("data-theme") === "dark" ? "light" : "dark";
    root.setAttribute("data-theme", nxt);
    localStorage.setItem("ty_theme", nxt);
    syncBtnLabels();
  }});

  document.querySelectorAll("details.sm-accordion").forEach(acc => {{
    acc.addEventListener("toggle", () => {{
      if (acc.open) renderMathInContainer(acc.querySelector(".sm-body"));
    }});
  }});

  document.getElementById("smExpandAll").addEventListener("click", () => {{
    const list = Array.from(document.querySelectorAll("details.sm-accordion"));
    let i = 0;
    function step() {{
      if (i >= list.length) return;
      const d = list[i++];
      d.open = true;
      renderMathInContainer(d.querySelector(".sm-body"));
      setTimeout(step, 0);
    }}
    step();
  }});
  document.getElementById("smCollapseAll").addEventListener("click", () => {{
    document.querySelectorAll("details.sm-accordion").forEach(d => {{ d.open = false; }});
  }});

  document.addEventListener("click", (e) => {{
    const a = e.target.closest("a[href^='#']");
    if (!a) return;
    const href = a.getAttribute("href");
    if (href && href.length > 1) {{
      e.preventDefault();
      if (openAndJumpToHash(href)) history.replaceState(null, "", href);
    }}
  }});
  window.addEventListener("hashchange", () => openAndJumpToHash(window.location.hash));

  // True vector SVG Lightbox with viewport dynamic fit and 100%-300% zoom
  const lbModal = document.getElementById("lightboxModal");
  const lbImg = document.getElementById("lightboxImg");
  const lbImgBox = document.getElementById("lightboxImgBox");
  const lbTitle = document.getElementById("lightboxTitle");
  const lbZoomOut = document.getElementById("lightboxZoomOut");
  const lbZoomIn = document.getElementById("lightboxZoomIn");
  const lbZoomFit = document.getElementById("lightboxZoomFit");
  const lbZoomPct = document.getElementById("lightboxZoomPct");
  const LB_MIN = 1.0;
  const LB_MAX = 3.0;
  const LB_STEP = 0.25;
  let lbBaseW = 800;
  let lbBaseH = 600;
  let lbZoom = 1.0;

  function computeLightboxBaseSize() {{
    const natW = lbImg.naturalWidth || 800;
    const natH = lbImg.naturalHeight || 600;
    const maxW = Math.max(280, window.innerWidth * 0.85 - 28);
    const maxH = Math.max(240, window.innerHeight * 0.78 - 28);
    const ratio = natW / natH;
    if (maxW / maxH > ratio) {{
      lbBaseH = maxH;
      lbBaseW = lbBaseH * ratio;
    }} else {{
      lbBaseW = maxW;
      lbBaseH = lbBaseW / ratio;
    }}
  }}

  function applyLightboxZoom() {{
    lbZoom = Math.min(LB_MAX, Math.max(LB_MIN, lbZoom));
    lbImg.style.width = Math.round(lbBaseW * lbZoom) + "px";
    lbImg.style.height = Math.round(lbBaseH * lbZoom) + "px";
    lbZoomPct.textContent = Math.round(lbZoom * 100) + "%";
    lbZoomOut.disabled = lbZoom <= LB_MIN + 1e-6;
    lbZoomIn.disabled = lbZoom >= LB_MAX - 1e-6;
  }}

  lbImg.addEventListener("load", () => {{
    computeLightboxBaseSize();
    applyLightboxZoom();
    lbImgBox.scrollTop = 0;
    lbImgBox.scrollLeft = 0;
  }});

  function openLightbox(src, title) {{
    lbZoom = 1.0;
    lbImg.style.width = "";
    lbImg.style.height = "";
    lbTitle.textContent = title || "Figure";
    lbModal.classList.add("open");
    lbImg.src = src;
    if (lbImg.complete && lbImg.naturalWidth > 0) {{
      computeLightboxBaseSize();
      applyLightboxZoom();
    }}
  }}

  lbZoomOut.addEventListener("click", () => {{
    lbZoom -= LB_STEP;
    applyLightboxZoom();
  }});
  lbZoomIn.addEventListener("click", () => {{
    lbZoom += LB_STEP;
    applyLightboxZoom();
  }});
  lbZoomFit.addEventListener("click", () => {{
    lbZoom = 1.0;
    computeLightboxBaseSize();
    applyLightboxZoom();
    lbImgBox.scrollTop = 0;
    lbImgBox.scrollLeft = 0;
  }});
  window.addEventListener("resize", () => {{
    if (lbModal.classList.contains("open")) {{
      computeLightboxBaseSize();
      applyLightboxZoom();
    }}
  }});

  document.querySelectorAll("[data-zoom-src],[data-zoom-target]").forEach(el => {{
    el.addEventListener("click", () => {{
      const src = el.getAttribute("data-zoom-src") || el.getAttribute("data-zoom-target");
      const title = el.getAttribute("data-zoom-title") || "Figure";
      if (src) openLightbox(src, title);
    }});
  }});
  document.getElementById("lightboxClose").addEventListener("click", () => lbModal.classList.remove("open"));
  lbModal.addEventListener("click", (e) => {{ if (e.target === lbModal) lbModal.classList.remove("open"); }});

  // BibTeX modal
  const BIB_TEXT = {bib_json};
  const bibModal = document.getElementById("bibModal");
  const bibPre = document.getElementById("bibPre");
  bibPre.textContent = BIB_TEXT;
  document.getElementById("bibOpenBtn").addEventListener("click", () => bibModal.classList.add("open"));
  document.getElementById("bibCloseBtn").addEventListener("click", () => bibModal.classList.remove("open"));
  bibModal.addEventListener("click", (e) => {{ if (e.target === bibModal) bibModal.classList.remove("open"); }});
  const copyBtn = document.getElementById("bibCopyBtn");
  const copyOrigHtml = copyBtn.innerHTML;
  copyBtn.addEventListener("click", async () => {{
    let copied = false;
    try {{
      if (navigator.clipboard && navigator.clipboard.writeText) {{
        await navigator.clipboard.writeText(BIB_TEXT);
        copied = true;
      }}
    }} catch (_) {{}}
    if (!copied) {{
      try {{
        const ta = document.createElement("textarea");
        ta.value = BIB_TEXT;
        ta.style.position = "fixed";
        ta.style.opacity = "0";
        document.body.appendChild(ta);
        ta.select();
        copied = document.execCommand("copy");
        document.body.removeChild(ta);
      }} catch (_) {{}}
    }}
    if (copied) {{
      const isZh = root.getAttribute("data-lang") === "zh";
      copyBtn.textContent = isZh ? "已复制" : "Copied!";
      setTimeout(() => {{ copyBtn.innerHTML = copyOrigHtml; }}, 1500);
    }}
  }});

  document.addEventListener("keydown", (e) => {{
    if (e.key === "Escape") {{
      lbModal.classList.remove("open");
      bibModal.classList.remove("open");
    }}
  }});

  window.addEventListener("DOMContentLoaded", () => {{
    if (window.location.hash) openAndJumpToHash(window.location.hash);
    renderActiveVisibleMath();
  }});
}})();
</script>
</body>
</html>
"""


def render_markdown(
    title_en: str,
    abs_en_md: str,
    abs_zh_md: str,
    main_sections_en: list[dict[str, object]],
    main_sections_zh: list[dict[str, object]],
    sm_sections_en: list[dict[str, object]],
    bib_entries: dict[str, dict[str, str]],
    cite_order: dict[str, int],
) -> str:
    """Render clean Markdown manuscript with relative SVG figure links and bibliography."""
    title_zh = str(paper_zh.META_ZH["title"])
    lines: list[str] = [
        f"# {title_en}",
        "",
        f"**{title_zh}**",
        "",
        "**Authors:** Shen-Hao Xu, Yin-Kai Yu (`yuyinkai@iphy.ac.cn`), and Zhong-Chao Wei (`zcwei@thp.uni-koeln.de`)",
        "**作者：** 徐绅毫、余荫铠（通讯作者）、魏忠超（共同通讯作者）",
        "",
        "**Links:** [Compiled PDF](main.pdf) · [BibTeX](references.bib) · [Online Reader](https://www.yykspace.com/tambara-yamagami-sign-free/)",
        "",
        "## Abstract",
        "",
        abs_en_md,
        "",
        "### 中文摘要",
        "",
        abs_zh_md,
        "",
        "## Contents",
        "",
    ]
    for se, sz in zip(main_sections_en, main_sections_zh):
        lines.append(f"- [{se['title_md']}](#{se['id']}) / {sz['title_md']}")
    lines.append("- **Supplemental Material**")
    for s in sm_sections_en:
        lines.append(f"  - [{s['title_md']}](#{s['id']})")
    lines.append("- [References](#references)")
    lines.append("")

    for se in main_sections_en:
        lines.append(f"<a id='{se['id']}'></a>")
        lines.append(f"## {se['title_md']}")
        lines.append("")
        lines.extend(se["md_blocks"])  # type: ignore[arg-type]
        lines.append("")

    lines.append("---")
    lines.append("")
    lines.append("<a id='supplemental-material'></a>")
    lines.append("## Supplemental Material")
    lines.append("")
    for s in sm_sections_en:
        lines.append(f"<a id='{s['id']}'></a>")
        lines.append(f"## {s['title_md']}")
        lines.append("")
        lines.extend(s["md_blocks"])  # type: ignore[arg-type]
        lines.append("")

    lines.append("<a id='references'></a>")
    lines.append("## References")
    lines.append("")
    ordered_keys = [k for k, _n in sorted(cite_order.items(), key=lambda kv: kv[1])]
    for k in ordered_keys:
        lines.append(format_bib_md(k, bib_entries[k], cite_order[k]))
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


# ---------------------------------------------------------------------------
# Permanent Structural RSI Gates (--check)
# ---------------------------------------------------------------------------

class _HTMLBalanceChecker(HTMLParser):
    """Verify balanced structural HTML tags across the generated document."""

    WATCH_TAGS = {
        "section", "div", "details", "figure", "table", "article", "main",
        "header", "aside", "nav", "summary", "thead", "tbody", "tr", "ul", "ol", "li",
    }

    def __init__(self) -> None:
        super().__init__(convert_charrefs=False)
        self.stack: list[tuple[str, tuple[int, int]]] = []
        self.errors: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag in self.WATCH_TAGS:
            self.stack.append((tag, self.getpos()))

    def handle_endtag(self, tag: str) -> None:
        if tag not in self.WATCH_TAGS:
            return
        if not self.stack:
            self.errors.append(f"Extra closing </{tag}> at line {self.getpos()[0]}")
            return
        if self.stack[-1][0] != tag:
            self.errors.append(
                f"Tag mismatch: open <{self.stack[-1][0]}> (line {self.stack[-1][1][0]}) vs "
                f"close </{tag}> (line {self.getpos()[0]})"
            )
            while self.stack and self.stack[-1][0] != tag:
                self.stack.pop()
            if self.stack:
                self.stack.pop()
            return
        self.stack.pop()

    def finish(self) -> list[str]:
        for tag, pos in self.stack:
            self.errors.append(f"Unclosed <{tag}> opened at line {pos[0]}")
        return self.errors


def run_check(
    html_text: str,
    md_text: str,
    cite_order: dict[str, int],
    cite_order_zh: dict[str, int],
    bib_entries: dict[str, dict[str, str]],
    main_sections_en: list[dict[str, object]],
    main_sections_zh: list[dict[str, object]],
    sm_sections_en: list[dict[str, object]],
    sm_sections_zh: list[dict[str, object]],
) -> int:
    """Run all structural, bilingual parity, escaping, anchor, citation, and asset checks."""
    errors: list[str] = []
    if not OUT_HTML.exists():
        errors.append(f"Missing generated file: {OUT_HTML}")
    elif OUT_HTML.read_text(encoding="utf-8") != html_text:
        errors.append(f"Out-of-sync {OUT_HTML}; run python scripts/export_paper.py")

    if not OUT_MD.exists():
        errors.append(f"Missing generated file: {OUT_MD}")
    elif OUT_MD.read_text(encoding="utf-8") != md_text:
        errors.append(f"Out-of-sync {OUT_MD}; run python scripts/export_paper.py")

    body_only = html_text.split("<script", 1)[0]

    # 1. HTMLParser balanced-tag check
    bal = _HTMLBalanceChecker()
    bal.feed(html_text)
    bal.close()
    errors.extend(bal.finish())

    # 2. Zero raw '<' or '>' inside $$...$$ display math blocks
    for m in re.finditer(r"\$\$(.*?)\$\$", body_only, flags=re.S):
        math_chunk = m.group(1)
        if "<" in math_chunk or ">" in math_chunk:
            snippet = math_chunk.strip().replace("\n", " ")[:90]
            errors.append(f"Raw '<' or '>' inside display math $$...$$: {snippet!r}")

    # 3. Exact 1-to-1 EN vs ZH section count and SM subsection count parity
    if len(main_sections_en) != len(main_sections_zh):
        errors.append(
            f"Main section count mismatch: EN={len(main_sections_en)} vs ZH={len(main_sections_zh)}"
        )
    if len(sm_sections_en) != len(sm_sections_zh):
        errors.append(
            f"SM section count mismatch: EN={len(sm_sections_en)} vs ZH={len(sm_sections_zh)}"
        )
    for se, sz in zip(sm_sections_en, sm_sections_zh):
        n_en = len(se["sub_toc"])  # type: ignore[arg-type]
        n_zh = len(sz["sub_toc"])  # type: ignore[arg-type]
        if n_en != n_zh:
            errors.append(
                f"SM subsection count mismatch in {se['id']}: EN={n_en} vs ZH={n_zh}"
            )

    # 4. Exact Chinese title, BibTeX modal key, and zero clutter strings
    expected_zh_title = "Tambara–Yamagami 弦网是无符号问题的"
    if paper_zh.META_ZH.get("title") != expected_zh_title:
        errors.append(f"paper_zh.META_ZH['title'] must be {expected_zh_title!r}")
    if expected_zh_title not in html_text:
        errors.append(f"Missing exact Chinese title {expected_zh_title!r} in main.html")
    if "XuYuWei2026TambaraYamagami" not in html_text:
        errors.append("Missing BibTeX entry key 'XuYuWei2026TambaraYamagami' in main.html")
    for banned in BANNED_CLUTTER_STRINGS:
        if banned in html_text:
            errors.append(f"Forbidden clutter/CSS string present in main.html: {banned!r}")

    # 5. Unique IDs and zero broken #anchor links (in both main.html and main.md)
    id_list = re.findall(r"""\bid=['"]([^'"]+)['"]""", body_only)
    dup_ids = [k for k, cnt in Counter(id_list).items() if cnt > 1]
    for d in dup_ids:
        errors.append(f"Duplicate DOM id='{d}' in main.html")
    all_ids = set(id_list)
    for target in re.findall(r"""href=['"]#([^'"]+)['"]""", body_only):
        if target not in all_ids:
            errors.append(f"Broken internal link href='#{target}' in main.html")

    md_id_list = re.findall(r"""\bid=['"]([^'"]+)['"]""", md_text)
    md_dup_ids = [k for k, cnt in Counter(md_id_list).items() if cnt > 1]
    for d in md_dup_ids:
        errors.append(f"Duplicate anchor id='{d}' in main.md")
    md_ids = set(md_id_list)
    for target in re.findall(r"""\]\(#([^)]+)\)""", md_text):
        if target not in md_ids:
            errors.append(f"Broken internal link ](#{target}) in main.md")

    # 6. Main Text figures must NOT use loading='lazy'; SM figures MUST use loading='lazy'
    main_m = re.search(r"""<article id=['"]main-text['"][^>]*>(.*?)</article>""", body_only, flags=re.S)
    sm_m = re.search(r"""<article id=['"]sm-text['"][^>]*>(.*?)</article>""", body_only, flags=re.S)
    main_chunk = main_m.group(1) if main_m else body_only
    sm_chunk = sm_m.group(1) if sm_m else ""
    if "loading='lazy'" in main_chunk or 'loading="lazy"' in main_chunk:
        errors.append("Main Text figures must NOT have loading='lazy'")
    for fig_m in re.finditer(r"<img\b[^>]*>", sm_chunk):
        if "loading='lazy'" not in fig_m.group(0) and 'loading="lazy"' not in fig_m.group(0):
            errors.append(f"SM figure missing loading='lazy': {fig_m.group(0)[:80]}")

    # 7. Existing SVG assets
    for src in sorted(set(re.findall(r"""src=['"](figures/[^'"]+)['"]""", body_only))):
        if not (PAPER_DIR / src).exists():
            errors.append(f"Missing referenced image file: paper/{src}")

    # 8. Synced 38 citations across EN, ZH, and references.bib
    if len(cite_order) != 38:
        errors.append(f"Expected 38 EN citations, found {len(cite_order)}")
    if set(cite_order_zh.keys()) != set(cite_order.keys()):
        missing_in_zh = sorted(set(cite_order) - set(cite_order_zh))
        extra_in_zh = sorted(set(cite_order_zh) - set(cite_order))
        errors.append(f"EN/ZH citation mismatch: missing_in_zh={missing_in_zh}, extra_in_zh={extra_in_zh}")
    for k in cite_order:
        if k not in bib_entries:
            errors.append(f"Citation key missing from references.bib: {k}")
        if f"id='ref-{k}'" not in body_only:
            errors.append(f"Reference id='ref-{k}' missing from HTML #references")

    # 9. Zero leaked raw LaTeX macros or unresolved references
    for label, txt in (("paper/main.html", body_only), ("paper/main.md", md_text)):
        for m in FORBIDDEN_LEAK_RE.finditer(txt):
            errors.append(f"Leaked raw LaTeX macro in {label}: {m.group(0)}")
        if "??" in txt or "[?]" in txt:
            errors.append(f"Unresolved reference marker ('??' or '[?]') in {label}")

    if errors:
        print("EXPORT CHECK FAILED:")
        for e in errors:
            print(" -", e)
        return 1

    total_subs = sum(len(s["sub_toc"]) for s in sm_sections_en)  # type: ignore[arg-type]
    print(
        f"EXPORT CHECK PASSED: main.html ({len(html_text):,} chars), main.md ({len(md_text):,} chars), "
        f"{len(main_sections_en)} main secs, {len(sm_sections_en)} SM secs / {total_subs} subs (EN=ZH), "
        f"{len(cite_order)} synced citations, 0 broken anchors, 0 leaked macros."
    )
    return 0


def build_documents() -> tuple[
    str, str, dict[str, int], dict[str, int], dict[str, dict[str, str]],
    list[dict[str, object]], list[dict[str, object]],
    list[dict[str, object]], list[dict[str, object]],
]:
    """Read EN and ZH TeX sources, parse symmetrically, and render HTML + Markdown."""
    missing = [p for p in (MAIN_TEX, SM_TEX, MAIN_ZH_TEX, SM_ZH_PART1_TEX, SM_ZH_PART2_TEX, BIB_FILE) if not p.exists()]
    if missing:
        raise FileNotFoundError(
            "Missing required TeX/Bib source file(s): " + ", ".join(str(p) for p in missing)
        )

    main_raw = _strip_directive_wrappers(strip_comments(MAIN_TEX.read_text(encoding="utf-8")))
    sm_raw = _strip_directive_wrappers(strip_comments(SM_TEX.read_text(encoding="utf-8")))
    main_zh_raw = _strip_directive_wrappers(strip_comments(MAIN_ZH_TEX.read_text(encoding="utf-8")))
    sm_zh_raw = _strip_directive_wrappers(
        strip_comments(
            SM_ZH_PART1_TEX.read_text(encoding="utf-8")
            + "\n"
            + SM_ZH_PART2_TEX.read_text(encoding="utf-8")
        )
    )

    bib_entries, _raw_bib = parse_bib(BIB_FILE)
    labels_en, cite_order = build_label_and_cite_index(main_raw, sm_raw, bib_entries, anchor_prefix="")
    labels_zh, cite_order_zh = build_label_and_cite_index(main_zh_raw, sm_zh_raw, bib_entries, anchor_prefix="zh-")

    title_en, abs_en_html, abs_en_md, main_sections_en = parse_main_tex(
        main_raw, labels_en, cite_order, is_zh=False, anchor_prefix=""
    )
    sm_sections_en = parse_sm_tex(
        sm_raw, labels_en, cite_order, is_zh=False, anchor_prefix=""
    )

    _title_zh_tex, abs_zh_html, abs_zh_md, main_sections_zh = parse_main_tex(
        main_zh_raw, labels_zh, cite_order, is_zh=True, anchor_prefix="zh-"
    )
    sm_sections_zh = parse_sm_tex(
        sm_zh_raw, labels_zh, cite_order, is_zh=True, anchor_prefix="zh-"
    )

    html_text = render_html(
        title_en, abs_en_html, abs_zh_html,
        main_sections_en, main_sections_zh,
        sm_sections_en, sm_sections_zh,
        bib_entries, cite_order,
    )
    md_text = render_markdown(
        title_en, abs_en_md, abs_zh_md,
        main_sections_en, main_sections_zh,
        sm_sections_en,
        bib_entries, cite_order,
    )
    return (
        html_text, md_text, cite_order, cite_order_zh, bib_entries,
        main_sections_en, main_sections_zh, sm_sections_en, sm_sections_zh,
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="Export and validate bilingual HTML/Markdown reader.")
    parser.add_argument("--check", action="store_true", help="Verify sync, links, citations, and SVGs without modifying files.")
    args = parser.parse_args()

    (
        html_text, md_text, cite_order, cite_order_zh, bib_entries,
        main_sections_en, main_sections_zh, sm_sections_en, sm_sections_zh,
    ) = build_documents()

    if args.check:
        return run_check(
            html_text, md_text, cite_order, cite_order_zh, bib_entries,
            main_sections_en, main_sections_zh, sm_sections_en, sm_sections_zh,
        )

    OUT_HTML.write_text(html_text, encoding="utf-8")
    OUT_MD.write_text(md_text, encoding="utf-8")
    return run_check(
        html_text, md_text, cite_order, cite_order_zh, bib_entries,
        main_sections_en, main_sections_zh, sm_sections_en, sm_sections_zh,
    )


if __name__ == "__main__":
    raise SystemExit(main())
