# 阈值签名、多签与 MPC 托管

> 单个私钥放在一台机器上，就是单点故障 + 单点作恶。把私钥拆开的思路有两代：链上多签把「多把完整私钥」的签名都写进交易；阈值签名（TSS）在链下跑多方安全计算，让 N 个节点各持一片，最后只产出一个普通签名。两者都能做到 2-of-3，但信任假设、链上成本与运维复杂度完全不同。

<div class="lede">
<div class="lh">本卷速览</div>
<p>先分清三件事：<strong>多签</strong>是链上规则（N 把独立私钥各签一次，交易里带 N 个签名）；<strong>阈值签名（TSS）</strong>是链下分布式协议（每方只有分片，链上只看到 1 个普通签名）；<strong>HSM 多把</strong>本质仍是多签或多次授权的硬件实现，每台 HSM 里是一把完整私钥。</p>
<p>数学难点在于：ECDSA 的签名是 `s = k⁻¹(H(m) + r·d)`，里面有<strong>求逆</strong>与<strong>乘法</strong>，Shamir 分片直接相加根本签不了——所以 ECDSA 阈值签名要跑 MPC（GG18/GG20 用 Paillier 同态或 OT 把乘法份额转成加法份额，轮次多）；Schnorr/EdDSA 结构线性，FROST、MuSig2 只需两轮，更适合做阈值。</p>
</div>

:::stats
2-of-3 链上多签 | 交易带 2 个签名 | 体积/手续费随签名数线性增长，策略链上可见
2-of-3 TSS | 链上 1 个普通签名 | 与单签同尺寸；隐私与费用最优
FROST（Schnorr） | 2 轮 | 预承诺 1 轮 + 部分签名 1 轮；RFC 9591
MuSig2（Bitcoin） | 2 轮 + 密钥聚合 | BIP-327；Taproot 聚合签名
:::

## 多签与阈值签名：链上看到的完全不同

