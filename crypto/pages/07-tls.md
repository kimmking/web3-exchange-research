# TLS 1.3、QUIC 与握手密码学

> 前面六卷的所有原语在一条 HTTPS 连接里同时开工：密钥交换（ECDH / 混合 KEM）、数字签名（证书与 CertificateVerify）、哈希（Transcript Hash）、密钥派生（HKDF）、AEAD（记录层）、MAC（Finished）。本卷把这些拼回一次真实的 1-RTT 握手，并给出读懂 TLS 1.3 的钥匙——密钥调度表。

<div class="lede">
<div class="lh">本卷速览</div>
<p>TLS 1.3（RFC 8446）做了三件事：删掉所有静态 RSA 密钥交换与 CBC 套件（只留前向保密的 (EC)DHE 与 AEAD），把握手压到 1-RTT，并用一张 HKDF 密钥调度表从握手秘密派生出每一把流量密钥、IV 与导出密钥。</p>
<p>两个工程事实必须记住：记录层的 nonce 是「IV ⊕ 序列号」，不需要额外随机数，但每条密钥有使用上限（AES-GCM 约 2²⁴·⁵ 条满尺寸记录后必须 KeyUpdate）；0-RTT 的数据不具前向保密且可被重放，只适合幂等的读请求。当前部署的下一个变量是 X25519MLKEM768：ClientHello 的 key_share 从 32 B 涨到 1,216 B。</p>
</div>

:::stats
1-RTT 握手 | 1 个往返 | 2-RTT 的 PSK 握手用于会话恢复
握手密钥来源 | HKDF-SHA256 | 标签前缀 "tls13 "
记录层 nonce | IV ⊕ seq | 12 字节 IV 与 64 位序列号异或
X25519MLKEM768 key_share | 1,216 B | ML-KEM-768 公钥 1,184 B + X25519 32 B
:::

## 1-RTT 握手：六种原语各在哪一步上场

