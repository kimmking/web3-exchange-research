# PKI、X.509 证书与 mTLS

> 密钥交换只证明「某把公钥今天和你协商出了密钥」，不证明「这把公钥属于 example.com」。把公钥与身份绑定的是 PKI：一张由 CA 签名的 X.509 证书、一条到信任锚的链，以及一套在每次握手时执行的路径验证。这一层的工程事故不比算法少——吊销长期失灵、有效期越压越短、CA 被入侵能一次签出全网伪造证书。

<div class="lede">
<div class="lh">本卷速览</div>
<p>证书 = TBS 字段 + 签名算法 + CA 签名，本质是一个被签名的 JSON 式的键值记录（DER/ASN.1 编码）。验证 = 从信任锚出发，对链上每一张证书检查签名、有效期、基本约束（是否 CA、路径长度）、用途（KeyUsage/EKU）、名称约束，最后检查主机名是否匹配 SAN。</p>
<p>有效期正在被压缩：CA/B Forum 的 SC-081 把上限从 398 天压到 <strong>200 天（2026-03-15 起）→ 100 天（2027-03-15）→ 47 天（2029-03-15）</strong>；OCSP 被 Let's Encrypt 停止支持、短周期证书 + ACME 自动化正在替代吊销。</p>
</div>

:::stats
证书上限（2026-03 起） | 200 天 | CA/B Forum SC-081；之后 100 天（2027）、47 天（2029）
自签证书 DER（P-256） | 391 B | 本机实测；RSA-2048 787 B，Ed25519 326 B
自签证书 DER（ML-DSA-44） | 3,987 B | 约 P-256 的 10 倍；全链迁移后握手多 15–17 KB
CT 日志强制 | 2018 起 | Chrome 要求公开证书带 SCT，否则不信任
:::

## 一张证书的解剖

X.509 v3 证书在线上最常见的编码是 DER（二进制的 ASN.1），文本形式是 PEM（`-----BEGIN CERTIFICATE-----` 包裹的 Base64）。结构只有三层：

