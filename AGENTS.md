# Shadowrocket 配置维护规范

## 接到修改需求后

1. 阅读本文件、[PREFERENCES.md](PREFERENCES.md) 和现有配置。从最新的 \`main\` 建立独立的 \`codex/\` 分支，记录审查基线。涉及新指令时核对上游文档及客户端版本。
2. 检查受影响的服务、域名、规则前后顺序、远程依赖、策略组及默认出口。DNS、IPv6、TUN 或测速变更还要考虑两端网络行为和耗电。
3. 只修改本次需求涉及的配置。将长期偏好同步到 [PREFERENCES.md](PREFERENCES.md)。遇到与当前行为不一致的发现，记录在 [OPTIMIZATION.md](OPTIMIZATION.md)，以便按项验证。
4. 执行 `python3 -B -m unittest discover -s scripts`、\`python3 -B scripts/check_config.py\`、\`python3 -B scripts/check_config.py --check-remote\` 和 \`git diff --check\`。首次引入新语法时同步补充检查器和回归用例。
5. 更新 [CHANGELOG.md](CHANGELOG.md)，写明原因、具体改动、验证范围和回滚方式。分别报告静态检查、远程列表和 iOS／macOS 真机结果。
6. 检查暂存差异后提交并推送独立分支，向 \`main\` 创建 Pull Request。等待 CI，报告失败或待验证项。用中文简洁说明修改内容、潜在影响、测试结果和回滚方法。由仓库所有者决定合并。

## 配置约束

- 设备使用 \`main\` 上现有的 \`xnsn 的 Shadowrocket配置.conf\`。保留文件名和 \`update-url\`。地址中的空格和非 ASCII 字符保留 URL 编码。
- iOS 和 macOS 共用配置。优先维持稳定、低耗电的分流，保留个人规则和高级组。节点订阅由设备管理，可同时添加多个。AI 和重要账号优先选用稳定、可核对的出口。
- MITM、第三方脚本和复杂重写默认关闭。涉及这些功能时，先确认用户需求及两端支持，再作为独立变更评审。
- 对规则和策略组核对拼写、大小写、循环引用、默认索引和候选顺序。核对个人例外、LAN／国内规则、\`GEOIP,CN,DIRECT\`、下载规则和 \`FINAL,PROXY\` 的关系。静态检查能找到相同匹配条件，跨列表覆盖还需检查正文和命中日志。
- 优先引用格式匹配、来源可追溯的公开规则。查阅许可及来源说明。改动远程来源时用 GET 验证最终 HTTP 状态和正文类型，查验规则覆盖和差异，在 README 保留必要归属。
- 订阅 URL、Token、节点密码、私钥、私人域名以及包含这些信息的日志和截图只留在设备本地。提交、PR 和 CI 使用公开配置和脱敏验证数据。导出配置作备份时，也留意捆绑的节点和证书。
- 已发布问题用反向提交回滚。随后从设备配置页更新，复查常用服务命中。急需恢复时，先启用设备上已经验证的备份。
