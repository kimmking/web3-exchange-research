# 代码评审：16 个密码学反模式

> 把前面十四卷的事故与不变量压成 16 段可以直接对照的代码。每条三段：**错法**（PR 里长什么样）、**结果**（怎么被打/属于哪类事故）、**改法**（可直接替换的正确写法）。建议整卷贴进团队的 PR 模板与 CI 检查清单。

<div class="lede">
<div class="lh">本卷速览</div>
<p>16 条按类别分六组：随机数（1、14）、对称（2、3、4、12）、哈希与口令（5、7）、公钥（9、10、15）、协议与令牌（11、13）、工程与依赖（6、8、16）。每条都对应一条不变量；如果只能先修六条，选 1、3、5、7、11、13——这六项在真实漏洞统计里占绝大多数。</p>
<p>用法：评审时先看 diff 里有没有触碰密码学 API（`random`、`cipher`、`hash`、`sign`、`verify`、`jwt`、`tls`、`cert`）；有就逐条对表。本卷所有反例都是「看起来能跑」的代码，测试通过不等于安全。</p>
</div>

:::stats
反模式 | 16 条 | 6 组：随机 / 对称 / 哈希 / 公钥 / 协议 / 工程
最高频 | 弱随机、nonce 复用、比较泄漏 | 覆盖 90% 的代码级密码学漏洞
一键自查 | 见每组「改法」 | 可直接替换为成熟库调用
对应事故 | A–F 六类 | 第 14 卷档案
:::

