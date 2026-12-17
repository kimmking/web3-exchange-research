# 附录 A｜实测数据台账与方法

> 全系列每一页上的每个性能数字都来自同一份台账：本机单线程、同一台机器、OpenSSL 3.5.2，测法与日期逐条可查。本附录给出 73 条实测记录的指标、数值、口径与复现命令，以及读数陷阱和历史值变更——数字可以被质疑，但必须可以被复查。

<div class="lede">
<div class="lh">本附录速览</div>
<p>台账文件是 <code>docs/crypto/data/benchmarks.csv</code>，共 10 列：<code>id, metric, algorithm, operation, value, unit, note, date, env, method</code>。各卷正文不直接算数，只引用台账中的值与口径；出现冲突时以台账为准并重测。</p>
<p>两条铁律：<strong>跨算法比较必须同机、同线程、同日期</strong>（跨日期用同一锚点算法校准）；<strong>非本机实测的数字不得进入台账</strong>（如「全 PQC 链路 +15–17 KB、慢约 15%」属于公开报道口径，只在 17 卷出现并标注来源）。</p>
</div>

:::stats
台账条目 | 73 条 | 2026-12-05 首测 38 条 + 2026-12-18 补测 35 条
测量环境 | 1 台机器 | i5-1038NG7 · macOS 15.6 · OpenSSL 3.5.2 · 单线程
数据截至 | 2026-12-18 | 同一机器同一库版本内可比
页面一致性 | 自动校验 | check.py 比对页面数字与 CSV，不一致即失败
:::

## 从一次测量到页面上的一个数字

一个数字要经过五道关卡才能写进正文：先记机器指纹与库版本，再由固定命令采样，按口径取稳态值或中位数，落入 CSV 台账，最后经校验脚本比对后由各卷引用。任何一环缺失，这个数字就只能算「估算」而不是「实测」。

