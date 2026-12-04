# 选型 · 实测 · 迁移

> 前面四页讲原理，这一页只回答三个问题：选哪个、多快、什么时候必须换。所有性能数字都是在本机单线程实测（OpenSSL 3.5.2 / Intel i5-1038NG7），规范与时间线以 FIPS 186-5、NIST SP 800-57、NIST IR 8547 为准。

<div class="lede">
<div class="lh">本页速览</div>
<p>选型没有悬念：签名用 Ed25519，密钥交换用 X25519，传数据用 AES-128-GCM 或 ChaCha20-Poly1305，口令用 Argon2id。需要兼容就用 ECDSA P-256 / RSA-PSS。真正的难题不是选算法，而是<strong>在 2030 年前把公钥算法换掉</strong>——这涉及证书链、HSM、固件和客户端兼容矩阵。</p>
</div>

:::stats
签名最快 | 31,358 ops/s | ECDSA P-256，本机单线程
验签最快 | 45,444 ops/s | RSA-2048，公钥指数 65537 的优势
签名最小 | 64 B | Ed25519，约 RSA-2048 的 1/4
PQC 签名代价 | 2,420 B | ML-DSA-44，是 Ed25519 的 38 倍
:::

## 全景对照

| 算法 | 类型 | 公钥 | 签名/输出 | 安全强度 | 签名 ops/s | 验签 ops/s | 主要用途 |
|:--|:--|--:|--:|:--|--:|--:|:--|
| RSA-2048 | 加密/签名 | 294 B | 256 B | 112 bit | 1,411 | 45,444 | 遗留 PKI、证书 |
| RSA-3072 | 加密/签名 | 422 B | 384 B | 128 bit | 470 | 22,489 | 当前兼容基线 |
| RSA-4096 | 加密/签名 | 550 B | 512 B | ~140 bit | 187 | 10,928 | 长周期根证书 |
| ECDSA P-256 | 签名 | 65 B | 71 B | 128 bit | 31,358 | 11,785 | TLS、JWT、FIDO |
| ECDSA P-384 | 签名 | 97 B | 103 B | 192 bit | 3,593 | 1,710 | 高保证场景 |
| Ed25519 | 签名 | 32 B | 64 B | 128 bit | 18,918 | 7,157 | SSH、TLS、代码签名 |
| Ed448 | 签名 | 57 B | 114 B | 224 bit | 13,012 | 4,015 | 高保证、少用 |
| X25519 | 密钥交换 | 32 B | 32 B 共享 | 128 bit | — | — | TLS 1.3 KEX |
| AES-128-GCM | AEAD | — | 16 B tag | 128 bit | — | — | 数据传输 |
| ChaCha20-Poly1305 | AEAD | — | 16 B tag | 128 bit | — | — | 无 AES-NI 设备 |
| ML-KEM-768 | KEM | 1,184 B | 1,088 B 密文 | 192 bit（L3） | — | — | 后量子 KEX |
| ML-DSA-44 | 签名 | 1,312 B | 2,420 B | 128 bit（L2） | — | — | 后量子签名 |

:::note 一个反直觉的实测结果
教科书常说「Ed25519 比 ECDSA 快」，但本机实测 P-256 的签名速度是 Ed25519 的 1.66 倍、验签是 1.65 倍。原因是 OpenSSL 3.5 对 P-256 有高度优化的汇编实现（利用 x86 的 ADX/MULX 做快速模约减），而 Ed25519 的实现没那么激进。

**这说明性能结论必须绑定实现版本**。选 Ed25519 的理由是「确定性 nonce + 定长编码 + 无填充陷阱」，不是「更快」。把它当性能银弹会失望。
:::

## 体积：PQC 真正的代价

后量子算法的数学换了，尺寸代价也换了量级。下图用对数刻度对比各算法的签名/输出长度——线性刻度下 64 字节的 Ed25519 会缩成一条线。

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

公钥算法的签名与验签成本天然不对称：私钥运算涉及秘密指数/标量，慢；公钥运算参数公开，可以预计算，快。RSA 的差距最大（约 32 倍），ECDSA 反过来（验签比签名慢，因为要做两次标量乘），Ed25519 介于中间。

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