<figure>
<svg viewBox="0 0 700 250" role="img" aria-label="16 个反模式的类别与严重度矩阵">
  <g font-size="8.8">
    <text x="14" y="16" fill="#7b7671" font-weight="650">16 个反模式 · 类别 × 严重度（红=高，橙=中，灰=低；数字为条目序号）</text>
    <!-- 表头 -->
    <text x="230" y="38" text-anchor="middle" fill="#7b7671" font-size="8.4">高（可致密钥泄露/全站失守）</text>
    <text x="410" y="38" text-anchor="middle" fill="#7b7671" font-size="8.4">中（可致数据泄露/绕过）</text>
    <text x="590" y="38" text-anchor="middle" fill="#7b7671" font-size="8.4">低—中（隐患/合规）</text>

    <g>
      <text x="14" y="66" fill="#454240" font-weight="600">随机数</text>
      <rect x="140" y="50" width="180" height="26" rx="4" fill="#fbeee8" stroke="#f0d8cc"/><text x="230" y="67" text-anchor="middle" fill="#a8431f" font-weight="650">1 弱随机源</text>
      <rect x="320" y="50" width="180" height="26" rx="4" fill="#fbeee8" stroke="#f0d8cc"/><text x="410" y="67" text-anchor="middle" fill="#a8431f" font-weight="650">14 克隆/快照后未重种</text>
      <rect x="500" y="50" width="180" height="26" rx="4" fill="#faf8f5" stroke="#e4e0da"/>

      <text x="14" y="98" fill="#454240" font-weight="600">对称加密</text>
      <rect x="140" y="82" width="180" height="26" rx="4" fill="#fbeee8" stroke="#f0d8cc"/><text x="230" y="99" text-anchor="middle" fill="#a8431f" font-weight="650">3 GCM nonce 复用</text>
      <rect x="320" y="82" width="180" height="26" rx="4" fill="#fbeee8" stroke="#f0d8cc"/><text x="410" y="99" text-anchor="middle" fill="#a8431f" font-weight="650">2 ECB / CBC 无 MAC</text>
      <rect x="500" y="82" width="180" height="26" rx="4" fill="#fbeee8" stroke="#f0d8cc"/><text x="590" y="99" text-anchor="middle" fill="#a8431f" font-weight="650">4 自创组合 · 12 加密≠认证</text>

      <text x="14" y="130" fill="#454240" font-weight="600">哈希 / 口令</text>
      <rect x="140" y="114" width="180" height="26" rx="4" fill="#fbeee8" stroke="#f0d8cc"/><text x="230" y="131" text-anchor="middle" fill="#a8431f" font-weight="650">7 快哈希存口令</text>
      <rect x="320" y="114" width="180" height="26" rx="4" fill="#faf8f5" stroke="#e4e0da"/><text x="410" y="131" text-anchor="middle" fill="#454240" font-weight="650">5 非恒定时间比较</text>
      <rect x="500" y="114" width="180" height="26" rx="4" fill="#faf8f5" stroke="#e4e0da"/><text x="590" y="131" text-anchor="middle" fill="#454240" font-weight="650">6 缺域分离/拼接歧义</text>

      <text x="14" y="162" fill="#454240" font-weight="600">公钥 / 签名</text>
      <rect x="140" y="146" width="180" height="26" rx="4" fill="#fbeee8" stroke="#f0d8cc"/><text x="230" y="163" text-anchor="middle" fill="#a8431f" font-weight="650">10 手搓密码学/nonce</text>
      <rect x="320" y="146" width="180" height="26" rx="4" fill="#fbeee8" stroke="#f0d8cc"/><text x="410" y="163" text-anchor="middle" fill="#a8431f" font-weight="650">9 PKCS#1 v1.5 · 15 盲签</text>
      <rect x="500" y="146" width="180" height="26" rx="4" fill="#fbeee8" stroke="#f0d8cc"/><text x="590" y="163" text-anchor="middle" fill="#a8431f" font-weight="650">8 密钥进日志/同权限</text>

      <text x="14" y="194" fill="#454240" font-weight="600">协议 / 令牌</text>
      <rect x="140" y="178" width="180" height="26" rx="4" fill="#fbeee8" stroke="#f0d8cc"/><text x="230" y="195" text-anchor="middle" fill="#a8431f" font-weight="650">11 JWT alg 混淆</text>
      <rect x="320" y="178" width="180" height="26" rx="4" fill="#fbeee8" stroke="#f0d8cc"/><text x="410" y="195" text-anchor="middle" fill="#a8431f" font-weight="650">13 跳过证书校验</text>
      <rect x="500" y="178" width="180" height="26" rx="4" fill="#faf8f5" stroke="#e4e0da"/>

      <text x="14" y="226" fill="#454240" font-weight="600">工程 / 依赖</text>
      <rect x="140" y="210" width="360" height="26" rx="4" fill="#fff7ed" stroke="#f0dcc4"/><text x="230" y="227" text-anchor="middle" fill="#a8431f" font-weight="650">16 依赖停更 / 算法退役不跟进</text>
      <rect x="320" y="210" width="180" height="26" rx="4" fill="#fff7ed" stroke="#f0dcc4"/><text x="500" y="227" text-anchor="middle" fill="#454240">（横跨多格）</text>
    </g>
  </g>
</svg>
<figcaption>图 1　16 个反模式的类别与严重度。红色为「可直接导致密钥泄露或全站失守」的高危项；评审资源有限时按红 → 橙 → 灰的顺序清偿。</figcaption>
</figure>

## 一、随机数

### 1. 用弱随机源生成密钥、nonce、令牌

```text
错：random.randint(0, 2**256) / Math.random() / new Date().getTime() / md5(uuid())
结果：CSPRNG 输出可枚举/可预测 → 密钥可被穷举（A 类：Debian、Android、BitcoinJS）。
改：Python `secrets.token_bytes(32)`；Go `crypto/rand.Read`；JS `crypto.getRandomValues(new Uint8Array(32))`；
    Java `new SecureRandom().generateSeed(32)`；UUID v4 仅当不透明标识，不当密钥。
```

### 14. fork / 快照后 PRNG 未重种、多进程共享同一 RNG 状态

```text
错：模块级 rng = random.Random(seed)；gunicorn preload 后 fork，所有 worker 共用同一状态；
    VM 从快照恢复后进程继续用内存里的 DRBG 状态。
结果：多个进程/实例产生同一 nonce 序列 → ECDSA 私钥可恢复、GCM nonce 复用（A/B 类）。
改：直接调系统 CSPRNG（os.urandom / getrandom），不缓存、不持有用户态 PRNG；
    fork 钩子或子进程初始化时重新取熵；快照恢复/克隆后重启相关服务；
    测试：fork 后子进程首个随机值不同、快照恢复后 nonce 不重复。
```

