# 后量子迁移实战

> 算法标准已齐、时限已定：NIST IR 8547 定稿把 RSA、DH、ECDSA、EdDSA 全部列入 **2030 年弃用、2035 年禁用**，且覆盖所有强度等级。真正的难题不是选 ML-KEM 还是 ML-DSA，而是**按数据寿命排出迁移顺序**：先把今天就能上线的混合密钥交换推满，再动内部签名、公开证书链与固件信任根。

<div class="lede">
<div class="lh">本卷速览</div>
<p>时间是刚性的：IR 8547 不再是只针对 RSA-2048/112 位的草案口径，RSA-3072、P-256、Ed25519 同等受限；联邦高价值资产更早——密钥建立须在 2030-12-31 前、数字签名须在 2031-12-31 前完成 PQC 化。</p>
<p>能做的是三件事：<strong>把资产盘清</strong>（算法、库版本、密钥寿命、数据寿命、能否远程升级五件事就够了）；<strong>按依赖顺序换</strong>（治理 → 混合 KEX → 内部签名双轨 → 公开证书链 → 根与固件 → 清退）；<strong>用混合 + 双签 + 回滚开关熬过过渡期</strong>。字节代价要提前入预算：全 PQC 握手约 13 KB，是经典的 8 倍。</p>
</div>

:::stats
弃用 / 禁用 | 2030 / 2035 | NIST IR 8547 定稿（2026-10-27），覆盖全部强度
联邦高价值资产 | 2030-12-31 | KEM 先到期，数字签名 2031-12-31
混合 KEX 代价 | +1,216 B | ClientHello key_share（X25519MLKEM768）
全 PQC 握手 | ≈ 13 KB | 经典约 1.6 KB；ML-DSA-44 证书链估算
:::

## 时限：三张时间表要对齐

迁移的第一件事不是选算法，而是确认**对谁、什么时候、按什么口径截止**。三套要求并行：NIST 的算法弃用表（IR 8547）、联邦高价值系统的合规截止日、国家安全系统的 CNSA 2.0。它们互不完全相同，取交集才是你的死线。

<figure>
<svg viewBox="0 0 700 300" role="img" aria-label="后量子迁移时间线：NIST IR 8547、联邦合规与 CNSA 2.0">
  <g font-size="8.6">
    <!-- 网格线 -->
    <line x1="150" y1="250" x2="680" y2="250" stroke="#e4e0da"/>
    <g stroke="#e6e2db" stroke-dasharray="2 3">
      <line x1="194.2" y1="44" x2="194.2" y2="250"/>
      <line x1="281.2" y1="44" x2="281.2" y2="250"/>
    </g>
    <g stroke-dasharray="3 3">
      <line x1="415" y1="40" x2="415" y2="250" stroke="#a8431f"/>
      <line x1="459.2" y1="40" x2="459.2" y2="250" stroke="#c98b6f"/>
      <line x1="547.5" y1="40" x2="547.5" y2="250" stroke="#16636e"/>
      <line x1="635.8" y1="40" x2="635.8" y2="250" stroke="#a8431f"/>
    </g>
    <g fill="#7b7671" font-size="8.6" text-anchor="middle" font-weight="650">
      <text x="415" y="22">2030</text>
      <text x="459.2" y="22">2031</text>
      <text x="547.5" y="22">2033</text>
      <text x="635.8" y="22">2035</text>
    </g>
    <text x="415" y="34" text-anchor="middle" fill="#a8431f" font-size="7.6">弃用起点</text>
    <text x="547.5" y="34" text-anchor="middle" fill="#16636e" font-size="7.6">CNSA 独用</text>
    <text x="635.8" y="34" text-anchor="middle" fill="#a8431f" font-size="7.6">禁用</text>

    <!-- 现在 -->
    <line x1="281.2" y1="40" x2="281.2" y2="250" stroke="#5b3fa8" stroke-width="1.4"/>
    <text x="281.2" y="268" text-anchor="middle" fill="#5b3fa8" font-size="8.2" font-weight="650">现在 2026-12</text>

    <!-- 行 1：IR 8547 -->
    <text x="140" y="64" text-anchor="end" fill="#454240" font-weight="650">NIST IR 8547</text>
    <text x="140" y="76" text-anchor="end" fill="#9a948d" font-size="7.8">全部脆弱公钥算法</text>
    <rect x="150" y="52" width="124.6" height="24" rx="4" fill="#e8f2f3" stroke="#c8e0e2"/>
    <text x="212.3" y="67" text-anchor="middle" fill="#16636e" font-size="8">FIPS 203/204/205 定稿</text>
    <rect x="274.6" y="52" width="140.4" height="24" rx="4" fill="#f1edf9" stroke="#d9cff0"/>
    <text x="344.8" y="67" text-anchor="middle" fill="#5b3fa8" font-size="8">过渡期（约 3.2 年）</text>
    <rect x="415" y="52" width="220.8" height="24" rx="4" fill="#fbeee8" stroke="#f0d8cc"/>
    <text x="525.4" y="67" text-anchor="middle" fill="#a8431f" font-size="8.2" font-weight="650">弃用 deprecated（2030 起）</text>
    <rect x="635.8" y="52" width="44.2" height="24" rx="4" fill="#f3cdb9" stroke="#d9a98f"/>
    <text x="657.9" y="67" text-anchor="middle" fill="#7d3a1c" font-size="7.4" font-weight="650">禁用</text>

    <!-- 行 2：联邦 -->
    <text x="140" y="122" text-anchor="end" fill="#454240" font-weight="650">联邦高价值资产</text>
    <text x="140" y="134" text-anchor="end" fill="#9a948d" font-size="7.8">密钥建立 / 数字签名</text>
    <rect x="281.2" y="110" width="133.8" height="24" rx="4" fill="#f1edf9" stroke="#d9cff0"/>
    <text x="348.1" y="125" text-anchor="middle" fill="#5b3fa8" font-size="8">KEM 迁移 ≤ 2030-12-31</text>
    <rect x="415" y="110" width="44.2" height="24" rx="4" fill="#fbeee8" stroke="#f0d8cc"/>
    <rect x="464" y="114" width="128" height="16" rx="3" fill="#fff" stroke="#f0d8cc"/>
    <text x="470" y="126" fill="#a8431f" font-size="7.8">← 签名 ≤ 2031-12-31</text>

    <!-- 行 3：CNSA 2.0 -->
    <text x="140" y="180" text-anchor="end" fill="#454240" font-weight="650">CNSA 2.0</text>
    <text x="140" y="192" text-anchor="end" fill="#9a948d" font-size="7.8">国家安全系统</text>
    <rect x="194.2" y="168" width="220.8" height="24" rx="4" fill="#e8f2f3" stroke="#c8e0e2"/>
    <text x="304.6" y="183" text-anchor="middle" fill="#16636e" font-size="8">2025 起新采购须支持</text>
    <rect x="415" y="168" width="132.5" height="24" rx="4" fill="#f1edf9" stroke="#d9cff0"/>
    <text x="481.2" y="183" text-anchor="middle" fill="#5b3fa8" font-size="8">2030 定制系统完成</text>
    <rect x="547.5" y="168" width="132.5" height="24" rx="4" fill="#e9f3ee" stroke="#cbe3d7"/>
    <text x="613.7" y="183" text-anchor="middle" fill="#1f6b4f" font-size="8">2033 起独用</text>

    <!-- 行 4：对称与哈希 -->
    <text x="140" y="232" text-anchor="end" fill="#454240" font-weight="650">对称与哈希</text>
    <text x="140" y="244" text-anchor="end" fill="#9a948d" font-size="7.8">不在替换范围</text>
    <rect x="150" y="220" width="530" height="20" rx="4" fill="#faf8f5" stroke="#e4e0da"/>
    <text x="415" y="234" text-anchor="middle" fill="#7b7671" font-size="8">AES / SHA / HMAC 不换算法：保持 ≥256 bit 密钥与 ≥128 bit 安全强度即可（Grover 只给平方级削弱）</text>

    <text x="14" y="286" fill="#9a948d" font-size="8">来源：NIST IR 8547（2026-10-27 定稿）、联邦高价值资产迁移要求、CNSA 2.0（2022-09）；横轴按真实年份线性绘制（2024–2036）。</text>
  </g>
