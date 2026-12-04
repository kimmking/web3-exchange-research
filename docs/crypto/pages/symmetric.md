# 对称加密与哈希

> 公钥算法负责建立信任，真正加密数据的永远是 AES 或 ChaCha20。一条 TLS 连接里对称运算占 99% 以上的 CPU 时间，而密码学史上造成最大面积数据泄露的漏洞——WEP、BEAST、GCM nonce 复用——全部出在这一层。这一页讲结构、模式、哈希，以及为什么 AEAD 之后不该再手工组合「加密 + MAC」。

<div class="lede">
<div class="lh">本页速览</div>
<p>对称加密只有两个设计目标：把数据打成一团看上去随机的字节，并让任何改动都能被检测到。前者靠分组密码或流密码，后者靠认证标签。把两件事分开做（先加密再算 MAC）在理论上可行，在工程上容易出错，所以 TLS 1.3 只允许 AEAD。</p>
<p>哈希则是另一套体系：它不加密，只做单向压缩，用于完整性、口令、密钥派生和签名。这里最容易犯的错是把「抗碰撞」当成「防篡改」——没有密钥的哈希挡不住主动攻击者。</p>
</div>

:::stats
AES-128-GCM | 5.04 GB/s | 本机单线程，16 KB 块
ChaCha20-Poly1305 | 1.77 GB/s | 无 AES-NI 时更稳定
SHA-256 吞吐 | 1.17 GB/s | 哈希通常比加密慢
GCM nonce 上限 | 2³² 次 | 随机 96-bit nonce 的安全边界
:::

## AEAD：一个接口解决两件事

AEAD（Authenticated Encryption with Associated Data）把加密和认证合成一次运算，输出密文加一个认证标签。它的关键性质是：**先验证标签，再解密**。任何篡改都会在解密前被发现，攻击者拿不到任何解密预言机。

| 组合方式 | 安全性 | 问题 |
|:--|:--|:--|
| Encrypt-then-MAC | 可证明安全 | 需要两把密钥、两种算法、正确的顺序，容易配错 |
| MAC-then-Encrypt | 不安全 | 解密前无法验证，催生 padding oracle（POODLE、Lucky13） |
| Encrypt-and-MAC | 不安全 | MAC 泄露明文结构，且无法防选择密文攻击 |
| **AEAD** | 可证明安全 | 单一接口、单一密钥、单一 nonce，误用空间最小 |

TLS 1.3 直接把 CBC 模式和「手工 MAC」全部删除，只保留三个 AEAD 套件：`TLS_AES_128_GCM_SHA256`、`TLS_AES_256_GCM_SHA384`、`TLS_CHACHA20_POLY1305_SHA256`。这不是偏好，是二十年漏洞史的结论。

## AES：四步轮函数，重复十次

AES 把 128 位数据排成 4×4 字节矩阵，每轮做四个操作：字节代换（非线性）、行移位（扩散）、列混合（扩散）、轮密钥加（引入密钥）。128 位密钥跑 10 轮，256 位跑 14 轮。

