# Grill Me

`grill-me` 是一个用于拷问方案的 Agent Skill。它解决的核心问题是：AI
容易被用户某次回答带入单一分支，持续深挖，最后形成“信息茧房”，却遗漏原本
应该覆盖的关键维度。

新版采用“有界深度 + 主线覆盖”的双队列协议：

- `Q1`、`Q2` 表示预先规划的主线问题；
- `Q2.F1` 表示由 `Q2` 的回答触发的追问；
- 默认最多连续追问两次，追问深度最多两层，随后必须回到主线；
- 新发现的独立维度升级为“新增主线问题”，不能伪装成追问；
- 定期输出覆盖率，让用户知道哪些维度已问、哪些分支被暂存；
- 一次只问一个问题，且在用户明确授权前不进入实施。

## 安装

```sh
npx skills add yuexiongHNU/grill-me --skill grill-me -g
```

显式调用：

```text
$grill-me 请全面拷问这个方案，兼顾广度与深度，暂时不要实施。
```

完整协议见 [`skills/grill-me/SKILL.md`](skills/grill-me/SKILL.md)，设计原理见
[`docs/design.md`](docs/design.md)。

当前版本属于实验性 `0.x`。仓库不包含服务端、遥测或运行时依赖。

本项目受 Matt Pocock 的
[`mattpocock/skills`](https://github.com/mattpocock/skills) 启发，并在 MIT
许可证允许的范围内重写；上游版权声明保留在 [LICENSE](LICENSE) 与
[NOTICE](NOTICE) 中。
