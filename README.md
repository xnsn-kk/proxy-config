# Shadowrocket 个人配置

此仓库维护 iPhone 和 Mac 共用的分流配置。设备从 GitHub 的 `main` 更新 `xnsn 的 Shadowrocket配置.conf`。简单修改通过检查后直接推送到 `main`，高风险修改通过独立分支和 Pull Request 评审后发布。

## 导入和更新

1. 在 Shadowrocket 的「配置」页导出或复制一份当前配置，备份留在设备上。
2. 在「配置」页添加远程配置并粘贴以下地址。已有同源配置时可以沿用原条目。仍跟随旧模板地址时，添加此条目并在验证后切换。

   ~~~text
   https://raw.githubusercontent.com/xnsn-kk/proxy-config/refs/heads/main/xnsn%20%E7%9A%84%20Shadowrocket%E9%85%8D%E7%BD%AE.conf
   ~~~

3. 选用导入的配置，把「全局路由」设为「配置」并连接。首次连接时依客户端提示授权安装 VPN 配置。
4. 在各设备的节点管理界面分别添加、更新机场订阅。可同时使用多个订阅。随后打开代理分组，检查 OpenAI 的「美国高级」和 Google 的「日本高级」是否有可用候选，并确认实际出口。PayPal 默认使用「美国节点」组，可在组内固定常用节点。
5. 后续变更发布到 `main` 后，在远程配置条目执行「更新」。根据客户端版本，通过「使用配置」或「编译配置」刷新并检查远程规则。先在一台设备检查国内直连、海外代理及常用服务的实际命中，再更新另一台。备份的本地副本保留独立修改，需要自行同步远程的后续变更。 [LOWERTOP 使用手册](https://github.com/LOWERTOP/Shadowrocket#更新配置)

iOS 和 macOS 的菜单名称可能随版本变化。两端分别查看代理日志、DNS 日志及所选分组。建议检查 OpenAI、Google／Gemini、PayPal、国内站点、局域网、Microsoft Store 和 Steam 国区。 [Shadowrocket App Store 页面](https://apps.apple.com/us/app/shadowrocket/id932747118)

## 配置结构

| 区段 | 用途 |
| --- | --- |
| \`[General]\` | 更新地址、DNS、IPv6 和 TUN 路由。 |
| \`[Proxy]\` | 保留模板的示例注释，实际节点在设备管理。 |
| \`[Proxy Group]\` | 服务、地区和高级节点手选组。地区组通过本地节点名称筛选。 |
| \`[Rule]\` | 个人例外、服务列表、局域网及国内规则、下载规则和代理兜底。 |
| \`[Host]\` | 本地主机映射。 |

从 Clash 迁移的个人例外优先于通用规则。中国区 Microsoft Store 和 Steam 国区域名优先直连。原测速域名 \`ip.net.coffee\` 交给 Speedtest 组，默认走首页所选代理。私人 Emby 和内部域名存放在本地副本，精确规则放在与其重叠的直连后缀前。Clash 的 \`.mrs\`、DNS 模式和订阅健康检查在迁移时需要单独评估。 [Mihomo 规则集格式](https://wiki.metacubex.one/en/config/rule-providers/) · [国区域名参考](https://github.com/MetaCubeX/meta-rules-dat/tree/meta/geo/geosite)

## 开发检查

在仓库根目录运行，使用 Python 3.9 或更新版本及其标准库。

~~~sh
python3 -B -m unittest discover -s scripts
python3 -B scripts/check_config.py
python3 -B scripts/check_config.py --check-remote
git diff --check
~~~

- 静态检查覆盖公开配置使用的区段、基本 DNS 端点格式、组与规则引用、默认索引、循环、重复匹配条件及末尾的 \`FINAL\`。同一匹配条件指向多个策略也会报错。允许通过 \`--config\` 指定待检查的副本，同时检查约定的生产更新地址。
- 远程检查通过 GET 跟随符合公开 HTTPS 格式的重定向，检查 HTTP 200、UTF-8 和各行列表格式。公网规则地址应去掉凭据和查询参数。静态重复检查针对配置文件中的规则。跨列表覆盖及设备节点匹配使用规则正文和客户端日志判断。
- GitHub Actions 在 Pull Request、\`main\` 推送、手动触发及每周一北京时间 09:23 运行检查。外部服务临时故障可能造成远程步骤失败。查看配置行号并重跑对应检查。
- 配置检查覆盖此仓库使用的语法。引入逻辑规则、模块或新的策略参数前，依据客户端文档扩展检查范围。发布前仍应在两端编译配置并核对命中、DNS 和选路。

维护流程见 [AGENTS.md](AGENTS.md)，个人选择见 [PREFERENCES.md](PREFERENCES.md)，差异分析和实测计划见 [OPTIMIZATION.md](OPTIMIZATION.md)。

## 回滚

- **单台设备**：在「配置」中启用已备份版本，确认「全局路由」为「配置」。也可从 Git 历史下载经过验证的 \`.conf\`，作为本地副本导入。
- **统一回滚**：对引入问题的提交或合并请求创建反向提交，按维护流程发布后，沿原地址更新两台设备。涉及早期失效地址时仅撤回问题改动，保留仍可用的更新和规则来源。 [更新日志](CHANGELOG.md)

## 来源与许可

- 现有基础配置来自 airportchat/airport_cn 的「离港懒人 Shadowrocket 配置」。上游仓库与 README 未见明确许可，模板的再发布授权有待原作者确认。 [原模板](https://github.com/airportchat/airport_cn/tree/main/Shadowrocket配置)
- LOWERTOP 的手册和两套懒人配置用于比较参数与写法。其仓库在本次审查基线未提供明确的独立许可证，新增文档和检查器为本项目编写。 [使用手册](https://github.com/LOWERTOP/Shadowrocket) · [无组模板](https://github.com/LOWERTOP/Shadowrocket/blob/main/lazy.conf) · [有组模板](https://github.com/LOWERTOP/Shadowrocket/blob/main/lazy_group.conf)
- 公开配置以 URL 引用 blackmatrix7 的规则。上游许可证为 GPL v2，README 另有关于转载和使用的声明。仓库已归档，审查时这些 URL 仍提供规则正文。Apple 与 ChinaMax 按各自文档配对使用 \`RULE-SET\` 和 \`DOMAIN-SET\`。 [许可证](https://github.com/blackmatrix7/ios_rule_script/blob/master/LICENSE) · [上游声明](https://github.com/blackmatrix7/ios_rule_script#特别声明) · [Apple](https://github.com/blackmatrix7/ios_rule_script/tree/master/rule/Shadowrocket/Apple) · [ChinaMax](https://github.com/blackmatrix7/ios_rule_script/tree/master/rule/Shadowrocket/ChinaMax)
- 两个 IPTV 列表沿用现有远程引用。来源仓库未标注明确许可证，需取得作者许可后再考虑收录副本。 [gary](https://github.com/marcuccilli/gary) · [Cathy](https://github.com/marcuccilli/Cathy)