<figure>
<svg viewBox="0 0 700 262" role="img" aria-label="2-of-3 链上多签与 2-of-3 阈值签名对比">
  <g font-size="9.2">
    <!-- 左：多签 -->
    <rect x="14" y="24" width="326" height="224" rx="8" fill="#faf8f5" stroke="#e4e0da"/>
    <text x="28" y="44" font-weight="650" fill="#1c1b1a" font-size="9.8">链上多签（Safe / 原生 multisig）</text>
    <text x="28" y="60" fill="#7b7671" font-size="8.4">3 个签名者各自持有完整私钥</text>

    <rect x="28" y="72" width="84" height="40" rx="4" fill="#fff" stroke="#d9d4ce"/>
    <text x="70" y="90" text-anchor="middle" fill="#454240">节点 A</text>
    <text x="70" y="103" text-anchor="middle" fill="#9a948d" font-size="7.6">完整私钥 K₁</text>
    <rect x="126" y="72" width="84" height="40" rx="4" fill="#fff" stroke="#d9d4ce"/>
    <text x="168" y="90" text-anchor="middle" fill="#454240">节点 B</text>
    <text x="168" y="103" text-anchor="middle" fill="#9a948d" font-size="7.6">完整私钥 K₂</text>
    <rect x="224" y="72" width="84" height="40" rx="4" fill="#fff" stroke="#d9d4ce"/>
    <text x="266" y="90" text-anchor="middle" fill="#454240">节点 C</text>
    <text x="266" y="103" text-anchor="middle" fill="#9a948d" font-size="7.6">完整私钥 K₃</text>

    <path d="M70 112 L70 128 L176 128" fill="none" stroke="#8f8899"/>
    <path d="M168 112 L168 128" stroke="#8f8899"/>
    <path d="M266 112 L266 128 L180 128" fill="none" stroke="#8f8899"/>
    <path d="M176 128 L176 146" stroke="#8f8899" marker-end="url(#ar)"/>

    <rect x="54" y="148" width="244" height="42" rx="5" fill="#fff" stroke="#e4e0da"/>
    <text x="176" y="166" text-anchor="middle" fill="#454240" font-weight="600">链上交易：sig₁ + sig₂（2 个签名）</text>
    <text x="176" y="180" text-anchor="middle" fill="#7b7671" font-size="8">合约逐个验证，满足 2-of-3 才执行</text>

    <text x="28" y="212" fill="#7b7671" font-size="8.6">优点：规则在链上、可审计、可组合；无需节点间交互协议</text>
    <text x="28" y="228" fill="#7b7671" font-size="8.6">代价：费用随签名数线性涨；策略与签名者公开；合约漏洞面</text>

    <!-- 右：TSS -->
    <rect x="360" y="24" width="326" height="224" rx="8" fill="#f1edf9" stroke="#d9cff0" opacity="0.55"/>
    <rect x="360" y="24" width="326" height="224" rx="8" fill="none" stroke="#d9cff0"/>
    <text x="374" y="44" font-weight="650" fill="#1c1b1a" font-size="9.8">2-of-3 阈值签名（TSS / MPC）</text>
    <text x="374" y="60" fill="#7b7671" font-size="8.4">3 个节点各持分片，永不合成完整私钥</text>

    <rect x="374" y="72" width="84" height="40" rx="4" fill="#fff" stroke="#d9cff0"/>
    <text x="416" y="90" text-anchor="middle" fill="#5b3fa8">节点 A</text>
    <text x="416" y="103" text-anchor="middle" fill="#9a948d" font-size="7.6">分片 d₁ + nonce 份额</text>
    <rect x="472" y="72" width="84" height="40" rx="4" fill="#fff" stroke="#d9cff0"/>
    <text x="514" y="90" text-anchor="middle" fill="#5b3fa8">节点 B</text>
    <text x="514" y="103" text-anchor="middle" fill="#9a948d" font-size="7.6">分片 d₂ + nonce 份额</text>
    <rect x="570" y="72" width="84" height="40" rx="4" fill="#fff" stroke="#d9cff0"/>
    <text x="612" y="90" text-anchor="middle" fill="#5b3fa8">节点 C</text>
    <text x="612" y="103" text-anchor="middle" fill="#9a948d" font-size="7.6">分片 d₃ + nonce 份额</text>

    <path d="M416 112 L416 126 L500 126" fill="none" stroke="#8f8899"/>
    <path d="M514 112 L514 126" stroke="#8f8899"/>
    <path d="M612 112 L612 126 L508 126" fill="none" stroke="#8f8899"/>
    <path d="M505 126 L505 142" stroke="#8f8899" marker-end="url(#ar)"/>
    <text x="505" y="138" text-anchor="middle" fill="#5b3fa8" font-size="7.8">MPC 协议（不经中心）</text>

    <rect x="400" y="148" width="246" height="42" rx="5" fill="#5b3fa8"/>
    <text x="523" y="166" text-anchor="middle" fill="#fff" font-weight="600">链上交易：1 个普通签名 (r, s)</text>
    <text x="523" y="180" text-anchor="middle" fill="#d8cdf0" font-size="8">链上无法区分它与单签；费用、体积同单签</text>

    <text x="374" y="212" fill="#7b7671" font-size="8.6">优点：链上最小化、策略私密、兼容任何链/HSM 之外场景</text>
    <text x="374" y="228" fill="#7b7671" font-size="8.6">代价：需要节点间通信、在线参与、协议复杂且要防共谋</text>
  </g>
</svg>
<figcaption>图 1　两种 2-of-3。链上多签把策略写进合约，2 个签名都在链上；阈值签名把「至少 2 方参与」变成链下 MPC 条件，链上只有 1 个普通签名——但参与方之间的可用性、通信与实现风险也随之转移到了链下。</figcaption>
</figure>

