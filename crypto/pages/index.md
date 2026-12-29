# 密码学算法地图

> 一次 HTTPS 连接背后至少同时运行六种算法：密钥交换、数字签名、证书验证、密钥派生、对称加密、完整性校验。它们各自解决不同问题，失败模式也完全不同。这份笔记按「解决什么问题」而不是按「数学难题」组织：先给一张全局地图，再用 18 卷 + 2 附录逐卷拆开——从 RSA、椭圆曲线、对称与哈希，到 PKI、TLS、KMS、口令、区块链、MPC、API 鉴权、供应链、事故档案与后量子迁移。

<div class="lede">
<div class="lh">本页速览</div>
<p>密码学没有「最强的算法」，只有「匹配场景的组合」。把六个原语按职责分开看，90% 的选型争议会自动消失：机密性交给 AEAD，完整性交给 AEAD 的 tag 或 HMAC，身份交给签名，密钥协商交给 ECDH，口令交给 KDF，随机数交给 CSPRNG。</p>
<p>本系列共 <strong>18 卷 + 2 附录</strong>（约 34 万字符、62 张手写 SVG、73 条本机实测台账）。本页是 00 卷：先看下面的系列地图与三条阅读路线，再进入任意一卷；每卷顶栏都能回到这张地图。</p>
</div>

:::stats
系列规模 | 18 卷 + 2 附录 | 约 34 万字符 · 62 张手写 SVG · 73 条实测
公钥算法寿命 | 2030 / 2035 | NIST IR 8547 定稿：弃用 / 禁用，覆盖全部强度
本机实测基线 | AES-128-GCM 5.04 GB/s | OpenSSL 3.5.2 单线程；Ed25519 签名 64 B
系列主线 | 一次握手 | TLS 1.3 握手串起六种原语，迁移倒逼清点每一处算法
:::

## 系列地图

全系列分五部分按「原语 → 协议与密钥 → 应用战场 → 攻防与迁移」推进，外加两个附录。卡片右上角标签表示状态：**新写**为本次新增，**已有**为初版扩写，**拆自 / 重组自 / 扩自** 表示由初版对称页或对照页拆分重组。点击任意卡片进入该卷。

<!--SERIES_MAP-->

### 三条阅读路线

<div class="path-list">
<div class="path-item"><span class="pn">路线 A</span><span class="seq">后端与平台（10 卷）：00 → 03 → 04 → 05 → 06 → 07 → 08 → 15 → 附录 B → 17</span></div>
<div class="path-item"><span class="pn">路线 B</span><span class="seq">Web3 / 钱包与托管（8 卷）：00 → 02 → 05 → 10 → 11 → 14 → 16 → 17</span></div>
<div class="path-item"><span class="pn">路线 C</span><span class="seq">架构评审与合规（9 卷）：00 → 01 → 02 → 06 → 07 → 08 → 14 → 16 → 17</span></div>
</div>

:::note 怎么用这套笔记
**先读 00**：本页给出六种原语、算法谱系、一次 TLS 1.3 握手的算法分工与安全强度等价表。**做工程**走路线 A，**做钱包/链上**走路线 B，**做评审/合规**走路线 C。**查数字**去附录 A 台账，**赶时间**直接翻附录 B 速查卡。
:::


## 三个安全目标，六种原语

任何加密方案都在回答三个问题之一：**别人能不能看懂**（机密性）、**内容有没有被改**（完整性）、**是不是他本人**（身份认证）。这三个问题对应六种原语，彼此的数学假设、性能量级和失败模式完全不同。

