# Binance 交易所研究报告

> 全球最大交易所，2026 年同时遭遇史上最大盗窃（63 亿美元）与欧盟市场退场（MiCA 未获）。规模没有动摇，但“无牌全球化”这条路走到了尽头。

:::stats
成立时间 | 2017-07 | 创始人赵长鹏（CZ），无总部
注册用户 | 3.35 亿 | 2026-11，官方口径
日交易量 | 838.6 亿美元 | 2026-12-01，DefiLlama
储备 | 1,093 亿美元 | DefiLlama；官方客户资产 1,294 亿
MiCA | 未获 | 希腊撤案，欧盟账户 2026-12-31 关闭
BNB | 561.56 美元 | 流通 1.315 亿枚，市值 739 亿美元
估值 | 670 亿–1,000 亿美元 | 胡润 2026 榜 / 一级市场
市场份额 | 约 39% | 前十大 CEX 现货口径
:::

## 一页结论

**Binance 仍然是这个行业唯一的“系统重要性”平台，但它第一次同时暴露了两条结构性裂缝。**

第一条是安全。2026 年 10 月 29 日，攻击者通过一名 DevOps 工程师的笔记本进入服务容器，在约 20 分钟内从 10 条链上转出约 63.6 亿美元资产，超过 2025 年 Bybit 被盗的 15 亿美元，成为有记录以来最大加密盗窃。Binance 在 3 天内补足 90%、14 天内 100% 赔付，动用 SAFU、期货保险基金与公司金库合计 63.4 亿美元，提现于 11 月 1 日分批恢复。**赔付能力没有问题，但“最安全的交易所”这句话今年不能再说了。**

第二条是合规。6 月 24 日撤回希腊 MiCA 申请，7 月 2 日法国注册自动失效，7 月 1 日起部分欧盟服务停止，11 月 29 日起对余额收取 0.025%/月（最低 10 USDC）的“不活跃费”，12 月 31 日关闭受影响账户。**在欧盟这个全球第二大加密市场，币安已经不是合法选项。**

与此同时，它的基本盘依然稳固：3.35 亿用户、838 亿美元日交易量、1,093 亿美元储备、BNB 生态、Alpha 上币机器、bStocks 代币化股票（四个月 12 亿美元，占全市场代币化股票交易量 83%）。**它的问题不是“会不会死”，而是“在一个分区的世界里，还能不能保持第一”。**

:::cards
规模仍是压倒性的 | 日交易量 839 亿美元，是 OKX 的 3.9 倍、Bybit 的 4.5 倍；储备 1,093 亿美元，超过第 2–4 名之和。
赔付能力已验证两次 | 2019 年 7,000 BTC、2026 年 63.6 亿美元，两次均由 SAFU 与自有资金全额覆盖，用户零损失。
欧盟已出局 | 无 MiCA、法国注册失效、12-31 关户；这是它全球版图上最大的单块缺失，且短期无法补回。
美国仍是禁区 | 2023 年和解禁止 Binance.com 服务美国用户；CZ 虽被特赦，但公司认罪与监察期仍在，DOJ 2026-10 还在审查合规。
:::

## 基础档案

| 项目 | 内容 | 备注 |
|---|---|---|
| 品牌名 | Binance（币安） | 无中文官方名 |
| 成立时间 | 2017 年 7 月 | 上海起步，ICO 融资 1,500 万美元 |
| 创始人 | 赵长鹏（CZ） | 2023-11 卸任，2025-10-23 获美国总统特赦 |
| 联席 CEO | Richard Teng、何一（Yi He） | 2023 年后双 CEO 结构 |
| 董事会主席 | Gabriel Abed | 2023 年后设立 |
| 总部 | 无单一总部，分布式办公 | 核心实体在阿布扎比 ADGM、迪拜 |
| 员工规模 | 约 14,500 人 | Dealroom 映射 14,539；合规岗 1,500+ |
| 用户规模 | 3.35 亿 | 2026-11 |
| 覆盖国家 | 180+ | 官方 |
| 交易对 | 2,209 个（现货 1,379、USDT 永续 810、币本位 20） | DefiLlama |
| 储备 | 1,093 亿美元（DefiLlama）/ 1,294 亿（客户资产）/ 1,660 亿（PoR 总资产） | 口径差异见附录 |
| 平台币 | BNB，流通 1.315 亿枚 | 第 37 次销毁后，目标 1 亿枚 |
| 牌照 | ADGM（3 个实体）、迪拜 VARA、巴林 CBB、哈萨克 AFSA 等 20 个辖区 | 无 MiCA、无美国 |
| 估值 | 670 亿美元（胡润 2026）/ 500 亿–1,000 亿（Dealroom） | 2025-03 MGX 投资 20 亿美元 |
| 年收入 | 168 亿美元（2024）/ 160–170 亿（2025 估算） | 第三方（福布斯等） |