<figure>
<svg viewBox="0 0 700 292" role="img" aria-label="X.509 证书的字段结构">
  <g font-size="9.6">
    <text x="14" y="18" font-size="9.5" fill="#9a948d">Certificate ::= SEQUENCE { tbsCertificate, signatureAlgorithm, signatureValue }</text>

    <!-- TBS -->
    <rect x="24" y="30" width="382" height="236" rx="6" fill="#faf8f5" stroke="#d9d4ce"/>
    <text x="38" y="48" font-size="9.8" font-weight="650" fill="#5b3fa8">tbsCertificate（被签名的部分）</text>

    <g>
      <rect x="38" y="58" width="354" height="22" rx="3" fill="#fff" stroke="#e4e0da"/><text x="50" y="73" fill="#454240">version（v3）　serialNumber（≤20 字节，随机）</text>
      <rect x="38" y="84" width="354" height="22" rx="3" fill="#fff" stroke="#e4e0da"/><text x="50" y="99" fill="#454240">signature（算法 OID：ecdsa-with-SHA256…）</text>
      <rect x="38" y="110" width="168" height="40" rx="3" fill="#f1edf9" stroke="#d9cff0"/><text x="50" y="126" fill="#5b3fa8" font-weight="600">issuer</text><text x="50" y="140" fill="#7b7671">CA 的可分辨名（DN）</text>
      <rect x="212" y="110" width="180" height="40" rx="3" fill="#e8f2f3" stroke="#c8e0e2"/><text x="224" y="126" fill="#16636e" font-weight="600">validity</text><text x="224" y="140" fill="#5f6e70">notBefore / notAfter</text>
      <rect x="38" y="154" width="354" height="22" rx="3" fill="#fff" stroke="#e4e0da"/><text x="50" y="169" fill="#454240">subject（证书主体 DN；现代证书常为空，见 SAN）</text>
      <rect x="38" y="180" width="354" height="34" rx="3" fill="#e9f3ee" stroke="#cbe3d7"/><text x="50" y="196" fill="#1f6b4f" font-weight="600">subjectPublicKeyInfo：算法 + 公钥比特串</text><text x="50" y="209" fill="#546a60">P-256 公钥 65 B（DER 91 B）；ML-DSA-44 公钥 1,312 B（DER 1,334 B）</text>
      <rect x="38" y="218" width="354" height="40" rx="3" fill="#fff" stroke="#e4e0da"/>
      <text x="50" y="232" fill="#5b3fa8" font-weight="600">extensions ［3］（真正决定信任的字段）</text>
      <text x="50" y="247" fill="#7b7671">SAN（DNS/IP/URI）· BasicConstraints · KeyUsage · EKU · NameConstraints · CRLDP · AIA · SCT</text>
    </g>

    <!-- 签名区 -->
    <rect x="420" y="30" width="256" height="82" rx="6" fill="#fff" stroke="#e4e0da"/>
    <text x="434" y="48" font-size="9.8" fill="#454240" font-weight="600">signatureAlgorithm</text>
    <text x="434" y="64" font-size="9" fill="#7b7671">与 TBS 内算法一致，禁止混合</text>
    <text x="434" y="80" font-size="9" fill="#7b7671">（防止算法替换攻击）</text>
    <text x="434" y="100" font-size="8.8" fill="#9a948d">例：ecdsa-with-SHA256 / RSASSA-PSS</text>

    <rect x="420" y="122" width="256" height="86" rx="6" fill="#5b3fa8"/>
    <text x="434" y="142" font-size="9.8" fill="#fff" font-weight="600">signatureValue</text>
    <text x="434" y="160" font-size="9" fill="#d8cdf0">CA 的私钥对 tbsCertificate</text>
    <text x="434" y="175" font-size="9" fill="#d8cdf0">DER 编码的哈希做签名</text>
    <text x="434" y="195" font-size="8.6" fill="#b9a9e6">P-256：DER 签名约 70 B　·　ML-DSA-44：2,420 B</text>

    <rect x="420" y="222" width="256" height="44" rx="6" fill="#faf8f5" stroke="#e4e0da"/>
    <text x="434" y="240" font-size="9" fill="#454240">本机实测自签证书 DER：</text>
    <text x="434" y="256" font-size="9" fill="#5b3fa8" font-weight="600">RSA-2048 787 B · P-256 391 B · Ed25519 326 B</text>

    <text x="24" y="284" font-size="9" fill="#7b7671">验证时先看 extensions：没有 SAN 的证书、BasicConstraints 为 CA:TRUE 的终端证书、EKU 不含 serverAuth 的证书，都不该通过。</text>
  </g>
</svg>
<figcaption>图 1　X.509 v3 证书结构。真正决定信任的是 extensions：BasicConstraints 决定能不能当 CA、KeyUsage/EKU 决定能干什么、SAN 决定属于哪个主机名、NameConstraints 限制子 CA 能签什么。CN 从 2017 年起已不再用于主机名匹配。</figcaption>
</figure>

几个关系到安全性的细节：

| 字段 | 典型值 / 规则 | 如果写错 |
|:--|:--|:--|
| `serialNumber` | 随机、≤20 字节（CA/B 要求至少 64 bit 熵） | 序号碰撞导致吊销/审计困难 |
| `validity` | 受 CA/B Forum 上限约束；推荐 90 天甚至更短 | 长寿命证书把私钥泄露的风险窗口拉长 |
| `SAN` | 所有需要的 DNS/IP/URI 全部列入；可含通配符 | 只靠 CN 匹配 → 现代浏览器直接拒绝 |
| `BasicConstraints` | 终端证书 `CA:FALSE`；CA 证书 `CA:TRUE, pathlen` | 终端证书可签子证书 → 信任链被利用 |
| `KeyUsage` / `EKU` | 叶子证书至少 `digitalSignature`；服务器 `serverAuth`，客户端 `clientAuth` | 一张签名证书既能做证书又能做 TLS |
| `NameConstraints` | 子 CA 限制在指定域名/IP 范围 | 企业中间 CA 被入侵后可签发任意域名 |
| `AIA` / `CRLDP` | 签发者证书位置 / 吊销列表位置 | 链构建失败或无法检查吊销 |