<figure>
<svg viewBox="0 0 700 336" role="img" aria-label="三个安全目标与对应算法">
  <g font-size="12">
    <!-- 左列：目标 -->
    <rect x="12" y="20" width="150" height="86" rx="8" fill="#f1edf9" stroke="#d9cff0"/>
    <text x="30" y="46" font-size="13" font-weight="700" fill="#5b3fa8">机密性</text>
    <text x="30" y="66" fill="#5c5468" font-size="11">只有持有密钥者能读</text>
    <text x="30" y="84" fill="#7b7671" font-size="10.5">Confidentiality</text>

    <rect x="12" y="120" width="150" height="86" rx="8" fill="#e8f2f3" stroke="#c8e0e2"/>
    <text x="30" y="146" font-size="13" font-weight="700" fill="#16636e">完整性</text>
    <text x="30" y="166" fill="#4e5f61" font-size="11">一个 bit 都不许变</text>
    <text x="30" y="184" fill="#7b7671" font-size="10.5">Integrity</text>

    <rect x="12" y="220" width="150" height="86" rx="8" fill="#e9f3ee" stroke="#cbe3d7"/>
    <text x="30" y="246" font-size="13" font-weight="700" fill="#1f6b4f">身份</text>
    <text x="30" y="266" fill="#4d6058" font-size="11">不可否认地证明是谁</text>
    <text x="30" y="284" fill="#7b7671" font-size="10.5">Authenticity</text>

    <!-- 中列：原语 -->
    <rect x="196" y="20" width="176" height="36" rx="6" fill="#fff" stroke="#e4e0da"/>
    <text x="208" y="43" font-size="11.5" fill="#454240">AEAD 对称加密</text>
    <text x="308" y="43" font-size="10.5" fill="#9a948d">AES-GCM</text>

    <rect x="196" y="64" width="176" height="36" rx="6" fill="#fff" stroke="#e4e0da"/>
    <text x="208" y="87" font-size="11.5" fill="#454240">公钥加密 / KEM</text>
    <text x="310" y="87" font-size="10.5" fill="#9a948d">RSA-OAEP</text>

    <rect x="196" y="120" width="176" height="36" rx="6" fill="#fff" stroke="#e4e0da"/>
    <text x="208" y="143" font-size="11.5" fill="#454240">哈希函数</text>
    <text x="290" y="143" font-size="10.5" fill="#9a948d">SHA-256/3</text>

    <rect x="196" y="164" width="176" height="36" rx="6" fill="#fff" stroke="#e4e0da"/>
    <text x="208" y="187" font-size="11.5" fill="#454240">MAC</text>
    <text x="248" y="187" font-size="10.5" fill="#9a948d">HMAC / Poly1305</text>

    <rect x="196" y="220" width="176" height="36" rx="6" fill="#fff" stroke="#e4e0da"/>
    <text x="208" y="243" font-size="11.5" fill="#454240">数字签名</text>
    <text x="278" y="243" font-size="10.5" fill="#9a948d">ECDSA / EdDSA</text>

    <rect x="196" y="264" width="176" height="36" rx="6" fill="#fff" stroke="#e4e0da"/>
    <text x="208" y="287" font-size="11.5" fill="#454240">密钥交换</text>
    <text x="278" y="287" font-size="10.5" fill="#9a948d">ECDH / X25519</text>

    <!-- 连线 -->
    <path d="M162 63 L196 38" stroke="#b3aca4" fill="none" marker-end="url(#ar)"/>
    <path d="M162 68 L196 82" stroke="#b3aca4" fill="none" marker-end="url(#ar)"/>
    <path d="M162 163 L196 138" stroke="#b3aca4" fill="none" marker-end="url(#ar)"/>
    <path d="M162 168 L196 182" stroke="#b3aca4" fill="none" marker-end="url(#ar)"/>
    <path d="M162 256 L196 238" stroke="#b3aca4" fill="none" marker-end="url(#ar)"/>
    <path d="M162 260 L196 282" stroke="#b3aca4" fill="none" marker-end="url(#ar)"/>

    <!-- 右列：一句话 -->
    <text x="392" y="42" font-size="11" fill="#6f6a64">加密与认证合一，IV 复用即灾难</text>
    <text x="392" y="86" font-size="11" fill="#6f6a64">只用来传密钥，不传数据</text>
    <text x="392" y="142" font-size="11" fill="#6f6a64">单向压缩，不可逆，抗碰撞</text>
    <text x="392" y="186" font-size="11" fill="#6f6a64">带密钥的哈希，防长度扩展</text>
    <text x="392" y="242" font-size="11" fill="#6f6a64">私钥签名，公钥验证</text>
    <text x="392" y="286" font-size="11" fill="#6f6a64">双方各出一半，需配签名</text>

    <!-- 底部分隔 -->
    <line x1="12" y1="318" x2="688" y2="318" stroke="#efece7"/>
  </g>
</svg>
<figcaption>图 1　三个安全目标与六种原语。最容易出错的地方是把「哈希」当「加密」，或把「MAC」当「签名」——前者不可逆但没有密钥，后者有密钥但无法向第三方证明。</figcaption>
</figure>

这六种原语的分界线值得背下来：

