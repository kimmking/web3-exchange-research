# API 鉴权与 JOSE：JWT、OAuth、HMAC 签名

> 开放接口要回答三件事：谁在调用（身份）、能不能做这件事（授权）、请求有没有被改/被重放（完整性与新鲜性）。Token、Cookie、API Key、请求签名各有边界；JWT 只是其中一种「自包含令牌」的编码格式，却因为库默认值与开发者的想当然，成了渗透测试里最高频的入口。

<div class="lede">
<div class="lh">本卷速览</div>
<p>先把概念摆正：<strong>JWT 不是加密</strong>（JWS 只签名，载荷 Base64URL 明文可读，要保密用 JWE）；<strong>签名 ≠ 认证</strong>（验签只证明签发者签过，不证明令牌没被重放、也没证明 `aud`/`iss` 对）；<strong>Bearer Token 谁拿到都能用</strong>（泄露即失守，必须有短有效期与绑定）。</p>
<p>三类高频漏洞：① 算法混淆——`alg: none`、把 RS256 公钥当 HS256 密钥用；② 密钥注入——`kid` 路径穿越/注入、`jku`/`x5u` 让服务端去攻击者的 URL 取公钥；③ 不校验声明——`exp`、`aud`、`iss`、`typ` 任一漏验都能被重放或跨系统冒用。JOSE 正确用法是：固定算法白名单、只用成熟库的 verify、逐字段校验声明。</p>
</div>

:::stats
JWT 结构 | header.payload.signature | 载荷仅 Base64URL 编码，**不加密**
HS256 签名耗时 | 本机 HMAC-SHA256 1.10 GB/s | 小载荷下微秒级，适合单方系统
ES256 签名 / 验签 | 约 32 µs / 85 µs | 由 P-256 实测 31,358 / 11,785 ops/s 换算
RS256 签名 / 验签 | 约 709 µs / 22 µs | 由 RSA-2048 实测 1,411 / 45,444 ops/s 换算
:::

## 先分清四种机制

| 机制 | 证明什么 | 谁持有秘密 | 典型场景 | 主要风险 |
|:--|:--|:--|:--|:--|
| API Key（随机串） | 调用方身份 | 双方共享同一串 | 服务端到服务端、简单公开 API | 泄露即长期有效；常缺限速/范围 |
| HMAC 请求签名 | 身份 + 请求完整性 + 新鲜性 | 双方共享对称密钥 | 交易所 API、AWS SigV4、支付回调 | 重放、规范化歧义、密钥轮换缺失 |
| Bearer JWT | 签发者的声明（身份/权限） | 只有签发方持私钥（RS/ES/EdDSA） | OIDC、微服务间传递身份 | alg 混淆、声明漏验、无法吊销 |
| mTLS 客户端证书 | 传输层身份 | 各自持私钥 | 内部服务、金融对接 | 证书管理成本、校验不准（第 06 卷） |

## JWT/JWS 结构：哪里能藏攻击

