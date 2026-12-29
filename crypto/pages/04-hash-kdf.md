# 哈希、MAC 与密钥派生

> 哈希不加密，只做单向压缩；MAC 是带密钥的哈希；KDF 是从一份秘密派生多把密钥的算法。三者长得很像，用途完全不同：把哈希当 MAC 用会被长度扩展打穿，把快哈希当口令 KDF 用会被 GPU 拖库秒破。本卷讲清边界与实测代价。

<div class="lede">
<div class="lh">本卷速览</div>
<p>哈希回答「内容有没有变」，MAC 回答「内容有没有被有密钥的人改」，KDF 回答「怎么从一份秘密安全地得到多把钥匙」。没有密钥的哈希挡不住主动攻击者：`SHA-256(data)` 任何人都能重算，`SHA-256(key ‖ data)` 会因长度扩展被伪造，所以必须用 HMAC。</p>
<p>口令是另一套问题：人类选的秘密只有 20–40 bit 熵，安全只能靠「故意慢 + 占内存」的 KDF 把每次猜测成本抬到毫秒级。本机实测：Argon2id（19 MiB, t=2）一次 43 ms，PBKDF2-SHA256 600k 轮一次 151 ms，而单次 SHA-256 只有微秒级。</p>
</div>

:::stats
SHA-256 吞吐 | 1.17 GB/s | 本机单线程，openssl speed
HMAC-SHA256 吞吐 | 1.10 GB/s | 1 MB 单缓冲区，Python hmac
HKDF-SHA256 派生 | 122,207 ops/s | 32 字节输出，Extract+Expand
Argon2id 19 MiB | 43.0 ms | m=19456 KiB, t=2, p=1
:::

## 哈希的四个性质，别混成两个

密码学哈希把任意长度输入压成定长输出（SHA-256 为 32 字节）。安全上要区分四条性质，它们的强度要求和失败后果各不相同：

| 性质 | 定义 | 强度要求 | 被破坏的后果 |
|:--|:--|:--|:--|
| 单向（原像抵抗） | 给定 y 难找 x 使 H(x)=y | 2ⁿ | 口令哈希失守、承诺可猜 |
| 第二原像抵抗 | 给定 x 难找 x'≠x 使 H(x)=H(x') | 2ⁿ | 已有签名可被替换原文 |
| 抗碰撞 | 难找任意一对 x≠x' 使 H(x)=H(x') | 2ⁿᐟ² | 伪造证书、篡改镜像、软件供应链攻击 |
| 长度扩展 | 给定 H(M) 可在不知 M 时算 H(M‖pad‖X) | 结构缺陷 | 「哈希+密钥」当 MAC 被伪造 |

「抗碰撞」只需要 2¹²⁸ 次运算（128 位安全强度），但原像仍需 2²⁵⁶ 次。所以 SHA-256 的碰撞安全边界是 128 位，而 SHA-1 只有约 61 位的碰撞难度——SHAttered（2017）用约 9.2×10¹⁸ 次 SHA-1 运算构造出两个 PDF 碰撞；2020 年 S/MIME 伪造 PGP 密钥用的是同一套方法。

<figure>
<svg viewBox="0 0 700 150" role="img" aria-label="哈希性质与安全强度">
  <g font-size="10">
    <text x="14" y="18" font-size="9.5" fill="#9a948d">各算法碰撞强度（位）　越高越好</text>
    <g>
      <text x="150" y="46" text-anchor="end" fill="#454240">MD5</text>
      <rect x="160" y="36" width="18" height="15" rx="2" fill="#c9c3bb"/>
      <text x="186" y="48" fill="#7b7671" font-size="9">≈ 0（2004 年实际碰撞，Flame 2012）</text>
      <text x="150" y="72" text-anchor="end" fill="#454240">SHA-1</text>
      <rect x="160" y="62" width="60" height="15" rx="2" fill="#c98b6f"/>
      <text x="228" y="74" fill="#7b7671" font-size="9">≈ 61（SHAttered 2017）</text>
      <text x="150" y="98" text-anchor="end" fill="#454240">SHA-256 / SHA3-256</text>
      <rect x="160" y="88" width="120" height="15" rx="2" fill="#16636e"/>
      <text x="288" y="100" fill="#454240" font-size="9">128</text>
      <text x="150" y="124" text-anchor="end" fill="#454240">SHA-512 / SHA3-512</text>
      <rect x="160" y="114" width="240" height="15" rx="2" fill="#16636e"/>
      <text x="408" y="126" fill="#454240" font-size="9">256</text>
    </g>
    <line x1="160" y1="134" x2="680" y2="134" stroke="#e4e0da"/>
    <text x="520" y="46" font-size="8.8" fill="#7b7671">128 位是当前的最低门槛</text>
    <text x="520" y="60" font-size="8.8" fill="#7b7671">（NIST SP 800-131A 要求）</text>
  </g>
