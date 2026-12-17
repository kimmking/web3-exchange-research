# 附录 B｜选型速查卡

> 一页查完整个系列：12 个算法的全景对照、11 行场景处方、一张选型决策树、一份「什么时候不要用密码学」的反向清单。数字全部出自附录 A 台账（本机单线程，OpenSSL 3.5.2，2026-12-18），卷末附最常见的三类生产事故。

<div class="lede">
<div class="lh">本页速览</div>
<p>选型没有悬念：<strong>签名用 Ed25519</strong>（兼容用 ECDSA P-256 / RSA-PSS），<strong>密钥交换用 X25519MLKEM768</strong>（混合抗量子，已默认），<strong>数据用 AES-128-GCM</strong> 或 ChaCha20-Poly1305，<strong>口令用 Argon2id</strong>，<strong>PQC 用 ML-KEM-768 / ML-DSA-44</strong>。真正的难题不是选算法，而是 2030 年前把公钥算法换掉（第 17 卷）。</p>
<p>把这一页贴进设计文档模板或 PR 检查清单：先按场景查表，再按决策树核对，最后过一遍反向清单。拿不准时回到默认值——默认值覆盖了 90% 的需求。</p>
</div>

:::stats
默认签名 | Ed25519 64 B | 确定性 nonce；兼容用 ECDSA P-256（71 B）
默认密钥交换 | X25519MLKEM768 | 混合 KEX（组 0x11EC）；经典 X25519 25,421 ops/s
默认 AEAD | AES-128-GCM 5.04 GB/s | 无 AES-NI 选 ChaCha20-Poly1305 1.77 GB/s
默认口令 KDF | Argon2id 43 ms | 19 MiB / t=2 / p=1；600k PBKDF2 为 151 ms
:::

## 12 算法全景对照

| 算法 | 类型 | 公钥 / 密钥 | 签名 / 输出 | 安全强度 | 签名 ops/s（验签） | 主要用途与标准 |
|:--|:--|--:|--:|:--|:--|:--|
| RSA-2048 | 签名 / 加密 | 294 B | 256 B | 112 bit | 1,411（45,444） | 遗留 PKI；RFC 8017；2030 弃用 |
| RSA-3072 | 签名 / 加密 | 422 B | 384 B | 128 bit | 470（22,489） | 当前兼容基线；2030 弃用 |
| RSA-4096 | 签名 / 加密 | 550 B | 512 B | ~140 bit | 187（10,928） | 长周期根证书；不解决量子问题 |
| ECDSA P-256 | 签名 | 65 B | 71 B（DER） | 128 bit | 31,358（11,785） | TLS / JWT / FIDO；FIPS 186-5 |
| ECDSA P-384 | 签名 | 97 B | 103 B（DER） | 192 bit | 3,593（1,710） | 高保证场景；FIPS 186-5 |
| Ed25519 | 签名 | 32 B | 64 B | 128 bit | 18,918（7,157） | SSH / 代码签名 / TLS；RFC 8032 |
| Ed448 | 签名 | 57 B | 114 B | 224 bit | 13,012（4,015） | 高保证、少用；RFC 8032 |
| X25519 | 密钥交换 | 32 B | 32 B 共享 | 128 bit | 25,421（ECDH） | TLS 1.3 KEX；RFC 7748 |
| AES-128-GCM | AEAD | 16 B 密钥 | 16 B tag | 128 bit | 5.04 GB/s | 数据传输与存储；SP 800-38D |
| ChaCha20-Poly1305 | AEAD | 32 B 密钥 | 16 B tag | 128 bit | 1.77 GB/s | 无 AES-NI 设备；RFC 8439 |
| ML-KEM-768 | KEM | 1,184 B | 1,088 B 密文 | 192 bit（L3） | 封装 19,698 / 解封装 12,292 | 后量子 KEX；FIPS 203 |
| ML-DSA-44 | 签名 | 1,312 B | 2,420 B | 128 bit（L2） | 1,187（5,247） | 后量子签名；FIPS 204 |

:::note 一个反直觉的实测结果
教科书常说「Ed25519 比 ECDSA 快」，但本机实测 P-256 的签名速度是 Ed25519 的 1.66 倍、验签是 1.65 倍。原因是 OpenSSL 3.5 对 P-256 有高度优化的汇编实现（利用 x86 的 ADX/MULX 做快速模约减），而 Ed25519 的实现没那么激进。