<figure>
<svg viewBox="0 0 700 300" role="img" aria-label="JWT 结构与三类攻击">
  <g font-size="9.1">
    <!-- token 三段 -->
    <rect x="14" y="28" width="150" height="36" rx="5" fill="#f1edf9" stroke="#d9cff0"/>
    <text x="89" y="44" text-anchor="middle" fill="#5b3fa8" font-weight="650">header</text>
    <text x="89" y="57" text-anchor="middle" fill="#7b7671" font-size="7.8">{"alg":"ES256","kid":"k1"}</text>
    <text x="170" y="50" font-size="13" fill="#9a948d">.</text>
    <rect x="182" y="28" width="258" height="36" rx="5" fill="#e8f2f3" stroke="#c8e0e2"/>
    <text x="311" y="44" text-anchor="middle" fill="#16636e" font-weight="650">payload（仅 Base64URL，不是加密）</text>
    <text x="311" y="57" text-anchor="middle" fill="#55757a" font-size="7.8">{"sub":"u123","aud":"api","exp":…,"role":"trader"}</text>
    <text x="446" y="50" font-size="13" fill="#9a948d">.</text>
    <rect x="458" y="28" width="228" height="36" rx="5" fill="#e9f3ee" stroke="#cbe3d7"/>
    <text x="572" y="44" text-anchor="middle" fill="#1f6b4f" font-weight="650">signature</text>
    <text x="572" y="57" text-anchor="middle" fill="#4d6058" font-size="7.8">JWS：对 header.payload 的签名（ES256 64 B）</text>

    <!-- 三列攻击 -->
    <rect x="14" y="84" width="216" height="170" rx="7" fill="#fbeee8" stroke="#f0d8cc"/>
    <text x="28" y="103" font-weight="650" fill="#a8431f">① 算法混淆 / alg:none</text>
    <text x="28" y="120" fill="#7d5340" font-size="8.4">把 header 改成 {"alg":"none"}，</text>
    <text x="28" y="134" fill="#7d5340" font-size="8.4">签名段留空；校验方若接受</text>
    <text x="28" y="148" fill="#7d5340" font-size="8.4">就形同虚设。</text>
    <text x="28" y="166" fill="#7d5340" font-size="8.4">RS256 → HS256：把服务的 RSA</text>
    <text x="28" y="180" fill="#7d5340" font-size="8.4">公钥当 HMAC 密钥，攻击者用</text>
    <text x="28" y="194" fill="#7d5340" font-size="8.4">公开公钥自签任意令牌。</text>
    <text x="28" y="216" fill="#a8431f" font-size="8.4" font-weight="600">防线：固定允许的 alg 白名单；</text>
    <text x="28" y="230" fill="#a8431f" font-size="8.4" font-weight="600">按 alg 取对应密钥类型，禁止混用；</text>
    <text x="28" y="244" fill="#a8431f" font-size="8.4" font-weight="600">拒绝 none。</text>

    <rect x="242" y="84" width="216" height="170" rx="7" fill="#fbeee8" stroke="#f0d8cc"/>
    <text x="256" y="103" font-weight="650" fill="#a8431f">② 密钥注入：kid / jku / x5u</text>
    <text x="256" y="120" fill="#7d5340" font-size="8.4">kid = "../../dev/null" 或 SQL 注入</text>
    <text x="256" y="134" fill="#7d5340" font-size="8.4">让服务端取到已知/空密钥；</text>
    <text x="256" y="148" fill="#7d5340" font-size="8.4">jku/x5u 指向攻击者公钥 URL，</text>
    <text x="256" y="162" fill="#7d5340" font-size="8.4">服务端真的去拉取并信任。</text>
    <text x="256" y="180" fill="#7d5340" font-size="8.4">x5c 证书链未校验信任锚、</text>
    <text x="256" y="194" fill="#7d5340" font-size="8.4">未限定 kid 格式。</text>
    <text x="256" y="216" fill="#a8431f" font-size="8.4" font-weight="600">防线：kid 只作内部映射键</text>
    <text x="256" y="230" fill="#a8431f" font-size="8.4" font-weight="600">（白名单查表）；绝不禁用静态</text>
    <text x="256" y="244" fill="#a8431f" font-size="8.4" font-weight="600">JWKS；不从 jku/x5u 取密钥。</text>

    <rect x="470" y="84" width="216" height="170" rx="7" fill="#fbeee8" stroke="#f0d8cc"/>
    <text x="484" y="103" font-weight="650" fill="#a8431f">③ 不校验声明</text>
    <text x="484" y="120" fill="#7d5340" font-size="8.4">漏验 exp：过期令牌永久有效；</text>
    <text x="484" y="134" fill="#7d5340" font-size="8.4">漏验 aud：A 服务的令牌拿到</text>
    <text x="484" y="148" fill="#7d5340" font-size="8.4">B 服务也能用；漏验 iss：</text>
    <text x="484" y="162" fill="#7d5340" font-size="8.4">任意签发者都被接受。</text>
    <text x="484" y="180" fill="#7d5340" font-size="8.4">typ/cty 混淆、jti 不防重放、</text>
    <text x="484" y="194" fill="#7d5340" font-size="8.4">ECDSA 签名不归一化（延展性）。</text>
    <text x="484" y="216" fill="#a8431f" font-size="8.4" font-weight="600">防线：exp/nbf/aud/iss/sub 全验；</text>
    <text x="484" y="230" fill="#a8431f" font-size="8.4" font-weight="600">时钟偏移 ≤30 s；拒绝无 typ 或</text>
    <text x="484" y="244" fill="#a8431f" font-size="8.4" font-weight="600">把 JWT 当 session 传递。</text>

    <text x="14" y="276" font-size="8.8" fill="#7b7671">规范：RFC 8725（JWT BCP）要求算法白名单、明确校验全部声明、不得信任未验证头部参数；RFC 7515/7519 是格式定义，不是安全配置。</text>
    <text x="14" y="292" font-size="8.8" fill="#9a948d">符号：JWS = 签名（可读），JWE = 加密（5 段），JWT = 声明集；"JWT 加密了" 是错误说法。</text>
  </g>