<figure>
<svg viewBox="0 0 700 186" role="img" aria-label="实测数据从采集到引用的流程">
  <g font-size="7.6">
    <text x="14" y="18" fill="#7b7671" font-size="8.4">从一次测量到页面上的一个数字：五道关卡，任一道不过就不写进「实测」</text>

    <!-- 盒子 1 -->
    <rect x="14" y="32" width="100" height="64" rx="6" fill="#fff" stroke="#e4e0da"/>
    <rect x="14" y="32" width="100" height="18" rx="6" fill="#e8f2f3"/>
    <text x="64" y="45" text-anchor="middle" fill="#16636e" font-size="8.4" font-weight="700">① 机器指纹</text>
    <text x="64" y="64" text-anchor="middle" fill="#454240">i5-1038NG7</text>
    <text x="64" y="76" text-anchor="middle" fill="#454240">macOS 15.6</text>
    <text x="64" y="88" text-anchor="middle" fill="#454240">OpenSSL 3.5.2</text>

    <!-- 盒子 2 -->
    <rect x="126" y="32" width="100" height="64" rx="6" fill="#fff" stroke="#e4e0da"/>
    <rect x="126" y="32" width="100" height="18" rx="6" fill="#f1edf9"/>
    <text x="176" y="45" text-anchor="middle" fill="#5b3fa8" font-size="8.4" font-weight="700">② 采集命令</text>
    <text x="176" y="64" text-anchor="middle" fill="#454240">openssl speed</text>
    <text x="176" y="76" text-anchor="middle" fill="#454240">C EVP 微基准</text>
    <text x="176" y="88" text-anchor="middle" fill="#454240">Python hashlib</text>

    <!-- 盒子 3 -->
    <rect x="238" y="32" width="100" height="64" rx="6" fill="#fff" stroke="#e4e0da"/>
    <rect x="238" y="32" width="100" height="18" rx="6" fill="#f1edf9"/>
    <text x="288" y="45" text-anchor="middle" fill="#5b3fa8" font-size="8.4" font-weight="700">③ 采样</text>
    <text x="288" y="64" text-anchor="middle" fill="#454240">3 s 稳态 / 循环</text>
    <text x="288" y="76" text-anchor="middle" fill="#454240">中位数 n=3</text>
    <text x="288" y="88" text-anchor="middle" fill="#454240">同轮测锚点</text>

    <!-- 盒子 4 -->
    <rect x="350" y="32" width="100" height="64" rx="6" fill="#fff" stroke="#e4e0da"/>
    <rect x="350" y="32" width="100" height="18" rx="6" fill="#e9f3ee"/>
    <text x="400" y="45" text-anchor="middle" fill="#1f6b4f" font-size="8.4" font-weight="700">④ 台账</text>
    <text x="400" y="64" text-anchor="middle" fill="#454240">benchmarks.csv</text>
    <text x="400" y="76" text-anchor="middle" fill="#454240">73 条 · 10 列</text>
    <text x="400" y="88" text-anchor="middle" fill="#454240">id 即引用键</text>

    <!-- 盒子 5 -->
    <rect x="462" y="32" width="100" height="64" rx="6" fill="#fff" stroke="#e4e0da"/>
    <rect x="462" y="32" width="100" height="18" rx="6" fill="#e9f3ee"/>
    <text x="512" y="45" text-anchor="middle" fill="#1f6b4f" font-size="8.4" font-weight="700">⑤ 校验</text>
    <text x="512" y="64" text-anchor="middle" fill="#454240">check.py</text>
    <text x="512" y="76" text-anchor="middle" fill="#454240">页面 ↔ 台账比对</text>
    <text x="512" y="88" text-anchor="middle" fill="#454240">缺 ID / 不一致即失败</text>

    <!-- 盒子 6 -->
    <rect x="574" y="32" width="112" height="64" rx="6" fill="#fff" stroke="#e4e0da"/>
    <rect x="574" y="32" width="112" height="18" rx="6" fill="#faf8f5"/>
    <text x="630" y="45" text-anchor="middle" fill="#454240" font-size="8.4" font-weight="700">⑥ 各卷引用</text>
    <text x="630" y="64" text-anchor="middle" fill="#454240">页脚标日期 / 环境</text>
    <text x="630" y="76" text-anchor="middle" fill="#454240">正文标口径与限制</text>
    <text x="630" y="88" text-anchor="middle" fill="#454240">不重复抄数</text>

    <!-- 箭头 -->
    <g stroke="#8f8899" stroke-width="1.3">
      <line x1="114" y1="64" x2="121" y2="64" marker-end="url(#ar)"/>
      <line x1="226" y1="64" x2="233" y2="64" marker-end="url(#ar)"/>
      <line x1="338" y1="64" x2="345" y2="64" marker-end="url(#ar)"/>
      <line x1="450" y1="64" x2="457" y2="64" marker-end="url(#ar)"/>
      <line x1="562" y1="64" x2="569" y2="64" marker-end="url(#ar)"/>
    </g>

    <!-- 底部说明带 -->
    <rect x="14" y="110" width="672" height="64" rx="6" fill="#faf8f5" stroke="#e4e0da"/>
    <text x="26" y="128" fill="#454240" font-size="8">同一数字只允许有一个来源：页面与台账冲突时，以台账为准并重测；估算值不得写入台账。</text>
    <text x="26" y="144" fill="#454240" font-size="8">跨算法比较必须同机、同线程、同日期；跨日期比较用锚点算法（AES-128-GCM 5.04 GB/s、ECDSA P-256 31,358 ops/s）核对机器状态。</text>
    <text x="26" y="160" fill="#454240" font-size="8">未测的项写「未测」，不用他机数字或旧版本数字填充；本机数字只代表该单线程，不代表生产吞吐（生产需乘核数并计入 HSM / 加速卡）。</text>
  </g>
</svg>
<figcaption>图 1　实测台账的采集与校验流程。台账的价值不在数字本身，而在「同一个数字在六卷里出现时必然一致」：改一处必须改台账，否则校验脚本失败。</figcaption>
</figure>

## 测量口径六条

