#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""润泽说 道可道之心之力 · 单册阅读版构建脚本

做法：book/src/ 下为各章单文件 HTML（唯一排版源），按 scripts/manifest.txt 次序
抽取 <header class="top"> 之外的正文，合成一册零外链零脚本的自包含 HTML。

用法：
    python3 scripts/build_html.py            # 生成 book/…阅读版.html
    python3 scripts/build_html.py --docs     # 同时写入 docs/book.html
"""
import html
import os
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import daokedao_book as kit

import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "book", "src")
MANIFEST = os.path.join(ROOT, "scripts", "manifest.txt")
OUT = os.path.join(ROOT, "book", "润泽说 道可道之心之力·阅读版.html")
DOCS = os.path.join(ROOT, "docs", "book.html")

COVER = (kit.cover(
    title="心之力",
    sub="集 成 · 通 识 · 义 理 为 主",
    tag="七 十 一 目",
    seal="力",
    gatha_first=("宇宙即我心", "我心即宇宙"),          # 右列，先读
    gatha_second=("虽有智者勇者", "亦不过布衣下士"),  # 左列，后读
    meta=["底本　三十九段 六二二〇字", "参证　戊寅跋 祭陵文", "二〇二六年十二月"],
) + kit.frontis(
    title="心之力",
    sub="最完整版 · 逐段释读",
    author="润泽",
    lines=[("底本", "《心之力》最完整版，三十九段，六二二〇字"),
           ("体例", "卷首一 · 卷一十目 · 卷二四十节 · 卷三八章"),
           ("续卷", "卷四七目 · 卷五两笺 · 附章乙一 · 附录五种"),
           ("版本", "v2.0.0 · 二〇二六年十二月")],
    seal="力",
))

EXTRA_CSS = (":root{--brown:#7C6D5C;--ochre:#994433}\n"
  + kit.COVER_CSS
  + """
.sutra{margin:22px 0 20px;padding:22px 26px 20px;border-left:4px solid #994433;background:#F1ECE0;font-size:17px;line-height:2.0;letter-spacing:.04em}
.sutra .n{display:block;font-size:11.5px;letter-spacing:.22em;color:#994433;margin-bottom:10px}
.om{display:inline-block;background:#EDE4D6;border:1px dashed #B08A6E;color:#7A3A22;padding:1px 8px;font-size:13px}
.cold{margin:24px 0;padding:18px 22px;background:#EDE4D6;border:1px solid #C9AE93}
.cold .h{font-size:12px;letter-spacing:.22em;color:#7A3A22;margin-bottom:8px}
.foot{margin-top:32px;padding-top:14px;border-top:1px solid #D6CEBE;font-size:12.5px;color:#4A443C;line-height:1.9}
@page{size:A4;margin:0}
@media print{.cover{break-after:page;margin-bottom:0}}
section.chap + section.chap{margin-top:104px;padding-top:52px;border-top:3px double #D6CEBE}
.road{font-size:13px;line-height:1.95;color:#7C6D5C;border-left:2px solid #D6CEBE;padding:2px 0 2px 12px;margin:2px 0 22px;letter-spacing:.04em}
.chap .cm{font-size:12px;letter-spacing:.24em;color:#994433;margin-bottom:10px}

@media(max-width:660px){.page{padding:32px 18px 80px}}
""" + "@media(max-width:640px){" + kit.COVER_MQ + "}" + """
@media(max-width:640px){.frontis .fmeta{font-size:11px;line-height:2.2}}
""")


def read(p):
    with open(p, encoding="utf-8") as f:
        return f.read()


def grab_css(s):
    m = re.search(r"<style>(.*?)</style>", s, re.S)
    return m.group(1) if m else ""


def strip_tags(x):
    return re.sub(r"<[^>]+>", "", x).strip()


def main():
    rows = []
    for line in read(MANIFEST).splitlines():
        if not line.strip():
            continue
        vol, title, fname = line.split("|")
        rows.append((vol, title, fname))

    base_css = grab_css(read(os.path.join(SRC, "卷首·缘起.html")))
    sections, toc = [], {}
    for i, (vol, title, fname) in enumerate(rows, 1):
        path = os.path.join(SRC, fname)
        if not os.path.exists(path):
            sys.exit("缺少章节源文件: " + fname)
        s = read(path)
        hm = re.search(r'<header class="top">(.*?)</header>', s, re.S)
        hdr = hm.group(1) if hm else ""
        slim = re.search(r'<div class="series">(.*?)</div>', hdr, re.S)
        h1 = re.search(r"<h1>(.*?)</h1>", hdr, re.S)
        sub = re.search(r'<div class="sub">(.*?)</div>', hdr, re.S)
        series = strip_tags(slim.group(1)) if slim else ""
        h1t = strip_tags(h1.group(1)) if h1 else title
        subt = strip_tags(sub.group(1)) if sub else ""
        body = s.replace(hm.group(0), "", 1) if hm else s
        body = re.sub(r'^.*?<div class="page">', "", body, count=1, flags=re.S)
        body = re.sub(r"</div>\s*</body>.*$", "", body, flags=re.S).strip()
        # 合卷内唯一化：分层 SVG 的图层 id 在单章里是规范名，合卷后会重复，
        # 构建时给每章的 L1..L6 层 id 加章后缀（层 id 不被 <use> 引用，改名安全）
        body = re.sub(r'id="(L[1-6]-[a-z]+)"', lambda m: 'id="%s_k%d"' % (m.group(1), i), body)
        aid = "k%d" % i
        sections.append(
            '<section class="chap" id="%s"><div class="cm">%s</div><h1>%s</h1>%s%s</section>'
            % (aid, html.escape(series), h1t,
               ('<div class="cs">%s</div>' % html.escape(subt)) if subt else "", body)
        )
        toc.setdefault(vol, []).append((title, aid))

    toc_html = ""
    for vol, items in toc.items():
        toc_html += '<div class="toc-v"><h3>%s</h3><ul>' % html.escape(vol)
        toc_html += "".join('<li><a href="#%s">%s</a></li>' % (a, html.escape(t)) for t, a in items)
        toc_html += "</ul></div>"

    book = (
        '<!DOCTYPE html>\n<html lang="zh-CN"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        "<title>润泽说 道可道之心之力（全一册）</title>\n"
        "<style>%s%s</style></head><body>\n<div class=\"page\">\n%s\n"
        '<div class="toc"><h2>总目</h2>%s</div>\n%s\n</div></body></html>'
        % (base_css, EXTRA_CSS, COVER, toc_html, "\n".join(sections))
    )

    with open(OUT, "w", encoding="utf-8") as f:
        f.write(book)
    print("写出:", OUT, os.path.getsize(OUT), "bytes", len(sections), "章")
    if "--docs" in sys.argv:
        with open(DOCS, "w", encoding="utf-8") as f:
            f.write(book)
        print("写出:", DOCS)


if __name__ == "__main__":
    main()
