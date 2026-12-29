# 区块链密码学：地址、钱包与交易签名

> 同一条 secp256k1 曲线，在 TLS 里保护网页，在链上保护的是「谁有权转走这笔资产」。链上世界把密码学从协议里拽到了用户眼前：私钥是 32 字节、助记词是 12 个英文词、签名是不可篡改的交易授权。也因为不可逆，**每一次用户资产丢失，几乎都能在密码学层面找到入口**。

<div class="lede">
<div class="lh">本卷速览</div>
<p>一条链的身份体系可以概括成三步：私钥（标量）→ 公钥（曲线点）→ 地址（哈希截断 + 校验）。比特币用 secp256k1 + Base58Check/Bech32，以太坊用 secp256k1 + Keccak-256 末 20 字节 + EIP-55 校验和，Solana 用 Ed25519 + Base58。它们的共同点是：<strong>地址不是私钥，但地址从私钥单向导出；私钥泄露 = 资产归零且不可追回</strong>。</p>
<p>钱包把一把种子扩展成无限多把密钥（BIP-39/32/44）；交易签名则把「这笔操作」的完整语义放进签名内容（EIP-155 防重放、EIP-712 结构化签名）。事故集中在四处：nonce/随机数复用、盲签与钓鱼签名、助记词泄露、以及不安全的 vanity 地址生成器。</p>
</div>

:::stats
私钥 → 地址 | 不可逆单向 | secp256k1：32 B → 64 B → Keccak-256 末 20 B（ETH）
助记词 → 种子 | PBKDF2-SHA512 2048 轮 | BIP-39；salt = "mnemonic"+可选 passphrase
secp256k1 签名 | 本机 ECDSA ≈ 31,358 ops/s | P-256 同曲线阶的实测参照（目录 A）
BIP-39 种子派生 | 见 §2 | 12 词 = 128 bit 熵；24 词 = 256 bit
:::

## 从私钥到地址：一条不可逆的流水线

