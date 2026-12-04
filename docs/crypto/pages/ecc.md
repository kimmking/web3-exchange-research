# 椭圆曲线 · ECDSA · EdDSA

> 同样 128 位安全强度，RSA 要 3072 位密钥、256 字节签名；椭圆曲线只要 256 位密钥、64 字节签名。这不是压缩技巧，而是换了底层难题：从「分解大整数」换成「求椭圆曲线上离散对数」。代价是几何直觉更难，以及一个致命细节——签名时用的随机数只要重复一次，私钥当场泄露。

<div class="lede">
<div class="lh">本页速览</div>
<p>椭圆曲线密码的全部内容可以概括为三件事：定义一个点群、用标量乘法制造单向性、用签名方程证明私钥持有。ECC 本身不「加密」，它提供的是密钥交换（ECDH）和签名（ECDSA/EdDSA）两种能力。</p>
<p>本页先讲几何与代数，再拆 ECDSA 的签名方程，然后用两页篇幅讲 nonce 复用如何把私钥算出来——这是过去十五年造成真实资金损失最多的密码学漏洞，比特币、PS3、以太坊靓号钱包都栽在同一处。</p>
</div>

:::stats
P-256 公钥 | 64 B | 未压缩 65 B，压缩 33 B
P-256 签名 | 70–72 B | DER 编码，比 RSA-2048 小 72%
Ed25519 签名 | 64 B | 定长，RFC 8032，无 DER 解析歧义
同等强度密钥 | 1/12 | 128 位强度下 ECC 256 位 vs RSA 3072 位
:::

## 曲线上的点，构成一个群

椭圆曲线在有限域上定义为满足 `y² = x³ + ax + b (mod p)` 的所有点，外加一个「无穷远点」作为单位元。这些点可以做加法，并且满足封闭性、结合律、有单位元、有逆元——四条群公理。密码学用的曲线还要满足：点数是接近 p 的大素数倍（cofactor 小），且嵌入度足够大以抵抗配对攻击。