**这说明性能结论必须绑定实现版本**。选 Ed25519 的理由是「确定性 nonce + 定长编码 + 无填充陷阱」，不是「更快」；把它当性能银弹会失望。
:::

## 体积：PQC 真正的代价

后量子算法的数学换了，尺寸代价也换了量级。下图用对数刻度对比各算法的签名 / 密文长度——线性刻度下 64 字节的 Ed25519 会缩成一条线（第 16 卷讲算法，第 17 卷讲这些字节省在哪）。

<figure>
<svg viewBox="0 0 700 356" role="img" aria-label="各算法签名与密文长度对比">
  <g font-size="9.5">
    <text x="14" y="18" font-size="9" fill="#9a948d">字节（对数刻度）　条形越长 = 传输与存储开销越大</text>
    <!-- 网格 -->
    <g stroke="#efece7" stroke-dasharray="2 3">
      <line x1="177" y1="26" x2="177" y2="290"/>
      <line x1="253" y1="26" x2="253" y2="290"/>
      <line x1="329" y1="26" x2="329" y2="290"/>
      <line x1="405" y1="26" x2="405" y2="290"/>
      <line x1="481" y1="26" x2="481" y2="290"/>
      <line x1="557" y1="26" x2="557" y2="290"/>
      <line x1="633" y1="26" x2="633" y2="290"/>
    </g>
    <g fill="#9a948d" font-size="8.5" text-anchor="middle">
      <text x="177" y="304">32</text><text x="253" y="304">64</text><text x="329" y="304">128</text>
      <text x="405" y="304">256</text><text x="481" y="304">512</text><text x="557" y="304">1K</text>
      <text x="633" y="304">2K</text><text x="690" y="304">4K</text>
    </g>
    <line x1="176" y1="290" x2="690" y2="290" stroke="#e4e0da"/>

    <!-- 行 -->
    <text x="166" y="42" text-anchor="end" fill="#454240">Ed25519 签名</text>
    <rect x="176" y="32" width="77" height="15" rx="2" fill="#1f6b4f"/>
    <text x="261" y="43" font-size="8.5" fill="#1f6b4f">64 B</text>

    <text x="166" y="66" text-anchor="end" fill="#454240">ECDSA P-256 签名</text>
    <rect x="176" y="56" width="94" height="15" rx="2" fill="#3f8f99"/>
    <text x="278" y="67" font-size="8.5" fill="#3f8f99">71 B（DER 变长）</text>

    <text x="166" y="90" text-anchor="end" fill="#454240">X25519 公钥</text>
    <rect x="176" y="80" width="5" height="15" rx="1.5" fill="#8f78cd"/>
    <text x="190" y="91" font-size="8.5" fill="#8f78cd">32 B（条形已压到最小可见宽度）</text>

    <text x="166" y="114" text-anchor="end" fill="#454240">RSA-2048 签名</text>
    <rect x="176" y="104" width="229" height="15" rx="2" fill="#5b3fa8"/>
    <text x="413" y="115" font-size="8.5" fill="#5b3fa8">256 B</text>

    <text x="166" y="138" text-anchor="end" fill="#454240">RSA-3072 签名</text>
    <rect x="176" y="128" width="273" height="15" rx="2" fill="#7a5fc0"/>
    <text x="457" y="139" font-size="8.5" fill="#7a5fc0">384 B</text>

    <text x="166" y="162" text-anchor="end" fill="#454240">ML-KEM-768 密文</text>
    <rect x="176" y="152" width="387" height="15" rx="2" fill="#a8431f"/>
    <text x="571" y="163" font-size="8.5" fill="#a8431f">1,088 B</text>

    <text x="166" y="186" text-anchor="end" fill="#454240">ML-KEM-768 公钥</text>
    <rect x="176" y="176" width="396" height="15" rx="2" fill="#c98b6f"/>
    <text x="580" y="187" font-size="8.5" fill="#c98b6f">1,184 B</text>

    <text x="166" y="210" text-anchor="end" fill="#454240">ML-DSA-44 签名</text>
    <rect x="176" y="200" width="475" height="15" rx="2" fill="#a8431f"/>
    <text x="659" y="211" font-size="8.5" fill="#a8431f">2,420 B</text>

    <text x="166" y="234" text-anchor="end" fill="#454240">SLH-DSA-128s 签名</text>
    <rect x="176" y="224" width="514" height="15" rx="2" fill="#d9b8a8"/>
    <text x="678" y="235" font-size="8.5" fill="#7d5340" text-anchor="end">7,856 B　超出刻度 →</text>

    <!-- 结论 -->
    <rect x="14" y="318" width="672" height="32" rx="5" fill="#fbeee8" stroke="#f0d8cc"/>
    <text x="28" y="338" font-size="9.3" fill="#7d5340">TLS 握手里大约有 6 个签名和 2 个公钥（Cloudflare 2024 统计）。换成纯 ML-DSA 证书链，每条新连接多 15–17 KB，握手慢约 15%。</text>
  </g>