<figure>
<svg viewBox="0 0 700 248" role="img" aria-label="私钥到地址的转换流水线">
  <g font-size="9.3">
    <!-- step 1 -->
    <rect x="14" y="30" width="118" height="72" rx="6" fill="#f1edf9" stroke="#d9cff0"/>
    <text x="73" y="48" text-anchor="middle" font-weight="650" fill="#5b3fa8">私钥 d</text>
    <text x="73" y="64" text-anchor="middle" fill="#6e6480" font-size="8.2">32 字节 · 256 bit</text>
    <text x="73" y="78" text-anchor="middle" fill="#7b7671" font-size="8.2">1 ≤ d &lt; n</text>
    <text x="73" y="93" text-anchor="middle" fill="#9a948d" font-size="7.8">（CSPRNG 生成）</text>
    <path d="M132 66 L152 66" stroke="#8f8899" marker-end="url(#ar)"/>

    <!-- step 2 -->
    <rect x="154" y="30" width="134" height="72" rx="6" fill="#e8f2f3" stroke="#c8e0e2"/>
    <text x="221" y="48" text-anchor="middle" font-weight="650" fill="#16636e">公钥 Q = d·G</text>
    <text x="221" y="64" text-anchor="middle" fill="#55757a" font-size="8.2">secp256k1 曲线点</text>
    <text x="221" y="78" text-anchor="middle" fill="#55757a" font-size="8.2">x ‖ y 各 32 B</text>
    <text x="221" y="93" text-anchor="middle" fill="#7b7671" font-size="7.8">压缩形式 33 B（0x02/03）</text>
    <path d="M288 66 L308 66" stroke="#8f8899" marker-end="url(#ar)"/>

    <!-- step 3 -->
    <rect x="310" y="30" width="150" height="72" rx="6" fill="#fff" stroke="#e4e0da"/>
    <text x="385" y="48" text-anchor="middle" font-weight="650" fill="#454240">哈希</text>
    <text x="385" y="64" text-anchor="middle" fill="#454240" font-size="8.2">ETH：Keccak-256(Q)</text>
    <text x="385" y="78" text-anchor="middle" fill="#454240" font-size="8.2">BTC：SHA-256 → RIPEMD-160</text>
    <text x="385" y="93" text-anchor="middle" fill="#7b7671" font-size="7.8">Solana：Ed25519 公钥本身</text>

    <!-- 地址列 -->
    <path d="M460 66 L480 66" stroke="#8f8899" marker-end="url(#ar)"/>
    <rect x="482" y="30" width="204" height="72" rx="6" fill="#e9f3ee" stroke="#cbe3d7"/>
    <text x="584" y="48" text-anchor="middle" font-weight="650" fill="#1f6b4f">地址</text>
    <text x="584" y="64" text-anchor="middle" fill="#4d6058" font-size="8.2">ETH：末 20 B → 十六进制 + EIP-55 校验</text>
    <text x="584" y="78" text-anchor="middle" fill="#4d6058" font-size="8.2">BTC：Bech32/Bech32m 校验 + HRP</text>
    <text x="584" y="93" text-anchor="middle" fill="#7b7671" font-size="7.8">Base58Check（旧格式）</text>

    <!-- 反向不可行 -->
    <path d="M584 118 L584 134 L73 134 L73 118" fill="none" stroke="#a8431f" stroke-dasharray="4 3" marker-end="url(#ar)"/>
    <rect x="200" y="122" width="256" height="24" rx="4" fill="#fbeee8" stroke="#f0d8cc"/>
    <text x="328" y="138" text-anchor="middle" fill="#a8431f" font-size="8.6" font-weight="600">反向：地址 → 公钥 → 私钥　计算不可行</text>

    <!-- 表格说明 -->
    <text x="14" y="166" font-size="9" fill="#7b7671">· 以太坊地址 = 公钥 Keccak-256 的后 20 字节（不是 SHA3-256）；EIP-55 校验和把地址大小写按哈希混排，输错一位大小写即被钱包拦住。</text>
    <text x="14" y="184" font-size="9" fill="#7b7671">· 同一条 secp256k1 曲线，Bitcoin 用 x-only 公钥（BIP-340 Schnorr）或压缩公钥，Ethereum 用未压缩公钥去掉 0x04 前缀的 64 字节。</text>
    <text x="14" y="202" font-size="9" fill="#7b7671">· 地址复用不是安全漏洞但破坏隐私；更危险的是把「地址」当「身份」——它没有绑定任何 KYC 或实名信息，链上可见即永久可见。</text>
    <text x="14" y="226" font-size="8.8" fill="#9a948d">本机参照：secp256k1 签名/验签未单独测；同机 ECDSA P-256 31,358 / 11,785 ops/s（2026-12-05），量级相近。</text>
  </g>
</svg>
<figcaption>图 1　私钥 → 公钥 → 地址的单向流水线。所有钱包安全都建立在这条链「不可逆」上；反过来，用户丢失资产的第一步几乎都是私钥/助记词从这条链的源头泄露。</figcaption>
</figure>

| 体系 | 曲线 / 公钥 | 地址派生 | 签名算法 | 备注 |
|:--|:--|:--|:--|:--|
| Bitcoin（Legacy / SegWit） | secp256k1，压缩 33 B | SHA-256→RIPEMD-160，Base58Check；Bech32 编码 | ECDSA（DER 或 64 B compact） | 低 s 值（BIP-62）防延展性 |
| Bitcoin（Taproot） | secp256k1，x-only 32 B | Bech32m 编码，Schnorr | BIP-340 Schnorr | 支持 MuSig2 聚合（第 11 卷） |
| Ethereum / EVM | secp256k1，未压缩 64 B | Keccak-256 末 20 B + EIP-55 | ECDSA（recovery id v；可恢复公钥） | EIP-2 低 s；EIP-155 防重放 |
| Solana | Ed25519，32 B | 公钥 Base58 即地址 | Ed25519 | 256 条并行，panic-safe 签名 |
| Cosmos / Sui / Aptos | Ed25519 / secp256k1 视链 | Bech32 带 HRP | Ed25519 / ECDSA | 多链派生走 BIP-44 coin type |

## 助记词与 HD 钱包：一把种子派生所有密钥