<figure>
<svg viewBox="0 0 700 372" role="img" aria-label="TLS 1.3 1-RTT 握手的消息与时序">
  <g font-size="9.4">
    <!-- 两列 -->
    <rect x="70" y="20" width="130" height="26" rx="4" fill="#e8f2f3" stroke="#c8e0e2"/>
    <text x="135" y="37" text-anchor="middle" fill="#16636e" font-weight="650">客户端 Client</text>
    <rect x="470" y="20" width="130" height="26" rx="4" fill="#f1edf9" stroke="#d9cff0"/>
    <text x="535" y="37" text-anchor="middle" fill="#5b3fa8" font-weight="650">服务端 Server</text>
    <line x1="135" y1="46" x2="135" y2="352" stroke="#c9c3bb" stroke-dasharray="3 3"/>
    <line x1="535" y1="46" x2="535" y2="352" stroke="#c9c3bb" stroke-dasharray="3 3"/>

    <!-- 1 ClientHello -->
    <path d="M135 66 L531 66" stroke="#16636e" marker-end="url(#ar)"/>
    <text x="330" y="58" text-anchor="middle" fill="#16636e" font-weight="600">① ClientHello（明文）</text>
    <text x="330" y="80" text-anchor="middle" fill="#7b7671" font-size="8.3">random 32 B · supported_versions · key_share · sig_algs · ALPN</text>

    <!-- 2 ServerHello + 加密扩展握手 -->
    <path d="M535 110 L139 110" stroke="#5b3fa8" marker-end="url(#ar)"/>
    <text x="330" y="102" text-anchor="middle" fill="#5b3fa8" font-weight="600">② ServerHello + 加密扩展（握手密钥阶段）</text>
    <text x="330" y="124" text-anchor="middle" fill="#7b7671" font-size="8.3">key_share(server) → 双方算出 ECDHE 共享值 → 派生握手密钥</text>

    <rect x="240" y="132" width="270" height="22" rx="3" fill="#faf8f5" stroke="#e4e0da"/>
    <text x="375" y="147" text-anchor="middle" fill="#454240" font-size="8.6">EncryptedExtensions · Certificate · CertificateVerify · Finished</text>
    <text x="375" y="171" text-anchor="middle" fill="#7b7671" font-size="8.2">（CertificateVerify：服务端用证书私钥签握手上下文；Finished：HMAC 整个 Transcript）</text>

    <!-- 3 client Finished -->
    <path d="M135 196 L531 196" stroke="#16636e" marker-end="url(#ar)"/>
    <text x="330" y="188" text-anchor="middle" fill="#16636e" font-weight="600">③ Finished（客户端握手密钥）→ 可发应用数据</text>

    <!-- 4 应用数据 -->
    <path d="M135 232 L531 232" stroke="#1f6b4f" marker-end="url(#ar)" stroke-width="1.6"/>
    <path d="M535 258 L139 258" stroke="#1f6b4f" marker-end="url(#ar)" stroke-width="1.6"/>
    <text x="330" y="248" text-anchor="middle" fill="#1f6b4f" font-weight="600">④ 应用数据（应用流量密钥，AEAD 保护）</text>

    <!-- 阶段条 -->
    <rect x="70" y="284" width="620" height="20" rx="3" fill="#faf8f5" stroke="#e4e0da"/>
    <rect x="70" y="284" width="196" height="20" rx="3" fill="#f1edf9"/>
    <text x="168" y="298" text-anchor="middle" font-size="8.4" fill="#5b3fa8">握手密钥：EncryptedExtensions → Finished</text>
    <text x="380" y="298" text-anchor="middle" font-size="8.4" fill="#454240">应用流量密钥</text>
    <text x="580" y="298" text-anchor="middle" font-size="8.4" fill="#16636e">明文：仅 ClientHello / ServerHello</text>

    <text x="70" y="322" font-size="9" fill="#7b7671">一次 1-RTT 握手用到：ECDH/KEM（key_share）· 签名（CertificateVerify）· 哈希（Transcript）· HKDF（密钥派生）· AEAD（记录层）· HMAC（Finished）。</text>
    <text x="70" y="338" font-size="9" fill="#7b7671">证书链与 CertificateVerify 在 ServerHello 之后就被握手密钥加密，中间人既看不到证书也改不了握手上下文。</text>
    <text x="70" y="354" font-size="9" fill="#9a948d">后续可选消息：NewSessionTicket（PSK 票据，用于 0-RTT 或 2-RTT 恢复）· KeyUpdate。</text>
  </g>
</svg>
<figcaption>图 1　TLS 1.3 1-RTT 握手。与 TLS 1.2 相比：密钥交换只协商一次（不依赖证书私钥加密）、证书与 Finished 在握手密钥下加密传输、握手结束时双方已各自确认了同一份 Transcript Hash。</figcaption>
</figure>

| 消息 | 明文/加密 | 用到的原语 | 关键内容 |
|:--|:--|:--|:--|
| ClientHello | 明文 | CSPRNG、ECDH/KEM 公钥 | random（32 B）、key_share、supported_versions、signature_algorithms、ALPN |
| ServerHello | 明文 | ECDH/KEM 私钥运算 | 服务端 key_share、cipher suite；在发送后双方派生握手密钥 |
| EncryptedExtensions | 握手密钥 | AEAD | ALPN 选定、其他扩展 |
| Certificate | 握手密钥 | AEAD | 叶子证书 + 中间证书（不带根） |
| CertificateVerify | 握手密钥 | 签名（ECDSA/EdDSA/RSA-PSS） | 对「握手上下文 + Transcript Hash」的签名，证明持有证书私钥 |
| Finished | 握手密钥 | HMAC（finished_key） | 对完整 Transcript Hash 的 MAC；任一字节被改都会失败 |
| 应用数据 | 应用密钥 | AEAD | nonce = IV ⊕ 序列号 |

## 密钥调度表：TLS 1.3 的钥匙

TLS 1.3 所有密钥都由 HKDF（第 04 卷）派生，统一入口是：

```text
HKDF-Expand-Label(Secret, Label, Context, Length)
  = HKDF-Expand(Secret, HkdfLabel, Length)
HkdfLabel = Length(2 B) ‖ "tls13 " ‖ Label ‖ Context(1 B 长度前缀)
Derive-Secret(Secret, Label, Messages) = HKDF-Expand-Label(Secret, Label, Transcript-Hash(Messages), Hash.length)
```

