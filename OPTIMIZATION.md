# Shadowrocket 配置审查与优化建议

审查日期为 2026-12-07（北京时间）。生产基线为 \`ba763ad4857e20b6cd56ebb12f1c16effd22f75b\`，LOWERTOP 对照基线为 \`57ef0b35d008f3560dc288f7766b7c2c3e7a5d2f\`。本次生产配置沿用原文件。建议按表中的验证方法逐项评估，再用独立 PR 实施。 [生产基线](https://github.com/xnsn-kk/proxy-config/commit/ba763ad4857e20b6cd56ebb12f1c16effd22f75b) · [LOWERTOP 对照版本](https://github.com/LOWERTOP/Shadowrocket/tree/57ef0b35d008f3560dc288f7766b7c2c3e7a5d2f)

## 基线核对

- 主配置共有 33 个策略组和 43 条生效规则。组引用、显式默认索引及规则目标通过本仓库的静态检查，\`FINAL,PROXY\` 位于末尾。公开配置使用五个区段，节点和订阅留在本地。
- 27 个远程地址取得列表正文，其中 25 个有类型的 \`RULE-SET\`，另有 Apple 和 ChinaMax 的两个 \`DOMAIN-SET\`。两份 IPTV 列表存在 27 条完全相同的条目，均指向 IPTV。Apple 和 ChinaMax 的两种列表用于不同形式的匹配，应按各自上游说明成对使用。 [Apple 说明](https://github.com/blackmatrix7/ios_rule_script/tree/master/rule/Shadowrocket/Apple) · [ChinaMax 说明](https://github.com/blackmatrix7/ios_rule_script/tree/master/rule/Shadowrocket/ChinaMax)
- LOWERTOP 有组模板采用单独 AI 组、地区 \`url-test\`（600 秒）和按名称选择。它与无组模板都设置了 IPv6、直连 DNS 失败后代理回退、QUIC 控制，并示例化重写和 MITM。当前配置使用地区和高级手选组，IPv6 与直连 DNS 失败后代理回退均关闭，依赖现有 UDP 回退规则。DNS 上游和系统回退与两套模板相近。 [有组模板](https://github.com/LOWERTOP/Shadowrocket/blob/57ef0b35d008f3560dc288f7766b7c2c3e7a5d2f/lazy_group.conf) · [无组模板](https://github.com/LOWERTOP/Shadowrocket/blob/57ef0b35d008f3560dc288f7766b7c2c3e7a5d2f/lazy.conf)

## 建议及验证方法

| 优先级 | 发现或待验证项 | 建议 |
| --- | --- | --- |
| 高 | OpenAI 的索引 9 指向美国高级，Google 的索引 10 指向日本高级。美国和日本高级组还各配置了一个按名称选择的节点。手册针对手选组说明 \`policy-select-name\`，并将 \`select\` 描述为自动测试类组的索引。两端对索引、旧选择缓存和节点缺失的处理待确认。 | 两端各用新导入和更新现有条目两种方式测试。记录默认组、实际节点名是否存在、换订阅后候选是否为空及出口变化。若证实手选组索引行为有差异，单独评估服务组改用按名称指定的子组。PayPal 和其他重要账号优先手动固定稳定出口。 |
| 高 | Google 源中的 \`google.com\`、\`googleapis.com\` 和 \`google\` 关键词等覆盖 Gemini 清单中的域名。当前配置没有独立 Gemini 组。 | 若需要不同出口，先对照 Gemini 的共享域名和之前的服务规则。使用受控样本比对 OpenAI、Google 和 Gemini 的实际命中，再评估将更具体的明确规则置于通用 Google 前。 |
| 中 | 文本里 ChinaMax 与 \`GEOIP,CN,DIRECT\` 在 Download 前。手册同时说明域名类优先于 IP 类，编译时显式规则优先于 GeoIP。IP 类规则还可能触发 DNS。Download 含 URL 正则，部分 HTTPS 请求在当前配置下可能无法取得匹配所需信息。 | 比对两个客户端的编译结果和实际命中，涵盖下载域名、直接访问的 CN IP、局域网和中国区 Steam。保留无 MITM 的默认行为。仅在证实有问题的范围内调整规则顺序或 \`no-resolve\`。 |
| 中 | DNS 使用两个 DoH、两个明文 DNS 和系统回退，劫持两个常见的 UDP 53 目标。仅凭文件无法判断各网络环境下的实用解析路径、时延或耗电。 | 用 DNS 日志分别观察 iOS 蜂窝、两端 Wi-Fi、IPv6 可用网络和局域网解析。记录实际解析端点、回退和超时，再评估是否简化 DNS 或启用 IPv6。 |
| 中 | 普通组短标签可能误选，例如 \`US\` 会命中 \`Australia\`。高级组有地区与等级的双条件。多订阅下，同名、改名和空组可能影响高级节点的可用性。 | 用脱敏节点名验证正例、误命中和空组。需要隔离主备时，再测试客户端「订阅」开关配合正则的成员范围。自动测速或故障切换应在设备上验证切换频率、耗电和账号出口稳定性。 |
| 中 | blackmatrix7 已归档，GitHub Raw 和 IPTV 来源仍是运行时依赖。上游可达与规则持续维护需要分别验证。 | 观察 CI 的周期检查和设备端更新时间。规则陈旧或连续不可达时，评估仍维护的候选来源，对比格式、覆盖、更新记录和许可后分批迁移。IPTV 的重叠在确认命中及维护需要后再评估。 |

规则、DNS 和策略组选项的对照来源为 LOWERTOP 使用手册和对应列表。 [规则优先级](https://github.com/LOWERTOP/Shadowrocket#规则优先级) · [通用参数](https://github.com/LOWERTOP/Shadowrocket#通用参数) · [代理分组](https://github.com/LOWERTOP/Shadowrocket#代理分组) · [Google](https://github.com/blackmatrix7/ios_rule_script/tree/master/rule/Shadowrocket/Google) · [Gemini](https://github.com/blackmatrix7/ios_rule_script/tree/master/rule/Shadowrocket/Gemini) · [Download](https://github.com/blackmatrix7/ios_rule_script/tree/master/rule/Shadowrocket/Download)

iOS 和 macOS 设备测试仍待执行。每项测试应记录客户端版本、网络类型、命中规则、选中策略与是否使用旧缓存。复现和提交材料使用脱敏数据。
