# 「智能体组织操作系统」免费核心：上手说明

> 许可证：MIT License，见 [`product-directory/LICENSE`](product-directory/LICENSE)。
> 前 6 周只做免费核心、不开收款；不启用 Sponsors。本文不写任何价格。
下文的「解压目录」指本仓库里的 `product-directory/`。

## 结论先说

- **给谁用**：同时使用多个 AI 智能体的独立开发者；一个人经营、用 AI 做内容和运营的人也直接能用。
- **怎么装**：不用安装软件、不联网。在自己的项目根目录运行一条 `bash <解压目录>/scripts/init.sh .`，得到 7 个目录、9 个模板文件。实测通过，退出码 0。
- **第一步**：填 `AGENTS.md` → 写角色卡 → 开第一件任务 → 把交接和决策日志里的占位换成第一条真实记录 → 对 AI 说开工口令 → 跑两个检查。实测从初始化到第一次提交、两项检查通过，全程跑通。
- **交出什么**：一个能让多个 AI 按同一套规则干活的项目骨架（规则、角色卡、任务、交接、决策、每日日志、模板），加上两项可重复运行的检查结果。
- **手工复制日期**：现在的手工复制命令用 `sed` 复制每日日志，同时把第一行的 `YYYY-MM-DD` 换成当天日期，中文、英文按本文手工复制后格式检查都直接通过（退出码 0）。修改前的版本手工复制后第一行仍是 `YYYY-MM-DD`，格式检查失败（退出码 1）。详见 2.3。
- **已知限制**：CI 已在 GitHub Actions 上跑过并通过。详见第 5 节。

---

## 1. 给谁用

依据 README.md「适合谁」：

- **首要用户：同时使用多个 AI 智能体的独立开发者。** 几个 AI 编程工具或智能体同时开着，各干各的、互相不知道进度，还会抢着改同一处文件。这套系统用 Git 仓库里的文件（Issue、PR、交接日志、决策日志）当共用协作板，让它们按同一套规则干活，人只在关键处拍板。
- **也能直接用：一个人经营、同时用 AI 做内容和运营的人。** 把「开发」角色换成「内容」「运营」即可。
- **最小团队**：负责人（人）+ 1 个 AI，这个 AI 同时当调度和专员。常见配置是负责人 + 调度 + 2～4 个专员（`protocol/collaboration.md` 第 1 节）。

它不是多智能体运行框架，不调用任何模型，也不绑定某个 AI 工具。前提只有两样：一个 Git 仓库（本地或 GitHub 都行），至少一个常用的 AI 工具。

## 2. 怎么装

### 2.1 准备

拿到解压目录，也就是本仓库里的 `product-directory/`。
- 需要：bash、Python 3（两个检查脚本只用标准库）、git（只追加检查要用 git 历史；没有也能跳过）。
- 进入你自己的项目根目录。项目还不是 Git 仓库时，先 `git init`（只在本地，不推送）；只追加检查要靠 git 历史，初始化前建好仓库后面少一步。

### 2.2 一条命令初始化（推荐）

```bash
bash <解压目录>/scripts/init.sh .
```

想用英文模板，加 `--lang en`：

```bash
bash <解压目录>/scripts/init.sh . --lang en
```

其他参数（来自 `scripts/init.sh --help`）：`--force` 覆盖已存在的同名文件（默认跳过不覆盖）；`--date YYYY-MM-DD` 指定每日日志日期（默认今天）；`-h` 或 `--help` 显示用法。

**实测输出**（在新建的本地 git 仓库里运行）：

```text
$ bash <解压目录>/scripts/init.sh .
初始化：<本次试跑的项目目录>
模板来源：<解压目录>/scripts/../templates
  [建目录] docs/
  [建目录] docs/roles/
  [建目录] memory/
  [建目录] logs/
  [建目录] .github/
  [建目录] .github/ISSUE_TEMPLATE/
  [建目录] issues/
  [新增]   AGENTS.md
  [新增]   docs/handoff.md
  [新增]   docs/roles/role-card.md
  [新增]   memory/decisions.md
  [新增]   logs/2026-12-12.md
  [新增]   .github/ISSUE_TEMPLATE/task.md
  [新增]   .github/ISSUE_TEMPLATE/decision.md
  [新增]   .github/pull_request_template.md
  [新增]   .github/labels.md

完成：新建目录 7 个，新增文件 9 个，覆盖 0 个，跳过 0 个。
下一步：打开 AGENTS.md 填项目信息和角色表；按 docs/roles/role-card.md 给每个成员写角色卡。
exit=0
```