<figure>
<svg viewBox="0 0 700 392" role="img" aria-label="TLS 1.3 密钥调度表">
  <g font-size="9">
    <!-- 列头 -->
    <text x="70" y="18" font-size="9.6" font-weight="650" fill="#1c1b1a">Early Secret</text>
    <text x="290" y="18" font-size="9.6" font-weight="650" fill="#1c1b1a">Handshake Secret</text>
    <text x="510" y="18" font-size="9.6" font-weight="650" fill="#1c1b1a">Master Secret → Application</text>

    <!-- PSK -->
    <rect x="14" y="34" width="66" height="30" rx="4" fill="#f1edf9" stroke="#d9cff0"/>
    <text x="47" y="52" text-anchor="middle" fill="#5b3fa8">PSK 或 0</text>
    <path d="M80 49 L96 49" stroke="#8f8899" marker-end="url(#ar)"/>
    <rect x="98" y="32" width="112" height="34" rx="4" fill="#5b3fa8"/>
    <text x="154" y="47" text-anchor="middle" fill="#fff" font-size="8.4">HKDF-Extract(0, PSK)</text>
    <text x="154" y="59" text-anchor="middle" fill="#d8cdf0" font-size="7.6">→ early_secret</text>
    <path d="M154 66 L154 86" stroke="#8f8899" marker-end="url(#ar)"/>
    <rect x="98" y="88" width="112" height="30" rx="4" fill="#fff" stroke="#c9c3bb"/>
    <text x="154" y="100" text-anchor="middle" fill="#454240" font-size="8">Derive-Secret("derived")</text>
    <text x="154" y="112" text-anchor="middle" fill="#7b7671" font-size="7.6">空上下文哈希</text>

    <!-- ECDHE -->
    <rect x="14" y="146" width="66" height="34" rx="4" fill="#e8f2f3" stroke="#c8e0e2"/>
    <text x="47" y="160" text-anchor="middle" fill="#16636e" font-size="8.4">ECDHE / KEM</text>
    <text x="47" y="172" text-anchor="middle" fill="#16636e" font-size="7.6">共享秘密</text>
    <path d="M80 164 L240 164 L240 112 L212 112" stroke="#8f8899" fill="none" marker-end="url(#ar)"/>
    <text x="154" y="140" text-anchor="middle" fill="#5b3fa8" font-size="8">↓ 输入共享值</text>
    <rect x="250" y="94" width="126" height="36" rx="4" fill="#16636e"/>
    <text x="313" y="109" text-anchor="middle" fill="#fff" font-size="8.2">HKDF-Extract(derived, ECDHE)</text>
    <text x="313" y="122" text-anchor="middle" fill="#c9e0e3" font-size="7.6">→ handshake_secret</text>

    <!-- Client/Server handshake traffic -->
    <path d="M376 112 L420 112" stroke="#8f8899" marker-end="url(#ar)"/>
    <rect x="422" y="46" width="128" height="34" rx="4" fill="#f1edf9" stroke="#d9cff0"/>
    <text x="486" y="60" text-anchor="middle" fill="#5b3fa8" font-size="7.8">Derive-Secret("c hs traffic")</text>
    <text x="486" y="72" text-anchor="middle" fill="#7b7671" font-size="7.4">Transcript: CH..SH</text>
    <path d="M550 63 L564 63" stroke="#8f8899" marker-end="url(#ar)"/>
    <text x="576" y="54" fill="#5b3fa8" font-size="7.8" font-weight="600">client hs secret</text>
    <text x="576" y="67" fill="#7b7671" font-size="7.4">→ key 16 B / iv 12 B</text>
    <text x="576" y="79" fill="#9a948d" font-size="7.2">（客户端 Finished 用）</text>

    <rect x="422" y="90" width="128" height="34" rx="4" fill="#f1edf9" stroke="#d9cff0"/>
    <text x="486" y="104" text-anchor="middle" fill="#5b3fa8" font-size="7.8">Derive-Secret("s hs traffic")</text>
    <text x="486" y="116" text-anchor="middle" fill="#7b7671" font-size="7.4">Transcript: CH..SH</text>
    <path d="M550 107 L564 107" stroke="#8f8899" marker-end="url(#ar)"/>
    <text x="576" y="98" fill="#5b3fa8" font-size="7.8" font-weight="600">server hs secret</text>
    <text x="576" y="111" fill="#7b7671" font-size="7.4">加密 EE / Cert / CV / Fin</text>

    <!-- master -->
    <path d="M313 130 L313 178" stroke="#8f8899" marker-end="url(#ar)"/>
    <rect x="250" y="180" width="126" height="30" rx="4" fill="#fff" stroke="#c9c3bb"/>
    <text x="313" y="193" text-anchor="middle" fill="#454240" font-size="8">Derive-Secret("derived", 空)</text>
    <text x="313" y="205" text-anchor="middle" fill="#7b7671" font-size="7.4">（把握手密钥与主密钥隔开）</text>
    <path d="M313 210 L313 226" stroke="#8f8899" marker-end="url(#ar)"/>
    <rect x="250" y="228" width="126" height="32" rx="4" fill="#1f6b4f"/>
    <text x="313" y="241" text-anchor="middle" fill="#fff" font-size="8.2">HKDF-Extract(derived, 0)</text>
    <text x="313" y="253" text-anchor="middle" fill="#c9e6d9" font-size="7.6">→ master_secret</text>

    <!-- application keys -->
    <path d="M376 244 L420 244" stroke="#8f8899" marker-end="url(#ar)"/>
    <rect x="422" y="180" width="128" height="34" rx="4" fill="#e9f3ee" stroke="#cbe3d7"/>
    <text x="486" y="194" text-anchor="middle" fill="#1f6b4f" font-size="7.8">Derive-Secret("c ap traffic")</text>
    <text x="486" y="206" text-anchor="middle" fill="#7b7671" font-size="7.4">Transcript: CH..server Fin</text>
    <path d="M550 197 L564 197" stroke="#8f8899" marker-end="url(#ar)"/>
    <text x="576" y="194" fill="#1f6b4f" font-size="7.8" font-weight="600">client app key</text>
    <text x="576" y="207" fill="#7b7671" font-size="7.4">→ AEAD 数据</text>

    <rect x="422" y="222" width="128" height="34" rx="4" fill="#e9f3ee" stroke="#cbe3d7"/>
    <text x="486" y="236" text-anchor="middle" fill="#1f6b4f" font-size="7.8">Derive-Secret("s ap traffic")</text>
    <text x="486" y="248" text-anchor="middle" fill="#7b7671" font-size="7.4">Transcript: CH..server Fin</text>
    <path d="M550 239 L564 239" stroke="#8f8899" marker-end="url(#ar)"/>
    <text x="576" y="236" fill="#1f6b4f" font-size="7.8" font-weight="600">server app key</text>
    <text x="576" y="249" fill="#7b7671" font-size="7.4">→ AEAD 数据</text>

    <!-- 底部：traffic key 展开 -->
    <line x1="14" y1="272" x2="686" y2="272" stroke="#efece7"/>
    <rect x="14" y="284" width="672" height="44" rx="5" fill="#faf8f5" stroke="#e4e0da"/>
    <text x="28" y="300" font-size="8.6" fill="#454240" font-weight="600">每把 traffic secret 再展开成 key 与 iv：</text>
    <text x="28" y="314" font-size="8.4" fill="#5b3fa8">key = HKDF-Expand-Label(secret, "key", "", key_length)　　iv = HKDF-Expand-Label(secret, "iv", "", 12)</text>
    <text x="28" y="325" font-size="8.2" fill="#7b7671">记录 nonce = iv XOR 左补零的 64 位序列号；同一连接内序列号单调递增，每条密钥最多用 2⁶⁴ 个序列号。</text>

    <text x="14" y="346" font-size="8.6" fill="#7b7671">另两路派生：exporter_master_secret（供应用层导出密钥，如 EAP-TLS / 鉴权绑定）与 resumption_master_secret（派生 PSK 票据，供 0-RTT 与 2-RTT 恢复）。</text>
    <text x="14" y="362" font-size="8.6" fill="#7b7671">"derived" 这一步不可省：它用 HKDF 把「握手阶段的秘密」与「主密钥的输入」隔开，保证密钥间不可互推。</text>
    <text x="14" y="378" font-size="8.6" fill="#9a948d">本机 OpenSSL 3.5.2 已实现完整 TLS 1.3 密钥调度与 X25519MLKEM768（`openssl list -tls-groups` 可查）。</text>
  </g>