1. **机器与库**：Intel Core i5-1038NG7（4 核 8 线程），macOS 15.6，OpenSSL 3.5.2（Homebrew，`/usr/local/opt/openssl@3`）。全部为**单线程**，未绑定 CPU 亲和性，未关闭其他进程，因此绝对值存在 ±5% 级别机内波动。
2. **吞吐单位**：`GB/s` 为十进制（10⁹ 字节/秒）不是 GiB/s；与 Gbps 换算乘 8。AES-GCM 的 `openssl speed -evp` 取 16 KB 块结果；哈希取单缓冲区稳态。5.04 GB/s = 4.69 GiB/s = 40.3 Gbps。
3. **ops/s**：`openssl speed` 的 3 秒采样结果（单次运算 = 一次签名 / 验签 / 密钥协商 / 封装 / 解封装）；微基准为固定迭代循环的总耗时换算。
4. **PQC 微基准**：`openssl speed` 不支持 ML-KEM / ML-DSA / SLH-DSA（返回 `Unknown algorithm`），改用 `_build/bench_pqc.c` 链接 libcrypto 的 EVP 接口。每轮重建 `EVP_MD_CTX` / `EVP_PKEY_CTX`，**包含上下文初始化开销**，因此结果是偏保守的下界；ML-KEM 的密钥生成/封装/解封装都在同进程内循环。
5. **kdf 耗时**：单次派生（含内存分配）的中位数，n=3；`hashlib.pbkdf2_hmac` / `hashlib.scrypt` / `argon2-cffi low_level`。口令派生耗时强依赖内存带宽与其他负载，只用于同机比较不同参数的相对代价。
6. **证书字节**：`openssl req -new -x509 -key ... -subj "/CN=example.test" -days 30` 自签后 `openssl x509 -outform der | wc -c` 的 DER 字节数，代表「最短可用证书」而非完整链。

:::note 为什么同一算法会测出两个数
`openssl speed` 的「RSA-2048 签名 1,411 ops/s」是纯签名吞吐；`_build/bench_pqc.c` 里 ML-DSA-44 的「1,187 ops/s」每次调用都要重新初始化 EVP 上下文。两者**不是同一种测法**：传统算法数字来自 `openssl speed`，PQC 数字来自微基准，跨算法对比时应理解为「本机单线程应用层可拿到的量级」，不是微秒级纯运算的严格对比。
:::

## 台账总表

### 3.1 RSA（签名 / 验签）（6 条）

| ID | 指标 | 值 | 单位 | 口径 / 说明 | 方法 | 日期 |
|:--|:--|--:|:--|:--|:--|:--|
| `rsa-2048-sign` | RSA-2048 签名 | **1,411** | ops/s | e=65537，PKCS#1 v1.5 + SHA-256 | `openssl speed rsa` | 12-05 |
| `rsa-2048-verify` | RSA-2048 验签 | **45,444** | ops/s | e=65537 | `openssl speed rsa` | 12-05 |
| `rsa-3072-sign` | RSA-3072 签名 | **470** | ops/s | e=65537，PKCS#1 v1.5 + SHA-256 | `openssl speed rsa` | 12-05 |
| `rsa-3072-verify` | RSA-3072 验签 | **22,489** | ops/s | e=65537 | `openssl speed rsa` | 12-05 |
| `rsa-4096-sign` | RSA-4096 签名 | **187** | ops/s | e=65537，PKCS#1 v1.5 + SHA-256 | `openssl speed rsa` | 12-05 |
| `rsa-4096-verify` | RSA-4096 验签 | **10,928** | ops/s | e=65537 | `openssl speed rsa` | 12-05 |

### 3.2 椭圆曲线签名（ECDSA / EdDSA）（8 条）

| ID | 指标 | 值 | 单位 | 口径 / 说明 | 方法 | 日期 |
|:--|:--|--:|:--|:--|:--|:--|
| `ecdsa-p256-sign` | ECDSA P-256 签名 | **31,358** | ops/s | SHA-256 | `openssl speed ecdsap256` | 12-05 |
| `ecdsa-p256-verify` | ECDSA P-256 验签 | **11,785** | ops/s | SHA-256 | `openssl speed ecdsap256` | 12-05 |
| `ecdsa-p384-sign` | ECDSA P-384 签名 | **3,593** | ops/s | SHA-384 | `openssl speed ecdsap384` | 12-05 |
| `ecdsa-p384-verify` | ECDSA P-384 验签 | **1,710** | ops/s | SHA-384 | `openssl speed ecdsap384` | 12-05 |
| `ed25519-sign` | Ed25519 签名 | **18,918** | ops/s | 纯 Ed25519 | `openssl speed ed25519` | 12-05 |
| `ed25519-verify` | Ed25519 验签 | **7,157** | ops/s | 纯 Ed25519 | `openssl speed ed25519` | 12-05 |
| `ed448-sign` | Ed448 签名 | **13,012** | ops/s | 纯 Ed448 | `openssl speed ed448` | 12-05 |
| `ed448-verify` | Ed448 验签 | **4,015** | ops/s | 纯 Ed448 | `openssl speed ed448` | 12-05 |