<figure>
<svg viewBox="0 0 700 300" role="img" aria-label="AES 一轮的结构">
  <g font-size="10.5">
    <!-- 输入 state -->
    <text x="14" y="26" font-size="9.5" fill="#9a948d" font-family="ui-monospace,monospace">STATE 4×4 bytes</text>
    <g>
      <rect x="14" y="34" width="96" height="96" fill="#f1edf9" stroke="#d9cff0"/>
      <line x1="38" y1="34" x2="38" y2="130" stroke="#d9cff0"/>
      <line x1="62" y1="34" x2="62" y2="130" stroke="#d9cff0"/>
      <line x1="86" y1="34" x2="86" y2="130" stroke="#d9cff0"/>
      <line x1="14" y1="58" x2="110" y2="58" stroke="#d9cff0"/>
      <line x1="14" y1="82" x2="110" y2="82" stroke="#d9cff0"/>
      <line x1="14" y1="106" x2="110" y2="106" stroke="#d9cff0"/>
      <text x="26" y="50" font-size="9" fill="#5b3fa8" font-family="ui-monospace,monospace">s00</text>
      <text x="50" y="50" font-size="9" fill="#5b3fa8" font-family="ui-monospace,monospace">s01</text>
      <text x="74" y="50" font-size="9" fill="#5b3fa8" font-family="ui-monospace,monospace">s02</text>
      <text x="98" y="50" font-size="9" fill="#5b3fa8" font-family="ui-monospace,monospace">s03</text>
      <text x="26" y="74" font-size="9" fill="#5b3fa8" font-family="ui-monospace,monospace">s10</text>
      <text x="50" y="74" font-size="9" fill="#5b3fa8" font-family="ui-monospace,monospace">s11</text>
      <text x="74" y="74" font-size="9" fill="#5b3fa8" font-family="ui-monospace,monospace">s12</text>
      <text x="98" y="74" font-size="9" fill="#5b3fa8" font-family="ui-monospace,monospace">s13</text>
      <text x="26" y="98" font-size="9" fill="#5b3fa8" font-family="ui-monospace,monospace">s20</text>
      <text x="50" y="98" font-size="9" fill="#5b3fa8" font-family="ui-monospace,monospace">s21</text>
      <text x="74" y="98" font-size="9" fill="#5b3fa8" font-family="ui-monospace,monospace">s22</text>
      <text x="98" y="98" font-size="9" fill="#5b3fa8" font-family="ui-monospace,monospace">s23</text>
      <text x="26" y="122" font-size="9" fill="#5b3fa8" font-family="ui-monospace,monospace">s30</text>
      <text x="50" y="122" font-size="9" fill="#5b3fa8" font-family="ui-monospace,monospace">s31</text>
      <text x="74" y="122" font-size="9" fill="#5b3fa8" font-family="ui-monospace,monospace">s32</text>
      <text x="98" y="122" font-size="9" fill="#5b3fa8" font-family="ui-monospace,monospace">s33</text>
    </g>

    <path d="M112 82 L136 82" stroke="#c9c3bb" marker-end="url(#ar)"/>

    <!-- SubBytes -->
    <rect x="136" y="34" width="112" height="96" rx="5" fill="#fff" stroke="#e4e0da"/>
    <text x="144" y="52" font-size="10" font-weight="650" fill="#1c1b1a">SubBytes</text>
    <text x="144" y="70" font-size="9.3" fill="#7b7671">每个字节查</text>
    <text x="144" y="84" font-size="9.3" fill="#7b7671">S-box（GF 求逆</text>
    <text x="144" y="98" font-size="9.3" fill="#7b7671">+ 仿射变换）</text>
    <text x="144" y="118" font-size="9" fill="#a8431f">唯一非线性步骤</text>

    <path d="M248 82 L272 82" stroke="#c9c3bb" marker-end="url(#ar)"/>

    <!-- ShiftRows -->
    <rect x="272" y="34" width="128" height="96" rx="5" fill="#fff" stroke="#e4e0da"/>
    <text x="280" y="52" font-size="10" font-weight="650" fill="#1c1b1a">ShiftRows</text>
    <g stroke="#5b3fa8" stroke-width="1.2" fill="none">
      <path d="M290 64 L330 64" stroke-dasharray="0"/>
      <path d="M322 82 L290 82" marker-end="url(#ar)"/>
      <path d="M330 100 L282 100" marker-end="url(#ar)"/>
      <path d="M334 118 L274 118" marker-end="url(#ar)"/>
    </g>
    <text x="280" y="136" font-size="9" fill="#7b7671">行 0/1/2/3 循环左移 0/1/2/3 格</text>

    <path d="M400 82 L424 82" stroke="#c9c3bb" marker-end="url(#ar)"/>

    <!-- MixColumns -->
    <rect x="424" y="34" width="118" height="96" rx="5" fill="#fff" stroke="#e4e0da"/>
    <text x="432" y="52" font-size="10" font-weight="650" fill="#1c1b1a">MixColumns</text>
    <text x="432" y="70" font-size="9.3" fill="#7b7671">每列乘固定</text>
    <text x="432" y="84" font-size="9.3" fill="#7b7671">矩阵（GF(2^8)）</text>
    <text x="432" y="102" font-size="9.3" fill="#7b7671">把 1 字节扩散到</text>
    <text x="432" y="116" font-size="9.3" fill="#7b7671">整列 4 字节</text>

    <path d="M542 82 L566 82" stroke="#c9c3bb" marker-end="url(#ar)"/>

    <!-- AddRoundKey -->
    <rect x="566" y="34" width="120" height="96" rx="5" fill="#e8f2f3" stroke="#c8e0e2"/>
    <text x="574" y="52" font-size="10" font-weight="650" fill="#16636e">AddRoundKey</text>
    <text x="574" y="70" font-size="9.3" fill="#7b7671">与本轮子密钥</text>
    <text x="574" y="84" font-size="9.3" fill="#7b7671">逐字节 XOR</text>
    <text x="574" y="104" font-size="9" fill="#16636e">密钥在这里进入</text>

    <!-- 轮数与密钥扩展 -->
    <line x1="14" y1="146" x2="686" y2="146" stroke="#efece7"/>
    <text x="14" y="166" font-size="10.3" font-weight="650" fill="#1c1b1a">密钥扩展</text>
    <text x="14" y="184" font-size="9.8" fill="#7b7671">128 位密钥 → 11 组 128 位子密钥（10 轮 + 初始），256 位 → 15 组</text>
    <text x="14" y="202" font-size="9.8" fill="#7b7671">子密钥由前一组经 RotWord / SubWord / Rcon 递推得到，不可逆推主密钥</text>

    <text x="380" y="166" font-size="10.3" font-weight="650" fill="#1c1b1a">性能来自硬件</text>
    <text x="380" y="184" font-size="9.8" fill="#7b7671">AES-NI 把一轮压成一条指令（aesenc），吞吐提升 10–30 倍</text>
    <text x="380" y="202" font-size="9.8" fill="#7b7671">无 AES-NI 的设备（老 ARM、部分嵌入式）上 AES 会明显变慢</text>

    <!-- 底部提示 -->
    <rect x="14" y="222" width="672" height="60" rx="6" fill="#faf8f5" stroke="#e4e0da"/>
    <text x="28" y="242" font-size="10" font-weight="650" fill="#454240">安全性依赖</text>
    <text x="28" y="260" font-size="9.8" fill="#454240">① S-box 的非线性（抗线性/差分密码分析）　② 10 轮足以让每个输出字节依赖全部输入字节　③ 密钥扩展保证轮密钥之间无简单线性关系</text>
    <text x="28" y="276" font-size="9.8" fill="#9a948d">已知最强的理论攻击对完整 AES-128 仍是穷举（2¹²⁸），AES-256 的相关密钥攻击需 2⁹⁹ 时间和 2⁵⁶ 选择明文，不构成实际威胁。</text>
  </g>