</svg>
<figcaption>图 1　三张时间表：算法弃用（2030/2035）、联邦合规（KEM 2030 年底、签名 2031 年底）、CNSA 2.0（2025 起采购、2033 独用）。从「现在」到 2030 只剩约 3 年，而证书链与客户端矩阵的切换周期通常要 2–3 年——倒推立项就在 2026–2027。</figcaption>
</figure>

| 日期 / 窗口 | 依据 | 对象 | 要求 |
|:--|:--|:--|:--|
| 2022-09 起 | CNSA 2.0 | 国家安全系统 | 新采购规划向 PQC 套件过渡，2033 起独用 |
| 2026-10-27 | NIST IR 8547 定稿 | 所有量子脆弱的公钥算法 | 统一时间表生效；覆盖全部强度等级 |
| 2030-12-31 前 | 联邦高价值资产 | 高影响系统的密钥建立（KEM / KEX） | 完成向 PQC 的迁移 |
| 2030 后 | IR 8547 | RSA、DH、ECDSA、EdDSA、MQV | 弃用（deprecated），新系统不得引入 |
| 2031-12-31 前 | 联邦高价值资产 | 高影响系统的数字签名 | 完成向 PQC 的迁移 |
| 2033 起 | CNSA 2.0 | 国家安全系统 | 仅使用 CNSA 2.0 批准的算法套件 |
| 2035 后 | IR 8547 | 同上全部公钥算法 | 禁用（disallowed），不得继续使用 |

:::note 两个常见误读
**「2035 才截止，还早」**：2030 与 2035 之间不是宽限期，而是**弃用期**——2030 起联邦新采购与新系统就不得再引入脆弱算法；对机密性资产，「先收集后解密」让今天录走的流量在 2035 可解时依然敏感（见 §6）。

**「AES 也要换成 256 位才安全」**：对称与哈希不在 IR 8547 的强制替换范围；把密钥统一提到 256 bit 成本几乎为零，值得顺手做，但它不是迁移项目的主体，更不要因此推迟 KEX 混合。
:::

## 资产盘点：一张 CBOM 表要记什么

盘点不是列「用了哪些算法」，而是列**每一处密钥在保护什么、保护多久、坏了谁能换**。字段只有九个，但必须覆盖全部密码学依赖（含第三方 SDK 与采购设备里的）。

| 字段 | 记录内容 | 示例 | 为什么必须有 |
|:--|:--|:--|:--|
| 算法与参数 | 族、参数集、模式 | RSA-2048 PKCS#1 v1.5、ECDSA P-256、X25519 | 决定是否在 IR 8547 脆弱清单内 |
| 用途 | 密钥建立 / 签名 / 封装 / MAC / KDF | TLS 终止、代码签名、固件验签 | 决定迁移的优先级与截止日 |
| 库与版本 | 实现名 + 版本 + 是否硬件 | OpenSSL 3.0.13、Go 1.22、HSM 固件 x.y | 决定「能不能今天开混合」 |
| 密钥寿命 | 生成 → 轮换/销毁 | 根 CA 15 年、TLS 证书 90 天 | 到期轮换是免费迁移窗口 |
| 数据保护寿命 | 密钥保护的数据要保密多久 | 会话 10 分钟、医疗记录 30 年 | HNDL 优先级的唯一输入 |
| 验证方 / 依赖方 | 谁必须认这个签名或证书 | 浏览器、旧终端、合作方网关 | 决定能否单方面切 PQC |
| 位置与可升级性 | 配置 / 代码硬编码 / 只读固件 | Boot ROM 写死 RSA-2048 | 决定提前期：固件 3–5 年、软件 1–3 月 |
| 开关与回滚 | 是否有算法配置、能否一键回退 | 组顺序表、双签开关 | 没有回滚开关就不敢灰度 |
| 负责人 | 系统 owner + 密码学 owner | 平台组 / 安全组 | 无主资产默认不会迁 |

```bash
# 起点：把「看得见的三类」先扫出来（证书 / 私钥 / 库版本）
openssl version -a | head -2                                   # 库与构建时间
openssl s_client -connect example.com:443 -servername example.com -tls1_3 </dev/null 2>/dev/null \
  | openssl x509 -noout -text | grep -E "Public Key Algorithm|Signature Algorithm|Not After"
grep -RIl "BEGIN \(RSA \|EC \|\)PRIVATE KEY" /etc/ssl /opt/app 2>/dev/null | head   # 私钥落盘位置
# 清单化：每台主机/服务输出一行 用途|算法|库版本|证书到期|owner，汇总为 CBOM 初稿
```