**BIP-39**：生成 128–256 bit 熵 → 附加校验和（SHA-256 前 ENT/32 位）→ 按 11 bit 一组映射到 2048 词表，得到 12/15/18/21/24 个词。助记词再经 PBKDF2-HMAC-SHA512（2048 轮，salt = `"mnemonic"` + 可选 passphrase）得到 512 bit 种子。**所以助记词 = 主密钥，拿到任意 12/24 个词的人可以在任何钱包恢复全部资产**；passphrase（第 25 个词）是额外保护但一旦忘记即丢失。

**BIP-32**：把种子派生成树形密钥。`HMAC-SHA512("Bitcoin seed", seed)` 得主私钥与链码；子密钥由两类派生：

<figure>
<svg viewBox="0 0 700 286" role="img" aria-label="BIP-32 派生树与 xpub 风险">
  <g font-size="9.1">
    <text x="14" y="18" font-size="9.5" fill="#9a948d">BIP-32 派生树（BIP-44 路径 m / 44' / 60' / 0' / 0 / i）</text>

    <!-- 根 -->
    <rect x="20" y="120" width="96" height="46" rx="6" fill="#5b3fa8"/>
    <text x="68" y="140" text-anchor="middle" fill="#fff" font-size="9.2" font-weight="600">种子 / 主密钥 m</text>
    <text x="68" y="155" text-anchor="middle" fill="#d8cdf0" font-size="7.8">BIP-39 产出</text>

    <!-- 层级 -->
    <path d="M116 143 L142 143 L142 60 L164 60" fill="none" stroke="#8f8899" marker-end="url(#ar)"/>
    <path d="M116 143 L142 143 L142 220 L164 220" fill="none" stroke="#8f8899" marker-end="url(#ar)"/>
    <text x="136" y="118" text-anchor="middle" font-size="7.6" fill="#a8431f">硬化 ' </text>

    <rect x="166" y="40" width="124" height="42" rx="5" fill="#f1edf9" stroke="#d9cff0"/>
    <text x="228" y="57" text-anchor="middle" fill="#5b3fa8" font-weight="600">m / 44'（目的）</text>
    <text x="228" y="72" text-anchor="middle" fill="#7b7671" font-size="7.8">硬化：只由父私钥派生</text>

    <rect x="166" y="200" width="124" height="42" rx="5" fill="#fff" stroke="#c9c3bb"/>
    <text x="228" y="217" text-anchor="middle" fill="#454240" font-weight="600">m / 44' / 60' / 0'</text>
    <text x="228" y="232" text-anchor="middle" fill="#7b7671" font-size="7.8">作用域：0' 外部链 / 1' 找零</text>

    <path d="M290 61 L312 61 L312 46 L332 46" fill="none" stroke="#8f8899" marker-end="url(#ar)"/>
    <path d="M290 61 L312 61 L312 78 L332 78" fill="none" stroke="#8f8899" marker-end="url(#ar)"/>
    <rect x="334" y="34" width="152" height="24" rx="4" fill="#e9f3ee" stroke="#cbe3d7"/>
    <text x="410" y="50" text-anchor="middle" fill="#1f6b4f" font-size="8.4">账户 0：0 / 0 / i（i = 0,1,2…）</text>
    <rect x="334" y="66" width="152" height="24" rx="4" fill="#e9f3ee" stroke="#cbe3d7"/>
    <text x="410" y="82" text-anchor="middle" fill="#1f6b4f" font-size="8.4">账户 1：0 / 0 / i …</text>

    <!-- 非硬化风险 -->
    <rect x="334" y="112" width="164" height="58" rx="5" fill="#fbeee8" stroke="#f0d8cc"/>
    <text x="346" y="128" font-size="8.8" font-weight="650" fill="#a8431f">非硬化派生（无 '）</text>
    <text x="346" y="143" font-size="8.2" fill="#7d5340">子公钥可从父公钥 + 链码推</text>
    <text x="346" y="157" font-size="8.2" fill="#a8431f">xpub + 任一子私钥 → 推出父私钥！</text>

    <!-- xpub -->
    <rect x="20" y="34" width="120" height="50" rx="5" fill="#e8f2f3" stroke="#c8e0e2"/>
    <text x="80" y="52" text-anchor="middle" fill="#16636e" font-weight="600">xpub（xpub661…）</text>
    <text x="80" y="66" text-anchor="middle" fill="#55757a" font-size="7.8">公钥 + 链码，可观察</text>
    <text x="80" y="77" text-anchor="middle" fill="#7b7671" font-size="7.6">用于生成收款地址</text>
    <text x="20" y="100" font-size="8" fill="#7b7671">只读钱包 / 财务系统只能拿 xpub</text>

    <line x1="14" y1="186" x2="686" y2="186" stroke="#efece7" opacity="0"/>
    <text x="166" y="262" font-size="8.8" fill="#7b7671"> hardened 硬化的作用：不让「父公钥 + 子私钥」反推父私钥（xpub 泄露后只能看到地址不能花钱），代价是无法从 xpub 派生硬化子公钥。</text>
    <text x="166" y="278" font-size="8.8" fill="#9a948d">工程：热钱包派生路径固定并写进白名单；xpub 只用于归集监控；助记词不进任何联网系统；备份分片而非整词拍照。</text>
  </g>
