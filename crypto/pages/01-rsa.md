# RSA：陷门置换与填充

> 1977 年由 Rivest、Shamir、Adleman 提出，是第一个同时具备加密与签名能力的实用公钥算法。它的全部安全性建立在一个假设上：分解两个大素数之积很难。这个假设至今没有被经典计算机打破，但它的工程实现被打破了无数次。

<div class="lede">
<div class="lh">本页速览</div>
<p>RSA 只有三个运算：模幂、求逆、素性检测。加密是 <code>m^e mod n</code>，签名是 <code>m^d mod n</code>，验证把指数换回来。所有复杂度都在「如何安全地把消息塞进这个置换」和「如何安全地算这个幂」上。</p>
<p>工程上 90% 的 RSA 事故不是数学被攻破，而是填充设计错误（Bleichenbacher）、实现侧信道（计时、故障注入）、参数复用（共模）、或密钥长度停在 1024 位。本页按「数学 → 密钥生成 → 双用途 → 填充 → 实现陷阱 → 寿命」六段拆开。</p>
</div>

:::stats
密钥长度 | 2048–4096 bit | 2048 为最低可用，仅 112 位安全强度
签名长度 | 256 B | RSA-2048 定长，比 Ed25519 大 4 倍
公钥运算 | 单次模幂 | 签名 ≈ 0.71 ms，验签 ≈ 0.022 ms
弃用时间 | 2030 / 2035 | NIST IR 8547，所有强度等级一视同仁
:::

## 一句话原理：有陷门的置换

选两个大素数 p、q，乘起来得到 n。正向计算 n = p×q 是小学乘法，反向从 n 拆出 p 和 q 目前没有多项式时间算法。RSA 把消息放进模 n 的乘法群里，用指数 e 做一次「打乱」，只有知道 p、q 的人才能算出反向指数 d 把消息还原。

在模 n 的乘法群里，幂运算不是发散到无穷，而是**沿着一条固定的环循环**。下图是模 17 时 3 的幂的轨迹——16 个值绕一圈回到 1，这正是欧拉定理的几何直觉。

