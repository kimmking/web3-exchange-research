#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
应用密码学工程笔记 · 合订本生成
    python3 docs/crypto/_build/book.py

读已构建的 20 份 <slug>.html，按 series.json 顺序合成一本：
  封面 → 总目录（分卷 + 各卷章节）→ 全卷正文（每卷另起一页）
产物：docs/crypto/crypto-book.html 与 docs/crypto/crypto-book.pdf（Chrome headless）
"""
import os
import re
import json
import html as H
import tempfile
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

CHROME_CANDIDATES = [
    '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
    '/Applications/Chromium.app/Contents/MacOS/Chromium',
    '/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge',
    shutil.which('google-chrome') or '',
    shutil.which('chromium') or '',
]


def find_chrome():
    for c in CHROME_CANDIDATES:
        if c and os.path.exists(c):
            return c
    return None


def strip_tags(s):
    return re.sub(r'<[^>]+>', '', s).strip()


def main():
    series = json.load(open(os.path.join(ROOT, 'series.json'), encoding='utf-8'))
    first = open(os.path.join(ROOT, 'index.html'), encoding='utf-8').read()
    css = re.search(r'<style>(.*?)</style>', first, re.S).group(1)
    css += """
.cover{break-after:page;padding:26mm 0 0 0}
.cover .ck{font-family:var(--mono);font-size:11.5px;letter-spacing:.2em;color:var(--accent);font-weight:600}
.cover h1{font-size:44px;line-height:1.25;margin:18px 0 10px;letter-spacing:-.02em}
.cover .sub{font-size:19px;color:var(--ink-2);margin:0 0 30px}
.cover .rule{height:3px;width:64px;background:var(--accent);margin:26px 0}
.cover .blurb{font-size:13.5px;color:var(--ink-2);max-width:560px;line-height:1.9}
.cover .cmeta{margin-top:34px;font-size:12px;color:var(--ink-3);line-height:1.9}
.booktoc{break-after:page}
.booktoc h2{border-bottom:2px solid var(--ink);font-size:20px;display:block;padding-bottom:8px;margin-bottom:14px}
.booktoc table{font-size:10.5px}
.booktoc td{padding:4px 6px}
.toc-grid{display:grid;grid-template-columns:1fr 1fr;gap:8px 18px;margin-top:14px}
.toc-blk{border:1px solid var(--line);border-radius:6px;padding:7px 10px;break-inside:avoid}
.toc-blk .tt{font-size:11px;font-weight:700;color:var(--ink)}
.toc-blk .tt i{font-family:var(--mono);font-style:normal;color:var(--accent);margin-right:6px}
.toc-blk .ts{font-size:9.2px;color:var(--ink-3);line-height:1.6;margin-top:3px}
.vol-break{break-before:page}
.vol-hero{border-bottom:1px solid #ddd;padding-bottom:12px;margin-bottom:16px}
.vol-hero .kicker{margin-bottom:8px;font-size:9pt}
.vol-hero h1{font-size:22pt;margin:0 0 8px}
.vol-hero .deck{font-size:10pt;margin-bottom:8px}
.vol-hero .meta{font-size:8pt}
@media print{
  .cover{padding:30mm 0 0 0}
  .cover h1{font-size:32pt}
  .booktoc td{font-size:8pt}
  .toc-blk .tt{font-size:8.4pt}.toc-blk .ts{font-size:7.2pt}
  .vol-hero h1{font-size:18pt}
}
"""
    out = []
    out.append('<!DOCTYPE html><html lang="zh-CN"><head><meta charset="UTF-8">')
    out.append('<title>应用密码学工程笔记 · 合订本</title>')
    out.append(f'<style>{css}</style></head><body>')

    # 封面
    out.append('''
<div class="cover">
  <div class="ck">APPLIED CRYPTOGRAPHY · ENGINEERING NOTES</div>
  <h1>应用密码学<br>工程笔记</h1>
  <p class="sub">从一次 HTTPS 握手到后量子迁移 · 18 卷 + 2 附录</p>
  <div class="rule"></div>
  <p class="blurb">按「解决什么问题」组织，而不是按数学难题：六种原语、一次 TLS 1.3 握手、四个应用战场、一份事故档案与 16 个反模式，最后落到 PQC 迁移顺序、实测台账与选型速查卡。全书 62 张手写 SVG、73 条本机实测，数字均可按卷复查。</p>
  <div class="cmeta">
    规范基线：FIPS 186-5 / SP 800-57 / RFC 8017 / RFC 8032 / RFC 8446 / FIPS 203-205<br>
    实测环境：Intel i5-1038NG7 · macOS 15.6 · OpenSSL 3.5.2 单线程<br>
    数据截至：2026-12-18　·　共 20 卷　·　合订本由单页构建产物按卷序汇编
  </div>
</div>''')

    # 总目录
    out.append('<div class="booktoc"><h2>总目录</h2>')
    out.append('<div class="tw"><table><thead><tr><th>卷</th><th>标题</th><th>内容</th></tr></thead><tbody>')
    for v in series:
        out.append(f'<tr><td class="mono">{v["id"]}</td><td><strong>{H.escape(v["title"])}</strong></td>'
                   f'<td>{H.escape(v["deck"])}</td></tr>')
    out.append('</tbody></table></div>')
    out.append('<div class="toc-grid">')
    for v in series:
        h = open(os.path.join(ROOT, f'{v["slug"]}.html'), encoding='utf-8').read()
        secs = [strip_tags(m) for m in re.findall(r'<h2><span class="num">\d+</span>(.*?)</h2>', h)]
        out.append(f'<div class="toc-blk"><div class="tt"><i>{v["id"]}</i>{H.escape(v["title"])}</div>'
                   f'<div class="ts">{H.escape(" · ".join(secs))}</div></div>')
    out.append('</div></div>')

    # 各卷正文
    for v in series:
        slug = v['slug']
        h = open(os.path.join(ROOT, f'{slug}.html'), encoding='utf-8').read()
        kicker = re.search(r'<div class="kicker">(.*?)</div>', h, re.S).group(1)
        h1 = re.search(r'<h1>(.*?)</h1>', h, re.S).group(1)
        deck = re.search(r'<p class="deck">(.*?)</p>', h, re.S).group(1)
        meta = re.search(r'<div class="meta">(.*?)</div>', h, re.S).group(1)
        main = re.search(r'<main>(.*?)<footer class="pager">', h, re.S).group(1)
        out.append(f'<div class="vol-break"><div class="vol-hero">'
                   f'<div class="kicker">{kicker}</div><h1>{h1}</h1>'
                   f'<p class="deck">{deck}</p><div class="meta">{meta}</div></div>'
                   f'{main}</div>')

    out.append('</body></html>')
    doc = '\n'.join(out)
    html_path = os.path.join(ROOT, 'crypto-book.html')
    open(html_path, 'w', encoding='utf-8').write(doc)
    print(f'built crypto-book.html  {len(doc)} chars')

    chrome = find_chrome()
    if not chrome:
        print('未找到 Chrome，跳过 crypto-book.pdf')
        return 0
    pdf_path = os.path.join(ROOT, 'crypto-book.pdf')
    prof = tempfile.mkdtemp(prefix='crypto-book-')
    cmd = [chrome, '--headless=new', '--disable-gpu', '--no-sandbox',
           f'--user-data-dir={prof}', '--no-pdf-header-footer',
           '--run-all-compositor-stages-before-draw', '--virtual-time-budget=6000',
           f'--print-to-pdf={pdf_path}', 'file://' + html_path]
    r = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=300)
    shutil.rmtree(prof, ignore_errors=True)
    if not os.path.exists(pdf_path) or os.path.getsize(pdf_path) < 100_000:
        print('合订本导出失败：', r.stderr.decode('utf-8', 'ignore')[-300:])
        return 1
    data = open(pdf_path, 'rb').read()
    pages = len(re.findall(rb'/Type\s*/Page[^s]', data))
    print(f'built crypto-book.pdf   {len(data):,} B  pages≈{pages}')
    return 0


if __name__ == '__main__':
    sys.exit(main())
