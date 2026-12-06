#!/usr/bin/env python3
"""Bilingual (Chinese) metadata and UI strings for Tambara-Yamagami String-Nets Are Sign Problem-Free.

Pure Python stdlib data module imported by scripts/export_paper.py.
"""

from __future__ import annotations

UI_ZH: dict[str, str] = {
    "page_title": "Tambara–Yamagami 弦网是无符号问题的 — 在线阅读器",
    "nav_toc": "目录",
    "nav_pdf": "下载 PDF",
    "nav_bibtex": "引用 BibTeX",
    "nav_code": "GitHub 仓库",
    "nav_top": "返回顶部",
    "lang_btn": "EN / 中文",
    "theme_dark": "深色模式",
    "theme_light": "浅色模式",
    "toc_summary": "目录导航",
    "abstract_label": "摘要",
    "main_text_label": "正文",
    "sm_label": "补充材料",
    "refs_label": "参考文献",
    "fig_zoom_hint": "点击图像可放大查看",
    "copy_bib": "复制 BibTeX",
    "copied_bib": "已复制",
    "close": "关闭",
    "fit": "适配",
    "toc_main": "正文",
    "toc_sm": "补充材料",
    "toc_refs": "参考文献",
}

META_ZH: dict[str, object] = {
    "title": "Tambara–Yamagami 弦网是无符号问题的",
    "authors": [
        {
            "name": "徐绅毫",
            "orcid": "0009-0009-7186-9321",
            "email": "",
            "affils": ["1"],
        },
        {
            "name": "余荫铠",
            "orcid": "0009-0006-2589-2772",
            "email": "yuyinkai@iphy.ac.cn",
            "affils": ["2", "3"],
            "note": "*",
        },
        {
            "name": "魏忠超",
            "orcid": "0000-0002-1708-4306",
            "email": "zcwei@thp.uni-koeln.de",
            "affils": ["4"],
            "note": "†",
        },
    ],
    "affiliations": [
        ("1", "天津理工大学，天津 300384"),
        ("2", "北京凝聚态物理国家研究中心，中国科学院物理研究所，北京 100190"),
        ("3", "中国科学院大学，北京 100049"),
        ("4", "青岛滨海学院，青岛 266555"),
    ],
}