<figure>
<svg viewBox="0 0 700 330" role="img" aria-label="模 17 下 3 的幂的循环">
  <g font-size="11">
    <!-- 中心 -->
    <circle cx="230" cy="165" r="58" fill="#faf8f5" stroke="#e4e0da"/>
    <text x="230" y="159" text-anchor="middle" font-size="12" font-weight="700" fill="#1c1b1a">mod 17</text>
    <text x="230" y="177" text-anchor="middle" font-size="9.5" fill="#7b7671">乘法群 φ=16</text>

    <!-- 16 个点：环半径 82，从顶部顺时针 -->
    <circle cx="230" cy="83" r="12" fill="#5b3fa8"/><text x="230" y="86" text-anchor="middle" fill="#fff" font-size="9" font-weight="600">3</text>
    <circle cx="261.4" cy="89.2" r="12" fill="#7a5fc0"/><text x="261.4" y="92.2" text-anchor="middle" fill="#fff" font-size="9">9</text>
    <circle cx="288" cy="107" r="12" fill="#8f78cd"/><text x="288" y="110" text-anchor="middle" fill="#fff" font-size="9">10</text>
    <circle cx="305.8" cy="133.6" r="12" fill="#a390d8"/><text x="305.8" y="136.6" text-anchor="middle" fill="#fff" font-size="9">13</text>
    <circle cx="312" cy="165" r="12" fill="#b8a8e1"/><text x="312" y="168" text-anchor="middle" fill="#3a2d63" font-size="9">5</text>
    <circle cx="305.8" cy="196.4" r="12" fill="#b8a8e1"/><text x="305.8" y="199.4" text-anchor="middle" fill="#3a2d63" font-size="9">15</text>
    <circle cx="288" cy="223" r="12" fill="#a390d8"/><text x="288" y="226" text-anchor="middle" fill="#fff" font-size="9">11</text>
    <circle cx="261.4" cy="240.8" r="12" fill="#8f78cd"/><text x="261.4" y="243.8" text-anchor="middle" fill="#fff" font-size="9">16</text>
    <circle cx="230" cy="247" r="12" fill="#7a5fc0"/><text x="230" y="250" text-anchor="middle" fill="#fff" font-size="9">14</text>
    <circle cx="198.6" cy="240.8" r="12" fill="#8f78cd"/><text x="198.6" y="243.8" text-anchor="middle" fill="#fff" font-size="9">8</text>
    <circle cx="172" cy="223" r="12" fill="#a390d8"/><text x="172" y="226" text-anchor="middle" fill="#fff" font-size="9">7</text>
    <circle cx="154.2" cy="196.4" r="12" fill="#b8a8e1"/><text x="154.2" y="199.4" text-anchor="middle" fill="#3a2d63" font-size="9">4</text>
    <circle cx="148" cy="165" r="12" fill="#b8a8e1"/><text x="148" y="168" text-anchor="middle" fill="#3a2d63" font-size="9">12</text>
    <circle cx="154.2" cy="133.6" r="12" fill="#a390d8"/><text x="154.2" y="136.6" text-anchor="middle" fill="#fff" font-size="9">2</text>
    <circle cx="172" cy="107" r="12" fill="#8f78cd"/><text x="172" y="110" text-anchor="middle" fill="#fff" font-size="9">6</text>
    <circle cx="198.6" cy="89.2" r="12" fill="#1f6b4f"/><text x="198.6" y="92.2" text-anchor="middle" fill="#fff" font-size="9" font-weight="600">1</text>

    <!-- 方向弧 -->
    <path d="M247 79 A 30 30 0 0 1 260 84" fill="none" stroke="#c9c3bb" stroke-width="1.2" marker-end="url(#ar)"/>

    <!-- 右侧说明 -->
    <line x1="356" y1="40" x2="356" y2="290" stroke="#efece7"/>
    <text x="376" y="48" font-size="11" font-weight="650" fill="#1c1b1a">乘法群里的两个事实</text>
    <text x="376" y="72" font-size="10.8" fill="#454240">1. 3 是原根，幂遍历 1…16 全部非零元</text>
    <text x="376" y="92" font-size="10.8" fill="#454240">2. 3^16 ≡ 1，再乘一次回到起点</text>
    <text x="376" y="120" font-size="10.8" fill="#454240">对 2048 位的 n，这个环约有 2^2048 个点</text>
    <text x="376" y="142" font-size="10.8" fill="#7b7671">绕一圈的代价 = 正比于 n 的分解难度</text>

    <rect x="376" y="160" width="300" height="76" rx="6" fill="#f1edf9" stroke="#d9cff0"/>
    <text x="390" y="180" font-size="10.5" font-weight="650" fill="#5b3fa8">陷门在哪</text>
    <text x="390" y="199" font-size="10.3" fill="#454240">知道 p、q 就能算出 φ(n)=(p−1)(q−1)，</text>
    <text x="390" y="215" font-size="10.3" fill="#454240">从而由 e 求逆得到 d，把幂「倒着转」。</text>
    <text x="390" y="231" font-size="10.3" fill="#454240">不知道 p、q 就只能硬算离散对数。</text>

    <text x="376" y="264" font-size="10" fill="#9a948d">加密：c = m^e mod n　　签名：s = m^d mod n</text>
    <text x="376" y="284" font-size="10" fill="#9a948d">验证：m = s^e mod n，指数方向相反</text>
  </g>
</svg>
<figcaption>图 1　模 17 下 3 的幂构成一个 16 元循环。RSA 的「加密」与「解密」就是把消息沿这个环向两个方向移动，只有掌握 φ(n) 的人知道反向步数。</figcaption>
</figure>

数学形式只需要三行：

<div class="formula">
<b>欧拉定理</b>　a<sup>φ(n)</sup> ≡ 1 (mod n)，当 gcd(a,n)=1<br>
<b>密钥约束</b>　e·d ≡ 1 (mod φ(n))，即 d = e<sup>−1</sup> mod φ(n)<br>
<b>正确性</b>　(m<sup>e</sup>)<sup>d</sup> = m<sup>1+kφ(n)</sup> ≡ m (mod n)
</div>

最后一行是关键：加密再做解密，指数上多了 kφ(n)，而任何与 n 互素的数在 φ(n) 次幂后归 1，所以消息原样回来。这就是「陷门置换」的确切含义——置换本身是公开的，知道 φ(n) 才拥有逆置换。

## 密钥生成：五步，其中两步最容易出错

