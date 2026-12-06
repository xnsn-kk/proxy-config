# Shadowrocket 配置维护规范

## 接到需求后

1. 阅读 Issue、[个人分流偏好](docs/PREFERENCES.md)、[决策记录](docs/DECISIONS.md)、现有配置和相关提交。修改前在 `main` 上执行 `git pull --ff-only origin main`，保留已有本地修改，并记录审查基线。
2. 用户和 ChatGPT 研究、讨论并确认范围。研究结论和聊天本身不构成授权。已确认的 GitHub Issue 应记录范围、非目标、约束、验收标准及引用。用仓库文档、Issue 和 PR 交接，避免依赖聊天历史。
3. 实施 GitHub Issue 时，从同步后的 `main` 创建独立 `codex/` 分支。按 Issue 做最小改动，核对服务、域名、规则顺序、远程依赖、策略组及默认出口。涉及 DNS、IPv6、TUN 或测速时，记录两端的兼容性、失效恢复和耗电验证。日常简单维护沿用现有直推流程，前提是用户已授权直接发布且任务未要求 PR。DNS、架构和大范围规则调整走独立 PR。
4. 审查或提案发现的问题记录到 [OPTIMIZATION.md](OPTIMIZATION.md)，候选方案按 [路线图](docs/ROADMAP.md) 逐项授权实施。维护框架变更用 Git 差异和文件哈希核对生产文件的路径、字节与更新地址。
5. 提交前运行下列命令。首次引入新语法时，先核对手册与两端客户端版本，再扩展检查器及回归用例。静态检查失败、提交差异越界、或本次必需的外部验证未完成时，暂停提交和推送并说明原因。远程结果未确认时复查，按改动范围判断验证是否为交付所必需。

   ~~~sh
   python3 -B -m unittest discover -s scripts
   python3 -B scripts/check_config.py
   python3 -B scripts/check_config.py --check-remote
   git diff --check
   ~~~

   新增的本仓库规则随候选提交交付。提交前可用 `--check-remote --own-rules-ref worktree` 检查第三方地址与本地列表。推送后用 `--check-remote --own-rules-ref <候选提交 SHA>` 检查公开的候选文件，正式发布后应核验原有 main 地址。

6. 更新 [CHANGELOG.md](CHANGELOG.md)，记录原因、改动、验证和回滚。长期偏好由已确认的决策更新。检查暂存差异后提交并推送，创建关联 Issue 的 PR，查看 CI 并用中文报告范围、风险、静态结果、远程结果、两端真机结果和回滚方法。
7. ChatGPT 或用户评审，用户决定合并、发布和设备更新时间。禁止自动合并、自动发布及强制推送。合并后按需更新决策、偏好和变更记录。已发布的问题用反向提交撤回，再从设备配置页更新并复查命中。需要马上恢复时，先启用设备上验证过的本地备份。

## 配置约束

- 手选默认偏好为 Netflix、Disney、HBO、Bahamut 使用美国节点，YouTube 使用日本节点，Gemini 使用日本高级，Claude、Muse、Grok 使用美国高级。OpenAI 沿用美国高级。可选节点和当前订阅由用户在两端管理。Muse 规则须先确认产品标识，Copilot 默认出口须另行确认。 [个人分流偏好](docs/PREFERENCES.md)
- `rules/overrides/` 管理已经公开的个人覆盖，`rules/custom/` 管理专属规则，`rules/managed/` 保存需要过滤、转换或固定版本的上游。自主列表的文件、引用与策略一起交付。规则新增、删除、过滤、许可记录及真机更新见 [规则目录](rules/README.md) 和 [README](README.md)。

- 设备使用 `main` 上现有的 `xnsn 的 Shadowrocket配置.conf`。发布路径和 `update-url` 保持固定，地址中的空格和非 ASCII 字符保留 URL 编码。
- iOS 和 macOS 尽量共用配置。稳定、低耗电、低维护优先，保留个人规则和高级组。订阅由设备管理，可添加多个。AI 和重要账号优先选用稳定、可核对的出口。
- MITM、第三方脚本、复杂重写和全局屏蔽 QUIC 默认停用。需要调整时，先确认用户需求及两端支持，再单独评审。
- 核对策略名大小写、循环引用、默认索引和候选顺序。检查个人例外、LAN、国内规则、`GEOIP,CN,DIRECT`、下载规则和 `FINAL,PROXY` 的关系。静态检查可检测相同条件，跨列表覆盖还需核对正文和命中日志。
- 优先使用格式匹配、来源可追溯的公开规则。更改远程来源前查阅许可、来源声明和维护记录，使用 GET 核实最终状态、正文格式和规则差异，并记录归属。
- 订阅地址、凭据、私人节点与域名、原始聊天及含这些信息的日志、截图或设备备份留在本地。提交、PR 和 CI 只使用公开配置与脱敏验收材料。导出前检查是否捆绑节点和证书。
