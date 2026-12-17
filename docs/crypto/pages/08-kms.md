# 密钥管理与信封加密

> TLS 保护线缆上的数据，落盘的静态数据只能靠自己的密钥体系。直接拿一把对称密钥加密所有数据，密钥和密文放一起等于没加密；放进配置文件或 KMS 环境变量又怕泄露。业界标准答案是信封加密（envelope encryption）：数据密钥（DEK）加密数据，密钥加密密钥（KEK）加密 DEK，KEK 永远留在 KMS/HSM 里。

<div class="lede">
<div class="lh">本卷速览</div>
<p>信封加密的核心是分层：<strong>DEK 随数据存、以密文形式存在；KEK 在 KMS/HSM 内、不可导出；根密钥在硬件里</strong>。写入时向 KMS 要一个数据密钥（GenerateDataKey），用 DEK 本地加密，把密文 DEK 与密文数据一起存；读取时用 KMS 解开 DEK，再本地解密。每次 KMS 调用增加 5–20 ms 延迟，所以有「每个对象一次 KMS 调用」的配额与成本问题（S3 Bucket Keys 等优化可把调用量降 99%）。</p>
<p>轮换分两条路：<strong>换 KEK 只需重包 DEK（重包，不动数据）；换 DEK 需要重加密数据</strong>（可在线懒迁移，靠密文里带密钥版本路由）。销毁同理：删除 KEK 即 crypto-shredding，一次性让所有旧密文不可恢复，但误删不可逆——KMS 的待删除窗口是最后的保险。</p>
</div>

:::stats
层级 | 根 / KEK / DEK | 根在 HSM；KEK 在 KMS 不可导出；DEK 以密文随数据存
数据加密 | AES-256-GCM 4.45 GB/s | 本机实测；DEK 本地加解密，不拖慢 KMS
轮换 | 重包 vs 重加密 | 换 KEK 只重包 DEK（毫秒级）；换 DEK 需重加密数据
销毁 | Crypto-shredding | 删 KEK 即令全部密文失效；KMS 待删除窗口 7–30 天
:::

## 密钥层级：为什么需要三层

<figure>
<svg viewBox="0 0 700 268" role="img" aria-label="密钥层级与信任边界">
  <g font-size="9.6">
    <!-- HSM 边界 -->
    <rect x="24" y="26" width="652" height="96" rx="8" fill="#f1edf9" stroke="#d9cff0"/>
    <text x="38" y="44" font-size="9.4" font-weight="650" fill="#5b3fa8">KMS / HSM 边界（FIPS 140-3 Level 3，密钥不可导出）</text>

    <rect x="44" y="58" width="150" height="48" rx="6" fill="#5b3fa8"/>
    <text x="119" y="77" text-anchor="middle" fill="#fff" font-weight="650">根密钥（Root）</text>
    <text x="119" y="92" text-anchor="middle" fill="#d8cdf0" font-size="8.2">HSM 内生成，永不离开</text>
    <path d="M194 82 L226 82" stroke="#8f8899" marker-end="url(#ar)"/>
    <text x="210" y="76" text-anchor="middle" font-size="7.8" fill="#7b7671">封装</text>

    <rect x="228" y="58" width="176" height="48" rx="6" fill="#fff" stroke="#c9b8ea"/>
    <text x="316" y="77" text-anchor="middle" fill="#5b3fa8" font-weight="650">KEK（按租户/用途）</text>
    <text x="316" y="92" text-anchor="middle" fill="#7b7671" font-size="8.2">KMS 托管 · 可轮换 · 策略控制</text>
    <path d="M404 82 L436 82" stroke="#8f8899" marker-end="url(#ar)"/>
    <text x="420" y="76" text-anchor="middle" font-size="7.8" fill="#7b7671">Encrypt</text>

    <rect x="438" y="58" width="218" height="48" rx="6" fill="#fbeee8" stroke="#f0d8cc"/>
    <text x="547" y="77" text-anchor="middle" fill="#a8431f" font-weight="650">KMS 签发 / 解开的 DEK</text>
    <text x="547" y="92" text-anchor="middle" fill="#7d5340" font-size="8.2">仅在使用瞬间存在于应用内存</text>

    <!-- 应用边界 -->
    <line x1="24" y1="140" x2="676" y2="140" stroke="#d9d4ce" stroke-dasharray="4 3"/>
    <text x="38" y="158" font-size="9.2" fill="#7b7671">应用 / 存储层</text>

    <rect x="44" y="172" width="240" height="58" rx="6" fill="#e8f2f3" stroke="#c8e0e2"/>
    <text x="164" y="194" text-anchor="middle" fill="#16636e" font-weight="650">数据 + 密文 DEK + 密钥版本</text>
    <text x="164" y="211" text-anchor="middle" fill="#55757a" font-size="8.4">DEK 密文 40 B（AES-KW）随记录存；不存明文 DEK</text>

    <rect x="306" y="172" width="170" height="58" rx="6" fill="#eaf0f8" stroke="#ccd9ea"/>
    <text x="391" y="194" text-anchor="middle" fill="#2c4a72" font-weight="650">本地 DEK 内存</text>
    <text x="391" y="211" text-anchor="middle" fill="#5b6f8c" font-size="8.4">用完即弃（zeroize）</text>

    <rect x="498" y="172" width="178" height="58" rx="6" fill="#e9f3ee" stroke="#cbe3d7"/>
    <text x="587" y="194" text-anchor="middle" fill="#1f6b4f" font-weight="650">AES-256-GCM 密文</text>
    <text x="587" y="211" text-anchor="middle" fill="#5e7068" font-size="8.4">本机 4.45 GB/s（16 KB 块）</text>

    <text x="24" y="254" font-size="9" fill="#7b7671">三层分界：根/KEK 永不出 HSM；DEK 只在内存中出现；落盘的只有「密文 + 密文 DEK + 密钥版本」。任何一层密钥泄露，损失都被限制在可控范围。</text>
  </g>
