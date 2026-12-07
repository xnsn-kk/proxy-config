# 维护决策记录

## 2026-12-07 · 审查范围和发布职责

- **已确认** · 既有仓库是共享记录。用户和 ChatGPT 研究并确认需求，Codex 按 Issue 实现、验证和提 PR，用户决定合并、发布和更新设备。任务范围以仓库文档、Issue 和 PR 为准。[Issue #4](https://github.com/xnsn-kk/proxy-config/issues/4)
- **已确认** · Issue #4 只交付维护框架、只读检查和优化提案。未来涉及生产、设备或订阅的变更需用户另行确认。沿用既有 GitHub Raw 发布路径、个人例外和手选高级组，完整偏好见 [PREFERENCES.md](PREFERENCES.md)。
- **实施决策，待本 PR 审核** · 延用仓库已有 Python 检查器。PR 运行静态检查，独立工作流定期检查远程依赖并提供手动触发。连接不确定时发出告警，可确认的列表错误在远程工作流报失败。采用现有 GitHub Actions，发布由仓库所有者控制。[README](../README.md#开发检查)

## 2026-12-07 · 地区筛选与后续偏好

- **已确认，Issue #6 实施** · 五个地区的普通组和高级组都应精准识别地区别名并排除明确的流量、到期通知。保留既有手选及默认策略。用同步 `main` 的合成样例作对照，真机核对候选、空组和选中策略后由用户决定合并。[Issue #6](https://github.com/xnsn-kk/proxy-config/issues/6) · [地区筛选验收基准](ROADMAP.md#issue-6-地区筛选验收基准)
- **已确认，留待后续 Issue** · 国内下载优先直连。用户同意评估 Gemini、Claude、GitHub Copilot 和 Microsoft Copilot 的独立出口，各服务的分流范围、出口地区和默认节点由用户另行确认。[Issue #7](https://github.com/xnsn-kk/proxy-config/issues/7) · [Issue #8](https://github.com/xnsn-kk/proxy-config/issues/8) · [Issue #9](https://github.com/xnsn-kk/proxy-config/issues/9) · [Issue #10](https://github.com/xnsn-kk/proxy-config/issues/10) · [Issue #11](https://github.com/xnsn-kk/proxy-config/issues/11)

## 2026-12-07 · 个性化规则和默认出口

- **已确认** · Netflix、Disney、HBO、Bahamut 默认美国节点，YouTube 默认日本节点。Gemini 默认日本高级，Claude、Muse、Grok 默认美国高级。沿用原 OpenAI 默认选项，九项候选保持手选。
- **候选配置** · 用自有列表维护公开例外与专属 AI 域名。保留国内下载与通用服务原有优先关系。GitHub Copilot 和 Microsoft Copilot 只评估，不改变规则。Muse 身份与共享登录待确认。 [规则目录](../rules/README.md) · [来源与命中](RESEARCH.md#个性化规则复核)
- **发布决定** · 根据本轮授权集中在一个独立 PR。先静态与候选 Raw 验证，再由用户安排 iOS、macOS 实测及合并。 [Issue #12](https://github.com/xnsn-kk/proxy-config/issues/12)

## 2026-12-07 · 直连域名 DNS

- **已确认实施** · 为直连域名规则配置阿里 DoH。继续使用经代理的 Cloudflare DoH 进行通用 DNS 覆写和备用解析。使用国内 DoH 旨在缩短国内直连查询绕行，同时保留 DNS 传输加密。[PR #15 的跟进说明](https://github.com/xnsn-kk/proxy-config/pull/15) · [Issue #12](https://github.com/xnsn-kk/proxy-config/issues/12)
- **验收待完成** · 在 iOS 和 macOS 核对规则命中、解析端点、返回 IP 和实际加载速度，覆盖仅靠 GeoIP 判定的请求与阿里 DoH 失效后的恢复。[测试范围](../OPTIMIZATION.md#dnsipv6-和恢复)

## 待确认的生产决策

| 主题 | 待记录的用户决定 |
| --- | --- |
| 地区与默认 | 双端实际候选与历史选择是否符合预期，手选组是否需要另案评估按名称指定子组。 |
| 下载规则 | 现有规则是否已满足国内下载优先直连，哪些例外有日志证据。 |
| AI 和开发 | Muse 的产品标识，Gemini、Claude 和 Grok 的共享依赖，两个 Copilot 及通用 GitHub 是否需要独立分流及默认出口。 |
| DNS | 更偏重加密、局域网兼容还是切网恢复。是否保留系统回退，是否需要另测 IPv6。 |
| 订阅与测速 | 是否隔离主备来源、哪些普通服务可自动切换、允许多少探测开销。 |
| 广告与结构 | 是否维护小型白名单，何时迁移上游规则或拆分个人与通用规则。 |

把每次确认的日期、选择、适用范围、依据、验收和实施 Issue／PR 追加到本页，生效后同步 [个人分流偏好](PREFERENCES.md) 和 [变更记录](../CHANGELOG.md)。