<figure>
<svg viewBox="0 0 700 340" role="img" aria-label="RSA 密钥生成流程">
  <g font-size="11">
    <!-- 步骤 1 -->
    <rect x="14" y="18" width="122" height="72" rx="7" fill="#fff" stroke="#e4e0da"/>
    <text x="26" y="38" font-size="9.5" fill="#9a948d" font-family="ui-monospace,monospace">STEP 1</text>
    <text x="26" y="58" font-size="11.5" font-weight="650" fill="#1c1b1a">选两个大素数</text>
    <text x="26" y="76" font-size="10" fill="#7b7671" font-family="ui-monospace,monospace">p, q ≈ 1024 bit</text>

    <path d="M136 54 L160 54" stroke="#c9c3bb" fill="none" marker-end="url(#ar)"/>

    <!-- 步骤 2 -->
    <rect x="160" y="18" width="122" height="72" rx="7" fill="#fff" stroke="#e4e0da"/>
    <text x="172" y="38" font-size="9.5" fill="#9a948d" font-family="ui-monospace,monospace">STEP 2</text>
    <text x="172" y="58" font-size="11.5" font-weight="650" fill="#1c1b1a">相乘得模数</text>
    <text x="172" y="76" font-size="10" fill="#7b7671" font-family="ui-monospace,monospace">n = p × q</text>

    <path d="M282 54 L306 54" stroke="#c9c3bb" fill="none" marker-end="url(#ar)"/>

    <!-- 步骤 3 -->
    <rect x="306" y="18" width="122" height="72" rx="7" fill="#fff" stroke="#e4e0da"/>
    <text x="318" y="38" font-size="9.5" fill="#9a948d" font-family="ui-monospace,monospace">STEP 3</text>
    <text x="318" y="58" font-size="11.5" font-weight="650" fill="#1c1b1a">算欧拉函数</text>
    <text x="318" y="76" font-size="10" fill="#7b7671" font-family="ui-monospace,monospace">φ = (p−1)(q−1)</text>

    <path d="M428 54 L452 54" stroke="#c9c3bb" fill="none" marker-end="url(#ar)"/>

    <!-- 步骤 4 -->
    <rect x="452" y="18" width="122" height="72" rx="7" fill="#fff" stroke="#e4e0da"/>
    <text x="464" y="38" font-size="9.5" fill="#9a948d" font-family="ui-monospace,monospace">STEP 4</text>
    <text x="464" y="58" font-size="11.5" font-weight="650" fill="#1c1b1a">取公开指数</text>
    <text x="464" y="76" font-size="10" fill="#7b7671" font-family="ui-monospace,monospace">e = 65537</text>

    <path d="M574 54 L598 54" stroke="#c9c3bb" fill="none" marker-end="url(#ar)"/>

    <!-- 步骤 5 -->
    <rect x="598" y="18" width="88" height="72" rx="7" fill="#f1edf9" stroke="#d9cff0"/>
    <text x="610" y="38" font-size="9.5" fill="#5b3fa8" font-family="ui-monospace,monospace">STEP 5</text>
    <text x="610" y="58" font-size="11.5" font-weight="650" fill="#1c1b1a">求私钥</text>
    <text x="610" y="76" font-size="10" fill="#5b3fa8" font-family="ui-monospace,monospace">d = e⁻¹</text>

    <!-- 产物 -->
    <line x1="14" y1="106" x2="686" y2="106" stroke="#efece7"/>
    <text x="14" y="124" font-size="9.5" fill="#9a948d" font-family="ui-monospace,monospace">OUTPUT</text>
    <rect x="14" y="132" width="330" height="52" rx="6" fill="#e9f3ee" stroke="#cbe3d7"/>
    <text x="28" y="152" font-size="10.5" font-weight="650" fill="#1f6b4f">公钥 (n, e)　可以公开</text>
    <text x="28" y="171" font-size="10" fill="#4d6058" font-family="ui-monospace,monospace">256 B（2048 bit）｜384 B（3072 bit）</text>
    <rect x="356" y="132" width="330" height="52" rx="6" fill="#fbeee8" stroke="#f0d8cc"/>
    <text x="370" y="152" font-size="10.5" font-weight="650" fill="#a8431f">私钥 (n, d) + CRT 参数　绝不外泄</text>
    <text x="370" y="171" font-size="10" fill="#7d5340" font-family="ui-monospace,monospace">p, q, dP, dQ, qInv</text>

    <!-- 容易出错的点 -->
    <rect x="14" y="200" width="672" height="122" rx="6" fill="#fbeee8" stroke="#f0d8cc"/>
    <text x="28" y="220" font-size="10.5" font-weight="650" fill="#a8431f">四个高危细节</text>
    <text x="28" y="240" font-size="10.2" fill="#7d5340">① p、q 必须独立随机生成。若两个模数共用素数，一次 GCD 就能同时分解两者。</text>
    <text x="28" y="258" font-size="10.2" fill="#7d5340">　 2012 年公开互联网扫描发现约 0.2% 的 TLS 证书存在共享素数——熵不足是真实风险。</text>
    <text x="28" y="276" font-size="10.2" fill="#7d5340">② e 不能太小。e=3 且同一消息广播给三个接收者，可用中国剩余定理直接恢复明文。</text>
    <text x="28" y="294" font-size="10.2" fill="#7d5340">③ e=65537 是 40 年实践下来的默认值：足够大以抵抗广播攻击，又只有两个 1 位。</text>
    <text x="28" y="306" font-size="10.2" fill="#7d5340">④ φ(n) 与 n 必须同时保密。仅泄露 d 与仅泄露 p 等价——都能从 n 分解出对方。</text>
  </g>