</svg>
<figcaption>图 1　JWT 的三段结构与三类高频攻击。载荷只是 Base64URL，任何人都能读到 `role` 与 `sub`——所以不要把敏感数据塞进 JWT，也不要把它当「加密」。所有攻击的根因都是服务端信任了不可信输入（header 或未验声明）。</figcaption>
</figure>

令牌选型与单次耗时（由附录 A 台账换算，2026-12-05 实测）：

| 算法 | 签名密钥 | 验签密钥 | 单次签名 | 单次验签 | 适用 |
|:--|:--|:--|--:|--:|:--|
| HS256 | 共享秘密（≥32 B） | 同一共享秘密 | 由 HMAC 吞吐得微秒级 | 同左 | 单方签单方验（内部服务），不适合多方验证 |
| RS256 | RSA-2048 私钥 | 公钥 | ≈709 µs | ≈22 µs | 兼容旧系统；密钥 256 B、签名 256 B |
| ES256 | P-256 私钥 | 公钥 | ≈32 µs | ≈85 µs | 签名 64 B，性能与体积均衡；注意 s 归一化 |
| EdDSA | Ed25519 私钥 | 公钥 | ≈53 µs | ≈140 µs | 确定性 nonce、无延展性，新系统首选 |

## OAuth 2.1 / OIDC：授权码 + PKCE 是唯一默认