- **哈希 = 无密钥、单向、定长输出。** 谁都能算，所以它能证明「内容没变」，但不能证明「是谁发的」。
- **MAC = 哈希 + 共享密钥。** 能证明「持有该密钥的人发的」，但第三方无法分辨是对方发的还是你自己伪造的，因此不具有不可否认性。
- **签名 = 私钥签、公钥验。** 唯一具备公开可验证性的原语，也是证书体系的基础。
- **公钥加密 = 用公钥加密、私钥解密。** 实际工程里几乎只用来加密「密钥」或做 KEM，因为它的速度和长度代价比对称加密高三个数量级。
- **密钥交换 = 双方各出一个私密值，导出一个共同密钥。** 它本身不认证身份，必须与签名或预共享密钥配合，否则就是中间人攻击的靶子。
- **AEAD = 加密 + 完整性绑定。** 现代协议里默认的唯一正确选择，把「加密后另算 MAC」这类手工组合淘汰掉了。

## 算法谱系

把上面的原语按数学假设再分一层，就能看清哪些算法共享同一套底层难题——这决定了量子计算到来时谁会一起倒下。

<figure>
<svg viewBox="0 0 700 372" role="img" aria-label="密码算法谱系树">
  <g font-size="11.5">
    <!-- 根 -->
    <rect x="246" y="10" width="208" height="34" rx="6" fill="#1c1b1a"/>
    <text x="350" y="32" fill="#fff" font-size="12" font-weight="600" text-anchor="middle">密码学原语</text>

    <path d="M350 44 L350 60" stroke="#c9c3bb" fill="none"/>
    <path d="M112 60 L588 60" stroke="#c9c3bb" fill="none"/>
    <path d="M112 60 L112 74" stroke="#c9c3bb" fill="none"/>
    <path d="M350 60 L350 74" stroke="#c9c3bb" fill="none"/>
    <path d="M588 60 L588 74" stroke="#c9c3bb" fill="none"/>

    <!-- 三分支标题 -->
    <rect x="34" y="74" width="156" height="30" rx="5" fill="#f1edf9" stroke="#d9cff0"/>
    <text x="112" y="94" text-anchor="middle" font-size="11.5" font-weight="650" fill="#5b3fa8">无密钥</text>
    <rect x="272" y="74" width="156" height="30" rx="5" fill="#e8f2f3" stroke="#c8e0e2"/>
    <text x="350" y="94" text-anchor="middle" font-size="11.5" font-weight="650" fill="#16636e">对称（共享密钥）</text>
    <rect x="510" y="74" width="156" height="30" rx="5" fill="#e9f3ee" stroke="#cbe3d7"/>
    <text x="588" y="94" text-anchor="middle" font-size="11.5" font-weight="650" fill="#1f6b4f">非对称（公私钥）</text>

    <!-- 分支说明 -->
    <text x="112" y="122" text-anchor="middle" font-size="10.5" fill="#7b7671">无秘密，人人可算</text>
    <text x="350" y="122" text-anchor="middle" font-size="10.5" fill="#7b7671">一个密钥，双方共享</text>
    <text x="588" y="122" text-anchor="middle" font-size="10.5" fill="#7b7671">两个密钥，一公一私</text>

    <!-- 无密钥 -->
    <rect x="22" y="136" width="180" height="26" rx="4" fill="#fff" stroke="#e4e0da"/>
    <text x="34" y="153" font-size="11" fill="#454240">SHA-2 / SHA-3</text>
    <text x="188" y="153" font-size="9.5" fill="#9a948d" text-anchor="end">哈希</text>
    <rect x="22" y="168" width="180" height="26" rx="4" fill="#fff" stroke="#e4e0da"/>
    <text x="34" y="185" font-size="11" fill="#454240">BLAKE3 / SHAKE</text>
    <text x="188" y="185" font-size="9.5" fill="#9a948d" text-anchor="end">XOF</text>
    <rect x="22" y="200" width="180" height="26" rx="4" fill="#fff" stroke="#e4e0da"/>
    <text x="34" y="217" font-size="11" fill="#454240">CSPRNG</text>
    <text x="188" y="217" font-size="9.5" fill="#9a948d" text-anchor="end">随机数</text>
    <rect x="22" y="232" width="180" height="26" rx="4" fill="#fff" stroke="#e4e0da"/>
    <text x="34" y="249" font-size="11" fill="#454240">Argon2id</text>
    <text x="188" y="249" font-size="9.5" fill="#9a948d" text-anchor="end">口令 KDF</text>

    <!-- 对称 -->
    <rect x="260" y="136" width="180" height="26" rx="4" fill="#fff" stroke="#e4e0da"/>
    <text x="272" y="153" font-size="11" fill="#454240">AES-128/256</text>
    <text x="426" y="153" font-size="9.5" fill="#9a948d" text-anchor="end">分组</text>
    <rect x="260" y="168" width="180" height="26" rx="4" fill="#fff" stroke="#e4e0da"/>
    <text x="272" y="185" font-size="11" fill="#454240">ChaCha20</text>
    <text x="426" y="185" font-size="9.5" fill="#9a948d" text-anchor="end">流 / ARX</text>
    <rect x="260" y="200" width="180" height="26" rx="4" fill="#fff" stroke="#e4e0da"/>
    <text x="272" y="217" font-size="11" fill="#454240">GCM / Poly1305</text>
    <text x="426" y="217" font-size="9.5" fill="#9a948d" text-anchor="end">AEAD</text>
    <rect x="260" y="232" width="180" height="26" rx="4" fill="#fff" stroke="#e4e0da"/>
    <text x="272" y="249" font-size="11" fill="#454240">HMAC / KMAC</text>
    <text x="426" y="249" font-size="9.5" fill="#9a948d" text-anchor="end">MAC</text>

    <!-- 非对称 -->
    <rect x="498" y="136" width="180" height="26" rx="4" fill="#fff" stroke="#e4e0da"/>
    <text x="510" y="153" font-size="11" fill="#454240">RSA-OAEP / ECIES</text>
    <text x="664" y="153" font-size="9.5" fill="#9a948d" text-anchor="end">加密</text>
    <rect x="498" y="168" width="180" height="26" rx="4" fill="#fff" stroke="#e4e0da"/>
    <text x="510" y="185" font-size="11" fill="#454240">ML-KEM</text>
    <text x="664" y="185" font-size="9.5" fill="#9a948d" text-anchor="end">KEM</text>
    <rect x="498" y="200" width="180" height="26" rx="4" fill="#fff" stroke="#e4e0da"/>
    <text x="510" y="217" font-size="11" fill="#454240">DH / ECDH / X25519</text>
    <text x="664" y="217" font-size="9.5" fill="#9a948d" text-anchor="end">交换</text>
    <rect x="498" y="232" width="180" height="26" rx="4" fill="#fff" stroke="#e4e0da"/>
    <text x="510" y="249" font-size="11" fill="#454240">RSA-PSS / ECDSA / EdDSA</text>
    <text x="664" y="249" font-size="9.5" fill="#9a948d" text-anchor="end">签名</text>

    <!-- 底层难题 -->
    <line x1="22" y1="274" x2="678" y2="274" stroke="#efece7"/>
    <text x="22" y="292" font-size="10" fill="#7b7671" letter-spacing="0.1em">底层数学假设</text>

    <rect x="22" y="302" width="180" height="46" rx="5" fill="#faf8f5" stroke="#e4e0da"/>
    <text x="112" y="320" text-anchor="middle" font-size="10.5" fill="#454240">压缩函数抗碰撞</text>
    <text x="112" y="337" text-anchor="middle" font-size="9.5" fill="#9a948d">量子：Grover 减半</text>

    <rect x="260" y="302" width="180" height="46" rx="5" fill="#faf8f5" stroke="#e4e0da"/>
    <text x="350" y="320" text-anchor="middle" font-size="10.5" fill="#454240">伪随机置换 / 流</text>
    <text x="350" y="337" text-anchor="middle" font-size="9.5" fill="#9a948d">量子：影响有限</text>

    <rect x="498" y="302" width="180" height="46" rx="5" fill="#fbeee8" stroke="#f0d8cc"/>
    <text x="588" y="320" text-anchor="middle" font-size="10.5" fill="#a8431f">整数分解 / 离散对数</text>
    <text x="588" y="337" text-anchor="middle" font-size="9.5" fill="#a8431f">量子：Shor 多项式时间</text>
  </g>
