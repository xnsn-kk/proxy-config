# Shadowrocket 个人配置

此仓库维护 iPhone 和 Mac 共用的分流配置。GitHub 的 `main` 分支是设备的更新来源。

## 在 Shadowrocket 中导入和更新

1. 已有配置时，先导出或复制一份本地备份。
2. 在「配置」页面使用添加远程配置的入口，粘贴下面的地址。若现有配置仍从旧模板更新，请使用此地址重新添加，并在验证后切换到新条目。两端不同版本的菜单名称可能略有差异。

   ```text
   https://raw.githubusercontent.com/xnsn-kk/proxy-config/refs/heads/main/xnsn%20%E7%9A%84%20Shadowrocket%E9%85%8D%E7%BD%AE.conf
   ```

3. 选用导入的配置，把「全局路由」设为「配置」。机场订阅在各设备的节点管理界面单独添加和更新。私人订阅地址只保存在设备上。
4. 后续提交合并到 `main` 后，在两台设备的「配置」页面对该条目执行「更新」。如果远程规则也有独立更新入口，检查各规则集是否下载成功。先在一台设备上查看国内直连、海外代理和常用服务的命中日志，再更新另一台。

## 配置结构

| 区段 | 用途 |
| --- | --- |
| `[General]` | 更新地址、DNS、IPv6、TUN 旁路等通用选项 |
| `[Proxy]` | 当前没有内嵌节点，保留原模板的示例注释 |
| `[Proxy Group]` | 服务手选组、地区自动测速和故障切换组 |
| `[Rule]` | 服务规则、局域网和国内直连规则、下载规则和代理兜底 |
| `[Host]` | 本地主机映射 |

## 从 Clash 迁移的分流例外

- 自定义直连使用精确域名或域名后缀，放在通用规则之前。原测速域名 `ip.net.coffee` 明确走首页所选代理。
- 中国区 Microsoft Store 和已核对的 Steam 国区域名优先直连，即使手动把 Microsoft 或 Steam 组切到代理，仍保留这些直连例外。Steam 通用规则仍处理商店等其他请求。
- 私人 Emby 入口和内部域名应加在设备本地配置的 `[Rule]` 开头。精确的 Emby 规则应排在重叠的直连后缀之前。切换本地副本后，远程配置更新需要另行同步。
- Clash 的 `.mrs`、节点订阅与健康检查、DNS 模式和通用策略组需要单独评估。当前继续使用原有 LAN、ChinaMax、GEOIP 和最终代理规则。迁移 Gemini 或 Apple 的 AI 路由时，要先核对通用 Google/Apple 规则的命中，以及共享域名的覆盖范围。[Mihomo 规则集格式](https://wiki.metacubex.one/en/config/rule-providers/) · [国区域名来源](https://github.com/MetaCubeX/meta-rules-dat/tree/meta/geo/geosite)

## 第一阶段审查

审查基于 `d69407935c11b4a5fd07627a7119cdb77012887d`。25 个旧链接跟随重定向后均返回网页 HTML。同路径的 GitHub Raw 地址均返回 HTTP 200，其中 23 份为带类型的规则列表，Apple 和 ChinaMax 的两份域名列表使用 `DOMAIN-SET`。目标配置地址也返回 HTTP 200。

- 策略组引用按定义拼写对齐，包含 Telegram 的四个 `(Fallback)` 候选。候选顺序、默认选项和测速间隔沿用原配置。地区组依靠当前设备节点名称匹配，实际成员取决于本地订阅。
- 原顺序为业务规则、局域网和国内规则、`GEOIP,CN,DIRECT`、下载规则、`FINAL,PROXY`。涉及重叠的请求可能先命中前面的规则，尤其是 Google 与其他服务及国内规则与下载规则，后续应结合两端日志再调整。
- 后续可分批验证主备机场筛选、OpenAI 和 Gemini 稳定选路、常用服务分流、DNS 与测速。当前 DNS 包含 DoH、明文 DNS 和系统回退，地区自动组的测试间隔为 600 秒。具体解析路径、测速触发和耗电需要真机观察。
- 此次验证覆盖 Git 差异、静态引用、HTTP 和规则文本。iOS 与 macOS 真机的更新、缓存、解析及实际命中尚未测试。设备需要能访问 GitHub Raw，恢复规则加载后部分流量可能从兜底切回原本配置的服务策略。

## 回滚

- **单台设备**：在「配置」中启用已经备份的版本，确认「全局路由」仍为「配置」。也可以从 GitHub 历史下载已验证提交中的 `.conf` 并作为本地文件导入，避免远程更新立即覆盖临时回滚。
- **两台设备统一回滚**：在 GitHub 上对产生问题的提交或合并请求创建反向提交，经核对后合并到 `main`。如旧版本含失效更新地址或规则源，只撤回问题改动并保留可用地址。随后在两台设备更新并复查命中日志。具体版本见 [更新日志](CHANGELOG.md)。

## 来源与许可

基础模板来自 [airportchat/airport_cn 的离港懒人 Shadowrocket 配置](https://github.com/airportchat/airport_cn/tree/main/Shadowrocket配置)。截至 2026-12-06，上游根目录和 README 未见明确许可，GitHub 许可接口返回 404。模板的再发布授权仍需向原作者确认。

规则来自 [blackmatrix7/ios_rule_script](https://github.com/blackmatrix7/ios_rule_script)，GitHub 将该仓库许可识别为 GPL-2.0。本仓库以远程 URL 引用规则。Apple 和 ChinaMax 列表类型以对应的上游说明为准。[Apple](https://github.com/blackmatrix7/ios_rule_script/tree/master/rule/Shadowrocket/Apple) · [ChinaMax](https://github.com/blackmatrix7/ios_rule_script/tree/master/rule/Shadowrocket/ChinaMax)