<figure>
<svg viewBox="0 0 700 286" role="img" aria-label="OAuth 2.1 授权码 + PKCE 流程">
  <g font-size="9.1">
    <text x="82" y="20" text-anchor="middle" font-weight="650" fill="#16636e">用户 / 浏览器</text>
    <text x="250" y="20" text-anchor="middle" font-weight="650" fill="#5b3fa8">客户端应用</text>
    <text x="440" y="20" text-anchor="middle" font-weight="650" fill="#454240">授权服务器（OIDC）</text>
    <text x="610" y="20" text-anchor="middle" font-weight="650" fill="#1f6b4f">资源 API</text>
    <line x1="82" y1="30" x2="82" y2="270" stroke="#c9c3bb" stroke-dasharray="3 3"/>
    <line x1="250" y1="30" x2="250" y2="270" stroke="#c9c3bb" stroke-dasharray="3 3"/>
    <line x1="440" y1="30" x2="440" y2="270" stroke="#c9c3bb" stroke-dasharray="3 3"/>
    <line x1="610" y1="30" x2="610" y2="270" stroke="#c9c3bb" stroke-dasharray="3 3"/>

    <path d="M250 52 L436 52" stroke="#5b3fa8" marker-end="url(#ar)"/>
    <text x="342" y="45" text-anchor="middle" fill="#5b3fa8" font-size="8.1">① 生成 code_verifier（43–128 字符 CSPRNG）+ code_challenge = S256(verifier)</text>
    <text x="342" y="64" text-anchor="middle" fill="#5b3fa8" font-size="8.1">重定向到 /authorize?response_type=code&amp;code_challenge=…&amp;state=…</text>

    <path d="M82 88 L86 88 L436 88" stroke="#16636e" stroke-dasharray="4 3" marker-end="url(#ar)"/>
    <text x="340" y="81" text-anchor="middle" fill="#16636e" font-size="8.1">② 用户认证并同意授权（Passkey / 口令+MFA）</text>

    <path d="M436 116 L90 116" stroke="#454240" marker-end="url(#ar)"/>
    <text x="260" y="109" text-anchor="middle" fill="#454240" font-size="8.1">③ 302 回调 redirect_uri?code=…&amp;state=…（state 必须与发起时一致）</text>

    <path d="M250 150 L436 150" stroke="#5b3fa8" marker-end="url(#ar)"/>
    <text x="342" y="143" text-anchor="middle" fill="#5b3fa8" font-size="8.1">④ POST /token：code + code_verifier + client_id（+ 客户端认证）</text>

    <path d="M436 184 L254 184" stroke="#1f6b4f" marker-end="url(#ar)"/>
    <text x="344" y="177" text-anchor="middle" fill="#1f6b4f" font-size="8.1">⑤ 校验 S256(verifier) == challenge → 颁发 access_token（+ 可选 refresh/id_token）</text>

    <path d="M250 218 L606 218" stroke="#16636e" marker-end="url(#ar)"/>
    <text x="430" y="211" text-anchor="middle" fill="#16636e" font-size="8.1">⑥ Authorization: Bearer &lt;token&gt;（短有效期；aud 必须是该 API）</text>
    <path d="M610 242 L254 242" stroke="#1f6b4f" marker-end="url(#ar)"/>
    <text x="432" y="235" text-anchor="middle" fill="#1f6b4f" font-size="8.1">⑦ 验证签名 / 声明 / 范围，返回数据</text>

    <text x="14" y="268" font-size="8.6" fill="#7b7671">PKCE：授权码即使被截获，没有 verifier 也换不到 token；public client 全部要求 PKCE。state 防登录 CSRF；OIDC 的 nonce 把 id_token 绑到本次认证。</text>
    <text x="14" y="282" font-size="8.6" fill="#9a948d">已移除：implicit flow、ROPC；refresh token 轮换 + 重复使用即撤销整条授权链；redirect_uri 精确匹配（禁止通配前缀）。</text>
  </g>
</svg>
<figcaption>图 2　OAuth 2.1 授权码 + PKCE。PKCE（RFC 7636）让「截获授权码」失去价值：令牌端点要求提交原始 `code_verifier`，其哈希必须等于发起时的 `code_challenge`；`state` 防 CSRF，OIDC `nonce` 防 id_token 重放。</figcaption>
</figure>

OAuth 工程规则（详细实现以 RFC 6749/7636/9700 与 OAuth 2.1 草案、OIDC Core 为准）：

- **只使用授权码 + PKCE（S256）**；SPA/移动端不存 client secret，靠 PKCE 与短寿命 access token。
- **redirect_uri 精确匹配**（协议+主机+路径），不允许通配符、不允许开放重定向；`state` 与 `nonce` 用 CSPRNG、一次性。
- **access token 短寿命**（分钟–小时级）+ 校验 `aud`（目标 API 标识）；**refresh token 轮换 + 复用检测**（同一 refresh 用两次即撤销整条链）。
- **scope 最小化**，按 API 校验 scope；服务间调用用 client credentials（机器对机器）或 mTLS 绑定令牌，不要复用用户令牌。
- **令牌不落 localStorage**（XSS 可读）；优先 `HttpOnly; Secure; SameSite` Cookie 或内存态 + BFF 模式。
- 签发端用 **EdDSA/ES256**，JWKS 通过受信端点发布并按 `kid` 轮换；验证端缓存 JWKS 但必须有刷新与限速（防止攻击者用未知 `kid` 打爆缓存）。