**结构上的关键设计：** 2025 年之后，Binance.com 由**阿布扎比 ADGM 的三个持牌实体**分工承载——Nest Exchange（交易所运营）、Nest Clearing and Custody（清算与托管）、Nest Trading（经纪、OTC 与本金业务）。这是它从“无总部离岸平台”转向“受监管基础设施”的核心动作，也是它敢在 2026 年被盗 63 亿美元后仍能维持信用的制度基础。

## 历史沿革

<figure>
<svg viewBox="0 0 1000 220" role="img" aria-label="Binance 发展时间线">
  <line x1="60" y1="150" x2="950" y2="150" stroke="#e3dfd9" stroke-width="2"/>
  <g font-family="-apple-system,PingFang SC,sans-serif">
    <g>
      <circle cx="100" cy="150" r="7" fill="#5b3fa8"/>
      <text x="100" y="120" text-anchor="middle" font-size="14" font-weight="700" fill="#1c1b1a">2017.07</text>
      <text x="100" y="182" text-anchor="middle" font-size="11.5" fill="#4a4744">Binance 成立</text>
      <text x="100" y="200" text-anchor="middle" font-size="11" fill="#7a7570">上海，ICO 起家</text>
    </g>
    <g>
      <circle cx="255" cy="150" r="7" fill="#5b3fa8"/>
      <text x="255" y="120" text-anchor="middle" font-size="14" font-weight="700" fill="#1c1b1a">2019.05</text>
      <text x="255" y="182" text-anchor="middle" font-size="11.5" fill="#4a4744">被盗 7,000 BTC</text>
      <text x="255" y="200" text-anchor="middle" font-size="11" fill="#7a7570">SAFU 全额赔付</text>
    </g>
    <g>
      <circle cx="410" cy="150" r="9" fill="#a8431f"/>
      <text x="410" y="120" text-anchor="middle" font-size="14" font-weight="700" fill="#a8431f">2023.11</text>
      <text x="410" y="182" text-anchor="middle" font-size="11.5" fill="#a8431f">DOJ 43 亿美元和解</text>
      <text x="410" y="200" text-anchor="middle" font-size="11" fill="#a8431f">CZ 认罪、卸任</text>
    </g>
    <g>
      <circle cx="565" cy="150" r="7" fill="#1f6b4f"/>
      <text x="565" y="120" text-anchor="middle" font-size="14" font-weight="700" fill="#1c1b1a">2025</text>
      <text x="565" y="182" text-anchor="middle" font-size="11.5" fill="#4a4744">MGX 20 亿 / CZ 特赦</text>
      <text x="565" y="200" text-anchor="middle" font-size="11" fill="#7a7570">ADGM 三实体</text>
    </g>
    <g>
      <circle cx="720" cy="150" r="9" fill="#a8431f"/>
      <text x="720" y="120" text-anchor="middle" font-size="14" font-weight="700" fill="#a8431f">2026.06</text>
      <text x="720" y="182" text-anchor="middle" font-size="11.5" fill="#a8431f">撤回 MiCA 申请</text>
      <text x="720" y="200" text-anchor="middle" font-size="11" fill="#a8431f">欧盟退场</text>
    </g>
    <g>
      <circle cx="905" cy="150" r="9" fill="#a8431f"/>
      <text x="905" y="120" text-anchor="middle" font-size="14" font-weight="700" fill="#a8431f">2026.10</text>
      <text x="905" y="182" text-anchor="middle" font-size="11.5" fill="#a8431f">被盗 63 亿美元</text>
      <text x="905" y="200" text-anchor="middle" font-size="11" fill="#a8431f">14 天全额赔付</text>
    </g>
    <text x="60" y="36" font-size="12" fill="#7a7570">九年四阶段：ICO 起家 → 全球扩张 → 监管清算 → 分区持牌</text>
  </g>