## 按场景开处方

| 场景 | 推荐方案 | 不推荐 | 理由 |
|:--|:--|:--|:--|
| 对外 HTTPS | TLS 1.3 + 混合 KEX + AEAD | TLS 1.2 + CBC、RSA 密钥交换 | 前向保密；混合 KEX 已默认启用 |
| 内部 mTLS | Ed25519 证书 + X25519 | 自签 RSA-2048 | 短签名降低握手字节，轮换成本低 |
| 开放 API 鉴权 | HMAC-SHA256 + 时间戳 + nonce | 仅 API Key 明文传输 | 对称 MAC 最快，且无不可否认性 |
| 跨组织 API 鉴权 | Ed25519 请求签名 | HMAC（第三方无法验证） | 需要公开可验证性时只能签名 |
| JWT / 令牌 | EdDSA（Ed25519） | RS256、`alg: none` | 64 B 签名，避免 alg 混淆攻击 |
| 链上 / 钱包 | secp256k1 + RFC 6979 | 自实现 ECDSA、复用 k | 生态锁定；nonce 复用即丢私钥 |
| 静态数据加密 | AES-256-GCM + KMS 信封 | AES-CBC + 手工 MAC | 单一 AEAD，密钥分级 |
| 口令存储 | Argon2id | SHA-256、MD5、无盐 | 内存硬，抗 GPU 与 ASIC |
| 代码 / 制品签名 | Ed25519 或 ML-DSA-44 | RSA-2048 + SHA-1 | SHA-1 已实际碰撞 |
| 消息队列 / 日志 | HMAC-SHA256 + 序列号 | CRC、裸 SHA-256 | 需要密钥与防重放 |
| 长期归档 | AES-256-GCM + ML-KEM 封装 | RSA-OAEP 封装 | 先收集后解密（HNDL）风险 |

:::warn 三个最常见的生产事故
**① JWT 的 `alg` 混淆**：服务端信任 header 里的 `alg`，攻击者改成 `none` 或把 RS256 换成 HS256 并用公钥当 HMAC 密钥。修法：验签时固定期望算法，不读 header 选择算法。

**② API 签名缺时间窗与 nonce**：只签 `secret + body` 而不带时间戳，攻击者可无限重放。修法：签名覆盖 `timestamp + nonce + method + path + body hash`，服务端校验时间窗（如 ±5 分钟）并缓存 nonce。

**③ 加密用了 ECB**：相同明文块产生相同密文块，结构化数据（如 JSON、身份证号）会被直接读出模式。修法：只用 AEAD。
:::

## 后量子迁移：时间线已经确定

NIST 在 2026 年 10 月 27 日发布 NIST IR 8547 定稿，把量子脆弱的公钥算法统一到两个日期：**2030 年后弃用（deprecated），2035 年后禁用（disallowed）**。与 2024 年草案的关键差别是：不再只针对 112 位强度的 RSA-2048 和 P-224，而是覆盖**所有已批准强度**——RSA-3072、P-256、Ed25519 全部在内。