</svg>
<figcaption>图 2　RSA 密钥生成。真正需要保护的是 p、q（以及由此导出的 d）；n 和 e 可以放进证书公开分发。</figcaption>
</figure>

用 OpenSSL 生成一对 2048 位密钥只要不到 0.1 秒，但「生成」的代价主要花在找素数上，且**耗时分布很宽**（本机实测 keygen 平均 72 ms，尾部可能到 300 ms）。生产系统在启动时集中生成密钥会形成延迟尖刺，正确做法是预生成池或使用 HSM 的密钥生成接口。

```bash
# 生成 3072 位私钥（PKCS#8），并提取公钥
openssl genpkey -algorithm RSA -pkeyopt rsa_keygen_bits:3072 -out key.pem
openssl pkey -in key.pem -pubout -out pub.pem

# 查看 CRT 参数与模数位长
openssl rsa -in key.pem -text -noout | head -20
```

## 加密与签名：同一个置换，两个方向

RSA 同时提供加密和签名，这一点常被误解为「两种算法」。实际上它是**同一个模幂运算的两个方向**：加密用公钥指数 e 正向打乱，签名用私钥指数 d 反向旋转。区别只在于谁掌握哪个指数，以及填充方案不同。

<figure>
<svg viewBox="0 0 700 336" role="img" aria-label="RSA 加密与签名两条路径">
  <g font-size="11">
    <!-- 加密轴 -->
    <text x="14" y="24" font-size="11" font-weight="650" fill="#16636e">加密 / 解密（ confidentiality ）</text>
    <line x1="14" y1="34" x2="686" y2="34" stroke="#e4e0da"/>

    <rect x="14" y="46" width="104" height="42" rx="5" fill="#fff" stroke="#e4e0da"/>
    <text x="66" y="64" text-anchor="middle" font-size="10.5" fill="#454240">明文 m</text>
    <text x="66" y="79" text-anchor="middle" font-size="9.5" fill="#9a948d">任意长度</text>

    <path d="M118 67 L146 67" stroke="#c9c3bb" fill="none" marker-end="url(#ar)"/>
    <rect x="146" y="46" width="120" height="42" rx="5" fill="#e8f2f3" stroke="#c8e0e2"/>
    <text x="206" y="64" text-anchor="middle" font-size="10.3" fill="#16636e">OAEP 填充</text>
    <text x="206" y="79" text-anchor="middle" font-size="9.5" fill="#7b7671">补到 k 字节</text>

    <path d="M266 67 L294 67" stroke="#c9c3bb" fill="none" marker-end="url(#ar)"/>
    <rect x="294" y="46" width="130" height="42" rx="5" fill="#f1edf9" stroke="#d9cff0"/>
    <text x="359" y="64" text-anchor="middle" font-size="10.3" font-weight="600" fill="#5b3fa8">c = m^e mod n</text>
    <text x="359" y="79" text-anchor="middle" font-size="9.5" fill="#7b7671">公钥运算，快</text>

    <path d="M424 67 L452 67" stroke="#c9c3bb" fill="none" marker-end="url(#ar)"/>
    <rect x="452" y="46" width="104" height="42" rx="5" fill="#fff" stroke="#e4e0da"/>
    <text x="504" y="64" text-anchor="middle" font-size="10.3" fill="#454240">密文 c</text>
    <text x="504" y="79" text-anchor="middle" font-size="9.5" fill="#9a948d">定长 k 字节</text>

    <path d="M556 67 L584 67" stroke="#c9c3bb" fill="none" marker-end="url(#ar)"/>
    <rect x="584" y="46" width="102" height="42" rx="5" fill="#faf8f5" stroke="#e4e0da"/>
    <text x="635" y="64" text-anchor="middle" font-size="10.3" fill="#454240">m = c^d mod n</text>
    <text x="635" y="79" text-anchor="middle" font-size="9.5" fill="#7b7671">私钥 + CRT</text>

    <!-- 签名轴 -->
    <text x="14" y="130" font-size="11" font-weight="650" fill="#5b3fa8">签名 / 验证（ authenticity ）</text>
    <line x1="14" y1="140" x2="686" y2="140" stroke="#e4e0da"/>

    <rect x="14" y="152" width="104" height="42" rx="5" fill="#fff" stroke="#e4e0da"/>
    <text x="66" y="170" text-anchor="middle" font-size="10.5" fill="#454240">消息 M</text>
    <text x="66" y="185" text-anchor="middle" font-size="9.5" fill="#9a948d">任意长度</text>

    <path d="M118 173 L146 173" stroke="#c9c3bb" fill="none" marker-end="url(#ar)"/>
    <rect x="146" y="152" width="120" height="42" rx="5" fill="#e8f2f3" stroke="#c8e0e2"/>
    <text x="206" y="170" text-anchor="middle" font-size="10.3" fill="#16636e">SHA-256</text>
    <text x="206" y="185" text-anchor="middle" font-size="9.5" fill="#7b7671">先压缩到 32 B</text>

    <path d="M266 173 L294 173" stroke="#c9c3bb" fill="none" marker-end="url(#ar)"/>
    <rect x="294" y="152" width="130" height="42" rx="5" fill="#f1edf9" stroke="#d9cff0"/>
    <text x="359" y="170" text-anchor="middle" font-size="10.3" font-weight="600" fill="#5b3fa8">s = H^d mod n</text>
    <text x="359" y="185" text-anchor="middle" font-size="9.5" fill="#7b7671">私钥运算，慢</text>

    <path d="M424 173 L452 173" stroke="#c9c3bb" fill="none" marker-end="url(#ar)"/>
    <rect x="452" y="152" width="104" height="42" rx="5" fill="#fff" stroke="#e4e0da"/>
    <text x="504" y="170" text-anchor="middle" font-size="10.3" fill="#454240">签名 s</text>
    <text x="504" y="185" text-anchor="middle" font-size="9.5" fill="#9a948d">定长 k 字节</text>

    <path d="M556 173 L584 173" stroke="#c9c3bb" fill="none" marker-end="url(#ar)"/>
    <rect x="584" y="152" width="102" height="42" rx="5" fill="#faf8f5" stroke="#e4e0da"/>
    <text x="635" y="170" text-anchor="middle" font-size="10.3" fill="#454240">s^e ≡ H ?</text>
    <text x="635" y="185" text-anchor="middle" font-size="9.5" fill="#7b7671">公钥验证</text>

    <!-- 关键对比 -->
    <rect x="14" y="210" width="672" height="116" rx="6" fill="#faf8f5" stroke="#e4e0da"/>
    <text x="28" y="232" font-size="10.5" font-weight="650" fill="#1c1b1a">同一把密钥，两种用途，三个必须区分的地方</text>
    <text x="28" y="252" font-size="10.2" fill="#454240">　① 填充不同：加密用 OAEP，签名用 PSS 或 v1.5（带 DigestInfo），两者不可互换。</text>
    <text x="28" y="270" font-size="10.2" fill="#454240">　② 密钥不可复用：同一密钥既做加密又做签名会引入跨协议攻击面，规范要求分离。</text>
    <text x="28" y="290" font-size="10.2" fill="#454240">　③ 性能方向相反：私钥运算（签名/解密）慢，公钥运算（验签/加密）快约 32 倍，别把重活放错边。</text>
    <text x="28" y="310" font-size="9.8" fill="#9a948d">实测：RSA-2048 签名 0.71 ms、验签 0.022 ms（约 32 倍），见「选型·实测」页。</text>
  </g>
