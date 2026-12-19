# 标签清单

名字是规定，冒号用半角 `:`。颜色是建议。

| 标签 | 建议颜色 | 说明 |
| --- | --- | --- |
| `待认领` | `C5DEF5` | 可以接。接了改成自己的 `做中:` 标签 |
| `做中:调度` | `6F42C1` | 调度正在做 |
| `做中:开发` | `1D76DB` | 开发正在做 |
| `做中:内容` | `FBCA04` | 内容正在做 |
| `做中:owner` | `0E8A16` | 负责人正在做 |
| `待负责人决定` | `D93F0B` | 等负责人拍板，可与 `做中:` 同时存在 |
| `阻塞` | `B60205` | 卡住了，保留原 `做中:` |
| `执行任务` | `0052CC` | 要做的事 |
| `想法` | `BFDADC` | 只记录，不执行 |
| `风险:低` | `C2E0C6` | 文档、文案 |
| `风险:中` | `FEF2C0` | 普通功能 |
| `风险:高` | `F9D0C4` | 核心逻辑、安全、钱、权限 |

按你的团队增删 `做中:` 标签，一个成员一个，并同步改 `AGENTS.md` 的角色表。

同一时间一条 Issue 只能有一个 `做中:` 标签。`待认领` 和任何 `做中:` 不同时保留。

## 用 GitHub CLI 建标签

在项目仓库目录运行。同名标签已存在就跳过。

```bash
gh label create "待认领" --color C5DEF5 --description "可以接"
gh label create "做中:调度" --color 6F42C1 --description "调度正在做"
gh label create "做中:开发" --color 1D76DB --description "开发正在做"
gh label create "做中:内容" --color FBCA04 --description "内容正在做"
gh label create "做中:owner" --color 0E8A16 --description "负责人正在做"
gh label create "待负责人决定" --color D93F0B --description "等负责人拍板"
gh label create "阻塞" --color B60205 --description "卡住了，先不要换人"
gh label create "执行任务" --color 0052CC --description "要做的事"
gh label create "想法" --color BFDADC --description "只记录，不执行"
gh label create "风险:低" --color C2E0C6 --description "文档、文案"
gh label create "风险:中" --color FEF2C0 --description "普通功能"
gh label create "风险:高" --color F9D0C4 --description "核心逻辑、安全、钱、权限"
```

不用 GitHub 时，把标签写在 `issues/NNN-任务名.md` 开头的「标签：」一行。