## 二、对称加密

### 2. AES 用 ECB，或 CBC 不带 MAC

```text
错：AES.new(key, AES.MODE_ECB).encrypt(pad(data))；或 CBC 加密后直接返回密文。
结果：ECB 相同明文块 → 相同密文块（ECB 企鹅）；CBC 可篡改/填充预言机（C 类：POODLE/Lucky13）。
改：AES-256-GCM（或 ChaCha20-Poly1305）一次调用输出 nonce||密文||tag；解密失败直接拒绝，不返回部分明文。
```

### 3. AES-GCM nonce 复用或不限用量

```text
错：nonce = random(12 B) 或 int(time())；同一密钥长期随机 nonce；重启后计数器归零。
结果：nonce 重复 → 明文异或泄露 + GHASH 子密钥恢复可伪造（B 类：Forbidden Attack 2016）。
改：96-bit 随机 nonce 限每密钥 2^32 条；否则用计数器 nonce 并持久化（重启从最大值+1 继续）；
    或每 2^32 条 / 按配额换密钥（密文带 key_id，版本路由）。
```

### 4. 自创「加密 + 哈希」方案代替 AEAD

```text
错：custom = AES-CBC(k1, m) || sha256(k2 || m)；或「先压缩再加密」用于不可信输入。
结果：顺序/密钥复用/填充处理任一出错就是漏洞；压缩会泄露「共享前缀」（CRIME/BREACH 类风险）。
改：只用标准 AEAD（GCM / ChaCha20-Poly1305 / XChaCha20），附加数据进 AAD；不自己设计模式。
```

### 12. 把「加密」当「认证」

```text
错：用 AES-CTR 或 XOR 密钥流「加密」后直接接受篡改后的密文；解密回调里不做 tag 校验。
结果：没有完整性 → 密文可被逐位翻转（C 类）；攻击者不需要解密就能改业务字段（金额/权限）。
改：AEAD 且先验 tag 再解密；把业务上下文（租户、版本、消息类型）放进 AAD，防跨上下文重放。
```

## 三、哈希、口令与比较

### 7. 用快哈希/裸哈希存口令

```text
错：db.store(password = sha256(pwd).hexdigest())；或 sha256(pwd + 全局固定盐)。
结果：拖库后 GPU 每秒百亿次猜测，彩虹表命中；1 秒破常见口令（D 类：LastPass 2022 教训）。
改：Argon2id（m≥19 MiB, t=2, p=1），每用户随机盐 16 B；pepper 放 KMS/HSM；库里存算法+参数+salt+hash；
    登录成功时按新参数静默升级；注册查泄露口令黑名单。
```

### 5. 用 `==` 或提前返回比较 MAC / 令牌 / 签名

```text
错：if hmac.compare_digest?... 写成 if computed == provided: pass
结果：短路比较按字节返回时间差 → 逐字节猜出 MAC/令牌（时序侧信道）；Python 字符串比较尤其危险。
改：hmac.compare_digest(a, b)（Python）/ subtle.ConstantTimeCompare（Go）/ timingSafeEqual（Node）；
    令牌比较前先定长；认证失败统一错误文案与耗时。
```

### 6. 缺少域分离、字符串拼接导致解析歧义

```text
错：sig = HMAC(key, user_id + role + expires)；或 mac = HMAC(key, body)，不覆盖 path/method/AAD。
结果：字段边界可被挪动（"1"+"23" == "12"+"3"）；同一签名可被挪到别的接口/租户/上下文复用。
改：长度前缀或规范化 JSON/明确分隔符；每类用途拆不同子密钥（HKDF info）；签名覆盖全部语义字段与上下文。
```

## 四、公钥与签名

### 10. 手搓密码学或自写 ECDSA nonce

