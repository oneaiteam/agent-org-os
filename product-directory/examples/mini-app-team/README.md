# 示例：一人 + 3 个 AI 做一个小应用（虚构）

[English translation](../../en/examples/mini-app-team/README.md)

> **本示例的团队和协作过程完全虚构。** 团队、项目、日期、Issue、PR 编号都是编的，只用来演示规则怎么落地。成员只用角色名：负责人、调度、开发、内容。
> **「读书清单」的代码是真的，可以直接运行**，见下面「运行读书清单」。

## 背景

- **项目**：一个本地运行的小工具「读书清单」（reading-list）：命令行添加、列出、标记读完。
- **团队**：负责人（一个人）+ 调度（AI）+ 开发（AI）+ 内容（AI）。
- **时间线**：第 1 天到第 4 天，到「标记读完」合并、三个命令都可用为止。为演示方便，时间写成 `UTC+9`。
- **Issue 形式**：这个小队不用 GitHub，Issue 存在 `issues/` 目录下的 Markdown 文件里，标签写在文件开头。

## 运行读书清单

需要 Python 3.8 或更新版本，只用标准库，不用安装任何东西。在本目录（`examples/mini-app-team/`）下运行：

```bash
python3 -m reading_list add "示例书 A"     # 添加一本书
python3 -m reading_list list              # 列出全部书目和是否读完
python3 -m reading_list done 1            # 把编号 1 的书标记为读完
python3 -m reading_list add "书名" --author "作者"   # 可选：同时记作者
python3 -m unittest                       # 运行测试
```

实际运行的输出：

```text
$ python3 -m reading_list add "示例书 A"
已添加：示例书 A
$ python3 -m reading_list list
1. [ ] 示例书 A
共 1 本，已读 0 本
$ python3 -m reading_list done 1
已标记读完：示例书 A
$ python3 -m reading_list list
1. [x] 示例书 A
共 1 本，已读 1 本
```

- 数据存在当前目录下的 `reading_list.json`；想换位置，设置环境变量 `READING_LIST_FILE`。试完可以删掉这个文件重新开始。
- `list` 里每行开头的数字是编号，`[ ]` 表示未读，`[x]` 表示已读。
- 重复添加同一本书会输出「已存在：…」，退出码为 1，不会重复保存。
- 如果你的系统里 `python` 就是 Python 3，也可以把 `python3` 换成 `python`。

## 发生了什么

| 顺序 | 事件 | 看哪里 |
| --- | --- | --- |
| 1 | 负责人定方向：先做命令行版，不联网、不发布 | [memory/decisions.md](memory/decisions.md) D-001 |
| 2 | 调度拆成 3 个任务，写清交付物和完成标准 | [issues/001](issues/001-搭建项目骨架.md)、[002](issues/002-添加和列出书目.md)、[003](issues/003-项目介绍草稿.md) |
| 3 | 开发认领 001，做完开 PR，追加交接 | [docs/handoff.md](docs/handoff.md) 第 1 条 |
| 4 | 调度评审 001：低风险文档和骨架，检查通过；负责人此前授权调度合并低风险，于是调度合并 | 001 的评论、D-002 |
| 5 | 开发做 002，PR 被调度退回一次（缺测试证据），补上后通过 | [issues/002](issues/002-添加和列出书目.md) 评论 |
| 6 | 内容做 003 介绍草稿，主动起草了一条发布帖，触发**审批关口**：对外发布要负责人批准 | [issues/004](issues/004-是否发布介绍帖.md) |
| 7 | 负责人决定：**先不发布**，等功能做完再说；调度当天记入决策日志 | 004 的决定结果、D-003 |
| 8 | 调度写第 3 天日志，汇总进展和下一步 | [logs/2026-01-03.md](logs/2026-01-03.md) |
| 9 | 第 4 天开发完成「标记读完」005，附命令和测试输出；调度评审通过，负责人批准后合并 | [issues/005](issues/005-标记读完.md) |
| 10 | 负责人审阅介绍草稿，请内容补上 `done` 的用法；内容改好后再请负责人审 | [issues/003](issues/003-项目介绍草稿.md) 第 4 天的评论 |
| 11 | 调度写第 4 天日志：三个命令都已可用；介绍帖仍按 D-003 等介绍草稿审过再开决定卡 | [logs/2026-01-04.md](logs/2026-01-04.md) |

故事到第 4 天结束，这时 `add`、`list`、`done` 三个命令都已完成并合并，和本目录里的代码一致。001、002 是第 1、2 天的任务，它们评论里的命令输出是用这份最终代码实际运行后贴上的，所以测试数是最终的 6 个，比当时多；两处都有注明。

## 目录

```text
mini-app-team/
├── README.md                  本页
├── AGENTS.md                  这个小队的根目录规则（由模板填写而成）
├── .github/
│   ├── ISSUE_TEMPLATE/        复制来的 Issue 模板
│   └── pull_request_template.md
├── issues/                    5 条任务 / 决定（用 Markdown 代替 GitHub Issue）
├── docs/
│   ├── handoff.md             交接记录
│   └── roles/                 4 张角色卡
├── memory/decisions.md        决策日志（3 条决定，其中 1 条是授权）
├── logs/
│   ├── 2026-01-03.md          第 3 天的每日日志
│   └── 2026-01-04.md          第 4 天的每日日志
├── reading_list/              读书清单代码（Python 标准库）
│   ├── __init__.py
│   ├── __main__.py            python3 -m reading_list 的入口
│   └── cli.py                 add / list / done 三个命令
└── tests/
    └── test_reading_list.py   6 个测试，python3 -m unittest 运行
```

## 检查协作记录的格式

在整个包的根目录运行，可以检查本示例的交接、决策日志和每日日志格式：

```bash
python3 scripts/check_logs.py examples/mini-app-team
```

如果示例所在的目录是 git 仓库（或者示例在某个 git 仓库里面），还可以对比 git 历史，检查旧记录有没有被修改或删除：

```bash
python3 scripts/check_append_only.py examples/mini-app-team
```

本包本身不带 git 历史，这时会提示跳过，不算失败。

## 这个示例想说明的三件事

1. **任务写成品**：每条 Issue 都写了交付物、审核人和完成标准，AI 不用反复问「做到什么程度」。
2. **交接让下一班接得上**：每条交接都有「下一步」和「卡在哪」。
3. **审批关口拦住对外动作**：内容成员起草发布帖没有错，但只能停在草稿，等负责人决定。
