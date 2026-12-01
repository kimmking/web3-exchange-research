# 二线交易所横评：七家样本的五种活法

> 同一套监管框架、同一个市场周期，七家交易所走出了五条完全不同的路：拼广度、拼合规、拼产品、拼营销。用户规模相差 25 倍，可验证储备相差 35 倍。

:::stats
样本数量 | 7 家 | CoinW / MEXC / Gate / XT / Bitunix / Bitget / Bybit
合计用户 | 约 3.5 亿 | 官方口径加总，存在重复
合计日交易量 | 约 880 亿美元 | 各来源口径混合，量级参考
持 MiCA 牌照 | 2 家 | Gate、Bybit（Bitget 申请中）
:::

## 一页结论

**七家交易所可以分成五类，每一类的成功要素完全不同。**

| 类型 | 代表 | 核心打法 | 规模 | 致命短板 |
|---|---|---|---|---|
| 广度型 | MEXC、XT | 3000+ 资产、0 费/低费、免 KYC | 大（MEXC 4000 万用户） | 合规 |
| 合规型 | Gate、Bybit | 提前 3–4 年铺牌照、做 PoR、做储备 | 最大（Gate 5800 万、Bybit 9000 万） | 增长慢 |
| 产品型 | Bitunix | 下单环节创新、KOL 分发 | 小（500 万用户） | 底子薄 |
| 生态型 | Bitget | 跟单网络 + UEX + 钱包 | 大（1.25 亿用户） | 安全与区域合规 |
| 营销型 | CoinW | 体育赞助 + 高息理财 | 中（2000 万用户） | 收入单一、合规 |

**三个跨样本结论：**

1. **合规已经成为分水岭，而且不可逆。** 2026 年 7 月 1 日 MiCA 过渡期结束后，只有 Gate 与 Bybit 能合法服务欧盟；MEXC、XT、Bitunix 被迫退出，Bitget 还在等奥地利 FMA 审批。这个差距不是靠补贴能追回来的——它需要 3–4 年的提前布局。
2. **规模与合规不是二选一，但很难同时做到。** Bybit 9000 万用户 + MiCA，Gate 5800 万 + MiCA，是唯二做到的；MEXC 用 0 费率换到 4000 万用户，代价是 FinCEN 点名；Bitget 用 UEX 换到 1.25 亿用户，代价是泰国刑事控告。
3. **储备厚度决定抗风险能力。** 储备/日交易量比值：Gate 0.75、Bybit 0.73、Bitget 0.70，这三家能扛住亿元级事故；Bitunix 只有 0.17，一次同级别事件就是终局；MEXC 约 0.35，靠 30 亿美元风险准备金补足；CoinW、XT 未披露可验证储备。

:::cards
对项目方 | 上币优先级：MEXC（速度）> Gate（合规背书）> Bitget（UEX 流量）> Bybit（深度）。CoinW、XT 只适合区域市场。
对做市商 | 只看三家：Bybit、Gate、Bitget。深度、API、返佣政策都成熟；Bitunix 可作为增量，但储备薄。
对量化团队 | Bybit 的 API 与撮合稳定性最好；Gate 次之；MEXC 的 0 费率对小策略友好但滑点大。
对普通用户 | 大额资产放 Gate / Bybit（持牌 + 储备厚）；小额多币种用 MEXC；不要长期停放 XT、CoinW。
:::

## 核心指标总表

| 指标 | CoinW | MEXC | Gate | XT | Bitunix | Bitget | Bybit |
|---|---|---|---|---|---|---|---|
| 成立 | 2017 | 2018 | 2013 | 2018 | 2021 | 2018 | 2018 |
| 用户（万） | 2000 | 4000 | 5800 | 1200 | 500 | 12500 | 9000 |
| 现货日量（亿美元） | 6.2 | 7–32 | 14.6 | 13 | 1.4 | 8.5 | 23 |
| 合约日量（亿美元） | 241 | 135 | 109 | 69 | 21 | 70 | 160 |
| 储备（亿美元） | 未披露 | 50 | 81.8 | 未披露 | 3.8 | 55 | 133.8 |
| 储备/日量 | — | 0.35 | 0.75 | — | 0.17 | 0.70 | 0.73 |
| 平台币市值（亿美元） | CWC 未计 | 1.3 | 11.2 | 低 | 无 | 12.5 | 无 |
| MiCA | 无 | 无 | **有** | 无 | 申请中 | 申请中 | **有** |
| 一级牌照 | 无 | 无 | 多国 | 无 | 无 | 无 | 阿联酋 + 欧盟 |
| 最大风险 | 收入单一 | FinCEN | 竞争 | 口碑 | 储备薄 | 泰国刑事 | 分区退场 |