</svg>
<figcaption>图 1　Binance 发展时间线（2017–2026）</figcaption>
</figure>

**2017–2019：ICO 起家。** 2017 年 7 月上线，靠币币交易与低费率在 9 个月内做到全球第一。2019 年 5 月热钱包被盗 7,000 BTC（约 4,000 万美元），用 SAFU 全额赔付，这次处置成为后来所有交易所的模板。

**2020–2022：生态扩张。** BNB Chain（原 BSC）上线，DeFi、NFT、Launchpad、Binance Pay 全面铺开；2021 年清退中国大陆用户；2022 年 FTX 崩盘后，币安成为最大受益者，但也被各国监管盯上。

**2023：监管清算。** 11 月 21 日，Binance 与美国 DOJ、FinCEN、OFAC、CFTC 达成约 43 亿美元和解，承认违反反洗钱、无牌汇款与制裁规定；CZ 认罪、卸任、被判 4 个月监禁；接受 DOJ 三年与 FinCEN 五年两道监察。这是加密行业史上最大的执法行动。

**2024–2025：重建。** Richard Teng 接任 CEO，何一出任联席 CEO；2024 年用户破 2 亿；2025 年 3 月 MGX 投资 20 亿美元（币安首笔外部机构融资）；5 月 SEC 撤销民事诉讼；10 月 CZ 获总统特赦（个人特赦，不影响公司认罪）；同年完成 ADGM 三实体架构。

**2026：两条裂缝。** 6 月 24 日撤回希腊 MiCA 申请，7 月 1 日起欧盟部分服务停止；10 月 29 日发生 63.6 亿美元被盗；11 月 12 日完成 100% 赔付并发布覆盖 198 种资产的新 PoR；11 月用户达 3.35 亿。

## 规模与市场地位

| 指标 | 数值 | 时点/口径 | 来源 |
|---|---|---|---|
| 注册用户 | 3.35 亿 | 2026-11 | 官方 |
| 日总交易量 | 838.6 亿美元 | 2026-12-01 | DefiLlama |
| 日合约量 | 738.3 亿（USDT）+ 13.8 亿（币本位） | 同上 | DefiLlama |
| 日现货量 | 86.6 亿美元 | 同上 | DefiLlama |
| 未平仓合约 | 253.7 亿（USDT）+ 14.6 亿（币本位） | 同上 | DefiLlama |
| 储备 | 1,093 亿美元 | 同上 | DefiLlama |
| 客户资产 | 1,294 亿美元 | 2026-11 | 官方首页 |
| PoR 总资产 | 约 1,660 亿美元 | 2026-10 快照 | 官方 PoR |
| 市场份额 | 约 39% | 2025–2026 | CoinGecko / 第三方 |
| 交易对 | 2,209 个 | 2026-12-01 | DefiLlama |
| CEX 综合评分 | 84.0/100，全球第 1 | 2026-12-01 | DefiLlama |
| 2025 年总成交 | 34 万亿美元（现货 7.1 万亿） | 2025 全年 | 官方年度报告 |
| Alpha 2.0 | 1 万亿美元成交、1,700 万用户 | 2025 全年 | 官方 |

