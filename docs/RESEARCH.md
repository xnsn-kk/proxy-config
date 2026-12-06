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

## 个性化规则复核

2026-12-07（北京时间），以 `main` 的 `8aa2be7e8f9e9dd75ce8c6a0aef5bcf7716e515c` 为基线，生产配置 blob 为 `a416e63a8ad37bdbbea84afcf10d7d8fbfdaa952`。地区筛选已通过 PR #13 合入，复核时无开放 PR。[基线提交](https://github.com/xnsn-kk/proxy-config/commit/8aa2be7e8f9e9dd75ce8c6a0aef5bcf7716e515c) · [PR #13](https://github.com/xnsn-kk/proxy-config/pull/13)

### 来源和正文

| 项目 | 本轮实查 | 采用情况 |
| --- | --- | --- |
| blackmatrix7/ios_rule_script | 仓库归档，最后推送为北京时间 2026-10-28。25 个现有 Shadowrocket 列表经 GitHub GET 取回完整正文，均通过对应格式验证。Gemini 和 Claude 专属列表头部时间都为 2025-06-06。Gemini 含 `apis.google.com`、Colab 和开发者资料关键词，Claude 含公用 Fathom CDN 且缺 `claude.com`，未找到 Grok 专属列表。 | 保留 25 个现有引用，内容陈旧与可用性分开观察。沿用 GPL-2.0 上游直引。 [目录](https://github.com/blackmatrix7/ios_rule_script/tree/master/rule/Shadowrocket) · [许可证](https://github.com/blackmatrix7/ios_rule_script/blob/master/LICENSE) |
| Loyalsoldier/surge-rules | `release` 内容于北京时间 2026-12-06 更新，GPL-3.0。实取 `direct.txt` 是供 Surge 的纯域名类列表，覆盖广泛，直接替换现有 ChinaMax 会改变匹配集合。 | 作为来源备选，现有分流继续沿用 ChinaMax。 [发布提交](https://github.com/Loyalsoldier/surge-rules/commit/cff0e3c741cf8a50407a213984fffedd6ff24db8) · [README](https://github.com/Loyalsoldier/surge-rules) |
| ACL4SSR/ACL4SSR | 默认分支于北京时间 2026-12-04 更新，CC BY-SA 4.0。实取 `Clash/Ruleset/SteamCN.list` 有 17 条，较原有四条国区例外覆盖更广；该仓库含多种客户端格式。 | 保留现有 Steam 国区条件，逐列表核验格式及涵盖范围后可作候选。 [对照提交](https://github.com/ACL4SSR/ACL4SSR/tree/c3df0d4673d8adf41aa911174332814b9dc73464) |
| poohyeban/shadowrocket-rules | 北京时间 2026-12-06 有更新，MIT，提供 Shadowrocket 原生 Claude 文件。实取原文包含共享 Datadog 接收端点及 Claude IP 段，其域名子集也保留遥测主机。 | 参考 Claude 域名范围。保留范围更窄的自有文件，避免共享遥测接管与新 IP 解析行为。 [对照提交](https://github.com/poohyeban/shadowrocket-rules/tree/4d4650a1b81c07c03b2a0868c91c830be25c15fa) |
| marcuccilli/gary、cathy | 两仓库在北京时间 2026-12-06 有推送。GitHub GET 返回 352 条和 208 条有效类型规则；元数据未提供许可标识。 | 保留原地址和顺序，27 个重叠条件都指向 IPTV。 [Gary](https://github.com/marcuccilli/gary) · [Cathy](https://github.com/marcuccilli/cathy) |

25 个 blackmatrix7 列表的有效条数：Telegram 40、OpenAI 35、Apple 43、Apple_Domain 1,559、Microsoft 671、YouTube 190、Netflix 1,157、Disney 173、HBO 49、Bahamut 8、BiliBili 127、Emby 51、Google 698、PayPal 248、TikTok 35、Twitter 33、Instagram 4、Facebook 570、Discord 29、Steam 69、Spotify 30、Lan 142、ChinaMax 12,686、ChinaMax_Domain 110,427、Download 7。Apple 和 ChinaMax 各一个 `DOMAIN-SET`，其他为 `RULE-SET`。

逐列表规范化检查均未发现内部重复。把纯域名表的前置点转成后缀条件后，候选 35 个列表中有 103 种完全相同的条件分布在两个以上列表里。较大的基线交集包括 BiliBili 与 ChinaMax 域名表 46 条、两份 IPTV 27 条、YouTube 与 Google 3 条。还看到 Disney 与 HBO、YouTube 与 Bahamut、Apple 与 Microsoft 等交叉条件，沿用原顺序处理。Microsoft Store 国区和 Grok 各有一条有意优先覆盖各自通用上游的相同条件。跨表后缀、关键词、URL 与 IP 的交叠范围大于完全相同条件，实际编译及运行时顺序另作真机核对。

### 命中和边界

以下结果来自公开列表和候选配置的域名文本比对。按行展开 8 份自有列表并略去三个新 AI 规则后，旧、新两版匹配条件及目标集合相同。首段个人规则只在互不重叠的条件间调整位置，其余旧规则的展开顺序相同。本轮迁移了 13 条公开例外，已在基线中的一条本地式 Emby 主机名仍在原区块。

| 请求样本 | 旧规则 | 候选规则 |
| --- | --- | --- |
| Gemini Web、`generativelanguage.googleapis.com`、AI Studio | Google | Gemini |
| `accounts.google.com`、`apis.google.com`、`www.gstatic.com` | Google | Google |
| `proactivebackend-pa.googleapis.com` | Google | Google，现有公开命中资料主要来自 Android，iOS 归属待确认 |
| `claude.ai`、`platform.claude.com`、`api.anthropic.com` | PROXY | Claude |
| `cdn.usefathom.com`、`chatgpt.com` | PROXY、OpenAI | PROXY、OpenAI |
| `grok.com`、`grok.x.com`、`api.x.ai` | Twitter、Twitter、PROXY | Grok |
| `x.com`、`api.x.com`、`pbs.twimg.com` | Twitter | Twitter |
| 迅雷、Steam 国区样本、Microsoft Store 国区 | DIRECT | DIRECT |
| `qbittorrent.org`、`repo.steamstatic.com`、`assets1.xboxlive.com` | Download、Steam、Microsoft | Download、Steam、Microsoft |

ChinaMax 域名表仍有 20 个条目对应 Download 的域名条件，国内已知样本继续优先走直连。通用下载、Steam 海外以及 Xbox 继续使用各自策略。按域名文本分析，`assets1.xboxlive.cn` 也命中靠前的 Microsoft 后缀或关键词。Download 的 Xbox URL-REGEX、`GEOIP,CN,DIRECT` 对域名请求的实际优先级和缓存行为需用无 MITM 的真机配置验证。现有 Download 默认直连，仍可在组内手选代理。

### 两个 Copilot

- **GitHub Copilot（#10）**：独立 API 可覆盖 `*.githubcopilot.com`、`copilot-proxy.githubusercontent.com`、`origin-tracker.githubusercontent.com` 等明确主机，实际还受 IDE、计划与功能影响。`github.com/login/*`、`github.com/copilot/*`、`api.github.com/copilot_internal/*` 的宿主由普通 GitHub 功能共用，主机名规则无法区分 URL 路径。避免尝试整个 `githubusercontent.com` 或 GitHub 关键词，以免影响 Raw、Git clone、npm 等。比对的 Copilot API、通用 GitHub API 和 Raw 主机新旧均走 PROXY。 [GitHub 官方清单](https://docs.github.com/en/copilot/reference/copilot-allowlist-reference)
- **Microsoft Copilot（#11）**：可评估消费版 `copilot.com` 和旧入口 `copilot.microsoft.com`，以及 Microsoft 365 入口 `copilot.cloud.microsoft`。共享 Microsoft 登录、Graph、Bing 和 `cloud.microsoft` 的其他服务需随原有策略。blackmatrix7 的 Copilot 列表包含 `chatgpt.com`、`openai.com`、Bing 和第三方公共端点，不能作为独立分流直接使用。比对的 `copilot.com` 新旧均走 PROXY，另两个入口和共用认证样本均走 Microsoft。 [消费版入口](https://copilot.microsoft.com/) · [Microsoft 官方网络要求](https://learn.microsoft.com/en-us/microsoft-365/copilot/microsoft-365-copilot-minimum-requirements)

两个 Copilot 均只完成域名可行性评估。登录和共享域的实机命中待复核。Muse 产品身份与调用主机仍未确认。