### 3.3 AEAD 与哈希吞吐（8 条）

| ID | 指标 | 值 | 单位 | 口径 / 说明 | 方法 | 日期 |
|:--|:--|--:|:--|:--|:--|:--|
| `aead-aes128gcm` | AES-128-GCM AEAD 吞吐 | **5.04** | GB/s | 16 KB 块，十进制 GB | `openssl speed -evp` | 12-05 |
| `aead-aes256gcm` | AES-256-GCM AEAD 吞吐 | **4.45** | GB/s | 16 KB 块，十进制 GB | `openssl speed -evp` | 12-05 |
| `aead-chacha20poly1305` | ChaCha20-Poly1305 AEAD 吞吐 | **1.77** | GB/s | 16 KB 块，十进制 GB | `openssl speed -evp` | 12-05 |
| `hash-sha256` | SHA-256 哈希吞吐 | **1.17** | GB/s | 单缓冲区，十进制 GB | `openssl speed -evp` | 12-05 |
| `hash-sha512` | SHA-512 哈希吞吐 | **0.56** | GB/s | 单缓冲区，十进制 GB | `openssl speed -evp` | 12-05 |
| `hash-sha3256` | SHA3-256 哈希吞吐 | **0.35** | GB/s | 单缓冲区，十进制 GB | `openssl speed -evp` | 12-05 |
| `hash-blake2s` | BLAKE2s 哈希吞吐 | **0.45** | GB/s | 单缓冲区，十进制 GB | `openssl speed -evp` | 12-05 |
| `hash-sha1` | SHA-1 哈希吞吐 | **1.47** | GB/s | 单缓冲区，十进制 GB | `openssl speed -evp` | 12-05 |

### 3.4 ECDH 与密钥生成（11 条）

| ID | 指标 | 值 | 单位 | 口径 / 说明 | 方法 | 日期 |
|:--|:--|--:|:--|:--|:--|:--|
| `ecdh-x25519` | X25519 密钥协商 | **25,421.3** | ops/s | 单次标量乘 | `openssl speed ecdhx25519` | 12-18 |
| `ecdh-p256` | P-256 ECDH 密钥协商 | **16,356.8** | ops/s | 单次标量乘 | `openssl speed ecdhp256` | 12-18 |
| `ecdh-p384` | P-384 ECDH 密钥协商 | **2,274.7** | ops/s | 单次标量乘 | `openssl speed ecdhp384` | 12-18 |
| `ecdh-x448` | X448 密钥协商 | **4,258.9** | ops/s | 单次标量乘 | `openssl speed ecdhx448` | 12-18 |
| `keygen-rsa2048` | RSA-2048 密钥生成 | **15.6** | ops/s | 64.263 ms/次 | `EVP_PKEY_generate 循环（_build/bench_keygen）` | 12-18 |
| `keygen-rsa3072` | RSA-3072 密钥生成 | **4.5** | ops/s | 224.474 ms/次 | `EVP_PKEY_generate 循环（_build/bench_keygen）` | 12-18 |
| `keygen-rsa4096` | RSA-4096 密钥生成 | **1.5** | ops/s | 665.981 ms/次 | `EVP_PKEY_generate 循环（_build/bench_keygen）` | 12-18 |
| `keygen-p256` | P-256 密钥生成 | **24,232.7** | ops/s | 0.041 ms/次 | `EVP_PKEY_generate 循环（_build/bench_keygen）` | 12-18 |
| `keygen-p384` | P-384 密钥生成 | **3,570.5** | ops/s | 0.28 ms/次 | `EVP_PKEY_generate 循环（_build/bench_keygen）` | 12-18 |
| `keygen-ed25519` | Ed25519 密钥生成 | **15,834.6** | ops/s | 0.063 ms/次 | `EVP_PKEY_generate 循环（_build/bench_keygen）` | 12-18 |
| `keygen-x25519` | X25519 密钥生成 | **17,010.9** | ops/s | 0.059 ms/次 | `EVP_PKEY_generate 循环（_build/bench_keygen）` | 12-18 |

