# 随机数与密钥生成

> 所有密码算法的安全性最终都上界于熵：密钥、nonce、盐、IV、会话令牌、助记词，全部来自同一个 CSPRNG。算法选对、填充选对、密钥长度选对，随机数坏一次仍然全盘归零——这不是理论假设，Debian 2006–2008 的 OpenSSL 只产生了 32768 种可能的密钥，Android 2013 的 SecureRandom 故障直接让人丢了比特币。

<div class="lede">
<div class="lh">本卷速览</div>
<p>先分清三个层次：物理熵源（硬件 RDRAND、中断时序）、内核 CSPRNG（Linux `getrandom()` / `/dev/urandom`、macOS `arc4random`）、应用层接口（`secrets`、`crypto.getRandomValues`、`SecureRandom`）。应用代码只该碰第三层，绝不自己用时间戳、PID、`rand()` 或 UUID 拼密钥。</p>
<p>随机数失效有两条路径：<strong>熵源被削</strong>（Debian 删掉了唯一的熵源 seeding，只剩 PID）与<strong>状态被复制</strong>（VM 快照回滚、容器 fork 继承同一 RNG 状态、嵌入式首次上电）。两类故障都能让同一密钥/nonce 出现两次，而 ECDSA 的 nonce 重复一次就等于交出私钥。</p>
</div>

:::stats
密钥生成（ECC） | 0.04–0.28 ms | P-256 0.041 ms / P-384 0.280 ms（本机）
密钥生成（RSA-2048） | 64.3 ms | 约 15.6 次/秒，受素数搜索支配
ML-KEM-768 密钥生成 | 13,850 ops/s | 约 0.072 ms，比 P-256 还快
Debian 弱密钥空间 | 32,768 | 每类密钥仅 2¹⁵ 种可能（2006–2008）
:::

## 三种随机，一条原则

| 层次 | 例子 | 安全性 | 用在哪 |
|:--|:--|:--|:--|
| 物理熵源 | CPU RDRAND/RDSEED、TPM、硬件 RNG、中断时序 | 真随机但速率低 | 给内核 CSPRNG 播种 |
| 内核 CSPRNG | Linux `getrandom()`、`/dev/urandom`、macOS `arc4random`、Windows `BCryptGenRandom` | 密码学安全，可大量输出 | 一切应用随机性的根 |
| 应用层接口 | Python `secrets`、Go `crypto/rand`、WebCrypto `crypto.getRandomValues`、Java `SecureRandom` | 包装内核 CSPRNG | 业务代码只调这一层 |

一条原则：**能调系统 CSPRNG 就不要自己造 DRBG**。自己做「哈希(时间戳+PID+计数器)」在单机上可能看起来随机，换到多副本、低熵容器、快照恢复的环境就会产生碰撞。

| 错误写法 | 为什么不行 | 正确写法 |
|:--|:--|:--|
| `rand()` / `Math.random()` / `java.util.Random` | 线性同余/PRNG，给定输出可推状态 | `secrets` / `crypto.getRandomValues` / `SecureRandom` |
| `time()`、`time_ns()`、PID 当 nonce/密钥 | 可枚举，熵只有几十 bit | CSPRNG，密钥至少 128 bit 熵 |
| `UUID v4` 当密钥 | 只有 122 bit 随机且格式固定；可当「令牌」但不要当高价值长期密钥 | 256 bit 随机密钥 |
| `hash(timestamp)` 当 salt/nonce | 可预测，碰撞可枚举 | 每用户 16 B 随机盐、每条消息 12 B 随机 nonce |
| 从 `Math.random()` 派生助记词 | 助记词 128 bit 熵被压成 52 bit | 128/256 bit 来自 CSPRNG（`secrets.token_bytes(16/32)`） |

```python
# 口令哈希的盐：16 字节随机，与哈希一起存
salt = secrets.token_bytes(16)
# 会话令牌 / API Key：256 bit，高熵，直接按常量时间查表
token = secrets.token_urlsafe(32)
# 无需自己写 DRBG
```

## 熵从哪来，什么时候会耗尽

TCP/IP 协议栈与操作系统工具都依赖内核 CSPRNG 完成初始化；一个刚启动的设备，熵池为空时 `getrandom()` 会阻塞（Linux），或者等到网络栈/中断积累足够熵。三种常见的「熵事故」形态：

