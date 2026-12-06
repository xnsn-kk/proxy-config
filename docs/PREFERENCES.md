# 个人分流偏好

## 已确认偏好

- iOS 和 macOS 尽量共用一份配置，优先保证稳定、低耗电和低维护成本。设备从 `main` 上现有的 GitHub Raw 地址更新配置。
- 保留 Apple 默认直连、现有 Microsoft Store 和 Steam 国区直连例外、Emby／IPTV／个人域名规则、地区和高级手选组。个人例外与服务规则的交集以设备日志复查。
- 两端各自管理可并用的多个订阅。AI、PayPal 等重要账号优先手选可信且稳定的出口。订阅更新后在各设备核对实际候选。
- 保留从 Clash 迁移的精确域名和后缀例外。新增私人 Emby 入口、内部域名和订阅信息留在设备本地。精确例外排在与之重叠的通用后缀之前。
- MITM、第三方脚本、复杂重写和全局屏蔽 QUIC 默认停用。
- 地区组和高级组按清晰的地区别名、国旗及常见节点编号识别，排除明确的流量和到期通知。高级组继续要求独立的高级标签。候选变化需两端真机核对。[Issue #6](https://github.com/xnsn-kk/proxy-config/issues/6)
- 国内下载优先直连，保留现有 LAN、Steam 国区和 Microsoft Store 直连例外。具体覆盖与调整范围另行核验。[Issue #7](https://github.com/xnsn-kk/proxy-config/issues/7)

## 生产配置现状

下表按文件里 `select` 的零基索引解读显式候选顺序。手选组是否采用这个索引、历史选择缓存、实时出口及订阅状态需要在 iOS 和 macOS 分别验证。[基线策略组](https://github.com/xnsn-kk/proxy-config/blob/01c5d92ccb3ce0427ee028e075e9d6f0a33f8655/xnsn%20%E7%9A%84%20Shadowrocket%E9%85%8D%E7%BD%AE.conf#L75-L112)

| 服务 | 文件中指向的默认候选 |
| --- | --- |
| OpenAI、Google | 美国高级、日本高级。没有独立 Gemini 组，命中通用 Google 列表的请求跟随 Google。 |
| PayPal | 美国节点。 |
| Telegram、YouTube | 日本节点、香港节点。 |
| Netflix、Disney、HBO、Bahamut | 新加坡节点。 |
| TikTok、Twitter、Instagram、Facebook、Spotify、Discord | 美国节点。 |
| BiliBili、Emby、Steam、Apple、Microsoft、Download | 直连。服务组支持手选，独立直连例外优先。 |
| IPTV、Speedtest、兜底流量 | `PROXY`，使用首页选中的代理。原测速域名保留在 Speedtest 组。 |

香港、台湾、日本、新加坡、美国各有地区和高级手选组。高级组同时检查地区和「高级／高級／VIP／Premium」，美国和日本高级组另设按名称选择。现有 LAN、ChinaMax 和 GeoIP 规则承担国内及局域网直连。DNS、IPv6 和 UDP 配置见 [审查报告](../OPTIMIZATION.md)。

## 待用户确认

用户已确认评估 Gemini、Claude、GitHub Copilot 和 Microsoft Copilot 的独立出口。具体分流范围、出口地区和默认节点待确认。DNS 解析路径、订阅隔离、自动故障转移和广告过滤仍处于提案阶段。实施范围和验收条件见 [决策记录](DECISIONS.md) 与 [路线图](ROADMAP.md)。