### 3.5 MAC、HKDF 与口令 KDF（9 条）

| ID | 指标 | 值 | 单位 | 口径 / 说明 | 方法 | 日期 |
|:--|:--|--:|:--|:--|:--|:--|
| `hmac-sha256` | HMAC-SHA256 MAC 吞吐 | **1.1** | GB/s | 1 MB 单缓冲区，Python hmac | `python hashlib/hmac` | 12-18 |
| `hkdf-sha256` | HKDF-SHA256 派生（32 B） | **122,207** | ops/s | Extract+Expand，Python 实现 | `python hmac 实现` | 12-18 |
| `kdf-pbkdf2-600000` | PBKDF2-HMAC-SHA256 600000 轮 口令派生 | **151.1** | ms | 单次耗时（中位数），n=3 | `hashlib.pbkdf2_hmac` | 12-18 |
| `kdf-pbkdf2-210000` | PBKDF2-HMAC-SHA256 210000 轮 口令派生 | **53.2** | ms | 单次耗时（中位数），n=3 | `hashlib.pbkdf2_hmac` | 12-18 |
| `kdf-scrypt-32768` | scrypt N=32768 r=8 p=1 口令派生 | **90.8** | ms | 单次耗时（中位数），n=3 | `hashlib.scrypt` | 12-18 |
| `kdf-scrypt-131072` | scrypt N=131072 r=8 p=1 口令派生 | **485.4** | ms | 单次耗时（中位数），n=3 | `hashlib.scrypt` | 12-18 |
| `kdf-argon2id-19456-2` | Argon2id m=19456 KiB t=2 p=1 口令派生 | **43** | ms | 单次耗时（中位数），n=3 | `argon2-cffi low_level` | 12-18 |
| `kdf-argon2id-47104-1` | Argon2id m=47104 KiB t=1 p=1 口令派生 | **54.9** | ms | 单次耗时（中位数），n=3 | `argon2-cffi low_level` | 12-18 |
| `kdf-argon2id-65536-3` | Argon2id m=65536 KiB t=3 p=1 口令派生 | **190.9** | ms | 单次耗时（中位数），n=3 | `argon2-cffi low_level` | 12-18 |

### 3.6 PQC 密钥封装（ML-KEM）（9 条）

| ID | 指标 | 值 | 单位 | 口径 / 说明 | 方法 | 日期 |
|:--|:--|--:|:--|:--|:--|:--|
| `pqc-ml-kem-512-keygen` | ML-KEM-512 密钥生成 | **21,834.1** | ops/s | C EVP 微基准，含上下文初始化 | `_build/bench_pqc.c` | 12-18 |
| `pqc-ml-kem-512-encap` | ML-KEM-512 封装（Encaps） | **29,714** | ops/s | C EVP 微基准，含上下文初始化 | `_build/bench_pqc.c` | 12-18 |
| `pqc-ml-kem-512-decap` | ML-KEM-512 解封装（Decaps） | **17,709** | ops/s | C EVP 微基准，含上下文初始化 | `_build/bench_pqc.c` | 12-18 |
| `pqc-ml-kem-768-keygen` | ML-KEM-768 密钥生成 | **13,850.4** | ops/s | C EVP 微基准，含上下文初始化 | `_build/bench_pqc.c` | 12-18 |
| `pqc-ml-kem-768-encap` | ML-KEM-768 封装（Encaps） | **19,698** | ops/s | C EVP 微基准，含上下文初始化 | `_build/bench_pqc.c` | 12-18 |
| `pqc-ml-kem-768-decap` | ML-KEM-768 解封装（Decaps） | **12,291.9** | ops/s | C EVP 微基准，含上下文初始化 | `_build/bench_pqc.c` | 12-18 |
| `pqc-ml-kem-1024-keygen` | ML-KEM-1024 密钥生成 | **9,615.4** | ops/s | C EVP 微基准，含上下文初始化 | `_build/bench_pqc.c` | 12-18 |
| `pqc-ml-kem-1024-encap` | ML-KEM-1024 封装（Encaps） | **13,085.8** | ops/s | C EVP 微基准，含上下文初始化 | `_build/bench_pqc.c` | 12-18 |
| `pqc-ml-kem-1024-decap` | ML-KEM-1024 解封装（Decaps） | **9,116** | ops/s | C EVP 微基准，含上下文初始化 | `_build/bench_pqc.c` | 12-18 |