</svg>
<figcaption>图 1　签名与密文长度（对数刻度）。Ed25519 与 ECDSA 的尺寸优势是它们在移动端、链上、IoT 场景不可替代的原因；ML-DSA 的 2,420 字节则决定了 PQC 迁移必须从「传输层之外」开始。</figcaption>
</figure>

## 性能：签名与验签的不对称

公钥算法的签名与验签成本天然不对称：私钥运算涉及秘密指数 / 标量，慢；公钥运算参数公开、可以预计算，快。RSA 的差距最大（约 32 倍），ECDSA 反过来（验签要两次标量乘），Ed25519 介于中间。

<figure>
<svg viewBox="0 0 700 356" role="img" aria-label="签名与验签吞吐实测">
  <g font-size="9.5">
    <text x="14" y="18" font-size="9" fill="#9a948d">ops/s（对数刻度）　本机单线程　每组上为签名、下为验签</text>
    <g stroke="#efece7" stroke-dasharray="2 3">
      <line x1="176" y1="26" x2="176" y2="268"/>
      <line x1="344" y1="26" x2="344" y2="268"/>
      <line x1="512" y1="26" x2="512" y2="268"/>
      <line x1="680" y1="26" x2="680" y2="268"/>
    </g>
    <g fill="#9a948d" font-size="8.5" text-anchor="middle">
      <text x="176" y="282">100</text><text x="344" y="282">1K</text>
      <text x="512" y="282">10K</text><text x="680" y="282">100K</text>
    </g>
    <line x1="176" y1="268" x2="690" y2="268" stroke="#e4e0da"/>

    <!-- RSA-2048 -->
    <text x="166" y="44" text-anchor="end" fill="#454240">RSA-2048</text>
    <rect x="176" y="34" width="193" height="13" rx="2" fill="#5b3fa8"/>
    <text x="375" y="44" font-size="8.3" fill="#5b3fa8">1,411</text>
    <rect x="176" y="52" width="447" height="13" rx="2" fill="#c3b4e6"/>
    <text x="629" y="62" font-size="8.3" fill="#5b3fa8">45,444</text>

    <!-- RSA-3072 -->
    <text x="166" y="86" text-anchor="end" fill="#454240">RSA-3072</text>
    <rect x="176" y="76" width="113" height="13" rx="2" fill="#5b3fa8"/>
    <text x="295" y="86" font-size="8.3" fill="#5b3fa8">470</text>
    <rect x="176" y="94" width="395" height="13" rx="2" fill="#c3b4e6"/>
    <text x="577" y="104" font-size="8.3" fill="#5b3fa8">22,489</text>

    <!-- ECDSA P-256 -->
    <text x="166" y="128" text-anchor="end" fill="#454240">ECDSA P-256</text>
    <rect x="176" y="118" width="419" height="13" rx="2" fill="#16636e"/>
    <text x="601" y="128" font-size="8.3" fill="#16636e">31,358</text>
    <rect x="176" y="136" width="348" height="13" rx="2" fill="#a9d2d6"/>
    <text x="530" y="146" font-size="8.3" fill="#16636e">11,785</text>

    <!-- ECDSA P-384 -->
    <text x="166" y="170" text-anchor="end" fill="#454240">ECDSA P-384</text>
    <rect x="176" y="160" width="261" height="13" rx="2" fill="#16636e"/>
    <text x="443" y="170" font-size="8.3" fill="#16636e">3,593</text>
    <rect x="176" y="178" width="207" height="13" rx="2" fill="#a9d2d6"/>
    <text x="389" y="188" font-size="8.3" fill="#16636e">1,710</text>

    <!-- Ed25519 -->
    <text x="166" y="212" text-anchor="end" fill="#454240">Ed25519</text>
    <rect x="176" y="202" width="383" height="13" rx="2" fill="#1f6b4f"/>
    <text x="565" y="212" font-size="8.3" fill="#1f6b4f">18,918</text>
    <rect x="176" y="220" width="312" height="13" rx="2" fill="#b6d8c8"/>
    <text x="494" y="230" font-size="8.3" fill="#1f6b4f">7,157</text>

    <!-- Ed448 -->
    <text x="166" y="254" text-anchor="end" fill="#454240">Ed448</text>
    <rect x="176" y="244" width="357" height="13" rx="2" fill="#1f6b4f"/>
    <text x="539" y="254" font-size="8.3" fill="#1f6b4f">13,012</text>
    <rect x="176" y="262" width="246" height="13" rx="2" fill="#b6d8c8"/>
    <text x="428" y="272" font-size="8.3" fill="#1f6b4f">4,015</text>

    <text x="14" y="302" font-size="9" fill="#7b7671">RSA 的验签极快是因为 e=65537 只有两个 1 位，模幂只需 17 次乘法；私钥 d 是满位长，成本高两个数量级。</text>
    <text x="14" y="320" font-size="9" fill="#7b7671">ECDSA 反过来：签名只需一次标量乘（kG），验签要两次（u₁G + u₂Q），所以验签更慢。</text>
    <text x="14" y="338" font-size="9" fill="#9a948d">这意味着：CPU 受限的验签方（API 网关、区块链节点）应优先考虑 RSA 或 Ed25519 的批量验证优化。</text>
  </g>