## 信任链与路径验证

浏览器/操作系统内置一组**信任锚**（根证书），不信任任何不在链上的东西。服务器发送叶子证书外加若干中间证书；根证书通常不在链里（已在本地信任库）。验证算法在 RFC 5280 §6 中定义，实际实现（OpenSSL、BoringSSL、Go `crypto/x509`、rustls-webpki）遵循同一套步骤：

<figure>
<svg viewBox="0 0 700 286" role="img" aria-label="证书链路径验证流程">
  <g font-size="9.6">
    <text x="14" y="18" font-size="9.5" fill="#9a948d">从信任锚出发，逐张验证到叶子证书；任一环失败即拒连</text>

    <!-- 链 -->
    <rect x="24" y="36" width="170" height="54" rx="6" fill="#e9f3ee" stroke="#cbe3d7"/>
    <text x="109" y="56" text-anchor="middle" fill="#1f6b4f" font-weight="650">信任锚（根证书）</text>
    <text x="109" y="72" text-anchor="middle" fill="#5e7068" font-size="8.6">预装在系统/浏览器信任库</text>
    <text x="109" y="84" text-anchor="middle" fill="#7b7671" font-size="8.2">永不通过网络下发</text>

    <path d="M194 63 L234 63" stroke="#8f8899" marker-end="url(#ar)"/>
    <rect x="236" y="36" width="170" height="54" rx="6" fill="#f1edf9" stroke="#d9cff0"/>
    <text x="321" y="56" text-anchor="middle" fill="#5b3fa8" font-weight="650">中间 CA（可多级）</text>
    <text x="321" y="72" text-anchor="middle" fill="#6e6480" font-size="8.6">由根签发，随握手一起发</text>
    <text x="321" y="84" text-anchor="middle" fill="#7b7671" font-size="8.2">CA:TRUE，可带 NameConstraints</text>

    <path d="M406 63 L446 63" stroke="#8f8899" marker-end="url(#ar)"/>
    <rect x="448" y="36" width="228" height="54" rx="6" fill="#e8f2f3" stroke="#c8e0e2"/>
    <text x="562" y="56" text-anchor="middle" fill="#16636e" font-weight="650">叶子证书（本服务）</text>
    <text x="562" y="72" text-anchor="middle" fill="#55757a" font-size="8.6">SAN = api.example.com + 通配符</text>
    <text x="562" y="84" text-anchor="middle" fill="#7b7671" font-size="8.2">来源：证书文件或 ACME 自动签发</text>

    <!-- 验证步骤 -->
    <line x1="24" y1="110" x2="676" y2="110" stroke="#efece7"/>
    <text x="24" y="132" font-size="10" font-weight="650" fill="#1c1b1a">路径验证检查什么（RFC 5280 顺序）</text>

    <g fill="#454240">
      <rect x="24" y="144" width="208" height="50" rx="4" fill="#fff" stroke="#e4e0da"/>
      <text x="36" y="161" font-size="9.4" font-weight="600" fill="#5b3fa8">① 签名与算法一致性</text>
      <text x="36" y="176" font-size="8.6" fill="#7b7671">每张证书用 issuer 公钥验证签名；</text>
      <text x="36" y="188" font-size="8.6" fill="#7b7671">TBS 内外算法 OID 必须一致。</text>

      <rect x="246" y="144" width="208" height="50" rx="4" fill="#fff" stroke="#e4e0da"/>
      <text x="258" y="161" font-size="9.4" font-weight="600" fill="#5b3fa8">② 主体名称链接</text>
      <text x="258" y="176" font-size="8.6" fill="#7b7671">issuer DN == 上一级 subject DN；</text>
      <text x="258" y="188" font-size="8.6" fill="#7b7671">用 AKI/SKI 辅助定位签发者。</text>

      <rect x="468" y="144" width="208" height="50" rx="4" fill="#fff" stroke="#e4e0da"/>
      <text x="480" y="161" font-size="9.4" font-weight="600" fill="#5b3fa8">③ 有效期</text>
      <text x="480" y="176" font-size="8.6" fill="#7b7671">notBefore ≤ now ≤ notAfter；</text>
      <text x="480" y="188" font-size="8.6" fill="#7b7671">根证书过期同样导致整链失效。</text>

      <rect x="24" y="202" width="208" height="50" rx="4" fill="#fff" stroke="#e4e0da"/>
      <text x="36" y="219" font-size="9.4" font-weight="600" fill="#5b3fa8">④ 基本约束与用途</text>
      <text x="36" y="234" font-size="8.6" fill="#7b7671">CA 才能签子证书；路径长度受限；</text>
      <text x="36" y="246" font-size="8.6" fill="#7b7671">EKU 必须包含 serverAuth / clientAuth。</text>

      <rect x="246" y="202" width="208" height="50" rx="4" fill="#fff" stroke="#e4e0da"/>
      <text x="258" y="219" font-size="9.4" font-weight="600" fill="#5b3fa8">⑤ 吊销状态</text>
      <text x="258" y="234" font-size="8.6" fill="#7b7671">OCSP / CRL / Stapling；</text>
      <text x="258" y="246" font-size="8.6" fill="#7b7671">软失败（查询超时就放行）是常态。</text>

      <rect x="468" y="202" width="208" height="50" rx="4" fill="#5b3fa8"/>
      <text x="480" y="219" font-size="9.4" font-weight="600" fill="#fff">⑥ 主机名匹配（最常被跳过）</text>
      <text x="480" y="234" font-size="8.6" fill="#e1d8f2">对叶子证书的 SAN 做精确/通配符匹配，</text>
      <text x="480" y="246" font-size="8.6" fill="#e1d8f2">不是 issuer，不是 CN；大小写不敏感。</text>
    </g>

    <text x="24" y="276" font-size="9" fill="#7b7671">六步中任何一步被关掉（`InsecureSkipVerify`、只验链不验主机名、忽略过期），整条链的保证都归零。</text>
  </g>
