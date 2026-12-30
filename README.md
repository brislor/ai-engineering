# AI 软件工程工作流

用一组可复用的 Skill 管理需求、开发、验证、审查和复盘。每次从一个任务入口开始，按当前项目加载规则与业务知识。

## 第一次使用

在目标项目打开 Codex。若流程库与目标项目都放在 `~/dev/project`，可以直接发送以下提示。按路径调用无需安装插件。

```text
读取 ../ai-engineering/skills/ai-review/SKILL.md，以当前工作区为目标，只读审查这次未提交的差异。先列有证据的缺陷，再给出未覆盖的验收场景。
```

在 `ble_app` 的干净工作区也能用这条具体任务演练。

```text
读取 ../ai-engineering/skills/ai-debug/SKILL.md。只读分析提交 074d8d5 修复的问题，解释为什么 IoT 建链和 BLE 配网对 authCode 的要求不同。给出各自的源码位置和最小测试集合，只查证据，不运行 Flutter。
```

预期找到 [两种相反的字段约束](projects/ble_app/specs/mqtt-credentials.md)，并能选到首页连接和配网认证的两份测试。其他目录布局可用流程库的绝对路径。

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
3. **项目知识。** 每个项目有独立的约定、检查和历史教训。[ble_app](projects/ble_app/PROJECT.md) 已包含专项检查、5 条真实修复记录、行为规格和 20 个测试分组。业务规则以实际项目的当前版本为准。

## 命令行工具

使用 Python 3.9 及以上版本与 Git。运行时只依赖 Python 标准库。以下命令从 `ai-engineering` 根目录执行。

```bash
python3 -B scripts/detect_project.py ../ble_app
python3 -B scripts/detect_project.py ../ble_app/android/app
python3 -B scripts/check_changes.py ../ble_app
python3 -B scripts/verify_task.py --cwd ../ble_app -- git --no-optional-locks diff --check HEAD
```

- [detect_project.py](scripts/detect_project.py) 从传入的目录或文件向上查找构建文件，生成 `stacks`、`rules`、`guides` 和 `profile`。在多模块项目中传入实际改动的子目录。构建标记只指示可能的技术栈，实际版本和命令查目标仓库。
- [check_changes.py](scripts/check_changes.py) 输出整个工作区的提交、分支、暂存、未暂存、未跟踪和冲突路径。初始仓库的 `head` 为 `null`。重命名拆成原路径和新路径。继续查看具体差异判断改动归属。
- [verify_task.py](scripts/verify_task.py) 在 Git 工作区内**实际执行** `--` 后面的一条命令，直接传递参数，保留命令输出和失败退出码。命令成功但检测到版本、路径或变更文件元数据发生变化时返回 `3`，供调用者核对后重验。它只比较 Git 状态与文件元数据。示例中的 `git diff --check HEAD` 检查已有提交基础上的空白错误。测试范围和业务验收由执行者另行确认。

以下命令从 `ble_app` 根目录执行，**仅生成**定向测试命令。把输出与本次范围核对后再执行。

```bash
python3 -B ../ai-engineering/projects/ble_app/scripts/test_plan.py --list
python3 -B ../ai-engineering/projects/ble_app/scripts/test_plan.py credentials
```

## 接入下一个项目

1. 在本仓库新建 `projects/项目名/PROJECT.md`。记录主要用户入口、实际验证命令、特殊约束和验收环境。直接引用目标项目已有约定。
2. 在同目录创建 `profile.json`。`required_files` 列出能共同识别这个项目的若干文件，路径相对于目标仓库根目录。例如下方示意中的构建文件和项目独有入口。
3. 执行 `python3 -B scripts/detect_project.py 目标项目路径`，核对 `profile`。多个档案同时满足时工具返回 `ambiguous_profiles`，应补充能区分项目的标记。再拿一个同技术栈的项目核对误匹配。
4. 有稳定业务契约时按需添加 `specs/`，发生返工时根据证据补充 `LESSONS.md`，从 `PROJECT.md` 指向新增资料。把能重复验证的条件放入日常会运行的检查。

```json
{
  "required_files": ["go.mod", "cmd/inventory-api/main.go"]
}
```

## 方法来源

流程设计参考了 [Superpowers](https://github.com/obra/superpowers) 的系统调试与验证、[OpenSpec](https://github.com/Fission-AI/OpenSpec) 的行为规格、[Compound Engineering](https://github.com/EveryInc/compound-engineering-plugin) 的经验复用，以及 [Magpie](https://github.com/yetone/magpie/blob/main/LESSONS.md) 的返工复盘。这里的 Skill 和工具可以独立使用。