:::warn 盘点最容易漏的四个角落
**① 离线与嵌入式**：预装证书的 IoT、工业网关、备份加密密钥、磁带/对象存储的归档加密——**不能远程升级的资产优先级反而最高**，因为提前期最长。

**② 验证侧**：只盘「我们签什么」不够，还要盘「我们信谁的签名」——供应链、支付网关、合作方 SDK 里的公钥固定（pinning）都会卡住切换。

**③ 硬编码**：算法名、曲线名、密钥长度写死在代码或配置模板里的地方；这类资产没有「算法敏捷性」，换算法等于改版本。

**④ 非 TLS 的长期机密**：数据库静态加密、备份加密、文档加密用的是长期 DEK——它们的寿命是**数据寿命**而不是会话寿命，HNDL 风险最高。
:::

## 迁移顺序：按依赖排，不按系统新旧排

同一套时间表下，不同的资产卡在不同的依赖上：TLS 密钥交换只依赖客户端与服务端两个端点；公开证书链依赖 CA、CT、OCSP 与浏览器信任库；固件依赖芯片与 3–5 年的硬件周期。所以正确的顺序是**按「今天能不能上线」和「提前期多长」交叉排序**。

<figure>
<svg viewBox="0 0 700 300" role="img" aria-label="后量子迁移依赖顺序图">
  <g font-size="8.4">
    <text x="14" y="22" fill="#7b7671" font-size="8.4">顺序读法：先能今天上线的（阶段 0–2），再依赖外部生态与硬件的（阶段 3–4），最后清退旧算法（阶段 5）。</text>

    <!-- 阶段 0 -->
    <rect x="16" y="42" width="200" height="76" rx="8" fill="#fff" stroke="#e4e0da"/>
    <rect x="16" y="42" width="200" height="22" rx="8" fill="#e9f3ee"/>
    <text x="26" y="57" font-size="9.6" font-weight="700" fill="#1f6b4f">阶段 0 · 治理与盘点</text>
    <text x="204" y="57" font-size="7.6" fill="#1f6b4f" text-anchor="end">0–3 月</text>
    <text x="26" y="80" fill="#454240">CBOM：算法 / 库版本 / 数据寿命</text>
    <text x="26" y="95" fill="#454240">算法可配置 + 双轨开关 + 回滚</text>
    <text x="26" y="110" fill="#7b7671" font-size="7.8">产出：清单 v1、owner、验收指标</text>

    <!-- 阶段 1 -->
    <rect x="250" y="42" width="200" height="76" rx="8" fill="#fff" stroke="#e4e0da"/>
    <rect x="250" y="42" width="200" height="22" rx="8" fill="#f1edf9"/>
    <text x="260" y="57" font-size="9.6" font-weight="700" fill="#5b3fa8">阶段 1 · 混合密钥交换</text>
    <text x="438" y="57" font-size="7.6" fill="#5b3fa8" text-anchor="end">1–6 月</text>
    <text x="260" y="80" fill="#454240">TLS / QUIC / SSH / IPsec 组顺序置前</text>
    <text x="260" y="95" fill="#454240">不改证书链：ClientHello +1,216 B</text>
    <text x="260" y="110" fill="#7b7671" font-size="7.8">先缓解 HNDL，今天就能上线</text>

    <!-- 阶段 2 -->
    <rect x="484" y="42" width="200" height="76" rx="8" fill="#fff" stroke="#e4e0da"/>
    <rect x="484" y="42" width="200" height="22" rx="8" fill="#f1edf9"/>
    <text x="494" y="57" font-size="9.6" font-weight="700" fill="#5b3fa8">阶段 2 · 内部签名双轨</text>
    <text x="672" y="57" font-size="7.6" fill="#5b3fa8" text-anchor="end">6–18 月</text>
    <text x="494" y="80" fill="#454240">mTLS、制品、内部令牌双签</text>
    <text x="494" y="95" fill="#454240">ML-DSA-44 + Ed25519，验证方两者都验</text>
    <text x="494" y="110" fill="#7b7671" font-size="7.8">不需要公开信任链，可自主推进</text>

    <!-- 箭头 0→1、1→2 -->
    <line x1="216" y1="80" x2="244" y2="80" stroke="#8f8899" stroke-width="1.4" marker-end="url(#ar)"/>
    <line x1="450" y1="80" x2="478" y2="80" stroke="#8f8899" stroke-width="1.4" marker-end="url(#ar)"/>
    <!-- 箭头 2→3 向下 -->
    <line x1="584" y1="118" x2="584" y2="168" stroke="#8f8899" stroke-width="1.4" marker-end="url(#ar)"/>
    <text x="592" y="146" font-size="7.6" fill="#9a948d">生态就绪后</text>

    <!-- 阶段 3 -->
    <rect x="484" y="174" width="200" height="76" rx="8" fill="#fff" stroke="#e4e0da"/>
    <rect x="484" y="174" width="200" height="22" rx="8" fill="#e8f2f3"/>
    <text x="494" y="189" font-size="9.6" font-weight="700" fill="#16636e">阶段 3 · 公开证书链</text>
    <text x="672" y="189" font-size="7.6" fill="#16636e" text-anchor="end">18–36 月</text>
    <text x="494" y="212" fill="#454240">CA/B Forum、CT、OCSP 就绪后签发</text>
    <text x="494" y="227" fill="#454240">混合证书 / 双证书；2026 试点、2027+ 放量</text>
    <text x="494" y="242" fill="#7b7671" font-size="7.8">自控内部 CA 可提前演练</text>

    <!-- 阶段 4 -->
    <rect x="250" y="174" width="200" height="76" rx="8" fill="#fff" stroke="#e4e0da"/>
    <rect x="250" y="174" width="200" height="22" rx="8" fill="#fbeee8"/>
    <text x="260" y="189" font-size="9.6" font-weight="700" fill="#a8431f">阶段 4 · 信任根与固件</text>
    <text x="438" y="189" font-size="7.6" fill="#a8431f" text-anchor="end">24–60 月</text>
    <text x="260" y="212" fill="#454240">HSM、安全芯片、Boot ROM 双验签</text>
    <text x="260" y="227" fill="#454240">根签名 SLH-DSA，设备签名 ML-DSA</text>
    <text x="260" y="242" fill="#7b7671" font-size="7.8">采购周期最长：立项必须最早</text>

    <!-- 阶段 5 -->
    <rect x="16" y="174" width="200" height="76" rx="8" fill="#fff" stroke="#e4e0da"/>
    <rect x="16" y="174" width="200" height="22" rx="8" fill="#faf8f5"/>
    <text x="26" y="189" font-size="9.6" font-weight="700" fill="#454240">阶段 5 · 旧算法清退</text>
    <text x="204" y="189" font-size="7.6" fill="#7b7671" text-anchor="end">2030–2035</text>
    <text x="26" y="212" fill="#454240">RSA-2048 / PKCS#1 v1.5 单签退场</text>
    <text x="26" y="227" fill="#454240">关闭降级到纯经典的通道</text>
    <text x="26" y="242" fill="#7b7671" font-size="7.8">归档审计证据与清退记录</text>

    <!-- 箭头 3→4、4→5 -->
    <line x1="484" y1="212" x2="456" y2="212" stroke="#8f8899" stroke-width="1.4" marker-end="url(#ar)"/>
    <line x1="250" y1="212" x2="222" y2="212" stroke="#8f8899" stroke-width="1.4" marker-end="url(#ar)"/>

    <!-- 底部贯穿带 -->
    <rect x="16" y="262" width="668" height="28" rx="6" fill="#faf8f5" stroke="#e4e0da"/>
    <text x="350" y="280" text-anchor="middle" fill="#454240" font-size="8.2">贯穿全程：CBOM 持续更新 · 算法注册表 · 灰度与回滚开关 · 监控（握手失败率 / 降级比例 / 延迟 / 证书链大小）</text>
  </g>