<figure>
<svg viewBox="0 0 700 350" role="img" aria-label="椭圆曲线点加几何">
  <g font-size="11">
    <!-- 坐标轴 -->
    <line x1="60" y1="200" x2="380" y2="200" stroke="#e4e0da"/>
    <line x1="207" y1="24" x2="207" y2="300" stroke="#e4e0da"/>
    <text x="374" y="196" font-size="9.5" fill="#9a948d" text-anchor="end">x</text>
    <text x="211" y="34" font-size="9.5" fill="#9a948d">y</text>

    <!-- 曲线 y^2 = x^3 - 3x + 3 -->
    <path d="M78.5 200 L84.6 150 L90.8 132.2 L96.9 119.9 L109.2 103.8 L121.5 94.5 L133.8 89.7 L146.2 88.2 L158.5 89.5 L170.8 93 L183.1 98.3 L195.4 105.3 L207.7 113.4 L220 122.4 L232.3 131.8 L244.6 140.5 L256.9 147.3 L269.2 150 L281.5 146.9 L293.8 137.9 L306.1 124.3 L318.4 107.4 L330.8 88.2 L343.1 67.3 L355.4 44.9 L361.5 33.3" fill="none" stroke="#5b3fa8" stroke-width="1.5"/>
    <path d="M78.5 200 L84.6 250 L90.8 267.8 L96.9 280.1 L109.2 296.2 L121.5 305.5 L133.8 310.3 L146.2 311.8 L158.5 310.5 L170.8 307 L183.1 301.7 L195.4 294.7 L207.7 286.6 L220 277.6 L232.3 268.2 L244.6 259.5 L256.9 252.7 L269.2 250 L281.5 253.1 L293.8 262.1 L306.1 275.7 L318.4 292.6 L330.8 311.8 L343.1 332.7 L355.4 355.1 L361.5 366.7" fill="none" stroke="#5b3fa8" stroke-width="1.5"/>

    <!-- 割线 P->Q-->
    <line x1="146.2" y1="88.2" x2="269.2" y2="150" stroke="#a8431f" stroke-width="1.2"/>
    <line x1="269.2" y1="150" x2="231.2" y2="130.9" stroke="#a8431f" stroke-width="1.2"/>
    <line x1="231.2" y1="130.9" x2="231.2" y2="269.1" stroke="#a8431f" stroke-width="1" stroke-dasharray="3 3"/>

    <!-- 点 -->
    <circle cx="146.2" cy="88.2" r="4" fill="#5b3fa8"/>
    <text x="136" y="80" font-size="10.5" font-weight="700" fill="#5b3fa8">P</text>
    <circle cx="269.2" cy="150" r="4" fill="#5b3fa8"/>
    <text x="278" y="146" font-size="10.5" font-weight="700" fill="#5b3fa8">Q</text>
    <circle cx="231.2" cy="130.9" r="3.5" fill="#fff" stroke="#a8431f" stroke-width="1.4"/>
    <text x="238" y="126" font-size="10" fill="#a8431f">−R</text>
    <circle cx="231.2" cy="269.1" r="4" fill="#a8431f"/>
    <text x="238" y="282" font-size="10.5" font-weight="700" fill="#a8431f">R = P + Q</text>

    <!-- 右侧说明 -->
    <line x1="404" y1="30" x2="404" y2="320" stroke="#efece7"/>
    <text x="422" y="42" font-size="11" font-weight="650" fill="#1c1b1a">几何定义（实数域）</text>
    <text x="422" y="64" font-size="10.5" fill="#454240">过 P、Q 作直线，交曲线于第三点 −R；</text>
    <text x="422" y="82" font-size="10.5" fill="#454240">把 −R 关于 x 轴反射，得到 R = P + Q。</text>
    <text x="422" y="104" font-size="10.5" fill="#454240">若 P = Q，用切线代替割线（倍点）。</text>
    <text x="422" y="122" font-size="10.5" fill="#454240">若 P、Q 的 x 相同、y 相反，和为无穷远点。</text>

    <rect x="422" y="140" width="262" height="82" rx="6" fill="#faf8f5" stroke="#e4e0da"/>
    <text x="436" y="158" font-size="10.3" font-weight="650" fill="#1c1b1a">代数形式（有限域上）</text>
    <text x="436" y="176" font-size="10" fill="#454240" font-family="ui-monospace,monospace">λ = (y₂−y₁)/(x₂−x₁)</text>
    <text x="436" y="194" font-size="10" fill="#454240" font-family="ui-monospace,monospace">x₃ = λ² − x₁ − x₂</text>
    <text x="436" y="212" font-size="10" fill="#454240" font-family="ui-monospace,monospace">y₃ = λ(x₁−x₃) − y₁</text>

    <rect x="422" y="238" width="262" height="70" rx="6" fill="#fbeee8" stroke="#f0d8cc"/>
    <text x="436" y="256" font-size="10.3" font-weight="650" fill="#a8431f">关键：实数图像只是直觉</text>
    <text x="436" y="274" font-size="10" fill="#7d5340">真实曲线定义在 2²⁵⁶ 量级的有限域上，</text>
    <text x="436" y="292" font-size="10" fill="#7d5340">图像是一团散点，没有「曲线」可看。</text>
  </g>
</svg>
<figcaption>图 1　y² = x³ − 3x + 3 在实数域上的点加构造：P(−1, 2.236)、Q(1, 1)，割线交于 (0.382, 1.382)，反射得 R(0.382, −1.382)。密码学中同样的公式在有限域上执行，几何图像消失，但代数规则不变。</figcaption>
</figure>

有了加法，就能定义**标量乘法**：`k·P = P + P + … + P`（k 次）。这一步是单向的——已知 k 和 P 算 Q = kP 很快（约 256 次点加，用 double-and-add），已知 P 和 Q 反推 k 就是椭圆曲线离散对数问题（ECDLP），目前最快的通用算法 Pollard's rho 需要约 √n ≈ 2¹²⁸ 步。**这就是 256 位曲线提供 128 位安全强度的原因：安全位数是曲线阶的一半。**

## 曲线参数：四个名字，四种取舍

| 曲线 | 形式 | 密钥 | 签名 | 主要用途 | 备注 |
|:--|:--|:--|:--|:--|:--|
| P-256（secp256r1） | 短 Weierstrass | 32 B | 70–72 B DER | TLS、JWT ES256、FIDO2 | NIST 标准，参数来源可疑但无实际攻击 |
| P-384（secp384r1） | 短 Weierstrass | 48 B | 102–104 B | 高保证场景、Suite B | 192 位强度 |
| secp256k1 | 短 Weierstrass | 32 B | 70–72 B DER | 比特币、以太坊 | 参数可验证生成，a=0，b=7 |
| Ed25519 | 扭曲 Edwards | 32 B | 64 B 定长 | SSH、TLS、Signal | 最快、最安全、无 DER 解析 |
| X25519 | Montgomery | 32 B | — | TLS 密钥交换 | 只做 ECDH，不做签名 |