</svg>
<figcaption>图 3　加密与签名共享同一个模幂置换，但填充、密钥用途与性能方向都不同。把「签名」写成「用私钥加密」是教科书级的错误表述，会导致错误的填充选择。</figcaption>
</figure>

:::warn 最容易犯的概念错误
「签名 = 用私钥加密摘要」这句话在数学形式上碰巧成立，但在工程上是错的：它暗示可以复用加密填充（PKCS#1 v1.5），而 v1.5 签名在 2020 年后已被证明存在伪造风险（Bleichenbacher 式攻击的变种）。正确表述是「签名 = 对消息做带盐的哈希，再用私钥做一次陷门置换」。
:::

## 填充：RSA 真正的战场

裸 RSA 是一个确定性置换：同样的明文永远得到同样的密文，而且满足乘法同态（`E(a)·E(b) = E(a·b)`）。这两条性质直接导致选择明文攻击和签名伪造，所以真实系统必须在模幂之前把消息「填充」成看起来随机的定长字节串。

<figure>
<svg viewBox="0 0 700 372" role="img" aria-label="RSA 三种填充方案结构">
  <g font-size="10.5">
    <text x="14" y="18" font-size="9.5" fill="#9a948d" font-family="ui-monospace,monospace">RSA-2048　k = 256 字节　同一比例尺</text>

    <!-- v1.5 加密 -->
    <text x="14" y="46" font-size="10.8" font-weight="650" fill="#1c1b1a">PKCS#1 v1.5 加密　（1991）</text>
    <rect x="14" y="56" width="14" height="24" fill="#454240"/>
    <text x="21" y="72" text-anchor="middle" fill="#fff" font-size="8">00</text>
    <rect x="28" y="56" width="14" height="24" fill="#454240"/>
    <text x="35" y="72" text-anchor="middle" fill="#fff" font-size="8">02</text>
    <rect x="42" y="56" width="150" height="24" fill="#c9c3bb"/>
    <text x="117" y="72" text-anchor="middle" fill="#3a3630" font-size="9">PS：≥8 字节非零随机</text>
    <rect x="192" y="56" width="12" height="24" fill="#454240"/>
    <rect x="204" y="56" width="66" height="24" fill="#5b3fa8"/>
    <text x="237" y="72" text-anchor="middle" fill="#fff" font-size="9">M</text>
    <text x="286" y="72" font-size="9.5" fill="#a8431f">← 结构固定，可被 Bleichenbacher 预言机识别</text>

    <!-- OAEP -->
    <text x="14" y="106" font-size="10.8" font-weight="650" fill="#1c1b1a">RSA-OAEP　（1994，RFC 8017）</text>
    <rect x="14" y="116" width="14" height="24" fill="#454240"/>
    <text x="21" y="132" text-anchor="middle" fill="#fff" font-size="8">00</text>
    <rect x="28" y="116" width="56" height="24" fill="#16636e"/>
    <text x="56" y="132" text-anchor="middle" fill="#fff" font-size="8.2">seed 32</text>
    <rect x="84" y="116" width="186" height="24" fill="#3f8f99"/>
    <text x="177" y="132" text-anchor="middle" fill="#fff" font-size="8.5">maskedDB 223（lHash + 0x00 + M）</text>
    <text x="280" y="132" font-size="9.5" fill="#1f6b4f">← 两级 MGF1 掩码</text>

    <!-- PSS -->
    <text x="14" y="166" font-size="10.8" font-weight="650" fill="#1c1b1a">RSA-PSS 签名　（1996 提出，2012 进标准）</text>
    <rect x="14" y="176" width="172" height="24" fill="#8f78cd"/>
    <text x="100" y="192" text-anchor="middle" fill="#fff" font-size="8.5">maskedDB（salt + H 掩码后）</text>
    <rect x="186" y="176" width="40" height="24" fill="#5b3fa8"/>
    <text x="206" y="192" text-anchor="middle" fill="#fff" font-size="8.5">H'</text>
    <rect x="226" y="176" width="18" height="24" fill="#454240"/>
    <text x="235" y="192" text-anchor="middle" fill="#fff" font-size="8">BC</text>
    <text x="252" y="192" font-size="9.5" fill="#1f6b4f">← 可证明安全，随机盐</text>

    <!-- 对比表 -->
    <line x1="14" y1="218" x2="686" y2="218" stroke="#efece7"/>
    <text x="14" y="238" font-size="10.5" font-weight="650" fill="#1c1b1a">选型依据</text>

    <text x="14" y="260" font-size="10" fill="#7b7671">方案</text>
    <text x="180" y="260" font-size="10" fill="#7b7671">随机性</text>
    <text x="290" y="260" font-size="10" fill="#7b7671">安全证明</text>
    <text x="410" y="260" font-size="10" fill="#7b7671">已知攻击</text>
    <text x="570" y="260" font-size="10" fill="#7b7671">建议</text>
    <line x1="14" y1="268" x2="686" y2="268" stroke="#efece7"/>

    <text x="14" y="288" font-size="10" fill="#a8431f">v1.5 加密</text>
    <text x="180" y="288" font-size="10" fill="#454240">无（固定 PS）</text>
    <text x="290" y="288" font-size="10" fill="#454240">无</text>
    <text x="410" y="288" font-size="10" fill="#a8431f">Bleichenbacher 预言机</text>
    <text x="570" y="288" font-size="10" fill="#a8431f">新系统禁用</text>

    <text x="14" y="310" font-size="10" fill="#1f6b4f">OAEP</text>
    <text x="180" y="310" font-size="10" fill="#454240">种子随机</text>
    <text x="290" y="310" font-size="10" fill="#454240">ROM 下可证</text>
    <text x="410" y="310" font-size="10" fill="#454240">无实用攻击</text>
    <text x="570" y="310" font-size="10" fill="#1f6b4f">加密首选</text>

    <text x="14" y="332" font-size="10" fill="#1f6b4f">PSS</text>
    <text x="180" y="332" font-size="10" fill="#454240">盐随机</text>
    <text x="290" y="332" font-size="10" fill="#454240">ROM 下可证</text>
    <text x="410" y="332" font-size="10" fill="#454240">无实用攻击</text>
    <text x="570" y="332" font-size="10" fill="#1f6b4f">签名首选</text>

    <text x="14" y="356" font-size="9.8" fill="#9a948d">容量上限：OAEP 加密最多 k − 2·hLen − 2 = 190 B（SHA-256）；v1.5 加密最多 k − 11 = 245 B。签名不占容量，先哈希。</text>
  </g>