</svg>

<figcaption>图 1　碰撞强度对比。SHA-1 的「61 位」不是笔误：论文与实测攻击已走到 2⁶³ 量级以下，任何新用途都不应再选它。</figcaption>
</figure>

### SHA 谱系与实测吞吐

| 算法 | 结构 | 输出 | 16 KB 吞吐 | 本机实测 | 选型建议 |
|:--|:--|:--|:--|:--|:--|
| SHA-256 | Merkle–Damgård | 32 B | 1.17 GB/s | `hash-sha256` | 通用默认，兼容性最好 |
| SHA-512 | Merkle–Damgård | 64 B | 0.56 GB/s | `hash-sha512` | 64 位大文件、需要 >128 位强度 |
| SHA3-256 | 海绵（Keccak） | 32 B | 0.35 GB/s | `hash-sha3256` | 新协议、抗长度扩展、标准背书 |
| BLAKE2s-256 | 修改版 ChaCha 结构 | 32 B | 0.45 GB/s | `hash-blake2s` | 软件实现快、无硬件依赖 |
| SHA-1 | Merkle–Damgård | 20 B | 1.47 GB/s | `hash-sha1` | 仅做遗留兼容与对照 |

注意 SHA-1 的吞吐和 SHA-256 同一量级——**速度跟安全性没有关系**，SHA-1 被弃用是因为碰撞攻击的数学进展，不是因为它慢。

## 两种结构：Merkle–Damgård 与海绵

