# Shadowrocket 个人配置

此仓库维护 iPhone 和 Mac 共用的分流配置。设备从 GitHub 的 `main` 更新 `xnsn 的 Shadowrocket配置.conf`。Issue 中确认的工作由独立分支和 Pull Request 交付，仓库所有者决定合并及发布时间。已获直推授权的日常维护按仓库规范执行。

## 导入和更新

1. 在 Shadowrocket 的「配置」页导出或复制一份当前配置，备份留在设备上。
2. 在「配置」页添加远程配置并粘贴以下地址。已有同源配置时可以沿用原条目。仍跟随旧模板地址时，添加此条目并在验证后切换。

   ~~~text
   https://raw.githubusercontent.com/xnsn-kk/proxy-config/refs/heads/main/xnsn%20%E7%9A%84%20Shadowrocket%E9%85%8D%E7%BD%AE.conf
   ~~~

3. 选用导入的配置，把「全局路由」设为「配置」并连接。首次连接时依客户端提示授权安装 VPN 配置。
4. 在各设备的节点管理界面分别添加、更新机场订阅。可同时使用多个订阅。随后打开代理分组，检查 OpenAI 及 Claude、Grok 的「美国高级」、Google 及 Gemini 的「日本高级」是否有可用候选，并确认实际出口。PayPal 默认使用「美国节点」组，可在组内固定常用节点。
5. 后续变更发布到 `main` 后，在远程配置条目执行「更新」。根据客户端版本，通过「使用配置」或「编译配置」刷新并检查远程规则。先在一台设备检查国内直连、海外代理及常用服务的实际命中，再更新另一台。备份的本地副本保留独立修改，需要自行同步远程的后续变更。 [LOWERTOP 使用手册](https://github.com/LOWERTOP/Shadowrocket#更新配置)

iOS 和 macOS 的菜单名称可能随版本变化。两端分别查看代理日志、DNS 日志及所选分组。建议检查 OpenAI、Google／Gemini、PayPal、国内站点、局域网、Microsoft Store 和 Steam 国区。 [Shadowrocket App Store 页面](https://apps.apple.com/us/app/shadowrocket/id932747118)

## 配置结构

| 区段 | 用途 |
| --- | --- |
| `[General]` | 更新地址、DNS、IPv6 和 TUN 路由。 |
| `[Proxy]` | 保留模板的示例注释，实际节点在设备管理。 |
| `[Proxy Group]` | 服务、地区和高级节点手选组。地区组通过本地节点名称筛选。 |
| `[Rule]` | 个人例外、服务列表、局域网及国内规则、下载规则和代理兜底。 |
| `[Host]` | 本地主机映射。 |

从 Clash 迁移的个人例外优先于通用规则。中国区 Microsoft Store 和 Steam 国区域名优先直连。原测速域名 `ip.net.coffee` 交给 Speedtest 组，默认走首页所选代理。私人 Emby 和内部域名存放在本地副本，精确规则放在与其重叠的直连后缀前。Clash 的 `.mrs`、DNS 模式和订阅健康检查在迁移时需要单独评估。 [Mihomo 规则集格式](https://wiki.metacubex.one/en/config/rule-providers/) · [国区域名参考](https://github.com/MetaCubeX/meta-rules-dat/tree/meta/geo/geosite)

## 规则维护

Netflix、Disney、HBO、Bahamut 默认选美国节点，YouTube 默认选日本节点。AI 手选组保留普通和高级地区备选。Muse 当前有美国高级默认组，规则待明确产品网址或应用标识。实际首次选中项和更新时的历史选择取决于客户端。

根据 [规则目录](rules/README.md) 添加、修改或删除条件，避免把同域不同出口的例外放进同一列表。Apple、Google、Twitter、Steam 等现有通用列表仍使用经复核的来源。采用新来源前先核对维护状态、许可证、GET 正文、匹配范围以及共享登录和 CDN；筛选或转载时记录来源并保留许可。与旧规则冲突时，通过明确的先后顺序处理并核对实际命中。

用户通过 ChatGPT 确认需求，Issue 和仓库文档记录范围及验收，Codex 从最新 `main` 建分支、验证并提交 PR。仓库所有者批准后才合并、发布、更新设备。一批新规则的文件和引用同一提交发布，让设备从同一仓库路径取用。

## 开发检查

在仓库根目录运行，使用 Python 3.9 或更新版本及其标准库。

~~~sh
python3 -B -m unittest discover -s scripts
python3 -B scripts/check_config.py
python3 -B scripts/check_config.py --check-remote
git diff --check
~~~

- 静态检查覆盖区段、基本 DNS 端点格式、组和规则引用、显式默认索引、循环、节点筛选正则、主配置和自有列表的重复匹配、自有列表文件及末尾的 `FINAL`，并在正文和注释中检测常见凭据、节点 URI 和私钥标记。命中时只报行号和类别。凭据检测依赖模式，私人数据仍需人工复核。
- 可通过 `--config` 指定公开配置的测试副本，检查器会核对约定的生产更新地址。它只实现此仓库所用语法的一部分。跨列表覆盖、真实节点和客户端编译需要结合规则正文、客户端版本和真机日志验证。
- 远程检查通过 GET 跟随符合公开 HTTPS 格式的重定向，核对 HTTP 200、UTF-8 和正文格式。连接超时为 12 秒，暂时性 HTTP 或网络错误最多再试一次。退出码 `0` 表示通过，`1` 表示配置错误、HTTP 404/410 或无法使用的正文等，`2` 表示只有连接、限流、访问限制等未确认问题。日志只记录配置行号、规则类型和检查结果。
- 新增自有列表时，预发布运行 `python3 -B scripts/check_config.py --check-remote --own-rules-ref worktree`。候选分支推送后，把 `worktree` 换成完整候选提交 SHA，即可检查公开 Raw 正文是否与本地一致。合并后用默认命令核对正式 URL；若 Raw 缓存仍返回旧正文，等回读与合并版本一致后再更新设备。
- 两端测试用候选配置的独立副本，把该副本内的自有规则 Raw 路径从 `refs/heads/main/rules/` 换成候选提交的 `<SHA>/rules/`。避免在测试副本执行按原 `update-url` 更新。分别核对新导入和历史手选、远程列表下载与编译、流媒体、AI、Steam、国区商店、Emby、IPTV 和断网恢复，再决定发布时间。正式版始终按原地址更新。
- GitHub Actions 的静态检查在 Pull Request、`main` 推送及手动触发时运行。独立远程巡检在每周一北京时间 09:23 或手动触发时运行，未确认结果产生告警，可确认的异常使巡检失败。检查日志后用独立网络复查，再决定是否评估来源替换。

维护流程见 [AGENTS.md](AGENTS.md)，个人选择和确认记录见 [个人分流偏好](docs/PREFERENCES.md) 与 [决策记录](docs/DECISIONS.md)。基线发现、外部依据和分阶段验收见 [配置审查](OPTIMIZATION.md)、[上游研究](docs/RESEARCH.md) 与 [路线图](docs/ROADMAP.md)。

## 回滚

- **单台设备**：在「配置」中启用已备份版本，确认「全局路由」为「配置」。也可从 Git 历史下载经过验证的 `.conf`，作为本地副本导入。
- **统一回滚**：对引入问题的提交或合并请求创建反向提交，按维护流程发布后，沿原地址更新两台设备。涉及早期失效地址时仅撤回问题改动，保留仍可用的更新和规则来源。 [更新日志](CHANGELOG.md)

## 来源与许可

- 现有基础配置来自 airportchat/airport_cn 的「离港懒人 Shadowrocket 配置」。上游仓库与 README 未见明确许可，模板的再发布授权有待原作者确认。 [原模板](https://github.com/airportchat/airport_cn/tree/main/Shadowrocket配置)
- LOWERTOP 的手册和两套懒人配置用于比较参数与写法。其仓库在本次审查基线未提供明确的独立许可证，新增文档和检查器为本项目编写。 [使用手册](https://github.com/LOWERTOP/Shadowrocket) · [无组模板](https://github.com/LOWERTOP/Shadowrocket/blob/main/lazy.conf) · [有组模板](https://github.com/LOWERTOP/Shadowrocket/blob/main/lazy_group.conf)
- 公开配置以 URL 引用 blackmatrix7 的规则。上游许可证为 GPL v2，README 另有关于转载和使用的声明。仓库已归档，审查时这些 URL 仍提供规则正文。Apple 与 ChinaMax 按各自文档配对使用 `RULE-SET` 和 `DOMAIN-SET`。 [许可证](https://github.com/blackmatrix7/ios_rule_script/blob/master/LICENSE) · [上游声明](https://github.com/blackmatrix7/ios_rule_script#特别声明) · [Apple](https://github.com/blackmatrix7/ios_rule_script/tree/master/rule/Shadowrocket/Apple) · [ChinaMax](https://github.com/blackmatrix7/ios_rule_script/tree/master/rule/Shadowrocket/ChinaMax)
- 两个 IPTV 列表沿用现有远程引用。来源仓库未标注明确许可证，需取得作者许可后再考虑收录副本。 [gary](https://github.com/marcuccilli/gary) · [Cathy](https://github.com/marcuccilli/Cathy)