### 3.7 PQC 签名（ML-DSA / SLH-DSA）（18 条）

| ID | 指标 | 值 | 单位 | 口径 / 说明 | 方法 | 日期 |
|:--|:--|--:|:--|:--|:--|:--|
| `pqc-ml-dsa-44-keygen` | ML-DSA-44 密钥生成 | **5,967.3** | ops/s | C EVP 微基准，含上下文初始化 | `_build/bench_pqc.c` | 12-18 |
| `pqc-ml-dsa-44-sign` | ML-DSA-44 签名 | **1,186.6** | ops/s | C EVP 微基准，含上下文初始化 | `_build/bench_pqc.c` | 12-18 |
| `pqc-ml-dsa-44-verify` | ML-DSA-44 验签 | **5,247.1** | ops/s | C EVP 微基准，含上下文初始化 | `_build/bench_pqc.c` | 12-18 |
| `pqc-ml-dsa-65-keygen` | ML-DSA-65 密钥生成 | **4,004.2** | ops/s | C EVP 微基准，含上下文初始化 | `_build/bench_pqc.c` | 12-18 |
| `pqc-ml-dsa-65-sign` | ML-DSA-65 签名 | **723.2** | ops/s | C EVP 微基准，含上下文初始化 | `_build/bench_pqc.c` | 12-18 |
| `pqc-ml-dsa-65-verify` | ML-DSA-65 验签 | **3,620.2** | ops/s | C EVP 微基准，含上下文初始化 | `_build/bench_pqc.c` | 12-18 |
| `pqc-ml-dsa-87-keygen` | ML-DSA-87 密钥生成 | **2,621.8** | ops/s | C EVP 微基准，含上下文初始化 | `_build/bench_pqc.c` | 12-18 |
| `pqc-ml-dsa-87-sign` | ML-DSA-87 签名 | **631.5** | ops/s | C EVP 微基准，含上下文初始化 | `_build/bench_pqc.c` | 12-18 |
| `pqc-ml-dsa-87-verify` | ML-DSA-87 验签 | **2,471** | ops/s | C EVP 微基准，含上下文初始化 | `_build/bench_pqc.c` | 12-18 |
| `pqc-slh-dsa-sha2-128s-keygen` | SLH-DSA-SHA2-128s 密钥生成 | **15** | ops/s | C EVP 微基准，含上下文初始化 | `_build/bench_pqc.c` | 12-18 |
| `pqc-slh-dsa-sha2-128s-sign` | SLH-DSA-SHA2-128s 签名 | **1.9** | ops/s | C EVP 微基准，含上下文初始化 | `_build/bench_pqc.c` | 12-18 |
| `pqc-slh-dsa-sha2-128s-verify` | SLH-DSA-SHA2-128s 验签 | **2,133.7** | ops/s | C EVP 微基准，含上下文初始化 | `_build/bench_pqc.c` | 12-18 |
| `pqc-slh-dsa-sha2-128f-keygen` | SLH-DSA-SHA2-128f 密钥生成 | **994.4** | ops/s | C EVP 微基准，含上下文初始化 | `_build/bench_pqc.c` | 12-18 |
| `pqc-slh-dsa-sha2-128f-sign` | SLH-DSA-SHA2-128f 签名 | **41** | ops/s | C EVP 微基准，含上下文初始化 | `_build/bench_pqc.c` | 12-18 |
| `pqc-slh-dsa-sha2-128f-verify` | SLH-DSA-SHA2-128f 验签 | **637.8** | ops/s | C EVP 微基准，含上下文初始化 | `_build/bench_pqc.c` | 12-18 |
| `pqc-slh-dsa-sha2-256s-keygen` | SLH-DSA-SHA2-256s 密钥生成 | **16** | ops/s | C EVP 微基准，含上下文初始化 | `_build/bench_pqc.c` | 12-18 |
| `pqc-slh-dsa-sha2-256s-sign` | SLH-DSA-SHA2-256s 签名 | **1** | ops/s | C EVP 微基准，含上下文初始化 | `_build/bench_pqc.c` | 12-18 |
| `pqc-slh-dsa-sha2-256s-verify` | SLH-DSA-SHA2-256s 验签 | **820.3** | ops/s | C EVP 微基准，含上下文初始化 | `_build/bench_pqc.c` | 12-18 |