:::note 三条曲线的实际占有率
TLS 生态以 **P-256** 为主（兼容性最好），**X25519** 在密钥交换上已超过 P-256；SSH 与新版协议偏好 **Ed25519**；链上生态锁定 **secp256k1**（历史原因：比特币 2009 年选它时，P-256 的参数被怀疑有 NSA 后门）。四条曲线都提供 128 位安全强度，互不兼容，选型由生态而非数学决定。
:::

## ECDSA：签名方程

ECDSA 的全部内容就是两个方程。设曲线阶为 n，私钥 d，公钥 Q = d·G，消息哈希为 z（取哈希值高位截断到 n 的位长）。

<figure>
<svg viewBox="0 0 700 386" role="img" aria-label="ECDSA 签名与验签流程">
  <g font-size="11">
    <!-- 签名侧 -->
    <rect x="14" y="14" width="318" height="352" rx="8" fill="#fbfaf8" stroke="#e4e0da"/>
    <text x="30" y="36" font-size="11" font-weight="650" fill="#5b3fa8">签名方（持有私钥 d）</text>

    <rect x="30" y="50" width="286" height="34" rx="5" fill="#fff" stroke="#e4e0da"/>
    <text x="42" y="65" font-size="10.2" fill="#454240">① 计算消息哈希　z = SHA-256(M)</text>
    <text x="42" y="78" font-size="9.5" fill="#9a948d" font-family="ui-monospace,monospace">截断到 n 的位长</text>

    <path d="M173 84 L173 96" stroke="#c9c3bb" marker-end="url(#ar)"/>

    <rect x="30" y="96" width="286" height="50" rx="5" fill="#fbeee8" stroke="#f0d8cc"/>
    <text x="42" y="113" font-size="10.2" fill="#a8431f">② 生成一次性随机数 k ∈ [1, n−1]</text>
    <text x="42" y="128" font-size="9.5" fill="#a8431f">CSPRNG 或 RFC 6979 确定性派生</text>
    <text x="42" y="142" font-size="9.3" fill="#a8431f">★ 绝对不能重复，重复一次即泄露私钥</text>

    <path d="M173 142 L173 154" stroke="#c9c3bb" marker-end="url(#ar)"/>

    <rect x="30" y="154" width="286" height="34" rx="5" fill="#fff" stroke="#e4e0da"/>
    <text x="42" y="170" font-size="10.2" fill="#454240">③ R = k·G，取横坐标　r = R.x mod n</text>
    <text x="42" y="183" font-size="9.5" fill="#9a948d">r = 0 时重新选 k（极罕见）</text>

    <path d="M173 188 L173 200" stroke="#c9c3bb" marker-end="url(#ar)"/>

    <rect x="30" y="200" width="286" height="40" rx="5" fill="#f1edf9" stroke="#d9cff0"/>
    <text x="42" y="220" font-size="10.5" font-weight="600" fill="#5b3fa8">④ s = k⁻¹ (z + r·d) mod n</text>
    <text x="42" y="234" font-size="9.5" fill="#7b7671">签名 = (r, s)，DER 编码约 71 字节</text>

    <path d="M173 240 L173 252" stroke="#c9c3bb" marker-end="url(#ar)"/>

    <rect x="30" y="252" width="286" height="34" rx="5" fill="#e9f3ee" stroke="#cbe3d7"/>
    <text x="42" y="274" font-size="10.2" fill="#1f6b4f">输出 (r, s)　不包含 k，也不包含 d</text>

    <text x="30" y="308" font-size="9.8" fill="#7b7671">验证者只需要：消息 M、签名 (r,s)、公钥 Q。</text>
    <text x="30" y="326" font-size="9.8" fill="#7b7671">整个过程没有加密，签名不是「密文」。</text>
    <text x="30" y="344" font-size="9.8" fill="#9a948d">k 用完必须立即丢弃，且不可复用。</text>

    <!-- 验证侧 -->
    <rect x="348" y="14" width="338" height="352" rx="8" fill="#fbfaf8" stroke="#e4e0da"/>
    <text x="364" y="36" font-size="11" font-weight="650" fill="#16636e">验证方（持有公钥 Q）</text>

    <rect x="364" y="50" width="306" height="34" rx="5" fill="#fff" stroke="#e4e0da"/>
    <text x="376" y="65" font-size="10.2" fill="#454240">① 检查 1 ≤ r, s ≤ n−1</text>
    <text x="376" y="78" font-size="9.5" fill="#9a948d">越界直接拒绝，防可塑性变体</text>

    <path d="M517 84 L517 96" stroke="#c9c3bb" marker-end="url(#ar)"/>

    <rect x="364" y="96" width="306" height="40" rx="5" fill="#fff" stroke="#e4e0da"/>
    <text x="376" y="112" font-size="10.2" fill="#454240">② w = s⁻¹ mod n</text>
    <text x="376" y="128" font-size="9.5" fill="#9a948d">再把哈希同样截断为 z</text>

    <path d="M517 136 L517 148" stroke="#c9c3bb" marker-end="url(#ar)"/>

    <rect x="364" y="148" width="306" height="40" rx="5" fill="#fff" stroke="#e4e0da"/>
    <text x="376" y="164" font-size="10.2" fill="#454240">③ u₁ = z·w　　u₂ = r·w</text>
    <text x="376" y="180" font-size="9.5" fill="#9a948d">都在模 n 下计算</text>

    <path d="M517 188 L517 200" stroke="#c9c3bb" marker-end="url(#ar)"/>

    <rect x="364" y="200" width="306" height="40" rx="5" fill="#e8f2f3" stroke="#c8e0e2"/>
    <text x="376" y="220" font-size="10.5" font-weight="600" fill="#16636e">④ X = u₁·G + u₂·Q</text>
    <text x="376" y="234" font-size="9.5" fill="#7b7671">两次标量乘 + 一次点加</text>

    <path d="M517 240 L517 252" stroke="#c9c3bb" marker-end="url(#ar)"/>

    <rect x="364" y="252" width="306" height="34" rx="5" fill="#e9f3ee" stroke="#cbe3d7"/>
    <text x="376" y="274" font-size="10.2" fill="#1f6b4f">⑤ 接受当且仅当　X.x mod n = r</text>

    <text x="364" y="308" font-size="9.8" fill="#7b7671">为什么成立：X = (z/s)G + (r/s)dG</text>
    <text x="364" y="326" font-size="9.8" fill="#7b7671">　　　　　= ((z + r·d)/s)G = kG = R</text>
    <text x="364" y="344" font-size="9.8" fill="#9a948d">所以 X 的横坐标必然等于 r。</text>
  </g>
