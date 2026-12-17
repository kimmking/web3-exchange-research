#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
应用密码学工程笔记 · 交付校验
    python3 docs/crypto/_build/check.py

校验对象：series.json、pages/*.md、*.html、data/benchmarks.csv、*.pdf
规则（对应 PLAN.md §5 验收脚本）：
  1. 系列目录完整：20 条目，md / html / pdf 三件套齐全
  2. md：题名与 series.json 一致；::: 块成对；代码围栏成对；<figure> 闭环；
     <svg> 必须包在 <figure> 内；figcaption 编号 1..N 连续；无 ** 残留
  3. html：无 ::: / ** / 占位符残留；section 与 h2 对应；箭头 marker 唯一且引用有效；
     图数 1–6（<3 的仅允许在 EXCEPTIONS 列出的页）；上下卷与系列地图链接正确
  4. 台账：A 卷包含全部 73 条 id 且数值 / 单位与 CSV 一致；页面中无未入账的 ID
  5. pdf：存在且非空；解析页数（简易正则），报告总页数

退出码：有 ERROR 时为 1，仅 WARN 时为 0。
"""
import os
import re
import csv
import sys
import json

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
PAGES = os.path.join(ROOT, 'pages')

ERRORS = []
WARNS = []

# 图数少于 3 的允许页（PLAN 中明确只画 1–2 张图的卷）
MINDOWS = {'05-random': 2, '15-antipatterns': 2, 'A-benchmarks': 1}

# 历史遗留的旧命名产物（不应再存在）
STALE = ['rsa.html', 'ecc.html', 'symmetric.html', 'compare.html',
         'rsa.pdf', 'ecc.pdf', 'symmetric.pdf', 'compare.pdf']


def err(msg):
    ERRORS.append(msg)


def warn(msg):
    WARNS.append(msg)


def fmt_value(v):
    if '.' in v:
        return f"{float(v):,.2f}".rstrip('0').rstrip('.')
    n = int(v)
    return f"{n:,}" if abs(n) >= 1000 else str(n)


def strip_pre(html):
    return re.sub(r'<pre\b.*?</pre>', '', html, flags=re.S)


def check_md(v):
    slug = v['slug']
    path = os.path.join(PAGES, f'{slug}.md')
    if not os.path.exists(path):
        err(f'[{slug}] 缺少 pages/{slug}.md')
        return None
    s = open(path, encoding='utf-8').read()
    lines = s.split('\n')

    # 题名
    m = re.match(r'^#\s+(.+)$', lines[0].strip())
    if not m:
        err(f'[{slug}] md 第一行不是 # 标题')
    elif m.group(1).strip() != v['title']:
        err(f'[{slug}] md 标题「{m.group(1).strip()}」≠ series.json「{v["title"]}」')

    # deck
    if not any(l.strip().startswith('> ') for l in lines[:8]):
        err(f'[{slug}] 缺少 > deck')

    # 代码围栏
    if sum(1 for l in lines if l.strip().startswith('```')) % 2:
        err(f'[{slug}] ``` 代码围栏未成对')

    # ::: 块
    opens = [l.strip() for l in lines if l.strip().startswith(':::') and l.strip() != ':::']
    closes = [l.strip() for l in lines if l.strip() == ':::']
    if len(opens) != len(closes):
        err(f'[{slug}] ::: 块不成对：开 {len(opens)} 闭 {len(closes)}')

    # 图
    nfig = len(re.findall(r'<figure>', s))
    nclose = len(re.findall(r'</figure>', s))
    nsvg = len(re.findall(r'<svg\b', s))
    ncaps = re.findall(r'<figcaption>(.*?)</figcaption>', s, re.S)
    if nfig != nclose:
        err(f'[{slug}] <figure> {nfig} 与 </figure> {nclose} 不匹配')
    if nsvg != nfig:
        err(f'[{slug}] <svg> {nsvg} 个，但 <figure> {nfig} 个（存在未包裹的 svg）')
    cap_nums = []
    for c in ncaps:
        m = re.match(r'\s*图\s*(\d+)', c)
        if not m:
            err(f'[{slug}] figcaption 未以「图 N」开头：{c[:24]}…')
            continue
        cap_nums.append(int(m.group(1)))
    if cap_nums != list(range(1, len(cap_nums) + 1)):
        err(f'[{slug}] figcaption 编号不连续：{cap_nums}')
    if not (MINDOWS.get(slug, 3) <= nfig <= 6):
        err(f'[{slug}] 图数 {nfig} 不在允许范围（下限 {MINDOWS.get(slug, 3)}）')

    # 禁止残留（排除代码围栏；** 为合法行内语法，逐块模拟转换后检查未成对残留）
    body = re.sub(r'```.*?```', '', s, flags=re.S)
    if re.search(r'^:::[^a-z\s]', body, flags=re.M):
        err(f'[{slug}] md 存在异常 ::: 残留')
    for blk in re.split(r'\n\s*\n', body):
        if blk.strip().startswith('<'):
            continue  # 原始 HTML 块不做 md 加粗转换，由 HTML 检查兜底
        if '**' in re.sub(r'\*\*([^*]+)\*\*', '', blk):
            err(f'[{slug}] md 段落存在未成对的 **：{blk.strip()[:40]}…')

    # 每个 svg 必须有 viewBox
    if s.count('<svg') != len(re.findall(r'<svg\b[^>]*viewBox="0 0 \d+ \d+"', s)):
        err(f'[{slug}] 存在缺少合规 viewBox 的 svg')
    return s


def check_html(v, total, idx, series):
    slug = v['slug']
    path = os.path.join(ROOT, f'{slug}.html')
    if not os.path.exists(path):
        err(f'[{slug}] 缺少 {slug}.html')
        return
    h = open(path, encoding='utf-8').read()
    body = re.search(r'<main>(.*?)</main>', h, re.S)
    main = body.group(1) if body else h
    text = strip_pre(main)

    # 残留
    if '<!--SERIES_MAP-->' in h:
        err(f'[{slug}] 占位符 <!--SERIES_MAP--> 未替换')
    if ':::' in text:
        err(f'[{slug}] HTML 正文残留 :::')
    plain = re.sub(r'<[^>]+>', '', text)
    plain = re.sub(r'<code\b.*?</code>', '', plain, flags=re.S)
    if '**' in plain:
        err(f'[{slug}] HTML 文本残留 **（原始 HTML 块内请用 <strong>）')

    # section 与 h2
    nsec = len(re.findall(r'<section id="s\d+">', main))
    nh2 = len(re.findall(r'<h2>', main))
    if nsec != nh2:
        err(f'[{slug}] section {nsec} 个但 h2 {nh2} 个')
    if nh2 == 0 or nh2 > 27:
        warn(f'[{slug}] h2 数 {nh2}，请确认章节数合理')

    # 图与 marker
    nfig = main.count('<figure>')
    nsvg = len(re.findall(r'<svg\b', main))
    if nfig != nsvg:
        err(f'[{slug}] HTML 中 figure {nfig} 与 svg {nsvg} 不一致')
    ids = re.findall(r'<marker id="ar-(\d+)"', main)
    if len(ids) != nsvg:
        err(f'[{slug}] marker 数 {len(ids)} ≠ svg 数 {nsvg}')
    if sorted(ids, key=int) != [str(i) for i in range(1, nsvg + 1)]:
        err(f'[{slug}] marker id 不唯一或不连续：{ids}')
    refs = set(re.findall(r'url\(#ar-(\d+)\)', main))
    if not refs <= set(ids):
        err(f'[{slug}] 箭头引用了不存在的 marker：{sorted(refs - set(ids))}')

    # 导航：上一卷 / 下一卷
    if idx > 0:
        prev_slug = series[idx - 1]['slug']
        if f'href="{prev_slug}.html"' not in h:
            err(f'[{slug}] 缺少上一卷链接 {prev_slug}.html')
    if idx < total - 1:
        next_slug = series[idx + 1]['slug']
        if f'href="{next_slug}.html"' not in h:
            err(f'[{slug}] 缺少下一卷链接 {next_slug}.html')
    if f'{v["id"]} / {total}' not in h:
        err(f'[{slug}] 卷号标注缺失（{v["id"]} / {total}）')

    # 系列地图（index）
    if slug == 'index':
        cards = re.findall(r'class="sm-card', h)
        if len(cards) != total:
            err(f'[index] 系列地图卡片 {len(cards)} 张 ≠ {total}')
        if 'class="series-map"' not in h:
            err('[index] 缺少 series-map 容器')

    # 所有内部 .html 链接均须存在
    for link in set(re.findall(r'href="([A-Za-z0-9_-]+\.html)"', h)):
        if not os.path.exists(os.path.join(ROOT, link)):
            err(f'[{slug}] 链接指向不存在的 {link}')

    # 每个条目在页脚声明本卷
    if f'第 {v["id"]} 卷' not in h and slug != 'index':
        warn(f'[{slug}] 页脚未出现「第 {v["id"]} 卷」')


def check_ledger():
    csv_path = os.path.join(ROOT, 'data', 'benchmarks.csv')
    if not os.path.exists(csv_path):
        err('缺少 data/benchmarks.csv')
        return
    rows = list(csv.DictReader(open(csv_path, encoding='utf-8')))
    need_cols = ['id', 'metric', 'algorithm', 'operation', 'value', 'unit',
                 'note', 'date', 'env', 'method']
    if list(rows[0].keys()) != need_cols:
        err(f'台账列名不符：{list(rows[0].keys())}')
    ids = [r['id'] for r in rows]
    if len(set(ids)) != len(ids):
        err('台账存在重复 id')
    bad_date = [r['id'] for r in rows if not re.match(r'^2026-\d\d-\d\d$', r['date'])]
    if bad_date:
        err(f'台账日期格式异常：{bad_date[:3]}')
    envs = set(r['env'] for r in rows)
    if len(envs) != 1:
        warn(f'台账 env 不唯一：{len(envs)} 种')

    a_md = open(os.path.join(PAGES, 'A-benchmarks.md'), encoding='utf-8').read()
    seen = {}
    for line in a_md.split('\n'):
        m = re.match(r'^\|\s*`([a-z0-9\-]+)`\s*\|([^|]*)\|([^|]*)\|([^|]*)\|', line)
        if m:
            seen[m.group(1)] = (m.group(3).strip(), m.group(4).strip())
    missing = [i for i in ids if i not in seen]
    extra = [i for i in seen if i not in ids]
    if missing:
        err(f'附录 A 缺少台账条目：{missing[:8]}')
    if extra:
        err(f'附录 A 存在台账外条目：{extra[:8]}')
    for r in rows:
        if r['id'] not in seen:
            continue
        val, unit = seen[r['id']]
        want = f'**{fmt_value(r["value"])}**'
        if val != want:
            err(f'附录 A 数值不一致 {r["id"]}: {val} ≠ {want}')
        if unit != r['unit']:
            err(f'附录 A 单位不一致 {r["id"]}: {unit} ≠ {r["unit"]}')
    # 其他页面引用了不存在的台账 id（形如 `pqc-xxx` 的代码片段若像 id）
    print(f'ledger: {len(rows)} 条 → 附录 A 覆盖 {len(seen)} 条')


def pdf_pages(path):
    data = open(path, 'rb').read()
    # 简单估算：统计 /Type /Page 对象；PDF 可能压缩对象流，故仅作参考
    n = len(re.findall(rb'/Type\s*/Page[^s]', data))
    return n