</svg>
<figcaption>图 2　签名与验签吞吐。选型时要看<strong>瓶颈侧</strong>：日志签名系统的瓶颈在签名，网关验签的瓶颈在验签，两者的最优解可能不同。</figcaption>
</figure>

## 按场景开处方（11 行）

| 场景 | 推荐方案 | 不推荐 | 理由 | 详见 |
|:--|:--|:--|:--|:--|
| 对外 HTTPS | TLS 1.3 + X25519MLKEM768 + AES-GCM | TLS 1.2 + CBC、RSA 密钥交换 | 前向保密；混合 KEX 已默认启用 | 07 / 17 |
| 内部 mTLS | Ed25519 证书 + X25519；过渡期双签 | 自签 RSA-2048 | 短签名降低握手字节，轮换成本低 | 06 / 17 |
| 开放 API 鉴权 | HMAC-SHA256 + 时间戳 + nonce | 仅 API Key 明文传输 | 对称 MAC 最快，无不可否认性 | 12 |
| 跨组织 API 鉴权 | Ed25519 请求签名 | HMAC（第三方无法验证） | 需要公开可验证性时只能签名 | 12 |
| JWT / 令牌 | EdDSA（Ed25519），固定算法白名单 | RS256、信任 header 的 `alg` | 64 B 签名，避免 alg 混淆 | 12 |
| 链上 / 钱包 | secp256k1 + RFC 6979（或 Ed25519） | 自实现 ECDSA、复用 k | 生态锁定；nonce 复用即丢私钥 | 02 / 10 |
| 静态数据加密 | AES-256-GCM + KMS 信封（KEK/DEK） | AES-CBC + 手工 MAC | 单一 AEAD，密钥分级 | 08 |
| 口令存储 | Argon2id（19 MiB、t=2） | SHA-256、MD5、无盐 | 内存硬，抗 GPU 与 ASIC | 04 / 09 |
| 代码 / 制品签名 | Ed25519 或 ML-DSA-44；Sigstore/TUF | RSA-2048 + SHA-1 | SHA-1 已实际碰撞 | 13 |
| 消息队列 / 日志 | HMAC-SHA256 + 序列号；批量用 Merkle 聚合 | CRC、裸 SHA-256、逐条 PQC 签名 | 需要密钥与防重放；逐条 2.4 KB 不可行 | 04 / 17 |
| 长期归档（>2030） | AES-256-GCM + ML-KEM 封装 + 混合 KEX | 仅 RSA-OAEP / ECDH 封装 | 先收集后解密（HNDL）风险 | 08 / 17 |