</svg>
<figcaption>图 4　三种填充的字节布局。OAEP 与 PSS 的共同点是「用随机种子把确定性置换变成概率性置换」，让攻击者无法构造特定结构去探测解密预言机。</figcaption>
</figure>

Bleichenbacher 攻击值得单独说明，因为它定义了此后二十年的填充设计原则。1998 年他发现：如果服务器对「填充格式错误」和「解密后不是合法消息」返回不同的错误（哪怕只是时间差或连接断开方式不同），攻击者就能像查字典一样，用约一百万次询问把任意密文还原成明文。2017 年的 ROBOT 扫描显示，19 个主流 TLS 实现仍有这个漏洞的变种。

:::warn 判断标准：你的解密接口是否泄露了「填充是否合法」
只要攻击者能区分「填充错误」和「内容错误」，OAEP 也会被攻破（Manger 攻击针对 OAEP 的变种）。正确做法是：**解密失败时统一返回同一个错误、同一段耗时**，并且不要在错误信息、日志、监控指标里区分原因。
:::

## 实现层的六个坑

数学正确不等于实现安全。RSA 的实现攻击面在所有公钥算法里最宽，原因是它涉及大整数运算、模逆、素数检测和 CRT 组合四个环节，每一环都有侧信道。

| 攻击 | 原理 | 触发条件 | 防御 |
|:--|:--|:--|:--|
| 计时攻击 | 模幂的循环次数与密钥位相关 | 攻击者能精确测量响应时间 | 固定窗口/蒙哥马利阶梯、盲化（blinding） |
| 故障攻击（Bellcore） | CRT 计算中注入一位错误，正确签名与错误签名相减可分解 n | 攻击者可诱发硬件故障（电压、辐射） | 签名后验证、冗余计算、防故障硬件 |
| 共模攻击 | 同一 n、不同 e 加密同一消息，扩展欧几里得直接求解 | 密钥生成时复用模数 | 每个实体独立生成 n |
| 广播攻击 | e=3 且同一消息发给 ≥3 人，CRT 恢复明文 | 使用小公开指数 | 固定 e=65537，或先随机填充 |
| 填充预言机 | 区分填充错误与内容错误 | 服务端错误处理不统一 | 恒定错误、恒定耗时、密文有效性检查前置 |
| 侧信道（功耗/电磁） | 模幂的平方-乘法序列泄露密钥位 | 攻击者物理接近设备 | 盲化 + 恒定时间实现 + 屏蔽 |