</svg>
<figcaption>图 2　TLS 1.3 密钥调度表（RFC 8446 §7.1）。读法：每一步都是「上面的 secret 做 Extract，再按标签做 Derive-Secret」，Transcript Hash 作为 Context 绑定握手上下文；只需记住两个带「derived」的空标签是用来隔离阶段的，其余标签名直接说明用途。</figcaption>
</figure>

## 记录层：nonce 不随机，但每条密钥有上限

- 每条记录的 nonce = 12 字节 `iv` 与 64 位序列号（左补零）异或得到，无需额外随机数；序列号在每条密钥下从 0 开始，不跨密钥重用。
- 序列号被纳入 AEAD 输入，攻击者重排/丢弃/重复记录都会导致失败；记录头（类型、长度）作为 AAD 认证。
- 单条连接在同一密钥下的满尺寸记录条数有上限（RFC 8446 §5.5）：

| 套件 | 记录数上限 | 超过后 |
|:--|:--|:--|
| `TLS_AES_128_GCM_SHA256` / `TLS_AES_256_GCM_SHA384` | 约 2²⁴·⁵（约 2,400 万条） | 必须发送 KeyUpdate 换密钥；或直接重连 |
| `TLS_CHACHA20_POLY1305_SHA256` | 约 2⁶⁴（实际不可达） | 无需因上限换密钥 |