<figure>
<svg viewBox="0 0 700 336" role="img" aria-label="Merkle-Damgard 与海绵结构对比">
  <g font-size="9.5">
    <!-- ========== MD ========== -->
    <text x="14" y="18" font-size="10.3" font-weight="650" fill="#1c1b1a">Merkle–Damgård　（SHA-256 / SHA-512）</text>
    <text x="380" y="18" font-size="9" fill="#7b7671">链值从上一轮输出折回下一轮输入 → 天然串行</text>

    <rect x="20" y="40" width="52" height="30" rx="3" fill="#e8f2f3" stroke="#c8e0e2"/>
    <text x="46" y="59" text-anchor="middle" fill="#16636e" font-size="9">IV</text>
    <path d="M72 55 L94 55" stroke="#c9c3bb" marker-end="url(#ar)"/>

    <rect x="94" y="38" width="64" height="34" rx="4" fill="#5b3fa8"/>
    <text x="126" y="56" text-anchor="middle" fill="#fff" font-size="10" font-weight="600">f</text>
    <text x="126" y="68" text-anchor="middle" fill="#d8cdf0" font-size="7.5">压缩</text>
    <path d="M158 55 L178 55" stroke="#c9c3bb" marker-end="url(#ar)"/>

    <rect x="178" y="41" width="44" height="28" rx="3" fill="#fff" stroke="#e4e0da"/>
    <text x="200" y="59" text-anchor="middle" fill="#454240" font-size="9">h₁</text>
    <path d="M222 55 L246 55" stroke="#c9c3bb" marker-end="url(#ar)"/>

    <rect x="246" y="38" width="64" height="34" rx="4" fill="#5b3fa8"/>
    <text x="278" y="56" text-anchor="middle" fill="#fff" font-size="10" font-weight="600">f</text>
    <text x="278" y="68" text-anchor="middle" fill="#d8cdf0" font-size="7.5">压缩</text>
    <path d="M310 55 L330 55" stroke="#c9c3bb" marker-end="url(#ar)"/>

    <rect x="330" y="41" width="44" height="28" rx="3" fill="#fff" stroke="#e4e0da"/>
    <text x="352" y="59" text-anchor="middle" fill="#454240" font-size="9">h₂</text>
    <path d="M374 55 L398 55" stroke="#c9c3bb" marker-end="url(#ar)"/>

    <rect x="398" y="38" width="64" height="34" rx="4" fill="#5b3fa8"/>
    <text x="430" y="56" text-anchor="middle" fill="#fff" font-size="10" font-weight="600">f</text>
    <text x="430" y="68" text-anchor="middle" fill="#d8cdf0" font-size="7.5">压缩</text>
    <path d="M462 55 L482 55" stroke="#c9c3bb" marker-end="url(#ar)"/>

    <rect x="482" y="41" width="64" height="28" rx="3" fill="#1f6b4f"/>
    <text x="514" y="59" text-anchor="middle" fill="#fff" font-size="9">digest</text>

    <!-- 消息块从下方进入 -->
    <rect x="98" y="104" width="56" height="22" rx="3" fill="#fff" stroke="#e4e0da"/>
    <text x="126" y="119" text-anchor="middle" fill="#454240" font-size="9">M₁</text>
    <path d="M126 104 L126 74" stroke="#c9c3bb" marker-end="url(#ar)"/>

    <rect x="250" y="104" width="56" height="22" rx="3" fill="#fff" stroke="#e4e0da"/>
    <text x="278" y="119" text-anchor="middle" fill="#454240" font-size="9">M₂</text>
    <path d="M278 104 L278 74" stroke="#c9c3bb" marker-end="url(#ar)"/>

    <rect x="402" y="104" width="56" height="22" rx="3" fill="#fff" stroke="#e4e0da"/>
    <text x="430" y="119" text-anchor="middle" fill="#454240" font-size="9">M₃‖pad</text>
    <path d="M430 104 L430 74" stroke="#c9c3bb" marker-end="url(#ar)"/>

    <text x="14" y="150" font-size="9.2" fill="#7b7671">每个消息块与前一块的链值一起送入压缩函数，串行不可并行。</text>
    <text x="14" y="166" font-size="9.2" fill="#a8431f">弱点：长度扩展——给定 H(M)，可在不知道 M 的情况下算出 H(M ‖ pad ‖ X)。</text>

    <!-- ========== Sponge ========== -->
    <line x1="14" y1="182" x2="686" y2="182" stroke="#efece7"/>
    <text x="14" y="204" font-size="10.3" font-weight="650" fill="#1c1b1a">海绵结构　（SHA-3 / Keccak-f[1600]）</text>
    <text x="380" y="204" font-size="9" fill="#7b7671">容量部分永不进入输出 → 免疫长度扩展</text>

    <!-- 三个状态块 -->
    <g>
      <rect x="40" y="218" width="100" height="58" rx="3" fill="#fff" stroke="#c9c3bb"/>
      <rect x="40" y="218" width="100" height="18" fill="#e4e0da"/>
      <rect x="40" y="236" width="100" height="40" fill="#5b3fa8"/>
      <text x="90" y="231" text-anchor="middle" font-size="7.8" fill="#6f6a64">c = 512（保密）</text>
      <text x="90" y="259" text-anchor="middle" font-size="7.8" fill="#fff">r = 1088</text>
    </g>
    <path d="M140 247 L166 247" stroke="#8f8899" stroke-width="1.3" marker-end="url(#ar)"/>
    <text x="154" y="240" text-anchor="middle" font-size="8" fill="#5b3fa8">f</text>

    <g>
      <rect x="172" y="218" width="100" height="58" rx="3" fill="#fff" stroke="#c9c3bb"/>
      <rect x="172" y="218" width="100" height="18" fill="#e4e0da"/>
      <rect x="172" y="236" width="100" height="40" fill="#5b3fa8"/>
      <text x="222" y="231" text-anchor="middle" font-size="7.8" fill="#6f6a64">c = 512（保密）</text>
      <text x="222" y="259" text-anchor="middle" font-size="7.8" fill="#fff">r = 1088</text>
    </g>
    <path d="M272 247 L298 247" stroke="#8f8899" stroke-width="1.3" marker-end="url(#ar)"/>
    <text x="286" y="240" text-anchor="middle" font-size="8" fill="#5b3fa8">f</text>

    <g>
      <rect x="304" y="218" width="100" height="58" rx="3" fill="#fff" stroke="#c9c3bb"/>
      <rect x="304" y="218" width="100" height="18" fill="#e4e0da"/>
      <rect x="304" y="236" width="100" height="40" fill="#5b3fa8"/>
      <text x="354" y="231" text-anchor="middle" font-size="7.8" fill="#6f6a64">c = 512（保密）</text>
      <text x="354" y="259" text-anchor="middle" font-size="7.8" fill="#fff">r = 1088</text>
    </g>

    <!-- 输入 P 从下方 XOR 进 rate -->
    <path d="M90 306 L90 280" stroke="#16636e" marker-end="url(#ar)"/>
    <text x="90" y="318" text-anchor="middle" font-size="8.5" fill="#16636e">P₁ ⊕</text>
    <path d="M222 306 L222 280" stroke="#16636e" marker-end="url(#ar)"/>
    <text x="222" y="318" text-anchor="middle" font-size="8.5" fill="#16636e">P₂ ⊕</text>
    <path d="M354 306 L354 280" stroke="#16636e" marker-end="url(#ar)"/>
    <text x="354" y="318" text-anchor="middle" font-size="8.5" fill="#16636e">P₃ ⊕</text>

    <!-- 输出 -->
    <path d="M404 254 L442 254" stroke="#1f6b4f" marker-end="url(#ar)"/>
    <text x="450" y="250" font-size="8.5" fill="#1f6b4f">输出 Z₀ Z₁ …</text>
    <text x="450" y="266" font-size="8" fill="#7b7671">只挤速率部分</text>

    <!-- 说明 -->
    <rect x="450" y="218" width="236" height="30" rx="4" fill="#e9f3ee" stroke="#cbe3d7" opacity="0"/>
    <text x="520" y="216" font-size="8.6" fill="#4d6058">为什么没有长度扩展</text>
    <text x="520" y="230" font-size="8.2" fill="#4d6058">容量 c 从不进入输出，</text>
    <text x="520" y="242" font-size="8.2" fill="#4d6058">攻击者拿不到内部状态。</text>
  </g>