| 维度 | 链上多签 | 阈值签名（TSS） |
|:--|:--|:--|
| 私钥形态 | N 把独立完整私钥 | 每方一个分片，完整私钥从不出现 |
| 链上足迹 | N 个签名（体积/费用线性） | 1 个普通签名，与单签相同 |
| 策略可见性 | 公开 | 链下私有 |
| 节点交互 | 不需要 | 签名需多轮通信，需在线（可预签名缓解） |
| 故障/共谋阈值 | 链上强制 | 协议内假设 t < n，需分片隔离证据 |
| 合规接受度 | 高（规则链上可审计） | 逐渐被接受，需审计报告与分片运行证明 |
| 适用 | Bitcoin 原生多签、Safe、企业合约钱包 | 交易所钱包、MPC 托管服务商、跨链场景 |

## 秘密共享：Shamir 分片为什么不能直接拿来签名

<figure>
<svg viewBox="0 0 700 236" role="img" aria-label="Shamir 2-of-3 秘密共享">
  <g font-size="9.2">
    <text x="14" y="18" font-size="9.5" fill="#9a948d">Shamir 秘密共享（2-of-3）：一次多项式 f(x) = a₀ + a₁x，f(0) = 秘密</text>
    <!-- 坐标 -->
    <line x1="70" y1="190" x2="600" y2="190" stroke="#d5cfc7"/>
    <line x1="120" y1="190" x2="120" y2="40" stroke="#d5cfc7"/>
    <text x="120" y="204" text-anchor="middle" font-size="8.2" fill="#9a948d">x = 0</text>
    <text x="250" y="204" text-anchor="middle" font-size="8.2" fill="#9a948d">x = 1</text>
    <text x="380" y="204" text-anchor="middle" font-size="8.2" fill="#9a948d">x = 2</text>
    <text x="510" y="204" text-anchor="middle" font-size="8.2" fill="#9a948d">x = 3</text>

    <!-- 直线 f(x) 从 (120,150) 到 (510,70) -->
    <line x1="120" y1="150" x2="510" y2="70" stroke="#5b3fa8" stroke-width="1.8"/>
    <text x="548" y="86" fill="#5b3fa8" font-size="8.6">f(x)</text>

    <!-- 点 -->
    <circle cx="120" cy="150" r="5.5" fill="#1f6b4f"/>
    <text x="134" y="150" fill="#1f6b4f" font-size="8.4" font-weight="600">秘密 s = f(0)，从不单独给出</text>
    <circle cx="250" cy="123.3" r="5.5" fill="#fff" stroke="#5b3fa8" stroke-width="1.6"/>
    <text x="262" y="122" fill="#5b3fa8" font-size="8.4">分片 1 → 节点 A</text>
    <circle cx="380" cy="96.7" r="5.5" fill="#fff" stroke="#5b3fa8" stroke-width="1.6"/>
    <text x="392" y="95" fill="#5b3fa8" font-size="8.4">分片 2 → 节点 B</text>
    <circle cx="510" cy="70" r="5.5" fill="#9a948d"/>
    <text x="522" y="70" fill="#7b7671" font-size="8.4">分片 3 → 节点 C（可不参与）</text>

    <text x="70" y="224" font-size="8.6" fill="#7b7671">任意 2 个点（含 f(0)）可拉格朗日插值还原 f(0)；只有 1 个点时直线上有无限多条可能 → 零信息。</text>
    <text x="390" y="224" font-size="8.6" fill="#a8431f">但 ECDSA 需要 k⁻¹ 与 d·k 的乘法：分片不能直接签 → 必须 MPC。</text>
  </g>
</svg>
<figcaption>图 2　Shamir 2-of-3。Shamir 适合「备份恢复」与「根密钥托管」（如 HSM 备份 quorum、密钥恢复），但不等于可签名：签名需要对秘密做非线性运算，份额在本地算完再拼出来的方案会暴露完整私钥或中间值。</figcaption>
</figure>

为什么 ECDSA 阈值签名难：

