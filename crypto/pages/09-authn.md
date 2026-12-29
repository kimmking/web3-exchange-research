# 口令、MFA 与 Passkey

> 人能记住的秘密熵只有 20–40 bit，却是绝大多数系统唯一、或最后一道防线。口令存储靠慢哈希把离线爆破成本抬高；MFA 靠第二个独立因子挡住撞库与钓鱼；Passkey（WebAuthn）把第二个因子绑定到 origin，从协议层消灭钓鱼——但前提是注册、断言与恢复流程都实现对了。

<div class="lede">
<div class="lh">本卷速览</div>
<p>口令存储的演进只有四步：明文（错）→ 裸哈希（错）→ 加盐快哈希（仍不够）→ <strong>加盐 + 内存硬慢哈希</strong>（Argon2id ≥19 MiB, t=2）。实测一次 Argon2id 43 ms、PBKDF2 600k 轮 151 ms，而单次 SHA-256 是微秒级——慢哈希的全部意义是把「每秒能猜多少次」从十亿级压到十几次。</p>
<p>MFA 里短信 OTP 只能算弱因子（SIM swap / SS7），TOTP 是合格基线但仍有钓鱼与重放窗口问题；<strong>Passkey/WebAuthn 是唯一在设计上抗钓鱼的因子</strong>：认证器把私钥绑定到 RP ID（域名），只对真实 origin 的挑战签名，钓鱼站拿不到可用签名。代价是恢复流程必须重新设计。</p>
</div>

:::stats
Argon2id 推荐参数 | 19 MiB / t=2 | 本机 43.0 ms/次；OWASP 2024 最低建议
PBKDF2 合规替代 | 600,000 轮 | 本机 151.1 ms/次；GPU 友好，仅兼容用
TOTP 时间步 | 30 秒 / 6 位 | RFC 6238；HMAC-SHA1，160-bit 种子
Passkey 挑战 | ≥16 字节随机 | WebAuthn 要求 challenge 至少 128 bit 熵
:::

## 口令存储：四步演进，缺一不可

<figure>
<svg viewBox="0 0 700 236" role="img" aria-label="口令存储的四个阶段与防护">
  <g font-size="9.2">
    <rect x="14" y="24" width="160" height="114" rx="7" fill="#fbeee8" stroke="#f0d8cc"/>
    <text x="94" y="44" text-anchor="middle" font-weight="650" fill="#a8431f">① 明文存储</text>
    <text x="94" y="62" text-anchor="middle" fill="#7d5340">数据库泄漏 = 全部账号</text>
    <text x="94" y="78" text-anchor="middle" fill="#7d5340">直接失守</text>
    <text x="94" y="102" text-anchor="middle" font-size="8.4" fill="#9a5f4a">拖库后零成本</text>
    <text x="94" y="124" text-anchor="middle" font-size="8.2" fill="#a8431f">禁止</text>

    <rect x="184" y="24" width="160" height="114" rx="7" fill="#fbeee8" stroke="#f0d8cc"/>
    <text x="264" y="44" text-anchor="middle" font-weight="650" fill="#a8431f">② 裸哈希</text>
    <text x="264" y="62" text-anchor="middle" fill="#7d5340">SHA-256(pwd)</text>
    <text x="264" y="78" text-anchor="middle" fill="#7d5340">彩虹表 / 字典直接命中</text>
    <text x="264" y="102" text-anchor="middle" font-size="8.4" fill="#9a5f4a">相同口令 → 相同哈希</text>
    <text x="264" y="124" text-anchor="middle" font-size="8.2" fill="#a8431f">同样禁止</text>

    <rect x="354" y="24" width="160" height="114" rx="7" fill="#faf8f5" stroke="#e4e0da"/>
    <text x="434" y="44" text-anchor="middle" font-weight="650" fill="#454240">③ 加盐 + 快哈希</text>
    <text x="434" y="62" text-anchor="middle" fill="#454240">SHA-256(salt ‖ pwd)</text>
    <text x="434" y="78" text-anchor="middle" fill="#454240">彩虹表失效，但 GPU 仍快</text>
    <text x="434" y="102" text-anchor="middle" font-size="8.4" fill="#7b7671">盐只防预计算，不防暴力</text>
    <text x="434" y="124" text-anchor="middle" font-size="8.2" fill="#7b7671">仍不够</text>

    <rect x="524" y="24" width="162" height="114" rx="7" fill="#e9f3ee" stroke="#cbe3d7"/>
    <text x="605" y="44" text-anchor="middle" font-weight="650" fill="#1f6b4f">④ 加盐慢哈希（内存硬）</text>
    <text x="605" y="62" text-anchor="middle" fill="#1f6b4f">Argon2id(m=19MiB,t=2)</text>
    <text x="605" y="78" text-anchor="middle" fill="#4d6058">每次猜测强制 43 ms 与 19 MiB</text>
    <text x="605" y="102" text-anchor="middle" font-size="8.4" fill="#7b7671">GPU/ASIC 并行度被内存带宽锁死</text>
    <text x="605" y="124" text-anchor="middle" font-size="8.2" fill="#1f6b4f">推荐</text>

    <path d="M174 80 L182 80 M344 80 L352 80 M514 80 L522 80" stroke="#8f8899" marker-end="url(#ar)"/>

    <text x="14" y="166" font-size="9" fill="#7b7671">本机实测（附录 A）：Argon2id m=19 MiB, t=2, p=1 = 43.0 ms；Argon2id m=64 MiB, t=3 = 190.9 ms；PBKDF2-HMAC-SHA256 600k 轮 = 151.1 ms。</text>
    <text x="14" y="184" font-size="9" fill="#7b7671">口令入库格式建议：`$argon2id$v=19$m=19456,t=2,p=1$&lt;salt-b64&gt;$&lt;hash-b64&gt;`，参数随记录存储，便于后续升级。</text>
    <text x="14" y="202" font-size="9" fill="#7b7671">选型：Argon2id 优先；只能合规用 PBKDF2 时 600k 轮起；scrypt 次选；bcrypt cost≥12 只用于遗留系统（72 字节截断）。</text>
    <text x="14" y="222" font-size="8.8" fill="#9a948d">配合控制：每用户独立随机盐（≥16 B）· pepper 放 KMS/HSM · 已泄露口令黑名单（HIBP k-anonymity）· 登录限速与异常检测。</text>
  </g>
