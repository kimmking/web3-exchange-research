#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
交易所研究报告构建器（v3.0 早期模板，仅作参考；当前报告以 HTML 为源、由 tools/md_export.py 导出 Markdown）。

用法:
    python3 _build/build.py mexc/mexc-research.md

约定:
  - 第一行 `# 标题` 作为报告标题；紧随其后的 `> 副标题` 作为 deck。
  - `## ` 二级标题生成章节（自动编号 s1..sn），`### ` 为小节。
  - `:::stats` 块内每行 `标签 | 数值 | 注释` 生成四列统计卡。
  - `:::cards` 块内每行 `标题 | 正文` 生成判断卡。
  - `:::callout 标题` ... `:::` 生成提示框。
  - 以 `<` 开头的行视为原始 HTML（内联 SVG 直接粘贴）。
"""
import os
import re
import sys
import html as H

# ---------------- 基础 markdown 解析 ----------------

def inline(t):
    t = H.escape(t, quote=False)
    t = re.sub(r'`([^`]+)`', r'<code>\1</code>', t)
    t = re.sub(r'\*\*([^*]+)\*\*', r'<strong>\1</strong>', t)
    t = re.sub(r'(?<!\*)\*([^*]+)\*(?!\*)', r'<em>\1</em>', t)
    t = re.sub(r'\[([^\]]+)\]\(([^)]+)\)',
               r'<a href="\2" target="_blank" rel="noopener">\1</a>', t)
    return t


def parse_table(lines, i):
    head = [c.strip() for c in lines[i].strip().strip('|').split('|')]
    align = []
    for c in lines[i + 1].strip().strip('|').split('|'):
        c = c.strip()
        if c.startswith(':') and c.endswith(':'):
            align.append('center')
        elif c.endswith(':'):
            align.append('right')
        else:
            align.append('')
    i += 2
    rows = []
    while i < len(lines) and lines[i].strip().startswith('|'):
        rows.append([c.strip() for c in lines[i].strip().strip('|').split('|')])
        i += 1
    out = ['<div class="tw"><table>', '<thead><tr>']
    for k, c in enumerate(head):
        a = f' style="text-align:{align[k]}"' if k < len(align) and align[k] else ''
        out.append(f'<th{a}>{inline(c)}</th>')
    out.append('</tr></thead><tbody>')
    for r in rows:
        out.append('<tr>')
        for k, c in enumerate(r):
            a = f' style="text-align:{align[k]}"' if k < len(align) and align[k] else ''
            out.append(f'<td{a}>{inline(c)}</td>')
        out.append('</tr>')
    out.append('</tbody></table></div>')
    return out, i


def build_body(md):
    lines = md.split('\n')
    out, i = [], 0
    sec = 0
    title = ''
    deck = ''
    in_list = None
    while i < len(lines):
        ln = lines[i]
        s = ln.strip()

        # 标题
        if s.startswith('# ') and not title:
            title = s[2:].strip()
            i += 1
            continue
        if s.startswith('## '):
            sec += 1
            txt = s[3:].strip()
            out.append(f'<section id="s{sec}"><h2><span class="num">{sec:02d}</span>{inline(txt)}</h2>')
            i += 1
            continue
        if s.startswith('### '):
            out.append(f'<h3>{inline(s[4:].strip())}</h3>')
            i += 1
            continue

        # 自定义块
        if s.startswith(':::stats'):
            rows = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith(':::'):
                if lines[i].strip():
                    p = [x.strip() for x in lines[i].strip().split('|')]
                    while len(p) < 3:
                        p.append('')
                    rows.append(p[:3])
                i += 1
            i += 1
            out.append('<div class="stat-row">')
            for lab, val, note in rows:
                out.append(f'<div class="stat"><div class="sl">{inline(lab)}</div>'
                           f'<div class="sv">{inline(val)}</div>'
                           f'<div class="sn">{inline(note)}</div></div>')
            out.append('</div>')
            continue
        if s.startswith(':::cards'):
            i += 1
            out.append('<div class="verdicts">')
            while i < len(lines) and not lines[i].strip().startswith(':::'):
                if lines[i].strip():
                    p = [x.strip() for x in lines[i].strip().split('|', 1)]
                    t = p[0]
                    b = p[1] if len(p) > 1 else ''
                    out.append(f'<div class="vc"><h4>{inline(t)}</h4><p>{inline(b)}</p></div>')
                i += 1
            i += 1
            out.append('</div>')
            continue
        if s.startswith(':::callout'):
            head = s[len(':::callout'):].strip()
            i += 1
            buf = []
            while i < len(lines) and not lines[i].strip().startswith(':::'):
                buf.append(lines[i])
                i += 1
            i += 1
            out.append('<div class="callout">')
            if head:
                out.append(f'<div class="ct">{inline(head)}</div>')
            out.append(render_blocks(buf))
            out.append('</div>')
            continue

        # 原始 HTML（SVG / figure）
        if s.startswith('<'):
            buf = [ln]
            # 若为单行自闭合或成对，按缩进/标签配对收集
            if not (s.endswith('/>') or s.startswith('<!--')):
                tag = re.match(r'<([a-zA-Z]+)', s)
                if tag:
                    tk = tag.group(1)
                    depth = ln.count('<' + tk) - ln.count('</' + tk)
                    if tk == 'svg':
                        depth = 1 if '</svg>' not in ln else 0
                    while depth > 0 and i + 1 < len(lines):
                        i += 1
                        buf.append(lines[i])
                        depth += lines[i].count('<' + tk) - lines[i].count('</' + tk)
                        if tk == 'svg' and '</svg>' in lines[i]:
                            depth = 0
            out.append('\n'.join(buf))
            i += 1
            continue

        # 表格
        if s.startswith('|') and i + 1 < len(lines) and re.match(r'^\|[\s:\-\|]+\|$', lines[i + 1].strip()):
            tb, i = parse_table(lines, i)
            out.extend(tb)
            continue

        # 分隔线
        if s == '---':
            out.append('<hr>')
            i += 1
            continue

        # 引用
        if s.startswith('>'):
            buf = []
            while i < len(lines) and lines[i].strip().startswith('>'):
                buf.append(lines[i].strip().lstrip('>').strip())
                i += 1
            if not deck and not out:
                deck = inline(' '.join(buf))
            else:
                out.append(f'<blockquote><p>{inline(" ".join(buf))}</p></blockquote>')
            continue

        # 列表
        if re.match(r'^[-*] ', s) or re.match(r'^\d+\. ', s):
            ordered = bool(re.match(r'^\d+\. ', s))
            tag = 'ol' if ordered else 'ul'
            items = []
            while i < len(lines):
                t = lines[i].strip()
                if re.match(r'^[-*] ', t) or re.match(r'^\d+\. ', t):
                    items.append(re.sub(r'^([-*]|\d+\.)\s+', '', t))
                    i += 1
                elif t and not t.startswith('|') and lines[i].startswith('  ') and items:
                    items[-1] += ' ' + t
                    i += 1
                else:
                    break
            out.append(f'<{tag}>')
            for it in items:
                out.append(f'<li>{inline(it)}</li>')
            out.append(f'</{tag}>')
            continue

        if not s:
            i += 1
            continue

        # 段落
        buf = []
        while i < len(lines) and lines[i].strip() and not re.match(
                r'^(#|\||>|:::|---|<|[-*] |\d+\. )', lines[i].strip()):
            buf.append(lines[i].strip())
            i += 1
        if not buf:
            buf.append(lines[i].strip())
            i += 1
        out.append(f'<p>{inline(" ".join(buf))}</p>')

    return title, deck, '\n'.join(out)


def render_blocks(lines):
    return build_body('\n'.join(lines))[2]


# ---------------- 模板 ----------------

CSS = r"""
:root{--bg:#f7f6f4;--paper:#fff;--ink:#1c1b1a;--ink-2:#4a4744;--ink-3:#7a7570;
--line:#e3dfd9;--line-2:#efebe5;--accent:#5b3fa8;--accent-soft:#f0ecf8;
--warn:#a8431f;--warn-soft:#fbeee8;--ok:#1f6b4f;--ok-soft:#e9f3ee;
--mono:ui-monospace,SFMono-Regular,"SF Mono",Menlo,Consolas,monospace;}
*{box-sizing:border-box;}
html{scroll-behavior:smooth;}
body{margin:0;background:var(--bg);color:var(--ink);
font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Hiragino Sans GB","Microsoft YaHei",sans-serif;
font-size:15px;line-height:1.85;-webkit-font-smoothing:antialiased;}
.wrap{max-width:1180px;margin:0 auto;padding:0 28px 100px;}
header.hero{background:var(--paper);border-bottom:1px solid var(--line);padding:56px 0 40px;margin-bottom:40px;}
.hero-inner{max-width:1180px;margin:0 auto;padding:0 28px;}
.kicker{font-size:12px;letter-spacing:.22em;text-transform:uppercase;color:var(--accent);font-weight:600;margin-bottom:16px;}
h1{font-size:38px;line-height:1.25;margin:0 0 16px;letter-spacing:-.02em;font-weight:700;}
.deck{font-size:17px;color:var(--ink-2);max-width:820px;line-height:1.75;margin:0 0 22px;}
.meta{display:flex;flex-wrap:wrap;gap:8px 20px;font-size:12.5px;color:var(--ink-3);}
.meta b{color:var(--ink-2);font-weight:600;}
.layout{display:grid;grid-template-columns:212px minmax(0,1fr);gap:52px;align-items:start;}
nav.toc{position:sticky;top:28px;font-size:13px;border-left:2px solid var(--line);padding-left:16px;}
nav.toc .tl{font-size:11px;letter-spacing:.18em;text-transform:uppercase;color:var(--ink-3);margin-bottom:10px;}
nav.toc a{display:block;color:var(--ink-2);text-decoration:none;padding:4px 0;line-height:1.45;}
nav.toc a:hover{color:var(--accent);}
main{min-width:0;}
section{margin-bottom:46px;scroll-margin-top:20px;}
h2{font-size:25px;line-height:1.35;margin:0 0 18px;padding-bottom:12px;border-bottom:1px solid var(--line);
display:flex;align-items:baseline;gap:12px;font-weight:700;letter-spacing:-.01em;}
h2 .num{font-family:var(--mono);font-size:13px;color:var(--accent);font-weight:600;letter-spacing:.06em;}
h3{font-size:17.5px;margin:30px 0 10px;font-weight:650;}
h4{font-size:15px;margin:0 0 6px;font-weight:650;}
p{margin:0 0 14px;color:var(--ink-2);}
strong{color:var(--ink);font-weight:650;}
a{color:var(--accent);}
ul,ol{margin:0 0 16px;padding-left:22px;color:var(--ink-2);}
li{margin-bottom:6px;}
code{font-family:var(--mono);font-size:12.5px;background:var(--line-2);padding:1px 5px;border-radius:3px;color:#6b4a2f;}
hr{border:0;border-top:1px solid var(--line);margin:34px 0;}
blockquote{margin:0 0 18px;padding:12px 18px;background:var(--paper);border-left:3px solid var(--accent);color:var(--ink-2);}
blockquote p{margin:0;}
.stat-row{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:12px;margin:6px 0 26px;}
.stat{background:var(--paper);border:1px solid var(--line);border-radius:10px;padding:16px 16px 14px;min-width:0;}
.sl{font-size:11.5px;color:var(--ink-3);letter-spacing:.04em;margin-bottom:8px;overflow-wrap:anywhere;}
.sv{font-size:26px;font-weight:700;line-height:1.15;letter-spacing:-.02em;font-variant-numeric:tabular-nums;overflow-wrap:anywhere;}
.sn{font-size:11.5px;color:var(--ink-3);margin-top:7px;line-height:1.5;overflow-wrap:anywhere;}
.verdicts{display:grid;grid-template-columns:1fr 1fr;gap:14px;margin:8px 0 24px;}
.vc{background:var(--paper);border:1px solid var(--line);border-radius:10px;padding:16px 18px;}
.vc p{margin:0;font-size:13.5px;line-height:1.65;color:var(--ink-2);}
.callout{background:var(--warn-soft);border:1px solid #f0d9cd;border-left:3px solid var(--warn);
border-radius:6px;padding:14px 18px;margin:18px 0 22px;}
.callout .ct{font-weight:650;color:var(--warn);margin-bottom:6px;font-size:14px;}
.callout p{margin:0 0 8px;font-size:13.5px;}
.callout p:last-child{margin:0;}
.tw{overflow-x:auto;margin:10px 0 22px;background:var(--paper);border:1px solid var(--line);border-radius:8px;}
table{width:100%;border-collapse:collapse;font-size:13px;}
th{background:#faf8f5;text-align:left;font-weight:650;color:var(--ink);padding:10px 12px;
border-bottom:1px solid var(--line);white-space:nowrap;}
td{padding:9px 12px;border-bottom:1px solid var(--line-2);color:var(--ink-2);vertical-align:top;}
tr:last-child td{border-bottom:0;}
figure{margin:20px 0 26px;background:var(--paper);border:1px solid var(--line);border-radius:10px;padding:22px 20px 12px;}
figure svg{display:block;width:100%;height:auto;}
figcaption{font-size:12px;color:var(--ink-3);margin-top:10px;text-align:center;}
footer{margin-top:60px;padding-top:22px;border-top:1px solid var(--line);font-size:12px;color:var(--ink-3);}
.pos{color:#a8431f;font-weight:600;}
.neg{color:#1f6b4f;font-weight:600;}
@media (max-width:900px){.layout{grid-template-columns:1fr;}nav.toc{display:none;}
.stat-row{grid-template-columns:1fr 1fr;}.verdicts{grid-template-columns:1fr;}h1{font-size:28px;}}
@media print{
  @page{size:A4;margin:15mm 13mm 14mm;}
  body{background:#fff;font-size:10pt;line-height:1.65;}
  .wrap{max-width:none;padding:0;}
  header.hero{padding:0 0 14px;margin-bottom:18px;border-bottom:1px solid #ddd;}
  .hero-inner{padding:0;}
  h1{font-size:22pt;}
  .deck{font-size:10.5pt;}
  nav.toc{display:none;}
  .layout{display:block;}
  section{margin-bottom:18pt;}
  h2{font-size:14pt;break-after:avoid;}
  h3{font-size:11pt;break-after:avoid;}
  figure,table,.vc,.stat{break-inside:avoid;}
  .tw{overflow:visible;break-inside:auto;}
  figure{padding:10px 8px 4px;}
  th,td{padding:5px 7px;font-size:8.6pt;}
  th{white-space:normal;}
  .stat-row{grid-template-columns:repeat(4,minmax(0,1fr));gap:8px;}
  .stat{padding:10px 11px 8px;}
  .sl{font-size:8pt;margin-bottom:5px;}
  .sv{font-size:15pt;line-height:1.2;}
  .sn{font-size:8pt;margin-top:5px;line-height:1.4;}
  .verdicts{grid-template-columns:1fr 1fr;}
  a{color:inherit;text-decoration:none;}
  .pagebreak{break-before:page;}
}
"""

TPL = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{title} · {date}</title>
<style>{css}</style>
</head>
<body>
<header class="hero"><div class="hero-inner">
  <div class="kicker">{kicker}</div>
  <h1>{title}</h1>
  <p class="deck">{deck}</p>
  <div class="meta">{meta}</div>
</div></header>
<div class="wrap"><div class="layout">
<nav class="toc"><div class="tl">目录</div>{toc}</nav>
<main>
{body}
<footer>本报告由公开资料整理，数据口径与来源见各章标注及附录。撰写日期 {date}。不构成投资建议。</footer>
</main>
</div></div>
</body>
</html>
"""


def main():
    path = sys.argv[1]
    md = open(path, encoding='utf-8').read()
    title, deck, body = build_body(md)
    secs = re.findall(r'<section id="(s\d+)"><h2><span class="num">\d+</span>(.*?)</h2>', body)
    toc = '\n'.join(f'<a href="#{i}">{t}</a>' for i, t in secs)
    slug = os.path.basename(path).replace('-research.md', '')
    name = {'mexc': 'MEXC', 'gate': 'Gate', 'xt': 'XT', 'bitunix': 'Bitunix',
            'bitget': 'Bitget', 'bybit': 'Bybit', 'coinw': 'CoinW',
            'compare': '二十四家交易所横评', 'okx': 'OKX', 'binance': 'Binance',
            'coinbase': 'Coinbase', 'kraken': 'Kraken', 'cryptocom': 'Crypto.com',
            'htx': 'HTX', 'kucoin': 'KuCoin', 'bingx': 'BingX', 'lbank': 'LBank',
            'hotcoin': 'Hotcoin', 'upbit': 'Upbit', 'bithumb': 'Bithumb',
            'deribit': 'Deribit', 'bitvavo': 'Bitvavo', 'bitfinex': 'Bitfinex',
            'bitstamp': 'Bitstamp', 'gemini': 'Gemini',
            'compliance': '合规交易所专题'}.get(slug, slug)
    meta = (f'<span><b>研究标的</b> {name}</span>'
            '<span><b>数据截止</b> 2026-12-26</span>'
            '<span><b>版本</b> v1.1</span>')
    out = TPL.format(title=title, deck=deck, meta=meta, toc=toc, body=body,
                     css=CSS, date='2026.12', kicker=f'Exchange Research · {name}')
    dst = path.replace('.md', '.html')
    open(dst, 'w', encoding='utf-8').write(out)
    print('built', dst, len(out), 'chars', len(secs), 'sections')


if __name__ == '__main__':
    main()
