# Shadowrocket 配置审查与优化建议

审查日期为 2026-12-07（北京时间）。审查以同步后的 `main` 提交 `01c5d92ccb3ce0427ee028e075e9d6f0a33f8655` 为基线。生产配置的 Git blob 为 `adbb4a314110b7402d0a2e205cf4269f5fffcb5b`。以下候选方案提交给用户逐项决定。[Issue #4](https://github.com/xnsn-kk/proxy-config/issues/4) · [生产基线](https://github.com/xnsn-kk/proxy-config/blob/01c5d92ccb3ce0427ee028e075e9d6f0a33f8655/xnsn%20%E7%9A%84%20Shadowrocket%E9%85%8D%E7%BD%AE.conf)

## 2026-12-07 个性化候选跟进

已合入地区筛选 PR #13。本轮在其基础上重查所有远程列表与国内下载关系，审查过宽的 AI 上游、Grok 与 Twitter 重叠及 Copilot 的共享登录和 API。当前 27 个外部引用都可取回正文，保留原来源顺序。归档的 blackmatrix7 内容仍需观察，Grok 优先于现有 Twitter 的专属后缀，Gemini 避免抢占通用 Google API。候选的匹配、限制与双端测试见 [本轮规则复核](docs/RESEARCH.md#个性化规则复核) 与 [README](README.md#开发检查)。下文保留 Issue #4 审查时的基线和提案。

## 基线结果

- 五个生效区段、33 个策略组（23 个用途、10 个地区或高级组）、43 条规则和 27 个远程引用通过静态检查。27 个列表均返回 HTTP 200 且正文符合对应类型，其中 25 个 `RULE-SET` 和两个 `DOMAIN-SET`。Apple 和 ChinaMax 两种格式按上游说明配对使用。IPTV 两份列表有 27 个相同匹配项，目标一致。[Apple](https://github.com/blackmatrix7/ios_rule_script/tree/master/rule/Shadowrocket/Apple) · [ChinaMax](https://github.com/blackmatrix7/ios_rule_script/tree/master/rule/Shadowrocket/ChinaMax)
- OpenAI、Google、Telegram、YouTube 的索引分别为 9、10、3、1，按显式顺序指向美国高级、日本高级、日本节点、香港节点。LOWERTOP 说明手选类型使用 `policy-select-name`，将 `select` 记为自动测试类型的索引。两端新导入和带历史选择更新的表现待验证。[生产配置第 75–112 行](https://github.com/xnsn-kk/proxy-config/blob/01c5d92ccb3ce0427ee028e075e9d6f0a33f8655/xnsn%20%E7%9A%84%20Shadowrocket%E9%85%8D%E7%BD%AE.conf#L75-L112) · [代理分组手册](https://github.com/LOWERTOP/Shadowrocket/blob/57ef0b35d008f3560dc288f7766b7c2c3e7a5d2f/README.md#代理分组)
- 本次以公开列表正文比对和 Python 合成数据测试为限。iOS／macOS 的编译、命中、出口、DNS 传输、断网恢复和耗电仍需真机验证。设备记录方法见 [路线图](docs/ROADMAP.md#两端验收)。

## 高优先级

### 地区正则与手选默认

- **证据** · 第 101–105 行普通组用短标签做子串匹配。Python 合成样例复现 `Chongqing-01` 命中香港、`Australia-02` 和 `Russia-03` 命中美国。普通组漏掉 `臺灣-01`、`台北-01` 和 `Tokyo-01`，已匹配 `東京-01`。第 108–112 行的高级组通过标签边界排除了对应英文误匹配，并已支持 `臺灣` 与 `Tokyo`。普通和高级组都能匹配带地区字样的通知样例。[生产配置第 101–112 行](https://github.com/xnsn-kk/proxy-config/blob/01c5d92ccb3ce0427ee028e075e9d6f0a33f8655/xnsn%20%E7%9A%84%20Shadowrocket%E9%85%8D%E7%BD%AE.conf#L101-L112)
- **Issue #6 实施情况** · 五个地区的普通组和高级组共用相同的地区别名和通知排除条件。英文别名使用字母边界，支持 `HongKong01`、`US01` 等写法，保留国旗和繁简地名，并补齐 `Tokyo`、`Taipei`、台北／臺北及三字地区代码。明确的通知短语包括「剩余流量」「訂閱到期」「过期通知」和 `Remaining Traffic`。高级组继续检查现有高级标签。[Issue #6](https://github.com/xnsn-kk/proxy-config/issues/6)
- **风险与验证** · 特殊机场命名可能会漏选，例如与其他英文字母直接拼接的缩写。若真实候选只剩通知或非标准别名，组可能为空。候选通过 71 个合成名称测试。双端需要核对候选、空组、既有默认选项、新导入和历史选择。[地区筛选验收基准](docs/ROADMAP.md#issue-6-地区筛选验收基准)
- **回滚** · 反向提交 Issue #6 的改动，设备端启用原备份后复查候选和出口。默认选择行为如需调整，按双端实测另行评审。

### Download 与国内、通用服务规则

- **证据** · 第 205–214 行依次是 LAN、ChinaMax、`GEOIP,CN,DIRECT`、Download 和 `FINAL,PROXY`。Download 实际仅含 1 条后缀、5 条关键词、1 条 Xbox URL 正则。ChinaMax 域名集有 20 个条目的域名文本同时命中 Download 域名条件，例如 `xunlei.com`。`qbittorrent.org` 在本次比对中只命中这两者中的 Download。`assets1.xboxlive.com` 匹配第 172 行 Microsoft 列表中的 `xboxlive.com`，`assets1.xboxlive.cn` 还匹配 ChinaMax 的 `cn` 后缀。第 170 行的 Microsoft Store 精确后缀与通用 Microsoft 重叠，独立直连规则已在前。[生产配置第 163–214 行](https://github.com/xnsn-kk/proxy-config/blob/01c5d92ccb3ce0427ee028e075e9d6f0a33f8655/xnsn%20%E7%9A%84%20Shadowrocket%E9%85%8D%E7%BD%AE.conf#L163-L214) · [Download](https://github.com/blackmatrix7/ios_rule_script/tree/master/rule/Shadowrocket/Download)
- **建议与替代** · 先确认国内下载是否始终直连。若保留国内直连，只在用户指定且日志证实受影响的下载主机上评估精确例外。另一选项是维持当前优先级，单纯记录 Download 可控制的范围。
- **收益、风险与验证** · 受控样本减少下载重排对 Microsoft、Steam 国区和 LAN 的影响。文本位置不足以推断每个请求，手册还说明域名类优先于 IP 类、编译时显式规则优先于 GeoIP。两端用测试副本分别验证迅雷、qBittorrent、Xbox HTTP／HTTPS、已知国内 IP、局域网和 Steam 国区。将 Download 临时手选代理，与默认直连对照命中和实际出口，核实无 MITM 时 URL 正则是否可用。[规则优先级](https://github.com/LOWERTOP/Shadowrocket#规则优先级)
- **回滚与决策** · 撤回新增例外并恢复 Download 的设备内选择。用户需决定国内下载与手选组的优先关系。

### AI、GitHub 与 Copilot

- **证据** · 第 165、172、182 行已有 OpenAI、Microsoft、Google 通用列表，四项候选服务均无独立组。Gemini 候选集的 10 条明确域名或后缀，在按其主机名检查时均被 Google 命中，另有三个关键词需按真实请求判定。Claude 候选集有三个条目，涵盖 `claude.ai`、`anthropic.com` 和独立遥测主机，官方也列出 `claude.com`。GitHub 候选含 `githubcopilot.com`、`githubusercontent.com` 和通用 `github` 关键词，还可能接管 npm 和原本能命中 ChinaMax 的公共头像 CDN。blackmatrix7 的 Copilot 候选共 51 条，大量覆盖 OpenAI 和 Microsoft/Bing，未包含 GitHub Copilot 官方列出的独立服务后缀。[配置第 163–184 行](https://github.com/xnsn-kk/proxy-config/blob/01c5d92ccb3ce0427ee028e075e9d6f0a33f8655/xnsn%20%E7%9A%84%20Shadowrocket%E9%85%8D%E7%BD%AE.conf#L163-L184) · [上游和官方域名依据](docs/RESEARCH.md#服务域名依据)
- **建议与替代** · 从明确使用的服务形态出发，提取最小域名规则，专项放在重叠通用列表前，保留公用登录、CDN 和已有直连例外。GitHub Copilot 的专属 API 先于通用 GitHub，公共认证/API 仍按实际依赖处理。Microsoft Copilot 与 GitHub Copilot 分别评估。备选是保留现有 Google、Microsoft 和首页策略，通过设备手选稳定出口。
- **收益、风险与验证** · 独立手选可以稳定账号出口。扩大共享后缀可能改走 OAuth、GitHub Raw 配置更新、其他开发流量或 Apple/Microsoft 登录。两端分别核对 Gemini 网页与 API、Claude 登录和流式对话、Git clone／Raw、IDE Copilot 建议与聊天、Microsoft Copilot 网页，以及 OpenAI 和国内 Microsoft Store。以同一稳定出口测试登录和刷新，服务商地区、订阅和账号安全要求仍独立适用。
- **回滚与决策** · 撤回对应服务组和前置规则，设备恢复原组选项。用户需确认要单列的服务、应用形态及出口，按服务拆分 PR。

### DNS、IPv6 和恢复

- **直连域名 DNS 候选** · 在 `5a1fc9c` 的 Cloudflare 配置上新增 `direct-dns-server = https://dns.alidns.com/dns-query`。命中直连域名规则时优先用阿里 DoH，可能减少查询绕行并改善国内 CDN 调度。此设置同时覆盖命中直连域名规则的海外站点。仅靠 `GEOIP,CN,DIRECT` 等 IP 类规则判定时，查询仍可能由通用 DNS 覆写处理。直连 DNS 失败可回退到现有 Cloudflare 备用端点。[参数说明](https://github.com/LOWERTOP/Shadowrocket/blob/57ef0b35d008f3560dc288f7766b7c2c3e7a5d2f/README.md#通用参数)
- **直连候选验收** · 两端在同一网络和默认节点下对比 PR #15 配置与候选。分别观察命中直连域名规则的国内站、仅由 GeoIP 判定的请求及代理域名，记录 DNS 端点、返回 A/AAAA、连接 IP、首次查询耗时和加载速度。模拟阿里 DoH 不可用，核对备用出口、恢复时间与可比耗电。设备可恢复到 PR #15 的本地备份。[对照范围](https://github.com/xnsn-kk/proxy-config/pull/15)

- **DNS 修复候选** · 基线 `99ba9b7` 的直连 DNS 覆写会并发发送 DoH 和明文查询，失败或超时时可能回退到当前网络的系统 DNS。候选主用 Cloudflare 标准 DoH，备用为 Cloudflare 恶意域名过滤端点，两条均通过 `#proxy` 指定默认代理节点。两条端点属于同一服务商，并依赖代理可用。`GEOIP` 等 IP 类规则可能在分流判定前触发解析。按社区手册，DNS-over-PROXY 模式下，节点域名默认仍可能使用系统 DNS。现有 53 端口拦截只匹配两个 Google DNS 地址，系统旁路、TUN 排除路由和应用自带 DNS 的路径需真机观察。[社区手册](https://github.com/LOWERTOP/Shadowrocket/blob/57ef0b35d008f3560dc288f7766b7c2c3e7a5d2f/README.md#dns-over-proxy)
- **双端验收** · iOS 用 Wi-Fi 和蜂窝，macOS 用 Wi-Fi，先备份并记录 Shadowrocket 版本。对照基线与候选的直连、代理和未预先命中域名规则的请求，结合 DNS 日志和网关抓包确认默认节点及主 DoH 受阻时的备用出口。测试域名节点首次连接、默认节点切换，以及代理或 DoH 不可用时的解析失败与恢复。另测国内 CDN、双栈、门户网络、内网域名、断网重连和唤醒，有可比数据时记录耗电。恢复时切回设备备份并复查 DNS 日志。

以下保留 Issue #4 的基线与提案。

- **证据** · 第 12–34 行当前主用两种国内 DoH 和两种明文解析端点，系统 DNS 为回退。IPv6 和首选 IPv6、直连强制系统解析及直连失败转代理均关闭，允许私有 IP 应答。劫持只列出两个 Google DNS 的 53 端口目标。手册说明覆写对直连域名并发查询，按返回结果处理。配置只能说明候选路径，解析是否走明文或离开预期路径取决于客户端和网络。[生产配置第 4–36 行](https://github.com/xnsn-kk/proxy-config/blob/01c5d92ccb3ce0427ee028e075e9d6f0a33f8655/xnsn%20%E7%9A%84%20Shadowrocket%E9%85%8D%E7%BD%AE.conf#L4-L36) · [DNS 手册](https://github.com/LOWERTOP/Shadowrocket#修改dns)
- **建议与替代** · 先测现状，再用副本只比较两个可用 DoH 作为主解析且保留系统回退的方案。另案评估移除系统回退、直连和代理各自的解析路径。保留现状也是兼顾故障恢复的选项。IPv6 和 TUN 单项评估。
- **收益、风险与验证** · DoH 可缩小主解析的明文范围，可能增加握手时间并改变 CDN、内网或门户网络表现。两端在 Wi-Fi 与 IPv6 可用网络、iOS 蜂窝下测直连和代理请求、A/AAAA、局域网解析、DoH 受阻、飞行模式或断开重连和睡眠唤醒。记录解析端点、传输、回退、恢复时间和可比耗电，无法观测的路径标记待确认。
- **回滚与决策** · 恢复备份的 DNS、IPv6 及 TUN 选项并重新连接、核对缓存。用户需确定系统回退和局域网兼容优先级。

## 中优先级

### 多机场

- **证据、建议与替代** · 第 101–112 行仅按名称筛选节点，美日高级组各有按名称选择项。手册支持「订阅」加正则限定候选范围。有主备隔离需求时先在两端对照测试基于订阅标签的 `use=true`，替代办法是继续共享正则并在设备内手选。[代理分组手册](https://github.com/LOWERTOP/Shadowrocket#代理分组) · [生产配置第 65–71 行](https://github.com/xnsn-kk/proxy-config/blob/01c5d92ccb3ce0427ee028e075e9d6f0a33f8655/xnsn%20%E7%9A%84%20Shadowrocket%E9%85%8D%E7%BD%AE.conf#L65-L71)
- **收益、风险与验证** · 可减少同名跨订阅误选。订阅标签不一致、改名或下线时可能出现空组。两端用「样本 A／B」和合成节点名测试同名、只读刷新、源移除、候选为空和恢复后的实际出口，记录客户端版本。真实订阅保留在设备。
- **回滚与决策** · 切回跨订阅地区组，设备重新手选可信节点。用户需确认哪些流量必须限定来源。

### 普通流量故障转移

- **证据、建议与替代** · 第 76–112 行均为手选组，可选用已有普通服务做小范围 `fallback` 对照。手册中的 `url-test` 会按测试结果自动选低延时节点，可作为确有延迟目标时的备选。先比较手选与保守探测间隔，例如 600 秒，AI 和重要账号继续手选。[配置第 75–112 行](https://github.com/xnsn-kk/proxy-config/blob/01c5d92ccb3ce0427ee028e075e9d6f0a33f8655/xnsn%20%E7%9A%84%20Shadowrocket%E9%85%8D%E7%BD%AE.conf#L75-L112) · [LOWERTOP 有组模板](https://github.com/LOWERTOP/Shadowrocket/blob/57ef0b35d008f3560dc288f7766b7c2c3e7a5d2f/lazy_group.conf)
- **收益、风险与验证** · 故障恢复可能更快，探测不能覆盖全部服务，可能增加流量、耗电、切换与会话中断。两端记录受控断连、延迟抖动、恢复和睡眠后的切换次数及恢复时间，并与同网络同负载的手选基线比较。
- **回滚与决策** · 去掉自动组的引用，恢复原手选。用户需同意试验流量及可接受的切换频率和探测开销。

### 轻量广告过滤

- **证据、建议与替代** · 第 151 行全局 QUIC 拒绝规则为注释，第 152–214 行无广告拒绝组。若确有目标广告，在副本按域名做小范围拒绝清单，允许明确的白名单先匹配。也可保留现状或在浏览器内过滤。[配置第 145–214 行](https://github.com/xnsn-kk/proxy-config/blob/01c5d92ccb3ce0427ee028e075e9d6f0a33f8655/xnsn%20%E7%9A%84%20Shadowrocket%E9%85%8D%E7%BD%AE.conf#L145-L214) · [Johnshall 参考](docs/RESEARCH.md#六个参考项目)
- **收益、风险与验证** · 域名级过滤维护范围较小，同域广告可能仍出现，过宽列表会误伤登录、支付、视频或推送。两端记录目标广告和关键服务，对照冷启动、登录、支付、播放、应用更新及私有白名单。沿用无 MITM、无脚本的模式。
- **回滚与决策** · 撤回拒绝列表及附属白名单，设备重新编译配置。用户需确认目标和可接受误杀范围。

### 远程来源与长期维护

- **证据、建议与替代** · 第 163–212 行主要依赖已归档的 blackmatrix7 和两个独立 IPTV 来源。当前 27/27 可用，IPTV 两源有 27 个重复匹配项。独立 CI 周期性执行 GET，记录格式和可达性。遇到持续不可用或覆盖陈旧时，比较保持现状、固定可追溯版本和分批切换维护中的来源。[生产规则段](https://github.com/xnsn-kk/proxy-config/blob/01c5d92ccb3ce0427ee028e075e9d6f0a33f8655/xnsn%20%E7%9A%84%20Shadowrocket%E9%85%8D%E7%BD%AE.conf#L163-L212) · [上游审查](docs/RESEARCH.md)
- **收益、风险与验证** · 更早识别失效与正文异常。返回 200 的列表可能停更或改变语义，固定版本还需要维护更新。用 GET、许可和条目差异核验候选，再对照设备缓存、编译和服务命中。单次网络不确定触发复查。
- **回滚与决策** · 远程监测故障时可反向提交工作流变更。以后更换来源时，回退到已核验可用的引用或设备备份。新增自动发布或改变来源各需用户授权。

## 低优先级

### 个人规则与通用规则结构

- **证据、建议与替代** · 第 38 行 `include` 为空，第 152–161 行已有独立个人例外区块。继续按区块维护最易审查。有明确复用需求后，再评估设备本地副本或客户端支持的包含机制。Clash/Mihomo 生成属于另案。[配置第 37–39 行](https://github.com/xnsn-kk/proxy-config/blob/01c5d92ccb3ce0427ee028e075e9d6f0a33f8655/xnsn%20%E7%9A%84%20Shadowrocket%E9%85%8D%E7%BD%AE.conf#L37-L39) · [个人例外位置](https://github.com/xnsn-kk/proxy-config/blob/01c5d92ccb3ce0427ee028e075e9d6f0a33f8655/xnsn%20%E7%9A%84%20Shadowrocket%E9%85%8D%E7%BD%AE.conf#L152-L161)
- **收益、风险与验证** · 拆分可减少重复维护，但会引入下载、缓存和覆盖顺序问题。先在两端验证冷启动、缺失引用、更新复用和个人例外优先顺序。使用合成的私有域名样例。
- **回滚与决策** · 恢复自包含文件和设备备份，保留设备上的个人例外副本。只有在用户有复用需求时启动。