</svg>
<figcaption>图 1　口令存储的四个阶段。前三步每一步都必要但不充分：盐让彩虹表失效，却挡不住「每个口令都暴力试一遍」；慢哈希 + 内存硬才让离线爆破从秒级变成年级。</figcaption>
</figure>

实现细节：

- **盐**：每用户 ≥16 字节 CSPRNG 随机，与哈希一起存（盐不需要保密）；**pepper** 是全局额外秘密，放 KMS/HSM，数据库单独泄露后仍无法离线爆破——但 pepper 丢失 = 全部用户无法登录，必须有 escrow 流程。
- **比较**：用 `argon2-cffi` 的 `verify()` 或 `hmac.compare_digest`，禁止 `==`（时序泄漏，第 15 卷）。
- **升级参数**：登录成功时若记录里的参数低于当前基线，用明文口令重新计算并更新哈希——这是唯一无痛的参数升级时机。
- **限速与反枚举**：同一账号/同一 IP 滑动窗口限速；登录失败文案不区分「用户不存在」与「口令错误」；重置口令接口同样限速（防账号枚举）。
- **黑名单**：注册/改密时查泄露口令库（HIBP k-anonymity API 或离线字典），拒绝前 10 万常见口令。

### 拖库之后：KDF 强度决定生死

LastPass 2022 年事件是典型教材：攻击者先入侵开发环境，再取得云存储密钥，**拖走了加密的口令库**。LastPass 声称用户数据仍加密，但保护强度完全取决于主口令和它用的 KDF——旧账户的 PBKDF2 迭代数只有数万级，远低于今天 60 万轮（本机 151.1 ms）的基线，更没有内存硬；弱主口令在 GPU 面前可被离线爆破。结论不是「别用云口令库」，而是：

1. 托管方能在被拖库时保护你的，只剩 KDF 参数和主口令熵——它们必须按「假设密文已经泄露」来设计；
2. 服务端加密的密钥材料与密文不能由同一权限域持有（第 08 卷 KEK/DEK 隔离）。

## 登录协议：不要自创，尽量让口令不出网

- **别造轮子**：不要设计「客户端 hash 后发服务器」的登录——服务端拿到哈希就等于口令；也不要自写「随机数挑战 + HMAC」协议，容易缺域分离、重放窗口或绑定。
- **PAKE（口令认证密钥交换）**：SRP（RFC 5054）、OPAQUE 这类协议让双方在不暴露口令、也不暴露「口令哈希等价物」的前提下完成认证，服务器被拖库后无法直接拿存储值冒充用户。有库就用库，没有库优先上 Passkey。
- **防枚举与撞库**：统一错误信息、统一响应时间（对不存在用户也做一次 dummy 慢哈希）、IP/设备维度限速；撞库（credential stuffing）只能靠「泄露口令库比对 + 风险评分 + MFA」防护。
- **账号恢复**：恢复通道的强度不能低于登录本身，否则它是一个绕过口。邮箱重置链接必须是 128 bit 以上 CSPRNG 令牌、一次性、短有效期（≤15 分钟）、使用后即失效，并绑定 IP/UA 变更告警。

