# 智能体组织操作系统（v0）

[English](README.md) | **中文** | [Français](README.fr.md)

> 许可证：MIT License，见 [LICENSE](LICENSE)。

让「一个人 + 一支 AI 团队」像公司一样运转：**角色、任务、交接、审批、记忆**。

它不是一个新的多智能体框架，也不调用任何模型。它是一套**放在仓库里的规则和模板**：

- **角色**：一个人当负责人，一个 AI 当调度，其余 AI 按专长分工。
- **任务**：一件事一个 Issue，写清交付物、审核人和完成标准。
- **交接**：每次收工在交接日志追加一条，下一班接着做。
- **审批**：对外、花钱、发布、高风险改动，一律等负责人批准。
- **记忆**：决定写进决策日志，每天开工先读，团队方向不走样。

## 适合谁

产品起步先服务**同时使用多个 AI 智能体的独立开发者**：你同时开着几个 AI 编程工具或智能体，它们各干各的、互相不知道进度、还会抢着改同一处文件。这套系统用 Git 仓库里的文件（Issue、PR、交接日志、决策日志）当共用的协作板，让它们按同一套规则干活，你只在关键处拍板。

一个人经营、同时用 AI 做内容和运营的人，也能直接用，把「开发」角色换成「内容」「运营」即可。

## 5 分钟上手

先克隆本仓库，再把模板复制到你自己的项目里：

```bash
git clone https://github.com/oneaiteam/agent-org-os.git
cd your-project
bash ../agent-org-os/scripts/init.sh .
```

这里假定克隆下来的目录和你的项目并排放着；否则把 `../agent-org-os` 换成克隆目录的实际路径。

前提：一个 Git 仓库（本地或 GitHub 都行），至少一个你常用的 AI 工具。

1. **复制模板**（约 1 分钟）。在你的项目根目录运行初始化脚本。下面的命令假定本仓库克隆在你的项目旁边，路径为 `../agent-org-os`；否则换成克隆目录的实际路径：

   ```bash
   bash ../agent-org-os/scripts/init.sh .
   ```

   它会建好 `docs/`、`docs/roles/`、`memory/`、`logs/`、`.github/ISSUE_TEMPLATE/`、`issues/`，并把全部模板复制到位（共 9 个文件）。默认复制 `templates/` 里的中文模板；想用英文模板，加 `--lang en`，它会复制 `en/templates/` 里的英文模板，建的目录相同，脚本提示也改用英文：

   ```bash
   bash ../agent-org-os/scripts/init.sh . --lang en
   ```

   已存在的文件不会被覆盖，会跳过并报告；确实要覆盖时加 `--force`。每日日志的日期默认是今天，可以用 `--date YYYY-MM-DD` 指定。`--lang` 只接受 `zh` 或 `en`，其他值会报错并退出。也可以手动复制：

   ```bash
   cp ../agent-org-os/templates/AGENTS.md ./AGENTS.md
   mkdir -p docs docs/roles memory logs .github/ISSUE_TEMPLATE issues
   cp ../agent-org-os/templates/handoff.md ./docs/handoff.md
   cp ../agent-org-os/templates/role-card.md ./docs/roles/role-card.md
   cp ../agent-org-os/templates/decisions.md ./memory/decisions.md
   sed "1s/YYYY-MM-DD/$(date +%F)/" ../agent-org-os/templates/daily-log.md > ./logs/$(date +%F).md
   cp ../agent-org-os/templates/ISSUE_TEMPLATE/*.md ./.github/ISSUE_TEMPLATE/
   cp ../agent-org-os/templates/github/pull_request_template.md ./.github/
   cp ../agent-org-os/templates/labels.md ./.github/labels.md
   ```

   每日日志那一行用 `sed` 复制，同时把第一行的 `YYYY-MM-DD` 换成当天日期（和 `init.sh` 一样只改第一行），所以手动复制后不用再改日期，格式检查可以直接通过。

2. **填空**（约 2 分钟）。打开 `AGENTS.md`，填上项目名、运行命令、检查命令，以及你的团队角色表（负责人、调度、各专员的代号和分支前缀）。