1. **启动首包**：无 RTC、无硬件 RNG 的嵌入式设备，开机后立即生成 SSH 主机密钥或 TLS 证书，此时熵不足。应对：首次启动等待熵就绪（`getrandom()` 不带 `GRND_NONBLOCK`），或由产线注入硬件随机种子。
2. **快照与回滚**：云主机/VM 从同一镜像快照恢复、容器 checkpoint 恢复，内存中的 DRBG 状态被复制，多条实例会生成相同的随机序列。应对：恢复后重新注入种子，或改用宿主机内核熵（`getrandom` 在内核态，不在进程内存里）；VM 场景用 hypervisor 的 RNG 设备。
3. **fork 之后**：应用启动时用一次种子初始化用户态 DRBG，之后 `fork()`，父子进程共享同一状态。应对：使用系统 CSPRNG 接口（不维护用户态状态），或 `fork` 后显式重种。

:::warn 一个常见但隐蔽的错误：多进程共享同一个随机状态
多个 worker 从父进程继承 `random.Random(seed)` 或一个自定义 DRBG，就会对同一个 nonce 空间并发取数。正确做法：直接调 `secrets` / `os.urandom`（内核按调用分配，无共享状态），不要缓存或克隆 PRNG 对象。
:::

## 密钥生成：都从同一个 CSPRNG 出发

不同算法的密钥生成代价差异巨大，但共同点是：**私钥的均匀性由 CSPRNG 保证，生成失败或参数不足必须报错，不能自动降级**。

<figure>
<svg viewBox="0 0 700 330" role="img" aria-label="密钥生成耗时实测（对数刻度）">
  <g font-size="10">
    <text x="14" y="18" font-size="9.5" fill="#9a948d">ops/s　密钥生成（对数刻度）　本机单线程　2026-12-18</text>
    <g stroke="#efece7" stroke-dasharray="2 3">
      <line x1="176" y1="28" x2="176" y2="268"/>
      <line x1="280" y1="28" x2="280" y2="268"/>
      <line x1="384" y1="28" x2="384" y2="268"/>
      <line x1="488" y1="28" x2="488" y2="268"/>
      <line x1="592" y1="28" x2="592" y2="268"/>
    </g>
    <g fill="#9a948d" font-size="8.4" text-anchor="middle">
      <text x="176" y="282">1</text><text x="280" y="282">10</text><text x="384" y="282">100</text>
      <text x="488" y="282">1K</text><text x="592" y="282">10K</text>
    </g>
    <line x1="176" y1="268" x2="676" y2="268" stroke="#e4e0da"/>

    <!-- x = 176 + (log10(v)/5)*500 -->
    <text x="166" y="42" text-anchor="end" fill="#454240">RSA-4096</text>
    <rect x="176" y="32" width="17.6" height="13" rx="2" fill="#c9c3bb"/><text x="200" y="42" font-size="8.2" fill="#7b7671">1.5（666 ms）</text>
    <text x="166" y="66" text-anchor="end" fill="#454240">RSA-3072</text>
    <rect x="176" y="56" width="32.7" height="13" rx="2" fill="#c9c3bb"/><text x="215" y="66" font-size="8.2" fill="#7b7671">4.5（224 ms）</text>
    <text x="166" y="90" text-anchor="end" fill="#454240">RSA-2048</text>
    <rect x="176" y="80" width="59.6" height="13" rx="2" fill="#a390d8"/><text x="242" y="90" font-size="8.2" fill="#7b7671">15.6（64.3 ms）</text>
    <text x="166" y="114" text-anchor="end" fill="#454240">ML-DSA-44</text>
    <rect x="176" y="104" width="188.9" height="13" rx="2" fill="#5b3fa8"/><text x="371" y="114" font-size="8.2" fill="#5b3fa8">5,967</text>
    <text x="166" y="138" text-anchor="end" fill="#454240">ML-KEM-1024</text>
    <rect x="176" y="128" width="199.2" height="13" rx="2" fill="#3f8f99"/><text x="381" y="138" font-size="8.2" fill="#16636e">9,615</text>
    <text x="166" y="162" text-anchor="end" fill="#454240">ML-KEM-768</text>
    <rect x="176" y="152" width="207.1" height="13" rx="2" fill="#16636e"/><text x="389" y="162" font-size="8.2" fill="#16636e">13,850</text>
    <text x="166" y="186" text-anchor="end" fill="#454240">Ed25519</text>
    <rect x="176" y="176" width="209.9" height="13" rx="2" fill="#1f6b4f"/><text x="392" y="186" font-size="8.2" fill="#1f6b4f">15,835</text>
    <text x="166" y="210" text-anchor="end" fill="#454240">X25519</text>
    <rect x="176" y="200" width="211.5" height="13" rx="2" fill="#1f6b4f"/><text x="394" y="210" font-size="8.2" fill="#1f6b4f">17,011</text>
    <text x="166" y="234" text-anchor="end" fill="#454240">P-256</text>
    <rect x="176" y="224" width="219.2" height="13" rx="2" fill="#16636e"/><text x="401" y="234" font-size="8.2" fill="#16636e">24,233（0.041 ms）</text>
    <text x="166" y="258" text-anchor="end" fill="#454240">P-384</text>
    <rect x="176" y="248" width="177.7" height="13" rx="2" fill="#16636e"/><text x="360" y="258" font-size="8.2" fill="#16636e">3,571（0.280 ms）</text>

    <text x="14" y="306" font-size="9" fill="#7b7671">RSA 的密钥生成靠随机搜索大素数，RSA-4096 一次 666 ms；ECC 与 ML-KEM 在百微秒到亚毫秒级。密钥生成慢不是问题，问题是熵不足时生成仍会「成功」。</text>
    <text x="14" y="322" font-size="9" fill="#9a948d">来源：附录 A 台账 keygen-* / pqc-ml-kem-*-keygen / pqc-ml-dsa-44-keygen，EVP_PKEY_generate 循环，2026-12-18。</text>
  </g>