### 3.8 证书字节（自签 DER）（4 条）

| ID | 指标 | 值 | 单位 | 口径 / 说明 | 方法 | 日期 |
|:--|:--|--:|:--|:--|:--|:--|
| `cert-rsa-2048` | RSA-2048 自签证书 DER 字节 | **787** | B | CN=example.test，自签；公钥 DER 294 B | `openssl req -x509 / x509 -outform der` | 12-18 |
| `cert-p-256` | P-256 自签证书 DER 字节 | **391** | B | CN=example.test，自签；公钥 DER 91 B | `openssl req -x509 / x509 -outform der` | 12-18 |
| `cert-ed25519` | Ed25519 自签证书 DER 字节 | **326** | B | CN=example.test，自签；公钥 DER 44 B | `openssl req -x509 / x509 -outform der` | 12-18 |
| `cert-ml-dsa-44` | ML-DSA-44 自签证书 DER 字节 | **3,987** | B | CN=example.test，自签；公钥 DER 1334 B | `openssl req -x509 / x509 -outform der` | 12-18 |


## 复现命令

```bash
# 环境指纹（任何数字之前先记录这三行）
openssl version -a | head -3
uname -mrs
sysctl -n machdep.cpu.brand_string

# 传统公钥算法：签名、验签、密钥协商（每个约 3 秒；结果取相对绝对值的 ops/s）
openssl speed -seconds 3 rsa2048 rsa3072 rsa4096
openssl speed -seconds 3 ecdsap256 ecdsap384 ed25519 ed448
openssl speed -seconds 3 ecdhx25519 ecdhp256 ecdhp384 ecdhx448

# 对称与哈希（-evp 走 EVP 接口，AES-GCM 以 16 KB 块为准）
openssl speed -seconds 3 -evp aes-128-gcm -evp aes-256-gcm -evp chacha20-poly1305
openssl speed -seconds 3 -evp sha256 -evp sha512 -evp sha3-256 -evp blake2s256 -evp sha1

# PQC：确认本机库支持的算法名（openssl speed 不支持它们）
openssl list -kem-algorithms | grep -i -E "ml-kem|mlkem"
openssl list -signature-algorithms | grep -i -E "ml-dsa|slh-dsa"

# 编译并运行 PQC 微基准（见 _build/bench_pqc.c）
clang -O2 -I/usr/local/opt/openssl@3/include -L/usr/local/opt/openssl@3/lib \
  -lcrypto -Wl,-rpath,/usr/local/opt/openssl@3/lib \
  docs/crypto/_build/bench_pqc.c -o docs/crypto/_build/bench_pqc
docs/crypto/_build/bench_pqc

# KDF 与口令派生耗时（n=3 取中位数；scrypt N=2^17 需显式调大 maxmem）
python3 - <<'PY'
import time, hashlib, statistics, os
def med(fn, n=3):
    ts=[]
    for _ in range(n):
        t=time.perf_counter(); fn(); ts.append((time.perf_counter()-t)*1000)
    return round(statistics.median(ts),1)
pw, salt = b"correct horse battery staple", os.urandom(16)
print("pbkdf2 600k ms", med(lambda: hashlib.pbkdf2_hmac("sha256", pw, salt, 600000, 32)))
for logn in (15, 17):  # N=2^15 与 N=2^17；N=2^17 需显式调大 maxmem
    n = 2**logn
    print(f"scrypt N=2^{logn} ms", med(lambda: hashlib.scrypt(pw, salt=salt, n=n, r=8, p=1, dklen=32,
                                                          maxmem=256*1024*1024)))
PY

# 证书字节（自签最短可用证书，DER）
openssl genpkey -algorithm ML-DSA-44 -out /tmp/mldsa44.key
openssl req -new -x509 -key /tmp/mldsa44.key -subj "/CN=example.test" -days 30 -out /tmp/mldsa44.pem
openssl x509 -in /tmp/mldsa44.pem -outform der | wc -c
```

## 读数陷阱