</svg>
<figcaption>图 2　三分支谱系。右侧一列的三种用途共享同一个脆弱假设：大整数分解与离散对数。这正是后量子迁移只针对公钥算法的原因——AES 与 SHA 只需加长密钥，RSA/ECC 必须整体替换。</figcaption>
</figure>

## 一次 TLS 1.3 握手，六种算法同时上场

抽象讨论容易失真，看一条真实的 TLS 1.3 连接更清楚。下面的时序标注了每个环节实际用到的算法族——注意**握手阶段的公钥运算只占几毫秒，真正跑数据的对称加密占了 99% 以上的 CPU 时间**，但安全性的短板几乎全在公钥那一侧。

<figure>
<svg viewBox="0 0 700 452" role="img" aria-label="TLS 1.3 握手时序与算法分工">
  <g font-size="11">
    <!-- 两端 -->
    <rect x="40" y="8" width="120" height="28" rx="5" fill="#1c1b1a"/>
    <text x="100" y="27" fill="#fff" text-anchor="middle" font-size="11.5" font-weight="600">客户端</text>
    <rect x="540" y="8" width="120" height="28" rx="5" fill="#1c1b1a"/>
    <text x="600" y="27" fill="#fff" text-anchor="middle" font-size="11.5" font-weight="600">服务器</text>
    <line x1="100" y1="36" x2="100" y2="424" stroke="#d5cfc7" stroke-dasharray="3 4"/>
    <line x1="600" y1="36" x2="600" y2="424" stroke="#d5cfc7" stroke-dasharray="3 4"/>

    <!-- 1 ClientHello -->
    <path d="M100 58 L592 58" stroke="#5b3fa8" fill="none" marker-end="url(#ar)"/>
    <text x="110" y="52" font-size="11" font-weight="600" fill="#5b3fa8">ClientHello</text>
    <text x="110" y="72" font-size="9.8" fill="#7b7671">X25519MLKEM768 公钥共享 · 支持的 AEAD 列表 · SNI</text>

    <!-- 2 ServerHello -->
    <path d="M600 104 L108 104" stroke="#5b3fa8" fill="none" marker-end="url(#ar)"/>
    <text x="590" y="98" font-size="11" font-weight="600" fill="#5b3fa8" text-anchor="end">ServerHello</text>
    <text x="590" y="118" font-size="9.8" fill="#7b7671" text-anchor="end">服务器公钥共享 + ML-KEM 密文 → 双方导出同一会话密钥</text>

    <!-- HKDF 注释 -->
    <rect x="186" y="128" width="404" height="26" rx="4" fill="#e8f2f3" stroke="#c8e0e2"/>
    <text x="388" y="145" text-anchor="middle" font-size="10" fill="#16636e">HKDF-SHA256：拼接两个共享密钥 → 握手密钥 → 会话密钥</text>

    <!-- 3 加密握手 -->
    <path d="M600 182 L108 182" stroke="#16636e" fill="none" marker-end="url(#ar)"/>
    <text x="590" y="176" font-size="11" font-weight="600" fill="#16636e" text-anchor="end">EncryptedExtensions · Certificate · CertificateVerify · Finished</text>
    <text x="590" y="198" font-size="9.8" fill="#7b7671" text-anchor="end">证书链用 ECDSA P-256 或 Ed25519 签名，证书本身可能由 RSA CA 签发</text>

    <!-- 证书校验说明 -->
    <rect x="186" y="208" width="230" height="24" rx="4" fill="#faf8f5" stroke="#e4e0da"/>
    <text x="301" y="224" text-anchor="middle" font-size="9.8" fill="#454240">验证签名链 + 主机名 + 有效期 + 吊销</text>

    <!-- 4 Finished -->
    <path d="M100 258 L592 258" stroke="#16636e" fill="none" marker-end="url(#ar)"/>
    <text x="110" y="252" font-size="11" font-weight="600" fill="#16636e">Finished（客户端）</text>
    <text x="110" y="272" font-size="9.8" fill="#7b7671">对整个握手记录的 HMAC 校验，防篡改</text>

    <!-- 5 应用数据 -->
    <line x1="40" y1="294" x2="660" y2="294" stroke="#e4e0da"/>
    <text x="40" y="312" font-size="9.5" fill="#9a948d" letter-spacing="0.08em">APPLICATION DATA</text>
    <path d="M100 326 L592 326" stroke="#a8431f" fill="none" marker-end="url(#ar)"/>
    <path d="M600 350 L108 350" stroke="#a8431f" fill="none" marker-end="url(#ar)"/>
    <text x="350" y="344" text-anchor="middle" font-size="10" fill="#a8431f">AES-128-GCM 或 ChaCha20-Poly1305，每条记录带 16 字节认证 tag</text>

    <!-- 成本条 -->
    <text x="40" y="382" font-size="10.5" font-weight="600" fill="#454240">单次连接的相对计算成本</text>
    <rect x="40" y="392" width="470" height="22" rx="3" fill="#16636e"/>
    <rect x="512" y="392" width="18" height="22" rx="3" fill="#5b3fa8"/>
    <rect x="532" y="392" width="34" height="22" rx="3" fill="#a8431f"/>
    <text x="52" y="407" font-size="9.8" fill="#fff">对称加密 + 完整性（数据量决定）</text>
    <text x="214" y="428" font-size="9.5" fill="#7b7671">公钥运算（密钥交换 + 签名验证）仅占很小比例，但决定了握手延迟与安全等级</text>
    <text x="572" y="407" font-size="9" fill="#9a948d">KEX/签名</text>
  </g>
