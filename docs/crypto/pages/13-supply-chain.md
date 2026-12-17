# 供应链签名：代码、制品与 SBOM

> 一次入侵能扩散成全网事故，靠的是「信任链」：CI 拉取的依赖、构建出的二进制、推送的镜像、部署时的 Helm Chart、运行时加载的更新包。供应链安全的密码学目标只有一个——让每一个制品都能回答「这是谁在什么条件下构建的、内容有没有被换过」，并且验证发生在**部署之前**。

<div class="lede">
<div class="lh">本卷速览</div>
<p>三个层次：<strong>来源签名</strong>（commit 与制品由谁签：cosign/Sigstore、GPG、仓库签名）、<strong>构建证明</strong>（SLSA Provenance 记录 builder、源码 commit、构建参数）、<strong>更新框架</strong>（TUF 用多角色密钥与阈值防冻结/回滚/替换攻击）。SBOM 是制品清单而非安全证明，但必须与制品一起签名、一起校验。</p>
<p>关键边界：<strong>签名证明「谁签的」，不证明「代码没后门」</strong>。SolarWinds 2020 是合法构建系统被入侵后签出带后门更新；xz-utils 2024 是维护者本人签名发布了有问题的 tarball。防线只能是：短寿命身份 + 透明日志 + 可复现构建 + 最小权限。</p>
</div>

:::stats
Sigstore 签名身份 | OIDC 短期证书 | 绑定工作负载身份，默认分钟级有效期
透明日志 | Rekor（Merkle 树） | 签名入公开可验证日志，发现抵赖/伪造
TUF 角色 | root/targets/snapshot/timestamp | 各角色独立密钥与阈值，防回滚与冻结
SLSA | L1–L4 | 从构建脚本化到可复现、双人审批构建平台
SBOM 标准 | SPDX 2.3 / CycloneDX 1.5 | 组件清单，需与制品一起签名
:::

## 从 commit 到运行：签名链与验证点