- 签名 `s = k⁻¹(e + r·d)` 里，`d` 与 `k` 都必须是秘密，且要算乘法与求逆。Shamir 份额可以线性加，却不能直接乘或求逆。
- 需要<tspan font-weight="650" fill="#454240">分布式密钥生成（DKG）</tspan> 让各节点在不知道完整 d 的情况下得到 d 的加法份额；签名时各节点出 k 的份额，先算 `R = k·G`（公开），再算 `r = R.x`，然后通过 <tspan font-weight="650" fill="#454240">MtA（multiplicative-to-additive）</tspan> 把「份额之积」转成「份额之和」，最后由聚合者合并成 (r, s)。
- 每一部分计算都可能被恶意参与方做手脚（发送错误值、挑选偏差值），所以协议要带一致性检查与可识别中止（identifiable abort）。

## 两类阈值签名协议

<tspan font-weight="650" fill="#454240">ECDSA 阈值（GG18 / GG20 / CGGMP21）</tspan>：以 Paillier 同态加密或 OT 实现 MtA；分布式密钥生成用 Feldman VSS 或 Paillier 承诺。签名一般 3 轮以上通信，计算与带宽都重（Paillier 模数 2048/3072 位）。CGGMP21 引入<tspan font-weight="650" fill="#454240">预签名</tspan>（离线预先算好部分签名材料，在线阶段只需一轮）与可识别中止，是目前生产 MPC 钱包的常用基础协议族。

<tspan font-weight="650" fill="#454240">Schnorr 阈值（FROST / MuSig2）</tspan>：Schnorr 签名 `s = k + e·d` 是线性的，份额可直接相加；难点仅剩「nonce 份额」与「密钥聚合」。

<figure>
<svg viewBox="0 0 700 258" role="img" aria-label="FROST 两轮签名时序">
  <g font-size="9.1">
    <text x="14" y="18" font-size="9.5" fill="#9a948d">FROST（2-of-3, Schnorr）：Round 1 承诺 nonce → Round 2 部分签名 → 聚合 1 个签名</text>
    <!-- 列 -->
    <text x="96" y="36" text-anchor="middle" font-weight="650" fill="#5b3fa8">协调者</text>
    <text x="290" y="36" text-anchor="middle" font-weight="650" fill="#5b3fa8">节点 A（参与）</text>
    <text x="490" y="36" text-anchor="middle" font-weight="650" fill="#5b3fa8">节点 B（参与）</text>
    <text x="628" y="36" text-anchor="middle" font-weight="650" fill="#7b7671">节点 C（缺席）</text>
    <line x1="96" y1="44" x2="96" y2="240" stroke="#c9c3bb" stroke-dasharray="3 3"/>
    <line x1="290" y1="44" x2="290" y2="240" stroke="#c9c3bb" stroke-dasharray="3 3"/>
    <line x1="490" y1="44" x2="490" y2="240" stroke="#c9c3bb" stroke-dasharray="3 3"/>
    <line x1="628" y1="44" x2="628" y2="240" stroke="#c9c3bb" stroke-dasharray="3 3"/>

    <!-- Round 1 -->
    <path d="M96 66 L282 66" stroke="#16636e" marker-end="url(#ar)"/>
    <path d="M96 66 L482 66" stroke="#16636e" marker-end="url(#ar)"/>
    <text x="188" y="59" text-anchor="middle" fill="#16636e" font-size="8.2">签名请求：待签消息 m + 参与集合 {(A,B)}</text>
    <path d="M290 88 L104 88" stroke="#5b3fa8" marker-end="url(#ar)"/>
    <path d="M490 88 L104 88" stroke="#5b3fa8" marker-end="url(#ar)"/>
    <text x="290" y="82" text-anchor="middle" fill="#5b3fa8" font-size="8.2">Round 1：承诺 Cᵢ = H(nonce 份额)（先承诺，防挑 nonce）</text>

    <!-- Round 2 -->
    <path d="M96 120 L282 120" stroke="#a8431f" marker-end="url(#ar)"/>
    <path d="M96 120 L482 120" stroke="#a8431f" marker-end="url(#ar)"/>
    <text x="188" y="113" text-anchor="middle" fill="#a8431f" font-size="8.2">广播承诺集合 + 挑战值 e = H(R, 公钥, m)</text>
    <path d="M290 142 L104 142" stroke="#5b3fa8" marker-end="url(#ar)"/>
    <path d="M490 142 L104 142" stroke="#5b3fa8" marker-end="url(#ar)"/>
    <text x="290" y="136" text-anchor="middle" fill="#5b3fa8" font-size="8.2">Round 2：部分签名 zᵢ = nonceᵢ + e·λᵢ·dᵢ</text>
    <text x="296" y="160" text-anchor="middle" fill="#7b7671" font-size="7.8">聚合者验证 Cᵢ = H(nonceᵢ) 防作弊；验通过就产出 z，链上 64 B 的普通 Schnorr 签名</text>

    <!-- 缺席 -->
    <text x="628" y="112" text-anchor="middle" fill="#9a948d" font-size="8.2">不参与</text>
    <text x="628" y="126" text-anchor="middle" fill="#9a948d" font-size="8.2">不影响 2-of-3</text>

    <!-- 说明 -->
    <rect x="14" y="176" width="672" height="66" rx="5" fill="#faf8f5" stroke="#e4e0da"/>
    <text x="28" y="194" font-size="8.8" fill="#454240" font-weight="600">ECDSA（GG20 / CGGMP21）对比：</text>
    <text x="28" y="210" font-size="8.4" fill="#7b7671">需要 DKG 生成加法份额；签名经 3 轮以上，Paillier/OT 计算 MtA 处理 k 与 d 的乘法；CGGMP21 可预签名把在线阶段压到 1 轮，并支持可识别中止。</text>
    <text x="28" y="226" font-size="8.4" fill="#7b7671">nonce 份额必须每次签名重新生成且真正随机：任何 nonce 复用（如节点快照/回滚）都会像单机 ECDSA 一样暴露私钥（第 02、05 卷）。</text>
    <text x="28" y="238" font-size="8.4" fill="#9a948d">MuSig2（BIP-327）：两轮、密钥聚合（key agg with coefficient）防 rogue-key，适用于 Bitcoin Taproot 多签；FROST 见 RFC 9591。</text>
  </g>