</svg>
<figcaption>图 3　TLS 1.3 握手：一次 RTT 完成密钥协商，之后全部为对称加密。图中 0x11EC（X25519MLKEM768）自 2024 年底起在 Chrome、Firefox、OpenSSL 3.5 中默认启用。</figcaption>
</figure>

## 安全强度等价表

「RSA-2048 和 AES-256 哪个更安全」这个问题没有意义，因为它们的强度单位不同。密码学用**安全位数**（security level）对齐：指攻击者攻破该算法所需的最优经典算法工作量约为 2^n 次基础运算。下表是跨算法的唯一正确比较方式。

| 安全强度 | 对称加密 | 哈希（抗碰撞） | RSA / DH | 椭圆曲线 | 典型场景 |
|:--|:--|:--|:--|:--|:--|
| 80 bit | 3DES-2key | SHA-1（已破） | 1024 bit | 160 bit | 已淘汰 |
| 112 bit | AES-128 | SHA-224 | 2048 bit | 224 bit | 现存系统基线 |
| 128 bit | AES-128 | SHA-256 | 3072 bit | 256 bit | 2026 主流 |
| 192 bit | AES-192 | SHA-384 | 7680 bit | 384 bit | 高保证场景 |
| 256 bit | AES-256 | SHA-512 | 15360 bit | 521 bit | 最高等级 |