</svg>
<figcaption>图 2　两种哈希结构。MD 的链式结构带来长度扩展弱点——这正是 HMAC 存在的理由；海绵结构把容量部分藏起来，从设计上消除了这个问题。</figcaption>
</figure>

Merkle–Damgård 的核心是 `hᵢ = f(hᵢ₋₁, Mᵢ)`：每个消息块和前一块的输出一起进压缩函数。这个结构让哈希天然串行、也天然带长度扩展：给定最终输出 h，攻击者可以从最后一个分组继续「喂」新的块，得到 `H(M ‖ pad ‖ X)`，全程不需要知道 M 的内容。

海绵结构（SHA-3、SHAKE）把内部状态分成速率 r 与容量 c 两部分：输入只挤进速率、只从速率输出，容量 c 从不暴露。想要做长度扩展，就得知道容量部分的内部状态，从输出反推不出来。这也是为什么 SHA-3 天然免疫长度扩展、而 SHA-2 需要 HMAC 来补。

## 长度扩展与 HMAC：为什么必须有带密钥的哈希

<figure>
<svg viewBox="0 0 700 252" role="img" aria-label="HMAC 构造数据流">
  <g font-size="10">
    <text x="14" y="18" font-size="9.5" fill="#9a948d">HMAC(K, M)　两把由 K 派生的内/外填充，夹住两次哈希</text>

    <!-- 输入行 -->
    <rect x="24" y="40" width="150" height="28" rx="4" fill="#f1edf9" stroke="#d9cff0"/>
    <text x="99" y="58" text-anchor="middle" fill="#5b3fa8" font-weight="600">K ⊕ ipad（64 B）</text>
    <path d="M174 54 L204 54" stroke="#8f8899" marker-end="url(#ar)"/>
    <rect x="206" y="40" width="70" height="28" rx="4" fill="#fff" stroke="#e4e0da"/>
    <text x="241" y="58" text-anchor="middle" fill="#454240">‖</text>
    <rect x="290" y="40" width="150" height="28" rx="4" fill="#e8f2f3" stroke="#c8e0e2"/>
    <text x="365" y="58" text-anchor="middle" fill="#16636e">M（任意长）</text>
    <path d="M440 54 L476 54" stroke="#8f8899" marker-end="url(#ar)"/>
    <rect x="478" y="36" width="98" height="36" rx="5" fill="#16636e"/>
    <text x="527" y="50" text-anchor="middle" fill="#fff" font-size="9.6" font-weight="600">H 内层</text>
    <text x="527" y="64" text-anchor="middle" fill="#c9e0e3" font-size="8">SHA-256</text>
    <path d="M576 54 L606 54" stroke="#8f8899" marker-end="url(#ar)"/>
    <rect x="608" y="40" width="70" height="28" rx="4" fill="#fff" stroke="#e4e0da"/>
    <text x="643" y="58" text-anchor="middle" fill="#454240" font-size="9.4">inner = 32 B</text>

    <!-- 第二行 -->
    <path d="M643 68 L643 98 L32 98 L32 116" stroke="#8f8899" fill="none" stroke-dasharray="3 3" marker-end="url(#ar)"/>
    <rect x="24" y="118" width="150" height="28" rx="4" fill="#f1edf9" stroke="#d9cff0"/>
    <text x="99" y="136" text-anchor="middle" fill="#5b3fa8" font-weight="600">K ⊕ opad（64 B）</text>
    <path d="M174 132 L204 132" stroke="#8f8899" marker-end="url(#ar)"/>
    <rect x="206" y="118" width="70" height="28" rx="4" fill="#fff" stroke="#e4e0da"/>
    <text x="241" y="136" text-anchor="middle" fill="#454240">‖</text>
    <path d="M276 132 L284 132" stroke="#8f8899"/>
    <rect x="290" y="118" width="150" height="28" rx="4" fill="#f1edf9" stroke="#d9cff0"/>
    <text x="365" y="136" text-anchor="middle" fill="#5b3fa8">inner（32 B）</text>
    <path d="M440 132 L476 132" stroke="#8f8899" marker-end="url(#ar)"/>
    <rect x="478" y="114" width="98" height="36" rx="5" fill="#16636e"/>
    <text x="527" y="128" text-anchor="middle" fill="#fff" font-size="9.6" font-weight="600">H 外层</text>
    <text x="527" y="142" text-anchor="middle" fill="#c9e0e3" font-size="8">SHA-256</text>
    <path d="M576 132 L606 132" stroke="#8f8899" marker-end="url(#ar)"/>
    <rect x="608" y="118" width="70" height="28" rx="4" fill="#1f6b4f"/>
    <text x="643" y="136" text-anchor="middle" fill="#fff" font-size="9.4">HMAC 32 B</text>

    <text x="24" y="182" font-size="9.2" fill="#7b7671">为什么不能直接 H(K ‖ M)：MD 结构下，攻击者拿到 H(K ‖ M) 后可继续压缩，算出 H(K ‖ M ‖ pad ‖ X)，无需知道 K。</text>
    <text x="24" y="200" font-size="9.2" fill="#7b7671">HMAC 的内外两次填充让扩展路径必须穿过外层哈希，而外层密钥 opad 从未出现在任何输出里。</text>
    <rect x="24" y="212" width="652" height="28" rx="4" fill="#faf8f5" stroke="#e4e0da"/>
    <text x="36" y="230" font-size="9.2" fill="#454240">本机实测：HMAC-SHA256 1.10 GB/s（1 MB 单缓冲区）　·　校验 MAC 必须用常量时间比较</text>
  </g>