</svg>
<figcaption>图 2　ECDSA 签名与验证。签名方做两次标量乘（k·G），验证方做两次（u₁·G + u₂·Q）；所有代数关系都绕开私钥 d，验证者只需公钥 Q。</figcaption>
</figure>

代数上，验签成立的原因只有一行：把 s 的表达式代入 u₁、u₂，会发现 `u₁G + u₂Q = ((z + rd)/s)G = kG = R`，而 r 就是 R 的横坐标。**整个方案的安全性依赖一个事实：从 (r, s) 和 z 无法解出 d，除非知道 k。**

## nonce 复用：一次重复，私钥归零

上面那句话反过来读就是攻击：**如果能知道 k，就能算出 d。** 而如果同一个 k 被用于两条不同消息的签名，两个方程两个未知数，初中代数即可求解。

<figure>
<svg viewBox="0 0 700 316" role="img" aria-label="ECDSA nonce 复用导致私钥泄露的推导">
  <g font-size="11">
    <!-- 两个签名 -->
    <rect x="14" y="18" width="316" height="70" rx="6" fill="#fff" stroke="#e4e0da"/>
    <text x="28" y="38" font-size="10.5" font-weight="650" fill="#454240">签名 1（消息哈希 z₁）</text>
    <text x="28" y="58" font-size="10.8" fill="#5b3fa8" font-family="ui-monospace,monospace">s₁ = k⁻¹(z₁ + r·d) mod n</text>
    <text x="28" y="76" font-size="9.5" fill="#9a948d">同一个随机数 k，同一个 r</text>

    <rect x="14" y="104" width="316" height="70" rx="6" fill="#fff" stroke="#e4e0da"/>
    <text x="28" y="124" font-size="10.5" font-weight="650" fill="#454240">签名 2（消息哈希 z₂）</text>
    <text x="28" y="144" font-size="10.8" fill="#5b3fa8" font-family="ui-monospace,monospace">s₂ = k⁻¹(z₂ + r·d) mod n</text>
    <text x="28" y="162" font-size="9.5" fill="#9a948d">r 相同 ⇒ 攻击者立刻知道 k 被复用了</text>

    <!-- 推导 -->
    <path d="M330 90 L360 90" stroke="#c9c3bb" marker-end="url(#ar)"/>

    <rect x="360" y="18" width="326" height="156" rx="6" fill="#fbeee8" stroke="#f0d8cc"/>
    <text x="374" y="38" font-size="10.5" font-weight="650" fill="#a8431f">两式相减，k 与 d 的关系被消掉一层</text>
    <text x="374" y="60" font-size="10.5" fill="#454240" font-family="ui-monospace,monospace">s₁ − s₂ = k⁻¹(z₁ − z₂) mod n</text>
    <text x="374" y="84" font-size="10.5" font-weight="650" fill="#a8431f">① 直接解出 nonce</text>
    <text x="374" y="104" font-size="10.5" fill="#454240" font-family="ui-monospace,monospace">k = (z₁ − z₂) / (s₁ − s₂) mod n</text>
    <text x="374" y="128" font-size="10.5" font-weight="650" fill="#a8431f">② 代回任一条签名解私钥</text>
    <text x="374" y="148" font-size="10.5" fill="#454240" font-family="ui-monospace,monospace">d = (s₁·k − z₁) / r mod n</text>
    <text x="374" y="166" font-size="9.8" fill="#7d5340">全程只需要两条公开签名，不需要任何暴力搜索。</text>

    <!-- 案例 -->
    <line x1="14" y1="200" x2="686" y2="200" stroke="#efece7"/>
    <text x="14" y="220" font-size="10.5" font-weight="650" fill="#1c1b1a">真实事故</text>

    <circle cx="22" cy="242" r="3" fill="#a8431f"/>
    <text x="32" y="246" font-size="10.2" fill="#454240"><tspan font-weight="650">Sony PS3（2010）</tspan>：固件签名把 k 写成常量，fail0verflow 用两条签名恢复出索尼的私钥，从此可签任意固件。</text>

    <circle cx="22" cy="266" r="3" fill="#a8431f"/>
    <text x="32" y="270" font-size="10.2" fill="#454240"><tspan font-weight="650">Android SecureRandom（2013）</tspan>：Java 的 RNG 在启动早期状态重复，多个比特币钱包的 k 碰撞，资金被扫。</text>

    <circle cx="22" cy="290" r="3" fill="#a8431f"/>
    <text x="32" y="294" font-size="10.2" fill="#454240"><tspan font-weight="650">靓号钱包 Profanity（2022）</tspan>：地址生成器只用 32 位随机种子，私钥空间被压缩到 2³²，约 330 万美元被批量取走。</text>
  </g>