</svg>
<figcaption>图 3　FROST 两轮签名（Schnorr 类）。Round 1 先交换 nonce 承诺、再交换部分签名，输出是链上无法与单签区分的普通 Schnorr 签名；ECDSA 的阈值协议轮次更多、计算更重，这是不同链选型时不能忽略的工程差异。</figcaption>
</figure>

## 托管分层：热、温、冷怎么配

<figure>
<svg viewBox="0 0 700 236" role="img" aria-label="交易所钱包分层与签名方式">
  <g font-size="9.1">
    <rect x="14" y="30" width="210" height="150" rx="8" fill="#fbeee8" stroke="#f0d8cc"/>
    <text x="28" y="50" font-weight="650" fill="#a8431f">热钱包（在线，小时级）</text>
    <text x="28" y="68" fill="#7d5340" font-size="8.6">需求：自动出金、提币 API 低延迟</text>
    <text x="28" y="84" fill="#7d5340" font-size="8.6">阈值：2-of-3 TSS，节点分布在</text>
    <text x="28" y="98" fill="#7d5340" font-size="8.6">不同可用区/云 + 独立审批节点</text>
    <text x="28" y="120" fill="#7d5340" font-size="8.6">单笔限额 + 速率 + 地址白名单</text>
    <text x="28" y="136" fill="#7d5340" font-size="8.6">链上呈普通单签（费用最优）</text>
    <text x="28" y="158" fill="#a8431f" font-size="8.4">残余风险：软件节点被攻破 ≥2 台/</text>
    <text x="28" y="170" fill="#a8431f" font-size="8.4">共谋；靠限额把损失封顶</text>

    <rect x="238" y="30" width="210" height="150" rx="8" fill="#f1edf9" stroke="#d9cff0"/>
    <text x="252" y="50" font-weight="650" fill="#5b3fa8">温钱包（半在线，日级）</text>
    <text x="252" y="68" fill="#6e6480" font-size="8.6">需求：每日归集、批量补币</text>
    <text x="252" y="84" fill="#6e6480" font-size="8.6">阈值：3-of-5 TSS 或 2-of-3 链上多签</text>
    <text x="252" y="98" fill="#6e6480" font-size="8.6">节点跨机房/跨供应商</text>
    <text x="252" y="120" fill="#6e6480" font-size="8.6">人工审批 + 风控规则 + 延时生效</text>
    <text x="252" y="136" fill="#6e6480" font-size="8.6">冷热额度自动补池</text>
    <text x="252" y="158" fill="#5b3fa8" font-size="8.4">残余风险：审批系统被社工/内鬼</text>
    <text x="252" y="170" fill="#5b3fa8" font-size="8.4">绕过；靠阈值与多人审批</text>

    <rect x="462" y="30" width="224" height="150" rx="8" fill="#e9f3ee" stroke="#cbe3d7"/>
    <text x="476" y="50" font-weight="650" fill="#1f6b4f">冷存储（离线，月级/秒级）</text>
    <text x="476" y="68" fill="#4d6058" font-size="8.6">需求：大额储备、跨月不动</text>
    <text x="476" y="84" fill="#4d6058" font-size="8.6">形态：多地点硬件钱包/纸密钥分片 +</text>
    <text x="476" y="98" fill="#4d6058" font-size="8.6">链上多签（如 3-of-5 Safe）</text>
    <text x="476" y="120" fill="#4d6058" font-size="8.6">签名在离线设备完成，数据靠二维码/</text>
    <text x="476" y="136" fill="#4d6058" font-size="8.6">离线介质摆渡，不连网</text>
    <text x="476" y="158" fill="#1f6b4f" font-size="8.4">残余风险：分片保管分散度不足、</text>
    <text x="476" y="170" fill="#1f6b4f" font-size="8.4">灾难恢复演练缺失导致钥匙找不回</text>

    <text x="14" y="206" font-size="8.8" fill="#7b7671">核心原则：<tspan font-weight="650" fill="#454240">按单笔最大损失分层</tspan>。热钱包限额 × 自动频率 决定可接受损失；冷钱包用多签/多方地理分散保管，定期做恢复演练。</text>
    <text x="14" y="224" font-size="8.8" fill="#9a948d">MPC 托管服务商（TSS-as-a-service）不能替代你自己的密钥策略与审计：协议实现、分片存放、停机恢复都要能独立验证。</text>
  </g>