</svg>
<figcaption>图 1　AES 的一轮。SubBytes 提供非线性，ShiftRows 与 MixColumns 提供扩散（雪崩效应），AddRoundKey 注入密钥。最后一轮省略 MixColumns。</figcaption>
</figure>

AES 本身很少被攻击，出问题的几乎都是**模式**。四种模式的差别只有一件事：如何把「重复使用同一把密钥」变成安全的多块加密。

<figure>
<svg viewBox="0 0 700 400" role="img" aria-label="ECB CBC CTR GCM 四种模式对比">
  <g font-size="9.5">
    <!-- ECB -->
    <rect x="10" y="14" width="330" height="176" rx="6" fill="#fbeee8" stroke="#f0d8cc"/>
    <text x="24" y="34" font-size="10.3" font-weight="650" fill="#a8431f">ECB　电子密码本</text>
    <text x="24" y="50" font-size="9.2" fill="#7d5340">相同明文块 → 相同密文块，结构完全泄露</text>
    <rect x="24" y="62" width="58" height="22" rx="3" fill="#fff" stroke="#e4e0da"/><text x="53" y="77" text-anchor="middle" fill="#454240">P₁</text>
    <rect x="24" y="92" width="58" height="22" rx="3" fill="#fff" stroke="#e4e0da"/><text x="53" y="107" text-anchor="middle" fill="#454240">P₂</text>
    <rect x="24" y="122" width="58" height="22" rx="3" fill="#fff" stroke="#e4e0da"/><text x="53" y="137" text-anchor="middle" fill="#454240">P₁</text>
    <path d="M82 73 L110 73" stroke="#c9c3bb" marker-end="url(#ar)"/>
    <path d="M82 103 L110 103" stroke="#c9c3bb" marker-end="url(#ar)"/>
    <path d="M82 133 L110 133" stroke="#c9c3bb" marker-end="url(#ar)"/>
    <rect x="110" y="56" width="56" height="26" rx="3" fill="#5b3fa8"/>
    <text x="138" y="74" text-anchor="middle" fill="#fff" font-size="9">E_K</text>
    <rect x="110" y="88" width="56" height="26" rx="3" fill="#5b3fa8"/>
    <text x="138" y="106" text-anchor="middle" fill="#fff" font-size="9">E_K</text>
    <rect x="110" y="120" width="56" height="26" rx="3" fill="#5b3fa8"/>
    <text x="138" y="138" text-anchor="middle" fill="#fff" font-size="9">E_K</text>
    <path d="M166 73 L194 73" stroke="#c9c3bb" marker-end="url(#ar)"/>
    <path d="M166 103 L194 103" stroke="#c9c3bb" marker-end="url(#ar)"/>
    <path d="M166 133 L194 133" stroke="#c9c3bb" marker-end="url(#ar)"/>
    <rect x="194" y="62" width="58" height="22" rx="3" fill="#f0d8cc"/><text x="223" y="77" text-anchor="middle" fill="#a8431f">C₁</text>
    <rect x="194" y="92" width="58" height="22" rx="3" fill="#f0d8cc"/><text x="223" y="107" text-anchor="middle" fill="#a8431f">C₂</text>
    <rect x="194" y="122" width="58" height="22" rx="3" fill="#f0d8cc"/><text x="223" y="137" text-anchor="middle" fill="#a8431f">C₁</text>
    <text x="266" y="77" font-size="8.8" fill="#a8431f">← 重复！</text>
    <text x="24" y="166" font-size="9" fill="#9a948d">可并行　✕ 不可用于 >1 块的数据</text>
    <text x="24" y="180" font-size="9" fill="#9a948d">典型泄漏：加密图片仍能看轮廓（ECB 企鹅）</text>

    <!-- CBC -->
    <rect x="360" y="14" width="330" height="176" rx="6" fill="#faf8f5" stroke="#e4e0da"/>
    <text x="374" y="34" font-size="10.3" font-weight="650" fill="#1c1b1a">CBC　密码块链接</text>
    <text x="374" y="50" font-size="9.2" fill="#7b7671">前一块密文与当前明文异或，串行依赖</text>
    <rect x="374" y="62" width="52" height="22" rx="3" fill="#fff" stroke="#e4e0da"/><text x="400" y="77" text-anchor="middle" fill="#454240">P₁</text>
    <rect x="374" y="98" width="52" height="22" rx="3" fill="#fff" stroke="#e4e0da"/><text x="400" y="113" text-anchor="middle" fill="#454240">P₂</text>
    <circle cx="446" cy="73" r="9" fill="none" stroke="#5b3fa8"/><text x="446" y="77" text-anchor="middle" font-size="8" fill="#5b3fa8">⊕</text>
    <circle cx="446" cy="109" r="9" fill="none" stroke="#5b3fa8"/><text x="446" y="113" text-anchor="middle" font-size="8" fill="#5b3fa8">⊕</text>
    <path d="M426 73 L437 73" stroke="#c9c3bb" marker-end="url(#ar)"/>
    <path d="M426 109 L437 109" stroke="#c9c3bb" marker-end="url(#ar)"/>
    <rect x="462" y="58" width="50" height="30" rx="3" fill="#5b3fa8"/><text x="487" y="77" text-anchor="middle" fill="#fff" font-size="9">E_K</text>
    <rect x="462" y="94" width="50" height="30" rx="3" fill="#5b3fa8"/><text x="487" y="113" text-anchor="middle" fill="#fff" font-size="9">E_K</text>
    <path d="M512 73 L534 73" stroke="#c9c3bb" marker-end="url(#ar)"/>
    <path d="M512 109 L534 109" stroke="#c9c3bb" marker-end="url(#ar)"/>
    <rect x="534" y="62" width="48" height="22" rx="3" fill="#e4e0da"/><text x="558" y="77" text-anchor="middle" fill="#454240">C₁</text>
    <rect x="534" y="98" width="48" height="22" rx="3" fill="#e4e0da"/><text x="558" y="113" text-anchor="middle" fill="#454240">C₂</text>
    <path d="M582 73 L600 73 L600 140 L446 140 L446 120" stroke="#a8431f" fill="none" stroke-dasharray="3 2" marker-end="url(#ar)"/>
    <text x="574" y="136" font-size="7.6" fill="#a8431f">C₁</text>
    <text x="374" y="166" font-size="9" fill="#9a948d">✕ 串行，无法并行加密　✕ 需要填充</text>
    <text x="374" y="180" font-size="9" fill="#9a948d">历史事故：POODLE（padding oracle）</text>

    <!-- CTR -->
    <rect x="10" y="200" width="330" height="186" rx="6" fill="#faf8f5" stroke="#e4e0da"/>
    <text x="24" y="220" font-size="10.3" font-weight="650" fill="#1c1b1a">CTR　计数器模式</text>
    <text x="24" y="236" font-size="9.2" fill="#7b7671">加密计数器，再与明文异或；把分组密码变成流密码</text>
    <rect x="24" y="248" width="52" height="20" rx="3" fill="#e8f2f3" stroke="#c8e0e2"/><text x="50" y="262" text-anchor="middle" fill="#16636e" font-size="8.5">IV‖1</text>
    <rect x="24" y="278" width="52" height="20" rx="3" fill="#e8f2f3" stroke="#c8e0e2"/><text x="50" y="292" text-anchor="middle" fill="#16636e" font-size="8.5">IV‖2</text>
    <rect x="24" y="308" width="52" height="20" rx="3" fill="#e8f2f3" stroke="#c8e0e2"/><text x="50" y="322" text-anchor="middle" fill="#16636e" font-size="8.5">IV‖3</text>
    <path d="M76 258 L98 258" stroke="#c9c3bb" marker-end="url(#ar)"/>
    <path d="M76 288 L98 288" stroke="#c9c3bb" marker-end="url(#ar)"/>
    <path d="M76 318 L98 318" stroke="#c9c3bb" marker-end="url(#ar)"/>
    <rect x="98" y="246" width="44" height="26" rx="3" fill="#5b3fa8"/><text x="120" y="263" text-anchor="middle" fill="#fff" font-size="9">E_K</text>
    <rect x="98" y="276" width="44" height="26" rx="3" fill="#5b3fa8"/><text x="120" y="293" text-anchor="middle" fill="#fff" font-size="9">E_K</text>
    <rect x="98" y="306" width="44" height="26" rx="3" fill="#5b3fa8"/><text x="120" y="323" text-anchor="middle" fill="#fff" font-size="9">E_K</text>
    <path d="M142 259 L160 259" stroke="#c9c3bb" marker-end="url(#ar)"/>
    <path d="M142 289 L160 289" stroke="#c9c3bb" marker-end="url(#ar)"/>
    <path d="M142 319 L160 319" stroke="#c9c3bb" marker-end="url(#ar)"/>
    <circle cx="170" cy="259" r="8" fill="none" stroke="#5b3fa8"/><text x="170" y="263" text-anchor="middle" font-size="8" fill="#5b3fa8">⊕</text>
    <circle cx="170" cy="289" r="8" fill="none" stroke="#5b3fa8"/><text x="170" y="293" text-anchor="middle" font-size="8" fill="#5b3fa8">⊕</text>
    <circle cx="170" cy="319" r="8" fill="none" stroke="#5b3fa8"/><text x="170" y="323" text-anchor="middle" font-size="8" fill="#5b3fa8">⊕</text>
    <rect x="186" y="250" width="48" height="20" rx="3" fill="#e4e0da"/><text x="210" y="264" text-anchor="middle" fill="#454240">P₁</text>
    <rect x="186" y="280" width="48" height="20" rx="3" fill="#e4e0da"/><text x="210" y="294" text-anchor="middle" fill="#454240">P₂</text>
    <rect x="186" y="310" width="48" height="20" rx="3" fill="#e4e0da"/><text x="210" y="324" text-anchor="middle" fill="#454240">P₃</text>
    <text x="24" y="348" font-size="9" fill="#454240">✓ 可并行、可随机访问、无需填充</text>
    <text x="24" y="364" font-size="9" fill="#a8431f">✕ 只保密不认证；计数器重用 = 两次密文异或 = 明文异或</text>

    <!-- GCM -->
    <rect x="360" y="200" width="330" height="186" rx="6" fill="#e9f3ee" stroke="#cbe3d7"/>
    <text x="374" y="220" font-size="10.3" font-weight="650" fill="#1f6b4f">GCM　CTR + GHASH</text>
    <text x="374" y="236" font-size="9.2" fill="#4d6058">CTR 加密 + 有限域乘法做认证，一次输出密文与 tag</text>
    <rect x="374" y="248" width="60" height="20" rx="3" fill="#fff" stroke="#cbe3d7"/><text x="404" y="262" text-anchor="middle" fill="#16636e" font-size="8.5">nonce‖1</text>
    <rect x="374" y="278" width="60" height="20" rx="3" fill="#fff" stroke="#cbe3d7"/><text x="404" y="292" text-anchor="middle" fill="#16636e" font-size="8.5">nonce‖2</text>
    <path d="M434 258 L456 258" stroke="#c9c3bb" marker-end="url(#ar)"/>
    <path d="M434 288 L456 288" stroke="#c9c3bb" marker-end="url(#ar)"/>
    <rect x="456" y="246" width="42" height="26" rx="3" fill="#5b3fa8"/><text x="477" y="263" text-anchor="middle" fill="#fff" font-size="9">E_K</text>
    <rect x="456" y="276" width="42" height="26" rx="3" fill="#5b3fa8"/><text x="477" y="293" text-anchor="middle" fill="#fff" font-size="9">E_K</text>
    <path d="M498 259 L514 259" stroke="#c9c3bb" marker-end="url(#ar)"/>
    <path d="M498 289 L514 289" stroke="#c9c3bb" marker-end="url(#ar)"/>
    <circle cx="524" cy="259" r="8" fill="none" stroke="#1f6b4f"/><text x="524" y="263" text-anchor="middle" font-size="8" fill="#1f6b4f">⊕</text>
    <circle cx="524" cy="289" r="8" fill="none" stroke="#1f6b4f"/><text x="524" y="293" text-anchor="middle" font-size="8" fill="#1f6b4f">⊕</text>
    <rect x="540" y="250" width="44" height="20" rx="3" fill="#fff" stroke="#cbe3d7"/><text x="562" y="264" text-anchor="middle" fill="#4d6058">C₁</text>
    <rect x="540" y="280" width="44" height="20" rx="3" fill="#fff" stroke="#cbe3d7"/><text x="562" y="294" text-anchor="middle" fill="#4d6058">C₂</text>
    <rect x="374" y="310" width="150" height="24" rx="3" fill="#1f6b4f"/>
    <text x="449" y="326" text-anchor="middle" fill="#fff" font-size="8.8">GHASH(H, AAD, C) → 128-bit S</text>
    <text x="532" y="326" font-size="8.5" fill="#1f6b4f">tag = S ⊕ E_K(nonce‖0)</text>
    <text x="374" y="352" font-size="9" fill="#1f6b4f">✓ 加密与认证一次完成，可并行</text>
    <text x="374" y="368" font-size="9" fill="#a8431f">✕ nonce 复用 = 认证密钥 H 泄露 + 明文异或</text>
    <text x="374" y="382" font-size="8.8" fill="#9a948d">96-bit 随机 nonce 每密钥最多 2³² 次</text>
  </g>