3. **定角色**（约 1 分钟）。以 `docs/roles/role-card.md` 为底稿，给每个 AI 成员写一张角色卡，放在 `docs/roles/`。例如先复制一份：`cp docs/roles/role-card.md docs/roles/dev.md`，再填角色、成员代号、分支前缀和负责的事。

4. **开第一件事**（约 1 分钟）。按 `.github/ISSUE_TEMPLATE/task.md` 写第一件任务，写清交付物、审核人、完成标准。用 GitHub 就直接开 Issue；不用 GitHub 就存成 `issues/001-任务名.md`。

5. **写第一条交接和第一条决定**（约 1 分钟）。把 `docs/handoff.md` 末尾和 `memory/decisions.md` 里的占位换成第一条真实记录；交接标题时间写成「（UTC+9）」这种时区括号（不要写成「（Asia/Tokyo，UTC+9）」）。交接日志里，把末尾日期为 `YYYY-MM-DD` 的占位记录换成第一条真实记录；标题格式为 `## YYYY-MM-DD HH:MM（时区） · 谁 · 关联 Issue/PR`，下面四行「做了什么 / 做到哪 / 下一步 / 卡在哪」都要有，没有写「无」。决策日志里，把日期为 `YYYY-MM-DD` 的占位行换成第一条真实决定，时间写明时区。时区括号里只能写 UTC/GMT 偏移或短时区代号，不能夹地名。

6. **让 AI 开工**。对每个 AI 工具说一句：「先读仓库根目录的 `AGENTS.md`、`memory/decisions.md` 和 `docs/handoff.md` 末尾，再开始做。」之后每次收工，它都要追加一条交接。

7. **定期检查格式**。在你的项目根目录运行：

   ```bash
   python3 ../agent-org-os/scripts/check_logs.py .
   ```

   它检查 `docs/handoff.md`、`memory/decisions.md` 和 `logs/*.md` 的必填字段、时间格式、是否写明时区、时间是否倒退（只追加）。退出码 0 表示通过，1 表示有问题，会逐条列出文件和行号。中文模板和 `en/templates/` 的英文模板都能检查。

   两个检查脚本的提示默认是中文。想看英文提示，加 `--lang en`，或先设置环境变量 `AGENT_ORG_OS_LANG=en`；`--lang` 优先于环境变量。提示语言和被检查文件的语言无关。

8. **检查旧记录有没有被改过**。只追加检查要对比 git 历史，所以先在本地提交一次（`git add -A`、`git commit`）。如果你的项目是 git 仓库，运行：

   ```bash
   python3 ../agent-org-os/scripts/check_append_only.py .
   ```

   它用 git 历史逐个比较相邻版本：交接日志和决策日志里已有的记录必须原样保留在开头，新记录只能加在末尾；每日日志里已有的行不能被改掉或删掉，曾经提交过的每日日志文件不能被删除。旧记录被修改或删除时退出码 1，并列出文件、行号和被改的内容。行尾空白、文件首尾空行、CRLF 换行的差异忽略；交接和决策日志里日期还是 `YYYY-MM-DD` 的模板占位可以删掉或替换，不算删除旧记录。没有 git 历史时（不是 git 仓库、还没有提交、浅克隆）会说明原因并跳过，退出码 0。

   **只追加检查的局限**：
   - 旧记录在两次提交之间被改了、后来又改回原样，而中间状态没有提交：它只比较已提交的版本和当前版本，看不到中间状态，所以查不出来。
   - git 历史被改写（例如 rebase、force push）后，改写前的版本可能已经不在历史里，那时发生过的修改或删除可能漏查。
   - 没有可用的 git 历史，或仓库是浅克隆时，它会跳过，退出码 0；跳过不等于通过。

想先看成品长什么样，打开 [examples/mini-app-team/](examples/mini-app-team/README.md)：一个虚构的「一人 + 3 个 AI」小队，从头到尾做了一个小功能，包含 Issue、交接、一次评审退回、一次决定和一道审批关口。示例里的「读书清单」代码可以真正运行：在示例目录下执行 `python3 -m reading_list list`。英文翻译见 [en/examples/mini-app-team/](en/examples/mini-app-team/README.md)。