:::callout 口径说明（重要）
- **用户数**全部为官方口径，七家加总约 3.5 亿，但同一用户可能在多家注册，实际去重后估计 1.5 亿–2 亿。
- **交易量**来自 CoinGecko / DefiLlama / 官方混合。CoinW 的合约量是 CoinGecko 口径（241 亿美元），明显高于其真实量级，正文已提示按 30%–50% 折算。
- **储备**优先取 DefiLlama 或官方 PoR；CoinW、XT 无可验证数据，标“未披露”。
- **储备/日量**是本报告构造的缓冲指标，不是行业标准，仅用于横向比较抗风险能力。
:::

## 规模与结构的真实差距

<figure>
<svg viewBox="0 0 1000 400" role="img" aria-label="七家交易所日交易量对比">
  <g font-family="-apple-system,PingFang SC,sans-serif">
    <text x="50" y="28" font-size="13" font-weight="600" fill="#1c1b1a">日交易量（亿美元）：Bybit 与 CoinW 的合约量相差 6.6 倍，储备相差 35 倍以上</text>
    <g font-size="11.5" fill="#4a4744">
      <text x="50" y="76">Bybit</text>
      <text x="50" y="120">CoinW</text>
      <text x="50" y="164">MEXC</text>
      <text x="50" y="208">Gate</text>
      <text x="50" y="252">Bitget</text>
      <text x="50" y="296">XT</text>
      <text x="50" y="340">Bitunix</text>
    </g>
    <g>
      <rect x="130" y="60" width="640" height="22" fill="#5b3fa8" rx="2"/>
      <rect x="770" y="60" width="92" height="22" fill="#c9bfe0" rx="2"/>
      <text x="872" y="76" font-size="11.5" fill="#1c1b1a">160 + 23</text>

      <rect x="130" y="104" width="640" height="22" fill="#5b3fa8" rx="2" opacity="0.85"/>
      <rect x="770" y="104" width="25" height="22" fill="#c9bfe0" rx="2"/>
      <text x="805" y="120" font-size="11.5" fill="#1c1b1a">241 + 6.2</text>

      <rect x="130" y="148" width="360" height="22" fill="#3f2d75" rx="2"/>
      <rect x="490" y="148" width="18" height="22" fill="#c9bfe0" rx="2"/>
      <text x="518" y="164" font-size="11.5" fill="#1c1b1a">135 + 7~32</text>

      <rect x="130" y="192" width="290" height="22" fill="#3f2d75" rx="2"/>
      <rect x="420" y="192" width="39" height="22" fill="#c9bfe0" rx="2"/>
      <text x="469" y="208" font-size="11.5" fill="#1c1b1a">109 + 14.6</text>

      <rect x="130" y="236" width="186" height="22" fill="#3f2d75" rx="2"/>
      <rect x="316" y="236" width="23" height="22" fill="#c9bfe0" rx="2"/>
      <text x="349" y="252" font-size="11.5" fill="#1c1b1a">70 + 8.5</text>

      <rect x="130" y="280" width="184" height="22" fill="#9b8ac4" rx="2"/>
      <rect x="314" y="280" width="35" height="22" fill="#c9bfe0" rx="2"/>
      <text x="359" y="296" font-size="11.5" fill="#1c1b1a">69 + 13</text>

      <rect x="130" y="324" width="56" height="22" fill="#9b8ac4" rx="2"/>
      <rect x="186" y="324" width="4" height="22" fill="#c9bfe0" rx="2"/>
      <text x="200" y="340" font-size="11.5" fill="#1c1b1a">21 + 1.4</text>
    </g>
    <g font-size="11" fill="#7a7570">
      <text x="130" y="378">■ 合约（深色）　■ 现货（浅色）　1 单位 = 100 亿美元</text>
      <text x="520" y="378">注：CoinW 合约为 CoinGecko 口径，实际量级可能仅为其 30%–50%。</text>
    </g>
  </g>
</svg>
<figcaption>图 1　日交易量结构：七家全部以合约为主要收入来源，现货只是入口</figcaption>
</figure>

**这张图说明了三件事：**

1. **七家的合约/现货比全部大于 4:1**，CoinW 甚至达到 39:1。这不是巧合，而是商业模式决定的——现货手续费被压到 0–0.1%，只有合约能收 0.02%–0.06% 的稳定费率。
2. **规模断层出现在 100 亿美元。** Bybit（183）、CoinW（247）、MEXC（142）、Gate（124）在第一梯队；Bitget（78.5）、XT（82）在第二梯队；Bitunix（22.4）单独一档。
3. **CoinW 的量最可疑。** 它的合约量（241 亿美元）高于 Bybit（160 亿美元），但用户只有 2000 万、储备未披露、无第三方审计。CoinGecko 的信任分与 CoinPaprika 的 24% 信心值都指向“量被高估”。