补充实测：

| 情况 | 命令 | 实际结果 |
| --- | --- | --- |
| 英文模板 | `bash <解压目录>/scripts/init.sh . --lang en` | 提示为英文，「Done: 7 directories created, 9 files added, 0 overwritten, 0 skipped.」，日志为 `logs/2026-12-12.md`，首行 `# Daily log · 2026-12-12`，退出码 0 |
| 重复运行 | 在已初始化的目录再运行一次 | 9 个文件全部「[跳过]」，「完成：新建目录 0 个，新增文件 0 个，覆盖 0 个，跳过 9 个。」，退出码 0 |
| 错误语言 | `bash <解压目录>/scripts/init.sh run-bad --lang fr` | 输出「错误：--lang 只支持 zh 或 en，收到：fr」，退出码 1，没有建目录 |
| 指定日期 | `bash <解压目录>/scripts/init.sh ../run5 --date 2026-01-05` | 生成 `logs/2026-01-05.md` |
| 日期格式错 | `... --date 2026/01/05` | 输出「错误：--date 格式应为 YYYY-MM-DD，收到：2026/01/05」，退出码 1 |

### 2.3 手动复制（不用脚本时）

与 `README.md`「5 分钟上手」第 1 步里的手动复制代码块一致：

```bash
cp <解压目录>/templates/AGENTS.md ./AGENTS.md
mkdir -p docs docs/roles memory logs .github/ISSUE_TEMPLATE issues
cp <解压目录>/templates/handoff.md ./docs/handoff.md
cp <解压目录>/templates/role-card.md ./docs/roles/role-card.md
cp <解压目录>/templates/decisions.md ./memory/decisions.md
sed "1s/YYYY-MM-DD/$(date +%F)/" <解压目录>/templates/daily-log.md > ./logs/$(date +%F).md
cp <解压目录>/templates/ISSUE_TEMPLATE/*.md ./.github/ISSUE_TEMPLATE/
cp <解压目录>/templates/github/pull_request_template.md ./.github/
cp <解压目录>/templates/labels.md ./.github/labels.md
```

英文模板用 `README.en.md` 的写法，把上面的 `templates/` 换成 `en/templates/`：

```bash
cp <解压目录>/en/templates/AGENTS.md ./AGENTS.md
mkdir -p docs docs/roles memory logs .github/ISSUE_TEMPLATE issues
cp <解压目录>/en/templates/handoff.md ./docs/handoff.md
cp <解压目录>/en/templates/role-card.md ./docs/roles/role-card.md
cp <解压目录>/en/templates/decisions.md ./memory/decisions.md
sed "1s/YYYY-MM-DD/$(date +%F)/" <解压目录>/en/templates/daily-log.md > ./logs/$(date +%F).md
cp <解压目录>/en/templates/ISSUE_TEMPLATE/*.md ./.github/ISSUE_TEMPLATE/
cp <解压目录>/en/templates/github/pull_request_template.md ./.github/
cp <解压目录>/en/templates/labels.md ./.github/labels.md
```

每日日志那一行用 `sed` 复制，同时把第一行的 `YYYY-MM-DD` 换成当天日期（和 `init.sh` 一样只改第一行），所以手动复制后不用再改日期，格式检查可以直接通过。

**修改后实测**（按本节上面的命令，在新建的本地 git 仓库里执行，`<解压目录>` 换成实际路径）：

中文（2026-12-12 04:30 JST，命令取自本节上面的中文代码块）：