</svg>
<figcaption>图 2　四种模式的本质差别在「如何避免同一密钥重复作用于相同输入」。ECB 什么都不做，CBC 用前一块密文打散，CTR 用计数器保证每次输入不同，GCM 在 CTR 之上加了 GHASH 认证。</figcaption>
</figure>

:::warn nonce 复用是 AEAD 唯一的致命错误
GCM 的 nonce 只要重复一次，攻击者立刻得到：① 两条明文的异或（直接泄露内容关系）；② 通过两条密文与 tag 解出 GHASH 的认证密钥 H，从此可以伪造任意消息的 tag。这不是「降低安全性」，是**完全失去机密性和完整性**。

AES-GCM 的 96-bit 随机 nonce 在同一密钥下最多安全使用 2³² 次（NIST SP 800-38D），超过后碰撞概率不可忽略。高吞吐场景应该用**确定性计数器 nonce**（如 TLS 1.3 用序列号构造），而不是随机生成。
:::

## ChaCha20-Poly1305：没有 AES-NI 时的答案

ChaCha20 是流密码，只做 ARX 运算（加法、旋转、异或），不查表、不依赖特殊指令。这让它在软件实现上天然恒定时间、抗缓存侧信道，且在没有 AES 硬件加速的移动设备上明显快于 AES。

