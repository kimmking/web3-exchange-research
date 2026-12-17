#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
应用密码学工程笔记 · 批量导出 PDF（Chrome headless）
    python3 docs/crypto/_build/to_pdf.py            # 导出全部 20 份
    python3 docs/crypto/_build/to_pdf.py 17 A       # 只导出指定卷（id 或 slug）

产物：docs/crypto/<slug>.pdf，与同级 <slug>.html 内容一致（同一份 HTML，print CSS）。
"""
import os
import sys
import json
import shutil
import tempfile
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
CHROME_CANDIDATES = [
    '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
    '/Applications/Chromium.app/Contents/MacOS/Chromium',
    '/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge',
    shutil.which('google-chrome') or '',
    shutil.which('chromium') or '',
    shutil.which('chrome') or '',
]


def find_chrome():
    for c in CHROME_CANDIDATES:
        if c and os.path.exists(c):
            return c
    return None


def export(chrome, slug):
    src = os.path.join(ROOT, f'{slug}.html')
    dst = os.path.join(ROOT, f'{slug}.pdf')
    if not os.path.exists(src):
        print(f'FAIL {slug}: missing {slug}.html')
        return False
    prof = tempfile.mkdtemp(prefix='crypto-pdf-')
    cmd = [
        chrome, '--headless=new', '--disable-gpu', '--no-sandbox',
        f'--user-data-dir={prof}', '--no-pdf-header-footer',
        '--run-all-compositor-stages-before-draw', '--virtual-time-budget=4000',
        f'--print-to-pdf={dst}', 'file://' + src,
    ]
    r = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=180)
    shutil.rmtree(prof, ignore_errors=True)
    if r.returncode != 0 or not os.path.exists(dst) or os.path.getsize(dst) < 50_000:
        print(f'FAIL {slug}: rc={r.returncode} stderr={r.stderr.decode("utf-8", "ignore")[-300:]}')
        return False
    print(f'pdf  {slug}.pdf  {os.path.getsize(dst):>8} B')
    return True


def main():
    chrome = find_chrome()
    if not chrome:
        print('未找到 Chrome / Chromium / Edge，可执行文件路径需手动加入 CHROME_CANDIDATES')
        return 1
    series = json.load(open(os.path.join(ROOT, 'series.json'), encoding='utf-8'))
    args = [a for a in sys.argv[1:] if not a.startswith('-')]
    if args:
        want = set(args)
        targets = [v for v in series if v['id'] in want or v['slug'] in want]
    else:
        targets = series
    ok = 0
    for v in targets:
        if export(chrome, v['slug']):
            ok += 1
    print(f'\n导出完成：{ok}/{len(targets)} 份')
    return 0 if ok == len(targets) else 1


if __name__ == '__main__':
    sys.exit(main())