KeyUpdate 由任一方发送，接收方用 `HKDF-Expand-Label("traffic upd")` 派生下一代密钥，旧密钥立即废弃——这把「长连接连接数爆炸」时的密钥生命周期与 nonce 空间解耦。

## 前向保密、降级防护与 0-RTT

- **只保留 (EC)DHE**：TLS 1.3 删除了 RSA 密钥交换（配 `TLS_RSA_WITH_*` 的套件全部下线）与所有 CBC 套件；服务器的证书私钥只用于签名，不用于加密——**私钥泄露不能解密历史流量**（前向保密，PFS）。
- **降级哨兵**：兼容 TLS 1.2 的握手会把 `ServerHello.random` 最后 8 字节设为固定常量（`DOWNGRD\x01` / `\x00`），客户端发现即中断；再配合 `supported_versions` 扩展，中间人无法把 1.3 压回 1.2。
- **0-RTT（Early Data）**：客户端用上一次会话的 PSK 在 ClientHello 里直接带数据，省一个 RTT。代价：early data 密钥由 PSK 派生，**不具备前向保密**，且**可被重放**。工程规则：只允许幂等请求（GET/查询）；服务端用一次性票据或时间窗做 anti-replay；高价值操作（支付、下单、改密码）一律禁止 0-RTT。
- **PSK 票据**：`NewSessionTicket` 携带 nonce、ticket_age_add 与过期时间；服务端应从票据中取回 PSK 并校验年龄窗口。

## 混合密钥交换：X25519MLKEM768

TLS 1.3 的 `key_share` 扩展允许客户端直接发送多种密钥交换的公钥（猜测式发送，服务端选一个）。抗量子的第一步不是换证书，而是把**密钥交换做成混合**：X25519 + ML-KEM-768 拼接，输出共享秘密取两者拼接再进 HKDF。任何一个被攻破都不影响整体安全。