</svg>
<figcaption>图 1　信封加密的密钥层级。关键隔离是：KEK 不离开 KMS，DEK 明文只在使用瞬间驻留应用内存；被拖库的攻击者只能拿到密文与密文 DEK，拿不到任何可直接解密的东西。</figcaption>
</figure>

为什么不能只有两层（KEK 直接加密数据）？

- <tspan font-weight="650" fill="#454240">每次加密都要调 KMS</tspan>：大文件/大吞吐场景直接把 KMS 打成瓶颈，配额与延迟都不允许。
- <tspan font-weight="650" fill="#454240">KMS 只该做小数据加解密</tspan>：KMS 的 Encrypt API 有 4 KB 上限；DEK 封装只有 32 字节左右的密钥材料，正好。
- <tspan font-weight="650" fill="#454240">KEK 数量可控</tspan>：按租户/用途划分 KEK，而不是给每个对象一把 KEK；DEK 可以每个对象一把（或按时间窗口批量复用），生命周期短、泄露面小。

## 写入与读取：两条路径

<figure>
<svg viewBox="0 0 700 292" role="img" aria-label="信封加密写入与读取流程">
  <g font-size="9.3">
    <!-- 写 -->
    <text x="14" y="18" font-size="9.5" font-weight="650" fill="#16636e">写入（Encrypt）</text>
    <g>
      <rect x="14" y="30" width="92" height="46" rx="5" fill="#e8f2f3" stroke="#c8e0e2"/>
      <text x="60" y="49" text-anchor="middle" fill="#16636e" font-weight="600">明文</text>
      <text x="60" y="64" text-anchor="middle" fill="#55757a" font-size="8">+ AAD</text>
      <path d="M106 53 L134 53" stroke="#8f8899" marker-end="url(#ar)"/>
      <rect x="136" y="30" width="146" height="46" rx="5" fill="#e9f3ee" stroke="#cbe3d7"/>
      <text x="209" y="49" text-anchor="middle" fill="#1f6b4f" font-weight="600">AES-GCM(DEK, nonce)</text>
      <text x="209" y="64" text-anchor="middle" fill="#5e7068" font-size="8">本地 CPU，毫秒级</text>
      <path d="M282 53 L310 53" stroke="#8f8899" marker-end="url(#ar)"/>
      <rect x="312" y="30" width="170" height="46" rx="5" fill="#fff" stroke="#e4e0da"/>
      <text x="397" y="49" text-anchor="middle" fill="#454240" font-weight="600">密文 + 认证标签</text>
      <text x="397" y="64" text-anchor="middle" fill="#7b7671" font-size="8">与密文 DEK、版本、元数据同存</text>
    </g>

    <text x="14" y="98" font-size="8.6" fill="#7b7671">同时：</text>
    <rect x="14" y="106" width="170" height="42" rx="5" fill="#f1edf9" stroke="#d9cff0"/>
    <text x="99" y="124" text-anchor="middle" fill="#5b3fa8" font-weight="600">GenerateDataKey(KEK)</text>
    <text x="99" y="139" text-anchor="middle" fill="#7b7671" font-size="8">KMS 返回明文 DEK + 密文 DEK</text>
    <path d="M184 127 L212 127" stroke="#8f8899" marker-end="url(#ar)"/>
    <text x="224" y="124" font-size="8.6" fill="#454240">明文 DEK 进内存用于加密；密文 DEK 入库；明文 DEK 用完清零。</text>
    <text x="224" y="139" font-size="8.2" fill="#9a948d">（一次 KMS 调用换一个对象/一批对象；S3 Bucket Keys 等把按对象调用降为按桶周期调用。）</text>

    <line x1="14" y1="166" x2="686" y2="166" stroke="#efece7"/>

    <!-- 读 -->
    <text x="14" y="186" font-size="9.5" font-weight="650" fill="#5b3fa8">读取（Decrypt）</text>
    <g>
      <rect x="14" y="198" width="120" height="46" rx="5" fill="#fff" stroke="#e4e0da"/>
      <text x="74" y="217" text-anchor="middle" fill="#454240" font-weight="600">密文 DEK</text>
      <text x="74" y="232" text-anchor="middle" fill="#7b7671" font-size="8">+ 密钥版本</text>
      <path d="M134 221 L162 221" stroke="#8f8899" marker-end="url(#ar)"/>
      <rect x="164" y="198" width="130" height="46" rx="5" fill="#f1edf9" stroke="#d9cff0"/>
      <text x="229" y="217" text-anchor="middle" fill="#5b3fa8" font-weight="600">KMS Decrypt(KEK)</text>
      <text x="229" y="232" text-anchor="middle" fill="#7b7671" font-size="8">校验权限 + 解密</text>
      <path d="M294 221 L322 221" stroke="#8f8899" marker-end="url(#ar)"/>
      <rect x="324" y="198" width="130" height="46" rx="5" fill="#eaf0f8" stroke="#ccd9ea"/>
      <text x="389" y="217" text-anchor="middle" fill="#2c4a72" font-weight="600">明文 DEK（内存）</text>
      <text x="389" y="232" text-anchor="middle" fill="#5b6f8c" font-size="8">短暂存在，zeroize</text>
      <path d="M454 221 L482 221" stroke="#8f8899" marker-end="url(#ar)"/>
      <rect x="484" y="198" width="196" height="46" rx="5" fill="#e9f3ee" stroke="#cbe3d7"/>
      <text x="582" y="217" text-anchor="middle" fill="#1f6b4f" font-weight="600">AES-GCM 解密 + 验 AAD</text>
      <text x="582" y="232" text-anchor="middle" fill="#5e7068" font-size="8">验标签失败即拒绝，不返回明文</text>
    </g>

    <text x="14" y="270" font-size="9" fill="#7b7671">缩小 KMS 调用量：把「小文件逐条调 KMS」改成「每批/每对象一次 GenerateDataKey」或「KMS 密钥封装一批 DEK」；高并发读缓存 DEK 明文要注意权限与过期。</text>
    <text x="14" y="284" font-size="9" fill="#9a948d">KMS 典型延迟 5–20 ms/次（公网服务公开口径）；DEK 生效后数据通路不经过 KMS。</text>
  </g>