</svg>
<figcaption>图 1　密钥生成代价（对数刻度）。RSA-2048 比 P-256 慢约 1,550 倍（64.3 ms vs 0.041 ms）；RSA 的耗时几乎全花在找素数上，与熵源无关，但这不意味着熵不重要——弱密钥往往正是「生成成功但随机源可预测」。</figcaption>
</figure>

生成侧的工程要求：

- **私钥不落日志、不进环境变量**：生成的私钥只进 KMS/HSM 或加密存储（第 08 卷）。
- **算法参数固定**：P-256 用命名曲线而非自定义参数；RSA 用 e=65537、位数 ≥2048（新系统 ≥3072）；对称密钥 128/256 bit；助记词 128/256 bit 熵。
- **失败要报错**：密钥生成、随机数读取失败时不能 fallback 到弱源。
- **可测试**：把「同一进程连续生成 10 万个密钥去重」「fork 后子进程首个 nonce 不同」「快照恢复后 nonce 不重复」写进集成测试。

## nonce 纪律：一次性，不重复，不可预测

随机数最致命的使用点是签名与 AEAD 的 nonce。签名 nonce 泄露直接推导私钥（第 02 卷已给出代数推导），AEAD nonce 复用直接破坏机密性与认证（第 03 卷）。

| 场景 | nonce 来源 | 复用后果 | 纪律 |
|:--|:--|:--|:--|
| ECDSA 签名 | CSPRNG 随机 k，或 RFC 6979 确定性派生 | 两式相减解出 k 与私钥 d | 首选 RFC 6979 / 并随机化；禁止自写 k |
| EdDSA 签名 | 确定性 nonce = H(前缀 ‖ M) | 同一条消息重签得到同一签名（可预期但不泄私钥） | 不要手工拼 EdDSA，用库 |
| AES-GCM | 计数器或随机 96-bit | 明文异或泄露 + GHASH 认证子密钥恢复 → 可伪造 | 计数器持久化不重置；随机上限 2³² 条 |
| TLS 1.3 记录层 | 由握手密钥派生 + 序列号 | 连接内唯一；跨连接由密钥更新隔离 | 绝不手工指定 nonce，交给 TLS 栈 |
| 会话令牌 / 重置链接 | CSPRNG 128–256 bit | 可预测则账户接管 | 一次性、短有效期、绑定用途 |
| 助记词 / 种子 | CSPRNG 128–256 bit | 熵不足则钱包可被枚举 | 用硬件钱包或系统 CSPRNG；不要用 `Math.random` |