<figure>
<svg viewBox="0 0 700 312" role="img" aria-label="后量子迁移时间线">
  <g font-size="9.5">
    <!-- 标题 -->
    <text x="40" y="26" font-size="10" font-weight="650" fill="#16636e">标准与部署</text>

    <!-- 主线 -->
    <line x1="40" y1="150" x2="672" y2="150" stroke="#d5cfc7"/>
    <g stroke="#d5cfc7">
      <line x1="40" y1="146" x2="40" y2="154"/>
      <line x1="166.4" y1="146" x2="166.4" y2="154"/>
      <line x1="292.8" y1="146" x2="292.8" y2="154"/>
      <line x1="419.2" y1="146" x2="419.2" y2="154"/>
      <line x1="545.6" y1="146" x2="545.6" y2="154"/>
      <line x1="672" y1="146" x2="672" y2="154"/>
    </g>
    <g fill="#b3aca4" font-size="8" text-anchor="middle">
      <text x="40" y="168">2016</text><text x="166.4" y="168">2020</text>
      <text x="292.8" y="168">2024</text><text x="419.2" y="168">2028</text>
      <text x="545.6" y="168">2032</text><text x="666" y="168">2036</text>
    </g>

    <!-- 上轨事件 -->
    <line x1="40" y1="58" x2="672" y2="58" stroke="#efece7"/>
    <g fill="#16636e">
      <circle cx="40" cy="58" r="4"/>
      <circle cx="229.6" cy="58" r="4"/>
      <circle cx="292.8" cy="58" r="4"/>
      <circle cx="356" cy="58" r="4"/>
      <circle cx="419.2" cy="58" r="4"/>
    </g>
    <circle cx="419.2" cy="58" r="4" fill="#c9c3bb"/>

    <text x="44" y="40" font-size="8.5" fill="#16636e">NIST 启动 PQC 遴选</text>
    <text x="229.6" y="40" font-size="8.5" fill="#16636e" text-anchor="middle">选定 Kyber / Dilithium</text>
    <text x="356" y="40" font-size="8.5" fill="#16636e" text-anchor="middle">IR 8547 定稿</text>

    <line x1="292.8" y1="58" x2="292.8" y2="70" stroke="#c9c3bb"/>
    <text x="292.8" y="84" font-size="8.5" fill="#1f6b4f" text-anchor="middle">FIPS 203/204/205 发布</text>

    <line x1="419.2" y1="58" x2="419.2" y2="70" stroke="#c9c3bb"/>
    <text x="419.2" y="84" font-size="8.5" fill="#9a948d" text-anchor="middle">证书链 / HSM 逐步就位</text>

    <text x="356" y="92" font-size="7.5" fill="#9a948d" text-anchor="middle">2026-10-27</text>

    <!-- 现在 -->
    <line x1="385" y1="108" x2="385" y2="146" stroke="#5b3fa8" stroke-dasharray="3 3"/>
    <text x="380" y="112" font-size="7.6" fill="#5b3fa8" text-anchor="end">现在（2026-12）</text>

    <!-- 合规里程碑 -->
    <text x="40" y="196" font-size="10" font-weight="650" fill="#a8431f">合规时限（NIST IR 8547）</text>

    <circle cx="482.4" cy="150" r="5" fill="#a8431f"/>
    <circle cx="514" cy="150" r="5" fill="#a8431f"/>
    <circle cx="640.4" cy="150" r="5" fill="#a8431f"/>


    <text x="482.4" y="186" font-size="9" fill="#a8431f" text-anchor="middle" font-weight="650">2030 弃用起点</text>
    <text x="514" y="204" font-size="8.6" fill="#a8431f" text-anchor="middle">2031 联邦签名截止</text>

    <text x="640.4" y="186" font-size="9" fill="#a8431f" text-anchor="middle" font-weight="650">2035 禁用</text>
    <text x="640.4" y="204" font-size="8" fill="#7d5340" text-anchor="middle">NIST 下不再批准</text>

    <text x="40" y="232" font-size="8.6" fill="#7d5340">弃用范围：RSA / ECDSA / EdDSA / DH / MQV / RSA 密钥建立，全部强度等级（含 RSA-3072、P-256、Ed25519）。</text>
    <text x="40" y="248" font-size="8.6" fill="#7d5340">联邦要求更早：高价值资产与高影响系统的 KEM 须在 2030-12-31 前、数字签名须在 2031-12-31 前完成 PQC 化。</text>
  </g>
</svg>
<figcaption>图 3　后量子时间线。横轴按真实年份等比绘制：从「现在」到 2030 只有四年，而证书有效期、HSM 采购、客户端兼容矩阵的调整周期通常就要两到三年——这意味着迁移必须现在启动。</figcaption>
</figure>

:::note 替代标准
密钥建立用 **FIPS 203（ML-KEM）**，NIST 推荐 ML-KEM-768 为默认参数；数字签名用 **FIPS 204（ML-DSA）** 与 **FIPS 205（SLH-DSA）**。对称与哈希不需要替换：AES、SHA-2、SHA-3 只需维持 ≥128 位强度，Grover 算法只带来平方级削弱。NIST 另外选定了 HQC 作为 ML-KEM 的备选，相关 FIPS 仍在制定中。
:::

### 已经可以上线的部分