</svg>
<figcaption>图 2　X.509 路径验证。工程上最容易犯的错是只做了 ①②③ 而跳过 ⑥：证书是给别的域名签的有效证书，签名链完全正确，但主机名不匹配——不检查就等于允许任意中间人用任意合法证书冒充你的服务。</figcaption>
</figure>

**实现的坑**（OpenSSL / Go / 自研都要注意）：

- **信任锚不是「链里自己带的」**：服务端发来的根证书不自动可信；必须来自本地 trust store（或应用显式配置的 CA bundle）。
- **on-path 攻击者可以夹带额外证书**（证书链注入），验证器必须只使用能构建到信任锚的路径，不要让最坏路径 O(n!) 拖垮 CPU。
- **通配符规则**：`*.example.com` 只匹配一级子域，不匹配 `a.b.example.com`，也不匹配 `example.com`；同理也不匹配 `*.com`。
- **时间与时区**：检查的是 UTC 对比；容器时钟漂移会让整批调用在证书生效/过期边界集体失败。
- **吊销的软失败**：OpenSSL、Go、Firefox 对 OCSP 不可达的默认策略并不一致，不能假设吊销被检查了。

## 有效期：从 398 天到 47 天

CA/B Forum 的 Ballot SC-081 在 2025 年通过，把公开信任 TLS 证书的最长有效期分三阶段压缩（并对域控验证复用期同步收紧）：