## 三次系统性 RNG 事故

**Debian OpenSSL（2006–2008，CVE-2008-0166）**：一名 Debian 维护者为了消除 Valgrind 的内存未初始化警告，删掉了 `md_rand.c` 里把未初始化内存混入熵池的代码——那行代码同时是当时唯一的额外熵来源。结果 OpenSSL 的 PRNG 只从 PID 取熵：每个进程只有 15 bit 可能值，**每类密钥仅 32,768 种可能**。受影响范围覆盖所有使用系统的 OpenSSL 的产物：

<figure>
<svg viewBox="0 0 700 246" role="img" aria-label="Debian weak key 事故影响范围">
  <g font-size="10">
    <text x="14" y="18" font-size="9.5" fill="#9a948d">Debian OpenSSL 2006-09 ～ 2008-05（已修复）　熵源被削到一个 15 bit 的 PID</text>
    <rect x="24" y="34" width="182" height="56" rx="6" fill="#fbeee8" stroke="#f0d8cc"/>
    <text x="115" y="55" text-anchor="middle" fill="#a8431f" font-size="10.2" font-weight="650">熵池输入</text>
    <text x="115" y="70" text-anchor="middle" fill="#7d5340" font-size="8.8">原：未初始化内存混合</text>
    <text x="115" y="83" text-anchor="middle" fill="#7d5340" font-size="8.8">被删后：只剩 PID</text>

    <path d="M206 62 L242 62" stroke="#8f8899" marker-end="url(#ar)"/>
    <rect x="244" y="34" width="150" height="56" rx="6" fill="#faf8f5" stroke="#e4e0da"/>
    <text x="319" y="54" text-anchor="middle" fill="#454240" font-size="9.6">PRNG 状态空间</text>
    <text x="319" y="70" text-anchor="middle" fill="#a8431f" font-size="11" font-weight="650">32,768 种</text>
    <text x="319" y="83" text-anchor="middle" fill="#7b7671" font-size="8.6">2¹⁵（PID 取值数）</text>

    <path d="M394 62 L430 62" stroke="#8f8899" marker-end="url(#ar)"/>
    <text x="452" y="46" font-size="9.4" fill="#454240">每个进程的产物都落回同一集合：</text>
    <text x="452" y="62" font-size="9.2" fill="#7b7671">SSH 主机密钥 / 用户密钥、TLS 与 VPN 证书与私钥、</text>
    <text x="452" y="77" font-size="9.2" fill="#7b7671">会话密钥、软件包签名、OpenVPN 静态密钥</text>

    <line x1="24" y1="108" x2="676" y2="108" stroke="#efece7"/>
    <text x="24" y="128" font-size="9.5" font-weight="650" fill="#1c1b1a">攻击者的代价</text>
    <rect x="24" y="140" width="312" height="52" rx="5" fill="#f1edf9" stroke="#d9d0ee"/>
    <text x="38" y="160" font-size="9" fill="#5b3fa8">公开指纹库索引全部 32,768 种可能的公钥</text>
    <text x="38" y="176" font-size="9" fill="#7b7671">扫描一个 SSH 指纹 → 秒级判定是否弱密钥</text>
    <rect x="348" y="140" width="328" height="52" rx="5" fill="#e9f3ee" stroke="#cbe3d7"/>
    <text x="362" y="160" font-size="9" fill="#1f6b4f">同一集合的密钥也用于「广播攻击」场景</text>
    <text x="362" y="176" font-size="9" fill="#7b7671">同一弱密钥在多个主机/证书中复用 → 直接可推</text>

    <text x="24" y="216" font-size="9" fill="#7b7671">教训：加密安全的随机数不是「看起来乱」就行，而是对输入熵有最低要求；删一行「清警告」的代码就能让全世界 2 年内的密钥缩到 15 bit。</text>
    <text x="24" y="234" font-size="9" fill="#9a948d">事件：CVE-2008-0166；修复：Debian 2008-05-13，要求吊销并重生成所有相关密钥。</text>
  </g>
