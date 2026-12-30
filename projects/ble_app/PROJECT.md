# ble_app · POCOCO

适用版本为 `159bf96`。先按目标工作区的 `AGENTS.md` 执行，再查 [Flutter 指南](../../standards/flutter.md)。下文命令从应用根目录运行，示例按流程库与应用并排存放编写。其他布局或 worktree 请使用检测结果指向的真实路径。

## 按需求查证据

| 本次要做的事 | 读哪些资料 |
| --- | --- |
| 动手前查已知问题 | [历史教训](LESSONS.md)，按症状找触发条件及现有测试 |
| 连接、配网、双链路、BS01 指令、UI 和翻译 | [专项检查](CHECKS.md)，从首张表定位源码与定向测试 |
| 共享 MQTT 字段或配网凭证变更 | [authCode 行为规格](specs/mqtt-credentials.md)，用 `credentials` 分组同时验证两种场景 |
| 判断测试能否证明需求 | [亮度滑块示范](EXAMPLE.md)，按入口核对断言、命令总数和发送路径 |
| Android 发行构建 | 查 `android/app/build.gradle.kts` 的实际构建条件。`159bf96` 调整了 ABI 拆包逻辑，Debug 运行与 Release 产物分别核验 |

历史计划与当前实现有差异时，从 provider 装配到实际调用处核查。`docs/work_plan.md` 的未来任务只作为目标参考。

## 开发验证

先确认格式化范围和工作区的原有差异。按项目要求执行 `dart format lib` 与 `flutter analyze`，只跑受影响的现有测试和本次新增用例，按项目约定使用全量回归例外。

```bash
python3 -B ../ai-engineering/projects/ble_app/scripts/test_plan.py --list
python3 -B ../ai-engineering/projects/ble_app/scripts/test_plan.py credentials
```

[测试选取工具](scripts/test_plan.py) 接受分组名和精确测试路径，打印定向命令。核实分组是否覆盖实际消费者，核对新增测试提示后再运行。分别报告静态检查、替身测试和真机观测。分析与只读审查按任务限制执行。

相关测试通过后，先按项目要求执行 `git status --short` 和 `git diff HEAD --name-only`，只针对本轮差异给中文 Angular 提交草案。用户明确授权提交后才暂存并提交本次路径，返回实际哈希与文件。复盘更新范围由用户决定。
