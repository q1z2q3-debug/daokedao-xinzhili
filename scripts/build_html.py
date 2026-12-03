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
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "book", "src")
MANIFEST = os.path.join(ROOT, "scripts", "manifest.txt")
OUT = os.path.join(ROOT, "book", "润泽说 道可道之心之力·阅读版.html")
DOCS = os.path.join(ROOT, "docs", "book.html")

COVER = ( '<div class="cover">'
 '\n'
 ' <div class="b">润泽说\u3000道可道</div>'
 '\n'
 ' <div class="t">心之力</div>'
 '\n'
 ' <div class="s">集成 · 通识 · 义理为主<br>卷首一卷\u3000卷一十目\u3000卷二四十节\u3000卷三八章<br>卷四七目\u3000卷五两笺\u3000附章乙一\u3000附录五种</div>'
 '\n'
 ' <div class="seal">力</div>'
 '\n'
 ' <div class="base">底本：《心之力》最完整版（三十九段，六二二〇字）<br>源流不明，一字不改<br>本册为单文件自包含阅读版 · v2.0.0</div>'
 '\n'
 '</div>'
 '\n'
 '<div class="frontis">'
 '\n'
 ' <div class="q">虽有智者勇者，亦不过布衣下士，<br>未始无转移世运之能。</div>'
 '\n'
 ' <div class="n">——《心之力》第三十三节</div>'
 '\n'
 '</div>')

EXTRA_CSS = """
.chap{page-break-before:always}
.chap .cm{font-size:12px;letter-spacing:.24em;color:#994433;margin-top:8px}
.chap h1{font-size:27px;line-height:1.5;margin:12px 0 6px;font-weight:600}
.chap .cs{font-size:13.5px;color:#4A443C;line-height:1.9;margin-bottom:8px;border-bottom:1px solid #D6CEBE;padding-bottom:14px}
.cover{min-height:88vh;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center;page-break-after:always}
.cover .b{font-size:15px;letter-spacing:.5em;color:#4A443C;margin-bottom:26px}
.cover .t{font-size:44px;letter-spacing:.14em;font-weight:600;color:#25211D}
.cover .s{font-size:14px;color:#4A443C;letter-spacing:.14em;margin-top:22px;line-height:2.1}
.cover .seal{width:64px;height:64px;border:2.5px solid #994433;color:#994433;display:flex;align-items:center;justify-content:center;font-size:22px;margin-top:34px}
.cover .base{font-size:12px;color:#4A443C;margin-top:30px;letter-spacing:.08em;line-height:1.9}
.frontis{page-break-after:always;min-height:70vh;display:flex;flex-direction:column;justify-content:center;padding:40px 8px}
.frontis .q{font-size:19px;line-height:2.2;color:#25211D;border:none;background:none;padding:0;margin:0 0 18px}
.frontis .n{font-size:12px;color:#994433;letter-spacing:.16em;margin-top:10px}
.toc{padding-top:10px}
.toc h2{font-size:22px;margin:0 0 18px;font-weight:600;letter-spacing:.1em}
.toc-v{margin:0 0 22px}
.toc-v h3{font-size:13px;letter-spacing:.24em;color:#994433;margin:0 0 8px;font-weight:600;border-bottom:1px solid #D6CEBE;padding-bottom:6px}
.toc-v ul{list-style:none;padding:0;margin:0}
.toc-v li{font-size:14px;line-height:2.0}
.toc-v a{color:#25211D;text-decoration:none}
.toc-v a:hover{color:#994433}
.sutra{margin:22px 0 20px;padding:22px 26px 20px;border-left:4px solid #994433;background:#F1ECE0;font-size:17px;line-height:2.0;letter-spacing:.04em}
.sutra .n{display:block;font-size:11.5px;letter-spacing:.22em;color:#994433;margin-bottom:10px}
.om{display:inline-block;background:#EDE4D6;border:1px dashed #B08A6E;color:#7A3A22;padding:1px 8px;font-size:13px}
.cold{margin:24px 0;padding:18px 22px;background:#EDE4D6;border:1px solid #C9AE93}
.cold .h{font-size:12px;letter-spacing:.22em;color:#7A3A22;margin-bottom:8px}
.foot{margin-top:32px;padding-top:14px;border-top:1px solid #D6CEBE;font-size:12.5px;color:#4A443C;line-height:1.9}
"""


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