</svg>
<figcaption>图 2　BIP-32 派生树与非硬化派生的泄露路径。xpub 泄露本身不会丢钱，但非硬化子私钥一旦泄露就会反向暴露父私钥——所以账户层以上用硬化（'），且 xpub 绝不与任何子私钥出现在同一系统。</figcaption>
</figure>

派生路径里的 `'`（硬化，索引 ≥2³¹）是安全边界：非硬化派生的子公钥可由父公钥推出，同样，**父 xpub + 任一非硬化子私钥 = 父私钥**。BIP-44 约定 `m/44'/coin'/0'/0/i`：前三级硬化，后两级用于收款/找零地址；以太坊 coin type 60，Bitcoin 0，Lightning/一些账户钱包有变体。Solana 用 Ed25519，走 SLIP-0010 派生（多签/多账户钱包有自己的路径约定）。

:::warn 助记词的真实泄露面
工程事故里，助记词泄露的常见路径不是「被破解」，而是：截图存相册 → iCloud/Google Photos 同步；聊天软件/邮件草稿同步；云笔记；浏览器自动填充；二维码投屏被录；客服「帮你恢复」的钓鱼表单。助记词要么离线抄写/钢板保存，要么放硬件生成的受保护环境；**任何要求你输入助记词或私钥的网页、客服、空投都是骗局**。
:::

## 交易签名：签的到底是什么字节

钱能丢，往往不是签名算法坏，而是**用户不知道自己在签什么**。三条演化：