</svg>
<figcaption>图 4　热/温/冷三层钱包的签名方式。没有单一方案通吃：热钱包要延迟低、损失封顶靠限额；温钱包靠阈值 + 人工审批；冷钱包靠地理分散的多签与离线签名摆渡。</figcaption>
</figure>

## 工程风险与选型

- <tspan font-weight="650" fill="#454240">nonce 与分片备份</tspan>：阈值签名每次都要新 nonce 份额；节点快照回滚、VM 克隆会重用 nonce → 直接泄私钥（与第 02、05 卷同源）。分布式密钥生成后的分片备份要加密、分地域存放，并定期演练恢复。
- <tspan font-weight="650" fill="#454240">通信认证</tspan>：MPC 节点间必须 mTLS + 消息级认证与序号，防中间人替换部分签名；协调者不应是唯一决定「用哪些 nonce 承诺」的角色（先承诺后挑战）。
- <tspan font-weight="650" fill="#454240">共谋与隔离</tspan>：t-of-n 假设最多 t−1 个节点被攻破；节点应跨云、跨账户、不同运维人员，并保留可验证的分片运行证据（远程证明/审计日志）。
- <tspan font-weight="650" fill="#454240">可识别中止</tspan>：协议要能指出哪个参与方发错数据，否则一次故障就变全节点宕机。
- <tspan font-weight="650" fill="#454240">合规与审计</tspan>：监管接受链上多签的「规则可见」；MPC 需第三方审计报告、密钥不重建声明与运行隔离证明。交易所常同时保留多签冷钱包与 MPC 热钱包。