<figure>
<svg viewBox="0 0 700 258" role="img" aria-label="供应链签名链与验证点">
  <g font-size="9.1">
    <!-- 阶段 -->
    <g>
      <rect x="10" y="34" width="112" height="58" rx="6" fill="#faf8f5" stroke="#e4e0da"/>
      <text x="66" y="52" text-anchor="middle" fill="#454240" font-weight="650">源码 commit</text>
      <text x="66" y="67" text-anchor="middle" fill="#7b7671" font-size="8">签名 commit / tag</text>
      <text x="66" y="80" text-anchor="middle" fill="#7b7671" font-size="8">GPG / SSH / Sigstore gitsign</text>

      <rect x="132" y="34" width="112" height="58" rx="6" fill="#e8f2f3" stroke="#c8e0e2"/>
      <text x="188" y="52" text-anchor="middle" fill="#16636e" font-weight="650">构建</text>
      <text x="188" y="67" text-anchor="middle" fill="#55757a" font-size="8">SLSA provenance</text>
      <text x="188" y="80" text-anchor="middle" fill="#55757a" font-size="8">in-toto 证明签名</text>

      <rect x="254" y="34" width="112" height="58" rx="6" fill="#f1edf9" stroke="#d9cff0"/>
      <text x="310" y="52" text-anchor="middle" fill="#5b3fa8" font-weight="650">制品 / 镜像</text>
      <text x="310" y="67" text-anchor="middle" fill="#6e6480" font-size="8">cosign / notation</text>
      <text x="310" y="80" text-anchor="middle" fill="#6e6480" font-size="8">SBOM + 签名</text>

      <rect x="376" y="34" width="112" height="58" rx="6" fill="#e9f3ee" stroke="#cbe3d7"/>
      <text x="432" y="52" text-anchor="middle" fill="#1f6b4f" font-weight="650">仓库 / 分发</text>
      <text x="432" y="67" text-anchor="middle" fill="#4d6058" font-size="8">签名入 Rekor 日志</text>
      <text x="432" y="80" text-anchor="middle" fill="#4d6058" font-size="8">TUF 更新元数据</text>

      <rect x="498" y="34" width="90" height="58" rx="6" fill="#faf8f5" stroke="#e4e0da"/>
      <text x="543" y="52" text-anchor="middle" fill="#454240" font-weight="650">部署准入</text>
      <text x="543" y="67" text-anchor="middle" fill="#7b7671" font-size="8">admission policy</text>
      <text x="543" y="80" text-anchor="middle" fill="#7b7671" font-size="8">验签 + 验身份 + 验证明</text>

      <rect x="598" y="34" width="92" height="58" rx="6" fill="#fff" stroke="#e4e0da"/>
      <text x="644" y="52" text-anchor="middle" fill="#454240" font-weight="650">运行时</text>
      <text x="644" y="67" text-anchor="middle" fill="#7b7671" font-size="8">镜像摘要锁定</text>
      <text x="644" y="80" text-anchor="middle" fill="#7b7671" font-size="8">不拉 latest</text>
    </g>

    <g stroke="#8f8899" marker-end="url(#ar)">
      <path d="M122 63 L130 63"/><path d="M244 63 L252 63"/><path d="M366 63 L374 63"/><path d="M488 63 L496 63"/><path d="M588 63 L596 63"/>
    </g>

    <!-- 验证层 -->
    <rect x="10" y="112" width="680" height="54" rx="6" fill="#fbeee8" stroke="#f0d8cc"/>
    <text x="24" y="130" font-size="8.8" font-weight="650" fill="#a8431f">验证发生在三个闸口（缺任一，签名只是装饰）</text>
    <text x="24" y="146" font-size="8.4" fill="#7d5340">① CI：拉依赖锁文件 + 验证签名（禁止裸 `curl | bash`）　② 准入控制：只放行「身份匹配 + 证明匹配 + 日志可查」的镜像</text>
    <text x="24" y="160" font-size="8.4" fill="#7d5340">③ 运行：按 digest 启动、周期性校验签名；构建机与部署环境使用不同身份（最小权限），部署身份不能反向改构建身份</text>

    <!-- 边界 -->
    <text x="10" y="190" font-size="9" fill="#454240" font-weight="600">签名能证明什么、不能证明什么</text>
    <text x="10" y="208" font-size="8.6" fill="#7b7671">能证明：某个身份对某个 digest 的制品做出了声明；该声明进入透明日志可被审计；内容被改动则验签失败。</text>
    <text x="10" y="224" font-size="8.6" fill="#a8431f">不能证明：签名者可信 / 代码无后门 / 构建过程未被入侵 / 制品与源码一致。所以还要 SLSA 证明 + 可复现构建 + 双人审批。</text>
    <text x="10" y="246" font-size="8.4" fill="#9a948d">案例：SolarWinds 2020（构建系统被入侵，合法签名了带后门的更新）、xz-utils 2024（维护者签名发布了含后门的 tarball）——两次都通过了「合法签名」。</text>
  </g>
</svg>
<figcaption>图 1　供应链签名链。每个箭头左侧的签名只解决「谁」，部署准入处的策略还要解决「凭什么信」：身份匹配（哪个仓库、哪个分支、哪个工作流）+ 证明匹配（由谁构建、源码在哪）+ 透明日志可查。</figcaption>
</figure>

## Sigstore：无密钥签名与透明日志

**为什么需要新方案**：传统 GPG 签名的密钥管理难（轮换、吊销、私钥泄露），开发者要么不签，要么把私钥放在 CI 里。Sigstore 用三层解决：