</svg>
<figcaption>图 2　信封加密的写入与读取。写入路径上只有一次 KMS 往返（GenerateDataKey），之后所有加密在本地完成；读取路径同样只解封 DEK，数据解密不触网。</figcaption>
</figure>

## 密钥封装：把 DEK 装进 KMS 的东西

| 方式 | 标准 | 密文膨胀 | 适用 | 注意 |
|:--|:--|:--|:--|:--|
| AES-KW | RFC 3394 | 32 B → 40 B（+8 B 完整性） | 封装 128/256-bit DEK | 固定 8 字节 IV，不用于普通数据加密 |
| AES-KWP | RFC 5649 | 变长，补零到 8 B 对齐 | 封装任意长度密钥材料 | 同 AES-KW，仅限密钥封装 |
| RSA-OAEP | RFC 8017 | 256 B（RSA-2048） | 没有 KMS 时的离线封装 | 被封装数据要小；RSA 密钥须 ≥2048（新系统 3072） |
| ML-KEM-768 | FIPS 203 | 密文 1,088 B + 共享密钥 32 B | 后量子迁移后的封装 | 共享密钥需再经 HKDF 派生 KEK（第 16 卷） |

工程上常见的做法是：<tspan font-weight="650" fill="#454240">KMS 的 Encrypt API 内部就是 AES-KW/专用封装</tspan>，直接调用即可；自建 KMS（Vault Transit、SoftHSM、PKCS#11）同样用 AES-KW 或 RSA-OAEP 封装 DEK。不要自己拼「AES-ECB 加密 DEK」——ECB 没有完整性保护，DEK 可被位翻转。