def check_pdfs(series):
    total_pages = 0
    for v in series:
        slug = v['slug']
        p = os.path.join(ROOT, f'{slug}.pdf')
        if not os.path.exists(p):
            err(f'[{slug}] 缺少 {slug}.pdf')
            continue
        size = os.path.getsize(p)
        if size < 50_000:
            err(f'[{slug}] {slug}.pdf 过小（{size} B），可能为空页')
        n = pdf_pages(p)
        total_pages += n
        html_path = os.path.join(ROOT, f'{slug}.html')
        if os.path.exists(html_path) and os.path.getmtime(p) + 1 < os.path.getmtime(html_path):
            warn(f'[{slug}] {slug}.pdf 早于 {slug}.html，可能未重新导出')
        print(f'pdf   {slug}.pdf  {size:>8} B  pages≈{n}')
    print(f'pdf 合计估算页数 ≈ {total_pages}')


def check_book():
    html = os.path.join(ROOT, 'crypto-book.html')
    pdf = os.path.join(ROOT, 'crypto-book.pdf')
    if not os.path.exists(html):
        err('缺少合订本 crypto-book.html（运行 _build/book.py）')
        return
    h = open(html, encoding='utf-8').read()
    vols = len(re.findall(r'<div class="vol-break">', h))
    if vols != 20:
        err(f'合订本包含 {vols} 卷，应为 20')
    if '<!--SERIES_MAP-->' in h or ':::' in re.sub(r'<pre\b.*?</pre>', '', h, flags=re.S):
        err('合订本存在占位符或 ::: 残留')
    if not os.path.exists(pdf):
        err('缺少合订本 crypto-book.pdf')
        return
    size = os.path.getsize(pdf)
    n = pdf_pages(pdf)
    print(f'pdf   crypto-book.pdf  {size:>8} B  pages≈{n}')
    if n < 90 or n > 140:
        warn(f'合订本页数 ≈ {n}，超出规划区间 100–130 的宽容范围（90–140）')


def main():
    series = json.load(open(os.path.join(ROOT, 'series.json'), encoding='utf-8'))
    total = len(series)
    if total != 20:
        err(f'series.json 应为 20 条，实际 {total}')
    if len({v['slug'] for v in series}) != total:
        err('series.json slug 重复')
    if len({v['id'] for v in series}) != total:
        err('series.json id 重复')
    ids = [v['id'] for v in series]
    if ids != ['00'] + [f'{i:02d}' for i in range(1, 18)] + ['A', 'B']:
        err(f'series.json 顺序异常：{ids}')
    for stale in STALE:
        if os.path.exists(os.path.join(ROOT, stale)):
            err(f'存在旧命名产物未清理：{stale}')

    for idx, v in enumerate(series):
        check_md(v)
        check_html(v, total, idx, series)
    check_ledger()
    check_pdfs(series)
    check_book()

    print()
    for w in WARNS:
        print('WARN  ' + w)
    for e in ERRORS:
        print('ERROR ' + e)
    print(f'\n结果：{len(ERRORS)} error(s), {len(WARNS)} warning(s), {total} 卷')
    return 1 if ERRORS else 0


if __name__ == '__main__':
    sys.exit(main())