```text
错：自己拼 big-int 做 RSA/ECC；"改进" nonce 生成（k = hash(d || m) 自创变体）；
结果：随机数偏差/复用即私钥泄露（B 类：PS3 2010、Profanity 2022）；边信道与填充攻击面相全开。
改：只用成熟库的高级 API（`cryptography`、libsodium、OpenSSL EVP、Go crypto）；ECDSA 用 RFC 6979 或 EdDSA；
    不实现填充/模式/协议，只做调用方。
```

### 9. 新系统继续用 RSA PKCS#1 v1.5 做加密，或 e=3 不填充

```text
错：RSA/ECB/PKCS1Padding 加密新数据；e=3 直接签/加密同一消息到多方。
结果：Bleichenbacher 预言机（C 类）、Håstad 广播攻击（e=3）、确定性泄露。
改：加密用 RSA-OAEP-SHA256（≥2048，新系统 3072）或混合 KEM（X25519MLKEM768 / ML-KEM-768）；
    签名用 RSA-PSS 或 ECDSA/EdDSA；e 用 65537。
```

### 15. 签名不覆盖全部字段、盲签、无域分离

```text
错：eth_sign(任意 hash)；交易签名漏掉 calldata/nonce/chainId；支付回调签名只算金额；
    EIP-712 domain 不含 chainId/verifyingContract。
结果：跨链/跨合约重放、签名内容被替换（E 类）；钓鱼授权（Permit）让人在「格式正确」的界面上签走资产。
改：签名覆盖完整语义 + 链/合约/协议/版本域分离；EIP-155 + EIP-712（含 chainId、verifyingContract）；
    禁用盲签；钱包/后台回显并白名单校验解析后的字段。
```

## 五、协议、令牌与证书

### 11. JWT 不固定 alg、不校验声明、信任 jku/kid

```text
错：jwt.decode(token, key, verify=False) 后自己读 payload；按 header.alg 选校验方式；
    kid 直接拼路径取密钥；允许 jku/x5u；不验 exp/aud/iss。
结果：alg:none / RS256→HS256 混淆 / 密钥注入 / 过期令牌永久有效（E 类）。
改：算法白名单（只接受 ES256/EdDSA/RS256 等指定值）并本地固定；kid 查内部白名单表；
    禁 jku/x5u；逐项校验 exp/nbf/aud/iss/typ；用库 verify 而非手拼。
```

### 13. 跳过证书校验 / 信任所有证书

```text
错：requests.get(url, verify=False)；OkHttp 自签 TrustManager；gRPC WithInsecure() 连生产；
    只验链不验主机名（SAN）。
结果：中间人可以拿任意合法证书 MITM；TLS 的全部保证归零（E 类：DigiNotar 类场景）。
改：生产环境强制校验系统/私有 CA bundle；内部服务用私有 CA + 正确 SAN；主机名用库默认校验；
    测试环境的「跳过」必须被环境开关隔离且 CI 禁止出现 verify=False。
```

## 六、工程与依赖

### 8. 密钥进环境变量/日志/镜像，密钥与数据同权限

```text
错：KMS 密钥明文写 .env 或 docker-compose；日志打印 request.body 含 token；把私钥烘焙进镜像层；
    DB 账号同时能读密文与 KEK 密文/解密接口无权限隔离。
结果：日志/仓库/镜像历史泄露即失守；被拖库后直接解密（D 类：LastPass 2022）。
改：密钥只在 KMS/HSM 或 Secret Manager，运行时短期获取；日志脱敏（token/Authorization/卡号）；
    镜像扫描与历史清理；KEK/DEK 与数据权限分离（08 卷）；轮换与吊销预案。
```

### 16. 依赖停更、算法退役不跟进

```text
错：锁死 openssl 1.0 / pycryptodome 旧版本；仍启用 TLS1.0/SHA1/3DES；从不管 CVE。
结果：Heartbleed/Lucky13/ROBOT 类漏洞长期暴露；算法退役拖延（F 类）；合规失败（PCI-DSS 4.0 要求 TLS1.2+）。
改：依赖清单 + SBOM（13 卷）；CI 扫 CVE（SCA）并在 SLA 内升级；
    基线：TLS 1.2+/1.3、AES-GCM/ChaCha、SHA-256+、RSA ≥2048、ECC P-256+；定期复核 NIST/CA/B 时间表。
```