## 轮换：两条路径，别混

<figure>
<svg viewBox="0 0 700 244" role="img" aria-label="KEK 轮换与 DEK 轮换">
  <g font-size="9.2">
    <text x="14" y="18" font-size="9.5" font-weight="650" fill="#5b3fa8">路径 A｜轮换 KEK：只重包 DEK，不碰数据</text>
    <rect x="14" y="30" width="120" height="46" rx="5" fill="#f1edf9" stroke="#d9cff0"/>
    <text x="74" y="48" text-anchor="middle" fill="#5b3fa8" font-weight="600">KEK v1 → v2</text>
    <text x="74" y="63" text-anchor="middle" fill="#7b7671" font-size="8">KMS 生成新版本</text>
    <path d="M134 53 L162 53" stroke="#8f8899" marker-end="url(#ar)"/>
    <rect x="164" y="30" width="156" height="46" rx="5" fill="#fff" stroke="#e4e0da"/>
    <text x="242" y="48" text-anchor="middle" fill="#454240" font-weight="600">Decrypt(v1) → 明文 DEK</text>
    <text x="242" y="63" text-anchor="middle" fill="#7b7671" font-size="8">仅对密文 DEK 操作</text>
    <path d="M320 53 L348 53" stroke="#8f8899" marker-end="url(#ar)"/>
    <rect x="350" y="30" width="170" height="46" rx="5" fill="#e9f3ee" stroke="#cbe3d7"/>
    <text x="435" y="48" text-anchor="middle" fill="#1f6b4f" font-weight="600">Encrypt(v2) → 新密文 DEK</text>
    <text x="435" y="63" text-anchor="middle" fill="#5e7068" font-size="8">写回元数据；数据密文不变</text>

    <line x1="14" y1="96" x2="686" y2="96" stroke="#efece7"/>

    <text x="14" y="116" font-size="9.5" font-weight="650" fill="#a8431f">路径 B｜轮换 DEK：重加密数据（在线懒迁移）</text>
    <rect x="14" y="128" width="130" height="46" rx="5" fill="#fbeee8" stroke="#f0d8cc"/>
    <text x="79" y="146" text-anchor="middle" fill="#a8431f" font-weight="600">DEK v2 签发</text>
    <text x="79" y="161" text-anchor="middle" fill="#7d5340" font-size="8">同 KEK，新 DEK</text>
    <path d="M144 151 L172 151" stroke="#8f8899" marker-end="url(#ar)"/>
    <rect x="174" y="128" width="220" height="46" rx="5" fill="#fff" stroke="#e4e0da"/>
    <text x="284" y="146" text-anchor="middle" fill="#454240" font-weight="600">读旧记录(DEK v1) → 解密 → 用 v2 重加密</text>
    <text x="284" y="161" text-anchor="middle" fill="#7b7671" font-size="8">后台批量/双写；密文带 dekey 版本</text>
    <path d="M394 151 L422 151" stroke="#8f8899" marker-end="url(#ar)"/>
    <rect x="424" y="128" width="256" height="46" rx="5" fill="#eaf0f8" stroke="#ccd9ea"/>
    <text x="552" y="146" text-anchor="middle" fill="#2c4a72" font-weight="600">写完即删旧密文；未迁移的记录继续用 v1</text>
    <text x="552" y="161" text-anchor="middle" fill="#5b6f8c" font-size="8">旧 DEK 需保留到迁移完成；完成后删旧 DEK 密钥版本</text>

    <text x="14" y="198" font-size="9" fill="#7b7671">实际系统默认的「KMS 自动轮换」是路径 A：KMS 替换 KEK 的后端密钥材料，旧密文仍可解，但<tspan font-weight="650" fill="#454240">不改变 DEK</tspan>；数据密钥本身没有轮换。</text>
    <text x="14" y="214" font-size="9" fill="#7b7671">要限制单把 DEK 的加密量（GCM 上限 2³² 条或组织策略要求 90 天），必须走路径 B：让密文带 `dekey` 版本，读路径按版本路由、后台迁移。</text>
    <text x="14" y="232" font-size="9" fill="#9a948d">结论：换 KEK 是运维动作（秒级/无感）；换 DEK 是数据迁移项目（按 TB 计工期）。</text>
  </g>
