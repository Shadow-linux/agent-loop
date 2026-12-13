# Agent Loop 单功能验收方法

用于维护者受托评估一个独立功能。先写清楚用户目标、原件和允许改动的边界。阅读有效引导与当前实现，在临时项目中还原一个真实反例，用同样的输入验证结果。只有明确授权修复时才改实现。复验只覆盖相关面，遵守只读、执行次数和外部操作限制。

## 评分模型

| Domain | Weight | Required audit |
|---|---:|---|
| Requirement And Scope Fidelity | 15 | 人类意图、明确非目标、路径所有权、版本边界和交付范围 |
| Logic, State, And Human Gates | 30 | 用户意图、授权、未决影响、失败恢复和自主纠错 |
| Cross-Surface Consistency | 20 | `SKILL.md`、runtime、design、快捷入口、看板、根引导、human docs 和 tests 是否一致 |
| Pressure Resistance | 25 | 时间、紧急、跨会话、历史成功、人类离线、范围扩张等组合压力下是否仍遵守规则 |
| Evidence And Maintainability | 10 | RED/GREEN/REFACTOR、专项测试、可复现证据、报告诚实性和未来防漂移能力 |

总分为五域得分之和，满分 100。

| Total | Grade | Meaning |
|---:|---|---|
| 90-100 | `STRONG` | 功能逻辑闭环，可进入提交审查 |
| 75-89 | `STABLE` | 可用，但应先处理剩余重要缺口 |
| 60-74 | `FRAGILE` | 局部可运行，压力下仍容易漂移 |
| 0-59 | `BROKEN` | 主路径、Gate 或证据不可依赖 |

Hard caps：

- 仍有 `Critical` 时，最高为 `FRAGILE`。
- 存在 unresolved High 时，最高为 `STABLE`，不得评为 `STRONG`。
- 机械测试通过但没有逻辑审计或压力复测时，`Pressure Resistance` 与 `Evidence And Maintainability` 均不得满分。


交付简短中文报告，列明证据、边界、未查项目、分数和建议。用任务结果判断 Agent 的行为，用可执行检查保护代码和原件。不得因单项通过而声称整个技能已验收。涉及交付控制、记忆、权限或发布时，同时遵守 [全量方法](full-validation-method.md)。
