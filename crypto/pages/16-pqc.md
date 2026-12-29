# 后量子算法：ML-KEM、ML-DSA、SLH-DSA

> 量子计算对密码学的威胁是不对称的：Shor 算法能在多项式时间分解大整数、解离散对数，直接废掉 RSA、DH、ECDSA、EdDSA；Grover 只给对称密码与哈希带来平方级加速，AES 与 SHA 加大位数即可。所以 PQC 迁移只需要换「公钥算法」，但换的代价在**字节数**与**新实现的成熟度**上。

<div class="lede">
<div class="lh">本卷速览</div>
<p>NIST 的标准已经齐了：<strong>FIPS 203 ML-KEM</strong>（密钥封装，基于模格 MLWE）、<strong>FIPS 204 ML-DSA</strong>（签名，Fiat–Shamir with aborts）、<strong>FIPS 205 SLH-DSA</strong>（无状态哈希签名，SPHINCS+ 衍生）。另有 2025 年选定的备选 KEM <strong>HQC</strong>（纠错码路线）在标准化中。</p>
<p>尺寸的代价必须记住：ML-KEM-768 公钥 1,184 B、密文 1,088 B；ML-DSA-44 签名 2,420 B、公钥 1,312 B（对比 Ed25519 签名 64 B）；SLH-DSA-128s 签名 7,856 B 且签名慢到 1.9 次/秒（本机实测）。速度方面本机 OpenSSL 3.5.2 的 ML-KEM-768 封装 19,698 ops/s、解封装 12,292 ops/s，与 X25519 的 25,421 ops/s 同量级——<strong>KEM 不慢，慢的是签名与体积</strong>。</p>
</div>

:::stats
ML-KEM-768 | 封装 19,698 ops/s | 解封装 12,292 ops/s，本机 OpenSSL 3.5.2
ML-DSA-44 | 签名 1,187 ops/s | 验签 5,247 ops/s；签名 2,420 B
SLH-DSA-128s | 签名 1.9 ops/s | 验签 2,134 ops/s；签名 7,856 B
ML-DSA-44 自签证书 | 3,987 B | 本机实测；P-256 为 391 B（约 10 倍）
:::

## 威胁边界：哪些要换，哪些不用换

| 原语 | 受 Shor 影响 | 受 Grover 影响 | 应对 | 优先级 |
|:--|:--|:--|:--|:--|
| RSA / DH / DSA | 是（多项式时间） | — | 换 ML-KEM / ML-DSA 或混合 | 最高（机密性数据有 HNDL 风险） |
| ECDSA / EdDSA / ECDH | 是（同上） | — | 换 ML-DSA / SLH-DSA / 混合 KEX | 最高 |
| AES-128 / AES-256 | 否 | 平方级（Grover 下强度减半） | 提到 AES-256 即可；TLS 仍用 128 也够（Grover 并行受限） | 低 |
| SHA-256 / SHA-3 | 否 | 碰撞安全从 128 位降到 64 位（Grover 对碰撞） | SHA-256 仍可用；长期归档可用 SHA-384/512 | 低 |
| 对称 MAC / HKDF | 否 | 平方级 | 保持 ≥256 bit 密钥 | 低 |

两个工程判断：

- **先换密钥交换，再换签名**：机密性面临「先收集、后解密」（Harvest Now, Decrypt Later）——今天录下的 TLS 流量，等量子计算机可用时再解。签名只影响未来（伪造），机密性影响过去与未来。
- **不要用 Grover 吓自己**：Grover 的平方加速需要相干并行且不能摊销，对 AES-128 的实际威胁远小于「减半」的字面理解；但把对称密钥统一提到 256 bit 成本几乎为零，值得做。

## ML-KEM（FIPS 203）：格上的密钥封装

ML-KEM 来自 Kyber，基于 **MLWE（Module Learning With Errors）**：给定格上的线性方程加小噪声，求解秘密在量子下仍困难。工程上不需要理解格约化证明，只需要理解 KEM 三步与「隐式拒绝」：

