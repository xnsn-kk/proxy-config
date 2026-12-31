# Surge Mac 6.13 · 独立候选

iPhone 继续用原 Shadowrocket 文件。此目录的默认值只适用于 Mac 新配置，优先于旧文档。公开 [Surge.conf](Surge.conf) 不含节点。只在设备上的新副本中添加节点，保留正在用的配置。

## 设计与上游取舍

2026-12-31 抽查各默认分支最近五次提交、配置和规则。星数取 GitHub 页面约数，日期为最新提交日期。

| 项目与快照 | 星数 / 日期 | 许可与采用范围 |
| --- | --- | --- |
| [blankmagic](https://github.com/blankmagic/Surge/tree/d4ee07c) | 470 / 12-30 | CC BY-NC-SA 4.0。参考订阅分区与 LAN 分层。近期更新国内规则，保留英文边界思路，舍弃重写和面板。 |
| [SukkaW](https://github.com/SukkaW/Surge/tree/00fe0f8) | 4.9k / 12-30 | 国内 CDN 持续修订。引用下列 AGPL-3.0 成品，区分域名与 IP。不叠加已被 domestic 覆盖的 CDN 表，不用合并多平台的 stream、AI 或广告表。 |
| [Rabbit-Spec](https://github.com/Rabbit-Spec/Surge/tree/efc5131) | 3.9k / 12-31 | 连续日更。参考 Lite 分类，未见明确仓库许可。Lite-CN 的 GlobalMedia 链接以 `ttps://` 开头，不接入。 |
| [Aegis](https://github.com/Thoseyearsbrian/Aegis/tree/a013570) | 176 / 12-28 | Apache-2.0。参考服务与安全规则拆分。OpenAI 表近期加入 JustOne，还含 Anthropic，会覆盖独立出口。 |
| [iFaNGMiNGi](https://github.com/iFaNGMiNGi/Surge-Config/tree/786ae34) | 0 / 12-25 | 样本历史短，近期侧重图标。参考 Mac 独立入口、YouTube 先于 Google。未见明确许可，不复制文件。 |
| [Yixuling](https://github.com/Yixuling/surge-rulekit/tree/c8cccd2) | 6 / 12-27 | 近期调整 Claude 和模板。参考私有片段隔离、地区边界。不引入生成器与脚本，未见明确许可。 |

保留根目录 [rules](../rules/README.md) 的 overrides、custom、managed 分工。只复用已公开的三份 AI 条件和现有检查函数，不复用 Shadowrocket 专属参数、整份 DNS 配置或含宽泛后缀的 Steam 表。少量 Mac 例外直接写入 [Rule]。有独立列表或经审查的模块时再建 surge/rules、surge/modules。广告、追踪及隐私拦截等误杀与登录回归确认后再评估，当前无 MITM、脚本、重写。

## 覆盖与优先级

| 类别 | 处理方式 |
| --- | --- |
| AI | Gemini、Claude、Grok、Muse 分组，默认美国节点。按 [Meta 产品页](https://ai.meta.com/muse/) 与 [Muse 官网](https://muse.ai/) 识别 muse.ai 及子域（含 applink），不扩大到 meta.com 或其他同名工具。ChatGPT / OpenAI 共用 OpenAI。GitHub Copilot、Microsoft Copilot、Perplexity 专属入口归其他 AI。 |
| 流媒体 | Netflix、Disney+、HBO / Max、Bahamut、YouTube 各自默认香港节点。Spotify 归音乐。出口不保证地区解锁。 |
| Apple | App Store、Music、iCloud、TV 归 Apple。国区及国内更新优先直连。Intelligence 与中继共用的主机不单独划区。 |
| Google / Microsoft | Search、Gmail、Play、Drive 归 Google。Office、OneDrive 归 Microsoft。专属 AI、YouTube、Xbox 先匹配。 |
| 通讯 | Telegram 单组，X、Instagram、Facebook、TikTok、Discord、Reddit、WhatsApp、Signal、LINE 共用社交。 |
| 开发、云盘 | GitHub、GitLab、Docker、npm、PyPI、VS Code 归开发。Dropbox 归云盘，其他云盘随平台。 |
| 游戏 | Steam、Epic、PlayStation、Xbox、Nintendo 归游戏。国区 Steam 下载例外优先。 |
| 支付、购物 | PayPal、Amazon、eBay 归购物，国内支付、银行、政务、国内 CDN、常用应用优先直连。 |
| 下载、更新 | 国内已知镜像及 CDN 先直连，其他未匹配的中国 IP 直连，剩余大文件域名归下载。平台专属规则先于通用下载。 |

九项以外的服务组第一项均为通用，地区待确认。仅按主机和 IP 分流，覆盖主入口及常见资源。共享登录随所属平台，普通 x.com 不跟 Grok，api.github.com 不跟 Copilot。不整体接管 Akamai、AWS、CloudFront、通用遥测或 Google 登录。googlevideo.com 随 YouTube，嵌入播放也受影响。国内规则可先命中部分 Apple、Office 更新。以首条命中为准，LAN 和 Telegram 网段使用 no-resolve，末段 GEOIP 可触发系统 DNS。系统解析可能受当前网络影响，未强制 DoH 或修改系统设置。

## 使用与回滚

1. 从审核过的提交下载 Surge.conf，作为新配置导入，保留旧配置。先在副本的 [Proxy] 中添加自己的代理。若使用 Surge 格式订阅，在本地“通用”组追加 `policy-path`，不要把订阅填进仓库。其他组通过 [include-other-group](https://manual.nssurge.com/policy-groups/policy-including.html) 递归取候选，外部订阅放在无关组里不会被自动收集。
2. **先在通用、美国节点、香港节点各选一个有效节点**，使用高级组时也要选。普通地区池包含该区全部候选，高级池另需高级、高級、VIP 或 Premium。通用池先排除通知。无历史或已选节点消失时，[手选组](https://manual.nssurge.com/policy-groups/select.html) 取首项 REJECT，避免悄悄换区。已有节点掉线也需手切。名字不能证明真实出口，带多个地区标签的中转需自行核对。
3. 在规则模式核对实际选择、远程资源、登录、播放、下载与 DNS。失败立即切回原配置。无需重启 Surge、开启增强模式或安装证书。

### 远程更新

规则集按 86400 秒设定更新间隔。配置本身可用 [Mac 链接配置](https://manual.nssurge.com/profile/format.html) 同步。先核对目标提交的 Raw 正文与本地文件一致，再在独立本地配置的 [Rule] 下用 `#!include` 加空格和该 Raw URL 替换整段规则。节点在本地 [Proxy] 时，[Proxy Group] 也可同样链接。若在通用组写了订阅，则保留整个 [Proxy Group] 在本地，升级时同步核对组名。不要远程覆盖 [Proxy]。固定提交便于回退，跟踪分支会接收后续变更，草稿阶段不跟踪 main。

| 依赖 | 审核依据与恢复 |
| --- | --- |
| [自有 AI](../rules/README.md) | 2026-12-07 的 Gemini、Claude、Grok 共 20 条，main 直接引用。v2fly 部分见 [MIT](../rules/LICENSE-v2fly)。失效时可在本地副本改用对应已核验的本地列表。 |
| [Sukka 原生表](https://github.com/SukkaW/Surge#条款和协议) | AGPL-3.0，仅引用。2026-12-30 domestic 933 条，12-17 Telegram 域名 14 条及网段 13 条。国内表含少量 UA 和通配符。大文件表含 r2.dev 等共享托管域，改用少量明确下载域。 |
| 内联条件 | 2026-12-31 对照 [v2fly](https://github.com/v2fly/domain-list-community/tree/47dcab5ee1862c9ac8c0599be2135e2412baef93/data)（MIT）及 [BAMGrid 主机归属](https://www.netify.ai/resources/domains/bamgrid.com)。只取 Disney 专属主机，避开 ESPN 和 Hulu。 |

上游异常时停止更新，切回已验证的配置与可用规则。若上游停更，在副本里先以精确域名替代，保留 LAN、国内例外与 GEOIP，复审许可及冲突后再切换来源。回退配置提交不会固定外部列表内容。

## 验证与自动化

从仓库根目录运行以下命令。PR 现有单元测试会自动发现 Surge 用例，联网检查另行运行。域名样例按先后匹配，未模拟 UA、真实 DNS、IP 定位或登录。

```sh
python3 -B -m unittest discover -s scripts
python3 -B scripts/check_surge.py --check-remote
/Applications/Surge.app/Contents/Applications/surge-cli --check "$PWD/surge/Surge.conf"
```

实测 Mac 6.13.1 (13110)，Controller 47。Codex 识别的 surge Skill 与应用内置文件一致。[CLI](https://manual.nssurge.com/tools/cli.html) 离线检查无需切换配置。沙箱外只读验证了 status、dump policy、profile section list/get 和 log memory。切换后用 rule explain 查看实际路径，日志只留设备。当前未配置 HTTP API。[原生 MCP](https://manual.nssurge.com/tools/http-api.html) 支持 Mac 6.11+，须另启 HTTP API 和 MCP，具备写权限。本次不改运行配置。后续只考虑回环监听、专用密钥和本机凭据存储。