</svg>
<figcaption>图 3　HMAC 构造。内层把密钥混入、外层再压一次，任何不知道 K 的人都无法计算或扩展输出；这是「哈希 + 密钥」当 MAC 的唯二正确做法之一（另一个是 KMAC / BLAKE3 keyed mode）。</figcaption>
</figure>

<div class="formula">
<b>HMAC</b>　HMAC(K, M) = H( (K ⊕ opad) ‖ H( (K ⊕ ipad) ‖ M ) )<br>
ipad = 0x36 重复到块长，opad = 0x5c 重复到块长；短密钥先用 0 补齐到块长（SHA-256 为 64 B）。
</div>

长度扩展不是理论玩具：2019 年一套针对 Flickr API 的签名绕过、以及更早的多个网页框架，都利用了 `MD5/SHA1(secret ‖ message)` 这种自定义签名。**结论：需要防篡改就用 HMAC（或 AEAD），永远不要 `H(key ‖ data)`。**

## HKDF：把一份密钥安全地拆成很多把

「一个主密钥派生出加密钥、认证钥、nonce 前缀」是协议里的常规需求。直接写 `SHA-256(master ‖ label)` 有三个问题：输出长度固定、各用途之间缺乏域分离、主密钥熵分布不一定均匀。HKDF（RFC 5869）用两步解决：