| 特性 | AES-128-GCM | ChaCha20-Poly1305 |
|:--|:--|:--|
| 硬件依赖 | 强依赖 AES-NI / ARMv8 Crypto | 纯软件即可高效 |
| 本机吞吐（16 KB） | 5.04 GB/s | 1.77 GB/s |
| nonce 长度 | 96 bit | 96 bit |
| 标签长度 | 128 bit | 128 bit |
| 侧信道风险 | 软件实现有 T-table 缓存时序问题 | ARX 天然恒定时间 |
| TLS 1.3 套件 | `TLS_AES_128_GCM_SHA256` | `TLS_CHACHA20_POLY1305_SHA256` |

有 AES-NI 的服务器上 AES-GCM 快 3 倍；在没有硬件加速的手机和虚拟机上 ChaCha20 反超。所以主流 TLS 栈的策略是**按客户端能力协商**，而不是固定选一个。

## 哈希：两种结构，一个用途

哈希把任意长度输入压成定长输出，要求三条性质：单向（不可逆）、抗第二原像（给定 M 难找 M'）、抗碰撞（难找任意一对）。SHA-256 与 SHA-3 都满足，但内部结构完全不同。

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
<figcaption>图 3　两种哈希结构。MD 的链式结构带来长度扩展弱点——这正是 HMAC 存在的理由；海绵结构把容量部分藏起来，从设计上消除了这个问题。</figcaption>
</figure>