<figure>
<svg viewBox="0 0 700 232" role="img" aria-label="公开 TLS 证书最长有效期时间线">
  <g font-size="9.6">
    <text x="14" y="18" font-size="9.5" fill="#9a948d">公开信任 TLS 证书最长有效期（天）　CA/B Forum SC-081 分阶段</text>

    <!-- 坐标：2020-01 → 2029-12，x 44..676；每年 70.2px -->
    <line x1="44" y1="170" x2="676" y2="170" stroke="#d5cfc7"/>
    <g fill="#b3aca4" font-size="8.4" text-anchor="middle">
      <text x="44" y="186">2020</text><text x="114.2" y="186">2021</text><text x="184.4" y="186">2022</text>
      <text x="254.6" y="186">2023</text><text x="324.8" y="186">2024</text><text x="395" y="186">2025</text>
      <text x="465.2" y="186">2026</text><text x="535.4" y="186">2027</text><text x="605.6" y="186">2028</text><text x="675.8" y="186">2029</text>
    </g>
    <g stroke="#d5cfc7">
      <line x1="44" y1="166" x2="44" y2="174"/><line x1="184.4" y1="166" x2="184.4" y2="174"/>
      <line x1="324.8" y1="166" x2="324.8" y2="174"/><line x1="465.2" y1="166" x2="465.2" y2="174"/>
      <line x1="605.6" y1="166" x2="605.6" y2="174"/>
    </g>

    <!-- y: 398 -> y=56 ; 200 -> y=88 ; 100 -> y=124 ; 47 -> y=148 -->
    <text x="40" y="60" text-anchor="end" font-size="8.4" fill="#9a948d">398 天</text>
    <text x="40" y="92" text-anchor="end" font-size="8.4" fill="#9a948d">200 天</text>
    <text x="40" y="128" text-anchor="end" font-size="8.4" fill="#9a948d">100 天</text>
    <text x="40" y="152" text-anchor="end" font-size="8.4" fill="#9a948d">47 天</text>

    <!-- 398 段：2020-09-01 → 2026-03-15 -->
    <path d="M95 56 L465.2 56 L465.2 88" fill="none" stroke="#5b3fa8" stroke-width="2.2"/>
    <circle cx="95" cy="56" r="3.5" fill="#5b3fa8"/>
    <text x="102" y="46" font-size="8.8" fill="#5b3fa8" font-weight="600">2020-09 起：398 天</text>
    <text x="102" y="68" font-size="8.2" fill="#7b7671">Apple/Chrome/CA/B 同步收紧</text>

    <!-- 200 段：2026-03-15 → 2027-03-15 -->
    <path d="M465.2 88 L535.4 88 L535.4 124" fill="none" stroke="#16636e" stroke-width="2.2"/>
    <circle cx="465.2" cy="88" r="3.5" fill="#16636e"/>
    <text x="474" y="82" font-size="8.8" fill="#16636e" font-weight="600">2026-03-15：200 天</text>
    <text x="474" y="100" font-size="8.2" fill="#7b7671">本图数据截至 2026-12：当前生效</text>

    <!-- 100 段：2027-03-15 → 2029-03-15 -->
    <path d="M535.4 124 L605.6 124 L605.6 148" fill="none" stroke="#a8431f" stroke-width="2.2"/>
    <circle cx="535.4" cy="124" r="3.5" fill="#a8431f"/>
    <text x="543" y="140" font-size="8.8" fill="#a8431f" font-weight="600">2027-03：100 天</text>

    <!-- 47 段 -->
    <path d="M605.6 148 L676 148" fill="none" stroke="#a8431f" stroke-width="2.2" stroke-dasharray="4 3"/>
    <circle cx="605.6" cy="148" r="3.5" fill="#a8431f"/>
    <text x="614" y="164" font-size="8.8" fill="#a8431f" font-weight="600">2029-03-15：47 天</text>

    <text x="44" y="212" font-size="9" fill="#7b7671">有效期每缩短一档，人工换证的成本就升一档：47 天意味着一年至少 8 次续期，只能靠 ACME/ACME 类自动化与集中式证书管理。</text>
    <text x="44" y="226" font-size="9" fill="#9a948d">来源：CA/B Forum Ballot SC-081（2025 通过）；Let's Encrypt 默认 90 天并推动 ARI 自动续期，2025 年停止 OCSP 服务。</text>
  </g>