<figure>
<svg viewBox="0 0 1000 300" role="img" aria-label="Binance 的 ADGM 三实体与全球牌照结构">
  <g font-family="-apple-system,PingFang SC,sans-serif">
    <text x="50" y="28" font-size="13" font-weight="600" fill="#1c1b1a">Binance.com 的三实体结构：交易所、清算托管、经纪业务分开持牌</text>

    <rect x="50" y="52" width="286" height="132" rx="8" fill="#f0ecf8" stroke="#c9bfe0"/>
    <text x="68" y="78" font-size="12.5" font-weight="700" fill="#5b3fa8">Nest Exchange Limited</text>
    <g font-size="11" fill="#4a4744">
      <text x="68" y="104">牌照：ADGM FSRA</text>
      <text x="68" y="126">职能：交易所运营、撮合</text>
      <text x="68" y="148">覆盖：现货、合约、期权</text>
      <text x="68" y="170">用户：全球（除受限地区）</text>
    </g>

    <rect x="356" y="52" width="286" height="132" rx="8" fill="#eef4f1" stroke="#cfe0d8"/>
    <text x="374" y="78" font-size="12.5" font-weight="700" fill="#1f6b4f">Nest Clearing and Custody</text>
    <g font-size="11" fill="#4a4744">
      <text x="374" y="104">牌照：ADGM FSRA</text>
      <text x="374" y="126">职能：清算、结算、资产托管</text>
      <text x="374" y="148">持有：SAFU 约 10 亿美元</text>
      <text x="374" y="170">用户资产 1:1 隔离</text>
    </g>

    <rect x="662" y="52" width="288" height="132" rx="8" fill="#faf8f5" stroke="#e3dfd9"/>
    <text x="680" y="78" font-size="12.5" font-weight="700" fill="#5b3fa8">Nest Trading Limited</text>
    <g font-size="11" fill="#4a4744">
      <text x="680" y="104">牌照：ADGM FSRA</text>
      <text x="680" y="126">职能：经纪、OTC、本金业务</text>
      <text x="680" y="148">产品：股票期权、结构化</text>
      <text x="680" y="170">服务：机构与高净值</text>
    </g>

    <text x="50" y="216" font-size="11.5" font-weight="600" fill="#1c1b1a">其他主要辖区</text>
    <g font-size="11" fill="#4a4744">
      <rect x="50" y="228" width="120" height="26" rx="13" fill="#fff" stroke="#e3dfd9"/><text x="110" y="245" text-anchor="middle">迪拜 VARA</text>
      <rect x="182" y="228" width="120" height="26" rx="13" fill="#fff" stroke="#e3dfd9"/><text x="242" y="245" text-anchor="middle">巴林 CBB</text>
      <rect x="314" y="228" width="130" height="26" rx="13" fill="#fff" stroke="#e3dfd9"/><text x="379" y="245" text-anchor="middle">哈萨克 AFSA</text>
      <rect x="456" y="228" width="120" height="26" rx="13" fill="#fff" stroke="#e3dfd9"/><text x="516" y="245" text-anchor="middle">日本 FSA</text>
      <rect x="588" y="228" width="140" height="26" rx="13" fill="#fff" stroke="#e3dfd9"/><text x="658" y="245" text-anchor="middle">印尼 / 泰国</text>
      <rect x="740" y="228" width="120" height="26" rx="13" fill="#fbeee8" stroke="#f0d9cd"/><text x="800" y="245" text-anchor="middle" fill="#a8431f">欧盟 · 无</text>
      <rect x="870" y="228" width="80" height="26" rx="13" fill="#fbeee8" stroke="#f0d9cd"/><text x="910" y="245" text-anchor="middle" fill="#a8431f">美国 · 无</text>
    </g>
    <text x="50" y="284" font-size="10.5" fill="#7a7570">注：Binance.US 为独立公司，与 Binance.com 无股权从属；2023 年和解后 Binance.com 不得服务美国用户。</text>
  </g>
</svg>
<figcaption>图 2　Binance 的 ADGM 三实体架构与全球牌照分布</figcaption>
</figure>

**三个判断：**

1. **规模优势仍在扩大，但速度放慢了。** 日交易量 839 亿美元，是 OKX 的 3.9 倍、Bybit 的 4.5 倍；但 2026 年它的增量主要来自 Alpha、bStocks 与新市场，核心合约份额被 OKX、Bybit 分走了一部分。
2. **储备厚度足以覆盖任何单次事故。** 1,093 亿美元储备对 839 亿美元日交易量，比值 1.30，是九家里最高（OKX 1.23、Bybit 0.72、Gate 0.75）。63.6 亿美元被盗只占储备的 5.8%，这是它能 14 天赔付完的算术基础。
3. **欧盟退场是结构性损失，不是短期挫折。** 欧洲占全球加密交易量约 15%–20%，币安在这里没有牌照、没有本地实体、12 月 31 日后连账户都要关。这块缺口只能靠中东、亚洲、拉美补，短期补不回来。

## 产品体系