## 请求签名：HMAC + 时间戳 + nonce

开放 API（尤其交易所、支付）常用「共享密钥签请求」，因为不依赖令牌签发方、天然支持双方认证与防篡改。正确构造必须让签名覆盖**所有影响语义的字段**，并绑定**时间与一次性 nonce**：

<figure>
<svg viewBox="0 0 700 282" role="img" aria-label="HMAC 请求签名与防重放校验">
  <g font-size="9.1">
    <!-- 客户端 -->
    <rect x="14" y="30" width="300" height="150" rx="7" fill="#f1edf9" stroke="#d9cff0"/>
    <text x="28" y="50" font-weight="650" fill="#5b3fa8">客户端：签什么</text>
    <text x="28" y="68" fill="#6e6480" font-size="8.5">canonical = method ‖ path ‖ 排序后的 query ‖</text>
    <text x="28" y="82" fill="#6e6480" font-size="8.5">           关键 header(host, content-type, x-ts, x-nonce) ‖</text>
    <text x="28" y="96" fill="#6e6480" font-size="8.5">           SHA-256(body)</text>
    <text x="28" y="114" fill="#5b3fa8" font-size="8.5">sig = HMAC-SHA256(signing_key, x-ts ‖ x-nonce ‖ SHA-256(canonical))</text>
    <text x="28" y="132" fill="#7b7671" font-size="8.2">signing_key 可由主密钥按日期/服务 HMAC 派生（类 SigV4 的 scope）</text>
    <text x="28" y="148" fill="#7b7671" font-size="8.2">x-ts = Unix 秒，x-nonce = 128 bit CSPRNG 随机串</text>
    <text x="28" y="166" fill="#9a948d" font-size="8.2">请求头：Authorization: HMAC kid="k1", ts=…, nonce=…, sig=…</text>

    <!-- 服务端 -->
    <rect x="330" y="30" width="356" height="150" rx="7" fill="#e9f3ee" stroke="#cbe3d7"/>
    <text x="344" y="50" font-weight="650" fill="#1f6b4f">服务端：验什么（顺序有讲究）</text>
    <text x="344" y="68" fill="#4d6058" font-size="8.5">① 时间窗：|now − ts| ≤ 300 s，且 ts 非未来</text>
    <text x="344" y="84" fill="#4d6058" font-size="8.5">② nonce 未用过：Redis SETNX(key=sig_id, TTL=600s)</text>
    <text x="344" y="100" fill="#4d6058" font-size="8.5">③ 按 kid 取密钥（白名单，不信任请求里的 key）</text>
    <text x="344" y="116" fill="#4d6058" font-size="8.5">④ 重建 canonical，用常量时间比较重算的 HMAC</text>
    <text x="344" y="132" fill="#4d6058" font-size="8.5">⑤ 校验后立即标记 nonce 已用（防止并发重放窗口）</text>
    <text x="344" y="148" fill="#4d6058" font-size="8.5">⑥ 按 kid 支持新旧密钥并行窗口，过期删除</text>
    <text x="344" y="166" fill="#9a948d" font-size="8.2">非对称变体：用 ES256/EdDSA 签同样内容，服务端只存公钥。</text>

    <!-- 底部 -->
    <rect x="14" y="194" width="672" height="72" rx="6" fill="#faf8f5" stroke="#e4e0da"/>
    <text x="28" y="212" font-size="8.8" fill="#454240" font-weight="600">为什么不能 HMAC(body)？</text>
    <text x="28" y="228" font-size="8.4" fill="#7b7671">不带 method/path/query：同一签名可被挪到别的接口；不带时间戳：永久可重放；不带 nonce：窗口内可重复提交（下单重复、提币重复）。</text>
    <text x="28" y="244" font-size="8.4" fill="#7b7671">规范化歧义是真实漏洞来源（如 query 排序/编码不一致、重复参数、header 拼接注入），签名与验签必须共用同一份 canonical 实现。</text>
    <text x="28" y="258" font-size="8.4" fill="#a8431f">回调验签必须用常量时间比较，验签失败不返回细节；密钥轮换支持双密钥并行，禁止「停旧密钥」式硬切换。</text>
  </g>