## 可运行起步套件与互动演示

除了模板，本仓库还带一个小的**可运行起步套件**。它不调用任何模型，只用 Python 标准库（Python 3.9 及以上）。

一个组织用一份**蓝图**描述（`examples/*.json`，或内容相同的 `.yaml`）：

- **角色**：一位人类负责人，加上 AI 角色（总调度、顾问、主编、商务官、秘书）；
- **路由**：哪些标签把任务派给哪个角色，以及兜底路由；
- **升级**：没人接、高风险、受阻或冲突的工作交给谁；
- **审批关口**：对外、发布、花钱和高风险的工作等负责人批准；
- **任务目标**：每个任务目标列出任务、依赖、风险和预期交付物。

```bash
# 校验角色、路由、升级规则、审批关口和任务依赖
python3 -m agent_org_os validate examples/one-person-ai-company.json

# 干跑一个任务目标：拆解、派发、审批关口、交付物
python3 -m agent_org_os simulate examples/one-person-ai-company.json --mission launch-brief --lang zh

# 导出 Markdown 站会 / 派发看板（English、中文或 Français）
python3 -m agent_org_os board examples/content-factory.json --mission daily-short --lang zh -o board.md

# 列出任务目标；YAML 蓝图同样可用
python3 -m agent_org_os missions examples/content-factory.json --lang zh
python3 -m agent_org_os validate examples/one-person-ai-company.yaml
```

干跑不会执行、发送或发布任何东西。关口按规则出现的位置显示，模拟中记为已批准。任何命令都可以加 `--lang en`、`--lang zh` 或 `--lang fr`。退出码 0 表示成功，1 表示蓝图无效或无法读取。

示例蓝图：

- [`examples/one-person-ai-company.json`](examples/one-person-ai-company.json)（内容相同的 YAML 版：[`examples/one-person-ai-company.yaml`](examples/one-person-ai-company.yaml)）
- [`examples/content-factory.json`](examples/content-factory.json)

**互动演示：**用浏览器打开 [`demo/index.html`](demo/index.html)。它是单个自包含文件，不依赖外部资源。选一个组织和一个任务目标，再用「开始」「下一步」「播放」「重置」，逐步看任务拆解、派发、审批关口和交付物。`中文 / EN / FR` 切换会改变页面语言并记住选择。

测试：

```bash
python3 -m unittest discover -s tests -v
python3 scripts/check_compliance.py
```

## 定位与不同

**定位：不绑定工具、放在 GitHub 里的组织规则。** 它不和多智能体平台比功能，而是可以和它们一起用。

它和常见做法的不同：

- **组织层规则，不是运行框架**：框架解决怎么写、怎么跑一个智能体应用；这套规则解决一个人怎么带多个现成的 AI 工具分工、交接和审核。不用换工具，也不用写代码。
- **不绑定某一个 AI 工具**：云端和本地的 AI 工具都按同一套规则、标签、分支前缀和交接格式干活，共用的协作板是 Git 仓库里的文件。没有 GitHub 时，用本地仓库里的 Markdown 文件代替。
- **人要批准的事写成规则，并按风险分级**：对外、花钱、发布、高风险改动必须负责人批准；低风险的内部改动可以交给调度。
- **交接和决策只追加，有固定格式**：写错了追加一条更正，不改旧记录，下一次会话能查到上次做到哪、为什么这么定。
- **AI 成员有固定岗位，每天自主推进**：每个成员有自己的一条线，不用等派活，主动做到「负责人能直接审核的成品」。
- **来自一支真实在跑的团队**：规则根据一支「一个人 + 一支 AI 团队」的日常做法整理。

## 目录地图