</svg>
<figcaption>图 3　两种轮换。90% 的团队把「KMS 自动轮换」当成「数据密钥已轮换」——它只换了 KEK；真正限制单把 DEK 的数据量必须走路径 B，并且从第一天起就让密文里带密钥版本字段。</figcaption>
</figure>

## 销毁、备份与 HSM 的现实边界

- <tspan font-weight="650" fill="#454240">Crypto-shredding</tspan>：数据分散在备份、副本、冷存储里，逐一擦除不可行；删掉 KEK（或 KEK 的唯一副本）即可让所有相关密文同时失效。合规场景（GDPR 删除权）常用此路径，但必须确认没有备份的 KEK/DEK 明文。
- <tspan font-weight="650" fill="#454240">KMS 待删除窗口</tspan>：云 KMS 删除密钥默认 7–30 天并可配置，期间可撤销；误删密钥通常不可逆，<tspan font-weight="650" fill="#454240">删除 KEK 前先确认没有依赖它的冷数据</tspan>，并做双人审批。
- <tspan font-weight="650" fill="#454240">备份与恢复</tspan>：KMS/HSM 的密钥备份要用 M-of-N 门控（HSM backup 通常自带 quorum）；Shamir 秘密共享分片给不同人/不同保险柜，<tspan font-weight="650" fill="#454240">不是</tspan>日常加密方案（分片不能直接用于加解密）。
- <tspan font-weight="650" fill="#454240">HSM 的能力边界</tspan>：FIPS 140-3 Level 3 保证防篡改、密钥不可导出和身份认证；但 HSM 不帮你做「密钥该不该用」的授权决策，也不解决应用层权限过宽——大量事故是「应用有权限解密所有租户数据」。

## 多租户隔离

<figure>
<svg viewBox="0 0 700 252" role="img" aria-label="多租户密钥隔离">
  <g font-size="9.3">
    <rect x="14" y="24" width="320" height="102" rx="7" fill="#e9f3ee" stroke="#cbe3d7"/>
    <text x="28" y="42" font-size="9.4" font-weight="650" fill="#1f6b4f">正确：每租户独立 KEK + 最小权限策略</text>
    <rect x="28" y="54" width="86" height="54" rx="5" fill="#fff" stroke="#cbe3d7"/>
    <text x="71" y="76" text-anchor="middle" fill="#1f6b4f" font-weight="600">租户 A</text>
    <text x="71" y="90" text-anchor="middle" fill="#7b7671" font-size="8">KEK_A</text>
    <rect x="126" y="54" width="86" height="54" rx="5" fill="#fff" stroke="#cbe3d7"/>
    <text x="169" y="76" text-anchor="middle" fill="#1f6b4f" font-weight="600">租户 B</text>
    <text x="169" y="90" text-anchor="middle" fill="#7b7671" font-size="8">KEK_B</text>
    <rect x="224" y="54" width="96" height="54" rx="5" fill="#fff" stroke="#cbe3d7"/>
    <text x="272" y="76" text-anchor="middle" fill="#1f6b4f" font-weight="600">租户 C</text>
    <text x="272" y="90" text-anchor="middle" fill="#7b7671" font-size="8">KEK_C</text>

    <rect x="14" y="138" width="320" height="100" rx="7" fill="#fbeee8" stroke="#f0d8cc"/>
    <text x="28" y="156" font-size="9.4" font-weight="650" fill="#a8431f">错误：全租户共用一把 KEK，只靠应用过滤</text>
    <rect x="28" y="168" width="292" height="54" rx="5" fill="#fff" stroke="#f0d8cc"/>
    <text x="174" y="188" text-anchor="middle" fill="#a8431f" font-weight="600">共享 KEK</text>
    <text x="174" y="203" text-anchor="middle" fill="#7d5340" font-size="8">一次越权查询解密全部租户数据；单租户密钥泄露无法单独吊销</text>

    <rect x="352" y="24" width="328" height="214" rx="7" fill="#faf8f5" stroke="#e4e0da"/>
    <text x="366" y="44" font-size="9.4" font-weight="650" fill="#1c1b1a">配套控制（少一条都可能在审计时挂掉）</text>
    <text x="366" y="66" fill="#454240">① 每次加解密把 tenant_id 放进 AAD / EncryptionContext</text>
    <text x="366" y="86" fill="#454240">　 密文跨租户重放时因 AAD 不同直接解密失败</text>
    <text x="366" y="106" fill="#454240">② 密钥策略绑定 IAM 角色：应用只能调自己租户的 KEK</text>
    <text x="366" y="126" fill="#454240">③ 审计每次 KMS 调用（主体、密钥 ID、操作）</text>
    <text x="366" y="146" fill="#454240">④ 租户注销 = 删 KEK（crypto-shredding）+ 清除密文 DEK</text>
    <text x="366" y="166" fill="#454240">⑤ KMS 不可用时降级到本地缓存 DEK（带过期），避免全站不可写</text>
    <text x="366" y="186" fill="#454240">⑥ 跨区域复制 KEK（多区域密钥）供灾备；副本权限独立</text>
    <text x="366" y="206" fill="#454240">⑦ 每月跑一次「拿掉 KMS 权限后应用是否还能解密」的演练</text>
    <text x="366" y="226" fill="#9a948d" font-size="8.4">信托边界：KMS 信任根、应用角色、CI/CD、备份存储四者任一失守都等于密钥失守。</text>
  </g>