长度扩展值得展开一句，因为它是真实漏洞的来源：给定 `H(secret ‖ message)`，攻击者不需要知道 secret，就能算出 `H(secret ‖ message ‖ pad ‖ append)`。**所以「哈希加盐当 MAC」是错的，必须用 HMAC。** 长度扩展曾导致 Flickr、AWS 等平台的 API 签名被绕过。

<div class="formula">
<b>HMAC</b>　HMAC(K, M) = H( (K ⊕ opad) ‖ H( (K ⊕ ipad) ‖ M ) )<br>
内层哈希把密钥混进压缩函数，外层再压一次，使得任何长度扩展都需要密钥，而密钥不在输出里。
</div>

## 密钥派生：HKDF 与口令哈希

「从一个密钥派生出多个密钥」是协议里最常见的需求，但直接用 `SHA-256(master ‖ label)` 派生是不严谨的。HKDF（RFC 5869）把它拆成两步：extract 把输入熵压成伪随机密钥，expand 按需生成任意长度的输出。

- **HKDF-Extract**：`PRK = HMAC(salt, IKM)`，把不均匀的输入熵归一化。
- **HKDF-Expand**：`OKM = HMAC(PRK, info ‖ counter)`，用上下文标签绑定用途。

TLS 1.3 的全部密钥调度都建立在 HKDF 上：一个握手共享密钥派生出握手密钥、会话密钥、以及每条记录的 nonce。