## MFA：TOTP 是合格基线，短信只是「多一步」

<figure>
<svg viewBox="0 0 700 226" role="img" aria-label="TOTP 时间窗与校验">
  <g font-size="9.2">
    <text x="14" y="18" font-size="9.5" fill="#9a948d">TOTP（RFC 6238）：T = floor(unix_time / 30)，code = HOTP(K, T) mod 10⁶</text>

    <!-- 时间轴 -->
    <line x1="40" y1="96" x2="660" y2="96" stroke="#d5cfc7"/>
    <!-- 5 个时间格 -->
    <g>
      <rect x="100" y="60" width="100" height="34" rx="4" fill="#faf8f5" stroke="#e4e0da"/>
      <text x="150" y="80" text-anchor="middle" fill="#7b7671">T−2</text>
      <rect x="200" y="60" width="100" height="34" rx="4" fill="#e9f3ee" stroke="#cbe3d7"/>
      <text x="250" y="80" text-anchor="middle" fill="#1f6b4f" font-weight="600">T−1（接受）</text>
      <rect x="300" y="54" width="100" height="46" rx="4" fill="#5b3fa8"/>
      <text x="350" y="75" text-anchor="middle" fill="#fff" font-weight="650">T（当前）</text>
      <text x="350" y="90" text-anchor="middle" fill="#d8cdf0" font-size="7.8">30 秒窗口</text>
      <rect x="400" y="60" width="100" height="34" rx="4" fill="#e9f3ee" stroke="#cbe3d7"/>
      <text x="450" y="80" text-anchor="middle" fill="#1f6b4f" font-weight="600">T+1（接受）</text>
      <rect x="500" y="60" width="100" height="34" rx="4" fill="#faf8f5" stroke="#e4e0da"/>
      <text x="550" y="80" text-anchor="middle" fill="#7b7671">T+2</text>
    </g>
    <g font-size="8.4" fill="#9a948d" text-anchor="middle">
      <text x="150" y="116">+30s</text><text x="250" y="116">+30s</text><text x="350" y="122">now</text><text x="450" y="116">+30s</text><text x="550" y="116">+30s</text>
    </g>
    <text x="40" y="150" font-size="8.8" fill="#7b7671">校验：服务端用共享种子对 T−1、T、T+1 三个窗口各算一次，任一匹配即通过（容忍 ±1 个时间步的时钟漂移）。</text>
    <text x="40" y="168" font-size="8.8" fill="#a8431f">防重放：记录「该用户上次成功使用的时间步」，同一步码只能用一次，否则 30 秒内可被截获重用。</text>
    <text x="40" y="186" font-size="8.8" fill="#7b7671">种子：每用户 160 bit 随机，加密存库（或放 HSM）；二维码/密钥与口令分离存储与备份；恢复码 8–10 个一次性高熵串。</text>
    <text x="40" y="206" font-size="8.6" fill="#9a948d">注意：校验窗口放宽到 ±2 步以上会显著增加在线猜测面（6 位码每次窗口约 1/10⁶，需配合限速）。</text>
  </g>
</svg>
<figcaption>图 2　TOTP 校验窗口与防重放。TOTP 挡得住「只知道口令」的攻击，挡不住实时钓鱼（用户把码填进钓鱼站，攻击者 25 秒内转填）与中间人；它只是一个合格的时间步因子，不是抗钓鱼因子。</figcaption>
</figure>

| 因子 | 抗 SIM swap | 抗实时钓鱼 | 抗重放 | 体验 / 成本 | 结论 |
|:--|:--|:--|:--|:--|:--|
| 短信 OTP | 差（SIM swap、SS7） | 差（可转发） | 差（时间窗） | 体验好、成本低 | 只作辅助，绝不当唯一 MFA |
| TOTP App | 好 | 差（可实时转填） | 中（时间步去重） | 无需网络、易踩「二维码只有一次」坑 | 合格基线 |
| 推送确认 | 好 | 中（MFA 疲劳轰炸） | 好（带数字匹配） | 依赖厂商 App | 需防疲劳：数字匹配 + 限速 |
| Passkey / WebAuthn | 好 | **好（origin 绑定）** | 好（challenge 一次性 + 签名计数） | 体验最好（生物识别） | 首选，全站推广 |