</svg>
<figcaption>图 3　nonce 复用的完整推导。注意第 ① 步不需要知道任何秘密，第 ② 步也只是模逆运算——从漏洞到私钥泄露的距离是「一次减法」。</figcaption>
</figure>

即使 k 没有完全重复，只要它有偏置（比如高 200 位是 0，只有 56 位随机），也能用格基约简（lattice）从几百条签名中恢复私钥。2019 年的「Return of the Hidden Number Problem」和 2022 年的 Profanity 事件都是这个模式。**结论：nonce 必须由 CSPRNG 生成且每条消息唯一，或者干脆用 RFC 6979 的确定性派生，把随机性从私钥和消息哈希中推导出来。**

```javascript
// 错误：用时间戳或计数器当 k
const k = Date.now();                       // 可预测、可能重复

// 正确：RFC 6979 确定性 nonce（HMAC-DRBG，输入 = 私钥 + 消息哈希）
// 大多数库已内置：Node 的 crypto.sign('sha256', data, key) 默认安全
const sig = crypto.sign('sha256', msg, { key, dsaEncoding: 'ieee-p1363' });
```

:::warn ECDSA 的另外两个实现陷阱
**① 不验证公钥在曲线上**：如果验证方把攻击者提供的点直接代入运算，会泄露自己的私钥（无效曲线攻击）。所有库都应在验签前检查点满足曲线方程且在正确子群内。