</svg>
<figcaption>图 2　迁移依赖顺序。阶段 1 与阶段 2 不依赖任何外部信任方，是唯二可以「本季度就做完」的；阶段 4 的硬件周期是 2–5 年，所以必须在阶段 0 就同步立项，不能等证书链就绪再启动。</figcaption>
</figure>

| 阶段 | 换什么 | 依赖谁 | 能否单方面上线 | 提前期 |
|:--|:--|:--|:--|:--|
| 0 治理与盘点 | 清单、算法注册表、回滚开关 | 自己 | 能 | 0–3 月 |
| 1 混合 KEX | TLS 1.3 组 `X25519MLKEM768`、QUIC、IPsec/SSH 混合 | 自控端点 + 客户端版本 | 能 | 1–6 月 |
| 2 内部签名双轨 | mTLS、CI 制品、内部令牌、服务间签名 | 自控 PKI 与验证方 | 能 | 6–18 月 |
| 3 公开证书链 | 公共 CA 的 ML-DSA 证书、CT 日志、OCSP | CA/B Forum、浏览器、CA | 否 | 18–36 月 |
| 4 信任根与固件 | HSM 固件、安全芯片、Boot ROM、设备签名 | 芯片厂、HSM 厂商 | 部分（新设备） | 24–60 月 |
| 5 清退 | 关闭经典单签与降级通道 | 全生态 | 否 | 2030–2035 |

:::note 为什么 KEX 永远是第一步
三个理由叠加：**① 风险最直接**——被动录包就能造成 HNDL 损失，不需要主动攻击；**② 改动面最小**——只改组协商顺序，不碰证书链，也不要求对方升级到 PQC 证书；**③ 生态已就绪**——Chrome/Edge 131、Firefox 132、Safari 26、OpenSSL 3.5、Go 1.24 均已默认启用 X25519MLKEM768（0x11EC）。
:::

## 混合与双签：过渡期的默认形态

过渡期没有「纯 PQC」这个选项，只有混合。**混合 = 两套独立算法各出一份结果，安全参数取两者中最强的那个**：一条混合 KEX 的共享秘密由 X25519 与 ML-KEM-768 拼接后进 HKDF，攻击者必须同时攻破两者（第 07 卷）；证书侧同理，双签或双证书让旧验证方校验经典签名、新验证方校验 PQC 签名。

| 方案 | 做法 | 验证方要求 | 字节代价 | 适用阶段 |
|:--|:--|:--|:--|:--|
| 混合 KEX | TLS 组 `X25519MLKEM768`，两端各出一半 | 服务端 + 客户端支持该组 | ClientHello +1,216 B，ServerHello +1,120 B | 现在（阶段 1） |
| 双签（dual-signed） | 同一内容签两遍：Ed25519 + ML-DSA-44，两个签名都附上 | 验证方过渡期验经典、就绪后两者都验 | 每份 +2,420 B 起 | 阶段 2（内部） |
| 双证书（dual-cert） | 服务端部署传统证书链 + PQC 证书链，按客户端能力选其一 | 客户端与 LB 支持双链选择 | 两条链并存，链路层 +2× 证书体积 | 阶段 3 |
| 混合签名证书（composite） | 一张证书里同时放两种公钥/签名，验证方必须同时验 | 依赖标准与 CA 支持 | 单链但证书本身约 4 KB 起 | 阶段 3 后期 |
| 纯 PQC | 只有 ML-DSA / ML-KEM | 全链路 New | 最大（约 13 KB 握手） | 2030 后 |