## 单用户价值：谁的用户更“真”

| 交易所 | 日交易量/用户（美元） | 解读 |
|---|---|---|
| CoinW | 124 | 最高，但对应低用户数 + 高合约杠杆，真实性存疑 |
| XT | 68 | 免 KYC 吸引高频小额，长尾币换手率高 |
| Bitunix | 45 | 纯合约用户，交易频率高 |
| MEXC | 36 | 大量“注册但少交易”的撸空投用户 |
| Gate | 21 | 用户基数大，含大量股票/CFD 低频用户 |
| Bybit | 20 | 专业交易者与轻度用户混合 |
| Bitget | 6.3 | 1.25 亿用户中大量为钱包导流与跟单观察者 |

**这个指标不能单独看。** 高不一定好（可能是刷量），低不一定差（可能是用户基数大、包含钱包用户）。但它能解释一件事：**为什么 Bitget 有 1.25 亿用户，收入却只有 Bybit 的 60%**——它的用户里，真正交易的占比低。

## 合规地图：一条 2026 年 7 月 1 日的分水岭

<figure>
<svg viewBox="0 0 1000 360" role="img" aria-label="七家交易所合规状态矩阵">
  <g font-family="-apple-system,PingFang SC,sans-serif">
    <text x="50" y="28" font-size="13" font-weight="600" fill="#1c1b1a">合规强度 × 规模：右上角是“又大又合规”，只有两家</text>
    <!-- axes -->
    <line x1="110" y1="300" x2="930" y2="300" stroke="#c9c3ba"/>
    <line x1="110" y1="60" x2="110" y2="300" stroke="#c9c3ba"/>
    <text x="520" y="336" text-anchor="middle" font-size="11.5" fill="#7a7570">合规强度（牌照 + 执法记录）→</text>
    <text x="80" y="180" text-anchor="middle" font-size="11.5" fill="#7a7570" transform="rotate(-90 80 180)">规模（用户 + 交易量）→</text>
    <!-- grid labels -->
    <g font-size="10.5" fill="#9a948d">
      <text x="130" y="292">弱</text>
      <text x="880" y="292">强</text>
    </g>
    <!-- bubbles -->
    <g>
      <circle cx="600" cy="110" r="34" fill="#1f6b4f" opacity="0.18"/>
      <circle cx="600" cy="110" r="7" fill="#1f6b4f"/>
      <text x="600" y="86" text-anchor="middle" font-size="12" font-weight="600" fill="#1c1b1a">Bybit</text>
      <text x="600" y="158" text-anchor="middle" font-size="10.5" fill="#7a7570">9000 万 / 183 亿</text>

      <circle cx="700" cy="150" r="30" fill="#1f6b4f" opacity="0.18"/>
      <circle cx="700" cy="150" r="7" fill="#1f6b4f"/>
      <text x="700" y="126" text-anchor="middle" font-size="12" font-weight="600" fill="#1c1b1a">Gate</text>
      <text x="700" y="194" text-anchor="middle" font-size="10.5" fill="#7a7570">5800 万 / 124 亿</text>

      <circle cx="250" cy="96" r="40" fill="#a8431f" opacity="0.14"/>
      <circle cx="250" cy="96" r="7" fill="#a8431f"/>
      <text x="250" y="70" text-anchor="middle" font-size="12" font-weight="600" fill="#1c1b1a">CoinW</text>
      <text x="250" y="148" text-anchor="middle" font-size="10.5" fill="#7a7570">2000 万 / 247 亿</text>

      <circle cx="390" cy="128" r="36" fill="#5b3fa8" opacity="0.14"/>
      <circle cx="390" cy="128" r="7" fill="#5b3fa8"/>
      <text x="390" y="102" text-anchor="middle" font-size="12" font-weight="600" fill="#1c1b1a">MEXC</text>
      <text x="390" y="172" text-anchor="middle" font-size="10.5" fill="#7a7570">4000 万 / 142 亿</text>

      <circle cx="492" cy="238" r="34" fill="#5b3fa8" opacity="0.16"/>
      <circle cx="492" cy="238" r="7" fill="#5b3fa8"/>
      <text x="492" y="212" text-anchor="middle" font-size="12" font-weight="600" fill="#1c1b1a">Bitget</text>
      <text x="492" y="286" text-anchor="middle" font-size="10.5" fill="#7a7570">1.25 亿 / 78 亿</text>

      <circle cx="200" cy="220" r="28" fill="#a8431f" opacity="0.13"/>
      <circle cx="200" cy="220" r="7" fill="#a8431f"/>
      <text x="200" y="194" text-anchor="middle" font-size="12" font-weight="600" fill="#1c1b1a">XT</text>
      <text x="200" y="266" text-anchor="middle" font-size="10.5" fill="#7a7570">1200 万 / 82 亿</text>

      <circle cx="330" cy="252" r="24" fill="#5b3fa8" opacity="0.14"/>
      <circle cx="330" cy="252" r="7" fill="#5b3fa8"/>
      <text x="330" y="230" text-anchor="middle" font-size="12" font-weight="600" fill="#1c1b1a">Bitunix</text>
      <text x="330" y="290" text-anchor="middle" font-size="10.5" fill="#7a7570">500 万 / 22 亿</text>
    </g>
    <text x="50" y="50" font-size="10.5" fill="#7a7570">纵轴=规模，横轴=合规强度（综合牌照、执法记录、储备透明度）</text>
  </g>