:::note 怎么读这张表
同一行代表「攻破难度大致相等」。可以看到：**128 位安全强度下，ECC 只要 256 位密钥，RSA 需要 3072 位，差 12 倍**。密钥变长不只是存储和带宽问题，模幂运算的复杂度随位长超线性增长，这是 ECC 在移动端和 IoT 全面取代 RSA 的根本原因。
:::

AES 的密钥长度与安全强度一一对应（AES-128 就是 128 位），而 RSA 的 2048 位密钥只提供 112 位安全强度——**多出来的 1936 位是数学结构带来的开销，不是安全边际**。这也是「RSA-2048 将在 2030 年后被弃用」的直接依据：它只达到 112 位，而现代基线要求 128 位。

## 五条工程结论

:::cards
选型看场景，不看排名 | 没有普适最优。传数据用 AEAD，认证身份用签名，协商密钥用 ECDH，存口令用 Argon2id。把哈希当加密、把 MAC 当签名，是生产事故最常见的起点。
默认参数就是正确答案 | AES-128-GCM、ChaCha20-Poly1305、SHA-256、Ed25519、X25519、Argon2id。除非有明确理由，不要自己组合模式、不要自创填充、不要复用 nonce。
失败几乎都在实现层 | RSA 的 Bleichenbacher、ECDSA 的 nonce 复用、AES-GCM 的 IV 重复、JWT 的 alg=none——过去十年真实漏洞里，数学被攻破的极少，实现和配置被攻破的极多。
长度不等于强度 | RSA-2048（112 位）弱于 AES-128（128 位）。跨算法比较必须先换算到安全位数，否则所有讨论都是错的。
公钥算法有保质期 | 对称与哈希可以靠加长密钥续命，RSA/ECC/DH 在量子计算机面前是结构性失效。NIST IR 8547 给出 2030 弃用、2035 禁用的时间表，TLS 已经在 2024 年底默认启用混合密钥交换。
:::

---

<div class="lede">
<div class="lh">继续阅读</div>
<p>下一卷（01）从 RSA 开始。它是唯一一个「原理可以用一张纸讲完、工程细节能写一本书」的算法，也是理解全部公钥密码学的入口：只要搞懂模幂和陷门，后面所有公钥算法都只是换了底层难题。若想先看全貌，用上方的系列地图与三条路线直接跳到需要的卷。</p>
</div>