<figure>
<svg viewBox="0 0 700 268" role="img" aria-label="三种配置下的 TLS 1.3 握手字节对比">
  <g font-size="8.6">
    <!-- 图例 -->
    <g>
      <rect x="14" y="10" width="10" height="10" rx="2" fill="#16636e"/>
      <text x="28" y="19" fill="#454240">key_share（KEX）</text>
      <rect x="146" y="10" width="10" height="10" rx="2" fill="#5b3fa8"/>
      <text x="160" y="19" fill="#454240">证书链</text>
      <rect x="228" y="10" width="10" height="10" rx="2" fill="#a8431f"/>
      <text x="242" y="19" fill="#454240">CertificateVerify（签名）</text>
      <rect x="420" y="10" width="10" height="10" rx="2" fill="#c9c3bb"/>
      <text x="434" y="19" fill="#454240">其他握手消息</text>
    </g>
    <!-- 网格：x0=210, 33.5px/KB -->
    <g stroke="#efece7" stroke-dasharray="2 3">
      <line x1="277" y1="48" x2="277" y2="210"/><line x1="344" y1="48" x2="344" y2="210"/>
      <line x1="411" y1="48" x2="411" y2="210"/><line x1="478" y1="48" x2="478" y2="210"/>
      <line x1="545" y1="48" x2="545" y2="210"/><line x1="612" y1="48" x2="612" y2="210"/>
    </g>
    <g fill="#9a948d" font-size="8" text-anchor="middle">
      <text x="210" y="42">0</text><text x="277" y="42">2</text><text x="344" y="42">4</text>
      <text x="411" y="42">6</text><text x="478" y="42">8</text><text x="545" y="42">10</text>
      <text x="612" y="42">12 KB</text>
    </g>
    <line x1="210" y1="210" x2="680" y2="210" stroke="#e4e0da"/>
    <text x="672" y="34" fill="#9a948d" font-size="7.8" text-anchor="end">单次 1-RTT 握手双向字节（估算）</text>

    <!-- 行 A：经典 1.6 KB -->
    <text x="200" y="73" text-anchor="end" fill="#454240" font-weight="650">经典</text>
    <text x="200" y="85" text-anchor="end" fill="#9a948d" font-size="7.6">X25519 + P-256 链</text>
    <rect x="210" y="60" width="2" height="22" rx="1" fill="#16636e"/>
    <rect x="212" y="60" width="30.2" height="22" fill="#5b3fa8"/>
    <rect x="242.2" y="60" width="3.4" height="22" fill="#a8431f"/>
    <rect x="245.6" y="60" width="18.1" height="22" rx="3" fill="#c9c3bb"/>
    <text x="268" y="75" fill="#454240" font-size="8.4" font-weight="650">1.6 KB</text>

    <!-- 行 B：混合 KEX + P-256 链 3.8 KB -->
    <text x="200" y="121" text-anchor="end" fill="#454240" font-weight="650">混合 KEX</text>
    <text x="200" y="133" text-anchor="end" fill="#9a948d" font-size="7.6">+ P-256 链</text>
    <rect x="210" y="108" width="76.4" height="22" rx="2" fill="#16636e"/>
    <text x="248" y="123" text-anchor="middle" fill="#fff" font-size="7.8">2.3 KB</text>
    <rect x="286.4" y="108" width="30.2" height="22" fill="#5b3fa8"/>
    <rect x="316.6" y="108" width="3.4" height="22" fill="#a8431f"/>
    <rect x="320" y="108" width="18.1" height="22" rx="3" fill="#c9c3bb"/>
    <text x="343" y="123" fill="#454240" font-size="8.4" font-weight="650">3.8 KB</text>
    <text x="290" y="102" fill="#16636e" font-size="7.6">key_share +2.2 KB（ClientHello 1,216 B）</text>

    <!-- 行 C：混合 KEX + ML-DSA-44 链 13.2 KB -->
    <text x="200" y="169" text-anchor="end" fill="#454240" font-weight="650">全 PQC</text>
    <text x="200" y="181" text-anchor="end" fill="#9a948d" font-size="7.6">+ ML-DSA-44 链</text>
    <rect x="210" y="156" width="76.4" height="22" rx="2" fill="#16636e"/>
    <text x="248" y="171" text-anchor="middle" fill="#fff" font-size="7.8">2.3 KB</text>
    <rect x="286.4" y="156" width="267" height="22" fill="#5b3fa8"/>
    <text x="420" y="171" text-anchor="middle" fill="#fff" font-size="7.8">证书链 2 × 3,987 B = 8.0 KB</text>
    <rect x="553.4" y="156" width="82.1" height="22" fill="#a8431f"/>
    <text x="594.5" y="171" text-anchor="middle" fill="#fff" font-size="7.4">CertVerify 2.45 KB</text>
    <rect x="635.5" y="156" width="18.1" height="22" rx="3" fill="#c9c3bb"/>
    <text x="650" y="150" fill="#a8431f" font-size="8.4" font-weight="650" text-anchor="end">13.2 KB（+11.6 KB，约 8 倍）</text>

    <text x="14" y="230" fill="#7b7671" font-size="7.6">口径：证书取本机自签 DER 实测（P-256 391 B、ML-DSA-44 3,987 B）× 2 级链 + 约 200 B 扩展；CertificateVerify 含 2,420 B 签名与上下文。</text>
    <text x="14" y="244" fill="#7b7671" font-size="7.6">key_share 按 TLS 编码：X25519 32 B + ML-KEM-768 公钥 1,184 B（客户端）/ 密文 1,088 B（服务端）；未计 TCP/TLS 记录头。</text>
    <text x="14" y="258" fill="#9a948d" font-size="7.6">真实中间件对 &gt;4 KB ClientHello 的分片须实测；若链为 3 级 ML-DSA-65（签名 3,309 B），总字节可到 15–17 KB（业界「慢约 15%」的来源）。</text>
  </g>
</svg>
<figcaption>图 3　三种配置的单次握手字节估算：经典 1.6 KB、只换 KEX 3.8 KB、全 PQC 13.2 KB。真正放大的不是 key_share（+2.2 KB），而是证书链与 CertificateVerify 两个签名侧——所以「先换 KEX」几乎免费，换证书才要重做容量模型。</figcaption>
</figure>

:::warn 混合迁移的四个真实陷阱
**① 大 ClientHello 被中间件吃掉**：X25519MLKEM768 让 ClientHello 从约 300 B 涨到 1.5 KB 左右，加上扩展与会话票可能逼近 TCP 单个 MSS（1,460 B），部分负载均衡、防火墙、DSL 网关会因分片或直接丢弃导致握手失败或降级重试。上线前用生产同款 LB/防火墙做走廊测试，把组顺序做成可远程修改的配置。

**② 只验经典分量**：双签证书或双证书部署后，验证方若只验传统签名就视为通过，PQC 分量等于摆设。过渡期要显式记录「本次实际验证了哪几个签名」，并设好「何时强制两者都验」的日期。

**③ 降级无监控**：混合组协商失败会静默回退到经典组（安全但不再抗量子）。必须打点统计「实际协商组」占比；只看握手成功率看不出这类回退。

**④ 把 PQC 签名当普通哈希用**：ML-DSA 的签名尺寸（2,420–4,627 B）和预哈希/纯模式（pre-hash vs pure）会影响库 API 与存量协议；不要自行截断或复用签名，按 FIPS 204 的参数集与库封装调用。
:::

## 卡点：哪里会排队，提前期各多长