<figure>
<svg viewBox="0 0 700 270" role="img" aria-label="三种以太坊签名内容对比">
  <g font-size="9">
    <!-- 三列 -->
    <rect x="14" y="26" width="216" height="150" rx="7" fill="#fbeee8" stroke="#f0d8cc"/>
    <text x="122" y="45" text-anchor="middle" font-weight="650" fill="#a8431f">eth_sign（盲签，禁止）</text>
    <text x="122" y="61" text-anchor="middle" fill="#7d5340" font-size="8.2">对任意 32 字节哈希签名</text>
    <rect x="26" y="72" width="192" height="54" rx="4" fill="#fff" stroke="#f0d8cc"/>
    <text x="122" y="90" text-anchor="middle" fill="#a8431f" font-size="8.4">用户看不到内容，只看到一串哈希</text>
    <text x="122" y="105" text-anchor="middle" fill="#a8431f" font-size="8.4">可签出任意交易/授权</text>
    <text x="122" y="119" text-anchor="middle" fill="#9a5f4a" font-size="7.8">钓鱼站最爱</text>
    <text x="122" y="147" text-anchor="middle" fill="#a8431f" font-size="8.2">结论：从钱包到 dApp 全链路禁用</text>
    <text x="122" y="163" text-anchor="middle" fill="#9a5f4a" font-size="7.8">（MetaMask 默认拦截）</text>

    <rect x="240" y="26" width="216" height="150" rx="7" fill="#e8f2f3" stroke="#c8e0e2"/>
    <text x="348" y="45" text-anchor="middle" font-weight="650" fill="#16636e">personal_sign（EIP-191）</text>
    <text x="348" y="61" text-anchor="middle" fill="#55757a" font-size="8.2">前缀 + 长度 + 文本</text>
    <rect x="252" y="72" width="192" height="54" rx="4" fill="#fff" stroke="#c8e0e2"/>
    <text x="348" y="90" text-anchor="middle" fill="#16636e" font-size="8.2">"\x19Ethereum Signed Message:\n" + len + msg</text>
    <text x="348" y="105" text-anchor="middle" fill="#55757a" font-size="8.2">只签消息，不能直接签交易</text>
    <text x="348" y="119" text-anchor="middle" fill="#7b7671" font-size="7.8">登录挑战 / 证明地址归属</text>
    <text x="348" y="147" text-anchor="middle" fill="#16636e" font-size="8.2">域分离前缀防重放为交易签名</text>
    <text x="348" y="163" text-anchor="middle" fill="#7b7671" font-size="7.8">仍需用户读懂文本，钓鱼「签名即授权」</text>

    <rect x="466" y="26" width="220" height="150" rx="7" fill="#f1edf9" stroke="#d9cff0"/>
    <text x="576" y="45" text-anchor="middle" font-weight="650" fill="#5b3fa8">EIP-712（结构化，推荐）</text>
    <text x="576" y="61" text-anchor="middle" fill="#6e6480" font-size="8.2">域分隔符 + 类型哈希 + 字段哈希</text>
    <rect x="478" y="72" width="196" height="54" rx="4" fill="#fff" stroke="#d9cff0"/>
    <text x="576" y="88" text-anchor="middle" fill="#5b3fa8" font-size="8">domainSeparator = hash(</text>
    <text x="576" y="101" text-anchor="middle" fill="#5b3fa8" font-size="8">name, version, chainId, verifyingContract</text>
    <text x="576" y="114" text-anchor="middle" fill="#5b3fa8" font-size="8">)</text>
    <text x="576" y="142" text-anchor="middle" fill="#5b3fa8" font-size="8.2">钱包可渲染「授权 1000 USDC 给 0x…」</text>
    <text x="576" y="158" text-anchor="middle" fill="#7b7671" font-size="7.8">Permit / Permit2 / 订单签名都靠它</text>

    <!-- 底部：签名计算 -->
    <rect x="14" y="190" width="672" height="68" rx="6" fill="#faf8f5" stroke="#e4e0da"/>
    <text x="28" y="208" font-size="8.8" fill="#454240" font-weight="600">签名内容：sig = Sign(d, keccak256("\x19\x01" ‖ domainSeparator ‖ hashStruct(message)))</text>
    <text x="28" y="224" font-size="8.2" fill="#7b7671">chainId 进 domainSeparator：同一签名在另一条链/另一个合约（verifyingContract）无效——这就是跨协议重放防护。</text>
    <text x="28" y="240" font-size="8.2" fill="#a8431f">钓鱼仍然可能：EIP-712 只保证「内容与所见一致」，不保证「用户读懂了」。Permit/Permit2 签名=链下授权转账，已造成大量真实资损。</text>
    <text x="28" y="254" font-size="8.2" fill="#9a948d">EIP-155：交易签名把 chainId 纳入 v（v = chainId×2+35/36），防跨链重放；EIP-2 要求低 s 值，消除 ECDSA 延展性。</text>
  </g>
</svg>
<figcaption>图 3　三种签名内容对比。从盲签（eth_sign）到文本（EIP-191）再到结构化（EIP-712），每一步都在补「域分离」与「可读性」；但 EIP-712 也把钓鱼升级成了「格式正确、语义恶意」的授权签名，防线只能靠钱包解析与用户教育。</figcaption>
</figure>

- **EIP-155 重放保护**：交易签名包含 chainId，同一笔交易不能拿到另一条链重放（2016 年 ETC 分叉后的教训）。
- **EIP-2 低 s**：ECDSA 签名可被 s → n−s 变形（延展性），以太坊要求 s ≤ n/2；比特币 BIP-62 同样规定 low-s。
- **BIP-340 Schnorr**：x-only 公钥 + 确定性 nonce（带 aux rand）+ 标签哈希；天然不易延展；为 MuSig2/Taproot 聚合签名铺路（第 11 卷）。
- **Solana 交易**：对原始交易消息直接 Ed25519 签名（不需要先哈希）；消息里带 recent blockhash 防重放，过期即失效。钱包必须展示完整指令，而不是只显示「签名交易」。
- **签名内容展示**：硬件钱包/托管系统应对 EIP-712/交易 calldata 做白名单与限额，而不是只回显哈希。

