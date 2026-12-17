# 密码学事故档案

> 不是按年份流水账，而是按「被破坏了哪个不变量」分类。三十年里能上教材的事故反复击中的是同一批不变量：熵足够、nonce 唯一、填充与错误信息不泄露、密钥生命周期受控、信任根不被滥用、哈希/算法强度不落后。每一类对应一组可以写进代码评审与架构评审的控制。

<div class="lede">
<div class="lh">本卷速览</div>
<p>六类事故，六条不变量：A 随机性（熵不足/被削）· B nonce 与 IV（唯一性）· C 填充与错误预言机（错误信息不泄露秘密）· D 密钥与实现（生命周期、内存隔离）· E 协议与信任链（身份绑定与版本降级）· F 哈希与算法退役（强度边界）。</p>
<p>共同点只有五条：<strong>熵是单点失效</strong>；<strong>nonce 是一次性承诺</strong>；<strong>错误信息与填充是预言机</strong>；<strong>密钥生命周期比算法更难</strong>；<strong>迁移总是晚于攻击</strong>。每条事故的「处置」列都指向本系列的具体卷，可跳转阅读。</p>
</div>

:::stats
收录事故 | 20+ 起 | 覆盖 1998–2024，按不变量分六类
最常见一类 | 随机性 / nonce | 6 起，后果从密钥可枚举到私钥直接泄露
单次最大规模（受影响面） | 0.2% TLS 证书 | 2012 共享素数扫描（约 0.2%–0.5%）
最长潜伏期 | 2 年 | Debian 弱密钥 2006–2008；xz-utils 后门约 2 年
:::

## 分类总览：每类击中哪条不变量