</svg>
<figcaption>图 3　公开 TLS 证书有效期时间线（真实年份等比）。2026-03 起上限 200 天、2027-03 起 100 天、2029-03 起 47 天；证书库存里每一个手工续期的证书都是未来的一次故障。</figcaption>
</figure>

**自动化是唯一可行路径**：ACME（RFC 8555）用 HTTP-01 / DNS-01 / TLS-ALPN-01 挑战证明域名控制权，自动签发并部署；ACME 客户端（certbot、lego、acme.sh、Caddy 内置）按有效期前 1/3 续期。生产上还应：

- 把证书和私钥放进密钥管理（Vault PKI、cert-manager、云 ACM），不要手工拷贝 `.pem` 文件到服务器。
- 用 CAA 记录限制哪些 CA 可为你的域名签发（`example.com. CAA 0 issue "letsencrypt.org"`）。
- 用证书透明日志（CT）监控自己的域名：`crt.sh`、Cloudflare CT alerts、Cert Spotter 能发现错误签发或内部泄露的域名。

## 吊销为什么长期失灵

证书被提前泄露/误签后，本应靠吊销让依赖方立即拒绝。但二十多年实践证明吊销链条非常脆弱：

| 机制 | 怎么工作 | 为什么不够 |
|:--|:--|:--|
| CRL | CA 定期发布被吊销序列号列表 | 文件越来越大、更新延迟、客户端不一定下载 |
| OCSP | 在线查询单个证书状态 | 隐私泄露（CA 知道你访问谁）；可用性差；多数实现是**软失败**（查不到就放行） |
| OCSP Stapling | 服务器缓存 OCSP 响应随握手下发 | 依赖服务器正确配置与刷新；被攻击者阻断时仍会软失败 |
| Must-Staple | 证书标记必须带 Stapling | 配置复杂、兼容性差，部署率低 |
| 短寿命证书 | 90 天 / 更短，过期即失效 | 把「撤销」问题转化成「续期」问题；不能即时吊销，但把窗口缩到小时/天级 |

2025 年 Let's Encrypt 停止 OCSP 支持、各大浏览器与研究界推动 CRLite/短寿命证书，方向已经明确：**用短周期 + 自动续期替代对吊销的依赖**；CRL/OCSP 只作为纵深防御保留。

## 信任链事故：CA 一旦失守

- **DigiNotar（2011）**：荷兰 CA 被入侵，攻击者签发了包括 `*.google.com` 在内数百张证书，用于伊朗境内的中间人；被各大浏览器移除信任，公司破产。教训：CA 的系统安全是全网的单点。
- **Symantec（2017）**：Google 调查发现 Symantec 的 CA 部门存在多次误签与流程失控，Chrome/Firefox 宣布逐步不信任其证书，最终 CA 业务出售给 DigiCert。
- **Let's Encrypt 交叉签名到期（2024）**：旧 Android 设备依赖的交叉签名 `DST Root CA X3` 过期导致部分客户端大面积报错，暴露了长尾客户端对旧根路径的依赖。
- **Entrust（2024）**：因多次合规与吊销流程问题，Chrome 与 Mozilla 宣布不再信任其新签发证书，大量企业/SaaS 被迫在数月内换 CA。

共同点：事故都**不是**伪造了某个签名算法，而是**签发流程与治理**出了问题。所以 `Certificate Transparency`（RFC 6962）要求所有公开信任证书把 SCT 提交到公开日志：任何 CA 签了你的域名，全世界都能查到。