## 选型决策树

把上面的表压缩成三列：按「要解决什么问题」往下走，每一步都给出默认答案与例外。

<figure>
<svg viewBox="0 0 700 326" role="img" aria-label="选型决策树：机密性、身份与完整性、密钥建立与口令">
  <g font-size="8.2">
    <text x="14" y="16" fill="#7b7671" font-size="8.4">按问题选原语：① 数据给谁看　② 谁改过 / 是谁发的　③ 密钥从哪来　④ 人怎么记密码　— 沿列向下读，加粗为默认答案</text>

    <!-- 列 1 机密性 -->
    <rect x="12" y="28" width="216" height="30" rx="6" fill="#f1edf9" stroke="#d9cff0"/>
    <text x="24" y="47" fill="#5b3fa8" font-size="10" font-weight="700">① 机密性 · 数据给谁看</text>
    <rect x="12" y="68" width="216" height="48" rx="6" fill="#fff" stroke="#e4e0da"/>
    <text x="22" y="84" fill="#454240">先选 AEAD：<tspan font-weight="700" fill="#5b3fa8">AES-128-GCM 5.04 GB/s</tspan></text>
    <text x="22" y="98" fill="#7b7671">无 AES-NI → ChaCha20-Poly1305 1.77 GB/s</text>
    <text x="22" y="110" fill="#a8431f">禁止：ECB、CBC 后手工加 MAC</text>
    <rect x="12" y="126" width="216" height="48" rx="6" fill="#fff" stroke="#e4e0da"/>
    <text x="22" y="142" fill="#454240">密钥从哪来：HKDF 按用途派生</text>
    <text x="22" y="156" fill="#7b7671">或 KMS 信封：KEK 包装 DEK，定期轮换</text>
    <text x="22" y="168" fill="#a8431f">禁止：密钥写进代码 / 配置 / 日志</text>
    <rect x="12" y="184" width="216" height="48" rx="6" fill="#fff" stroke="#e4e0da"/>
    <text x="22" y="200" fill="#454240">数据保护寿命超过 2030？</text>
    <text x="22" y="214" fill="#7b7671">是 → X25519MLKEM768 或 ML-KEM-768 封装</text>
    <text x="22" y="226" fill="#7b7671">否 → 经典算法 + 到期轮换即可</text>
    <line x1="120" y1="116" x2="120" y2="124" stroke="#8f8899" marker-end="url(#ar)"/>
    <line x1="120" y1="174" x2="120" y2="182" stroke="#8f8899" marker-end="url(#ar)"/>

    <!-- 列 2 身份与完整性 -->
    <rect x="242" y="28" width="216" height="30" rx="6" fill="#e8f2f3" stroke="#c8e0e2"/>
    <text x="254" y="47" fill="#16636e" font-size="10" font-weight="700">② 身份与完整性 · 谁改过</text>
    <rect x="242" y="68" width="216" height="48" rx="6" fill="#fff" stroke="#e4e0da"/>
    <text x="252" y="84" fill="#454240">有共享密钥、无需第三方验证？</text>
    <text x="252" y="98" fill="#7b7671">→ <tspan font-weight="700" fill="#16636e">HMAC-SHA256</tspan>（1.10 GB/s）</text>
    <text x="252" y="110" fill="#a8431f">禁止：SHA-256(key‖msg)、CRC</text>
    <rect x="242" y="126" width="216" height="48" rx="6" fill="#fff" stroke="#e4e0da"/>
    <text x="252" y="142" fill="#454240">需公开可验证 / 跨组织？</text>
    <text x="252" y="156" fill="#7b7671">→ 签名：<tspan font-weight="700" fill="#5b3fa8">Ed25519</tspan>（64 B，确定性 nonce）</text>
    <text x="252" y="168" fill="#7b7671">兼容旧系统 → ECDSA P-256 / RSA-PSS</text>
    <rect x="242" y="184" width="216" height="48" rx="6" fill="#fff" stroke="#e4e0da"/>
    <text x="252" y="200" fill="#454240">签名要管到 2030 以后？</text>
    <text x="252" y="214" fill="#7b7671">→ <tspan font-weight="700" fill="#a8431f">ML-DSA-44</tspan>（2,420 B，1,187 ops/s）</text>
    <text x="252" y="226" fill="#7b7671">根 / 低频签名 → SLH-DSA-128s（7,856 B）</text>
    <line x1="350" y1="116" x2="350" y2="124" stroke="#8f8899" marker-end="url(#ar)"/>
    <line x1="350" y1="174" x2="350" y2="182" stroke="#8f8899" marker-end="url(#ar)"/>

    <!-- 列 3 密钥建立与口令 -->
    <rect x="472" y="28" width="216" height="30" rx="6" fill="#e9f3ee" stroke="#cbe3d7"/>
    <text x="484" y="47" fill="#1f6b4f" font-size="10" font-weight="700">③ 密钥建立与口令 · 密钥从哪来</text>
    <rect x="472" y="68" width="216" height="48" rx="6" fill="#fff" stroke="#e4e0da"/>
    <text x="482" y="84" fill="#454240">双方协商会话密钥（KEX）</text>
    <text x="482" y="98" fill="#7b7671">默认 <tspan font-weight="700" fill="#1f6b4f">X25519MLKEM768</tspan>（组 0x11EC）</text>
    <text x="482" y="110" fill="#7b7671">纯经典：X25519 25,421 ops/s；必须配签名认证</text>
    <rect x="472" y="126" width="216" height="48" rx="6" fill="#fff" stroke="#e4e0da"/>
    <text x="482" y="142" fill="#454240">只要封装一段密钥（KEM）</text>
    <text x="482" y="156" fill="#7b7671">ML-KEM-768：封装 19,698 / 解封装 12,292</text>
    <text x="482" y="168" fill="#7b7671">公钥 1,184 B，密文 1,088 B（FIPS 203）</text>
    <rect x="472" y="184" width="216" height="48" rx="6" fill="#fff" stroke="#e4e0da"/>
    <text x="482" y="200" fill="#454240">要存人类口令？</text>
    <text x="482" y="214" fill="#7b7671">→ <tspan font-weight="700" fill="#1f6b4f">Argon2id</tspan>（19 MiB, t=2, 43 ms）</text>
    <text x="482" y="226" fill="#a8431f">禁止：SHA-256 / MD5 单轮、固定盐</text>
    <line x1="580" y1="116" x2="580" y2="124" stroke="#8f8899" marker-end="url(#ar)"/>
    <line x1="580" y1="174" x2="580" y2="182" stroke="#8f8899" marker-end="url(#ar)"/>

    <!-- 底部：默认组合 -->
    <rect x="12" y="246" width="676" height="30" rx="6" fill="#faf8f5" stroke="#e4e0da"/>
    <text x="350" y="265" text-anchor="middle" fill="#454240" font-size="8.6">拿不准就回默认组合：<tspan font-weight="700" fill="#5b3fa8">X25519MLKEM768 + Ed25519 + AES-128-GCM + HMAC-SHA256 + HKDF + Argon2id</tspan></text>
    <text x="12" y="294" fill="#7b7671" font-size="8">三条否定规则：不用 ECB / 不用自制 MAC / 不用快哈希存口令。两处例外：兼容旧系统选 ECDSA P-256 与 RSA-PSS；</text>
    <text x="12" y="308" fill="#7b7671" font-size="8">需要公开可验证时只能用签名，不能用 MAC；需抗量子时签名换 ML-DSA，密钥建立换混合 KEX 或 ML-KEM（第 16、17 卷）。</text>
  </g>