<figure>
<svg viewBox="0 0 700 172" role="img" aria-label="把 16 条嵌入研发流程">
  <g font-size="8.8">
    <text x="14" y="16" fill="#7b7671" font-weight="650">把 16 条嵌入流程：每道闸口只看该看的</text>
    <!-- 四阶段 -->
    <rect x="14" y="30" width="160" height="96" rx="6" fill="#f1edf9" stroke="#d9cff0"/>
    <text x="94" y="50" text-anchor="middle" fill="#5b3fa8" font-weight="650">设计评审</text>
    <text x="26" y="68" fill="#6e6480">· 威胁模型与密钥清单</text>
    <text x="26" y="84" fill="#6e6480">· 算法/模式选型基线</text>
    <text x="26" y="100" fill="#6e6480">· 密钥生命周期与轮换</text>
    <text x="26" y="116" fill="#6e6480">· 边界：不自己发明协议</text>

    <rect x="186" y="30" width="160" height="96" rx="6" fill="#e8f2f3" stroke="#c8e0e2"/>
    <text x="266" y="50" text-anchor="middle" fill="#16636e" font-weight="650">PR / 代码评审</text>
    <text x="198" y="68" fill="#55757a">· 16 条逐项对表</text>
    <text x="198" y="84" fill="#55757a">· 触碰 crypto API 即必审</text>
    <text x="198" y="100" fill="#55757a">· 反例库与正确写法示例</text>
    <text x="198" y="116" fill="#55757a">· 两人中至少一人懂密码学</text>

    <rect x="358" y="30" width="160" height="96" rx="6" fill="#e9f3ee" stroke="#cbe3d7"/>
    <text x="438" y="50" text-anchor="middle" fill="#1f6b4f" font-weight="650">CI / 测试</text>
    <text x="370" y="68" fill="#4d6058">· SAST/SCA（Semgrep 类规则）</text>
    <text x="370" y="84" fill="#4d6058">· 禁止 verify=False 等</text>
    <text x="370" y="100" fill="#4d6058">· 随机性隔离测试</text>
    <text x="370" y="116" fill="#4d6058">· 已知向量与负向用例</text>

    <rect x="530" y="30" width="156" height="96" rx="6" fill="#fbeee8" stroke="#f0d8cc"/>
    <text x="608" y="50" text-anchor="middle" fill="#a8431f" font-weight="650">运行时与审计</text>
    <text x="542" y="68" fill="#7d5340">· 密钥轮换/吊销演练</text>
    <text x="542" y="84" fill="#7d5340">· 依赖 CVE 与 SBOM</text>
    <text x="542" y="100" fill="#7d5340">· 证书到期与 CT 监控</text>
    <text x="542" y="116" fill="#7d5340">· 异常签名与大额告警</text>

    <path d="M174 78 L184 78 M346 78 L356 78 M518 78 L528 78" stroke="#8f8899" marker-end="url(#ar)"/>
    <text x="14" y="148" font-size="8.6" fill="#7b7671">规则示例（Semgrep/CodeQL 可写成规则）：`random.` 出现在 crypto 路径、`verify=False`、`alg` 来自用户输入、`==` 比较 hmac、`AES.MODE_ECB`、`sha256(` 紧跟 password。</text>
    <text x="14" y="164" font-size="8.6" fill="#9a948d">目标不是零告警，而是让「触碰密码学的代码」必须经过一次有清单的评审。</text>
  </g>
</svg>
<figcaption>图 2　把 16 条反模式嵌入研发流程。反模式清单的价值在于可执行：设计阶段定算法与密钥生命周期，PR 阶段逐条对表，CI 用规则静态拦截，运行时靠轮换与监控兜底。</figcaption>
</figure>

## 改法速查：每条的「正确一行」