<figure>
<svg viewBox="0 0 700 248" role="img" aria-label="HKDF 两步：Extract 与 Expand">
  <g font-size="10">
    <text x="14" y="18" font-size="9.5" fill="#9a948d">HKDF-Extract 归一化熵　→　HKDF-Expand 按 info 标签派生多把子密钥</text>

    <!-- Extract -->
    <rect x="24" y="40" width="150" height="30" rx="4" fill="#e8f2f3" stroke="#c8e0e2"/>
    <text x="99" y="59" text-anchor="middle" fill="#16636e" font-size="9.4">IKM（主密钥 / DH 共享值）</text>
    <rect x="24" y="80" width="150" height="30" rx="4" fill="#fff" stroke="#e4e0da"/>
    <text x="99" y="99" text-anchor="middle" fill="#454240" font-size="9.4">salt（盐，可选）</text>
    <path d="M174 55 L196 55 L196 70" stroke="#8f8899" fill="none"/>
    <path d="M174 95 L196 95 L196 80" stroke="#8f8899" fill="none"/>
    <path d="M196 75 L224 75" stroke="#8f8899" marker-end="url(#ar)"/>
    <rect x="226" y="54" width="120" height="42" rx="5" fill="#5b3fa8"/>
    <text x="286" y="72" text-anchor="middle" fill="#fff" font-size="9.6" font-weight="600">HKDF-Extract</text>
    <text x="286" y="86" text-anchor="middle" fill="#d8cdf0" font-size="8">HMAC(salt, IKM)</text>
    <path d="M346 75 L376 75" stroke="#8f8899" marker-end="url(#ar)"/>
    <rect x="378" y="56" width="66" height="38" rx="5" fill="#f1edf9" stroke="#d9cff0"/>
    <text x="411" y="73" text-anchor="middle" fill="#5b3fa8" font-size="9.2" font-weight="600">PRK</text>
    <text x="411" y="86" text-anchor="middle" fill="#7b7671" font-size="7.8">32 B 伪随机</text>

    <!-- Expand 三路 -->
    <path d="M444 75 L470 75 L470 150 L494 150" stroke="#8f8899" fill="none"/>
    <path d="M470 75 L470 196 L494 196" stroke="#8f8899" fill="none" stroke-dasharray="3 3"/>
    <text x="482" y="142" font-size="8" fill="#7b7671">info=</text>
    <text x="482" y="153" font-size="8" fill="#5b3fa8">"enc"</text>
    <text x="482" y="187" font-size="8" fill="#5b3fa8">"mac"</text>

    <g>
      <rect x="496" y="52" width="176" height="40" rx="5" fill="#16636e"/>
      <text x="584" y="70" text-anchor="middle" fill="#fff" font-size="9.4" font-weight="600">HKDF-Expand(PRK, info, 32)</text>
      <text x="584" y="84" text-anchor="middle" fill="#c9e0e3" font-size="8">HMAC(PRK, info ‖ 0x01)</text>
    </g>
    <rect x="496" y="130" width="176" height="40" rx="5" fill="#16636e"/>
    <text x="584" y="148" text-anchor="middle" fill="#fff" font-size="9.4" font-weight="600">Expand(PRK, "enc", 32)</text>
    <text x="584" y="162" text-anchor="middle" fill="#c9e0e3" font-size="8">= 数据加密密钥</text>
    <rect x="496" y="178" width="176" height="40" rx="5" fill="#16636e"/>
    <text x="584" y="196" text-anchor="middle" fill="#fff" font-size="9.4" font-weight="600">Expand(PRK, "mac", 32)</text>
    <text x="584" y="210" text-anchor="middle" fill="#c9e0e3" font-size="8">= 认证密钥（互不可推导）</text>
    <path d="M444 75 L470 75" stroke="#8f8899" fill="none"/>
    <path d="M470 75 L494 75" stroke="#8f8899" fill="none" marker-end="url(#ar)"/>

    <text x="24" y="234" font-size="9.2" fill="#7b7671">本机实测：HKDF-SHA256 派生 32 B 约 122,207 ops/s（Python hmac 实现）；TLS 1.3 的密钥调度全程建立在 HKDF 上。</text>
  </g>
</svg>
<figcaption>图 4　HKDF 的 Extract / Expand 两步。Extract 不保证输出均匀吗？它只保证「提取出伪随机 PRK」；真正把字节变成长度任意、用途隔离的子密钥是靠 Expand 的 info 参数——所以 info 必须写清用途与上下文。</figcaption>
</figure>

- **Extract**：`PRK = HMAC(salt, IKM)`。把不均匀的输入熵归一化成定长伪随机密钥，salt 可以是公开的。
- **Expand**：`OKM = T₁ ‖ T₂ ‖ …`，其中 `Tᵢ = HMAC(PRK, Tᵢ₋₁ ‖ info ‖ i)`。每次多输出一个块就多一次 HMAC，所以有长度上限（255 × 哈希长度）。

**工程约束**：`info` 或 `salt` 任一为空、或两把子密钥用相同 info，都等于把它们绑死在一起。TLS 1.3 的 `HKDF-Expand-Label(Secret, Label, Context, Length)` 把握手上下文哈希也塞进 Context，正是为了防止把一条连接的密钥挪到另一条连接用。

## 口令 KDF：慢是功能，不是缺陷