口令是另一回事。口令的熵很低（人类选的密码通常只有 20–40 bit），普通哈希可以被 GPU 每秒试上百亿次。所以口令必须用**故意慢且占内存**的 KDF：

| 算法 | 推荐参数（OWASP 2024） | 抗 GPU/ASIC | 备注 |
|:--|:--|:--|:--|
| Argon2id | m=19 MiB, t=2, p=1 | 最强（内存硬） | 首选，2015 年 PHC 冠军 |
| scrypt | N=2¹⁷, r=8, p=1 | 强（内存硬） | 次选，参数不易调 |
| PBKDF2-HMAC-SHA256 | 600,000 次迭代 | 弱（计算硬，GPU 友好） | 仅为合规兼容保留 |
| bcrypt | cost=12 | 中 | 72 字节截断，老系统常见 |

另一个必须遵守的规则：**口令哈希要用盐，且盐必须每用户唯一**。没有盐的哈希会被彩虹表直接命中；全库同一个盐则会被一次破解全部命中。

## 实测吞吐

下图是本机单线程实测（OpenSSL 3.5.2，Intel i5-1038NG7，16 KB 块，3 秒采样）。绝对值受 CPU 影响，但比例关系在不同平台上基本稳定。

<figure>
<svg viewBox="0 0 700 322" role="img" aria-label="对称算法与哈希吞吐实测">
  <g font-size="10">
    <text x="14" y="18" font-size="9.5" fill="#9a948d">GB/s　单线程　16 KB 块　越高越好</text>
    <!-- 网格 -->
    <g stroke="#efece7">
      <line x1="176" y1="30" x2="176" y2="230"/>
      <line x1="278" y1="30" x2="278" y2="230"/>
      <line x1="380" y1="30" x2="380" y2="230"/>
      <line x1="482" y1="30" x2="482" y2="230"/>
      <line x1="584" y1="30" x2="584" y2="230"/>
    </g>
    <g fill="#9a948d" font-size="8.5" text-anchor="middle">
      <text x="176" y="246">0</text><text x="278" y="246">1</text><text x="380" y="246">2</text>
      <text x="482" y="246">3</text><text x="584" y="246">4</text><text x="686" y="246">5</text>
    </g>

    <text x="166" y="48" text-anchor="end" font-size="9.5" fill="#454240">AES-128-GCM</text>
    <rect x="176" y="38" width="514" height="15" rx="2" fill="#16636e"/>
    <text x="684" y="49" font-size="8.5" fill="#fff" text-anchor="end">5.04</text>

    <text x="166" y="70" text-anchor="end" font-size="9.5" fill="#454240">AES-256-GCM</text>
    <rect x="176" y="60" width="454" height="15" rx="2" fill="#3f8f99"/>
    <text x="624" y="71" font-size="8.5" fill="#fff" text-anchor="end">4.45</text>

    <text x="166" y="92" text-anchor="end" font-size="9.5" fill="#454240">ChaCha20-Poly1305</text>
    <rect x="176" y="82" width="181" height="15" rx="2" fill="#8f78cd"/>
    <text x="351" y="93" font-size="8.5" fill="#fff" text-anchor="end">1.77</text>

    <text x="166" y="114" text-anchor="end" font-size="9.5" fill="#454240">SHA-256</text>
    <rect x="176" y="104" width="119" height="15" rx="2" fill="#5b3fa8"/>
    <text x="289" y="115" font-size="8.5" fill="#fff" text-anchor="end">1.17</text>

    <text x="166" y="136" text-anchor="end" font-size="9.5" fill="#454240">SHA-512</text>
    <rect x="176" y="126" width="57" height="15" rx="2" fill="#8f78cd"/>
    <text x="227" y="137" font-size="8.5" fill="#fff" text-anchor="end">0.56</text>

    <text x="166" y="158" text-anchor="end" font-size="9.5" fill="#454240">BLAKE2s-256</text>
    <rect x="176" y="148" width="46" height="15" rx="2" fill="#a8431f"/>
    <text x="216" y="159" font-size="8.5" fill="#fff" text-anchor="end">0.45</text>

    <text x="166" y="180" text-anchor="end" font-size="9.5" fill="#454240">SHA3-256</text>
    <rect x="176" y="170" width="36" height="15" rx="2" fill="#c98b6f"/>
    <text x="206" y="181" font-size="8.5" fill="#fff" text-anchor="end">0.35</text>

    <text x="166" y="202" text-anchor="end" font-size="9.5" fill="#454240">SHA-1（仅对照）</text>
    <rect x="176" y="192" width="150" height="15" rx="2" fill="#c9c3bb"/>
    <text x="320" y="203" font-size="8.5" fill="#3a3630" text-anchor="end">1.47</text>

    <line x1="176" y1="216" x2="690" y2="216" stroke="#e4e0da"/>
    <text x="14" y="270" font-size="9" fill="#7b7671">AES 的吞吐依赖 AES-NI：本机 CPU 支持，因此明显快于纯软件的 ChaCha20。</text>
    <text x="14" y="286" font-size="9" fill="#7b7671">在无 AES-NI 的 ARM 设备上，ChaCha20 通常反超 AES-GCM 约 2–4 倍；这正是 TLS 按客户端能力协商套件的原因。</text>
    <text x="14" y="304" font-size="9" fill="#9a948d">数据来源：openssl speed -seconds 3 -evp &lt;alg&gt;，取 16384 字节列，与本页其他实测同机同时段。</text>
  </g>