| # | 反模式 | 改法（一行） | 对应卷 |
|--:|:--|:--|:--|
| 1 | 弱随机 | `secrets.token_bytes(32)` / `crypto.getRandomValues` | 05 |
| 2 | ECB/CBC 无 MAC | `AESGCM(key).encrypt(nonce, data, aad)` | 03 |
| 3 | GCM nonce 复用 | 计数器持久化或每密钥 ≤2³² 条即换钥 | 03 |
| 4 | 自创加密组合 | 只用标准 AEAD，不自定义模式 | 03 |
| 5 | 非恒定时间比较 | `hmac.compare_digest` / `subtle.ConstantTimeCompare` | 04 |
| 6 | 缺域分离 | 长度前缀规范化；HKDF 按用途拆子密钥 | 04/12 |
| 7 | 快哈希存口令 | `argon2id(m=19MiB, t=2, p=1)` + 每用户盐 | 04/09 |
| 8 | 密钥管理 | KMS/HSM + 日志脱敏 + 权限分离 | 08 |
| 9 | PKCS#1 v1.5 / e=3 | OAEP-SHA256 或混合 KEM；e=65537 | 01/16 |
| 10 | 手搓密码学 | 成熟库高级 API；RFC 6979 或 EdDSA | 02 |
| 11 | JWT 校验缺失 | 固定 alg 白名单 + 全声明校验 + 禁 jku | 12 |
| 12 | 加密当认证 | AEAD 先验 tag 再解密；AAD 绑上下文 | 03 |
| 13 | 跳过证书校验 | 强制 CA+主机名校验；测试开关隔离 | 06/07 |
| 14 | RNG 克隆/未重种 | 只用内核 CSPRNG；恢复后重种 | 05 |
| 15 | 签名缺域分离/盲签 | EIP-712 含 chainId/verifyingContract；禁盲签 | 10/12 |
| 16 | 依赖停更/算法退役 | SBOM+SCA；TLS1.2+/AES-GCM/SHA-256+ | 13/16/17 |

## 工程清单

:::cards
评审触发条件 | diff 触碰 crypto API 或密钥/证书/令牌路径 → 强制走 16 条对表，不允许 LGTM 式跳过。
CI 规则先行 | 至少覆盖：`verify=False`、`MODE_ECB`、`==` 比较 hmac、用户可控 alg、`random.` 用于密钥、硬编码密钥。
负向用例 | 每个加密/验签模块都要有篡改密文、错误 nonce、过期令牌、错域名证书的失败用例。
默认值检查 | 库的默认值不等于安全（JWT 算法、TLS 版本、密码哈希格式、随机数源）；显式指定全部参数。
依赖基线与退役表 | 每季度复核 NIST/CA/B 时间表与 CVE；SBOM + SCA 纳入 CI 阻断条件。
安全测试对齐 | 渗透测试清单直接映射 16 条（注入类、加密失败类、认证会话类、配置类）。
:::

## 结论

1. 16 个反模式全部是「看起来能跑」的代码：弱随机、ECB、nonce 复用、非恒定时间比较、快哈希口令、JWT 不验 alg、跳过证书校验——测试不会报错，攻击者会。
2. 优先修复六条：1 弱随机、3 nonce 复用、5 比较泄漏、7 快哈希口令、11 JWT 校验、13 证书校验；其余十条按团队风险补。
3. 落地靠流程：PR 触发条件 + CI 规则 + 负向用例 + 依赖基线；本卷即评审清单，可与第 14 卷事故档案互相引用。

**边界**：代码片段为各语言生态的典型写法（Python/JS/Java/Go 为主），不同库 API 名称不同但原则一致；具体参数（如 Argon2id 内存/轮数、nonce 上限）以 OWASP/NIST/RFC 为准；规则示例需按你们所用 SAST 工具的语法调整。

---

<div class="lede">
<div class="lh">下一卷 · 16 后量子算法：ML-KEM、ML-DSA、SLH-DSA</div>
<p>前面所有卷的原语都建立在 RSA/ECC 的困难性上。下一卷讲清：Shor 为什么只威胁公钥算法、格与哈希签名怎么造出抗量子的 KEM 与签名、FIPS 203/204/205 的尺寸代价，以及本机实测的真实速度。</p>
</div>