</svg>
<figcaption>图 4　多租户密钥隔离。密钥隔离本身就是授权边界：共享 KEK 时「有没有权限读别的租户数据」完全取决于应用代码里 WHERE 条件写没写对；每租户独立 KEK 则让越权在密码学层不可行。</figcaption>
</figure>

## 工程清单

:::cards
分层落地 | 数据密钥 DEK + 密钥加密密钥 KEK + HSM 根密钥；DEK 明文只在内存，落盘只存密文 DEK 与版本。
用标准封装 | AES-KW（RFC 3394）或 KMS Encrypt API；不要自写封装，不要用 ECB 加密 DEK。
预留版本字段 | 密文记录带 `key_id` 与 `dekey_id`，否则轮换/迁移必然停工。
换 KEK 走重包 | KEK 轮换只重包 DEK，不重加密数据；KMS 自动轮换只换 KEK 的后端材料，不等于 DEK 轮换。
DEK 限加密量 | 按 GCM 2³² 条或组织策略定期轮换 DEK；在线懒迁移、双写过渡、完成后删旧版本。
AAD 绑定租户 | tenant_id / resource_id / 版本号进 AAD 或 KMS EncryptionContext，防跨租户重放。
销毁先想清楚 | 删 KEK 前确认无冷备份或冷备份也删；双人审批；利用 KMS 待删除窗口。
HSM 不解决授权 | 权限最小化、审计、演练「无 KMS 权限时能否解密」；Shamir 只用于根密钥备份。
:::

## 结论

1. 静态数据加密的正确结构是三层：根密钥在 HSM、KEK 在 KMS 且不可导出、DEK 以密文随数据落盘。被拖库拿到的只有密文与密文 DEK。
2. 轮换有两条完全不同成本的路：换 KEK 是重包 DEK 的运维动作；换 DEK 是带版本路由的数据迁移工程。密文从第一天就要带密钥版本。
3. 隔离与销毁靠密钥而非代码：每租户独立 KEK + AAD 绑定租户 ID，让越权在密码学层不可行；删 KEK 即 crypto-shredding，但 KMS 待删除窗口是最后防线。

<tspan font-weight="650" fill="#454240">边界</tspan>：AES-256-GCM 4.45 GB/s、AES-128-GCM 5.04 GB/s 引自附录 A 台账（本机 OpenSSL 3.5.2 单线程，2026-12-05）；KMS 调用延迟 5–20 ms 与 S3 Bucket Keys 降本 99% 为公开服务口径，非本机实测；FIPS 140-3 Level 3 描述为 NIST 标准通用定义。密钥封装的密文字节（AES-KW +8 B）按 RFC 3394 定义。

---

<div class="lede">
<div class="lh">下一卷 · 09 口令、MFA 与 Passkey</div>
<p>系统里熵最低的秘密是人选的口令。下一卷讲清楚：为什么 Argon2id 之后还要防拖库、TOTP 的 30 秒窗口怎么实现、以及 Passkey/WebAuthn 为什么是唯一能扛钓鱼的因子。</p>
</div>