TLS 1.3 的密钥交换**不需要等**。X25519MLKEM768（组 ID 0x11EC，RFC 10024）已经在 Chrome/Edge 131、Firefox 132、Safari 26、OpenSSL 3.5、Go 1.24 中默认启用，Cloudflare 报告其网络中过半 TLS 1.3 流量已使用后量子密钥交换。

- 客户端 key share：ML-KEM-768 封装公钥 1,184 B + X25519 公钥 32 B = **1,216 B**
- 服务端响应：ML-KEM 密文 1,088 B + X25519 公钥 32 B = **1,120 B**
- 两个共享密钥拼接后进 HKDF，攻击者必须同时攻破 ML-KEM 与 X25519 才能解密

代价是 ClientHello 超过一个典型 MTU，部分老中间件会因分片失败而握手异常。这是目前 PQC 上线最常见的故障模式，排查时先看 TLS 终止设备与负载均衡器是否支持大 ClientHello。

### 签名是最后一段路

证书链迁移比密钥交换难得多，因为要改 CA、HSM、OCSP、证书透明日志，还要考虑客户端信任库。截至 2025 年底没有公开信任的后量子网站证书，早期证书预计 2026 年出现，广泛可用要到 2027 年之后。

能做的是**先迁移自己控制两端的签名**：服务间 mTLS、制品签名、固件签名、内部令牌。这些不需要公开信任链，可以立即上 ML-DSA-44 或「Ed25519 + ML-DSA」双签。

## 迁移检查清单

1. **盘清资产**：列出所有用到公钥算法的地方——TLS 终止、令牌签发、代码签名、密钥封装、第三方 SDK。每项标注「保护数据的寿命」，寿命超过 2030 的优先迁移。
2. **建立密码敏捷性**：算法名不硬编码在业务代码里，证书和密钥标识携带算法，集成测试断言协商出的算法而不只是「连接成功」。
3. **先上混合密钥交换**：所有自控 TLS 端点开启 X25519MLKEM768，观察 ClientHello 体积导致的中间件问题。
4. **同步升级依赖**：OpenSSL 3.5+、Go 1.24+、BoringSSL、Java 25+（含 ML-KEM/ML-DSA）、rustls 的 PQ 分支。
5. **签名双轨**：内部系统用「经典 + PQC」双签，验证器两者都验；公开证书等 CA/B Forum 与浏览器信任库就绪。
6. **HSM 与固件提前采购**：PQC 密钥体积大，老 HSM 的槽位与性能可能不够。硬件设计周期以年计，NIST 明确要求硬件厂商现在就开始集成。
7. **保留回退开关**：混合方案的意义是「任一分量安全即可」，但部署上仍要能一键关闭 PQ 分量，应对极端兼容问题。

:::note 一个容易忽略的优先级
「先收集后解密」（Harvest Now, Decrypt Later）意味着**今天被录走的 TLS 流量，只要保护期超过量子计算成熟时间，就等于已经泄露**。所以迁移优先级不看系统新旧，看数据寿命：身份数据、医疗记录、密钥材料、长期归档排在最前面，会话类流量可以稍后。
:::

## 一句话总结

:::cards
数学上 | RSA 靠分解、ECC 靠离散对数、AES 靠代换置换、哈希靠压缩。四类难题，四种失败模式。
工程上 | 事故几乎都在实现：填充预言机、nonce 复用、IV 重复、alg 混淆。默认参数 + 标准库 + 不自己拼装，能消除 90% 的风险。
时间上 | 公钥算法有硬截止：2030 弃用、2035 禁用。对称与哈希没有这个问题，但也要维持 ≥128 位强度。
成本上 | 签名 64 B 与 2,420 B 的差别，会变成每条 TLS 连接 15 KB 的握手开销。PQC 迁移的第一约束是带宽与延迟，不是 CPU。
:::

<div class="lede">
<div class="lh">系列完</div>
<p>五页覆盖了从原语到迁移的完整链路。如果要继续深入，建议按「协议实现」方向走：抓一次真实 TLS 1.3 握手（Wireshark + keylog），对照本系列的算法分工逐条核对；或者从 libsodium / ring 的源码读一遍 AEAD 与 ECDH 的封装边界，那里能看到「安全 API 长什么样」。</p>
</div>