```text
$ cp <解压目录>/templates/AGENTS.md ./AGENTS.md
exit=0
$ mkdir -p docs docs/roles memory logs .github/ISSUE_TEMPLATE issues
exit=0
$ cp <解压目录>/templates/handoff.md ./docs/handoff.md
exit=0
$ cp <解压目录>/templates/role-card.md ./docs/roles/role-card.md
exit=0
$ cp <解压目录>/templates/decisions.md ./memory/decisions.md
exit=0
$ sed "1s/YYYY-MM-DD/$(date +%F)/" <解压目录>/templates/daily-log.md > ./logs/$(date +%F).md
exit=0
$ cp <解压目录>/templates/ISSUE_TEMPLATE/*.md ./.github/ISSUE_TEMPLATE/
exit=0
$ cp <解压目录>/templates/github/pull_request_template.md ./.github/
exit=0
$ cp <解压目录>/templates/labels.md ./.github/labels.md
exit=0
$ head -1 logs/$(date +%F).md
# 每日日志 · 2026-12-12
$ python3 <解压目录>/scripts/check_logs.py .
[提示] docs/handoff.md:26: 模板占位记录（日期还是 YYYY-MM-DD），未检查；第一条真实记录写好后请删掉或替换它
[提示] memory/decisions.md:7: 模板占位行（日期还是 YYYY-MM-DD），未检查；第一条真实决定写好后请删掉这一行
检查通过：3 个文件，0 个问题，2 条提示。
exit=0
```

9 条复制命令退出码都是 0；每日日志第一行已是 `# 每日日志 · 2026-12-12`，没有再改日期；格式检查直接通过，退出码 0。生成的文件和 `init.sh` 初始化的结果 `diff -r` 无差异。

英文（2026-12-12 04:30 JST，命令取自本节上面的英文代码块）：

```text
$ cp <解压目录>/en/templates/AGENTS.md ./AGENTS.md
exit=0
$ mkdir -p docs docs/roles memory logs .github/ISSUE_TEMPLATE issues
exit=0
$ cp <解压目录>/en/templates/handoff.md ./docs/handoff.md
exit=0
$ cp <解压目录>/en/templates/role-card.md ./docs/roles/role-card.md
exit=0
$ cp <解压目录>/en/templates/decisions.md ./memory/decisions.md
exit=0
$ sed "1s/YYYY-MM-DD/$(date +%F)/" <解压目录>/en/templates/daily-log.md > ./logs/$(date +%F).md
exit=0
$ cp <解压目录>/en/templates/ISSUE_TEMPLATE/*.md ./.github/ISSUE_TEMPLATE/
exit=0
$ cp <解压目录>/en/templates/github/pull_request_template.md ./.github/
exit=0
$ cp <解压目录>/en/templates/labels.md ./.github/labels.md
exit=0
$ head -1 logs/$(date +%F).md
# Daily log · 2026-12-12
$ python3 <解压目录>/scripts/check_logs.py --lang en .
[note] docs/handoff.md:26: template placeholder entry (date is still YYYY-MM-DD), not checked; delete or replace it once the first real entry is written
[note] memory/decisions.md:7: template placeholder row (date is still YYYY-MM-DD), not checked; delete this row once the first real decision is written
Check passed: 3 files, 0 problems, 2 notes.
exit=0
```

9 条复制命令退出码都是 0；每日日志第一行已是 `# Daily log · 2026-12-12`，没有再改日期；格式检查直接通过，退出码 0。生成的文件和 `init.sh --lang en` 初始化的结果 `diff -r` 无差异。

完整运行日志含执行时间，这里不列出本机路径。

两条「提示」是交接日志和决策日志里的模板占位，属于正常提示，不是错误（见 2.4）。

#### 修改前的失败记录（修改前的版本，不是现在这份）

下面是修改前的记录：当时手工复制每日日志的那一行是 `cp <解压目录>/templates/daily-log.md ./logs/$(date +%F).md`，复制后第一行仍是 `YYYY-MM-DD`，需要人事后再改日期。现在已经不需要这一步。

修改前的要求：**手动复制后必须把每日日志第一行的 `YYYY-MM-DD` 改成当天日期**，否则格式检查会失败。实测：

```text
# 复制后：
$ head -1 logs/2026-12-12.md
# 每日日志 · YYYY-MM-DD
$ python3 <解压目录>/scripts/check_logs.py .
[提示] docs/handoff.md:26: 模板占位记录（日期还是 YYYY-MM-DD），未检查；第一条真实记录写好后请删掉或替换它
[提示] memory/decisions.md:7: 模板占位行（日期还是 YYYY-MM-DD），未检查；第一条真实决定写好后请删掉这一行
[错误] logs/2026-12-12.md:1: 第一行应为「# 每日日志 · YYYY-MM-DD」（英文模板：「# Daily log · YYYY-MM-DD」）

检查未通过：3 个文件，1 个问题。
exit=1

# 把第一行改成当天日期后：
$ sed -i "1s/YYYY-MM-DD/$(date +%F)/" logs/$(date +%F).md
$ head -1 logs/2026-12-12.md
# 每日日志 · 2026-12-12
$ python3 <解压目录>/scripts/check_logs.py .
检查通过：3 个文件，0 个问题，2 条提示。
exit=0
```

