# 实战示范　两条「亮度」滑块，怎么防止 AI 改错

源码基线为 `65b795e`。以下是一轮假设任务，引用了仓库已有实现和测试。示例中的验收条件及命令供后续开发使用。

## 用户只需要给一句话

> 帮我查一下 BS01 作息页播放弹层的亮度，连续拖动时别反复发指令，松手只发一次，也别把音量一起改了。

## AI 开工前应给出的判断

要核查的是作息页弹层。目标是一次连续拖动期间发送 0 次，松手后总计 1 次。命令只能带本次的亮度字段。最容易漏掉的反例是同时多发了一条灯光页的命令，而产品卡命令数量仍然正确。

| 证据 | 作息播放弹层 | 灯光页顶部 |
| --- | --- | --- |
| 手势入口 | [bs01_playback_sheet.dart](../../../ble_app/lib/features/device_detail/bs01/widgets/bs01_playback_sheet.dart) | [bs01_light_mode_card.dart](../../../ble_app/lib/features/device_detail/bs01/light/widgets/bs01_light_mode_card.dart) |
| 拖动回调 | `setProductCardLight` 更新 `state.productCard.light` | `setGlobalBrightness` 更新 `state.light.globalBrightness` |
| 松手回调 | `commitProductCardLight` → `_sendProductCard` | `commitGlobalBrightness` → `_sendLightDp` |
| 松到 80 时交给仓库 | `product_card`，值为 `{'light': 80}` | `global_brightness`，值为整数 `80` |
| 定向测试 | `playback` | `brightness` |

两个回调都在 [Bs01DetailController](../../../ble_app/lib/features/device_detail/bs01/bs01_detail_controller.dart)。继续追到 `_sendCommand` 和 [DeviceDetailRepository.sendCommand](../../../ble_app/lib/features/device_detail/shared/device_detail_repository.dart)，可见两者通过 HTTP 下发。仓库再编码结构化值。测试文件名保留了原 controller 名称，找实现要搜方法。

[DP 编号表](../../../ble_app/lib/features/device_detail/bs01/ble/bs01_dp_ids.dart) 已定义 `0x20`，当前 [注册表](../../../ble_app/lib/features/device_detail/bs01/ble/bs01_dp_codec.dart) 和这两个回调的发送路径仍未接通这项 BLE 控制。[工作计划 3.2.3](../../../ble_app/docs/work_plan.md) 将它列为后续迁移。这个任务只查拖动与下发次数。

## 找出现有测试能漏掉的错误

- [产品卡控制器测试](../../../ble_app/test/features/device_detail/bs01/bs01_product_card_controller_test.dart) 覆盖本地预览和松手只传 `light`，可查「松手只发」用例。
- [作息弹层测试](../../../ble_app/test/features/device_detail/bs01/bs01_playback_sheet_test.dart) 有一条名为「拖亮度」的用例。细看它用 `tapAt` 点轨道末端，再用 `where` 筛选 `product_card`。它能证明点击产生的产品卡值为 100，连续拖动过程以及其他 DP 的发送次数还需要额外证据。
- [灯光页测试](../../../ble_app/test/features/device_detail/bs01/bs01_light_mode_card_test.dart) 使用 `startGesture`、`moveBy`、`up`，可借用手势写法和断言时机。两个入口的字段含义各自保留。

## 怎样推进这轮任务

1. 先用现有测试确认基线。定位作息弹层的 `brightnessKey`，等页面初始化结束，记录仓库已有命令数量。
2. 在允许写代码的修复或补测任务中，模拟按住滑块、移动多次、松手。每次移动后刷新一帧，断言显示值在变化且仓库没有新增命令。松手后核对 **所有新增命令** 恰好一条，标识和全部字段都正确。核对原有曲目与音量。
3. 若能复现错误，保存失败断言再修对应回调。若新断言直接通过，报告「当前模拟条件未复现」，核对用户实际入口、设备上报、固件和网络条件。收到两帧上报也可能只发送过一次，应分别计数。
4. 仅影响弹层和产品卡时，选择 `playback`。若查到公共滑块也需修改，再加有关入口和组件测试。按 [执行规则](PROJECT.md) 完成格式化、分析及最终差异检查。

```bash
python3 -B ../ai-engineering/projects/ble_app/scripts/test_plan.py playback
```

上面打印出的命令应包含这两个文件。开发任务需要实际执行定向测试。

```bash
env -u HTTP_PROXY -u HTTPS_PROXY -u http_proxy -u https_proxy \
  flutter test test/features/device_detail/bs01/bs01_product_card_controller_test.dart \
  test/features/device_detail/bs01/bs01_playback_sheet_test.dart
```

## 交付给用户的验收记录

```text
入口　BS01 → 作息页 → 播放弹层 → 亮度滑块
操作　记录原音量与曲目，按住滑块连续拖动几次后松手，观察设备及页面
应用侧　拖动期间新增命令 __ 条，松手新增 __ 条，标识 __，字段 __
设备侧　固件与网络条件 __，上报 __，实际亮度 __，音量与曲目 __
自动化　原问题 __，相关测试文件及结果 __，静态分析 __
结论　已复现并修复 / 模拟条件未复现 / 待真机或其他证据
```

只读演练到这里即可。正式开发时依据已执行的结果填写，待真机的项目保留复测步骤。