迁移的进度不取决于你做得多快，而取决于**最慢的那个依赖方**。下面六类卡点按提前期从短到长排列；它们有一个共同特征：都不是「算法问题」，而是采购、生态与流程问题。

| 卡点 | 典型现象 | 根因 | 提前期 | 应对 |
|:--|:--|:--|:--|:--|
| TLS 栈 / CDN / LB | 默认组没有 `X25519MLKEM768`，或大 ClientHello 被限 | 设备固件老、配置模板旧 | 1–3 月 | 升级 OpenSSL 3.5+/Go 1.24+；LB 与 CDN 先升级或放行 |
| 内部 CA / PKI | 不会签 ML-DSA 证书，模板与工具链不认新 OID | 旧 CA 软件、HSM 不支持 | 3–9 月 | 内部 CA 先行演练；先用双签/双证书 |
| 公共 CA / CT / OCSP | 截至 2025 年底无公开信任的后量子网站证书，早期证书预计 2026 出现、2027 后放量 | CA/B Forum  ballots、浏览器信任库、日志与吊销体系 | 18–36 月 | 只对自控两端先做；对外等生态，不阻塞内部 |
| HSM / 安全芯片 | 不支持 ML-DSA/ML-KEM，或槽位/吞吐不够，或固件签名容量受限 | 芯片与固件设计周期 2–5 年 | 24–60 月 | **现在发 RFQ**：要求 PQC 支持与性能指标；老 HSM 先只做对称密钥 |
| 固件 / 长寿命 IoT | Boot ROM 验签算法写死，无法远程升级 | 不可现场升级、认证周期长 | 24–60 月 | 下一代芯片选双验签 + 可更新信任根；用 SLH-DSA 作根签名 |
| 合规与审计口径 | 清单不全、证据不可审计、边界系统漏项 | 无 CBOM、无变更记录 | 1–6 月 | CBOM 纳入配置管理，审计口径与 IR 8547 逐条对齐 |

:::note 提前期的倒推
按 2030 年 KEM 截止倒推：**固件/HSM 类项目最晚 2027 年立项**（4 年周期），公开证书链在 2027–2028 年跟进，内部签名在 2027 年前完成双轨，混合 KEX 则在 2026–2027 年就应达到 100% 覆盖。任何一项晚于这个节奏，2030 年就只能靠「延期申请」而不是技术完成。
:::

## 容量与性能：先算账，再排期

PQC 的成本集中在**字节数**与**签名吞吐**两处。工程上把它们折算成容量指标即可：`额外带宽 = 签名/握手频次 × 每次新增字节`，`签名能力 = 节点数 × 单核 ops/s × 核数`。

| 场景 | 基线 | PQC 后 | 增量 | 影响判断 |
|:--|:--|:--|:--|:--|
| TLS 新建连接（每连接握手） | ≈ 1.6 KB | ≈ 13.2 KB（ML-DSA-44 链） | +11.6 KB | 1,000 次/秒新建连接 → +11.6 MB/s，带宽可见但可承担；握手 CPU 与延迟需压测 |
| 内部 mTLS（短连接多） | ≈ 1.5 KB | ≈ 12–13 KB | +10–12 KB | 服务网格东西向流量里，握手字节可能反超业务首包，优先长连接复用 |
| 代码/制品签名 | 64 B（Ed25519） | 2,420 B（ML-DSA-44） | +2.4 KB/份 | 制品数量级下可忽略；验签是瓶颈（约 5,247 ops/s） |
| 日志/审计逐条签名 | 64 B | 2,420 B | +2.4 KB/条 | 1 亿条/天 → +240 GB/天，**不可行**：改为 Merkle 树聚合 + 定期签名 |
| 链上交易（参照 secp256k1 64 B） | 64 B | 2,420–3,309 B | +2.4–3.3 KB/签 | 按区块 gas/大小上限重算，账户地址体系也要换（第 10 卷） |
| 固件镜像签名 | 64–256 B | 2.4–4.6 KB | 可忽略 | 引导链验签耗时与代码体积才是约束 |

本机签名侧实测（OpenSSL 3.5.2，单线程，`_build/bench_pqc.c`，2026-12-18）：

| 算法 | 签名 ops/s | 验签 ops/s | 单次签名耗时 | 签名尺寸 | 相对 ECDSA P-256 签名速度 |
|:--|--:|--:|:--|--:|:--|
| ECDSA P-256 | 31,358 | 11,785 | 0.03 ms | 71 B | 1×（基线） |
| Ed25519 | 18,918 | 7,157 | 0.05 ms | 64 B | 0.60× |
| RSA-2048 | 1,411 | 45,444 | 0.71 ms | 256 B | 0.045× |
| ML-DSA-44 | 1,187 | 5,247 | 0.84 ms | 2,420 B | 0.038×（慢约 26 倍） |
| ML-DSA-65 | 723 | 3,620 | 1.38 ms | 3,309 B | 0.023× |
| ML-DSA-87 | 632 | 2,471 | 1.58 ms | 4,627 B | 0.020× |
| SLH-DSA-128s | 1.9 | 2,134 | 526 ms | 7,856 B | 0.00006× |

:::warn 容量预算最容易漏的两项
**① 签名吞吐而不是验签**：TLS 服务端、令牌签发、批量签名系统都卡在私钥侧。ML-DSA-44 的 1,187 ops/s 与 RSA-2048 的 1,411 ops/s 同量级，远低于 ECDSA 的 31,358；对每秒数万签名的签发集群，这意味着要按 20–30 倍扩容或引入批量/池化。

**② 逐条签名改为聚合签名**：日志、审计、事件流这类「一条一个签名」的设计在 PQC 下字节与验签成本都不可接受；改成 Merkle 聚合 + 周期根签名（第 13、11 卷），把 2,420 B 摊到成千上万条记录上。
:::

## 先换什么：HNDL 优先级矩阵

「先收集、后解密」（Harvest Now, Decrypt Later）把机密性资产的优先级完全改写：**只要「数据保护寿命 + 迁移耗时 > 量子计算机可用时间」，这份数据今天就已经处于暴露状态**。签名只在未来才被伪造，可以按生态节奏走；机密性必须按数据寿命走。