</svg>
<figcaption>图 2　Debian OpenSSL 弱密钥事件。病灶不在算法，而在熵输入：去掉未初始化内存的混合后，PRNG 输出空间退化成 PID 的 2¹⁵ 种可能，所有依赖它的证书、SSH 密钥、VPN 密钥一起失效。</figcaption>
</figure>

**Android SecureRandom（2013-08）**：Android 上的 Java `SecureRandom` 实现存在缺陷，部分比特币钱包生成的 ECDSA 签名出现相同 nonce k。比特币社区在 2013 年 8 月发布警告，私钥可被直接恢复；同类问题在 2015–2016 年的 BitcoinJS 钱包（弱随机生成）中再次出现，2023 年的 Randstorm 研究估计影响数十万地址。这也是为什么**钱包软件必须用经过审计的熵源与确定性签名（RFC 6979）**。

**Dual_EC_DRBG（2006–2015）**：NIST SP 800-90A 收录的基于椭圆曲线的 DRBG，常量参数来源不明，被怀疑含 NSA 后门（若知道某个椭圆曲线离散对数的陷门，就能从输出预测量）。2013 年曝光后，NIST 在 2015 年将其移出标准，各大库移除实现。

:::note 与 TLS 的关系
TLS 1.3 的 nonce 不是随机数，而是由握手密钥 + 记录序列号确定的（第 07 卷），所以 TLS 记录层对 CSPRNG 的依赖集中在「握手密钥生成」与「ClientHello random」这两处；但这不意味着 RNG 风险降级——握手的一次性密钥（ECDHE 私钥）仍然由 CSPRNG 生成。
:::

## 工程清单

:::cards
只用系统 CSPRNG | 应用层调用 `secrets` / `os.urandom` / `crypto.getRandomValues` / `SecureRandom`；禁止 `rand()`、`Math.random()`、时间戳、PID、UUID v4 当密钥。
启动等熵就绪 | 嵌入式与新设备首次启动用阻塞式 `getrandom()`，或产线注入硬件随机种子；不要开机立刻签发证书。
快照后重新播种 | VM 恢复/容器 checkpoint 后重新取熵；`fork()` 后不要复用父进程的用户态 RNG。
签名 nonce | 用 RFC 6979 确定性 ECDSA 或 EdDSA；若必须随机化，严格用库、禁止自写 k 生成。
GCM 计数器持久化 | nonce 计数器落盘并从断电后不重叠的位置恢复；或改用 XChaCha20 / 每密钥限 2³² 条。
密钥参数校验 | P-256/P-384 命名曲线；RSA e=65537、≥2048（新系统 ≥3072）；对称密钥 128/256 bit；拒绝弱参数。
测试随机性隔离 | 单元测试：重复生成去重、fork 后首 nonce 不同、快照恢复后 nonce 不重复。
:::

## 结论

1. 随机数是全系列唯一「单点覆盖所有原语」的依赖：密钥、nonce、盐、令牌全源自 CSPRNG；它失效时 AEAD、签名、KDF 的正确性全部失效。
2. 事故形态只有两类：熵被削（Debian 32,768 种密钥）与状态被复制（VM 快照/fork）。对应防线是「启动等熵、恢复重种、只用内核 CSPRNG」。
3. ECDSA nonce 复用一次即交出私钥；AEAD nonce 复用一次即失去真实性与机密性。工程上用确定性 nonce（RFC 6979/EdDSA）+ 持久化计数器消除重复可能。

**边界**：密钥生成 ops/s 为本机 OpenSSL 3.5.2 单线程、C EVP 循环微基准（2026-12-18）；RSA-4096 的 666 ms 受本机单核性能影响，跨机器会浮动；事件年份与标准状态截至 2026-12。Debian 事故的 32,768 为「每类密钥的可能值数」，不是所有密钥共用同一批值。

---

<div class="lede">
<div class="lh">下一卷 · 06 PKI、X.509 证书与 mTLS</div>
<p>随机数解决「密钥从哪来」，PKI 解决「这把公钥属于谁」。下一卷拆开一张 X.509 证书的每个字段、走一遍 RFC 5280 的路径验证，看看为什么证书有效期正在从 398 天缩短到 47 天，以及吊销机制为什么长期失灵。</p>
</div>