<figure>
<svg viewBox="0 0 700 324" role="img" aria-label="事故按被破坏的不变量分类">
  <g font-size="8.7">
    <!-- 表头 -->
    <text x="14" y="16" font-size="9" font-weight="650" fill="#7b7671">类别 / 被破坏的不变量</text>
    <text x="196" y="16" font-size="9" font-weight="650" fill="#7b7671">代表事故（年份）</text>
    <text x="470" y="16" font-size="9" font-weight="650" fill="#7b7671">必须的控制</text>
    <line x1="14" y1="24" x2="686" y2="24" stroke="#e4e0da"/>

    <!-- A -->
    <rect x="14" y="32" width="176" height="40" rx="4" fill="#fbeee8" stroke="#f0d8cc"/>
    <text x="24" y="48" font-weight="650" fill="#a8431f">A 随机性</text>
    <text x="24" y="62" fill="#7d5340">熵足够、不可预测</text>
    <text x="198" y="48" fill="#454240">Debian OpenSSL 2006–2008 · Android SecureRandom 2013</text>
    <text x="198" y="62" fill="#454240">BitcoinJS 弱随机 2011–2015 · Profanity 2022</text>
    <text x="470" y="48" fill="#454240">系统 CSPRNG · 启动等熵 · 快照重种 · RFC 6979</text>
    <text x="470" y="62" fill="#7b7671">→ 第 05 卷</text>

    <!-- B -->
    <rect x="14" y="78" width="176" height="40" rx="4" fill="#f1edf9" stroke="#d9cff0"/>
    <text x="24" y="94" font-weight="650" fill="#5b3fa8">B nonce / IV 复用</text>
    <text x="24" y="108" fill="#6e6480">每 (密钥, nonce) 只用一次</text>
    <text x="198" y="94" fill="#454240">PS3 ECDSA 2010 · Android 2013 · TLS 1.0 CBC IV 可预测 2011</text>
    <text x="198" y="108" fill="#454240">AES-GCM nonce 复用 (Forbidden Attack 2016) · Profanity 2022</text>
    <text x="470" y="94" fill="#454240">持久化计数器 · 禁止手写 nonce · 每密钥加密量上限</text>
    <text x="470" y="108" fill="#7b7671">→ 第 02 / 03 / 05 / 10 卷</text>

    <!-- C -->
    <rect x="14" y="124" width="176" height="40" rx="4" fill="#e8f2f3" stroke="#c8e0e2"/>
    <text x="24" y="140" font-weight="650" fill="#16636e">C 填充与错误预言机</text>
    <text x="24" y="154" fill="#55757a">解密失败不泄露原因</text>
    <text x="198" y="140" fill="#454240">Bleichenbacher 1998 (PKCS#1 v1.5) · Lucky13 2013 · POODLE 2014</text>
    <text x="198" y="154" fill="#454240">ROBOT 2017（RSA PKCS#1 v1.5 预言机） · CBC padding oracle</text>
    <text x="470" y="140" fill="#454240">AEAD / OAEP · 统一错误与耗时 · 禁用 CBC 与 RSA 密钥交换</text>
    <text x="470" y="154" fill="#7b7671">→ 第 01 / 03 / 07 卷</text>

    <!-- D -->
    <rect x="14" y="170" width="176" height="40" rx="4" fill="#e9f3ee" stroke="#cbe3d7"/>
    <text x="24" y="186" font-weight="650" fill="#1f6b4f">D 密钥与实现泄漏</text>
    <text x="24" y="200" fill="#4d6058">密钥不落地、不泄露内存、生命周期受控</text>
    <text x="198" y="186" fill="#454240">Heartbleed 2014 · Dual_EC_DRBG 2006–2015 · Juniper ScreenOS 2015</text>
    <text x="198" y="200" fill="#454240">共享素数 2012 · ROCA (Infineon) 2017 · LastPass 2022（KDF 弱）</text>
    <text x="470" y="186" fill="#454240">HSM/KMS · 独立素数生成 · 定期审计依赖与 RNG 实现</text>
    <text x="470" y="200" fill="#7b7671">→ 第 05 / 08 卷</text>

    <!-- E -->
    <rect x="14" y="216" width="176" height="40" rx="4" fill="#f1edf9" stroke="#d9cff0"/>
    <text x="24" y="232" font-weight="650" fill="#5b3fa8">E 协议与信任链</text>
    <text x="24" y="246" fill="#6e6480">身份与版本的绑定不可绕过</text>
    <text x="198" y="232" fill="#454240">DigiNotar 2011 · Symantec 2017 · Entrust 2024 · 降级攻击</text>
    <text x="198" y="246" fill="#454240">JWT alg:none / HS-RS 混淆 · 0-RTT 重放 · 证书只签名不验主机名</text>
    <text x="470" y="232" fill="#454240">CT 日志 · 短寿命证书 · 固定 alg 白名单 · 严格路径验证</text>
    <text x="470" y="246" fill="#7b7671">→ 第 06 / 07 / 12 卷</text>

    <!-- F -->
    <rect x="14" y="262" width="176" height="40" rx="4" fill="#faf8f5" stroke="#e4e0da"/>
    <text x="24" y="278" font-weight="650" fill="#454240">F 哈希与算法退役</text>
    <text x="24" y="292" fill="#7b7671">碰撞强度 ≥128 位，及时迁移</text>
    <text x="198" y="278" fill="#454240">MD5 碰撞（2004；Flame 2012）· SHA-1 SHAttered 2017</text>
    <text x="198" y="292" fill="#454240">S/MIME 伪造 2020 · SHA-1 退役过渡期拖到 2030 年代</text>
    <text x="470" y="278" fill="#454240">SHA-256 起步 · 禁用 SHA-1/MD5 新用途 · 签名用 SHA-2/3</text>
    <text x="470" y="292" fill="#7b7671">→ 第 04 / 15 卷</text>

    <text x="14" y="318" font-size="8.3" fill="#9a948d">注：部分事故横跨两类（如 Profanity 同时属于 A 与 B），表中按主因归类；金额与规模以公开报告为准。</text>
  </g>
</svg>
<figcaption>图 1　事故按被破坏的不变量分类。左边是不变量，中间是代表事故，右边是「如果重做一遍只能加一条控制」——这些控制已分别落在后续各卷，可作为团队自查表。</figcaption>
</figure>

## 时间线：攻击总是早于迁移

<figure>
<svg viewBox="0 0 700 300" role="img" aria-label="密码学事故时间线 1998–2024">
  <g font-size="8.2">
    <!-- 轴：1998..2024, x 40..680，每年 24.6px -->
    <line x1="40" y1="150" x2="680" y2="150" stroke="#d5cfc7"/>
    <g fill="#b3aca4" font-size="7.8" text-anchor="middle">
      <text x="40" y="164">1998</text><text x="138.4" y="164">2002</text><text x="236.8" y="164">2006</text>
      <text x="335.2" y="164">2010</text><text x="433.6" y="164">2014</text><text x="532" y="164">2018</text>
      <text x="630.4" y="164">2022</text><text x="678" y="164">2024</text>
    </g>

    <!-- 上方事件（A/B/D） -->
    <g stroke="#c9c3bb">
      <line x1="40" y1="138" x2="40" y2="150"/>
      <line x1="196.6" y1="138" x2="196.6" y2="150"/>
      <line x1="270.9" y1="138" x2="270.9" y2="150"/>
      <line x1="334.9" y1="138" x2="334.9" y2="150"/>
      <line x1="369.4" y1="138" x2="369.4" y2="150"/>
      <line x1="433.6" y1="138" x2="433.6" y2="150"/>
      <line x1="507.9" y1="138" x2="507.9" y2="150"/>
      <line x1="614.7" y1="138" x2="614.7" y2="150"/>
    </g>
    <g fill="#a8431f">
      <text x="40" y="100" text-anchor="middle">Bleichenbacher</text><text x="40" y="111" text-anchor="middle" fill="#7b7671">PKCS#1 v1.5 预言机</text>
      <text x="196.6" y="64" text-anchor="middle">Debian OpenSSL</text><text x="196.6" y="75" text-anchor="middle" fill="#7b7671">32,768 种密钥</text>
      <text x="270.9" y="100" text-anchor="middle">PS3 ECDSA</text><text x="270.9" y="111" text-anchor="middle" fill="#7b7671">nonce 复用</text>
      <text x="334.9" y="64" text-anchor="middle">共享素数 0.2%</text><text x="334.9" y="75" text-anchor="middle" fill="#7b7671">GCD 扫描 TLS 证书</text>
      <text x="369.4" y="100" text-anchor="middle">Heartbleed</text><text x="369.4" y="111" text-anchor="middle" fill="#7b7671">内存读</text>
      <text x="433.6" y="64" text-anchor="middle">Juniper 后门</text><text x="433.6" y="75" text-anchor="middle" fill="#7b7671">ScreenOS RNG</text>
      <text x="507.9" y="100" text-anchor="middle">SHAttered</text><text x="507.9" y="111" text-anchor="middle" fill="#7b7671">SHA-1 碰撞</text>
      <text x="614.7" y="70" text-anchor="middle">Profanity</text><text x="614.7" y="81" text-anchor="middle" fill="#7b7671">靓号钱包</text>
    </g>

    <!-- 下方事件（C/E/F） -->
    <g stroke="#c9c3bb">
      <line x1="236.6" y1="150" x2="236.6" y2="162"/>
      <line x1="334.6" y1="150" x2="334.6" y2="162"/>
      <line x1="359.7" y1="150" x2="359.7" y2="162"/>
      <line x1="396.8" y1="150" x2="396.8" y2="162"/>
      <line x1="507.8" y1="150" x2="507.8" y2="162"/>
      <line x1="591.8" y1="150" x2="591.8" y2="162"/>
      <line x1="654" y1="150" x2="654" y2="162"/>
    </g>
    <g fill="#16636e">
      <text x="236.6" y="184" text-anchor="middle">无密钥 TLS 1.0 CBC</text><text x="236.6" y="195" text-anchor="middle" fill="#7b7671">可预测 IV（BEAST 2011）</text>
      <text x="334.6" y="184" text-anchor="middle" fill="#454240">DigiNotar 2011</text><text x="334.6" y="195" text-anchor="middle" fill="#7b7671">CA 被入侵</text>
      <text x="359.7" y="222" text-anchor="middle">POODLE</text><text x="359.7" y="233" text-anchor="middle" fill="#7b7671">CBC 降级</text>
      <text x="396.8" y="184" text-anchor="middle" fill="#454240">Logjam</text><text x="396.8" y="195" text-anchor="middle" fill="#7b7671">弱 DH 降级</text>
      <text x="507.8" y="222" text-anchor="middle">ROBOT 2017</text><text x="507.8" y="233" text-anchor="middle" fill="#7b7671">RSA 预言机回归</text>
      <text x="591.8" y="184" text-anchor="middle" fill="#454240">LastPass 2022</text><text x="591.8" y="195" text-anchor="middle" fill="#7b7671">弱 KDF 拖库</text>
      <text x="658" y="222" text-anchor="middle" fill="#454240">xz-utils 2024</text><text x="658" y="233" text-anchor="middle" fill="#7b7671">合法签名后门</text>
    </g>

    <!-- 底部说明 -->
    <text x="40" y="264" font-size="8.6" fill="#7b7671">规律：每一项标准/算法从「被发现弱点」到「大规模停用」常常拖 5–10 年（SSLv3 → POODLE 2014；SHA-1 2005 年碰撞加速论文 → 2017 年 SHAttered → 2020 年代仍在部分签名中）。</text>
    <text x="40" y="280" font-size="8.6" fill="#7b7671">所以安全基线应当「跟标准走」而不是「跟事故走」：等出了大事故再迁移，往往已经在攻击者之后。</text>
    <text x="40" y="294" font-size="8.2" fill="#9a948d">规模与时间以公开报告为准；图仅选取代表性事件。</text>
  </g>
</svg>
<figcaption>图 2　1998–2024 代表性事故时间线。上方红色偏「原语/实现」失效（RNG、nonce、内存、后门），下方青色偏「协议/信任链/流程」失效（降级、CA、KDF、供应链）。两类事故的处置方式完全不同：前者靠代码与库，后者靠协议与流程。</figcaption>
</figure>

## 逐案四行

### A 类｜随机性和熵

| 时间 | 事故 | 被破坏的不变量 | 根因 | 处置 → 卷 |
|:--|:--|:--|:--|:--|
| 2006–2008 | Debian OpenSSL 弱密钥（CVE-2008-0166） | 熵足够 | 为消 Valgrind 警告删掉唯一额外熵源（未初始化内存混合），只剩 PID → 每类密钥 32,768 种可能 | 启动等熵、只用内核 CSPRNG、测试随机隔离 → 05 |
| 2011–2015 | BitcoinJS 钱包弱随机（Randstorm 2023 披露） | 熵足够 | 浏览器 PRNG 种子不足（`Math.random` 类），生成的钱包可被枚举 | 硬件 CSPRNG、确定性 nonce、第三方审计 → 05/10 |
| 2013-08 | Android SecureRandom 故障 | 熵足够 / nonce 唯一 | Java `SecureRandom` 实现缺陷导致 ECDSA 重复 k，私钥可恢复 | 系统 CSPRNG、RFC 6979 → 05/10 |
| 2022-09 | Profanity 靓号地址生成器 | 非ce 唯一 / 随机性 | 生成器用 32 位种子且随机空间小，链上批量扫描即可推出私钥（多起钱包被盗，约 330 万美元） | 禁用弱 vanity 工具、MPC/多签 → 05/10/11 |

### B 类｜nonce 与 IV 复用

| 时间 | 事故 | 被破坏的不变量 | 根因 | 处置 → 卷 |
|:--|:--|:--|:--|:--|
| 2010-12 | PS3 ECDSA 私钥泄露 | nonce 唯一 | 固件签名未在每次签名时随机 k，固定 k 使两式相减解出私钥 | RFC 6979 确定性 nonce → 02 |
| 2011 | TLS 1.0 CBC 可预测 IV（BEAST 2011 公开） | IV 不可预测 | CBC 的链式 IV 可被预见，攻击者做选择明文 | TLS 1.3 移除 CBC；改用 AEAD → 03/07 |
| 2016 | AES-GCM nonce 复用（Forbidden Attack） | 每 (key, nonce) 唯一 | 非ce 重复使 GHASH 子密钥 H 可恢复，伪造任意消息 | 持久化 nonce 计数器、每密钥限 2³² 条 → 03 |
| 2022 | Profanity 签名 nonce 可预测 | nonce 唯一/不可预测 | 32 位种子随机数被批量穷举 | 见 A 类 → 05/10 |

### C 类｜填充与错误预言机

| 时间 | 事故 | 被破坏的不变量 | 根因 | 处置 → 卷 |
|:--|:--|:--|:--|:--|
| 1998 | Bleichenbacher #1：PKCS#1 v1.5 填充预言机 | 错误信息不泄露秘密 | 服务端区分「填充错」与「解密后格式错」，攻击者像做选择题一步步缩小明文 | 改用 RSA-OAEP；统一错误与耗时 → 01 |
| 2013 | Lucky13（TLS CBC+MAC 定时） | 错误信息不泄露秘密（含时间） | MAC 校验与填充校验的时间差泄漏信息 | AEAD、恒定时间实现 → 03/07 |
| 2014 | POODLE | 版本降级 + 填充预言机 | 强制降级到 SSL 3.0 CBC，用填充字节猜测 | 禁 SSLv3/TLS1.0/1.1，TLS 1.3 → 03/07 |
| 2017 | ROBOT | 错误信息不泄露秘密 | 重先生效的 Bleichenbacher 变种，多家 TLS 栈存在 RSA PKCS#1 v1.5 预言机 | 禁用 RSA 密钥交换、升级 TLS 栈、统一错误 → 07 |

### D 类｜密钥与实现泄漏

| 时间 | 事故 | 被破坏的不变量 | 根因 | 处置 → 卷 |
|:--|:--|:--|:--|:--|
| 2012 | 共享素数扫描（TLS 证书 0.2%–0.5%） | 密钥独立随机 | 熵不足/设备默认密钥使不同模数共享素因子，一次 GCD 同时分解两者 | 独立 CSPRNG 生成 p,q；KMS 托管 → 01/05/08 |
| 2014-04 | Heartbleed（CVE-2014-0160） | 密钥不泄露（内存安全） | OpenSSL 心搏扩展越界读，单次最多 64 KB 进程内存（含私钥与会话） | 内存安全语言/边界检查；替换密钥与证书 → 08/15 |
| 2015-12 | Juniper ScreenOS 后门 | 随机性后门 | 双 EC 方案衍生 RNG 被替换（与 Dual_EC_DRBG 相关），攻击者可预测 VPN 密钥 | 禁用 Dual_EC_DRBG（NIST 2015 移出）；供应链审计 → 05/13 |
| 2017-10 | ROCA（CVE-2017-15361） | 素数生成方式弱 | Infineon RSALib 生成素数结构特殊，快速因式分解（影响 TPM/智能卡） | 密钥生成库审计、换实现 → 05/08 |

### E 类｜协议与信任链

| 时间 | 事故 | 被破坏的不变量 | 根因 | 处置 → 卷 |
|:--|:--|:--|:--|:--|
| 2011 | DigiNotar CA 被入侵 | 信任根不被滥用 | 攻击者签发 `*.google.com` 等数百张证书用于 MITM | CT 日志、CA 治理、吊销/不信任 → 06 |
| 2017 | Symantec CA 误签与流程失控 | 信任根不被滥用 | 多次违反 CA/B 规则，Chrome/Firefox 宣布不信任 | CT 监控、CA 审计 → 06 |
| 2022 | LastPass 加密库被拖走 | 密钥生命周期 / KDF 强度 | 开发环境被入侵后拿到云存储密钥；主口令派生强度决定离线破解成本 | 慢 KDF（Argon2id）、KEK/DEK 隔离 → 08/09 |
| 2024 | Entrust 被主流浏览器不信任 | 信任根治理 | 多次合规与吊销流程问题，Chrome/Mozilla 停止信任 | CA 审计、证书库存管理 → 06 |
| 2024 | xz-utils 后门（CVE-2024-3094） | 制品与源码一致 | 社工维护者，tarball 与 git 源码不一致且带合法签名 | 可复现构建、SLSA provenance、TUF → 13 |

### F 类｜哈希与算法退役

| 时间 | 事故 | 被破坏的不变量 | 根因 | 处置 → 卷 |
|:--|:--|:--|:--|:--|
| 2004–2012 | MD5 碰撞与 Flame | 抗碰撞 128 位强度 | 2004 王小云等碰撞攻击；Flame 用 MD5 选择前缀碰撞伪造 Windows 更新签名 | 禁用 MD5、改用 SHA-256 → 04/15 |
| 2017-02 | SHAttered | 抗碰撞 | 论文级 GPU 运算构造 SHA-1 碰撞 PDF；2020 扩展到 S/MIME 伪造 | SHA-1 退役（2010s 中后起不信任）→ 04 |
| 2005 → 至今 | SHA-1 退役过渡过长 | 迁移不落后于攻击 | 2005 年碰撞难度下修，直到 2017 年才出现实际碰撞，2020 年代仍有遗留签名 | 标准先于事故迁移 → 04/17 |

## 影响面 vs 修复难度：哪些事故值得优先防

<figure>
<svg viewBox="0 0 700 300" role="img" aria-label="事故按影响面与修复难度的象限">
  <g font-size="8.6">
    <!-- 坐标 -->
    <line x1="80" y1="250" x2="660" y2="250" stroke="#d5cfc7"/>
    <line x1="80" y1="250" x2="80" y2="30" stroke="#d5cfc7"/>
    <text x="370" y="286" text-anchor="middle" fill="#7b7671" font-size="8.6">修复 / 迁移难度 →</text>
    <text x="28" y="140" text-anchor="end" fill="#7b7671" font-size="8.6">影响面</text>
    <!-- 中线 -->
    <line x1="370" y1="30" x2="370" y2="250" stroke="#efece7" stroke-dasharray="3 3"/>
    <line x1="80" y1="140" x2="660" y2="140" stroke="#efece7" stroke-dasharray="3 3"/>

    <!-- 点 -->
    <circle cx="165" cy="70" r="5" fill="#a8431f"/><text x="175" y="70" fill="#454240">RNG 失效（Debian/Android）</text>
    <circle cx="250" cy="100" r="5" fill="#a8431f"/><text x="260" y="100" fill="#454240">nonce 复用（PS3/Profanity/GCM）</text>
    <circle cx="300" cy="218" r="5" fill="#1f6b4f"/><text x="310" y="221" fill="#454240">填充预言机（Bleichenbacher/ROBOT）</text>
    <circle cx="510" cy="86" r="5" fill="#a8431f"/><text x="520" y="82" fill="#454240">信任链事故（DigiNotar/Entrust）</text>
    <circle cx="540" cy="190" r="5" fill="#5b3fa8"/><text x="468" y="196" fill="#454240">PQC 迁移（2030–2035）</text>
    <circle cx="430" cy="226" r="5" fill="#16636e"/><text x="440" y="234" fill="#454240">算法退役（MD5/SHA-1）</text>
    <circle cx="450" cy="52" r="5" fill="#16636e"/><text x="460" y="50" fill="#454240">供应链后门（xz/SolarWinds）</text>
    <circle cx="210" cy="166" r="5" fill="#454240"/><text x="220" y="170" fill="#454240">实现内存泄漏（Heartbleed）</text>

    <!-- 象限注记 -->
    <text x="96" y="46" font-size="8.4" fill="#a8431f" font-weight="600">高影响 · 易修（优先覆盖）</text>
    <text x="470" y="46" font-size="8.4" fill="#a8431f" font-weight="600">高影响 · 难迁移（提前规划）</text>
    <text x="96" y="242" font-size="8.4" fill="#7b7671">低影响 · 易修</text>
    <text x="470" y="242" font-size="8.4" fill="#7b7671">长期工程</text>
  </g>
</svg>
<figcaption>图 3　事故的「影响面 × 修复难度」象限（定性）。左上象限（随机数、nonce、填充、证书校验）影响大且改代码/配置即可，应作为当下优先；右上（PQC 迁移、信任链治理、供应链）影响大但迁移周期以年计，必须提前排期；PQC 是目前唯一有确定时间表的一项。</figcaption>
</figure>

## 五条共性

1. **熵是单点失效**：随机性坏了，别的全对也没用；控制 = 只用系统 CSPRNG + 启动等熵 + 恢复重种 + 测试随机隔离（第 05 卷）。
2. **nonce 是一次性承诺**：同一 (key, nonce) 出现两次，ECDSA 交出私钥、GCM 交出真实性；控制 = 确定性签名 + 持久化计数器 + 每密钥配额（02/03/05 卷）。
3. **错误信息与填充是预言机**：任何区分「填充错/格式错/标签错」的反馈，加上可重复交互，都是解密预言机；控制 = AEAD、OAEP、统一错误与耗时、禁旧模式（01/03 卷）。
4. **密钥生命周期比算法更难**：事故多数不是算法被破，而是密钥生成、存储、轮换、销毁与依赖库版本的问题；控制 = KMS/HSM、短寿命、密钥隔离、依赖审计（06/08/13 卷）。
5. **迁移总是晚于攻击**：标准更早给出方向，行业往往等实际事故才动；控制 = 跟标准基线走，把 PQC 等已确定时间表的迁移提前排期（16/17 卷）。

## 结论

1. 三十年里可上教材的密码学事故几乎都落在六条不变量上：随机性、nonce 唯一、填充/错误不泄露、密钥生命周期、信任链绑定、哈希强度；按不变量自查比按案例背更有用。
2. 多数事故的根因不在数学被攻破，而在实现与流程：熵源被删（Debian）、nonce 复用（PS3/Profanity）、错误预言机（POODLE/ROBOT）、CA 治理（DigiNotar/Entrust）、供应链（xz）。
3. 优先处理「高影响且易修」的象限（RNG、nonce、填充、证书校验）；对 PQC 迁移这类高影响长周期项，按 2030/2035 时限提前排期。

**边界**：本卷是案例汇编，不新增实测；各事件的时间、规模、归因以公开报告/官方公告为准；表中处置为该案例对应的工程控制，不代表唯一方案。个别事故同时属于多类（如 Profanity 归 A/B），已按主因归类并在文中说明。

---

<div class="lede">
<div class="lh">下一卷 · 15 代码评审：16 个密码学反模式</div>
<p>把上面所有事故与不变量压成 16 段可直接对照的代码写法：错法、攻击方式、改法，贴进 PR 模板即可执行。</p>
</div>