<figure>
<svg viewBox="0 0 700 300" role="img" aria-label="HNDL 优先级矩阵：数据寿命 × 迁移难度">
  <g font-size="8.4">
    <text x="670" y="24" text-anchor="end" fill="#9a948d" font-size="8">数据保护寿命 →</text>
    <text x="20" y="140" fill="#9a948d" font-size="8" transform="rotate(-90 20 140)">迁移难度 →</text>

    <!-- 列头 -->
    <g fill="#454240" text-anchor="middle" font-size="8.6" font-weight="650">
      <text x="215" y="42">&lt; 1 年</text>
      <text x="345" y="42">1–5 年</text>
      <text x="475" y="42">5–15 年</text>
      <text x="605" y="42">&gt; 15 年</text>
    </g>
    <!-- 行标签 -->
    <g fill="#454240" text-anchor="end" font-size="8.8" font-weight="650">
      <text x="140" y="82">高</text>
      <text x="140" y="140">中</text>
      <text x="140" y="198">低</text>
    </g>

    <!-- 单元格底色 -->
    <rect x="150" y="50" width="130" height="58" fill="#f7f6f4"/>
    <rect x="280" y="50" width="130" height="58" fill="#f7f6f4"/>
    <rect x="410" y="50" width="130" height="58" fill="#fdf3ec"/>
    <rect x="540" y="50" width="130" height="58" fill="#fbeee8"/>
    <rect x="150" y="108" width="130" height="58" fill="#f7f6f4"/>
    <rect x="280" y="108" width="130" height="58" fill="#faf8f5"/>
    <rect x="410" y="108" width="130" height="58" fill="#fdf3ec"/>
    <rect x="540" y="108" width="130" height="58" fill="#fbeee8"/>
    <rect x="150" y="166" width="130" height="58" fill="#f7f6f4"/>
    <rect x="280" y="166" width="130" height="58" fill="#f7f6f4"/>
    <rect x="410" y="166" width="130" height="58" fill="#faf8f5"/>
    <rect x="540" y="166" width="130" height="58" fill="#fdf3ec"/>
    <!-- 高亮：右上角先立项 -->
    <rect x="541" y="51" width="128" height="56" fill="none" stroke="#5b3fa8" stroke-width="1.4" stroke-dasharray="4 3"/>

    <!-- 条目 -->
    <!-- 高难度 -->
    <rect x="556" y="62" width="114" height="22" rx="4" fill="#fff" stroke="#d9b8a8"/>
    <text x="613" y="77" text-anchor="middle" fill="#a8431f" font-weight="650">根密钥 / 固件签名</text>
    <text x="666" y="102" text-anchor="end" fill="#a8431f" font-size="7.4">立刻立项（周期 2–5 年）</text>

    <rect x="426" y="62" width="114" height="22" rx="4" fill="#fff" stroke="#e4e0da"/>
    <text x="483" y="77" text-anchor="middle" fill="#454240">IoT / 设备身份</text>

    <!-- 中难度 -->
    <rect x="556" y="120" width="114" height="22" rx="4" fill="#fff" stroke="#d9b8a8"/>
    <text x="613" y="135" text-anchor="middle" fill="#a8431f" font-weight="650">客户 PII / 医疗记录</text>
    <text x="666" y="160" text-anchor="end" fill="#a8431f" font-size="7.4">今天换 KEX + 归档加密</text>

    <rect x="426" y="120" width="114" height="22" rx="4" fill="#fff" stroke="#e4e0da"/>
    <text x="483" y="135" text-anchor="middle" fill="#454240">长期归档 / 备份</text>

    <rect x="296" y="120" width="114" height="22" rx="4" fill="#fff" stroke="#e4e0da"/>
    <text x="353" y="135" text-anchor="middle" fill="#454240">日志 / 审计存档</text>

    <!-- 低难度 -->
    <rect x="166" y="178" width="114" height="22" rx="4" fill="#fff" stroke="#e4e0da"/>
    <text x="223" y="193" text-anchor="middle" fill="#454240">会话流量 TLS/RPC</text>

    <rect x="296" y="178" width="114" height="22" rx="4" fill="#fff" stroke="#e4e0da"/>
    <text x="353" y="193" text-anchor="middle" fill="#454240">API / JWT 短期令牌</text>

    <rect x="426" y="178" width="114" height="22" rx="4" fill="#fff" stroke="#e4e0da"/>
    <text x="483" y="193" text-anchor="middle" fill="#454240">VPN / IPsec 长连接</text>

    <rect x="556" y="178" width="114" height="22" rx="4" fill="#fff" stroke="#d9b8a8"/>
    <text x="613" y="193" text-anchor="middle" fill="#a8431f">KMS 信封 / 归档密钥</text>

    <text x="14" y="248" fill="#7b7671" font-size="8">读法：横轴是数据要保密多久，纵轴是替换它要动多少东西。右上（寿命长 × 难度高）先立项排队，右列（寿命长 × 难度低）今天就换混合 KEX 与加密，左侧按常规节奏。</text>
    <text x="14" y="264" fill="#7b7671" font-size="8">暴露条件：数据保护寿命 + 迁移耗时 &gt; Q-Day（IR 8547 口径取 2030–2035）。今天的 TLS 流量用 X25519 或 ECDHE 协商，被录走后等 CRQC 成熟即可离线解出。</text>
    <text x="14" y="282" fill="#9a948d" font-size="7.8">注：类别按本系列 06/07/08/13 卷资产字段归纳；Q-Day 为量子计算机可实用破解 RSA/ECC 的时间点假设。</text>
  </g>
</svg>
<figcaption>图 4　HNDL 优先级矩阵：数据寿命 × 迁移难度。橙底表示长寿命机密，右列是「今天录走、将来可解」的直接暴露面；紫框的根密钥与固件签名寿命最长、迁移最慢，必须在 2026–2027 年就立项，而它们的优先级并不来自 HNDL，而来自验证链的长期有效性。</figcaption>
</figure>

:::warn HNDL 的两个边界
**不是所有流量都同样紧急**：会话类、短期令牌的价值窗口只有分钟到月，录走也无意义；身份信息、医疗记录、金融档案、密钥材料、长期归档的窗口是十年到几十年，这才是「今天就已经在泄露」的部分。这也是为什么 KEX 混合要优先覆盖**长连接与归档加密**，而不只是普通 HTTPS。

**HNDL 不适用于签名**：签名伪造需要未来的量子能力，今天录走的签名不会自动变危险。签名迁移的驱动力是「证书有效期 + 信任链生命周期」与合规死线，所以它的节奏可以比 KEX 慢半拍，但不能慢过 2031/2035 的截止日。
:::

