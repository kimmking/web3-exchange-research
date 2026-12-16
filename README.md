# 交易所研究库 · v3.2

24 家中心化交易所的独立研究报告，加一份 24 家横评、一份合规专题。统一口径、统一模板，每份报告包含历史、规模、产品、技术、收入、营销、合规、竞争定位与数据冲突附录。

数据截止 **2026-12-01**，修订日期 **2026-12-16**。

在线地址：**https://kimmking.cn/exchange-research/**

## 阅读入口

- `index.html` — 研究库首页：24 家分梯队索引、横评与合规专题入口
- `compare/compare-research.html` — 24 家横评：八种活法、规模排名、合规—体量错位
- `compliance/compliance-research.html` — 合规专题：8 张 MiCA 门票、六层牌照阶梯

每份报告提供三种格式：HTML（在线阅读）、PDF（打印/分享）、Markdown（引用/二次编辑）。

## 目录结构

```
index.html                 研究库首页
compare/                   24 家横评
compliance/                合规专题
binance/ bingx/ ...        24 家单所报告（每家一个目录，含 .html / .pdf / .md）
tools/md_export.py         HTML → Markdown 导出脚本
```

24 家标的：Binance、CoinW、OKX、Bybit、MEXC、Gate、XT、Bitget、KuCoin、Deribit、Kraken、Bitunix、HTX、Coinbase、Crypto.com、BingX、Hotcoin、LBank、Upbit、Bithumb、Bitvavo、Bitfinex、Bitstamp、Gemini。

## 数据口径

- **交易量**：统一采用 DefiLlama / CoinGecko 标准化口径，时点为 2026-12-01。官方口径与第三方差异较大的（如 CoinW、Bitget），在正文与附录中分列。
- **用户数**：优先取官方最新披露并标注时点；无法核实的标注"未披露"或"官方口径，无法核实"。
- **储备**：只统计可第三方验证或官方 PoR 明确披露的数字。Coinbase 的托管资产（含 ETF）不计入横评合计。
- **冲突处理**：每份报告最后一章是"附录：数据冲突清单"，列出冲突值、处理方式与采信理由。横评与专题的合计数字以同一份底表为准。
- **不构成投资建议**：所有收入、估值、份额类数字均为公开资料推算，误差范围见各报告附录。

## 维护

重新生成 Markdown（需要 `beautifulsoup4`）：

```bash
python3 tools/md_export.py            # 全部报告
python3 tools/md_export.py okx/okx-research.html
```

重新生成 PDF（macOS + Chrome）：

```bash
for f in */*-research.html; do
  "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" \
    --headless=new --disable-gpu --no-sandbox --no-pdf-header-footer \
    --print-to-pdf="${f%.html}.pdf" "file://$PWD/$f"
done
```

改动 HTML 后请同步重生成对应 PDF，并核对页数与首页标题。

## 修订记录

### v3.2（2026-12-16）

- 调整梯队：CoinW 移入第二梯队（XT 前）、Bitget 移入第一梯队（Bybit 后）、Deribit 移入第三梯队、Coinbase 与 Crypto.com 移至第一梯队末尾、HTX 移入第二梯队、Hotcoin 移入第四梯队；四个梯队各 6 家。
- 同步首页梯队备注与横评梯队块（第一梯队六家占全样本交易量 62%）、CoinW 竞争定位小节（9.1 → 10.1 同类对比）以及 BingX / Hotcoin 中"同梯队"表述。
- 重生成 BingX、Hotcoin、CoinW 三份 PDF 与对应 Markdown（含横评）。

### v3.1（2026-12-16）

- 修复首页 26 个 Markdown 断链（补充 26 份 `.md`）与 `crypto.com/` → `cryptocom/` 目录错误。
- 统一跨报告数字：Gate 用户数 5,800 万、储备合计 2,415 亿美元、用户合计 12.8 亿、前四家占比 68%、前八家 87%。
- 修正 Hotcoin 标题（8,100 万 → 810 万）、Kraken "Binance 的 1/8" 口径、Binance 的 Gate 储备/日量比值（0.75 → 0.66）、"九家"旧样本残留。
- 统一梯队划分：Upbit 移至第三梯队，第四梯队改为五家；T2/T3 区间与横评一致。
- 修复 26 份报告的 `<section>` 未闭合问题；页脚增加"返回研究库首页"与"下载本报告 PDF"。
- CoinW 补齐顶部统计卡、移除重复目录、架构图改为表格、清理反引号泄漏与 `<hr>` 分隔线。
- 新增 README、`.gitignore` 与 `tools/md_export.py`；全部 PDF 重新生成。
