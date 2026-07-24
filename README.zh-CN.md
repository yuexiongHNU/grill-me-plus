# Grill Me Plus

> 分支感知、广深平衡的方案拷问。

[![CI](https://github.com/yuexiongHNU/grill-me-plus/actions/workflows/ci.yml/badge.svg)](https://github.com/yuexiongHNU/grill-me-plus/actions/workflows/ci.yml)
[![MIT License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

**Grill Me Plus 用来压力测试方案，但不会让某一次有趣的回答吞掉整个访谈。**
它维护可见的主问题地图，标明每个追问来自哪道主问题，并让 LLM 在每次回答后
判断是否真的还需要继续追问。

[English](README.md) · [简体中文](README.zh-CN.md) ·
[日本語](README.ja.md) · [Français](README.fr.md)

[技能本体](skills/grill-me-plus/SKILL.md) · [设计说明](docs/design.md) ·
[兼容性](docs/compatibility.md) · [行为用例](evals/cases.json)

> **更适合的场景：** 较大或持续演化的方案，由用户与 Agent 进行多轮协作式评审。
> 稳定的问题地图能让双方持续保留范围、已确认决策和遗留风险。对于简单的一次性问题，
> 直接评审通常更高效。

## 核心创新

**一张地图、两个队列、一个清晰度门。**

| 机制 | 用户看到什么 | 解决的问题 |
|---|---|---|
| 主线地图 | `Q1`、`Q2`…… | 关键维度不会消失在某个偏角里 |
| 可追踪分支 | `Q2.F1 · 1/4` | 每个追问都显示来源和上限使用量 |
| 自适应停止 | `1/4 后已问清` | LLM 问清即停，不会为了用完次数继续问 |
| 用户设置上限 | `max follow-ups 4` | 最大追问次数由用户控制 |
| 覆盖率检查点 | `主线 3/7 · 暂存 1` | 广度、深度和遗留风险始终可见 |

追问上限是 **ceiling，而不是 quota**。设置为 4，不代表一定问 4 次；某个
分支可以追问 0、1 或 4 次。每增加一次追问，都必须存在会实质影响后续判断的
歧义。

## 实例流程图

```mermaid
flowchart TD
    A["建立主问题地图 Q1..Qn"] --> B["询问下一道主问题 Qk"]
    B --> C["用户回答"]
    C --> D{"仍有实质性歧义？"}
    D -- "没有" --> E["标记 Qk 已问清并返回主线"]
    D -- "有" --> F{"已用追问数低于用户上限？"}
    F -- "是" --> G["询问 Qk.Fx 并显示 已用/上限"]
    G --> C
    F -- "否" --> H["暂存风险和临时假设"]
    E --> I{"还有未询问的主问题？"}
    H --> I
    I -- "有" --> B
    I -- "没有" --> J["按风险重访待处理分支"]
    J --> K["输出覆盖总结并请用户确认"]
    K --> L["停止，不自动实施"]
```

“实质性歧义”包括：两种解释会导致不同建议、用户尚未作出关键决策、后续主问题
会因此无法继续，或者高影响风险既没有缓解也没有被明确接受。都不存在时，立即
返回主线。

## 示例：上限不会被强行用完

```text
$grill-me-plus 拷问我的产品上线方案。
每道主问题最多追问 4 次，暂时不要实施。

[主线 Q2/6 · 范围]
首个版本明确不做哪些流程？
推荐答案：试点阶段排除后台管理和合作伙伴入驻。

用户：后台管理不做，但合作伙伴入驻可能保留。

[追问 Q2.F1 · 来源 Q2 · 1/4]
保留合作伙伴入驻是否会改变发布日期，或者需要第二套审批路径？
推荐答案：先排除，单独验证。

用户：会需要另一套审批，所以也排除。

分支 Q2：追问 1/4 后已经问清，返回主线。

[主线 Q3/6 · 失败模式]
……
```

虽然上限是 4，这里只追问了一次。因为决策已经清楚，剩余三次不会被消耗。

## 与无界深挖的区别

```text
无界深度优先：
Q1 -> Q1.F1 -> Q1.F2 -> Q1.F3 -> …… -> 原问题地图消失

Grill Me Plus：
Q1 -> 清晰度判断 -> 必要时 Q1.F1 -> 问清/暂存 -> Q2 -> Q3 -> 覆盖总结
```

它不是纯 BFS，而是 **覆盖优先循环中的有界、自适应深挖**。

## 安装

```sh
npx skills add yuexiongHNU/grill-me-plus --skill grill-me-plus -g
```

显式调用：

```text
$grill-me-plus 请全面拷问这个方案。每个分支最多追问 3 次，暂时不要实施。
```

独立的 `grill-me-plus` 名称可以与原版 `grill-me` 技能并存。

## 追问设置

| 用户指令 | 效果 |
|---|---|
| `最多追问 4 次` | 设置整个会话每条主分支的上限 |
| `Q3 最多追问 6 次` | 只覆盖 Q3 |
| `最多追问 0 次` | 禁止回答驱动的追问 |
| `继续深入 Q3` | 在 Q3 剩余上限内继续 |
| `返回主线` | 暂存当前分支并恢复广度覆盖 |

用户未指定时，模型根据方案复杂度和风险从 `1-5` 中选择并公布初始上限；普通
会话推荐 3。用户随时可以修改。

## 跨 Agent 兼容性

| 宿主 | 显式调用 | 当前状态 |
|---|---|---|
| Codex | `$grill-me-plus` | 契约测试通过；实际行为仍取决于模型 |
| Claude Code | `/grill-me-plus` | 格式兼容；宿主运行验证待完成 |
| Cursor | `/grill-me-plus` | 格式兼容；宿主运行验证待完成 |
| WorkBuddy | `@skill:grill-me-plus` | 本地包格式兼容；导入和运行验证待完成 |
| Hermes Agent | `/grill-me-plus` | 格式兼容；宿主运行验证待完成 |

可移植的行为契约位于 `SKILL.md`；`agents/openai.yaml` 只是可选的 Codex UI
扩展。各平台安装命令、状态定义和验证清单见
[跨 Agent 兼容说明](docs/compatibility.md)。这里的 Claude 指 Claude Code，
不代表 Claude 网页版或桌面版会自动发现本地 Skill。

## 独立衍生项目

Grill Me Plus 是
[`mattpocock/skills`](https://github.com/mattpocock/skills) 中 MIT 许可的
`grill-me` / `grilling` 工作流的独立衍生项目，与原项目没有隶属或官方背书
关系。原版权声明保留在 [LICENSE](LICENSE) 与 [NOTICE](NOTICE) 中。