| 板块 | 产品 | 特点 |
|---|---|---|
| 现货 | 1,379 个交易对 | 0.1%/0.1%，BNB 抵扣后 0.075% |
| 合约 | 810 个 USDT 永续 + 20 个币本位 | 0.02%/0.05%，最高 125x；深度全球第一 |
| 期权 | BTC/ETH 期权 | 做市商体系最成熟 |
| 理财 | Earn、质押、双币、结构化、借贷 | 产品线最全 |
| 上币 | Launchpool、HODLer Airdrops、Megadrop、Alpha | Alpha 2.0 在 2025 年做了 1 万亿美元成交、1,700 万用户 |
| 股票 | bStocks（2026-06-11） | 近 100 只代币化美股/ETF，资产超 12 亿美元，占全市场代币化股票成交 83% |
| 股票期权 | 1,000+ 美股/ETF 期权（2026-09-01） | 通过 ADGM 持牌经纪商 Nest Trading 提供，非美国用户 |
| 支付 | Binance Pay、Binance Card | 加密支付与消费场景 |
| 钱包 | Binance Wallet（Web3） | 自托管 + DEX 聚合 |
| 内容 | Binance Square | 社区与内容，日活较高 |
| 机构 | Binance Custody、OTC、做市、清算 | ADGM 三实体承载 |
| 矿池 / 云 | Binance Pool、Binance Cloud | 已收缩，非核心 |

**产品战略：把“上币”做成流量引擎，把“股票”做成第二曲线。** 币安的现货只有 1,379 个交易对，少于 MEXC（3,000+）和 Gate（4,500+），但它用 Alpha + HODLer Airdrops 把“打新”做成了独立产品——用户不是为了交易来，是为了空投来，然后留下来交易。2026 年 bStocks 是同一逻辑的延伸：用代币化美股把加密用户的钱留在币安，而不是流向券商。

## 技术与安全

| 维度 | 现状 | 评价 |
|---|---|---|
| 吞吐 | 宣称 140 万 TPS（2018 年口径） | 行业最高一档，但多年未更新基准 |
| 撮合延迟 | 未公开具体值 | 与 OKX、Bybit 同档 |
| 深度 | BTC/ETH 合约 ±2% 深度 35 亿美元 | 全球第一，是 OKX 的 4 倍 |
| 托管 | ADGM 三实体、冷热分离、MPC | 结构最完整 |
| PoR | 月度，Merkle Tree + zk-SNARK | 2026-11 覆盖 198 种资产 |
| 保险 | SAFU + 期货保险基金 | SAFU 拟补回约 10 亿美元 |
| 历史事件 | 2019 年 7,000 BTC；2026-10-29 被盗 63.6 亿美元 | 两次均全额赔付 |
| 合规认证 | ISO 27001 / 27701 / 42001、PCI DSS、SOC 1/2 | 29 项认证（2025） |

### 10·29 事件：最贵的一次“内部访问控制失效”

<figure>
<svg viewBox="0 0 1000 210" role="img" aria-label="Binance 2026 年 10 月 29 日安全事件处置时间线">
  <line x1="70" y1="96" x2="940" y2="96" stroke="#e3dfd9" stroke-width="2"/>
  <g font-family="-apple-system,PingFang SC,sans-serif">
    <g>
      <circle cx="110" cy="96" r="9" fill="#a8431f"/>
      <text x="110" y="66" text-anchor="middle" font-size="12.5" font-weight="700" fill="#a8431f">T+0 · 10-29</text>
      <text x="110" y="128" text-anchor="middle" font-size="11" fill="#4a4744">20 分钟转出 63.6 亿</text>
      <text x="110" y="146" text-anchor="middle" font-size="11" fill="#7a7570">10 条链</text>
    </g>
    <g>
      <circle cx="310" cy="96" r="7" fill="#a8431f"/>
      <text x="310" y="66" text-anchor="middle" font-size="12.5" font-weight="700" fill="#1c1b1a">T+1</text>
      <text x="310" y="128" text-anchor="middle" font-size="11" fill="#4a4744">链上冻结 30 亿美元</text>
      <text x="310" y="146" text-anchor="middle" font-size="11" fill="#7a7570">暂停提现</text>
    </g>
    <g>
      <circle cx="510" cy="96" r="7" fill="#5b3fa8"/>
      <text x="510" y="66" text-anchor="middle" font-size="12.5" font-weight="700" fill="#1c1b1a">T+2</text>
      <text x="510" y="128" text-anchor="middle" font-size="11" fill="#4a4744">补足 90% 缺口</text>
      <text x="510" y="146" text-anchor="middle" font-size="11" fill="#7a7570">十大币种 100% 覆盖</text>
    </g>
    <g>
      <circle cx="710" cy="96" r="7" fill="#1f6b4f"/>
      <text x="710" y="66" text-anchor="middle" font-size="12.5" font-weight="700" fill="#1c1b1a">T+3 · 11-01</text>
      <text x="710" y="128" text-anchor="middle" font-size="11" fill="#4a4744">提现分批恢复</text>
      <text x="710" y="146" text-anchor="middle" font-size="11" fill="#7a7570">充值全程正常</text>
    </g>
    <g>
      <circle cx="905" cy="96" r="9" fill="#1f6b4f"/>
      <text x="905" y="66" text-anchor="middle" font-size="12.5" font-weight="700" fill="#1f6b4f">T+14 · 11-12</text>
      <text x="905" y="128" text-anchor="middle" font-size="11" fill="#4a4744">100% 赔付完成</text>
      <text x="905" y="146" text-anchor="middle" font-size="11" fill="#7a7570">新 PoR 覆盖 198 币</text>
    </g>
    <text x="70" y="34" font-size="12" fill="#7a7570">动用 SAFU + 期货保险基金 + 公司金库合计 63.4 亿美元，用户零损失</text>
  </g>