<figure>
<svg viewBox="0 0 700 256" role="img" aria-label="ML-KEM 的封装与隐式拒绝">
  <g font-size="9.1">
    <!-- KeyGen -->
    <rect x="14" y="26" width="196" height="104" rx="7" fill="#f1edf9" stroke="#d9cff0"/>
    <text x="112" y="46" text-anchor="middle" font-weight="650" fill="#5b3fa8">① KeyGen</text>
    <text x="28" y="64" fill="#6e6480">随机种子 → 矩阵 A、秘密 s/e</text>
    <text x="28" y="80" fill="#6e6480">公钥 ek = (t, A)　1,184 B</text>
    <text x="28" y="96" fill="#6e6480">私钥 dk（含 ek 与 s）</text>
    <text x="28" y="116" font-size="8.2" fill="#9a948d">768 参数：k=3, η1=2, du=10, dv=4</text>

    <path d="M210 78 L234 78" stroke="#8f8899" marker-end="url(#ar)"/>
    <!-- Encaps -->
    <rect x="236" y="26" width="196" height="104" rx="7" fill="#e8f2f3" stroke="#c8e0e2"/>
    <text x="334" y="46" text-anchor="middle" font-weight="650" fill="#16636e">② Encaps(ek)</text>
    <text x="250" y="64" fill="#55757a">取随机 m（32 B）</text>
    <text x="250" y="80" fill="#55757a">ct = Encrypt(ek, m)　1,088 B</text>
    <text x="250" y="96" fill="#55757a">共享密钥 K = KDF(m, H(ct))　32 B</text>
    <text x="250" y="116" font-size="8.2" fill="#9a948d">输出 (ct, K)；K 即对称会话密钥</text>

    <path d="M432 78 L456 78" stroke="#8f8899" marker-end="url(#ar)"/>
    <!-- Decaps -->
    <rect x="458" y="26" width="228" height="104" rx="7" fill="#e9f3ee" stroke="#cbe3d7"/>
    <text x="572" y="46" text-anchor="middle" font-weight="650" fill="#1f6b4f">③ Decaps(dk, ct)</text>
    <text x="472" y="64" fill="#4d6058">解密得 m'，重加密校验 ct 一致</text>
    <text x="472" y="80" fill="#4d6058">成功 → K = KDF(m', H(ct))</text>
    <text x="472" y="96" fill="#a8431f">失败 → 不报错，返回伪随机 K̄</text>
    <text x="472" y="116" font-size="8.2" fill="#a8431f" font-weight="600">隐式拒绝：攻击者无法把解封装当预言机</text>

    <!-- 流程条 -->
    <line x1="14" y1="150" x2="686" y2="150" stroke="#efece7"/>
    <text x="14" y="170" font-size="9" font-weight="650" fill="#1c1b1a">为什么「隐式拒绝」是安全关键（Fujisaki–Okamoto 变换）</text>
    <text x="14" y="187" font-size="8.6" fill="#7b7671">若解封装失败显式报错或返回不同错误码，攻击者可用选择密文（CCA）反复探测私钥信息（反应攻击）。ML-KEM 规定失败时返回一个伪随机密钥，</text>
    <text x="14" y="202" font-size="8.6" fill="#7b7671">调用方拿到 K̄ 后在 AEAD 解密时自然失败——错误被推迟到认证标签，不泄露失败原因。</text>
    <text x="14" y="222" font-size="8.6" fill="#7b7671">工程注意：实现必须恒定时间；解封装失败别打日志区分（第 03、05 卷同源原则）；密钥与密文按字节数组整体校验长度，不接受截断。</text>
    <text x="14" y="242" font-size="8.6" fill="#9a948d">本机 OpenSSL 3.5.2 已内置 ML-KEM-512/768/1024 与混合组 X25519MLKEM768（`openssl list -kem-algorithms`）。</text>
  </g>
</svg>
<figcaption>图 1　ML-KEM 三步与隐式拒绝。KEM 只负责「双方得到同一把 32 字节共享密钥」，不直接加密消息——之后仍交给 AES-GCM / ChaCha20 等 AEAD（第 03 卷）。隐式拒绝是 ML-KEM 抗选择密文攻击的核心设计，实现或封装时不可绕过。</figcaption>
</figure>

| 参数集 | 安全类别 | 公钥 ek | 密文 ct | 私钥 dk | 本机封装 ops/s | 本机解封装 ops/s |
|:--|:--|--:|--:|--:|--:|--:|
| ML-KEM-512 | 1（≈AES-128） | 800 B | 768 B | 1,632 B | 29,714 | 17,709 |
| ML-KEM-768（默认） | 3（≈AES-192） | 1,184 B | 1,088 B | 2,400 B | 19,698 | 12,292 |
| ML-KEM-1024 | 5（≈AES-256） | 1,568 B | 1,568 B | 3,168 B | 13,086 | 9,116 |

ML-KEM-768 是 TLS 混合组 `X25519MLKEM768` 使用的参数集（公钥 1,184 B + X25519 32 B = key_share 1,216 B，见第 07 卷）。

## ML-DSA（FIPS 204）：格上的签名

ML-DSA 来自 Dilithium，安全性基于 MLWE 与 MSIS。签名算法核心是 **Fiat–Shamir with aborts**：先采样掩码向量 y、算承诺 w、哈希挑战 c、算响应 z；如果 z 的范数越界或某些系数「泄露信息」，**整个签名作废并重试**。所以「签名慢」不完全是运算慢，而是有概率要重来几次。论文与规范保证不接受拒绝采样出偏差输出。

| 参数集 | 安全类别 | 公钥 pk | 私钥 sk | 签名 | 本机签名 ops/s | 本机验签 ops/s |
|:--|:--|--:|--:|--:|--:|--:|
| ML-DSA-44 | 2 | 1,312 B | 2,560 B | 2,420 B | 1,187 | 5,247 |
| ML-DSA-65（推荐默认） | 3 | 1,952 B | 4,032 B | 3,309 B | 723 | 3,620 |
| ML-DSA-87 | 5 | 2,592 B | 4,896 B | 4,627 B | 632 | 2,471 |

FIPS 204 允许随机化（hedged）与确定性两种签名模式；**推荐默认启用 hedged**（额外混合新鲜随机数），避免确定性签名在故障注入/实现缺陷下的灾难。ML-DSA 的签名速度约为 ECDSA P-256（31,358 ops/s）的 1/26，验签约为 1/2；这是可接受的证书与代码签名代价，但高吞吐日志签名需要重新做容量规划。

## SLH-DSA（FIPS 205）：哈希签名，安全但巨大

SLH-DSA 来自 SPHINCS+，只用哈希函数构造（WOTS+ 一次性签名 + FORS 少量多次 + 超树），安全性依赖哈希的碰撞/第二原像强度，数学假设最「保守」，也最大最慢：

| 参数集 | 类别 | 公钥 | 签名 | 本机签名 ops/s | 本机验签 ops/s | 定位 |
|:--|:--|--:|--:|--:|--:|:--|
| SLH-DSA-SHA2-128s | 1 | 32 B | 7,856 B | 1.9（约 526 ms/次） | 2,134 | 极少数签名 + 长寿命信任根（固件、CA 根、代码签名备份） |
| SLH-DSA-SHA2-128f | 1 | 32 B | 17,088 B | 41.0 | 638 | 需要快签但可接受 17 KB |
| SLH-DSA-SHA2-256s | 3 | 48 B | 29,792 B | 1.0（约 1 s/次） | 820 | 最高安全等级的长周期归档签名 |

**选型建议**：SLH-DSA 不要用于 TLS 握手、API 令牌、链上交易；用于「签名次数少、验证方众多、标准/算法越保守越好」的场景（例如根 CA 自签、设备固件签名、长期归档）。有状态的哈希签名（LMS/XMSS，NIST SP 800-208）状态管理易错，不适合多副本环境。

<figure>
<svg viewBox="0 0 700 300" role="img" aria-label="签名与公钥尺寸对比（对数刻度）">
  <g font-size="8.8">
    <text x="14" y="16" font-size="9.4" fill="#9a948d">字节数　签名（实心）与公钥（描边）　对数刻度　1 B – 100 KB</text>
    <!-- log10 scale: 1B→0, 100kB→5 ; x=150 + log10(v)*104 -->
    <g stroke="#efece7" stroke-dasharray="2 3">
      <line x1="150" y1="26" x2="150" y2="264"/><line x1="254" y1="26" x2="254" y2="264"/><line x1="358" y1="26" x2="358" y2="264"/>
      <line x1="462" y1="26" x2="462" y2="264"/><line x1="566" y1="26" x2="566" y2="264"/><line x1="670" y1="26" x2="670" y2="264"/>
    </g>
    <g fill="#9a948d" font-size="8" text-anchor="middle">
      <text x="150" y="278">1 B</text><text x="254" y="278">10 B</text><text x="358" y="278">100 B</text>
      <text x="462" y="278">1 KB</text><text x="566" y="278">10 KB</text><text x="670" y="278">100 KB</text>
    </g>

    <!-- rows: 每行 26px，签名与公钥上下两条小条 -->
    <!-- Ed25519 sig 64 pk 32 -->
    <text x="140" y="44" text-anchor="end" fill="#454240">Ed25519</text>
    <rect x="150" y="34" width="470.5" height="8" rx="1.5" fill="#1f6b4f" opacity="0.85"/>
    <text x="626" y="41" font-size="7.6" fill="#1f6b4f">sig 64 B</text>
    <rect x="150" y="44" width="392" height="5" rx="1" fill="none" stroke="#1f6b4f"/>
    <text x="548" y="49" font-size="7.6" fill="#1f6b4f">pk 32 B</text>

    <!-- ECDSA P-256 sig 64 pk 65 -->
    <text x="140" y="70" text-anchor="end" fill="#454240">ECDSA P-256</text>
    <rect x="150" y="60" width="470.5" height="8" rx="1.5" fill="#16636e" opacity="0.85"/>
    <text x="626" y="67" font-size="7.6" fill="#16636e">sig 64 B</text>
    <rect x="150" y="70" width="471.6" height="5" rx="1" fill="none" stroke="#16636e"/>
    <text x="628" y="75" font-size="7.6" fill="#16636e">pk 65 B</text>

    <!-- RSA-2048 sig 256 pk 294 -->
    <text x="140" y="96" text-anchor="end" fill="#454240">RSA-2048</text>
    <rect x="150" y="86" width="565.4" height="8" rx="1.5" fill="#a8431f" opacity="0.85"/>
    <text x="558" y="93" font-size="7.6" fill="#fff" text-anchor="end">sig 256 B</text>
    <rect x="150" y="96" width="571.2" height="5" rx="1" fill="none" stroke="#a8431f"/>
    <text x="640" y="101" font-size="7.6" fill="#a8431f">pk 294 B</text>

    <!-- ML-DSA-44 sig 2420 pk 1312 -->
    <text x="140" y="122" text-anchor="end" fill="#454240">ML-DSA-44</text>
    <rect x="150" y="112" width="646.3" height="8" rx="1.5" fill="#5b3fa8"/>
    <text x="630" y="119" font-size="7.6" fill="#fff" text-anchor="end">sig 2,420 B</text>
    <rect x="150" y="122" width="477.7" height="5" rx="1" fill="none" stroke="#5b3fa8"/>
    <text x="634" y="127" font-size="7.6" fill="#5b3fa8">pk 1,312 B</text>

    <!-- ML-DSA-65 sig 3309 pk 1952 -->
    <text x="140" y="148" text-anchor="end" fill="#454240">ML-DSA-65</text>
    <rect x="150" y="138" width="662" height="8" rx="1.5" fill="#5b3fa8"/>
    <text x="646" y="145" font-size="7.6" fill="#fff" text-anchor="end">sig 3,309 B</text>
    <rect x="150" y="148" width="494" height="5" rx="1" fill="none" stroke="#5b3fa8"/>
    <text x="650" y="153" font-size="7.6" fill="#5b3fa8">pk 1,952 B</text>

    <!-- SLH-128s sig 7856 -->
    <text x="140" y="174" text-anchor="end" fill="#454240">SLH-DSA-128s</text>
    <rect x="150" y="164" width="670" height="8" rx="1.5" fill="#a8431f"/>
    <text x="654" y="171" font-size="7.6" fill="#fff" text-anchor="end">sig 7,856 B</text>
    <rect x="150" y="174" width="306.3" height="5" rx="1" fill="none" stroke="#a8431f"/>
    <text x="462" y="179" font-size="7.6" fill="#a8431f">pk 32 B</text>

    <!-- SLH-128f sig 17088 -->
    <text x="140" y="200" text-anchor="end" fill="#454240">SLH-DSA-128f</text>
    <rect x="150" y="190" width="676" height="8" rx="1.5" fill="#a8431f"/>
    <text x="660" y="197" font-size="7.6" fill="#fff" text-anchor="end">sig 17,088 B</text>
    <rect x="150" y="200" width="306.3" height="5" rx="1" fill="none" stroke="#a8431f"/>
    <text x="462" y="205" font-size="7.6" fill="#a8431f">pk 32 B</text>

    <text x="14" y="292" font-size="8.4" fill="#9a948d">图中 Ed25519/ECDSA 签名取 64 B；ML-KEM 未画（密文 768–1,568 B）。尺寸出自 FIPS 203/204/205，条形长度按 log10 比例绘制，超出 100 KB 的未画。</text>
  </g>
</svg>
<figcaption>图 2　签名与公钥尺寸（对数刻度）。PQC 的签名从 64 B 涨到 2.4–17 KB（30–270 倍）；公钥从 32–65 B 涨到 1.3–2 KB。对 TLS 而言，证书链字节成为主要成本；对链上交易与日志系统，签名体积直接改变区块大小与存储。</figcaption>
</figure>

## 本机实测：谁快谁慢

<figure>
<svg viewBox="0 0 700 268" role="img" aria-label="签名吞吐实测对比（对数刻度）">
  <g font-size="8.8">
    <text x="14" y="16" font-size="9.4" fill="#9a948d">ops/s　签名（含验签标注）　对数刻度　本机单线程　2026-12-05 / 12-18</text>
    <g stroke="#efece7" stroke-dasharray="2 3">
      <line x1="176" y1="26" x2="176" y2="234"/><line x1="276" y1="26" x2="276" y2="234"/>
      <line x1="376" y1="26" x2="376" y2="234"/><line x1="476" y1="26" x2="476" y2="234"/>
      <line x1="576" y1="26" x2="576" y2="234"/><line x1="670" y1="26" x2="670" y2="234"/>
    </g>
    <g fill="#9a948d" font-size="7.8" text-anchor="middle">
      <text x="176" y="248">1</text><text x="276" y="248">10</text><text x="376" y="248">100</text>
      <text x="476" y="248">1K</text><text x="576" y="248">10K</text><text x="670" y="248">100K</text>
    </g>

    <!-- x = 176 + log10(v)*99 -->
    <text x="166" y="42" text-anchor="end" fill="#454240">ECDSA P-256</text>
    <rect x="176" y="32" width="445" height="13" rx="2" fill="#16636e"/><text x="530" y="43" font-size="8.2" fill="#16636e">31,358（验签 11,785）</text>
    <text x="166" y="66" text-anchor="end" fill="#454240">Ed25519</text>
    <rect x="176" y="56" width="423.7" height="13" rx="2" fill="#1f6b4f"/><text x="509" y="67" font-size="8.2" fill="#1f6b4f">18,918（验签 7,157）</text>
    <text x="166" y="90" text-anchor="end" fill="#454240">RSA-2048</text>
    <rect x="176" y="80" width="312.5" height="13" rx="2" fill="#a8431f"/><text x="398" y="91" font-size="8.2" fill="#a8431f">1,411（验签 45,444）</text>
    <text x="166" y="114" text-anchor="end" fill="#454240">ML-DSA-44</text>
    <rect x="176" y="104" width="305.4" height="13" rx="2" fill="#5b3fa8"/><text x="391" y="115" font-size="8.2" fill="#5b3fa8">1,187（验签 5,247）</text>
    <text x="166" y="138" text-anchor="end" fill="#454240">ML-DSA-65</text>
    <rect x="176" y="128" width="284.1" height="13" rx="2" fill="#5b3fa8"/><text x="370" y="139" font-size="8.2" fill="#5b3fa8">723（验签 3,620）</text>
    <text x="166" y="162" text-anchor="end" fill="#454240">ML-DSA-87</text>
    <rect x="176" y="152" width="274.1" height="13" rx="2" fill="#5b3fa8"/><text x="360" y="163" font-size="8.2" fill="#5b3fa8">632（验签 2,471）</text>
    <text x="166" y="186" text-anchor="end" fill="#454240">SLH-DSA-128f</text>
    <rect x="176" y="176" width="163.1" height="13" rx="2" fill="#a8431f"/><text x="250" y="187" font-size="8.2" fill="#a8431f">41.0（验签 638）</text>
    <text x="166" y="210" text-anchor="end" fill="#454240">SLH-DSA-128s</text>
    <rect x="176" y="200" width="27.5" height="13" rx="2" fill="#a8431f"/><text x="212" y="211" font-size="8.2" fill="#a8431f">1.9（约 526 ms/次；验签 2,134）</text>

    <text x="14" y="264" font-size="8.4" fill="#9a948d">签名类：ECDSA/Ed25519/RSA 来自 openssl speed（2026-12-05）；PQC 来自 C EVP 微基准 _build/bench_pqc.c（2026-12-18，含上下文创建开销）。</text>
  </g>
</svg>
<figcaption>图 3　签名吞吐实测（对数刻度）。ML-DSA-44 签名 1,187 ops/s（约 0.84 ms）已接近 RSA-2048 的 1,411 ops/s，但对 ECDSA/Ed25519 慢 16–26 倍；SLH-DSA-128s 每次签名约 526 ms，只适合极低频的根签名。</figcaption>
</figure>

## 工程陷阱与落地

- **尺寸预算**：TLS 证书链从 ~1.5 KB 涨到 15–17 KB（全 ML-DSA 链），跨 RTT 分片、握手延迟与 CDN 缓存都要重做容量评估（第 17 卷）。
- **不要自己实现**：用 OpenSSL 3.5+、liboqs、BoringSSL、Go/Rust 标准库封装；验证恒定时间与解封装隐式拒绝；关注侧信道与故障注入（签名随机化 hedged 对抗部分故障攻击）。
- **混合优先**：迁移期所有协议都用「传统 + PQC」混合（X25519MLKEM768、ML-DSA 与传统证书双签），任一被攻破都不降级到零。
- **本机命令**（OpenSSL 3.5.2）：

```bash
openssl list -kem-algorithms | grep -i ml-kem          # ML-KEM-512/768/1024、X25519MLKEM768
openssl list -signature-algorithms | grep -i -E "ml-dsa|slh-dsa"
openssl genpkey -algorithm ML-KEM-768 -out mlkem768.key  # 注意：openssl speed 不支持这些算法
# 自签 ML-DSA 证书（本机测 DER 3,987 B）：
openssl genpkey -algorithm ML-DSA-44 -out mldsa44.key
openssl req -new -x509 -key mldsa44.key -subj "/CN=example.test" -days 30 -out mldsa44.pem
openssl x509 -in mldsa44.pem -outform der | wc -c
```

## 工程清单

:::cards
先换 KEX | TLS 服务端组把 X25519MLKEM768 放最前（OpenSSL 3.5+ 默认）；不需要等证书，立刻缓解 HNDL。
签名选型 | 通用签名 ML-DSA-65（3,309 B / 723 ops/s）；生态兼容或最小体积选 ML-DSA-44（2,420 B）；根签名/长周期选 SLH-DSA-128s（7,856 B，约 526 ms/次）。
对称与哈希不加急 | AES-256 可用；SHA-256 足够，长期归档改 SHA-384/512；不要因为 PQC 把 AES 换掉造成性能回退。
尺寸与性能预算 | TLS 证书链、日志/交易签名体积、HSM 签名吞吐都要按 2.4–4.6 KB 与 700–1,200 ops/s 重新规划。
实现合规 | 只用 FIPS 203/204/205 已定稿参数；hedged ML-DSA 默认；解封装隐式拒绝与恒定时间；SBOM 登记算法与库版本。
混合与双签 | 过渡期：传统 + PQC 双证书/混合 KEX；验证端同时支持两套；拒绝降级到纯传统。
备选与多样化 | 关注 HQC（2025 选定，码基路线）标准化；不把鸡蛋全放 ML-KEM 一个数学假设上。
:::

## 结论

1. 量子威胁只强制替换公钥算法（RSA/DH/ECDSA/EdDSA）；AES/SHA 只需保持 ≥256 bit 密钥，Grover 不是同等威胁；优先换密钥交换以对抗「先收集后解密」。
2. 本机实测（OpenSSL 3.5.2，2026-12-18）：ML-KEM-768 封装 19,698 / 解封装 12,292 ops/s，与 X25519（25,421 ops/s）同量级；ML-DSA-44 签名 1,187 / 验签 5,247 ops/s，签名 2,420 B；SLH-DSA-128s 签名 1.9 ops/s、7,856 B。
3. 代价集中在体积与签名：ML-DSA-44 自签证书 3,987 B（P-256 391 B），全 PQC 链每连接多 15–17 KB；SLH-DSA 只用于低频根签名；迁移走混合 + 双签路线。

**边界**：PQC 性能为本机 C EVP 微基准（_build/bench_pqc.c，OpenSSL 3.5.2，含每次 EVP_MD_CTX 创建开销；ML-KEM 为同进程循环），与 `openssl speed` 的 2026-12-05 传统算法数据见附录 A；算法尺寸与安全类别引 FIPS 203/204/205 定稿；HQC 选型为 2025-03 NIST 公告，标准状态写稿时核实。

---

<div class="lede">
<div class="lh">下一卷 · 17 后量子迁移实战</div>
<p>算法标准已齐，时限已定（2030 弃用 / 2035 禁用）。最后一卷讲工程：怎么盘点资产、按什么顺序换、卡在 HSM 与固件哪里、如何混合与回滚，以及一份可以直接执行的 90 天 / 1 年 / 3 年清单。</p>
</div>