</svg>
<figcaption>图 3　HMAC 请求签名与防重放。签名覆盖 method/path/query/headers/body 哈希 + 时间戳 + 一次性 nonce；服务端先查时间窗与 nonce 是否用过，再常量时间验签——只签 body 等于给攻击者开了「改路径、重放、重复下单」三道门。</figcaption>
</figure>

## 工程清单

:::cards
JWT 验证清单 | 固定算法白名单（不允许 none）；按 alg 取对应类型密钥；校验 exp/nbf/aud/iss/sub/typ；时钟偏移 ≤30 s；用库的 verify 而非自己拼字符串。
密钥与 kid | kid 只作内部映射键（白名单查表），禁止拼路径/SQL；禁用 jku/x5u/x5c 远程取钥；JWKS 只从受信端点取并缓存刷新。
令牌不进 URL | 不放 query string（日志/Referer 泄漏）、不放 localStorage（XSS）；优先 HttpOnly+Secure+SameSite Cookie 或 BFF。
OAuth 2.1 | 授权码 + PKCE（S256）；redirect_uri 精确匹配；state/nonce 一次性；禁止 implicit/ROPC；refresh token 轮换 + 复用检测。
请求签名 | 覆盖 method/path/query/headers/body 哈希 + ts + nonce；服务端时间窗 + nonce SETNX；常量时间比较；规范化实现唯一。
密钥轮换 | 支持双签名密钥并行与过期；kid 驱动路由；JWKS 缓存控制与限流；泄露后立即吊销且审计。
API Key 治理 | ≥256 bit 随机、只显示一次、库里存哈希、按 scope/租户隔离；泄漏可通过控制台即时吊销。
令牌吊销 | 高风险操作/改密/离职立即失效；JWT 用短寿命 + 黑名单 jti 或版本号；跨服务传播"身份版本"。
:::

## 结论

1. JWT 只是签名编码，不是加密也不是会话容器；正确验证 = 固定算法白名单 + 按 alg 取钥 + 验全声明 + 受信 JWKS + 拒绝 jku/x5u/kid 注入。
2. JOSE 签名算法的性能排序（本机实测换算）：ES256（32 µs）与 EdDSA（53 µs）远快于 RS256（709 µs），签名体积也更小；验签侧 RS256 最快（22 µs）但密钥/签名大 4 倍。
3. 开放 API 的默认组合是：OAuth 2.1 授权码 + PKCE 拿短寿命 Bearer Token（面向用户/第三方），服务间用 HMAC/EdDSA 请求签名覆盖全字段 + 时间窗 + nonce（面向机器），会话令牌绝不进 URL/localStorage。

**边界**：单次耗时由附录 A 台账 ops/s 换算（1/ops/s，2026-12-05 实测）；RFC 8725、RFC 7636、OAuth 2.1 与 OIDC 条款以最终文档为准；JWT 攻击清单来自公开漏洞类型与 RFC 8725 建议；不同库默认行为可能改变（如自动拒绝 alg:none），但不能依赖默认值。

---

<div class="lede">
<div class="lh">下一卷 · 13 供应链签名：代码、制品与 SBOM</div>
<p>代码从提交到上线经过 Git 仓库、CI、镜像仓库、包管理器、部署系统，每一环都可能被替换。下一卷讲 Sigstore、TUF 与 SBOM 签名如何给这条链建立可验证的信任根。</p>
</div>
