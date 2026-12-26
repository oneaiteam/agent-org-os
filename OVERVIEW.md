# 说明：智能体组织操作系统 v0（一页）

**中文** · [English](OVERVIEW.en.md)

> 许可证：MIT License，见 [LICENSE](LICENSE)。

## 这是什么

让「一个人 + 一支 AI 团队」像公司一样运转的一套规则和模板：**角色、任务、交接、审批、记忆**。不依赖任何特定 AI 工具，放进任何 Git 仓库就能用。

产品起步先服务**同时使用多个 AI 智能体的独立开发者**。

## 包含什么

| 部分 | 文件 | 内容 |
| --- | --- | --- |
| 入口 | `README.md`、`README.md`（英文）、`README.zh.md`（中文） | 英文和中文：是什么、给谁用、5 分钟上手、定位与不同、目录地图、状态与许可 |
| 一页说明 | `OVERVIEW.md`、`OVERVIEW.en.md` | 本页和它的英文版 |
| 协作规则 | `protocol/collaboration.md` | 三类角色（负责人 / 调度 / 专员）、协作板四层、任务生命周期与认领、Issue/PR 约定、风险分级与合并、交接、审批点、决策日志、每日自主推进循环、熔断、防撞车、安全底线 |
| 模板 | `templates/AGENTS.md` | 项目根目录规则，填空即用 |
| | `templates/handoff.md` | 交接日志 |
| | `templates/ISSUE_TEMPLATE/task.md` | 执行任务模板（负责人、交付物、审核人、截止时间、状态） |
| | `templates/ISSUE_TEMPLATE/decision.md` | 请负责人决定的决定卡 |
| | `templates/github/pull_request_template.md` | PR 模板（做了什么、为什么、证据、风险等级、自检） |
| | `templates/labels.md` | 标签清单和建标签命令 |
| | `templates/decisions.md` | 决策日志 |
| | `templates/daily-log.md` | 每日日志 |
| | `templates/role-card.md` | 角色卡 / 任务卡 |
| 脚本 | `scripts/init.sh` | 初始化：一条命令建目录、复制全部模板到你的项目（默认中文，`--lang en` 复制英文模板） |
| | `scripts/check_logs.py` | 检查交接、决策日志、每日日志的格式（提示默认中文，`--lang en` 用英文） |
| | `scripts/check_append_only.py` | 用 git 历史检查交接、决策日志、每日日志的旧记录有没有被修改或删除（提示默认中文，`--lang en` 用英文） |
| CI | `.github/workflows/ci.yml` | 基础 CI：运行格式检查、只追加检查、初始化脚本试跑、示例的测试和试跑 |
| 英文版 | `en/` | `en/protocol/collaboration.md`、`en/templates/`（9 个模板）、`en/examples/mini-app-team/`（示例说明和文档），目录结构和中文一一对应 |
| 示例 | `examples/mini-app-team/` | 虚构的「一人 + 调度 + 开发 + 内容」小队，4 天里做一个「读书清单」命令行小工具：5 条任务 / 决定、11 条交接、3 条决策（含一次授权）、一道发布审批关口、2 份每日日志、4 张角色卡，以及**能真正运行的读书清单代码和 6 个测试** |

协作规则根据一支「一个人 + 一支 AI 团队」的实际做法整理：组织级规则、协作协议、Git 流程、评审和合并、自动推进、协作机制北极星、安全规则、记忆机制和各类模板。已改写成通用角色名，去掉了具体人名、账号、工具清单和内部信息。

## 怎么用

先克隆本仓库：`git clone https://github.com/oneaiteam/agent-org-os.git`。完整步骤见 [README.zh.md](README.zh.md) 的「5 分钟上手」。

1. 在你的项目根目录运行初始化脚本（假定本仓库克隆在你的项目旁边；否则把 `../agent-org-os` 换成克隆目录的实际路径）：

   ```bash
   bash ../agent-org-os/scripts/init.sh .
   bash ../agent-org-os/scripts/init.sh . --lang en    # 英文模板
   ```

2. 填 `AGENTS.md` 的项目信息和角色表，以 `docs/roles/role-card.md` 为底稿给每个 AI 写角色卡。
3. 开第一件任务，写清交付物、审核人和完成标准。
4. 对每个 AI 说：「先读 `AGENTS.md`、`memory/decisions.md` 和 `docs/handoff.md` 末尾，再开始。」
5. 定期检查协作记录的格式：

   ```bash
   python3 ../agent-org-os/scripts/check_logs.py .
   ```

   项目是 git 仓库时，再检查旧记录有没有被修改或删除：

   ```bash
   python3 ../agent-org-os/scripts/check_append_only.py .
   ```

   两个检查脚本想看英文提示，加 `--lang en`。想看英文模板或英文规则，打开 `en/templates/`、`en/protocol/collaboration.md`；英文一页说明见 `OVERVIEW.en.md`。

6. 先看一遍 `examples/mini-app-team/README.md`，对照示例理解审批关口和交接怎么写；在示例目录运行 `python3 -m reading_list list` 和 `python3 -m unittest` 试一下代码。

## 已知缺陷

- **格式检查脚本只查格式**：不判断内容是否真实，也不检查 Issue、PR、角色卡、标签。
- **只追加检查的局限**：需要 git 历史，而且只能发现提交之间或提交到工作区之间的改动。
   - 旧记录在两次提交之间被改了、后来又改回原样，而中间状态没有提交：查不出来。
   - git 历史被改写（例如 rebase、force push）后，改写前的版本可能已经不在历史里，那时的修改或删除可能漏查。
   - 没有可用的 git 历史，或仓库是浅克隆时，检查会跳过，退出码 0；跳过不等于通过。CI 里这一步依赖 `fetch-depth: 0`。
   - 每日日志模板的占位行提交后不能直接改写。
- **CI 配置已在 GitHub Actions 上运行并通过**：push 和 pull_request 两次都通过。
- **刚初始化的项目只有模板占位**：交接和决策日志里的占位记录（日期是 `YYYY-MM-DD`）会被检查脚本跳过并提示，第一条真实记录写好后要删掉占位。
- **示例早期任务的测试输出**：故事已补到第 4 天，和代码一致；但 001、002 里的测试输出仍是用最终代码跑的，测试数是 6 个，比当时多，已在文件里注明。示例故事在第 4 天结束时，介绍草稿还在等负责人再审，介绍帖也还没再开决定卡。
- **示例用 Markdown 代替 GitHub Issue**：没有演示 GitHub 上真实的标签切换和 PR 页面。
- **部分规则做了简化和取舍**：例如交接时间从统一 UTC 改成「写明时区」，合并授权改成「起步由负责人批准、可放开给调度」。
- **英文版的限制**：读书清单代码的输出是中文，英文示例原样引用并注明意思；CI 的步骤名是中文。翻译没有经过母语审校。也没有针对具体 AI 工具（各家规则文件名不同）的接入说明。
- **「定位与不同」的六条不同点尚未经过外部用户验证**。
- **许可证：MIT License**，见 [LICENSE](LICENSE)。
- Mermaid 流程图在不支持 Mermaid 的阅读器里只显示为代码块。

## 下一步

1. 视需要：扩展格式检查到 Issue / 决定卡和相对链接；请母语者审校英文。
2. 许可证：MIT License，见 [LICENSE](LICENSE)。