## mTLS 与工作负载身份

服务间双向 TLS 的配置要点（也和云端工作负载身份相通）：

- 服务端要求客户端证书；客户端验证服务端主机名与 EKU（服务器 `serverAuth`，客户端 `clientAuth`）。
- 签发专用内部 CA（不要用公开 CA 签 mTLS 证书），或使用 SPIFFE/SPIRE 发放短期 X.509 SVID：SAN 里是 `spiffe://trust-domain/path`，有效期可短至分钟/小时级。
- 校验必须同时检查 SAN、EKU、链到内部信任锚；不要只检查「有证书」。
- 内部证书同样面临 47 天趋势？公开 CA 的 47 天上限不直接约束内部 CA，但短期+自动轮换是同向最佳实践。

```bash
# 观察一张公网证书的完整链与有效期
openssl s_client -connect example.com:443 -servername example.com -showcerts </dev/null 2>/dev/null \
  | openssl x509 -noout -subject -issuer -dates -ext subjectAltName

# 验证证书链（指定信任锚）
openssl verify -CAfile internal-root.pem -untrusted intermediate.pem server.pem
```

## 工程清单

:::cards
用 SAN 而不是 CN | 所有主机名/IP/URI 进 SAN；通配符只覆盖一级子域且不匹配裸域；代码里永远做主机名校验。
保留基本约束 | 终端证书 CA:FALSE；中间 CA 带 pathlen 与 NameConstraints；校验 EKU 的 serverAuth/clientAuth。
链要短而完整 | 只发中间证书、不发根；控制链长度（≤3 级）；用 `openssl s_client -showcerts` 验证实际下发内容。
把续期自动化 | ACME + cert-manager/Vault PKI；监控到期时间，告警阈值 ≤1/3 有效期；2029 年后 47 天周期无法手工维护。
接受吊销的边界 | 不要假设 OCSP 一定被检查；关键场景缩短证书寿命或用 CRLite；内部吊销用短寿命 SVID。
公开日志监控 | 为所有域名开 CT 监控与 CAA，发现非授权签发。
mTLS 正确校验 | 内部专用 CA；校验 SAN/EKU/链；短期 SVID 自动轮换；不要用 `verify=False` 或只验链不验主机名。
迁移预留 | 证书里换 ML-DSA 会让证书从约 0.4 KB 涨到 4 KB，提前在 06/17 卷的链大小预算里评估。
:::

## 结论

1. 证书本质是「CA 对一组字段的签名」，决定安全的是 extensions 与路径验证，而不是算法本身；工程上最容易死在跳过主机名校验或信任了链里自带的根。
2. 有效期被 CA/B Forum 压到 200 天（2026-03）→ 100 天（2027-03）→ 47 天（2029-03），自动化续期（ACME）与集中证书管理从「优化项」变成「生存项」。
3. 吊销机制（CRL/OCSP/Stapling）在可用性与隐私上都有硬伤，行业正用短寿命证书 + CT 日志监控替代；CA 被攻陷（DigiNotar、Symantec、Entrust）是系统性风险，CT 是唯一全网可见的早期预警。

**边界**：证书 DER 字节为本机 OpenSSL 3.5.2 自签实测（2026-12-18，CN=example.test，P-256 曲线 prime256v1）；CA/B Forum 有效期时间表以 SC-081 为准（写稿前复核）；OCSP 停止支持等厂商行为以 2026-12 前公告为据。

---

<div class="lede">
<div class="lh">下一卷 · 07 TLS 1.3、QUIC 与握手密码学</div>
<p>证书解决「对端是谁」，下一卷把它放进一次真实的 1-RTT 握手里：六个原语各在哪一步上场、密钥调度表的每一格从哪来、0-RTT 为什么有重放风险，以及 X25519MLKEM768 让 ClientHello 多出 1,216 字节的细节。</p>
</div>