口令的熵太低，普通哈希每秒可试上亿次。口令 KDF 的目标是让**每次猜测**都付出毫秒级时间或几十 MiB 内存，从而把离线爆破成本抬到不可接受。

| 算法 | 推荐参数（OWASP 2024 / 本机实测） | 单次耗时 | 内存 | 抗 GPU/ASIC | 说明 |
|:--|:--|:--|:--|:--|:--|
| Argon2id | m=19 MiB, t=2, p=1 | 43.0 ms | 19 MiB | 最强（内存硬） | 首选；PHC 2015 冠军，RFC 9106 |
| Argon2id（高配） | m=64 MiB, t=3, p=1 | 190.9 ms | 64 MiB | 最强 | 登录延迟预算允许时优先 |
| scrypt | N=2¹⁵, r=8, p=1 | 90.8 ms | 32 MiB | 强（内存硬） | 次选；参数调不好会退化 |
| scrypt（高配） | N=2¹⁷, r=8, p=1 | 485.4 ms | 128 MiB | 强 | 内存受限环境慎用 |
| PBKDF2-HMAC-SHA256 | 600,000 轮 | 151.1 ms | 极小 | 弱（计算硬，GPU 友好） | 仅为兼容 FIPS 合规保留 |
| bcrypt | cost=12 | 未测 | 小 | 中 | 72 字节截断；老系统常见 |

<figure>
<svg viewBox="0 0 700 286" role="img" aria-label="口令 KDF 单次耗时实测对比">
  <g font-size="10">
    <text x="14" y="18" font-size="9.5" fill="#9a948d">ms　单次派生耗时（越低越快，但口令场景「越慢越安全」）　本机单线程中位数</text>
    <!-- 网格 0..200ms, x 从 196 到 676，每 48px = 20ms -->
    <g stroke="#efece7">
      <line x1="196" y1="30" x2="196" y2="206"/>
      <line x1="292" y1="30" x2="292" y2="206"/>
      <line x1="388" y1="30" x2="388" y2="206"/>
      <line x1="484" y1="30" x2="484" y2="206"/>
      <line x1="580" y1="30" x2="580" y2="206"/>
      <line x1="676" y1="30" x2="676" y2="206"/>
    </g>
    <g fill="#9a948d" font-size="8.5" text-anchor="middle">
      <text x="196" y="220">0</text><text x="292" y="220">40</text><text x="388" y="220">80</text>
      <text x="484" y="220">120</text><text x="580" y="220">160</text><text x="676" y="220">200</text>
    </g>

    <text x="186" y="44" text-anchor="end" fill="#454240" font-size="9.2">Argon2id 19 MiB t=2</text>
    <rect x="196" y="34" width="103.2" height="14" rx="2" fill="#16636e"/>
    <text x="307" y="45" font-size="8.4" fill="#16636e">43.0</text>

    <text x="186" y="66" text-anchor="end" fill="#454240" font-size="9.2">Argon2id 47 MiB t=1</text>
    <rect x="196" y="56" width="131.8" height="14" rx="2" fill="#16636e"/>
    <text x="336" y="67" font-size="8.4" fill="#16636e">54.9</text>

    <text x="186" y="88" text-anchor="end" fill="#454240" font-size="9.2">Argon2id 64 MiB t=3</text>
    <rect x="196" y="78" width="196" height="14" rx="2" fill="#16636e"/>
    <text x="400" y="89" font-size="8.4" fill="#16636e">190.9</text>

    <text x="186" y="110" text-anchor="end" fill="#454240" font-size="9.2">scrypt N=2¹⁵ r=8 p=1</text>
    <rect x="196" y="100" width="218" height="14" rx="2" fill="#5b3fa8"/>
    <text x="422" y="111" font-size="8.4" fill="#5b3fa8">90.8（32 MiB 内存）</text>

    <text x="186" y="132" text-anchor="end" fill="#454240" font-size="9.2">scrypt N=2¹⁷ r=8 p=1</text>
    <rect x="196" y="122" width="676" height="14" rx="2" fill="#8f78cd"/>
    <text x="668" y="133" font-size="8.4" fill="#fff" text-anchor="end">485.4（128 MiB，已超出 200 ms 刻度）</text>

    <text x="186" y="154" text-anchor="end" fill="#454240" font-size="9.2">PBKDF2-SHA256 210k</text>
    <rect x="196" y="144" width="127.7" height="14" rx="2" fill="#a8431f"/>
    <text x="331" y="155" font-size="8.4" fill="#a8431f">53.2（几乎不占内存）</text>

    <text x="186" y="176" text-anchor="end" fill="#454240" font-size="9.2">PBKDF2-SHA256 600k</text>
    <rect x="196" y="166" width="362.6" height="14" rx="2" fill="#a8431f"/>
    <text x="566" y="177" font-size="8.4" fill="#a8431f">151.1（几乎不占内存）</text>

    <line x1="196" y1="206" x2="676" y2="206" stroke="#e0dcd6"/>
    <text x="14" y="248" font-size="9" fill="#7b7671">耗时不是唯一：内存硬参数让 GPU/ASIC 无法靠堆并行度摊薄成本；PBKDF2 再慢也能被显卡 1 万倍并发碾压。</text>
    <text x="14" y="264" font-size="9" fill="#7b7671">选型：能上 Argon2id 就上（≥19 MiB, t=2）；合规只认 PBKDF2 时用 600k 轮并接受 GPU 风险；每个用户独立随机盐。</text>
    <text x="14" y="280" font-size="9" fill="#9a948d">来源：附录 A 台账 kdf-argon2id-* / kdf-scrypt-* / kdf-pbkdf2-*，2026-12-18，hashlib / argon2-cffi，单线程中位数（n=3）。</text>
  </g>
