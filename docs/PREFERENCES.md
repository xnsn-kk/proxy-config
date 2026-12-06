# 个人分流偏好

- iOS 和 macOS 尽量共用一份配置，优先保证稳定、低耗电和低维护成本。设备从 `main` 上现有的 GitHub Raw 地址更新配置。
- 保留 Apple 默认直连、现有 Microsoft Store 和 Steam 国区直连例外、Emby／IPTV／个人域名规则、地区和高级手选组。已公开的例外可以独立维护，新的私人 Emby 入口、内部域名和订阅只存设备。
- 两端各自管理可并用的多个订阅。AI、PayPal 等重要账号优先手选可信且稳定的出口。订阅更新后在各设备核对实际候选。
- 保留 Clash 迁移来的精确域名和后缀例外，精确例外在相关通用后缀之前。国内下载优先直连，保留现有 LAN、Steam 国区和 Microsoft Store 直连例外。海外下载由现有策略控制。 [Issue #7](https://github.com/xnsn-kk/proxy-config/issues/7)
- 地区组及高级组按地区别名、国旗与常见节点编号识别，排除明确的流量和到期通知。高级组另需匹配高级标签。 [Issue #6](https://github.com/xnsn-kk/proxy-config/issues/6)
- MITM、第三方脚本、复杂重写和全局屏蔽 QUIC 默认停用。

## 配置默认候选

本轮确认的默认偏好记录在下表。对更新的九个手选组同时记录候选名称和零基 `select` 索引。手选历史、真实出口与订阅状态需两端验证。生产设备以已发布的 `main` 为准。

| 服务 | 默认候选 |
| --- | --- |
| Netflix、Disney、HBO、Bahamut | 美国节点（索引 5）。 |
| YouTube | 日本节点（索引 3）。 |
| Gemini | 日本高级（索引 10）。 |
| Claude、Muse、Grok | 美国高级（索引 9）。Muse 等待服务标识，当前只有候选组。 |
| OpenAI、Google | 分别为美国高级、日本高级。 |
| PayPal | 美国节点。 |
| Telegram | 日本节点。 |
| TikTok、Twitter、Instagram、Facebook、Spotify、Discord | 美国节点。 |
| BiliBili、Emby、Steam、Apple、Microsoft、Download | 直连。服务组支持手选，独立直连例外优先。 |
| IPTV、Speedtest、兜底流量 | `PROXY`，使用首页选中的代理。 |

## 待核验

Gemini、Claude 和 Grok 的共享登录、移动端依赖及两端实际命中需要查看日志。GitHub Copilot 和 Microsoft Copilot 保留现有分流，新增策略前需确认要覆盖的功能、客户端和默认出口。DNS 解析路径、订阅隔离、自动故障转移和广告过滤见 [决策记录](DECISIONS.md) 与 [路线图](ROADMAP.md)。