<figure>
<svg viewBox="0 0 700 278" role="img" aria-label="Sigstore 签名与验证流程">
  <g font-size="9.1">
    <!-- 签名 -->
    <text x="14" y="18" font-size="9.5" font-weight="650" fill="#16636e">签名（CI 中自动发生）</text>
    <rect x="14" y="28" width="120" height="46" rx="5" fill="#e8f2f3" stroke="#c8e0e2"/>
    <text x="74" y="46" text-anchor="middle" fill="#16636e" font-weight="600">工作负载身份</text>
    <text x="74" y="60" text-anchor="middle" fill="#55757a" font-size="8">GitHub OIDC token</text>
    <path d="M134 51 L156 51" stroke="#8f8899" marker-end="url(#ar)"/>
    <rect x="158" y="28" width="120" height="46" rx="5" fill="#5b3fa8"/>
    <text x="218" y="45" text-anchor="middle" fill="#fff" font-weight="600">Fulcio</text>
    <text x="218" y="58" text-anchor="middle" fill="#d8cdf0" font-size="7.8">校验 OIDC → 签短期证书</text>
    <text x="218" y="69" text-anchor="middle" fill="#d8cdf0" font-size="7.4">绑定仓库/分支/工作流</text>
    <path d="M278 51 L300 51" stroke="#8f8899" marker-end="url(#ar)"/>
    <rect x="302" y="28" width="120" height="46" rx="5" fill="#e8f2f3" stroke="#c8e0e2"/>
    <text x="362" y="45" text-anchor="middle" fill="#16636e" font-weight="600">cosign 签名</text>
    <text x="362" y="58" text-anchor="middle" fill="#55757a" font-size="7.8">临时私钥签名制品 digest</text>
    <text x="362" y="69" text-anchor="middle" fill="#55757a" font-size="7.4">私钥用完即弃</text>
    <path d="M422 51 L444 51" stroke="#8f8899" marker-end="url(#ar)"/>
    <rect x="446" y="28" width="114" height="46" rx="5" fill="#1f6b4f"/>
    <text x="503" y="45" text-anchor="middle" fill="#fff" font-weight="600">Rekor 透明日志</text>
    <text x="503" y="58" text-anchor="middle" fill="#cfe6da" font-size="7.8">签名 + 证书写入</text>
    <text x="503" y="69" text-anchor="middle" fill="#cfe6da" font-size="7.4">Merkle 树、可公开审计</text>
    <!-- 提示 -->
    <text x="570" y="46" font-size="8" fill="#7b7671">验证时用 OIDC 身份</text>
    <text x="570" y="58" font-size="8" fill="#7b7671">（仓库 + 分支 + workflow）</text>
    <text x="570" y="70" font-size="8" fill="#7b7671">替代长期公钥</text>

    <!-- 验证 -->
    <line x1="14" y1="94" x2="686" y2="94" stroke="#efece7"/>
    <text x="14" y="114" font-size="9.5" font-weight="650" fill="#1f6b4f">验证（准入控制/部署前）</text>
    <rect x="14" y="126" width="158" height="48" rx="5" fill="#faf8f5" stroke="#e4e0da"/>
    <text x="93" y="146" text-anchor="middle" fill="#454240">取镜像 digest</text>
    <text x="93" y="160" text-anchor="middle" fill="#7b7671" font-size="8">不是 tag，是内容哈希</text>
    <path d="M172 150 L194 150" stroke="#8f8899" marker-end="url(#ar)"/>
    <rect x="196" y="126" width="160" height="48" rx="5" fill="#faf8f5" stroke="#e4e0da"/>
    <text x="276" y="146" text-anchor="middle" fill="#454240">取签名/证书/日志条目</text>
    <text x="276" y="160" text-anchor="middle" fill="#7b7671" font-size="8">离线或在线均可</text>
    <path d="M356 150 L378 150" stroke="#8f8899" marker-end="url(#ar)"/>
    <rect x="380" y="126" width="150" height="48" rx="5" fill="#e8f2f3" stroke="#c8e0e2"/>
    <text x="455" y="146" text-anchor="middle" fill="#16636e">验链 + 验日志 + 验身份</text>
    <text x="455" y="160" text-anchor="middle" fill="#55757a" font-size="8">SCT/日志签名、证书时效</text>
    <path d="M530 150 L552 150" stroke="#8f8899" marker-end="url(#ar)"/>
    <rect x="554" y="126" width="132" height="48" rx="5" fill="#e9f3ee" stroke="#cbe3d7"/>
    <text x="620" y="146" text-anchor="middle" fill="#1f6b4f" font-weight="600">比对策略</text>
    <text x="620" y="160" text-anchor="middle" fill="#4d6058" font-size="8">允许的 repo/workflow</text>
    <line x1="554" y1="174" x2="680" y2="180" stroke="#a8431f" stroke-dasharray="2 2"/>

    <!-- 策略示例 -->
    <rect x="14" y="196" width="672" height="68" rx="5" fill="#1f1d22"/>
    <text x="28" y="216" font-size="8.8" fill="#e8e3f0" font-family="monospace">cosign verify ghcr.io/acme/api@sha256:… \</text>
    <text x="28" y="232" font-size="8.8" fill="#e8e3f0" font-family="monospace">  --certificate-identity-regexp '^https://github.com/acme/api/.github/workflows/release.yml@refs/tags/v.*' \</text>
    <text x="28" y="248" font-size="8.8" fill="#e8e3f0" font-family="monospace">  --certificate-oidc-issuer https://token.actions.githubusercontent.com</text>
    <text x="490" y="256" font-size="8" fill="#9a948d">（身份还是策略配置，校验失败即拒绝部署）</text>
  </g>