## Passkey / WebAuthn：唯一抗钓鱼的因子

WebAuthn（W3C）定义浏览器与认证器（平台钥匙串、硬件安全密钥、手机）之间的 API；FIDO2 的 CTAP2 定义认证器与客户端之间的协议。核心思想：**私钥只生成在认证器里、永不离开；签名内容包含真实 origin 与一次性 challenge**。钓鱼站是另一个 origin，认证器不会签。

<figure>
<svg viewBox="0 0 700 304" role="img" aria-label="WebAuthn 注册与断言时序">
  <g font-size="9.1">
    <!-- 三条列 -->
    <text x="84" y="20" text-anchor="middle" font-weight="650" fill="#5b3fa8">租户 / RP 服务</text>
    <text x="330" y="20" text-anchor="middle" font-weight="650" fill="#16636e">浏览器（client）</text>
    <text x="590" y="20" text-anchor="middle" font-weight="650" fill="#1f6b4f">认证器（私钥不出）</text>
    <line x1="84" y1="30" x2="84" y2="286" stroke="#c9c3bb" stroke-dasharray="3 3"/>
    <line x1="330" y1="30" x2="330" y2="286" stroke="#c9c3bb" stroke-dasharray="3 3"/>
    <line x1="590" y1="30" x2="590" y2="286" stroke="#c9c3bb" stroke-dasharray="3 3"/>

    <!-- 注册 -->
    <rect x="10" y="36" width="682" height="18" rx="3" fill="#f1edf9"/>
    <text x="18" y="49" font-size="8.8" fill="#5b3fa8" font-weight="650">注册（navigator.credentials.create）</text>
    <path d="M84 70 L322 70" stroke="#5b3fa8" marker-end="url(#ar)"/>
    <text x="200" y="64" text-anchor="middle" font-size="8.2" fill="#5b3fa8">challenge(≥16 B) · rpId · userId · pubKeyCredParams · excludeCredentials</text>
    <path d="M330 88 L582 88" stroke="#16636e" marker-end="url(#ar)"/>
    <text x="456" y="81" text-anchor="middle" font-size="8.2" fill="#16636e">clientDataHash(origin + challenge) → authenticatorMakeCredential</text>
    <path d="M590 106 L338 106" stroke="#1f6b4f" marker-end="url(#ar)"/>
    <text x="468" y="99" text-anchor="middle" font-size="8.2" fill="#1f6b4f">attestationObject（authData + 公钥 + 签名）· credentialId</text>
    <path d="M330 124 L92 124" stroke="#16636e" marker-end="url(#ar)"/>
    <text x="208" y="117" text-anchor="middle" font-size="8" fill="#16636e">客户端把原始 challenge 透传回服务端</text>
    <text x="200" y="137" text-anchor="middle" font-size="8" fill="#7b7671">服务端校验：challenge 匹配 → origin == RP ID → 验签名 → 存 credentialId + 公钥</text>

    <!-- 断言 -->
    <rect x="10" y="148" width="682" height="18" rx="3" fill="#e8f2f3"/>
    <text x="18" y="161" font-size="8.8" fill="#16636e" font-weight="650">登录（navigator.credentials.get）</text>
    <path d="M84 182 L322 182" stroke="#5b3fa8" marker-end="url(#ar)"/>
    <text x="200" y="176" text-anchor="middle" font-size="8.2" fill="#5b3fa8">新的 challenge（一次性）· rpId · allowCredentials</text>
    <path d="M330 200 L582 200" stroke="#16636e" marker-end="url(#ar)"/>
    <text x="456" y="193" text-anchor="middle" font-size="8.2" fill="#16636e">clientDataHash（含 origin）→ authenticatorGetAssertion</text>
    <path d="M590 218 L338 218" stroke="#1f6b4f" marker-end="url(#ar)"/>
    <text x="468" y="211" text-anchor="middle" font-size="8.2" fill="#1f6b4f">signature（私钥签 authenticatorData ‖ clientDataHash）· credentialId</text>
    <path d="M330 236 L92 236" stroke="#16636e" marker-end="url(#ar)"/>
    <text x="208" y="229" text-anchor="middle" font-size="8" fill="#16636e">服务端验签：用已存公钥 + 同样的签名内容</text>
    <text x="200" y="250" text-anchor="middle" font-size="8" fill="#7b7671">检查 challenge 未被用过 · RP ID hash · flags（UV 是否验证用户）· 签名计数器</text>

    <text x="14" y="272" font-size="8.8" fill="#7b7671">抗钓鱼的来源：clientDataJSON 里的 origin 被认证器/浏览器强制写入真实来源，钓鱼站是不同 origin，认证器不为它签名；攻击者也无法把签名挪到自己的域。</text>
    <text x="14" y="290" font-size="8.8" fill="#9a948d">部署：Passkey 可同步（iCloud/Google/密码管理器，多设备）或设备绑定（硬件密钥）；企业可要求 attestation 但注意隐私与生态兼容。</text>
  </g>