</svg>
<figcaption>图 3　10·29 事件处置时间线：14 天完成全额赔付</figcaption>
</figure>

- **攻击路径：** 初步判断为一名 DevOps 工程师的笔记本被入侵，攻击者借此访问服务容器并提交未授权提现交易；后续调查发现还有其他可能入口，完整路径未公开。TRM Labs 与 Chainalysis 均指向朝鲜 TraderTraitor（Lazarus 子群），FBI 介入协调。
- **规模：** 约 63.6 亿美元，10 条链，20 分钟内完成，超过 2025 年 Bybit 被盗的 15 亿美元，为史上最大。
- **处置：** 暂停提现、撤销地址授权、联合链上情报伙伴冻结约 30 亿美元；3 天内补足 90%，11 月 12 日完成 100%，动用 SAFU、期货保险基金与公司金库共 63.4 亿美元。
- **市场反应：** BTC 当日最大跌幅 3.7%、跌破 79,000 美元；币安出现数十亿美元净流出，OKX 等竞争对手录得净流入。
- **遗留问题：** SAFU 需补回约 10 亿美元；PoR 的 zk 证明在公告时尚未生成；11 月提现仍处于“分批恢复”状态。**“全额赔付”解决了钱的问题，没有解决访问控制的问题。**

:::callout 两次被盗，两种启示
2019 年的 7,000 BTC 证明的是“有保险基金就能赔”；2026 年的 63.6 亿美元证明的是“有储备就能赔”。但两次都指向同一个事实：**中心化交易所最大的风险不在链上，而在内部权限。** Bybit 栽在 Safe{Wallet} 的供应链，币安栽在一台工程师的笔记本——攻击面永远是人，不是智能合约。
:::

## 商业模式与收入

| 收入项 | 估算方式 | 年收入 |
|---|---|---|
| 合约手续费 | 日 738 亿美元 × 0.03% × 365 | 80.8 亿美元 |
| 现货手续费 | 日 87 亿美元 × 0.08% × 365 | 25.3 亿美元 |
| 期权 | 名义额较小，费率高 | 2 亿–4 亿美元 |
| Earn / 借贷 / 质押 | 利差与产品费 | 8 亿–12 亿美元 |
| Alpha / Launchpool / 上币 | 项目方费用 | 5 亿–8 亿美元 |
| 支付 / 卡 / 钱包 | 交换费与链上收入 | 3 亿–5 亿美元 |
| 股票 / bStocks / 机构 | 经纪与托管费 | 3 亿–6 亿美元 |
| **合计** | | **约 127 亿–141 亿美元** |

:::callout 收入估算的边界
第三方（福布斯等）估算币安 2024 年收入 168 亿美元、2025 年 160–170 亿美元，高于本报告正推值。差异可能来自：做市商与机构业务的净额收入、BNB 生态收入、以及未披露的场外业务。**合理区间：130 亿–170 亿美元，量级为“一百五十亿美元级”。** 63.6 亿美元被盗约相当于 5–6 个月收入，或大半年利润。
:::

**成本端：** 14,500 人团队（约 22 亿美元）、合规（10 亿美元+，1,500 名合规人员）、营销与赞助（8 亿–12 亿美元）、技术与安全（10 亿美元+）。**净利率估计 40%–50%**，是九家里最赚钱的一家。

**单用户价值：** 1,093 亿美元储备 / 3.35 亿用户 = 326 美元/人，九家最高。这个数字说明它的用户不只是“注册数”，而是有资产沉淀的账户。