英文模板手动复制同样失败：首行是 `# Daily log · YYYY-MM-DD`，`check_logs.py --lang en` 报「the first line should be "# Daily log · YYYY-MM-DD"」，退出码 1。

复核（2026-12-12 04:29 JST，在修改前的版本上按它 README 里原来的手工复制命令重跑）：中文每日日志第一行 `# 每日日志 · YYYY-MM-DD`，格式检查「检查未通过：3 个文件，1 个问题。」，退出码 1；英文第一行 `# Daily log · YYYY-MM-DD`，格式检查「Check failed: 3 files, 1 problem.」，退出码 1。与上面的记录一致。

用 `init.sh` 初始化时一直没有这个问题：脚本会把标题里的 `YYYY-MM-DD` 换成日期。

### 2.4 装好后先确认一次

```bash
python3 <解压目录>/scripts/check_logs.py .
```

刚初始化、还没写真实记录时的实测输出：

```text
[提示] docs/handoff.md:26: 模板占位记录（日期还是 YYYY-MM-DD），未检查；第一条真实记录写好后请删掉或替换它
[提示] memory/decisions.md:7: 模板占位行（日期还是 YYYY-MM-DD），未检查；第一条真实决定写好后请删掉这一行
检查通过：3 个文件，0 个问题，2 条提示。
exit=0
```

这两条「提示」是正常的：占位还在，第一条真实记录写好后要替换掉（见 3.4）。

## 3. 第一步做什么

按 README「5 分钟上手」第 2～8 步，下面每一步都在本地试跑过。

### 3.1 填 `AGENTS.md`

打开项目根目录的 `AGENTS.md`，填「这个项目」下的项目名、安装、运行、检查、完整协作规则，按团队增删「团队角色」表，并删掉顶部的复制说明注释。不知道的命令写「未知」，不要编。

试跑时填成：

```text
- 项目名：我的第一个项目（上手说明试跑用）
- 安装：未知
- 运行：未知
- 检查：尚无
- 完整协作规则：解压目录里的 protocol/collaboration.md
```

### 3.2 写角色卡

以 `docs/roles/role-card.md` 为底稿，每个 AI 成员复制一份并改名，例如 `cp docs/roles/role-card.md docs/roles/dev.md`，填角色、成员代号、类型、分支前缀、做中标签、负责、交付物、不做、每日节奏、汇报给谁。正式使用时每个 AI 成员一张；试跑只写了一张开发角色卡 `docs/roles/dev.md` 作为最小例子（代号 dev，分支前缀 `dev/`，做中标签 `做中:开发`）。

### 3.3 开第一件任务

按 `.github/ISSUE_TEMPLATE/task.md` 写第一件任务，写清交付物、审核人、完成标准。用 GitHub 就开 Issue；不用 GitHub 就存成 `issues/001-任务名.md`。

试跑存成 `issues/001-写项目README草稿.md`，开头是：

```text
# 001 写项目 README 草稿

标签：执行任务 · 待认领 · 风险:低

- **负责人（执行者）**：开发
- **交付物**：一份填好的项目 README 草稿，放在 `docs/README-draft.md`，能直接给负责人审
- **审核人**：调度
- **截止时间**：2026-12-13 18:00（UTC+9）
- **状态**：待认领
```

用 GitHub 的话，可以按 `.github/labels.md` 里的 `gh label create ...` 命令建标签。这一步要连到 GitHub 仓库，本次没有运行。

### 3.4 写第一条交接和第一条决定（替换占位）

- `docs/handoff.md`：把末尾日期为 `YYYY-MM-DD` 的占位记录换成第一条真实记录，标题格式 `## YYYY-MM-DD HH:MM（时区） · 谁 · 关联 Issue/PR`，下面四行「做了什么 / 做到哪 / 下一步 / 卡在哪」都要有，没有写「无」。
- `memory/decisions.md`：把日期为 `YYYY-MM-DD` 的占位行换成第一条真实决定，时间写明时区。
- **时区括号的写法**：写成「（UTC+9）」能通过 `check_logs.py`。写成「（Asia/Tokyo，UTC+9）」或「（UTC+9，Asia/Tokyo）」过不了格式检查（括号里只能是 UTC/GMT 偏移或短时区代号，不能夹地名）。地名可以另起一句说明，不要写进时区括号。