</svg>
<figcaption>图 3　WebAuthn 注册与断言。注意服务端只做三件事：发一次性 challenge、校验 origin/RP ID、用存下的公钥验签。任何「把 userID 或口令当 challenge」的实现都会让签名失去防重放意义。</figcaption>
</figure>

实现要点与常见坑：

- **challenge**：服务端生成、一次性、≥16 字节随机、与 session 绑定，验证后立即作废；不要在前端生成。
- **RP ID / origin**：严格等于注册时的域名（含端口规则），`localhost` 与 IP 不可混用；子域需要显式配置 `rpId` 为注册域。
- **userVerification**：生物识别/PIN 验证用户（UV）；企业高安全可要求 `preferred` 或 `required`，但要准备认证器不支持时的降级。
- **计数器**：认证器返回的 signCount 若不增加，可能意味着凭证被克隆（同步型 Passkey 的计数器可能恒为 0，需按策略接受并记录）。
- **恢复**：Passkey 丢失（设备损坏/换机）必须有恢复路径：多设备注册多个 passkey、备用硬件密钥、恢复码；恢复通道不得绕过 MFA。
- **不要自己实现 FIDO**：用成熟服务端库（webauthn-rs、py_webauthn、@simplewebauthn/server、fido2-lib）并固定版本。

## 工程清单

:::cards
存入口令用慢哈希 | Argon2id（≥19 MiB, t=2, p=1）每用户随机盐；PBKDF2 仅合规且 600k 轮起；pepper 进 KMS/HSM。
登录流程别自创 | 用成型的 OIDC/Passkey/PAKE 库；登录错误统一文案与耗时防枚举；全接口限速。
恢复不走旁路 | 重置令牌 128 bit+、一次性、≤15 分钟；恢复流程至少等价于登录强度；改密后踢掉所有会话。
MFA 分层 | TOTP + 去重时间步；短信只作辅助；推送确认防疲劳（数字匹配）；高价值操作强制 UV。
全站 Passkey | 注册/断言用标准库；challenge 一次性、服务端生成；rpId/origin 严格校验；准备多凭证与恢复码。
种子与会话密钥存储 | TOTP 种子加密入库；会话令牌 128 bit+ CSPRNG，库里存哈希，Cookie 加 Secure/HttpOnly/SameSite。
WeAuthn 日志 | 记录 credentialId、signCount、UV、attestation 决策，便于审计与异常（新设备首登告警）。
:::

## 结论

1. 口令存储安全 = 慢哈希 + 内存硬 + 每用户盐 + 参数可升级；本机 Argon2id 19 MiB, t=2 为 43.0 ms，PBKDF2 600k 151.1 ms。
2. MFA 的选择排序是 Passkey/WebAuthn > TOTP > 推送 > 短信；TOTP 仅解决「知道口令」的攻击，不抗实时钓鱼，且同一时间步必须去重防重放。
3. Passkey 的抗钓鱼来自 origin 绑定 + 一次性 challenge + 认证器内私钥；实现错误（前端生成 challenge、不校 origin、不防重放）会让它退化成一个普通签名。

**边界**：KDF 耗时来自附录 A 台账（2026-12-18，本机单线程）；TOTP/WebAuthn 参数来自 RFC 6238 与 W3C WebAuthn Level 2/3、CTAP2 公开规范；LastPass 2022 事件细节以其官方公告为准；Passkey 平台同步行为随厂商实现变化，部署前在目标矩阵实测。

---

<div class="lede">
<div class="lh">下一卷 · 10 区块链密码学：地址、钱包与交易签名</div>
<p>把同一套原语放进价值转移场景：私钥怎样变成地址、助记词怎样派生出无数密钥、一笔交易签的到底是什么字节、以及用户资产丢失的每一条密码学路径。</p>
</div>