</svg>
<figcaption>图 5　口令 KDF 单次耗时实测。注意横轴截断：scrypt N=2¹⁷ 为 485.4 ms，条形画满并超出刻度；比较 KDF 必须同时看时间与内存。</figcaption>
</figure>

:::warn 三个高频错误
1. 用 `SHA-256(password)` 或 `SHA-256(salt ‖ password)` 入库——太快，GPU 可每秒百亿次猜测（详见第 09 卷、第 14 卷 LastPass 2022）。
2. 全库共用同一个盐，或用固定盐；正确做法是每用户至少 16 字节随机盐，与哈希一起存。
3. 把慢哈希用到「每次请求都验」的 API Key 上，导致登录接口天然成为 DoS 放大器；API Key 应高熵随机、直接查哈希表（常量时间比较）。
:::

## 工程清单

:::cards
防篡改用 HMAC / AEAD | 绝不用 `SHA-256(key ‖ data)`（长度扩展）；HMAC 的密钥至少等于哈希输出长度。
派生必写 info | 用 HKDF，按用途给不同 info（"enc" / "mac" / "nonce"）并附上下文；不要用主密钥直接加密。
口令用 Argon2id | 参数 ≥19 MiB, t=2, p=1；每用户唯一盐；需要 pepper 就放 KMS/HSM，不入库。
比较必须常量时间 | 校验 MAC、签名、票据一律用 `hmac.compare_digest`，不要用 `==` 短路比较。
算法退役清单 | MD5、SHA-1 禁止新用途；SHA-256 满足 128 位碰撞安全，长期归档可上 SHA-512/SHA3-256。
别把哈希当加密 | 哈希不可逆不等于加密；需要保密用 AEAD，需要校验完整性用 HMAC。
:::

## 结论

1. 哈希、MAC、KDF 是三种不同原语：哈希无密钥、MAC 带密钥、KDF 带目的；混用的代价分别是长度扩展、口令爆破与密钥串用。
2. 结构决定上限：MD 易受长度扩展，所以 SHA-2 体系必须配 HMAC；海绵结构从设计上免疫，但吞吐只有 SHA-256 的约 30%（本机 0.35 vs 1.17 GB/s）。
3. 口令安全是成本对抗：Argon2id 19 MiB 单次 43.0 ms、PBKDF2 600k 151.1 ms；选型优先内存硬，合规只认 PBKDF2 时接受 GPU 劣势。

**边界**：本卷吞吐与 KDF 耗时为 Intel i5-1038NG7 + macOS 15.6 单线程实测（2026-12-18），Argon2id 用 argon2-cffi、PBKDF2/scrypt 用 Python hashlib、HMAC/HKDF 用 Python hmac；换 CPU 或库实现数值会变，量级与排序保持一致。bcrypt 因环境未装库未测，表格只列参数建议。

---

<div class="lede">
<div class="lh">下一卷 · 05 随机数与密钥生成</div>
<p>算法、填充、密钥长度全部正确，随机数坏一次照样全盘归零：Debian OpenSSL 只产生 32768 种密钥、Android Bitcoin 钱包重用 nonce、Profanity 靓号钱包 2022 年一夜损失 330 万美元。下一卷讲熵从哪来、怎么用、以及为什么 CSPRNG 也会失效。</p>
</div>