<figure>
<svg viewBox="0 0 700 238" role="img" aria-label="TLS 1.3 密钥共享字节对比">
  <g font-size="9.4">
    <text x="14" y="18" font-size="9.5" fill="#9a948d">key_share 扩展中「单个组」的密钥字节数（按 TLS 编码计算）</text>

    <text x="166" y="48" text-anchor="end" fill="#454240">X25519</text>
    <rect x="176" y="38" width="24" height="15" rx="2" fill="#16636e"/>
    <text x="208" y="49" font-size="8.6" fill="#16636e">32 B + 组号 2 B = 34 B</text>

    <text x="166" y="74" text-anchor="end" fill="#454240">P-256（未压缩点）</text>
    <rect x="176" y="64" width="48.8" height="15" rx="2" fill="#3f8f99"/>
    <text x="233" y="75" font-size="8.6" fill="#16636e">65 B</text>

    <text x="166" y="100" text-anchor="end" fill="#454240">ML-KEM-768（单独）</text>
    <rect x="176" y="90" width="432" height="15" rx="2" fill="#8f78cd"/>
    <text x="604" y="101" font-size="8.6" fill="#fff" text-anchor="end">1,184 B（封装公钥）</text>

    <text x="166" y="126" text-anchor="end" fill="#454240" font-weight="650">X25519MLKEM768（混合）</text>
    <rect x="176" y="116" width="432" height="15" rx="2" fill="#5b3fa8"/>
    <text x="604" y="127" font-size="8.6" fill="#fff" text-anchor="end">1,184 + 32 = 1,216 B</text>

    <line x1="176" y1="150" x2="670" y2="150" stroke="#e4e0da"/>
    <text x="176" y="170" fill="#454240" font-size="9">ClientHello 相对 X25519 增加 <tspan font-weight="650" fill="#5b3fa8">+1,184 B</tspan>；服务端响应带 ML-KEM 密文 1,088 B + X25519 32 B。</text>
    <text x="176" y="190" fill="#7b7671" font-size="9">换算成一个 RTT 内双向约 +2.3 KB；这仍在 TCP 初始窗口（通常 10 个 MSS ≈ 14 KB）以内，对握手 RTT 基本无感。</text>
    <text x="176" y="212" fill="#a8431f" font-size="9">真正的字节放大在证书：ML-DSA-44 自签证书 3,987 B（P-256 为 391 B，本机实测），全 PQC 证书链每连接多 15–17 KB。</text>
    <text x="176" y="230" fill="#9a948d" font-size="8.6">部署现状：Chrome/Edge 131、Firefox 132、OpenSSL 3.5、Go 1.24 已默认启用；TLS 组名 X25519MLKEM768，IANA 代码点 0x11EC。</text>
  </g>
</svg>
<figcaption>图 3　TLS 1.3 各组 key_share 的字节数。混合 KEM 把 ClientHello 的 key_share 从 32 B 拉到 1,216 B，但握手仍在一个往返内完成；代价主要体现在服务端证书链（第 16、17 卷）。</figcaption>
</figure>

```bash
# 查看本机 OpenSSL 支持的 TLS 1.3 组（含 X25519MLKEM768）
openssl list -tls-groups 2>/dev/null | grep -i -E "x25519|mlkem"

# 只跑一次握手，观察协商到的组与握手消息
openssl s_client -connect example.com:443 -servername example.com -tls1_3 -groups X25519MLKEM768 </dev/null
openssl s_client -connect example.com:443 -servername example.com -tls1_3 -msg </dev/null | head -40

# 记录解密（调试用，产物含明文会话密钥，严禁在生产或共享环境保留）
SSLKEYLOGFILE=/tmp/keys.log curl -sS https://example.com -o /dev/null
```

## QUIC：把 TLS 1.3 装进 UDP

QUIC（RFC 9000/9001）不是「UDP 上的 TLS」，而是把传输层与密码学握手合并设计：

- TLS 1.3 的握手消息装进 QUIC 的 CRYPTO 帧，**握手本身仍是 1-RTT**（复用时 0-RTT）；TLS 记录层被 QUIC 包保护取代。
- 每个 UDP 数据报里的每个包独立 AEAD 加密（头部保护用 AES-ECB / ChaCha20），包号用于 nonce，头部字段受保护；丢一个包不会阻塞其他流的数据（无队头阻塞）。
- 地址迁移（连接 ID）与 0-RTT 重放防护由 QUIC 传输层负责；服务端需配置 anti-replay 窗口与重试（Retry）机制。
- HTTP/3 运行在 QUIC 之上；抓包分析需要 QUIC 解密密钥（`SSLKEYLOGFILE` 同样适用）。