| 场景 | 推荐 | 不推荐 | 理由 |
|:--|:--|:--|:--|
| 交易所热钱包（自动提币） | 2-of-3 TSS，限额 + 白名单 | 单钥 HSM（单点）、链上多签（费高、延迟） | 链上 1 个签名、费用最低；限额封顶风险 |
| 温钱包 / 归集 | 3-of-5 TSS 或 2-of-3 链上多签 | 2-of-2（任一方离线即停摆） | 容忍 1–2 个节点故障/维护 |
| 冷储备 | 3-of-5 链上多签 + 离线硬件签名 | 单一助记词分片（单点） | 规则链上可见，地理分散保管 |
| 企业金库（自管） | Safe 等合约钱包 3-of-5 | 中心化托管 | 可审计、可组合、策略透明 |
| Bitcoin 原生多签 | Taproot + MuSig2 / FROST | 老式 P2SH 2-of-3（费高、隐私差） | 聚合签名，链上单签外观 |

## 工程清单

:::cards
先定威胁模型 | 明确要防：单节点被攻破、内鬼、云厂商故障、合规审计；不同威胁模型对应不同的 n/t 与节点地理分布。
阈值与分布 | 热 2-of-3（跨可用区）、温 3-of-5、冷 3-of-5 链上多签；节点跨云/跨账户/跨人员。
nonce 纪律 | 每次签名重新生成 nonce 份额；节点快照/回滚后强制重种；禁止复用预计算材料跨会话。
实现选型 | 选有审计的开源实现或成熟供应商；锁定版本；验证协议可识别中止与作弊检测。
分片与恢复 | DKG 后分片加密备份、地理分散；每年至少 1 次灾难恢复演练；备份与在线节点不同权限域。
通信安全 | 节点间 mTLS + 消息认证 + 序号防重放；协调者不能单独改写参与集合或承诺集合。
限额兜底 | 任何 MPC 方案都不能替代限额、白名单、延时生效与风控；假设协议层可能失守。
审计与凭证 | 保留分片运行证明、签名日志、审批记录；定期第三方审计；合规提交材料与多签并存。
:::

## 结论

1. 多签与阈值签名的区别是「链上看到什么」：链上多签 N 个签名、规则公开；TSS 每方只持分片、链上 1 个普通签名、规则私有，但把复杂度转移到链下通信与实现。
2. Shamir 分片只能线性组合，不能直接做 ECDSA 的乘与求逆；ECDSA 阈值需 GG18/GG20/CGGMP21 这类 MPC（重、多轮、可预签名），Schnorr 类有 FROST（RFC 9591）与 MuSig2（BIP-327）两轮方案。
3. 托管按损失分层：热钱包 2-of-3 TSS + 限额白名单；温钱包 3-of-5 TSS 或 2-of-3 链上多签；冷钱包 3-of-5 链上多签 + 离线硬件签名。任何方案都要独立做 nonce、分片备份与灾难恢复。

<tspan font-weight="650" fill="#454240">边界</tspan>：本卷不包含本机实测（无成熟本地阈值签名实现），协议轮次与标准号来自 GG18/GG20/CGGMP21、FROST RFC 9591、MuSig2 BIP-327 公开文档；链上签名体积为各链规范描述；合规接受度因司法辖区而异，不构成法律意见。

---

<div class="lede">
<div class="lh">下一卷 · 12 API 鉴权与 JOSE：JWT、OAuth、HMAC 签名</div>
<p>系统对外只有两种接口：要么带会话，要么带签名/令牌。下一卷讲 JWT 的算法混淆攻击、OAuth 2.1 的 PKCE 与 state、以及请求签名怎么防重放——每一条都是渗透测试的高频入口。</p>
</div>
