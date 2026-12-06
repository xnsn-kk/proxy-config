# 规则目录

生产配置通过 GitHub Raw 的 `refs/heads/main/rules/` 路径引用本仓库规则。每个 `.list` 每行一个匹配条件，策略由主配置中对应的 `RULE-SET,URL,策略` 指定。同一文件里的全部规则共用该策略。

| 目录 | 职责 | 当前内容 |
| --- | --- | --- |
| [overrides](overrides/) | 覆盖或补充原规则，在相关通用规则之前匹配 | Direct、Emby、Speedtest、Steam 国区、Microsoft Store 国区。Gemini 和 Claude 留了覆盖占位。 |
| [custom](custom/) | 维护服务专用规则 | Gemini、Claude、Grok。Muse 已建组，规则等待产品标识和真实域名。 |
| [managed](managed/) | 在许可允许时保存经筛选或转换的上游快照 | 维护方法见目录说明。 |

## 调整规则

1. 先核对服务、域名和策略日志。精确主机优先用 `DOMAIN`，仅在整个域名及其子域属于同一覆盖范围时用 `DOMAIN-SUFFIX`。普通 Google 登录、通用 CDN、X、GitHub 与 Microsoft 共享服务继续走原有规则。
2. 在合适的文件新增、修改或删除条件。原有例外位置和出口都是变更的一部分。不同出口要使用不同文件或独立行。空列表只能当注释占位，删除最后一条有效规则时同步移除主配置引用。
3. 增加引用时，把个人覆盖和专属服务放在会遮挡它们的上游之前。保留 Telegram、OpenAI 及原有各列表的相对顺序。Steam 国区和 Microsoft Store 国区分别在对应通用列表之前。LAN、ChinaMax、GeoIP、Download 和 FINAL 保持当前顺序。
4. 用静态检查确认自有文件存在、非空、格式正确且没有重复条件，再对照相关上游原文做跨列表和后缀覆盖比对。跨列表的同条件可能是有意覆盖，例如 Grok 先于 Twitter。客户端编译及共享登录、IP、URL-REGEX 的实时行为需要看设备日志。
5. 主配置引用新路径时，在同一个 PR 交付文件和引用。预发布用当前检出文件或候选提交做 GET 验证。合并经仓库所有者批准后，先确认正式 Raw 返回新文件，再在设备中刷新并编译。迁移前已公开的规则可以原样归类，内部主机、节点、凭据和订阅只留在设备。

## AI 来源

| 文件 | 依据与覆盖范围 |
| --- | --- |
| `custom/Gemini.list` | Google 的 Gemini Web、API 与 AI Studio 文档，补充 v2fly 中相关专属前端、静态资源和 AI Studio 后端。保留 Google 共用登录、`apis.google.com`、通用 CDN 及其他 Google AI 产品原有分流。移动端共用后端待 iOS 日志确认。 [Gemini Web](https://gemini.google/about/) · [Google AI Studio API](https://aistudio.google.com/api-reference) · [v2fly Google DeepMind](https://github.com/v2fly/domain-list-community/blob/3b638b55da25c985a89e9e00fe124030dea87eab/data/google-deepmind) |
| `custom/Claude.list` | 采用 Claude Web、平台、Anthropic API 与内容域。已审查 blackmatrix7 和 poohyeban 原生列表，分别发现共享 Fathom 和共享 Datadog 接收端点，后者的综合列表还加入 IP 范围。认证、遥测及共享 CDN 由原有规则处理。 [Claude 网络控制](https://support.claude.com/en/articles/13065128-claude-in-chrome-admin-controls) · [原生候选](https://github.com/poohyeban/shadowrocket-rules/tree/4d4650a1b81c07c03b2a0868c91c830be25c15fa/rules/Claude) · [v2fly Anthropic](https://github.com/v2fly/domain-list-community/blob/3b638b55da25c985a89e9e00fe124030dea87eab/data/anthropic) |
| `custom/Grok.list` | 独立 Grok 服务、专属 X 子域和 xAI API／控制台。Twitter 列表仍处理普通 `x.com`、图片和共享 X 登录。应用内使用共享 X 主机的 Grok 请求也随 Twitter。 [Grok API](https://grok.com/product/api) · [X 帮助](https://help.x.com/en/using-x/about-grok) · [v2fly xAI](https://github.com/v2fly/domain-list-community/blob/3b638b55da25c985a89e9e00fe124030dea87eab/data/xai) |
| `custom/Muse.list` | 仅有服务名，缺少网址、商店链接或开发者标识。目前发现 Meta 也有一款产品名为 Muse，现有信息不足以确认它对应本配置的 Muse。 [Meta Muse](https://ai.meta.com/muse/) |

v2fly 来源及许可见 [MIT 许可](LICENSE-v2fly)。完整规则审查、交叠统计和 Copilot 评估见 [上游研究](../docs/RESEARCH.md#个性化规则复核)。