</svg>
<figcaption>图 2　七家交易所的合规—规模矩阵：CoinW 与 XT 在“规模不小、合规极弱”的危险区</figcaption>
</figure>

### 监管状态速览

| 辖区 | CoinW | MEXC | Gate | XT | Bitunix | Bitget | Bybit |
|---|---|---|---|---|---|---|---|
| 欧盟 MiCA | ✗ | ✗ | **✓** | ✗ | 申请中 | 申请中 | **✓** |
| 阿联酋 | 无牌（VARA 曾警示） | 被 VARA 罚款 | **VARA 牌照** | 被 VARA 认定无牌 | 无 | 无 | **SCA VAPO** |
| 日本 | 受限 | 警告 | **FSA 牌照** | — | — | 退出（12-31 强平） | 限制 |
| 美国 | MSB | MSB | MSB + 36 州 MTL | 禁止 | MSB | MSB | 禁止 |
| 韩国 | 封网 | 封网 | 运营 | — | — | — | — |
| 英国 | 警告 | 警告 | 受限 | FCA 警告 | — | — | — |
| 泰国 | — | — | — | — | — | 刑事控告 | — |
| 加拿大 | MSB | 退出 | 受限 | 罚款 200 万加元 | MSB | 禁止 | 退出 |

**读这张表的方法：** 不要看“有没有牌照”，要看“最近一次执法行动是什么”。Gate 与 Bybit 的最近动作是“获得牌照”，其余五家的最近动作都是“警告、罚款、封网、退场”。这是方向性差异，不是程度差异。

## 收入模型：三种赚钱方式

| 模式 | 代表 | 收入结构 | 年收入量级 | 脆弱性 |
|---|---|---|---|---|
| 手续费型 | Bybit、Gate | 合约 60%–70%、现货 15%–20%、其他 10%–25% | 20 亿–29 亿美元 | 行情下行 |
| 上币+合约型 | MEXC、XT | 合约 80%、上币费 5%–15% | 3 亿–18 亿美元 | 新币供给、监管 |
| 生态型 | Bitget | 合约 50%、CFD 25%、钱包/支付 10% | 8 亿–18 亿美元 | 安全事件、区域合规 |
| 单一型 | CoinW | 合约 85%+ | 8.5 亿–36 亿美元（区间极宽） | 收入结构单一 |

:::callout 一个反直觉的发现
**0 费率并不带来更高的总收入。** MEXC 用 0 费率换来 8%–9% 的现货份额，但现货收入为 0，总收入仍靠合约与上币费；Bybit 收 0.1% 现货费，现货日量 23 亿美元，反而有稳定现金流。0 费率买到的是“份额”和“用户”，不是“收入”。这也是 MEXC 必须靠上币费补血的原因。
:::

## 产品与技术的差异化排序

| 维度 | 第一 | 第二 | 第三 | 落后 |
|---|---|---|---|---|
| 合约深度 | Bybit | Gate | Bitget | CoinW、XT |
| 现货广度 | MEXC（3000+） | Gate（4500+） | XT（1300+） | Bybit（493） |
| 跟单生态 | Bitget（20 万专家） | Bitunix | Bybit | CoinW |
| 产品创新 | Bitunix（Fixed Risk 等） | Bitget（UEX） | Gate（多资产） | XT、CoinW |
| 储备透明度 | Gate（500 币种） | Bybit（Hacken 月度） | Bitget（24 币种） | CoinW、XT |
| 技术自研 | Gate（GateChain + L2） | Bybit（Mantle 孵化） | XT（XT Smart Chain） | CoinW、MEXC |
| 品牌营销 | Bybit（F1 红牛 + AFA） | Gate（F1 + 国米） | Bitget（西甲 + 梅西） | Bitunix（几乎为零） |