## 增长引擎与营销

| 手段 | 具体做法 | 评价 |
|---|---|---|
| 上币引擎 | Alpha、HODLer Airdrops、Megadrop、Launchpool | 行业最强“打新”流量入口；Alpha 2025 年 1 万亿美元成交、1,700 万用户 |
| 代币化股票 | bStocks（2026-06） | 四个月 12 亿美元，占全市场代币化股票成交 83%；QQQB 单只占 bStocks DEX 成交量 80% |
| 股票期权 | 1,000+ 美股/ETF 期权（2026-09） | 用 ADGM 经纪商牌照做，绕开美国监管 |
| BNB 生态 | 季度销毁 + BEP-95 + BNB Chain | 第 37 次销毁 164.6 万枚（约 12 亿美元），供应降至 1.315 亿 |
| 内容 | Binance Square、Binance Academy | 自有流量池，降低获客成本 |
| 支付 | Binance Pay、Card | 从交易延伸到消费 |
| 体育 | 无顶级球队冠名，偏赛事与运动员合作 | 相比 OKX、Bybit 的 F1，币安 2026 年体育投入明显收缩 |
| 危机公关 | 63.6 亿美元 14 天赔付 | 把“赔得起”变成品牌资产，但“被黑”本身是减分 |

**营销评价：币安是九家里唯一“不靠赞助也能增长”的一家。** 它的增长引擎是上币（Alpha）与生态（BNB Chain），赞助只是补充。2026 年它把预算从体育转向 bStocks 与股票期权——这是在为“后加密周期”布局，而不是抢当下的交易量。

## 合规与风险

### 监管记录（截至 2026-12）

| 辖区 | 机构 | 时间 | 措施 | 性质 |
|---|---|---|---|---|
| 美国 | DOJ / FinCEN / OFAC / CFTC | 2023-11-21 | 43 亿美元和解，认罪，两道监察 | 处罚 |
| 美国 | 总统特赦 | 2025-10-23 | CZ 个人全额特赦（不含公司） | 缓解 |
| 美国 | DOJ | 2026-10 | 审查和解协议履行情况，聚焦伊朗制裁 | 调查中 |
| 阿联酋 | ADGM FSRA | 2025 | 三个实体全面授权 | **正面** |
| 阿联酋 | 迪拜 VARA | 2024 | Binance FZE 牌照 | **正面** |
| 巴林 | CBB | 2022 | 第 4 类加密资产牌照 | **正面** |
| 哈萨克斯坦 | AFSA | 2024 | 牌照 | 正面 |
| 日本 | FSA | 2022 起 | Binance Japan 注册 | 正面 |
| 印尼 | Bappebti / OJK | 2024 | 通过 Tokocrypto 持牌 | 正面 |
| 泰国 | SEC | 2024 | 与 Gulf 合资 Gulf Binance | 正面 |
| 印度 | FIU | 2024-08 | 补登记并缴罚款 | 罚款 |
| 尼日利亚 | 联邦高等法院 | 2024-10 | 撤销对高管的指控 | 缓解 |
| 欧盟 | ESMA / 各国 | 2026-06/07 | 撤回希腊申请，法国注册失效，12-31 关户 | **退出** |
| 英国 | FCA | 2021 起 | 无牌照，禁止衍生品；2026-09 集体诉讼 2.5 亿英镑 | 限制 |
| 加拿大 | OSC | 2023 | 退出市场 | 退出 |
| 荷兰 | DNB | 2024 | 警告 | 警告 |

### 风险清单

| 风险 | 等级 | 说明 |
|---|---|---|
| 欧盟市场缺失 | 高 | 无 MiCA，12-31 关户，欧洲份额将流向 OKX、Bybit、Gate |
| 63.6 亿美元事件的信任长尾 | 高 | 全额赔付解决了偿付，未解决“内部权限”质疑；机构客户可能重新评估托管 |
| 美国仍不可进入 | 高 | Binance.com 禁服务美国用户，Binance.US 规模有限；DOJ 监察期未结束 |
| 收入依赖合约 | 中高 | 合约占收入 60%+，熊市弹性向下 |
| BNB 价格与生态 | 中 | 价格从 2026 年初高点回落约 40%，销毁速度放缓 |
| 中心化程度 | 中 | CZ 仍是最大股东，公司治理透明度低于上市公司 |
| 监管碎片化 | 中高 | 20 个辖区、多套实体、多套产品清单，运营复杂度极高 |
| 储备真实性 | 低 | 月度 PoR + zk-SNARK，1,093 亿美元储备，透明度行业前列 |