## 排障与调试

| 现象 | 常见原因 | 检查方式 |
|:--|:--|:--|
| `no protocols available` / 握手成功但 421 | ALPN 未匹配（h2/http1.1） | `s_client -alpn h2`；查服务端 ALPN 配置 |
| `unsupported protocol` | 服务端只开 TLS 1.2，或中间盒拦截 | `s_client -tls1_3`；`openssl version -a` |
| 大批 `handshake failure` 且只发生在新客户端 | 服务端密钥交换组/Signature 算法列表过旧 | `s_client -groups X25519MLKEM768`、`-sigalgs` |
| 偶发失败与时间边界重合 | 证书过期或客户端时钟漂移 | `s_client | openssl x509 -dates`；NTP |
| 连接建立后短时间大量 `bad record mac` | 负载均衡后端密钥不一致、会话票据跨机不共享 | 检查 ticket 密钥的共享与轮换 |

## 工程清单

:::cards
只开 TLS 1.3 | 兼容旧客户端再保留 TLS 1.2，但禁用 CBC、RSA 密钥交换与 SHA-1；确认 ECDHE 前向保密。
加密套件顺序 | 优先 `TLS_AES_128_GCM_SHA256`（AES-NI）与 `TLS_CHACHA20_POLY1305_SHA256`（无 AES 硬件）；客户端按能力协商。
0-RTT 白名单 | 只在幂等 GET/查询上允许 early data；支付、下单、改密禁用；服务端加 anti-replay。
混合 KEX 先上 | 服务端组顺序把 `X25519MLKEM768` 放在最前（OpenSSL 3.5+ 默认），无需换证书；监控握手字节与失败率。
会话票据与密钥共享 | 多实例必须共享 ticket 加密密钥，或用无状态票据 + 轮换密钥；避免 0-RTT 重放跨实例。
记录上限与 KeyUpdate | 长连接（gRPC/WebSocket over TLS）确认库会自动 KeyUpdate；不要自己拼记录层。
抓包与审计 | `SSLKEYLOGFILE` 只限调试环境；审计日志记录协议版本、套件、协商组与证书指纹，不记录会话密钥。
迁移节奏 | 现在是 KEX 混合（已默认）→ 证书/签名换 ML-DSA（2027+ 试点）；全链字节预算见 16/17 卷。
:::

## 结论

1. TLS 1.3 的安全性来自「删到只剩前向保密的 AEAD + 签名」与一张显式密钥调度表：任何一把密钥都能追溯到 HKDF 的输入、标签与握手 Transcript。
2. 记录层用 IV ⊕ 序列号构造 nonce、无需随机，但 AES-GCM 下每条密钥约 2²⁴·⁵ 条满记录就要 KeyUpdate；0-RTT 无前向保密且可重放，只适合幂等读。
3. X25519MLKEM768 已在本机 OpenSSL 3.5.2 可用并进入主流浏览器默认：key_share +1,184 B、握手仍 1-RTT；真正的大头是证书（ML-DSA-44 自签证书 3,987 B vs P-256 391 B，本机实测），这也是 16/17 卷的起点。

**边界**：握手消息字节数按 TLS 1.3 编码规则推算（key_share 1,216 B、ML-KEM 密文 1,088 B），未在真实网络上抓包；证书字节为本机自签实测；RFC 8446 的 2²⁴·⁵ 为规范给出的安全上限，各实现可能更保守；浏览器/库默认启用状态截至 2026-12。

---

<div class="lede">
<div class="lh">下一卷 · 08 密钥管理与信封加密</div>
<p>握手保护的是「传输中」，落盘的静态数据靠什么保护？下一卷讲为什么应用不该直接持有 DEK、KMS 与 HSM 的边界在哪、轮换时哪条路只重包不重加密数据，以及多租户密钥隔离怎么设计。</p>
</div>