</svg>
<figcaption>图 2　Sigstore 的签名与验证。Fulcio 把 OIDC 身份换成短期证书（绑定仓库/分支/工作流），cosign 用临时私钥签名制品 digest，Rekor 把签名记入公开 Merkle 日志；验证端不是「信任某个公钥」，而是「这条签名是否来自允许的仓库与发布流水线、是否已被公开记录」。</figcaption>
</figure>

- **Fulcio**：OIDC 身份 → 短期 X.509 证书（分钟级），身份信息写在 SAN 扩展里（如 `https://github.com/org/repo/.github/workflows/release.yml@refs/tags/v1.2.3`）。
- **Rekor**：签名 + 证书入可验证透明日志（Merkle 树），任何人对日志做一致性审计；日志本身也要被多方监控。
- **cosign**：对容器镜像 digest、blob、证明（attestation）签名；keyless 模式依赖 Fulcio/Rekor，key-pair 模式自管密钥（不推荐长期密钥）。
- **policy-controller / Kyverno 等准入控制**：只允许通过验签与身份策略的镜像进入集群；**按 digest 部署**，禁止 `latest`。
- **SLSA（Supply-chain Levels for Software Artifacts）**：等级 1 = 构建脚本化；2 = 托管构建 + 生成 provenance；3 = 构建平台隔离、不可篡改 + provenance 绑定；4 = 可复现构建 + 双人审批。provenance 是「 builder、源码、参数、环境」的签名声明（in-toto attestation 格式），在准入时核对。

## TUF：专门防「更新包被换掉」

TUF（The Update Framework，很多包管理器与系统更新的底座）把更新元数据拆成四个角色，各自独立密钥、可设阈值，并用**过期时间**对抗冻结：