试跑写入的第一条交接：

```text
## 2026-12-12 04:25（UTC+9） · 调度 · 无 Issue

【调度】

- 做了什么：建立交接记录。此前没有交接记录。已写好第一件任务 issues/001-写项目README草稿.md。
- 做到哪：模板已初始化，AGENTS.md 已填写，开发角色卡已写好。
- 下一步：开发认领 001。
- 卡在哪：无
```

替换后检查，两条占位提示消失：

```text
$ python3 <解压目录>/scripts/check_logs.py .
检查通过：3 个文件，0 个问题。
exit=0
```

### 3.5 让 AI 开工

对每个 AI 工具说一句（README 原文）：

> 先读仓库根目录的 `AGENTS.md`、`memory/decisions.md` 和 `docs/handoff.md` 末尾，再开始做。

之后每次收工，它在 `docs/handoff.md` 末尾追加一条交接。这一步依赖具体 AI 工具，本次没有接真实 AI 工具试；只模拟了「开发」收工后追加一条交接，再跑检查（见 3.6）。

### 3.6 提交一次，再跑两项检查

只追加检查要有 git 历史，所以先在本地提交一次（不推送）：

```bash
git add -A
git commit -m "chore: 初始化并写入第一件任务"
python3 <解压目录>/scripts/check_logs.py .
python3 <解压目录>/scripts/check_append_only.py .
```

实测：

| 时点 | 格式检查 | 只追加检查 |
| --- | --- | --- |
| 刚初始化、还没提交 | 通过，0 个问题，2 条占位提示，退出码 0 | 「[跳过] .: git 仓库还没有任何提交，没有可比的 git 历史，跳过只追加检查」，退出码 0（跳过不等于通过） |
| 第一次提交后 | 通过，退出码 0 | 「只追加检查通过：4 个文件，0 个问题。」，退出码 0 |
| 模拟开发追加一条交接后（未提交） | — | 通过，退出码 0 |
| 故意改掉旧交接里的一句 | — | 「[错误] docs/handoff.md:32: 交接日志：… 旧记录被修改」，「只追加检查未通过：4 个文件，1 个问题。写错了请追加一条更正，不要改旧记录。」，退出码 1 |
| 还原后 | — | 通过，退出码 0 |

想看英文提示，两个检查都加 `--lang en`；实测分别输出「Check passed: 3 files, 0 problems.」和「Append-only check passed: 4 files, 0 problems.」。

### 3.7 先看一个成品（可选）

打开 `<解压目录>/examples/mini-app-team/README.md`：一个虚构的「一人 + 3 个 AI」小队，包含 Issue、交接、一次评审退回、一次决定和一道审批关口。示例代码实测：

```text
$ python3 -m reading_list list
暂无书目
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
$ python3 -m unittest
......
----------------------------------------------------------------------
Ran 6 tests in 0.010s

OK
```

（试跑后生成的 `reading_list.json` 已删除。示例输出是中文。）

## 4. 交出什么

### 4.1 免费核心本身包含

| 部分 | 内容 |
| --- | --- |
| 入口 | `README.md`、`README.en.md`、`OVERVIEW.md`、`OVERVIEW.en.md` |
| 协作规则 | `protocol/collaboration.md` 及英文版 `en/protocol/collaboration.md` |
| 模板 | 中文 `templates/` 和英文 `en/templates/` 各 9 个：AGENTS、交接日志、角色卡、决策日志、每日日志、任务 Issue、决定卡、PR 模板、标签清单 |
| 脚本 | `scripts/init.sh`、`scripts/check_logs.py`、`scripts/check_append_only.py` |
| 示例 | `examples/mini-app-team/` 及英文版 `en/examples/mini-app-team/`，附可运行的读书清单代码和 6 个测试 |
| CI 配置 | `.github/workflows/ci.yml`（已在 GitHub Actions 上运行并通过） |

### 4.2 使用者按本文做完第一步后，项目里有

