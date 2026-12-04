#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
密码学算法笔记 · 多页静态站构建器
    python3 docs/crypto/_build/build.py

源：docs/crypto/pages/*.md
出：docs/crypto/*.html（单文件，内联 CSS，无外链、无 JS 依赖）

支持语法
  # 标题            每页一个
  > 副标题          可多行，合并为 deck
  ## 节 / ### 小节
  | 表格 |
  - 无序列表 / 1. 有序列表
  ```代码块```
  :::stats     标签 | 数值 | 注释
  :::cards     标题 | 正文
  :::note 标题 ... :::
  :::warn 标题 ... :::
  <svg>...</svg> / <figure>...</figure> / <div>...</div>  原样直通
"""
import os
import re
import sys
import html as H

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)

PAGES = [
    ("index", "密码学算法地图", "Overview",
     "从三个安全目标出发，把哈希、MAC、对称加密、公钥加密、密钥交换与数字签名放到同一张地图上。"),
    ("rsa", "RSA", "Public-key encryption",
     "大整数分解的陷门：模幂运算、密钥生成、三种填充方案，以及在 2030 年弃用倒计时下的工程选择。"),
    ("ecc", "椭圆曲线 · ECDSA · EdDSA", "Elliptic curve",
     "同样的 128 位安全强度，256 位密钥、64 字节签名。曲线几何、签名代数，以及一次 nonce 复用如何交出私钥。"),
    ("symmetric", "对称加密与哈希", "Symmetric & hash",
     "AES-GCM 与 ChaCha20-Poly1305、SHA-2 与 SHA-3、HMAC 与 HKDF——真正承担数据量的那一半，失败模式也最致命。"),
    ("compare", "选型 · 实测 · 迁移", "Decision",
     "一张对照表、一组本机实测数字、一份按场景开出的处方，以及 2030/2035 后量子迁移时间线。"),
]

CSS = r"""
:root{
--bg:#f7f6f4;--paper:#fff;--ink:#1c1b1a;--ink-2:#454240;--ink-3:#7b7671;
--line:#e4e0da;--line-2:#efece7;--accent:#5b3fa8;--accent-soft:#f1edf9;
--teal:#16636e;--teal-soft:#e8f2f3;--warn:#a8431f;--warn-soft:#fbeee8;
--ok:#1f6b4f;--ok-soft:#e9f3ee;
--mono:ui-monospace,SFMono-Regular,"SF Mono",Menlo,Consolas,monospace;}
*{box-sizing:border-box}
html{scroll-behavior:smooth}
body{margin:0;background:var(--bg);color:var(--ink);
font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif;
font-size:15px;line-height:1.85;-webkit-font-smoothing:antialiased}
a{color:var(--accent)}
/* top bar */
.topbar{position:sticky;top:0;z-index:20;background:rgba(247,246,244,.93);
backdrop-filter:saturate(160%) blur(8px);border-bottom:1px solid var(--line)}
.topbar-in{max-width:1240px;margin:0 auto;padding:0 24px;display:flex;align-items:center;gap:26px;height:56px}
.brand{font-weight:700;font-size:14.5px;color:var(--ink);text-decoration:none;letter-spacing:-.01em;white-space:nowrap}
.brand span{color:var(--accent)}
.topnav{display:flex;gap:4px;overflow-x:auto;scrollbar-width:none}
.topnav a{font-size:13px;color:var(--ink-2);text-decoration:none;padding:6px 11px;border-radius:6px;white-space:nowrap}
.topnav a:hover{background:var(--line-2);color:var(--ink)}
.topnav a.on{background:var(--accent);color:#fff;font-weight:600}
/* hero */
header.hero{background:var(--paper);border-bottom:1px solid var(--line);padding:46px 0 34px}
.hero-in{max-width:1240px;margin:0 auto;padding:0 24px}
.kicker{font-family:var(--mono);font-size:11.5px;letter-spacing:.18em;text-transform:uppercase;
color:var(--accent);font-weight:600;margin-bottom:14px}
h1{font-size:36px;line-height:1.22;margin:0 0 14px;letter-spacing:-.023em;font-weight:700}
.deck{font-size:16.5px;color:var(--ink-2);max-width:800px;line-height:1.75;margin:0 0 20px}
.meta{display:flex;flex-wrap:wrap;gap:7px 20px;font-size:12.5px;color:var(--ink-3)}
.meta b{color:var(--ink-2);font-weight:600}
/* layout */
.wrap{max-width:1240px;margin:0 auto;padding:38px 24px 90px}
.layout{display:grid;grid-template-columns:214px minmax(0,1fr);gap:50px;align-items:start}
nav.toc{position:sticky;top:82px;font-size:13px;border-left:2px solid var(--line);padding-left:16px}
nav.toc .tl{font-size:10.5px;letter-spacing:.18em;text-transform:uppercase;color:var(--ink-3);margin-bottom:9px;font-weight:600}
nav.toc a{display:block;color:var(--ink-2);text-decoration:none;padding:3.5px 0;line-height:1.45}
nav.toc a:hover{color:var(--accent)}
nav.toc a.sub{padding-left:12px;font-size:12.2px;color:var(--ink-3)}
main{min-width:0}
section{margin-bottom:44px;scroll-margin-top:72px}
h2{font-size:24px;line-height:1.35;margin:0 0 16px;padding-bottom:11px;border-bottom:1px solid var(--line);
display:flex;align-items:baseline;gap:11px;font-weight:700;letter-spacing:-.012em}
h2 .num{font-family:var(--mono);font-size:12.5px;color:var(--accent);font-weight:600;letter-spacing:.05em}
h3{font-size:17px;margin:28px 0 9px;font-weight:650;letter-spacing:-.005em}
h4{font-size:14.5px;margin:0 0 5px;font-weight:650}
p{margin:0 0 13px;color:var(--ink-2)}
strong{color:var(--ink);font-weight:650}
em{font-style:normal;color:var(--ink);border-bottom:1px solid var(--line)}
ul,ol{margin:0 0 15px;padding-left:21px;color:var(--ink-2)}
li{margin-bottom:5px}
li::marker{color:var(--ink-3)}
code{font-family:var(--mono);font-size:12.5px;background:var(--line-2);padding:1px 5px;border-radius:3px;color:#6b4a2f}
hr{border:0;border-top:1px solid var(--line);margin:32px 0}
blockquote{margin:0 0 18px;padding:12px 18px;background:var(--paper);border-left:3px solid var(--accent);color:var(--ink-2)}
blockquote p{margin:0}
/* components */
.lede{background:var(--paper);border:1px solid var(--line);border-radius:10px;padding:18px 20px;margin:0 0 30px}
.lede .lh{font-family:var(--mono);font-size:11px;letter-spacing:.16em;text-transform:uppercase;
color:var(--ink-3);margin-bottom:8px;font-weight:600}
.lede p{margin:0;font-size:14px;line-height:1.8}
.lede p+p{margin-top:8px}
.stat-row{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:11px;margin:6px 0 24px}
.stat{background:var(--paper);border:1px solid var(--line);border-radius:9px;padding:14px 15px 12px;min-width:0}
.sl{font-size:11.5px;color:var(--ink-3);margin-bottom:7px;overflow-wrap:anywhere}
.sv{font-size:24px;font-weight:700;line-height:1.15;letter-spacing:-.025em;font-variant-numeric:tabular-nums;overflow-wrap:anywhere}
.sv small{font-size:13px;font-weight:600;color:var(--ink-3);letter-spacing:0}
.sn{font-size:11.5px;color:var(--ink-3);margin-top:6px;line-height:1.5;overflow-wrap:anywhere}
.cards{display:grid;grid-template-columns:1fr 1fr;gap:13px;margin:6px 0 22px}
.card{background:var(--paper);border:1px solid var(--line);border-radius:9px;padding:15px 17px}
.card h4{margin-bottom:4px;font-size:14px}
.card p{margin:0;font-size:13.2px;line-height:1.65}
.note,.warnb{background:var(--accent-soft);border:1px solid #e0d8f2;border-left:3px solid var(--accent);
border-radius:6px;padding:13px 17px;margin:16px 0 20px}
.note .ct,.warnb .ct{font-weight:650;color:var(--accent);margin-bottom:5px;font-size:13.5px}
.warnb{background:var(--warn-soft);border-color:#f0d8cc;border-left-color:var(--warn)}
.warnb .ct{color:var(--warn)}
.note p,.warnb p{margin:0 0 7px;font-size:13.3px;line-height:1.7}
.note p:last-child,.warnb p:last-child{margin:0}
.note ul,.warnb ul{margin:4px 0 0;font-size:13.3px}
.tw{overflow-x:auto;margin:10px 0 22px;background:var(--paper);border:1px solid var(--line);border-radius:8px}
table{width:100%;border-collapse:collapse;font-size:12.9px}
th{background:#faf8f5;text-align:left;font-weight:650;color:var(--ink);padding:9px 11px;
border-bottom:1px solid var(--line);white-space:nowrap;font-size:12.5px}
td{padding:8px 11px;border-bottom:1px solid var(--line-2);color:var(--ink-2);vertical-align:top}
td.mono,th.mono{font-family:var(--mono);font-size:11.8px}
tr:last-child td{border-bottom:0}
tbody tr:hover td{background:#fdfcfa}
figure{margin:20px 0 26px;background:var(--paper);border:1px solid var(--line);border-radius:10px;padding:20px 18px 10px}
figure svg{display:block;width:100%;height:auto;font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif}
figcaption{font-size:11.8px;color:var(--ink-3);margin-top:9px;text-align:center;line-height:1.6}
pre.code{background:#1f1d22;color:#e8e3f0;border-radius:8px;padding:15px 18px;overflow-x:auto;
font-family:var(--mono);font-size:12.3px;line-height:1.7;margin:12px 0 20px}
pre.code code{background:none;color:inherit;padding:0;font-size:inherit}
.formula{font-family:var(--mono);font-size:12.8px;background:#faf8f5;border:1px solid var(--line);
border-radius:6px;padding:12px 16px;margin:10px 0 18px;color:#33302c;line-height:2.05;overflow-x:auto}
.formula b{color:var(--accent);font-weight:600}
.tag{display:inline-block;font-family:var(--mono);font-size:10.5px;letter-spacing:.06em;
padding:2px 7px;border-radius:4px;background:var(--teal-soft);color:var(--teal);font-weight:600;
vertical-align:2px;margin-left:6px}
.tag.p{background:var(--accent-soft);color:var(--accent)}
.tag.w{background:var(--warn-soft);color:var(--warn)}
.kv{display:grid;grid-template-columns:max-content 1fr;gap:4px 16px;font-size:13.2px;margin:8px 0 20px}
.kv dt{color:var(--ink-3)}
.kv dd{margin:0;color:var(--ink-2)}
footer.pager{margin-top:56px;padding-top:20px;border-top:1px solid var(--line);
display:flex;justify-content:space-between;gap:16px;font-size:13px}
footer.pager a{text-decoration:none;color:var(--ink-2);border:1px solid var(--line);border-radius:8px;
padding:10px 15px;background:var(--paper)}
footer.pager a:hover{border-color:var(--accent);color:var(--accent)}
footer.pager a b{display:block;font-size:11px;color:var(--ink-3);font-weight:600;letter-spacing:.1em;text-transform:uppercase}
.foot{margin-top:26px;font-size:11.8px;color:var(--ink-3);line-height:1.7}
@media (max-width:980px){.layout{grid-template-columns:1fr}nav.toc{display:none}
.stat-row{grid-template-columns:1fr 1fr}.cards{grid-template-columns:1fr}h1{font-size:27px}
.topnav{display:none}.hero-in{padding:0 18px}.wrap{padding:26px 18px 70px}}
@media print{
  @page{size:A4;margin:0}
  body{background:#fff;font-size:10pt;line-height:1.62;padding:14mm 12mm 13mm;overflow-x:hidden}
  .topbar,nav.toc,footer.pager{display:none}
  header.hero{padding:0 0 12px;margin-bottom:16px;border-bottom:1px solid #ddd}
  .hero-in{max-width:none;padding:0;margin:0}
  .wrap{max-width:none;padding:0;margin:0;width:auto}
  .layout{display:block}
  section{margin-bottom:16pt}
  h2{font-size:14pt;break-after:avoid}h3{font-size:11pt;break-after:avoid}
  figure,table,.card,.stat,.note,.warnb{break-inside:avoid}
  .tw{overflow:visible}
  figure{padding:8px 6px 2px}figcaption{font-size:8pt}
  th,td{padding:4.5px 6px;font-size:8.4pt}th{white-space:normal}
  .stat-row{grid-template-columns:repeat(4,minmax(0,1fr));gap:7px}
  .cards{grid-template-columns:1fr 1fr}
  .stat{padding:8px 9px 7px}.sl{font-size:7.8pt}.sv{font-size:14pt}.sn{font-size:7.6pt}
  pre.code{background:#f4f2ee;color:#222;font-size:8pt}
  a{color:inherit;text-decoration:none}
  .pagebreak{break-before:page}
}
"""

TPL = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{title} · 密码学算法笔记</title>
<style>{css}</style>
</head>
<body>
<header class="topbar"><div class="topbar-in">
  <a class="brand" href="index.html">密码学<span>·</span>算法笔记</a>
  <nav class="topnav">{topnav}</nav>
</div></header>
<header class="hero"><div class="hero-in">
  <div class="kicker">{kicker}</div>
  <h1>{title}</h1>
  <p class="deck">{deck}</p>
  <div class="meta">{meta}</div>
</div></header>
<div class="wrap"><div class="layout">
<nav class="toc"><div class="tl">本页目录</div>{toc}</nav>
<main>
{body}
<footer class="pager">{prev}{next}</footer>
<p class="foot">本页为技术调研笔记，结论以文中标注的规范版本与实测环境为准。实测数据来自本机单线程基准，用于相对比较，不代表生产吞吐。</p>
</main>
</div></div>
</body>
</html>
"""


def inline(t):
    t = H.escape(t, quote=False)
    t = re.sub(r'`([^`]+)`', r'<code>\1</code>', t)
    t = re.sub(r'\*\*([^*]+)\*\*', r'<strong>\1</strong>', t)
    t = re.sub(r'\[([^\]]+)\]\(([^)]+)\)',
               r'<a href="\2" target="_blank" rel="noopener">\1</a>', t)
    return t


def is_table_row(s):
    return s.startswith('|') and s.endswith('|')


def parse_table(lines, i):
    head = [c.strip() for c in lines[i].strip().strip('|').split('|')]
    aligns = []
    for c in lines[i + 1].strip().strip('|').split('|'):
        c = c.strip()
        aligns.append('center' if c.startswith(':') and c.endswith(':')
                      else 'right' if c.endswith(':') else '')
    i += 2
    rows = []
    while i < len(lines) and is_table_row(lines[i].strip()):
        rows.append([c.strip() for c in lines[i].strip().strip('|').split('|')])
        i += 1
    out = ['<div class="tw"><table>', '<thead><tr>']
    for k, c in enumerate(head):
        a = f' class="mono"' if c.startswith('`') else ''
        out.append(f'<th{a}>{inline(c)}</th>')
    out.append('</tr></thead><tbody>')
    for r in rows:
        out.append('<tr>')
        for k, c in enumerate(r):
            st = f' style="text-align:{aligns[k]}"' if k < len(aligns) and aligns[k] else ''
            cls = ' class="mono"' if c.startswith('`') and c.endswith('`') else ''
            out.append(f'<td{cls}{st}>{inline(c)}</td>')
        out.append('</tr>')
    out.append('</tbody></table></div>')
    return out, i


def parse_block(lines, i):
    """:::stats / :::cards / :::note / :::warn"""
    head = lines[i].strip()[3:].strip()
    kind, _, title = head.partition(' ')
    body = []
    i += 1
    while i < len(lines) and lines[i].strip() != ':::':
        if lines[i].strip():
            body.append(lines[i].strip())
        i += 1
    i += 1
    if kind == 'stats':
        out = ['<div class="stat-row">']
        for ln in body:
            f = [x.strip() for x in ln.split('|')]
            while len(f) < 3:
                f.append('')
            out.append(f'<div class="stat"><div class="sl">{inline(f[0])}</div>'
                       f'<div class="sv">{inline(f[1])}</div>'
                       f'<div class="sn">{inline(f[2])}</div></div>')
        out.append('</div>')
        return out, i
    if kind == 'cards':
        out = ['<div class="cards">']
        for ln in body:
            f = [x.strip() for x in ln.split('|')]
            while len(f) < 2:
                f.append('')
            out.append('<div class="card">'
                       f'<h4>{inline(f[0])}</h4><p>{inline(f[1])}</p></div>')
        out.append('</div>')
        return out, i
    cls = 'warnb' if kind in ('warn', 'danger') else 'note'
    out = [f'<div class="{cls}">']
    if title:
        out.append(f'<div class="ct">{inline(title)}</div>')
    for ln in body:
        out.append(f'<p>{inline(ln)}</p>')
    out.append('</div>')
    return out, i


SVG_MARKER = ('<defs><marker id="ar-{n}" viewBox="0 0 10 10" refX="9" refY="5" '
              'markerWidth="7" markerHeight="7" orient="auto">'
              '<path d="M0 0 L10 5 L0 10 z" fill="#8f8899"/></marker></defs>')


def fix_svg(block, n):
    """每个 SVG 注入唯一箭头标记，避免多图共用 id 导致箭头丢失。"""
    block = block.replace('url(#ar)', f'url(#ar-{n})')
    return re.sub(r'(<svg\b[^>]*>)', lambda m: m.group(1) + SVG_MARKER.format(n=n), block, count=1)


def build_body(md):
    lines = md.split('\n')
    out, i = [], 0
    svg_n = 0
    title = ''
    deck = []
    sec = 0
    sub = 0
    toc = []
    open_sec = False
    while i < len(lines):
        ln = lines[i]
        s = ln.strip()

        if s.startswith('# ') and not title:
            title = s[2:].strip()
            i += 1
            continue

        if s.startswith('> ') and not sec:
            deck.append(s[2:].strip())
            i += 1
            continue

        if s.startswith('```'):
            lang = s[3:].strip()
            i += 1
            buf = []
            while i < len(lines) and not lines[i].strip().startswith('```'):
                buf.append(lines[i])
                i += 1
            i += 1
            out.append(f'<pre class="code"><code>{H.escape(chr(10).join(buf))}</code></pre>')
            continue

        if s.startswith(':::'):
            blk, i = parse_block(lines, i)
            out.extend(blk)
            continue

        # 原样直通的 HTML 块
        m = re.match(r'<(svg|figure|div|table|section|aside)\b', s)
        if m and not s.startswith('</'):
            tag = m.group(1)
            buf = [ln]
            depth = s.count('<' + tag) - s.count('</' + tag)
            i += 1
            while i < len(lines) and depth > 0:
                buf.append(lines[i])
                depth += lines[i].count('<' + tag) - lines[i].count('</' + tag)
                i += 1
            blk = '\n'.join(buf)
            if tag in ('svg', 'figure'):
                svg_n += 1
                blk = fix_svg(blk, svg_n)
            out.append(blk)
            continue

        if s.startswith('> '):
            buf = []
            while i < len(lines) and lines[i].strip().startswith('> '):
                buf.append(lines[i].strip()[2:])
                i += 1
            out.append('<blockquote><p>' + inline(' '.join(buf)) + '</p></blockquote>')
            continue

        if s.startswith('## '):
            if open_sec:
                out.append('</section>')
            open_sec = True
            sec += 1
            sub = 0
            t = s[3:].strip()
            sid = f's{sec}'
            out.append(f'<section id="{sid}"><h2><span class="num">{sec:02d}</span>{inline(t)}</h2>')
            toc.append((sid, re.sub(r'[`*]', '', t), False))
            i += 1
            continue

        if s.startswith('### '):
            sub += 1
            t = s[4:].strip()
            sid = f's{sec}-{sub}'
            out.append(f'<h3 id="{sid}">{inline(t)}</h3>')
            toc.append((sid, re.sub(r'[`*]', '', t), True))
            i += 1
            continue

        if s == '---':
            if open_sec:
                out.append('</section>')
                open_sec = False
            i += 1
            continue

        if is_table_row(s) and i + 1 < len(lines) and re.match(r'^\|[\s:|-]+\|$', lines[i + 1].strip()):
            blk, i = parse_table(lines, i)
            out.extend(blk)
            continue

        if re.match(r'^[-*] ', s):
            items = []
            while i < len(lines) and re.match(r'^[-*] ', lines[i].strip()):
                items.append(lines[i].strip()[2:])
                i += 1
            out.append('<ul>' + ''.join(f'<li>{inline(x)}</li>' for x in items) + '</ul>')
            continue

        if re.match(r'^\d+\.\s', s):
            items = []
            while i < len(lines) and re.match(r'^\d+\.\s', lines[i].strip()):
                items.append(re.sub(r'^\d+\.\s+', '', lines[i].strip()))
                i += 1
            out.append('<ol>' + ''.join(f'<li>{inline(x)}</li>' for x in items) + '</ol>')
            continue

        if not s:
            i += 1
            continue

        # 段落
        buf = []
        while i < len(lines) and lines[i].strip() and not re.match(
                r'^(#|\||>|:::|---|<|[-*] |\d+\. |```)', lines[i].strip()):
            buf.append(lines[i].strip())
            i += 1
        if not buf:
            buf.append(lines[i].strip())
            i += 1
        out.append(f'<p>{inline(" ".join(buf))}</p>')

    if open_sec:
        out.append('</section>')
    return title, ' '.join(deck), '\n'.join(out), toc


def main():
    for idx, (slug, title, kicker, sub) in enumerate(PAGES):
        src = os.path.join(ROOT, 'pages', f'{slug}.md')
        md = open(src, encoding='utf-8').read()
        t, deck, body, toc = build_body(md)
        title = t or title
        deck = deck or sub
        topnav = ''.join(
            f'<a href="{s}.html"{" class=\"on\"" if s == slug else ""}>{tt}</a>'
            for s, tt, _, _ in PAGES)
        tochtml = '\n'.join(
            f'<a href="#{sid}"{" class=\"sub\"" if issub else ""}>{lab}</a>'
            for sid, lab, issub in toc)
        prev = ''
        nxt = ''
        if idx > 0:
            ps, pt, _, _ = PAGES[idx - 1]
            prev = f'<a href="{ps}.html"><b>上一页</b>{pt}</a>'
        if idx < len(PAGES) - 1:
            ns, nt, _, _ = PAGES[idx + 1]
            nxt = f'<a href="{ns}.html"><b>下一页</b>{nt}</a>'
        meta = ('<span><b>主题</b> 应用密码学 · 算法原理与工程选型</span>'
                '<span><b>规范基线</b> FIPS 186-5 / SP 800-57 / RFC 8017 / RFC 8032</span>'
                '<span><b>实测环境</b> OpenSSL 3.5.2 · i5-1038NG7 · macOS 15.6</span>'
                '<span><b>版本</b> v1.0 · 2026.12</span>')
        html = TPL.format(title=title, deck=deck, kicker=kicker, meta=meta, toc=tochtml,
                          body=body, prev=prev, next=nxt, topnav=topnav, css=CSS)
        dst = os.path.join(ROOT, f'{slug}.html')
        open(dst, 'w', encoding='utf-8').write(html)
        print(f'built {slug}.html  {len(html):>7} chars  {len(toc)} toc')


if __name__ == '__main__':
    main()
