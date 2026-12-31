# AI 软件工程 · A 版独立流程

用自然语言说需求或报 Bug。Agent 自己找代码、写业务测试、修改实现并运行检查，验证通过后自动生成提交信息，提交到本地 Git。

## Quickstart

用 Codex 打开**要开发的项目目录**。每个项目首次接入时发一句话。准备好 Git 和项目自己的开发环境即可，日常使用无需为流程安装 Python、选择 Skill 或输入命令。

### 新项目

打开空目录，把想做的第一件事一起告诉 Agent。

> 请把 https://github.com/brislor/ai-engineering 接入这个新项目。用 Flutter 做一个待办清单，能添加任务、勾选完成，重新打开后还在。

### 已有项目

打开原来的代码仓库，保留现有项目约定。

> 请把 https://github.com/brislor/ai-engineering 接入当前项目，沿用现有的开发规范和测试方式。

Agent 会按[接入说明](AGENTS.md)将流程入口合并到项目的 `AGENTS.md`，在当前会话立即使用。以后在这个项目新开会话，Agent 会自动读取规则。两套流程可以共用一份业务代码，切换时只需告诉 Agent 改用另一套流程。

### 怎么提需求

> 在待办清单顶部加一个“只看未完成”开关。打开后隐藏已完成的任务，关掉后恢复原来的顺序。

### 怎么修 Bug

> 有两条同名的“买牛奶”，勾选第二条时第一条也跟着完成了。帮我修好，重启后也要只勾选第二条。

Agent 会用项目已有的测试框架验证真实操作。比如这个 Bug 会用两条同名、不同 ID 的任务复现，修复后再检查操作结果和重新加载后的状态。

## 交付结果

- Agent 会报告实际跑过的用例、结果和本地提交号。只有本次任务的代码和测试等相关改动会进入提交。推送到远端需要另外提出。
- 必测用例失败或没跑起来，Agent 会继续排查和复测。仍有阻塞时保留改动并说明原因，暂停提交。
- 说“只分析原因”就只做调查。说“这次先别提交”就停在验证后。已有项目要求逐次确认提交时，遵循项目规则。

## 这套流程如何工作

[执行规则](standards/common.md) 让 Agent 根据任务选用仓库自带的 8 个 Skill。复杂需求先拆成能单独验证的行为，简单改动直接开发。设计参考了 [Superpowers](https://github.com/obra/superpowers)、[OpenSpec](https://github.com/Fission-AI/OpenSpec)、[Compound Engineering](https://github.com/EveryInc/compound-engineering-plugin) 和 [Magpie](https://github.com/yetone/magpie/blob/main/LESSONS.md)。

[接入与维护](AGENTS.md) · [B 版集成流程](https://github.com/brislor/ai-engineering-integrated)