其中计时攻击最容易被低估。OpenSSL 从 1.0.2 起默认启用 RSA blinding：每次私钥运算前用随机数把输入乘以 `r^e`，运算后再乘 `r^-1`，使运算时间与输入无关。**自己实现 RSA 时如果跳过这一步，在局域网内几小时内就能恢复私钥。**

## 密钥长度与寿命

RSA 的密钥长度不是「越长越安全」的连续变量，而是每提升一档需要付出指数级的计算代价。下表把常见长度与分解进展对齐：

| 密钥长度 | 安全强度 | 状态 | 依据 |
|:--|:--|:--|:--|
| 512 bit | 约 56 bit | 1999 年被分解 | 数百核·小时 |
| 768 bit | 约 62 bit | 2009 年被分解 | RSA-768，约 1500 核·年 |
| 1024 bit | 80 bit | 已淘汰 | 2019 年 RSA-240（795 bit）分解，约 900 核·年 |
| 2048 bit | 112 bit | 2026 年最低可用 | 未被分解，NIST 2030 后弃用 |
| 3072 bit | 128 bit | 当前推荐 | NIST 2030 后同样弃用 |
| 4096 bit | 约 140 bit | 过渡用，成本高 | 签名慢 4–8 倍，收益有限 |

分解记录里最值得记住的两个数字：**RSA-250（829 位）在 2020 年 2 月被分解，耗时约 2700 核·年**；而 RSA-2048 有 2048 位，按目前 NFS 的复杂度增长，所需算力比 RSA-250 高十几个数量级。经典计算机在可预见的未来拿不下 2048 位——**真正的时间压力来自量子计算和规范合规，不是来自算法被破**。