## 演练、灰度与回滚

混合方案给了「任一安全」的数学保证，但**部署上的回滚开关必须在切换之前就存在**。没有回滚开关的 PQC 迁移，等于把全站可用性押在客户端的协商行为上。

| 监控指标 | 看什么 | 典型告警 | 回滚触发 |
|:--|:--|:--|:--|
| 协商组占比 | 实际协商到 `X25519MLKEM768` 的连接比例 | 低于灰度目标 5 个百分点 | 灰度过半失败即停推 |
| 握手失败率 | TLS handshake failure / 超时 | 高于基线 0.5%（按业务定） | 立即把混合组移出默认列表 |
| 握手延迟 p50 / p99 | 建连 RTT 与 CPU 时间 | p99 上升 > 20% | 检查大 ClientHello 分片与 LB |
| 证书链大小 / 大包重传 | 服务端发送字节、TCP 重传 | ClientHello/证书链分片丢弃 | 切回经典链或降级双证书 |
| 签名服务延迟 / 队列 | 签名 ops/s、排队长度 | 触达容量上限 70% | 扩容或改聚合签名 |

灰度节奏与开关设计：

1. **按客户端能力灰度**：先对已知支持混合组的客户端（Chrome/Edge 131+、OpenSSL 3.5+）开放，再逐步放开；服务端组顺序做成**可热更新的配置**，回滚不发版。
2. **阴影验证（shadow）**：双签/双证书阶段，新旧两个验证器并行跑，记录「若强制 PQC 校验会失败多少」；差异归零再切强制。
3. **回滚的不可逆点**：当 HSM 里生成 PQC 根密钥、且旧设备无法验证新链后，回滚只能回到「双轨并行」而不是「纯经典」。因此**双轨并行期至少覆盖一个设备生命周期**，并保留经典验证器的只读副本。

## 90 天 / 1 年 / 3 年清单

| 时间窗 | 里程碑 | 验收标准 / 证据 |
|:--|:--|:--|
| **90 天** | CBOM v0：盘点 TLS 终止点、代码/制品签名、内部 CA、HSM、固件验签 | 清单覆盖 100% 对外服务与 ≥90% 内部服务；每个条目有 owner、算法、库版本、数据寿命 |
| 90 天 | 升级密码库到支持 PQC 的版本（OpenSSL 3.5+ / Go 1.24+ / 对应 JVM 与 rustls） | 构建流水线产出库版本清单；无已知 Shor 脆弱项遗漏 |
| 90 天 | 混合 KEX 灰度 10%，含大 ClientHello 走廊测试 | 协商组占比、握手失败率、p99 延迟三张图；LB/防火墙放行记录 |
| 90 天 | 识别「数据寿命 > 2030」的资产清单并定级 | 长寿命机密资产列表 + HNDL 评估结论（第 7 节矩阵） |
| **1 年** | 自控 TLS 端点 100% 启用混合 KEX（含 CDN 回源与内网 mTLS） | 全量协商组占比 ≥ 目标；无降级到纯经典的意外路径 |
| 1 年 | 内部 CA 签发 ML-DSA 测试证书；内部签名双签试点（制品/令牌/mTLS） | 双签验证通过率、验证方就绪清单；回滚演练记录 |
| 1 年 | HSM / 安全芯片 RFQ 发出（要求 PQC 算法、性能、迁移路径） | 采购技术规格书 + 供应商答复；老 HSM 用途降级计划 |
| 1 年 | 容量模型更新：按 ML-DSA 尺寸重算带宽、存储、签名吞吐 | 容量报告：新建连接、日志聚合、签名池扩容方案 |
| **3 年** | 内部签名全面双轨，验证方全部强制验两组 | 内部系统审计记录；经典单签退出时间表 |
| 3 年 | 公开证书链试点（CA 就绪后小流量 ML-DSA 或混合证书） | 试点域名的链大小、握手成功率、CT 日志记录 |
| 3 年 | 固件/芯片下一代设计采用双验签与可更新信任根 | 芯片规格书条款；Boot ROM 验签方案评审通过 |
| 3 年 | 旧算法清退计划落表：RSA-2048/PKCS#1 v1.5 单签、纯经典降级通道关闭时间 | 清退台账，对齐 2030 / 2031 / 2035 三个截止日 |

## 结论

1. 时限是刚性的：NIST IR 8547（2026-10-27 定稿）把全部量子脆弱公钥算法列入 2030 弃用、2035 禁用；联邦高价值资产更早（KEM 2030-12-31、签名 2031-12-31）；对称与哈希只需维持 ≥256 bit 密钥与 ≥128 bit 强度，不换算法。
2. 顺序按依赖排而非按系统新旧：治理与 CBOM（0–3 月）→ 混合 KEX（1–6 月，今天可上线，ClientHello +1,216 B）→ 内部签名双轨（6–18 月）→ 公开证书链（18–36 月）→ 根与固件（24–60 月，须最早立项）→ 旧算法清退（2030–2035）。
3. 代价在字节与签名侧：全 PQC 单次握手约 13.2 KB（经典 1.6 KB，约 8 倍）；ML-DSA-44 签名 1,187 ops/s、2,420 B，签名吞吐比 ECDSA P-256 低约 26 倍；逐条签名改为 Merkle 聚合 + 周期根签名，长寿命机密资产按 HNDL 矩阵优先迁移。

**边界**：IR 8547、联邦合规截止日与 CNSA 2.0 时间线截至 2026-12 公开信息；全 PQC 握手字节为按本机自签证书 DER 实测（P-256 391 B、ML-DSA-44 3,987 B）与 TLS 1.3 编码规则的估算，未含真实中间件分片与抓包验证；CA/B Forum 公开 PQC 证书就绪时间与浏览器默认状态为公开报道汇总；签名吞吐为本机 C EVP 微基准（`_build/bench_pqc.c`，OpenSSL 3.5.2，单线程，含上下文初始化开销），未含 HSM 与硬件加速差异。

---

<div class="lede">
<div class="lh">下一卷 · 附录 A 实测数据台账与方法</div>
<p>全系列页面上的每个数字都来自同一份台账。附录 A 给出 73 条实测数据的指标、命令、口径与日期，以及复算方法、读数陷阱和历史值变更记录——任何一卷的数字都可按册复查。</p>
</div>