| 陷阱 | 具体表现 | 正确做法 |
|:--|:--|:--|
| bit 与 byte 混用 | 把 ML-KEM-768 公钥「1,184 B」写成 1,184 bit；实际 9,472 bit | 算法参数表里的 n、k 是位数/系数数，传输尺寸统一用字节并注明 B |
| GB/s 与 GiB/s | 5.04 GB/s 被写成 5.04 GiB/s（实际 4.69 GiB/s） | 本系列统一十进制 GB/s；看别处数字先确认口径 |
| 忽略机器与版本 | 「Ed25519 比 ECDSA 快」的教科书结论在本机 OpenSSL 3.5.2 上反转（P-256 签名 31,358 vs Ed25519 18,918） | 任何「谁更快」都必须绑定机器 + 版本 + 单线程条件；换实现要重测 |
| 把微基准当 `speed` | PQC 的 1,187 ops/s 含 EVP 上下文创建；与 RSA 的 1,411 ops/s 不同测法 | 跨算法比较按量级理解；要严格对比必须同框架重测 |
| 微基准状态复用 | 复用同一个 `EVP_MD_CTX` 做 ML-DSA 会报 `provider signature failure`；SLH-DSA 签名缓冲区小于 17,088 B 直接失败 | 每轮重建上下文；缓冲区按上限准备（SLH-DSA-128s 签名 7,856 B，但实现要求更大临时区） |
| KEM 长度重置 | 每轮把 `ctlen/slen` 清零会报 `output buffer too small` | 每轮用局部变量复制已查询的长度，解密后再重置 |
| scrypt 内存上限 | `hashlib.scrypt` 默认 maxmem 不足，N=2¹⁷ 报 `memory limit exceeded` | 显式传 `maxmem=256*1024*1024` 并在文中注明内存口径 |
| 把单线程当生产 | 5.04 GB/s 是单核单线程；生产 TLS 终止通常 8–32 核并带 AES-NI | 面板数字只作相对比较；容量规划另做并压测 |
| 为非本机数字背书 | 「全 PQC 链 +15–17 KB、慢约 15%」不是本机测的 | 台账只收本机数据；外部数字正文标注来源与「公开报道口径」 |

## 历史值变更与未入账清单

| 日期 | 条目 | 变更 | 原因 |
|:--|:--|:--|:--|
| 2026-12-05 | 18 条传统算法（RSA / ECDSA / EdDSA / AEAD / 哈希） | 首次建档 | 初版 4 页的实测数字统一录入，建立「页面数字 = 台账」规则 |
| 2026-12-18 | 35 条（ECDH、密钥生成、HMAC、HKDF、口令 KDF、PQC KEM/签名、证书字节） | 新增 | 补齐 03–17 卷所需实测；原 compare 页只有选型表与估算，无这些数据 |
| 2026-12-18 | `aead-aes128gcm` 5.04 GB/s | 复测一致，口径固定为「十进制 GB/s、16 KB 块」 | 避免与 GiB/s 混读；非数值变更 |
| 2026-12-18 | 「PQC 迁移代价」相关估算（+15–17 KB、慢 15%） | 不录入台账 | 非本机测量，属公开报道口径；仅在 17 卷作为外部数据标注引用 |

成功录入台账的 73 条之外，以下数字在全系列出现但**明确不是本机实测**，读到时应按「估算 / 外部口径」对待：

- **全 PQC 链路 +15–17 KB、握手慢约 15%**（第 16、17 卷）：来自业界公开报告，对应 3 级 ML-DSA-65 证书链；本机只实测了单张自签证书字节。
- **各配置握手总字节（1.6 / 3.8 / 13.2 KB）**（第 17 卷图 3）：按本机证书实测 + TLS 1.3 编码规则估算，未做真实网络抓包。
- **IR 8547 时间表（2030/2035）与联邦截止日（2030-12-31 / 2031-12-31）**（第 06、16、17 卷）：规范与政策日期，非实测。
- **公钥/密文/签名尺寸**（第 01、02、16 卷）：来自 FIPS 203/204/205 与 RFC 规范定义的固定值，不是测量值。
- **CVSS、事故金额、事件数量**（第 10、13、14 卷）：公开报道口径，正文已逐条标注。

---

<div class="lede">
<div class="lh">下一卷 · 附录 B 选型速查卡</div>
<p>看完全部台账与推导之后，最后一页只留结论：12 个算法的全景对照、11 行场景处方、一份「什么时候不要用密码学」的反向清单，以及一张选型决策树。</p>
</div>