## 竞争定位与启示

| 对手 | Binance 的相对优势 | 相对劣势 |
|---|---|---|
| OKX | 规模 4 倍、储备 4 倍、深度 4 倍、上币与生态更强 | 欧盟无牌、美国无牌、机构背书（ICE）不如、PoR 颗粒度不如 |
| Bybit | 规模 4.5 倍、储备 8 倍、现货广度 3 倍 | 危机处置口碑、欧盟牌照、产品聚焦度不如 |
| Gate | 规模 6.7 倍、储备 13 倍、品牌与流动性全面领先 | 币种广度（1,379 vs 4,500）、MiCA 牌照、多资产不如 |
| MEXC | 合规、储备、深度、品牌全面领先 | 上币速度、0 费率不如 |

**可借鉴的三点：**

1. **把“上币”做成产品，而不是功能。** Alpha 用空投预期把用户拉进来，再用现货与合约承接交易，这是币安在 2025–2026 年最有效的增长机器。二线所都在学，但只有币安有足够的流量让项目方愿意付钱。
2. **赔付能力就是信用。** 63.6 亿美元、14 天、零用户损失——这套处置比任何公关稿都有效。前提是 1,093 亿美元储备与 SAFU 机制，这两样二线所都抄不了。
3. **监管要提前三年布局。** 币安 2025 年才完成 ADGM 三实体，2026 年就吃到苦果（欧盟无牌）。反过来，OKX 2022 年就开始铺牌照，2026 年吃到红利。**合规的时间差，就是市场份额的时间差。**

**不可借鉴的一点：** “无总部 + 离岸主体”的旧模式。2026 年的监管环境里，这套结构已经从优势变成负债——币安自己在往 ADGM 搬，说明连它都不信这套了。

## 附录：数据冲突清单

| 指标 | 冲突值 | 处理方式 |
|---|---|---|
| 用户数 | 3.23 亿（2026-10）/ 3.35 亿（2026-11）/ 3.33 亿（官网快照） | 取 3.35 亿，标注时点 |
| 日交易量 | 839 亿（DefiLlama 12-01）/ 1,255 亿（官方 11 月）/ 1,319 亿（官网快照） | 正文用 DefiLlama 以便横向对比，官方值单列 |
| 储备 | 1,093 亿（DefiLlama）/ 1,294 亿（客户资产）/ 1,660 亿（PoR 总资产） | 三者并列，说明口径 |
| 被盗金额 | 63 亿 / 63.6 亿 / 63.4 亿（赔付额） | 统一写“约 63.6 亿美元（赔付 63.4 亿）” |
| 估值 | 670 亿美元（胡润 2026）/ 500 亿–1,000 亿（Dealroom）/ 1,000 亿（媒体报道） | 取区间，标注来源 |
| 年收入 | 168 亿（2024，福布斯）/ 160–170 亿（2025 估算）/ 本报告 127–141 亿 | 并列，正文说明差异 |
| 员工数 | 14,500（Dealroom 映射）/ 10,000–25,000（区间） | 取约 14,500 |
| BNB 价格 | 561.56（DefiLlama 12-01）/ 730（10-19 销毁时）/ 892（年初） | 取 561.56，历史值标注时点 |
| MiCA 状态 | “申请中”（部分媒体）/ “已撤回、无牌”（ESMA 名录） | 取后者，2026-06-24 撤回 |
| SAFU 规模 | 15,000 BTC（官网 2026-02）/ 10 亿 USDC（2026-01 FAQ） | 并列，说明可能为多资产组合 |

**主要来源：** DefiLlama（2026-12-01）、Binance 官方安全事件通报（2026-10-30）、Binance 11-12 赔付完成公告、人民网 / 路透（2026-10-30）、TRM Labs 与 Chainalysis 归因、Euronews（2026-06-25）、CNBC / 钜亨网（2026-11-08 欧盟关户与月费）、DOJ / FinCEN / OFAC 和解文件（2023-11-21）、BNB Chain 第 37 次销毁公告（2026-10-19）、Binance 2025 年度报告、ICE 公告（2026-03-05）、Datawallet《2026 Binance 统计》、CryptoUpdate 监管综述（2026-10-28）。
