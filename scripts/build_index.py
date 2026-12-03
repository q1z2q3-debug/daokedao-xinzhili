#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""重算附录索引：按 manifest 逐目统计人名、书名、报刊的字面出现处。
凡增删一节，跑一次：python3 scripts/build_index.py
输出：book/src/附录·索引.html
"""
import re, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MANIFEST = os.path.join(ROOT, 'scripts', 'manifest.txt')
OUT = os.path.join(ROOT, 'book', 'src', '附录·索引.html')


def label(part, title):
    if part == '卷首':
        return '卷首'
    if '附章甲' in title or '附章甲' in part:
        return '附章甲'
    if '附章乙' in title or '附章乙' in part:
        return '附章乙'
    if '附章丙' in title or '附章丙' in part:
        return '附章丙'
    if '附考' in title:
        return '卷一·附考'
    m = re.search(r'(第[一二三四五六七八九十百]+[章节])', title)
    if m:
        return part + '·' + m.group(1)
    m = re.search(r'(补[一二三四五六七])', title)
    if m:
        return part + '·' + m.group(1)
    if part == '末篇':
        return '末篇'
    if part == '附录':
        if '年谱' in title:
            return '附录·年谱'
        if '两支笔' in title:
            return '附录·两支笔'
        if '索引' in title:
            return '附录·索引'
        return '附录·六种'
    return part


def load_docs():
    docs = []
    for line in open(MANIFEST, encoding='utf-8'):
        line = line.strip()
        if not line:
            continue
        part, title, fn = line.split('|')
        if fn == '附录·索引.html':
            continue  # 索引自身不计
        path = os.path.join(ROOT, 'book', 'src', fn)
        if not os.path.exists(path):
            sys.stderr.write('缺失：%s\n' % fn)
            continue
        s = open(path, encoding='utf-8').read()
        t = re.sub(r'<svg[\s\S]*?</svg>', '', s)
        t = re.sub(r'<[^>]+>', '', t)
        docs.append((label(part, title), t))
    return docs


CN_PEOPLE = ['孔子', '孟子', '老子', '庄子', '荀子', '董仲舒', '朱熹', '陆九渊', '王阳明', '王船山',
             '顾炎武', '魏源', '张载', '程颢', '程颐', '曾国藩', '左宗棠', '郭嵩焘', '康有为', '梁启超',
             '谭嗣同', '严复', '章太炎', '孙中山', '黄兴', '蔡锷', '宋教仁', '杨度', '陈独秀', '李大钊',
             '胡适', '鲁迅', '郭沫若', '蔡元培', '钱玄同', '傅斯年', '杨昌济', '徐特立', '方维夏', '黎锦熙',
             '孔昭绶', '袁仲谦', '蔡和森', '萧子升', '张昆弟', '何叔衡', '罗章龙', '易昌陶', '毛泽东',
             '袁世凯', '张勋', '段祺瑞', '徐世昌']

OUT_PEOPLE = ['达尔文', '赫胥黎', '斯宾塞', '卢梭', '孟德斯鸠', '马克思', '恩格斯', '罗素', '杜威',
              '泡尔生', '福泽谕吉', '中江兆民', '幸德秋水', '伊藤博文', '斯诺', '竹内实', '施拉姆',
              '特里尔', '柏拉图', '黑格尔', '托尔斯泰', '亚当·斯密']

BOOKS = ['大学', '论语', '孟子', '诗经', '尚书', '礼记', '春秋', '左传', '孝经', '史记', '汉书', '明史',
         '老子', '庄子', '荀子', '墨子', '韩非子', '周易', '船山遗书', '近思录', '三字经', '幼学琼林',
         '封神演义', '七剑十三侠', '新民说', '仁学', '盛世危言', '海国图志', '大同书', '翼教丛编',
         '天演论', '原富', '民约论', '伦理学原理', '西洋伦理学史', '社会进化史', '陆九渊集', '明耻篇',
         '戒石铭', '祭黄帝陵文', '体育之研究', '狂人日记', '庶民的胜利', '敬告青年', '青春',
         '读通鉴论', '毛泽东早期文稿', '康诰', '尚书·泰誓', '尚书·盘庚', '论语·泰伯', '论语·子罕',
         '孟子·梁惠王上', '孟子·尽心上', '礼记·礼运', '易·乾·文言', '史记·吕不韦列传', '柳子厚墓志铭']

JOURNALS = ['新青年', '青年杂志', '新民丛报', '甲寅', '民立报']

HEAD = '''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>附录　索引：人名·书名·篇名</title>
<style>
:root{--paper:#F7F4EE;--paper2:#F1ECE0;--ink:#25211D;--ink2:#4A443C;--red:#994433;--line:#D6CEBE}
*{box-sizing:border-box}
body{margin:0;background:var(--paper);color:var(--ink);font-family:"Songti SC","Source Han Serif SC","Noto Serif CJK SC","STSong",serif;font-size:17.5px;line-height:2.0}
.page{max-width:800px;margin:0 auto;padding:56px 34px 110px}
.top{border-bottom:2px solid var(--ink);padding-bottom:20px}
.series{font-size:12.5px;letter-spacing:.3em;color:var(--red)}
h1{font-size:26px;line-height:1.5;margin:14px 0 8px;font-weight:600;letter-spacing:.03em}
.sub{font-size:13.5px;color:var(--ink2);letter-spacing:.04em}
.sec{margin:46px 0 0;border-top:1px solid var(--line);padding-top:14px}
.sec .lb{font-size:12px;letter-spacing:.24em;color:var(--red)}
.sec h2{font-size:18px;margin:6px 0 0;font-weight:600;letter-spacing:.05em}
p{margin:0 0 15px;text-align:justify}
em{font-style:normal;background:linear-gradient(transparent 62%,#EBD9CB 62%)}
b{font-weight:600}
table{border-collapse:collapse;width:100%;margin:18px 0 10px;font-size:13.5px}
th,td{border:1px solid var(--line);padding:6px 8px;text-align:left;line-height:1.65}
th{background:var(--paper2);font-weight:600}
td:last-child{white-space:nowrap}
.an{margin:26px 0 0;padding:18px 22px;background:#F4E9DF;border:1px solid #E3D2C2}
.an .h{font-size:12px;letter-spacing:.22em;color:var(--red);margin-bottom:8px}
.an p{font-size:15px;margin-bottom:10px}
.foot{margin-top:32px;padding-top:14px;border-top:1px solid var(--line);font-size:12.5px;color:var(--ink2);line-height:1.9}
@media(max-width:660px){.page{padding:32px 18px 80px}h1{font-size:20px}table{font-size:12.5px}td:last-child{white-space:normal}}
</style>
</head>
<body>
<div class="page">

<header class="top">
  <div class="series">润泽说 道可道之心之力　·　附录</div>
  <h1>索引：人名 · 书名 · 篇名</h1>
  <div class="sub">不给页码，只给目次——一本书若值得查，就得查得到</div>
</header>

<div class="sec"><div class="lb">一 · 凡　例</div><h2>三条，说清这张表怎么用</h2></div>

<p><b>其一，只记目次，不记页码。</b>本书有纸本也有电子本，页码随版式变，目次不变；一个词条若只出现一处，只写目次，不写次数。</p>

<p><b>其二，以字面为准，不含化用。</b>词条按原字统计，不加同义词：写「王船山」不并入「船山」，写「萧子升」不并入「萧瑜」。<em>化用与暗引无法用字面查——故本索引只能保证「字面在」，不能保证「意思在」。</em></p>

<p><b>其三，同名异指分列。</b>「孟子」既是人也是书，故分入两表；「大学」既是《礼记》一篇又是四书之一，此处只作书名一条。<em>一条词条只能进一张表，读者若在一表未得，去另一表看。</em></p>

<div class="sec"><div class="lb">二 · 人名（中国）</div><h2>谁在哪几目出现</h2></div>

<table>
<tr><th style="width:16%">词条</th><th>见</th><th style="width:10%">处数</th></tr>
@@R1@@
</table>

<p><em>毛泽东与梁启超二条出现最密，是全书的两条主线：一条是被读的人，一条是读书的方法。</em>杨昌济、蔡和森、黎锦熙三条次之——这三个人给的是「方法、理论、眼光」，正是卷一第八、九、十章所论。</p>

<div class="sec"><div class="lb">三 · 人名（域外）</div><h2>另一副参照</h2></div>

<table>
<tr><th style="width:16%">词条</th><th>见</th><th style="width:10%">处数</th></tr>
@@R2@@
</table>

<p><em>域外人名在本书里不作论据，只作参照：达尔文、赫胥黎入「进化」一路，卢梭、孟德斯鸠入「共和」一路，泡尔生入「修身」一路，马克思入「阶级」一路——四条线，各有一个入口，都在卷一「同人共读」与卷三「大词的来历」里。</em></p>

<div class="sec"><div class="lb">四 · 书名与篇名</div><h2>引了哪些书，在哪几目</h2></div>

<table>
<tr><th style="width:26%">词条</th><th>见</th><th style="width:10%">处数</th></tr>
@@R3@@
</table>

<p><em>《心之力》不列：它是本书的对象，不是引文；全书七十六目，目目都对着它。</em></p>

<div class="sec"><div class="lb">五 · 报刊</div><h2>五种刊物，五种风向</h2></div>

<table>
<tr><th style="width:22%">词条</th><th>见</th><th style="width:10%">处数</th></tr>
@@R4@@
</table>

<p><b>五刊正好排成一条线：</b>《民立报》（一九一〇—一九一三，革命派日报；本书仅年谱两见）→《甲寅》（一九一四，章士钊的政论）→《青年杂志》《新青年》（一九一五—，新文化）→《新民丛报》（一九〇二—一九〇七，保皇派的改良论，但他的少年读物）。<em>时间上是倒着排的：据年谱，他少年先读《新民丛报》，一九一二至一九一三年在省立图书馆看《民立报》，一九一四年遇《甲寅》，一九一五年后才碰上《新青年》。</em></p>

<div class="an">
<div class="h">缺　而　不　列（本书补入）</div>
<p>一、<b>泛称不入索引</b>：国人、众生、民众、士、青年——这些是全书反复出现的概念，出现处太多，列则失重。</p>
<p>二、<b>族称只存目不列</b>：卷三第七章所处理的族称段落，按第七条纪律只标位置、不转录原句，索引亦不列词条。</p>
<p>三、<b>次要人物不复列</b>：只在一处被提及、且无论断者，列则徒增篇幅——如《新青年》同人中只出现一次的名字。</p>
<p>四、<b>化用不列</b>：原文暗用某书而不用其名者（如「鱼肉刀俎」出《史记》而未举书名），索引查不到，须回原目按语。</p>
</div>

<div class="foot">
统计口径：按字面匹配，覆盖全部正文；同一目内多次出现只计总次数，不标行位。<br>
目次简称：卷首；卷一至卷五·第X章／第X节；补一至补七；附章甲／乙／丙；末篇；附录·六种／年谱／两支笔。<br>
本书补入者：本索引的体例三条、五刊成线之说、四条「缺而不列」，皆为本书所立。<br>
索引随版本更新：凡增删一节，跑 scripts/build_index.py 重算；不算即失效。
</div>

</div>
</body>
</html>
'''


def main():
    docs = load_docs()

    def fmt(nm):
        hit = [(lab, t.count(nm)) for lab, t in docs if nm in t]
        if not hit:
            return None
        total = sum(x[1] for x in hit)
        if len(hit) <= 5:
            s = '、'.join(('%s（%d）' % (a, b)) if b > 1 else a for a, b in hit)
        else:
            s = '、'.join(('%s（%d）' % (a, b)) if b > 1 else a for a, b in hit[:4])
            s += '　等 %d 目（共 %d 处）' % (len(hit), total)
        return s, total

    def rows(names):
        out = []
        for nm in names:
            r = fmt(nm)
            if not r:
                continue
            out.append('<tr><td>%s</td><td>%s</td><td align="center">%d</td></tr>' % (nm, r[0], r[1]))
        return '\n'.join(out)

    html = (HEAD.replace('@@R1@@', rows(CN_PEOPLE))
                .replace('@@R2@@', rows(OUT_PEOPLE))
                .replace('@@R3@@', rows(BOOKS))
                .replace('@@R4@@', rows(JOURNALS)))
    open(OUT, 'w', encoding='utf-8').write(html)
    print('写出：%s（%d 字节）' % (OUT, len(html.encode())))


if __name__ == '__main__':
    main()