```text
agent-org-os/
├── README.md                     英文版：是什么、给谁用、Quickstart、5 分钟上手、定位与不同
├── README.md                  与 README.md 相同（保留，旧链接仍可用）
├── README.zh.md                  本页（中文）
├── README.fr.md                  本页的法文版
├── OVERVIEW.md                   一页说明：包含什么、怎么用、已知缺陷、下一步
├── OVERVIEW.en.md                一页说明的英文版
├── LICENSE                       MIT License
├── protocol/
│   └── collaboration.md          协作规则：角色、任务生命周期、Issue/PR 约定、交接、审批、记忆、每日自主推进
├── templates/
│   ├── AGENTS.md                 项目根目录规则模板
│   ├── handoff.md                交接日志模板（放到 docs/handoff.md）
│   ├── ISSUE_TEMPLATE/
│   │   ├── task.md               执行任务 Issue 模板
│   │   └── decision.md           请负责人决定 Issue 模板
│   ├── github/
│   │   └── pull_request_template.md  PR 模板
│   ├── labels.md                 标签清单和建标签命令
│   ├── decisions.md              决策日志模板
│   ├── daily-log.md              每日日志模板
│   └── role-card.md              角色卡 / 任务卡模板
├── en/                           英文版，目录结构和中文一一对应
│   ├── protocol/
│   │   └── collaboration.md      协作规则英文版
│   ├── templates/                9 个模板的英文版（英文标签名，例如 ready、doing:dev）
│   └── examples/
│       └── mini-app-team/        示例说明、Issue、交接、决策、日志、角色卡的英文版（代码共用中文示例目录里的）
├── agent_org_os/                 可运行起步 CLI：校验蓝图、干跑派发、导出看板
├── demo/
│   └── index.html                三语互动演示（中文 / EN / FR），自包含
├── tests/
│   └── test_agent_org_os.py      起步 CLI 的单元与校验测试
├── scripts/
│   ├── init.sh                   初始化脚本：一条命令把全部模板复制到项目里（默认中文，--lang en 复制英文模板）
│   ├── check_logs.py             检查交接、决策日志、每日日志的格式（中英文模板都支持；提示默认中文，--lang en 用英文）
│   └── check_append_only.py      用 git 历史检查旧记录有没有被修改或删除（提示默认中文，--lang en 用英文）
├── .github/
│   └── workflows/
│       └── ci.yml                基础 CI：运行格式检查、只追加检查和示例的测试、试跑
├── .gitignore                    忽略运行示例时生成的文件
└── examples/
    ├── one-person-ai-company.json  蓝图：一位人类负责人 + 五个 AI 角色
    ├── one-person-ai-company.yaml  同一份蓝图的 YAML 版
    ├── content-factory.json        蓝图：三语内容工厂
    └── mini-app-team/            虚构示例：一人 + 调度 + 开发 + 内容，4 天，附可运行的读书清单代码
```

## 设计原则（一句话版）

- **板上为准**：没写进 Issue、PR、交接或决策日志的进度，当作没发生。
- **对内自动推进，对外排队等批**：AI 成员不用等派活，主动做到「负责人能直接审核的成品」；发出去、答应别人、花出去的事一律等负责人。
- **证据先于看法**：说「做完了」要附命令输出、测试结果或截图。
- **作者不批自己的改动**，写代码的 AI 不点合并。
- **只追加，不改旧记录**：交接、决策、日志写错了，追加一条更正。

## 状态与许可

- 版本：v0。已知限制见 [OVERVIEW.md](OVERVIEW.md) 的「已知缺陷」。
- 许可证：MIT License，见 [LICENSE](LICENSE)。

## 支持 / 自愿打赏

如果你愿意支持 One AI Team 的开源与创作，可以通过这一个 EVM 地址自愿打赏：

```
0x74c55952496A25f3CA3197BE65645007fe28769F
```

该地址可接收任意 EVM 兼容网络上的任意代币（例如 Ethereum、Arbitrum、Optimism、Polygon、Base、BNB Chain 等网络上的 ETH、USDT、USDC 或任意 ERC-20 代币）。请勿从 TRON、Solana 等非 EVM 链发送。

打赏完全自愿，且不可退还；它不构成投资、股权、捐赠收据，也不代表购买任何商品或服务。