## 资产丢失的密码学入口

| 入口 | 机理 | 真实案例 | 防线（对应卷） |
|:--|:--|:--|:--|
| 随机数 / nonce 复用 | 同一 k 签两笔 → 解出私钥 | Profanity 靓号钱包（2022），多钱包被扫，约 330 万美元 | 确定性 nonce（RFC 6979）、不要用弱种子 vanity 生成器（02/05） |
| 弱随机源 | 熵不足 → 私钥可枚举 | BitcoinJS 2011–2015 生成的钱包；Randstorm（2023） | 硬件 CSPRNG、标准库（05） |
| 盲签 / 授权钓鱼 | 用户签了看不懂的哈希或 Permit | 大量 Permit/Permit2、NFT 挂单钓鱼 | 禁用 eth_sign；白名单 calldata；硬件钱包解析；限额（本卷/12 卷） |
| 助记词泄露 | 截图/云同步/钓鱼表单 | 案例不可计数（多为社工） | 离线介质、分片备份、硬件钱包；任何索要助记词的均为诈骗（05/09） |
| 私钥单点 | 单把热钥在服务器，被拖库/内鬼 | 交易所热钱包盗币 | 热/温/冷分层、多签/MPC（第 11 卷）、HSM（08） |
| 地址投毒（非密码学） | 伪造相似地址骗取转账 | 常见于大额用户 | 地址白名单、EIP-55 校验、硬件屏显全地址 |
| 跨链重放 | 签名不绑 chainId | 2016 分叉初期 | EIP-155；EIP-712 domain 含 chainId |

## 工程清单

:::cards
私钥/助记词生成 | 只从设备 CSPRNG 或硬件钱包生成；vanity 地址生成器只用成熟实现（Profanity 已因 32 位种子被弃用），且仅用于低价值收款地址。
派生路径固定 | 账户以上硬化（'）；xpub 只进只读监控系统，绝不与任何子私钥同系统；助记词 + passphrase 分离备份。
签名白名单 | 托管/交易所出金用策略引擎：目标地址白名单、额度、EIP-712 字段解析、交易 calldata 解码展示。
禁用盲签 | dApp 交互不接 eth_sign；消息用 EIP-191、结构化用 EIP-712，domain 必含 chainId + verifyingContract。
防重放 | 交易 EIP-155；签名涵盖 nonce/blockhash/过期时间；跨链操作每条链独立 domain。
硬件钱包回显 | 金额、目标地址、合约函数名与参数全部在受信屏幕显示；大额操作强制多签/MPC。
监控与应急 | 监控异常签名/大额转出；私钥疑似泄露立即转移资产（若可能）并撤销授权（EIP-7702/approve 清理）。
:::

## 结论

1. 地址从私钥单向导出（secp256k1/Ed25519 → 哈希截断），这条流水线不可逆；因此安全边界就是**私钥与助记词的生成与保管**，不涉及任何「地址会被破解」的假设。
2. BIP-39/32 的助记词 = 主密钥；硬化派生阻止「子私钥 + xpub 反推父私钥」，xpub 可用于只读监控但不得与子私钥同域。
3. 链上资产损失绝大多数不在算法被破，而在随机数复用（Profanity 2022）、盲签/授权钓鱼（Permit）、助记词泄露与单点热钥；防线是确定性签名、签名内容可读可限、多签/MPC 与离线保管。

**边界**：曲线与地址算法为公开规范（secp256k1/SEC1、BIP-39/32/44/340、EIP-55/155/191/712）；本机未单独测 secp256k1 签名性能，参照同机 ECDSA P-256 实测；Profanity 事件约为 330 万美元（公开报道口径），Wintermute 的 1.6 亿美元事件亦与 Profanity 生成地址相关；事件金额与归因以公开报告为准。

---

<div class="lede">
<div class="lh">下一卷 · 11 阈值签名、多签与 MPC 托管</div>
<p>如果私钥不能完整存在于任何一台机器，还能签出合法签名吗？下一卷讲多签、阈值签名（TSS）与 MPC 的边界：2-of-3 到底拆的是什么、GG18/FROST 各要几轮、以及交易所热/温/冷钱包该怎么配。</p>
</div>
