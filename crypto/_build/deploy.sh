#!/usr/bin/env bash
# 发布应用密码学工程笔记到 kimmking.cn/crypto
# 用法：bash crypto/_build/deploy.sh
# 可覆盖：CRYPTO_SSH_HOST（默认 kkex）、CRYPTO_WEB_ROOT（默认 /root/public）
# 幂等：重复执行不会重复插入首页卡片、研究区、数据平台卡片/样式或 nginx location，只会重新上传页面/PDF。
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
HOST="${CRYPTO_SSH_HOST:-kkex}"
BASE="${CRYPTO_WEB_ROOT:-/root/public}"

echo "[1/7] 上传 HTML / PDF 到 $HOST:$BASE/crypto/"
ssh "$HOST" "mkdir -p $BASE/crypto"
# shellcheck disable=SC2086
scp -q -C "$ROOT"/*.html "$ROOT"/*.pdf "$HOST:$BASE/crypto/"
ssh "$HOST" "chmod 644 $BASE/crypto/*.html $BASE/crypto/*.pdf && printf '  %s files, %s\n' \"\$(ls $BASE/crypto | wc -l)\" \"\$(du -sh $BASE/crypto | cut -f1)\""

echo "[2/7] 首页卡片（幂等）"
scp -q "$ROOT/_build/homepage-card.html" "$HOST:/tmp/crypto-homepage-card.html"
ssh "$HOST" python3 - "$BASE/home/index.html" /tmp/crypto-homepage-card.html <<'PY'
import datetime
import shutil
import sys

page, card_path = sys.argv[1:]
s = open(page, encoding='utf-8').read()
if 'class="card c-crypto"' in s:
    print('  卡片已存在，跳过')
    sys.exit(0)
card = open(card_path, encoding='utf-8').read()
anchor = '      <a class="card c-ai" href="/ai/">'
assert s.count(anchor) == 1, '首页卡片锚点不唯一'
css = '  .c-bible .ic svg{color:var(--pink)}'
assert s.count(css) == 1, '首页样式锚点不唯一'
old_desc = '区块链原理、kkbooks'
assert s.count(old_desc) == 1, '首页描述锚点不唯一'
shutil.copy2(page, page + '.bak.crypto.' + datetime.datetime.now().strftime('%Y%m%d-%H%M%S'))
s = s.replace(anchor, card + anchor)
s = s.replace(css, css + '\n  .c-crypto .ic svg{color:var(--gold)}')
s = s.replace(old_desc, '区块链原理、应用密码学工程笔记、kkbooks')
open(page, 'w', encoding='utf-8').write(s)
print('  已插入卡片，原文件已备份')
PY
ssh "$HOST" "chmod 644 $BASE/home/index.html"

echo "[3/7] 首页 04 研究分析区（幂等，防止旧版覆盖后丢失）"
scp -q "$ROOT/_build/homepage-research.html" "$HOST:/tmp/crypto-homepage-research.html"
ssh "$HOST" python3 - "$BASE/home/index.html" /tmp/crypto-homepage-research.html <<'PY'
import datetime
import shutil
import sys

page, section_path = sys.argv[1:]
s = open(page, encoding='utf-8').read()
if '<section id="research">' in s:
    print('  研究区已存在，跳过')
    sys.exit(0)
section = open(section_path, encoding='utf-8').read()
anchor = '  <footer>'
assert s.count(anchor) == 1, '首页 footer 锚点不唯一'
desc_old = '出版著作，以及 GitHub'
assert s.count(desc_old) == 1, '首页描述锚点不唯一'
shutil.copy2(page, page + '.bak.research.' + datetime.datetime.now().strftime('%Y%m%d-%H%M%S'))
s = s.replace(anchor, section + anchor)
s = s.replace(desc_old, '出版著作、BTC/GOLD 价格走势分析与 Web3 交易所研究库，以及 GitHub')
open(page, 'w', encoding='utf-8').write(s)
print('  已恢复 04 研究分析区（两张卡片），原文件已备份')
PY
ssh "$HOST" "chmod 644 $BASE/home/index.html"

echo "[4/7] 首页数据平台两张卡与丢失样式（幂等）"
scp -q "$ROOT/_build/homepage-data-cards.html" "$HOST:/tmp/crypto-homepage-data-cards.html"
scp -q "$ROOT/_build/homepage-missing-css.css" "$HOST:/tmp/crypto-homepage-missing-css.css"
ssh "$HOST" python3 - "$BASE/home/index.html" /tmp/crypto-homepage-data-cards.html /tmp/crypto-homepage-missing-css.css <<'PY'
import datetime
import shutil
import sys

page, cards_path, css_path = sys.argv[1:]
s = open(page, encoding='utf-8').read()
changed = False
if '数据平台建设实战' not in s:
    cards = open(cards_path, encoding='utf-8').read()
    anchor = '      <a class="card c-kk" href="/kkbooks/">'
    assert s.count(anchor) == 1, '首页数据卡插入锚点不唯一'
    s = s.replace(anchor, cards + anchor)
    changed = True
missing = [key for key in ('.c-data .ic svg', '.c-research .ic svg', '.vlinks{') if key not in s]
if missing:
    css = open(css_path, encoding='utf-8').read().rstrip('\n')
    anchor = '  .c-crypto .ic svg{color:var(--gold)}'
    assert s.count(anchor) == 1, '首页样式插入锚点不唯一'
    s = s.replace(anchor, anchor + '\n' + css)
    changed = True
if changed:
    shutil.copy2(page, page + '.bak.datacards.' + datetime.datetime.now().strftime('%Y%m%d-%H%M%S'))
    open(page, 'w', encoding='utf-8').write(s)
    print('  已恢复数据平台两张卡与样式，原文件已备份')
else:
    print('  数据卡与样式已存在，跳过')
PY
ssh "$HOST" "chmod 644 $BASE/home/index.html"

echo "[5/7] nginx /crypto 路由（幂等）"
scp -q "$ROOT/_build/nginx-crypto.conf" "$HOST:/tmp/crypto-nginx.conf"
ssh "$HOST" python3 - /etc/nginx/nginx.conf /tmp/crypto-nginx.conf <<'PY'
import datetime
import shutil
import sys

conf, snippet_path = sys.argv[1:]
s = open(conf, encoding='utf-8').read()
if 'location /crypto/' in s:
    print('  路由已存在，跳过')
    sys.exit(0)
snippet = open(snippet_path, encoding='utf-8').read()
anchor = '    location /ips {'
assert s.count(anchor) == 1, 'nginx 锚点不唯一'
shutil.copy2(conf, conf + '.bak.' + datetime.datetime.now().strftime('%Y%m%d-%H%M%S'))
open(conf, 'w', encoding='utf-8').write(s.replace(anchor, snippet + anchor))
print('  已写入路由，原配置已备份')
PY
ssh "$HOST" 'nginx -t >/dev/null && nginx -s reload && echo "  nginx 已重载"'

echo "[6/7] 线上校验"
ssh "$HOST" 'for u in /crypto/ /crypto/index.html /crypto/01-rsa.html /crypto/crypto-book.pdf /; do printf "  %-34s " "$u"; curl -sk -o /dev/null -w "%{http_code} %{content_type}\n" "https://kimmking.cn$u" --resolve kimmking.cn:443:127.0.0.1; done; page=$(curl -sk https://kimmking.cn/ --resolve kimmking.cn:443:127.0.0.1); printf "  %-34s " "首页 /crypto/ 卡片"; printf "%s" "$page" | grep -c "card c-crypto"; printf "  %-34s " "首页 04 研究卡片"; printf "%s" "$page" | grep -c "card c-research"; printf "  %-34s " "首页 数据平台卡片"; printf "%s" "$page" | grep -c "数据平台建设实战"; printf "  %-34s " "首页 恢复样式项"; printf "%s" "$page" | grep -o -F -e ".c-data .ic svg" -e ".c-research .ic svg" -e ".vlinks{" | wc -l'
echo "[7/7] 首页研究库卡片文案同步（幂等）"
scp -q "$ROOT/_build/homepage-research.html" "$HOST:/tmp/crypto-homepage-research.html"
ssh "$HOST" python3 - "$BASE/home/index.html" /tmp/crypto-homepage-research.html <<'PY'
import datetime
import re
import shutil
import sys

page, snippet_path = sys.argv[1:]
s = open(page, encoding='utf-8').read()
sn = open(snippet_path, encoding='utf-8').read()
pat = r'      <a class="card c-research" href="/exchange-research/">.*?      </a>'
m = re.search(pat, sn, re.S)
assert m, 'snippet 缺少研究库卡片'
card = m.group(0)
cur = re.search(pat, s, re.S)
assert cur, '首页缺少研究库卡片'
if cur.group(0) == card:
    print('  卡片已是最新，跳过')
    sys.exit(0)
shutil.copy2(page, page + '.bak.exchangecard.' + datetime.datetime.now().strftime('%Y%m%d-%H%M%S'))
s = s[:cur.start()] + card + s[cur.end():]
open(page, 'w', encoding='utf-8').write(s)
print('  已更新研究库卡片文案，原文件已备份')
PY
ssh "$HOST" "chmod 644 $BASE/home/index.html"

echo "完成：https://kimmking.cn/crypto/"
