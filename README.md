# AI 软件工程工作流

在业务项目中按任务选用 8 个独立 Skill。功能开发用 `ai-dev`，修 Bug 用 `ai-debug`，需要先明确范围时用 `ai-plan`。

## Quickstart

[新项目](#新项目) · [已有项目](#已有项目) · [怎么提需求](#怎么提需求) · [怎么修 Bug](#怎么修-bug)

### 准备工作流

准备 Git、Python 3.9+ 和 Codex。以下命令适用于 macOS 或 Linux。首次使用时把流程库放在业务项目旁边，已有本地副本可跳过克隆。

```bash
mkdir -p "$HOME/dev/project"
cd "$HOME/dev/project"
git clone https://github.com/brislor/ai-engineering.git
```

示例按文件路径加载 Skill。**用 Codex 打开业务项目根目录**，把以“读取”开头的提示词发给 Codex，命令在终端运行。如果流程库和业务项目在不同的父目录，把 `../ai-engineering` 换成流程库的绝对路径。

### 新项目

以命令行待办清单 `todo-cli` 为例，先在终端创建业务仓库。已有代码的项目直接看[已有项目](#已有项目)。

```bash
git init "$HOME/dev/project/todo-cli"
cd "$HOME/dev/project/todo-cli"
```

用 Codex 打开 `todo-cli`。第一条需求写明技术栈、主要操作、数据如何保存和验收方式。

```text
读取 ../ai-engineering/skills/ai-dev/SKILL.md，按开发流程执行。
请在当前空目录用 Python 3.9+ 标准库实现一个待办清单，入口为 todo.py。
用户能用 add "标题" 新建任务、list 查看清单、done ID 标记完成。
从 1 开始分配唯一整数 ID，允许重名。list 显示 ID、标题和完成状态。
数据存入当前目录的 tasks.json，重启后仍能读到。空白标题应被拒绝。
在 pyproject.toml 声明 Python 版本，在 tests/test_todo.py 用 unittest 编写测试。
每个用例用独立的临时目录。运行测试并给出结果。
```

生成代码后，在空清单上执行一次验收。

```bash
python3 -B todo.py add "买牛奶"
python3 -B todo.py add "寄快递"
python3 -B todo.py done 1
python3 -B todo.py list
python3 -B -m unittest discover -s tests
```

预期清单中 ID 1 已完成，ID 2 待办。核对测试实际运行了用例并通过。

### 已有项目

用 Codex 打开现有业务仓库，沿用项目的构建和测试方式。如果也使用[B 版集成流程](https://github.com/brislor/ai-engineering-integrated)，日常开发可以共用同一份业务代码。切换流程时，结束上一轮编辑，再在同一目录另开会话。

在终端切换到业务仓库，运行两条只读检查。将 `todo-cli` 换成自己的项目目录。

```bash
cd "$HOME/dev/project/todo-cli"
python3 -B ../ai-engineering/scripts/detect_project.py .
python3 -B ../ai-engineering/scripts/check_changes.py .
```

检查输出中的 `root` 是否指向业务仓库、`stacks` 是否符合项目技术栈。`profile` 为 `null` 且 `ambiguous_profiles` 为空时，直接使用通用规则。第二个脚本列出已有的 Git 改动。

熟悉代码时可直接[提需求](#怎么提需求)或[修 Bug](#怎么修-bug)。首次接手时，可先让 Codex 梳理一个用户操作。把下面的 `list` 换成实际功能入口。

```text
读取 ../ai-engineering/standards/common.md，只读检查当前项目。
先看已有的 AGENTS.md、README 和 CI 配置，核对工作区改动。
从用户执行 list 的入口追到数据读取和输出，找出相关测试、运行命令及兼容旧数据的约束。
请给出关键文件和方法，指出后续修改需要避开的已有改动。
```

### 怎么提需求

写清楚**使用场景、预期行为、兼容要求和验收条件**。保留提示词第一行，把后面的示例换成你的需求。

```text
读取 ../ai-engineering/skills/ai-dev/SKILL.md，按开发流程执行。
作为待办清单用户，我想用 list --open 只查看未完成的任务。
请沿用现有 list 的显示格式和排序，保留原来 list 展示全部任务的行为。
验收时用一条已完成、一条待办的数据，确认筛选后只出现待办那条。
全部完成时应提示“暂无待办”，退出码为 0。读取旧版 tasks.json 也要正常。
请实现功能，补充并运行相关测试，说明验证结果。
```

用上面两条示例数据执行 `python3 -B todo.py list --open`，应只看到“寄快递”。再执行 `python3 -B todo.py list`，应仍能看到两条任务。

需求还有分歧时，先让 `ai-plan` 拆解，再把选定的任务交给 `ai-dev`。例如先发下面一条。

```text
读取 ../ai-engineering/skills/ai-plan/SKILL.md，只做规划。
我要给任务增加可选的截止日期。请梳理新增、列表展示和旧数据兼容需要改哪些地方，
列出日期无效和历史任务没有日期时的验收条件，给出可以独立验证的第一步。
```

确认方案后在同一会话继续。

```text
读取 ../ai-engineering/skills/ai-dev/SKILL.md，按刚确认的方案实现第一步，运行约定的测试并汇报结果。
```

### 怎么修 Bug

给出**复现步骤、实际结果和预期结果**，明确要定位并修复。偶发问题再补充运行环境、出现频率和脱敏日志。下面是一份假设的 Bug 报告。

```text
读取 ../ai-engineering/skills/ai-debug/SKILL.md，按故障排查流程执行。
请定位并修复同名任务被一起标记完成的问题。
在临时目录从空清单开始，依次执行 add "买牛奶"、add "买牛奶"、done 2，重新启动程序执行 list。
实际看到两条任务都已完成。预期只有 ID 2 完成，ID 1 仍待办。
先用回归用例复现，再修复根因。重跑该用例和相关测试，说明修复前后的差异。
如果无法复现，请给出已验证的条件和仍缺的证据。
```

只想定位原因时，保留入口、复现条件和现象，把修复和测试要求换成“请只读分析，给出关键代码位置、可能原因和最小验证步骤”。

需要第二次检查时，在同一个项目另开只读会话。

```text
读取 ../ai-engineering/skills/ai-review/SKILL.md。
只读审查本次同名任务修复和新增测试。核对 done 是否按 ID 更新，重启后其他任务的状态是否正确。
请指出能触发问题的输入、对应代码位置和遗漏的测试。
```

## 按任务选择入口

| 你想完成的工作 | Skill | 可直接给它的任务 |
| --- | --- | --- |
| 澄清需求、排定依赖 | [ai-plan](skills/ai-plan/SKILL.md) | 把这次跨端改造拆成能单独验收的任务，列出写入冲突 |
| 实现、调整或重构 | [ai-dev](skills/ai-dev/SKILL.md) | 支持取消请求，保留既有重试能力，完成定向验证 |
| 查明原因、修缺陷 | [ai-debug](skills/ai-debug/SKILL.md) | 复现切换账号后旧数据回跳，找出第一处错误并修复 |
| 选测试、补测或验证 | [ai-test](skills/ai-test/SKILL.md) | 检查现有用例能否发现重复提交，补足必要的回归用例 |
| 审查当前改动或版本区间 | [ai-review](skills/ai-review/SKILL.md) | 只读检查当前分支对旧客户端的兼容性 |
| 从返工中提炼检查 | [ai-retro](skills/ai-retro/SKILL.md) | 复盘最近三次修复，给出能防止重复犯错的最小措施 |
| 换会话或接手任务 | [ai-handoff](skills/ai-handoff/SKILL.md) | 整理当前差异、已经验证的结果和接下来第一步 |
| 判断候选版本能否发布 | [ai-release](skills/ai-release/SKILL.md) | 核对这次版本的回归证据、兼容风险和回退条件 |

小改动直接用 `ai-dev` 或 `ai-debug`。复杂功能先用 `ai-plan`，每次完成一个可验收结果。需要独立意见时另开只读会话，用 `ai-review` 核对相同版本。发生返工后用 `ai-retro` 把原因变成具体检查。

### 在 Codex 中用美元符号调用

当前仓库提供 Skill 源文件。若想在多个项目里直接使用 `$ai-review` 这样的名称，可将所需的 Skill 目录按名称链接到个人技能目录。保留整个流程库，便于各入口引用共享资料。下面示例适用于 macOS 或 Linux，在本仓库根目录执行，跳过重名项目。

```bash
mkdir -p "$HOME/.agents/skills"
for skill_dir in "$PWD"/skills/ai-*; do
  destination="$HOME/.agents/skills/$(basename "$skill_dir")"
  if [ ! -e "$destination" ] && [ ! -L "$destination" ]; then
    ln -s "$skill_dir" "$destination"
  fi
done
```

在新会话的技能列表中核对所需名称。按目录链接时，AI 应从 `SKILL.md` 的真实路径找到流程库根目录。其他支持 Markdown 指令的工具可直接使用上面的文件路径。

## 三层规则如何协作

1. **通用流程。** [通用执行约定](standards/common.md) 负责确认任务边界、基线和交付证据。任务需要书面记录时用 [规格](templates/spec.md)、[任务卡](templates/task.md)、[审查记录](templates/review.md)、[交接卡](templates/handoff.md) 或 [复盘条目](templates/retrospective.md)。
2. **技术栈。** 识别构建入口后选用 [Flutter 与 Dart](standards/flutter.md)、[Java 与 JVM](standards/java.md)、[Go](standards/golang.md)、[Web 与 Node.js](standards/web.md)、[Python](standards/python.md)、[Android](standards/android.md)、[Apple 与 Swift](standards/ios.md) 或 [嵌入式](standards/embedded.md) 指南。
3. **项目知识。** 用 `projects/项目名/` 管理项目约定、专项检查和历史教训。业务规则以目标项目的当前版本为准。

## 命令行工具

这些工具只依赖 Python 标准库和 Git。[已有项目](#已有项目)介绍了如何检查项目和工作区。要在运行测试时检查工作区是否发生变化，可在 `todo-cli` 根目录执行下面的命令。

```bash
python3 -B ../ai-engineering/scripts/verify_task.py -- python3 -B -m unittest discover -s tests
```

- [detect_project.py](scripts/detect_project.py) 从传入的目录或文件向上查找构建文件，生成 `stacks`、`rules`、`guides` 和 `profile`。在多模块项目中传入实际改动的子目录。构建标记只指示可能的技术栈，实际版本和命令查目标仓库。
- [check_changes.py](scripts/check_changes.py) 输出整个工作区的提交、分支、暂存、未暂存、未跟踪和冲突路径。初始仓库的 `head` 为 `null`。重命名拆成原路径和新路径。继续查看具体差异判断改动归属。
- [verify_task.py](scripts/verify_task.py) 在 Git 工作区内**实际执行** `--` 后面的一条命令，直接传递参数，保留命令输出和失败退出码。命令成功但检测到版本、路径或变更文件元数据发生变化时返回 `3`，供调用者核对后重验。它只比较 Git 状态与文件元数据。业务验收还要核对测试断言与实际结果。

## 可选配置项目知识库

1. 在本仓库新建 `projects/项目名/PROJECT.md`。记录主要用户入口、实际验证命令、特殊约束和验收环境。直接引用目标项目已有约定。
2. 在同目录创建 `profile.json`。`required_files` 列出能共同识别这个项目的若干文件，路径相对于目标仓库根目录。例如下方的项目入口和测试文件。
3. 执行 `python3 -B scripts/detect_project.py 目标项目路径`，核对 `profile`。多个档案同时满足时工具返回 `ambiguous_profiles`，应补充能区分项目的标记。再拿一个同技术栈的项目核对误匹配。
4. 有稳定业务契约时按需添加 `specs/`，发生返工时根据证据补充 `LESSONS.md`，从 `PROJECT.md` 指向新增资料。把能重复验证的条件放入日常会运行的检查。

```json
{
  "required_files": ["todo.py", "tests/test_todo.py"]
}
```

## 方法来源

流程设计参考了 [Superpowers](https://github.com/obra/superpowers) 的系统调试与验证、[OpenSpec](https://github.com/Fission-AI/OpenSpec) 的行为规格、[Compound Engineering](https://github.com/EveryInc/compound-engineering-plugin) 的经验复用，以及 [Magpie](https://github.com/yetone/magpie/blob/main/LESSONS.md) 的返工复盘。这里的 Skill 和工具可以独立使用。