<figure>
<svg viewBox="0 0 700 252" role="img" aria-label="TUF 角色与密钥">
  <g font-size="9.1">
    <!-- 角色框 -->
    <rect x="14" y="34" width="150" height="74" rx="6" fill="#5b3fa8"/>
    <text x="89" y="54" text-anchor="middle" fill="#fff" font-weight="650">root</text>
    <text x="89" y="69" text-anchor="middle" fill="#d8cdf0" font-size="8">最高信任根：定义其他角色</text>
    <text x="89" y="82" text-anchor="middle" fill="#d8cdf0" font-size="8">的密钥与阈值；离线保管</text>
    <text x="89" y="98" text-anchor="middle" fill="#b9a9e6" font-size="7.8">轮换：旧 root 签新 root</text>

    <rect x="184" y="34" width="150" height="74" rx="6" fill="#f1edf9" stroke="#d9cff0"/>
    <text x="259" y="54" text-anchor="middle" fill="#5b3fa8" font-weight="650">targets</text>
    <text x="259" y="69" text-anchor="middle" fill="#6e6480" font-size="8">签「文件 → 哈希/长度」清单</text>
    <text x="259" y="82" text-anchor="middle" fill="#6e6480" font-size="8">可委派（delegation）给子角色</text>
    <text x="259" y="98" text-anchor="middle" fill="#7b7671" font-size="7.8">通常离线阈值签名</text>

    <rect x="354" y="34" width="150" height="74" rx="6" fill="#e8f2f3" stroke="#c8e0e2"/>
    <text x="429" y="54" text-anchor="middle" fill="#16636e" font-weight="650">snapshot</text>
    <text x="429" y="69" text-anchor="middle" fill="#55757a" font-size="8">锁定本次 targets 元数据</text>
    <text x="429" y="82" text-anchor="middle" fill="#55757a" font-size="8">的版本号与哈希</text>
    <text x="429" y="98" text-anchor="middle" fill="#7b7671" font-size="7.8">半在线密钥</text>

    <rect x="524" y="34" width="162" height="74" rx="6" fill="#e9f3ee" stroke="#cbe3d7"/>
    <text x="605" y="54" text-anchor="middle" fill="#1f6b4f" font-weight="650">timestamp</text>
    <text x="605" y="69" text-anchor="middle" fill="#4d6058" font-size="8">签当前 snapshot 的哈希</text>
    <text x="605" y="82" text-anchor="middle" fill="#4d6058" font-size="8">短有效期（小时/天）</text>
    <text x="605" y="98" text-anchor="middle" fill="#7b7671" font-size="7.8">在线密钥（最易被攻破）</text>

    <!-- 连接 -->
    <path d="M164 60 L182 60" stroke="#8f8899" marker-end="url(#ar)"/>
    <path d="M334 60 L352 60" stroke="#8f8899" marker-end="url(#ar)"/>
    <path d="M504 60 L522 60" stroke="#8f8899" marker-end="url(#ar)"/>

    <!-- 攻击防护 -->
    <rect x="14" y="126" width="672" height="112" rx="6" fill="#faf8f5" stroke="#e4e0da"/>
    <text x="28" y="146" font-size="9" font-weight="650" fill="#454240">四个角色分别挡住什么</text>
    <text x="28" y="164" font-size="8.6" fill="#7b7671">· 替换/回滚到旧版本：timestamp + snapshot 的版本号单调 + 过期时间；攻击者拿旧清单回放 → 客户端发现版本回落而拒绝。</text>
    <text x="28" y="182" font-size="8.6" fill="#7b7671">· 冻结（不更新）：timestamp 有效期短，客户端定期检查过期并报错，攻击者无法长期隐身。</text>
    <text x="28" y="200" font-size="8.6" fill="#7b7671">· 单钥泄露：root 与 targets 支持阈值多签；root 轮换由旧 root 签新 root，泄露后可经多签换钥并恢复信任。</text>
    <text x="28" y="218" font-size="8.6" fill="#a8431f">· 边界：TUF 保护更新链路，不保护「作者主动发坏包」（xz 2024 的 tarball 由维护者合法签名发布）；仍需可复现构建与人工关注。</text>
    <text x="28" y="234" font-size="8.6" fill="#9a948d">工程：root 密钥离线保管（至少 2 人、阈值 ≥2）；timestamp 在线签名密钥单独托管；客户端强制校验过期并禁止忽略签名错误。</text>
  </g>
</svg>
<figcaption>图 3　TUF 的四个角色。核心洞察是：把「体现时性的元数据」（timestamp/snapshot）与「体现稳定性的元数据」（root/targets）用不同密钥、不同在线状态保护。在线密钥泄露不会让攻击者签发任意包，只能短暂干扰更新。</figcaption>
</figure>

## SBOM：清点，然后签名

- **格式**：SPDX（Linux Foundation 生态，ISO/IEC 5962）与 CycloneDX（OWASP 生态，偏安全用例）；至少列出组件、版本、许可证、依赖关系、来源。
- **生成时机**：构建时生成（而非事后扫描），与制品绑定（attestation，如 `cosign attest --type cyclonedx`）；准入时验证「SBOM 签名者 == 制品构建者」。
- **钩子**：漏洞响应（Log4Shell 2021 类事件）按照 SBOM 分钟级定位受影响制品；许可证合规；供应链尽职调查（监管要求逐国不同）。
- **局限**：SBOM 只清点、不保证完整或正确；动态加载的依赖/运行时拉取的脚本可能缺席；没有漏洞情报与策略，SBOM 只是文档。