</svg>
<figcaption>图 4　本机单线程吞吐。注意 SHA-1 与 SHA-256 速度接近——SHA-1 依然很快，但它已被实际碰撞（SHAttered，2017），速度不是安全性的替代品。</figcaption>
</figure>

## 工程清单

:::cards
默认用 AEAD | AES-128-GCM 或 ChaCha20-Poly1305。不要自己拼「AES-CBC + HMAC」，也不要写自定义填充。
nonce 用计数器 | 随机 96-bit nonce 有 2³² 次上限。协议内用序列号/计数器构造 nonce，跨进程用持久化计数器，避免重启归零。
密钥分级 | 一个主密钥派生出加密、认证、nonce 前缀三把子密钥，用 HKDF 加不同 info 标签。不要一钥多用。
口令用 Argon2id | m=19 MiB、t=2、p=1，每用户唯一盐。PBKDF2 只在合规要求时使用。
哈希不等于 MAC | 需要防篡改就用 HMAC 或 AEAD，不要 `SHA256(key ‖ data)`（长度扩展）。
校验大文件用流式 | SHA-256 吞吐 1.17 GB/s，单线程校验 1 TB 要约 15 分钟；用 BLAKE3 或分片并行。
:::

---

<div class="lede">
<div class="lh">下一页</div>
<p>最后一页把前面所有算法放进一张对照表，给出本机实测的签名/验签性能，按场景开出处方，并梳理 2030/2035 的后量子迁移路线——包括现在已经可以上线的 X25519MLKEM768 混合密钥交换。</p>
</div>