**② 签名可塑性**：ECDSA 的 (r, s) 与 (r, n−s) 都合法。比特币因此出现过 txid 被篡改导致交易追踪混乱的问题，最终用 BIP-62 强制 low-S（s ≤ n/2）。以太坊不需要，因为它用 v 值做公钥恢复。
:::

## EdDSA：把随机数从流程里去掉

Ed25519 是 EdDSA 在 Curve25519 上的实例，2011 年提出、2017 年成为 RFC 8032。它改了三件事，恰好对应 ECDSA 的三个痛点：

| 维度 | ECDSA（P-256） | Ed25519 |
|:--|:--|:--|
| nonce 来源 | 外部 CSPRNG，可被复用/偏置 | 确定性：`r = SHA-512(prefix ‖ M) mod L` |
| 签名编码 | ASN.1 DER，长度可变（70–72 B），解析器有歧义历史 | 定长 64 字节，`R ‖ S` 直接拼接 |
| 曲线形式 | 短 Weierstrass，点加公式分支多 | 扭曲 Edwards，统一公式，天然抗侧信道 |
| 验证方程 | `X = u₁G + u₂Q`，两次标量乘 | `[S]B = R + [k]A`，可批量验证 |
| 标准 | FIPS 186-5 / SEC1 | RFC 8032 / FIPS 186-5 |
| 公钥 | 64 B（未压缩） | 32 B |
| 签名 | 70–72 B | 64 B |

Ed25519 的签名只有两行：

<div class="formula">
<b>签名</b>　r = SHA-512(prefix ‖ M) mod L　　R = r·B　　S = (r + SHA-512(R ‖ A ‖ M)·s) mod L<br>
<b>输出</b>　(R, S)，64 字节　　<b>验签</b>　[S]B = R + [SHA-512(R ‖ A ‖ M) mod L]·A
</div>

因为 r 完全由私钥前缀和消息决定，**同一消息永远得到同一签名，不同消息得到不相关的 r**，不存在「随机数质量」这个攻击面。这也意味着 Ed25519 不需要熵源——在嵌入式设备、容器冷启动、虚拟机快照回滚这些熵容易出问题的场景里，这是决定性的优势。

:::note 为什么 Ed25519 不是「更快的 ECDSA」
两者的安全假设相同（ECDLP 难解），但威胁模型不同。ECDSA 把安全性的一部分外包给了运行时的随机数生成器，Ed25519 把它收回到了算法内部。工程上这意味着：**Ed25519 的失败模式只有「实现 bug」，ECDSA 还多一个「环境熵不足」。**
:::

## 选型：三条硬规则

:::cards
签名一律 Ed25519，除非必须兼容 | TLS 证书、JWT、代码签名、API 请求签名都可以用。需要与现有 P-256 生态互通时才选 ECDSA，并且必须用 RFC 6979 或高质量 CSPRNG。
密钥交换用 X25519 | 32 字节公钥、单次标量乘、恒定时间实现。TLS 1.3 里 X25519 的使用率已超过 P-256，且是后量子混合方案 X25519MLKEM768 的经典分量。
曲线参数只用标准曲线 | 自己生成曲线几乎必然引入小子群、异常曲线或嵌入度问题。P-256、P-384、secp256k1、Curve25519/Ed25519 之外的曲线不要碰。
:::

链上场景是唯一必须用 secp256k1 的地方：比特币和以太坊的地址、交易签名、钱包派生全部绑定这条曲线。以太坊的 `ecrecover` 还要求签名携带恢复 ID（v），能从签名直接推出公钥，这在账户抽象和 meta-transaction 里被大量使用。做交易所钱包对接时，这是绕不过去的兼容性约束。

---

<div class="lede">
<div class="lh">下一页</div>
<p>公钥算法负责「建立信任」，但真正加密数据的是对称算法。下一页讲 AES 与 ChaCha20 的结构、GCM 的认证机制、SHA-2 与 SHA-3 的差异，以及为什么「加密后自己算 MAC」这种手工组合已经被 AEAD 淘汰。</p>
</div>