## 真实案例

| 事件 | 发生了什么 | 密码学哪里失守 | 启示 |
|:--|:--|:--|:--|
| SolarWinds Orion（2020） | 攻击者入侵构建系统，向更新注入后门，更新包由 Orion 官方签名 | 签名合法、构建环境已被控 | 签名只证明「谁签」；要 SLSA 认证构建、双人审批、哈希审计 |
| Codecov bash uploader（2021） | 官方脚本被改，从 CI 环境窃取环境变量 | 分发脚本无内置签名校验、`curl | bash` | 制品与脚本要验 digest；禁止裸下载执行；CI 密钥最小权限 |
| xz-utils（CVE-2024-3094） | 长期社工维护者身份，在 tarball 里植入后门 | 发布包由维护者合法签名 | 分发产物要可复现（git 源码与 tarball 不一致）；关注换维护者 |
| npm event-stream（2018） | 恶意依赖注入，目标是特定钱包库 | 依赖无终审、无供应商信誉约束 | 锁定依赖版本 + 依赖目录审计 + 私服代理 |
| 包管理器/更新框架 | 中间人、镜像站被投毒 | 无 TUF 元数据则回滚/冻结攻击可行 | 更新通道用 TUF 或等价多层签名 |

## 工程清单

:::cards
镜像按 digest 固定 | 部署与回滚只引用 `@sha256:…`；`latest` 标签禁止；准入控制只放行验签通过的镜像。
用 keyless 起步 | CI 内 cosign keyless + Rekor；验证策略写死「允许的 repo / 分支 / workflow」与 OIDC issuer，而不是「任何有签名的镜像」。
provenance 必产 | 构建生成 SLSA provenance 并签名、附 SBOM；准入同时验「制品签名 + provenance 身份 + SBOM」。
构建身份最小权限 | 构建流水线的签名身份只能签产物，不能改代码仓库/密钥；OIDC 子集必须精确到分支/tag/环境。
更新框架 | 自研更新器不要自己发明签名方案；用 TUF（或 OS/包管理器的等价机制），root 离线阈值保管、timestamp 短有效期。
依赖治理 | 锁文件入库；私服代理；禁止直接执行远程脚本；关注维护者变更与新版本异常（版本号跳变、混淆代码、构建脚本改动）。
DMCA/审计 | 透明日志留存、SBOM 归档；每季度演练一次「制品被篡改/签名身份伪造」的检测。
真实边界 | 签名不能代替代码审计与可复现构建；对高危项目坚持多源构建比对。
:::

## 结论

1. 供应链安全是链式问题：commit 签名、构建 provenance、制品签名、仓库透明日志、部署准入，每一环的缺失都会让其他环节失效。
2. Sigstore keyless 把「管理长期密钥」变成「验证 OIDC 身份 + 透明日志」，降低了签名门槛；TUF 用多角色阈值与过期时间防回滚与冻结；二者解决的是「谁、哪次、有没有被替换」，不是「代码是否安全」。
3. 真实事故（SolarWinds 2020、xz 2024）都拥有合法签名；必须叠加 SLSA provenance、可复现构建与最小权限，并把验证放在部署前而非事后审计。

**边界**：本卷不包含实测数据；Sigstore/TUF/SLSA 的描述基于公开规范与项目文档，组件行为与默认策略随版本变化，上线前以所用版本的官方文档复核；事件归因与细节以官方公告/安全公告为准。

---

<div class="lede">
<div class="lh">下一卷 · 14 密码学事故档案</div>
<p>把前面各卷散落的案例收拢到一张按「被破坏的不变量」分类的档案里，提炼所有事故的共性，并给出每条不变量对应的工程控制。</p>
</div>