</svg>
<figcaption>图 3　选型决策树。三列分别对应机密性、身份与完整性、密钥建立与口令；每列从上到下是「问题 → 默认答案 → 例外与禁区」。所有数值取自附录 A 台账，性能数字只用于比较量级，不代表生产吞吐。</figcaption>
</figure>

## 反向清单：什么时候不要用密码学

:::cards
不需要保密就别加密 | 加密带来密钥管理、轮换与丢失恢复的全部成本；公开数据、可重建缓存加密只是给合规交差，还多出故障面。
不要自创算法、模式、填充与协议 | 只调用标准库的高层 AEAD / 签名 / KDF 接口；需要拼原语时选 RFC 里成型的组合（如 HKDF + AES-GCM、Sign-then-Encrypt 用标准封装）。
加密不替代访问控制 | 密钥和明文在同一权限域里，加密等于没加；先做最小权限与密钥隔离，再谈算法。
不要把哈希当加密、把 MAC 当签名、把 Base64 当加密 | 三者都是「看起来像」的经典误用：哈希可逆查表、MAC 可被持有密钥的一方伪造、Base64 无密钥。
不要在威胁模型不清时堆算法 | 先写清敌人是谁、能拿到什么、要防多久（机密性 / 完整性 / 不可否认性），再选型；「加个双层加密」通常是浪费。
不要自创随机数 | 用操作系统 CSPRNG（`getrandom` / `SecRandomCopyBytes`）；时间戳、PID、`rand()` 与 fork 前状态全部不行（第 05 卷）。
不要永久保存不需要的秘密 | 明文密钥、旧口令、调试日志中的 token 都应设过期与清理；备份同样纳入轮换。
不要用密码学解决人的问题 | 钓鱼、社工、内鬼靠流程、Passkey、限额与多签，不靠换更长的密钥（第 09、11 卷）。
:::

