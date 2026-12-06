# 上游来源与技术依据

审查日期为 2026-12-07（北京时间）。下表用 GitHub 公共仓库元数据、默认分支最后一笔提交、目录、README、许可文本和可见 Issue 核对。提交日期按北京时间转换。Star、fork 和反馈用于观察项目活动，兼容性由实际规则和设备验证决定。

## 六个参考项目

| 项目 | 最近维护与社区情况 | 许可、实际用途与限制 |
| --- | --- | --- |
| LOWERTOP/Shadowrocket | 2026-12-01，`57ef0b3`，5,645 stars、440 forks。DNS 描述和 Tailscale 冲突有公开反馈。 | README、根目录未见明确许可证。用于对照手选组、订阅筛选、规则优先级和 DNS。两套模板启用 IPv6、解析失败代理回退和 QUIC 控制，有组模板使用 600 秒地区测速。模板中的 MITM／重写示例不作为本项目方案。 [项目与对照提交](https://github.com/LOWERTOP/Shadowrocket/tree/57ef0b35d008f3560dc288f7766b7c2c3e7a5d2f) · [DNS 反馈](https://github.com/LOWERTOP/Shadowrocket/issues/26) |
| blackmatrix7/ios_rule_script | 2026-10-28，`0b6897d`，28,796 stars、4,168 forks。GitHub 标注 2026-11-28 归档，公开 Issue 入口已停用。历史索引显示 ChinaMax 误命中反馈，具体讨论链接未能复核。 | GPL-2.0，README 有使用及转载声明。保留为主要规则来源，当前 25 个引用的正文可用。适用性逐列表核对，归档和内容时效列入持续观察。 [对照提交](https://github.com/blackmatrix7/ios_rule_script/tree/0b6897dc17e0c513d25449c935a9694818e32f0c) · [许可证](https://github.com/blackmatrix7/ios_rule_script/blob/master/LICENSE) · [上游声明](https://github.com/blackmatrix7/ios_rule_script#特别声明) |
| Johnshall/Shadowrocket-ADBlock-Rules-Forever | `release` 最后 2026-12-06，`a8ef9ac`，32,666 stars、2,156 forks。可见 App 开屏漏拦截反馈。 | LICENSE 正文为 CC BY-SA 4.0。构建工作流从 `build` 拉源码，生成多款配置并放到 `release`。README 写北京时间 08:00，工作流快照的 `0 23 * * *` 为北京时间次日 07:00，实际推送时间以 Git 记录为准。适合研究规则转换和小范围广告样本，采用具体规则前再核对原规则许可及误杀。 [发布提交](https://github.com/Johnshall/Shadowrocket-ADBlock-Rules-Forever/tree/a8ef9ac089cecdfb38392fb25068b77605587480) · [许可证](https://github.com/Johnshall/Shadowrocket-ADBlock-Rules-Forever/blob/release/LICENSE) · [构建工作流](https://github.com/Johnshall/Shadowrocket-ADBlock-Rules-Forever/blob/release/.github/workflows/release.yml) · [漏拦截反馈](https://github.com/Johnshall/Shadowrocket-ADBlock-Rules-Forever/issues/656) |
| xchenliu/shadowrocket-config | 2026-02-16，`68dd030`，6 stars、0 forks。看到一条与 TikTok 有关的公开问题，AI 分流的用户反馈有限。 | 根目录只有 README 和配置，未见明确许可证。配置拆分 OpenAI API、Gemini、Claude 与 GitHub，另列 Microsoft Copilot 域名。用来比较分组思路，出口地区、规则覆盖和 DNS 设计需要独立核对。 [配置](https://github.com/xchenliu/shadowrocket-config/blob/68dd0309fbb295bba12ba447047a08653d2fa5ef/Shadowrocket.conf) · [公开问题](https://github.com/xchenliu/shadowrocket-config/issues/1) |
| DuskWander87/shadowrocket-config | 2026-11-29，`271b9fe`，140 stars、13 forks。公开 Issue 有小程序连接问题和 Claude 分流提案。 | 项目为 MIT，远程 ACL4SSR 引用另依上游许可。配置使用国内明文 DNS、IP 规则 `no-resolve`、`FINAL,PROXY,force-remote-dns`，关闭 IPv6 和私有 IP 应答。仅作为解析路径对照。`force-remote-dns` 双端支持、局域网和断网恢复待验证。 [配置](https://github.com/DuskWander87/shadowrocket-config/blob/271b9fe31248e64d7a73fb5c99f91ef739f74b4c/shadowrocket.conf) · [许可证](https://github.com/DuskWander87/shadowrocket-config/blob/main/LICENSE) · [小程序反馈](https://github.com/DuskWander87/shadowrocket-config/issues/6) · [Claude 提案](https://github.com/DuskWander87/shadowrocket-config/issues/5) |
| airportchat/airport_cn | 2024-04-25，`d0b43b8`，3 stars、0 forks，未见公开 Issue 反馈。最初网页读取不可用，改用 GitHub API 和固定提交的 Raw 文件核实。 | 根目录与 README 未见明确许可，模板再发布授权仍待确认。原模板含旧 GitHub 代理前缀、自动候选和混合 DNS，可用于追溯配置来源。 [项目和原模板](https://github.com/airportchat/airport_cn/tree/d0b43b895953359bde1410af95efce26d098ba6e/Shadowrocket配置) |

## 服务域名依据

| 服务 | 官方已核实样例 | 实际规则和候选边界 |
| --- | --- | --- |
| Gemini | 网页 `gemini.google.com` 与 Google 登录，Gemini API 使用 `generativelanguage.googleapis.com`。 [Gemini 登录帮助](https://support.google.com/gemini/answer/13278668) · [Gemini API](https://aistudio.google.com/docs/get-started) | Google 列表的 `google.com`、`googleapis.com`、`google.dev` 后缀和 `google` 关键词覆盖相关样例。单列阶段先对照网页、登录和 API，通用 `apis.google.com` 与宽泛关键词需要单独审视。 [Google](https://github.com/blackmatrix7/ios_rule_script/tree/master/rule/Shadowrocket/Google) · [Gemini](https://github.com/blackmatrix7/ios_rule_script/tree/master/rule/Shadowrocket/Gemini) |
| Claude | 官方资料列出 `claude.ai`、`api.anthropic.com`、`platform.claude.com` 等主机。 [Claude 网络控制](https://support.claude.com/en/articles/13065128-claude-in-chrome-admin-controls) | 上游 Claude 文件缺 `claude.com`，还带一个独立遥测主机。按使用的网页、API、桌面客户端逐项确认。 [Claude 规则](https://github.com/blackmatrix7/ios_rule_script/tree/master/rule/Shadowrocket/Claude) |
| GitHub 与 GitHub Copilot | 官方 GitHub `/meta` 提供通用服务域名，Copilot 清单包括 `*.githubcopilot.com`、`copilot-proxy.githubusercontent.com` 和 GitHub 认证/API 路径。 [GitHub 网络指南](https://docs.github.com/en/get-started/using-github/allowing-access-to-githubs-services-from-a-restricted-network) · [Copilot 允许清单](https://docs.github.com/en/copilot/reference/copilot-allowlist-reference) | 31 条 GitHub 列表同时含 Copilot、Raw、npm 和宽泛关键词。按客户端、订阅计划及实际依赖评估，主机名规则无法区分 `api.github.com` 上的不同路径。 [GitHub 规则](https://github.com/blackmatrix7/ios_rule_script/tree/master/rule/Shadowrocket/GitHub) |
| Microsoft Copilot | 消费版旧入口 `copilot.microsoft.com` 本次访问重定向到 `copilot.com`。Microsoft 365 Copilot Cowork 预览版的网络资料另列 `copilot.cloud.microsoft`、`login.microsoftonline.com` 和 `graph.microsoft.com`，此处仅作对应产品依据。 [消费版入口](https://copilot.microsoft.com/) · [Microsoft 365 网络端点](https://support.microsoft.com/en-us/microsoft-365-copilot/cowork-network-endpoints) | blackmatrix7 Copilot 规则含 Microsoft、Bing 和大量 OpenAI 条目，不能直接用作 IDE Copilot 的清单。其共享认证和 Office 主机需要按对应产品与真实命中确认。 [Copilot](https://github.com/blackmatrix7/ios_rule_script/tree/master/rule/Shadowrocket/Copilot) · [Microsoft](https://github.com/blackmatrix7/ios_rule_script/tree/master/rule/Shadowrocket/Microsoft) |

## 验证口径

- 远程列表使用配置里的原地址 GET，检查最终 HTTP 状态、UTF-8、大小及正文类型。附加候选列表也从 blackmatrix7 的 Shadowrocket 目录 GET。可用性和内容时效分别记录。
- 重叠检查用域名、后缀、关键词作文本匹配。对 `DOMAIN-SET` 中以点开头的条目按后缀对照。报告的 20 个 Download 重叠项是 ChinaMax 域名集的条目文本命中 Download 域名条件的计数。URL、IP、客户端编译及规则缓存需要另测。
- LOWERTOP 是社区手册。客户端版本说明参考 App Store。两端实际安装版本、设备缓存、`select` 和 `policy-select-name` 的有效性、DNS 路径及耗电仍待实测。[客户端版本说明](https://apps.apple.com/us/app/shadowrocket/id932747118)