- `AGENTS.md`：填好的项目规则和角色表。
- `docs/roles/`：每个 AI 成员一张角色卡。
- 第一件任务：GitHub Issue，或 `issues/001-任务名.md`。
- `docs/handoff.md`：第一条真实交接。
- `memory/decisions.md`：第一条真实决定。
- `logs/YYYY-MM-DD.md`：当天的每日日志（标题已是日期）。
- `.github/`：Issue 模板、PR 模板、标签清单。
- 两项检查结果：格式检查、只追加检查的输出和退出码，可作为「说做完了」的证据。

之后的日常循环：AI 每次开工读规则、决策日志和交接末尾，领任务，收工追加交接；对外、花钱、发布、高风险改动一律写决定卡，等负责人批准。

## 5. 已知限制（如实记录）

1. **手工复制日期（已修正）**：修改前的版本按 README 的手动命令复制后，每日日志第一行仍是 `YYYY-MM-DD`，格式检查失败（退出码 1）；把第一行改成当天日期后通过，中英文模板都如此。现在把这一行改成 `sed`，复制时同时替换第一行的日期；按本文手工复制，中文、英文格式检查都直接通过（退出码 0）。模板和检查脚本没有改。用 `init.sh` 一直不会遇到这个问题。
2. **CI 已在 GitHub Actions 上跑过。** push 和 pull_request 两次都通过，8 个检查步骤都成功。CI 步骤名是中文。
3. **示例输出是中文**，英文示例原样引用并注明意思。
4. **英文未经母语审校**。英文文本已按 11 条审校意见改过（只改了 `README.en.md` 和 `OVERVIEW.en.md`）。
5. **刚初始化时只有模板占位**：交接和决策日志里的占位会被提示跳过，第一条真实记录写好后要替换掉。
6. **只追加检查的局限**：看不到两次提交之间改了又改回的中间状态；git 历史被改写后可能漏查；没有 git 历史或浅克隆时跳过，退出码 0，跳过不等于通过。
7. **格式检查只查格式**：不判断内容真假，也不检查 Issue、PR、角色卡、标签。
8. **没有针对具体 AI 工具的接入说明**（各家规则文件名不同）。
9. **许可证：MIT License**，见 [`product-directory/LICENSE`](product-directory/LICENSE)。

## 6. 本文不做的事

- 不写价格，不做价格承诺；不写收款或打赏入口。
- 许可证：MIT License，见 [`product-directory/LICENSE`](product-directory/LICENSE)。
- 本文不收款，也不要求注册账号。
- 不写成员名、个人身份和账号信息。

---

## English summary

> License: MIT License, see [`product-directory/LICENSE`](product-directory/LICENSE).

- **Who it is for**: independent developers who use several AI agents at once; solo operators who use AI for content and operations can use it too.
- **Install**: nothing to install, no network needed. From your project root run `bash <unpacked-dir>/scripts/init.sh .` (add `--lang en` for English templates). Verified locally: 7 directories and 9 template files created, exit code 0. Re-running skips existing files.
- **First steps**: fill in `AGENTS.md`; write one role card per AI member under `docs/roles/`; write the first task as an Issue or `issues/001-task-name.md`; replace the `YYYY-MM-DD` placeholder entry in `docs/handoff.md` and the placeholder row in `memory/decisions.md`; tell each AI to read `AGENTS.md`, `memory/decisions.md`, and the end of `docs/handoff.md` before starting; commit once locally, then run `check_logs.py` and `check_append_only.py`. All of these steps were run locally and passed.
- **What you get**: a project skeleton (rules, role cards, first task, handoff, decision log, daily log, templates) plus repeatable check results.
- **Source**: the product directory in this repository, `product-directory/`.
- **Manual copy**: the daily-log line is now `sed "1s/YYYY-MM-DD/$(date +%F)/" <unpacked-dir>/templates/daily-log.md > ./logs/$(date +%F).md` (`en/templates/` for English), which replaces the `YYYY-MM-DD` on the first line while copying. Copying by hand as described here, the format check passes directly in both Chinese and English (exit code 0). With the earlier version, the first line stayed `YYYY-MM-DD` and the format check failed (exit code 1); that failure record is kept in section 2.3 and refers to the earlier version, not the current files.
- **Known limits**: CI has run on GitHub Actions and passed; example output and CI step names are in Chinese; the English text has not been reviewed by a native speaker.
- Scope: free core only for the first 6 weeks, no payments enabled.