**技术上的一个共识：** 七家全部宣称“微秒/毫秒级撮合”，但**没有一家提供第三方性能基准**。真正可验证的技术差异只有两类：有没有自研链（Gate、Bybit/Mantle、XT），以及 API 稳定性（Bybit 口碑最好）。其余都是营销话术。

## 五种活法，哪些能复制

### 1. 广度型（MEXC、XT）：窗口已关闭

**打法：** 上币速度 + 低费率/免 KYC + 长尾资产，用“币安没有的币”吸流量。

**可复制性：低。** 2024 年之前有效，2026 年之后面临三重挤压：MiCA 切断欧盟、FATF 旅行规则压缩免 KYC 空间、CARF 税务信息交换让灰色资金退出。MEXC 尚有 4000 万用户与 50 亿美元储备支撑转型，XT 没有。

### 2. 合规型（Gate、Bybit）：最难，但最稳

**打法：** 提前 3–4 年铺牌照、做 PoR、做储备，用持牌身份换机构与高净值客户。

**可复制性：低，但值得学。** 需要三样东西：时间（3–4 年）、钱（每年 1 亿–2 亿美元合规支出）、耐心（增长慢于对手）。Gate 从 2020 年做 100% 储备金，2022 年开始铺牌照，到 2026 年才收获；Bybit 2025 年 5 月拿 MiCA，2026 年 7 月完成迁移。

### 3. 产品型（Bitunix）：最容易学，最难守住

**打法：** 在下单环节做创新（以损定仓、多仓位、条件预警），用 KOL 做分发。

**可复制性：高，但领先窗口只有 6–12 个月。** Fixed Risk 已被两家跟进。要守住，必须持续出货——Bitunix 半年 90 个功能更新，就是这个逻辑。

### 4. 生态型（Bitget）：最难复制

**打法：** 跟单双边网络 + 钱包 + UEX，把交易所做成“全景柜台”。

**可复制性：极低。** 20 万交易专家 + 90 万跟单用户的网络，是八年积累；1 亿钱包用户是 2023 年收购 BitKeep 换来的。两者都不是钱能短期买到的。

### 5. 营销型（CoinW）：最容易被误判

**打法：** 体育赞助（东亚杯、麦格雷戈）+ 高息理财（CrazyEarn 50% APY）+ 区域深耕。

**可复制性：中，但回报递减。** 赞助能带来曝光，带不来留存；50% APY 能带来存款，带不来交易。CoinW 的用户 2000 万、日合约量 241 亿美元（存疑），说明营销有效但转化效率低。

## 选型建议

| 角色 | 首选 | 次选 | 避免 |
|---|---|---|---|
| 项目方上币 | MEXC（速度）、Gate（合规背书） | Bitget（UEX 流量）、Bybit（深度） | XT、CoinW（量不实） |
| 做市商 | Bybit、Gate、Bitget | Bitunix（增量） | CoinW、XT（深度不足） |
| 量化团队 | Bybit（API 稳定） | Gate、Bitget | CoinW、XT（滑点大） |
| 大额资产托管 | Bybit、Gate（持牌 + 储备厚） | Bitget（储备 55 亿） | XT、CoinW（储备不可验证） |
| 多币种小额 | MEXC | Gate、XT | Bybit（币种少） |
| 欧盟用户 | Bybit EU、Gate | — | 其余五家（无 MiCA） |
| 研究者 | Gate（披露最全） | Bybit、Bitget（季度报告） | CoinW、XT（数据不可验证） |

## 附录：跨报告口径说明

| 项目 | 处理方式 |
|---|---|
| 交易量 | 优先 DefiLlama（可标准化），其次 CoinGecko，最后官方；CoinW 仅有 CoinGecko 口径 |
| 用户数 | 全部官方口径，未去重；跨所加总仅作量级参考 |
| 储备 | 优先 DefiLlama / 官方 PoR；CoinW、XT 标“未披露” |
| 收入 | 全部为估算，方法论在各报告正文；不跨所直接比较绝对值 |
| 排名 | 注明榜单（CoinGecko / CoinGlass / CMC / DefiLlama），不混用 |
| 时间 | 统一截至 2026-12-01，个别数据标注具体日期 |

**七份单所报告：** CoinW、MEXC、Gate、XT、Bitunix、Bitget、Bybit，各含 md / html / pdf 三件套，位于 `docs/<slug>/`。