## 三个最常见的生产事故

:::warn ① JWT 的 `alg` 混淆
**现象**：服务端信任 header 里的 `alg`，攻击者改成 `none` 或把 RS256 换成 HS256 并用公钥当 HMAC 密钥。
**修法**：验签时固定期望算法（白名单），不读 header 选择算法；密钥用途分离（签名密钥不用于 MAC）。
:::

:::warn ② API 签名缺时间窗与 nonce
**现象**：只签 `secret + body` 不带时间戳与随机数，攻击者截获后可无限重放。
**修法**：签名覆盖 `timestamp + nonce + method + path + body hash`；服务端校验时间窗（±5 分钟）并缓存 nonce；密钥定期轮换。
:::

:::warn ③ 加密用了 ECB 或 IV 复用
**现象**：ECB 让相同明文块产生相同密文块，结构化数据（JSON、身份证号）直接暴露模式；GCM 的 nonce 复用会泄露异或关系并可使用户认证密钥被恢复。
**修法**：只用 AEAD；nonce 用计数器或随机 96 位且按密钥唯一；不确定就交给标准库生成。
:::

## 一句话总结

:::cards
数学上 | RSA 靠分解、ECC 靠离散对数、AES 靠代换置换、哈希靠压缩。四类难题，四种失败模式；量子计算只废掉前两类。
工程上 | 事故几乎都在实现：填充预言机、nonce 复用、IV 重复、alg 混淆。默认参数 + 标准库 + 不自己拼装，能消除 90% 的风险。
时间上 | 公钥算法有硬截止：2030 弃用、2035 禁用（第 17 卷）；对称与哈希没有这个问题，但也要维持 ≥128 位强度、把密钥提到 256 位。
成本上 | 签名 64 B 与 2,420 B 的差别，会变成每条 TLS 连接约 12 KB 的握手开销。PQC 迁移的第一约束是带宽与延迟，不是 CPU。
:::

---

<div class="lede">
<div class="lh">系列完</div>
<p>全系列 18 卷 + 2 附录走完了一条线：从「三个安全目标、六种原语」的地图（00 卷），到 RSA / ECC 的数学与陷阱（01–02）、对称与哈希随机（03–05）、PKI / TLS / KMS / 口令（06–09）、区块链 / MPC / API / 供应链（10–13）、事故与反模式（14–15）、PQC 算法与迁移（16–17），最后落到一步可查的速查卡（附录 B）与逐条可查的台账（附录 A）。</p>
<p>如果要继续深入，建议按「协议实现」方向走：抓一次真实 TLS 1.3 握手（Wireshark + keylog），对照第 07 卷的算法分工逐条核对；或者读一遍 libsodium / ring 的源码，看 AEAD 与 ECDH 的安全 API 边界长什么样。</p>
</div>