:::note 为什么 2030 年就要停用 2048 位
不是因为 2048 位明天会被分解，而是两个原因叠加：其一，它只提供 112 位安全强度，低于现代 128 位基线；其二，迁移需要时间——证书链、HSM 固件、嵌入式设备、代码签名基础设施的替换周期以年计。NIST IR 8547 在 2026 年 10 月定稿，把「2030 后弃用、2035 后禁用」应用于**所有已批准强度**的 RSA，包括 3072 和 4096 位。
:::

## 工程建议

:::cards
新系统不要选 RSA | 除非必须与遗留 PKI 互通。签名用 Ed25519（64 B、确定性、无填充陷阱），密钥交换用 X25519，加密用 AES-GCM。RSA 只在「证书链必须兼容老客户端」时保留。
必须用就用 3072 位 + PSS | 2048 位的 112 位强度已低于基线；签名填充选 PSS（盐长 = 哈希长），加密选 OAEP-SHA256。不要用 v1.5 加密。
私钥运算必须盲化 | 任何自己实现的模幂都要加 blinding，并做恒定时间比较。用 OpenSSL/BoringSSL 的现成接口，不要手写大整数。
解密错误必须统一 | 填充错误、长度错误、内容错误返回同一个错误码和同一段耗时。日志里不许出现「padding invalid」。
密钥生命周期要写进架构 | 签名密钥 1–3 年轮换，加密密钥按数据寿命定。RSA 密钥一旦泄露无法「部分撤销」，只能全量换发。
现在就把 PQC 排进路线图 | 2030 年不是遥远的期限：证书有效期、HSM 采购周期、客户端兼容矩阵都要提前三年准备。混合密钥交换可以先上，签名迁移最后完成。
:::

---

<div class="lede">
<div class="lh">下一页</div>
<p>RSA 的困境在于「为了 128 位安全要付 3072 位密钥和毫秒级签名」。椭圆曲线用完全不同的数学——有限域上的点群——把同样强度压缩到 256 位密钥和 64 字节签名。代价是几何直觉更难，以及一个致命细节：签名用的随机数只要重复一次，私钥就没了。</p>
</div>
