# ble_app 专项检查

从入口或症状选一行，跟进下面对应小节。这里记录 `159bf96` 的实现。每次先查看当前代码，特别是最近迁移过的功能。

## 快速选测试

下表最后一列是 [test_plan.py](scripts/test_plan.py) 的参数。在 `ble_app` 根目录执行 `python3 -B ../ai-engineering/projects/ble_app/scripts/test_plan.py 分组名`。多个参数用空格分隔，重复路径会去重。只涉及一条行为时可以直接传具体文件，新增测试文件也按路径追加。

| 任务入口 | 从哪里查起 | 候选测试分组 |
| --- | --- | --- |
| 首页连接、取消、返回、重试 | [弹窗流程](../../../ble_app/lib/features/home/home_connection_flow.dart) 和 [连接控制器](../../../ble_app/lib/features/home/home_connection_controller.dart) | `home` |
| 双通道首连、同设备复用和释放 | [连接协调器](../../../ble_app/lib/shared/device_control/device_connection_coordinator.dart) 和 [会话注册表](../../../ble_app/lib/shared/device_control/device_session_registry.dart) | `race` |
| 切链路、命令丢失、旧值回跳 | [会话发送](../../../ble_app/lib/shared/device_control/device_control_session.dart) 和 [状态存储](../../../ble_app/lib/shared/device_control/device_state_store.dart) | `session` |
| 后台重连、详情页退出 | [路由和前后台绑定](../../../ble_app/lib/app/device_control/detail_session_activity.dart) | `lifecycle` |
| BLE 分片、粘包和写入 | [帧编解码](../../../ble_app/lib/shared/bluetooth/ble_protocol_frame_codec.dart) 和 [分片写入](../../../ble_app/lib/shared/bluetooth/ble_protocol_frame_writer.dart) | `frames` |
| MQTT 连接信息与配网凭证 | [授权码约束](specs/mqtt-credentials.md) | `credentials` |
| 配网发现、已绑定过滤、授权 | [配网控制器](../../../ble_app/lib/features/provision/provision_controller.dart) | `discovery` |
| 配网握手、扫网、联网进度 | [实机仓库](../../../ble_app/lib/features/provision/provision_ble_repository.dart) 和 [共用载荷](../../../ble_app/lib/shared/bluetooth/provision_dp_protocol.dart) | `provision` |
| 配网步骤、失败提示、重试 | [页面](../../../ble_app/lib/features/provision/provision_page.dart) 和 [错误转换](../../../ble_app/lib/features/provision/provision_error.dart) | `provision-ui` |
| BS01 已配对后的 Wi-Fi 设置 | [换网设计](../../../ble_app/lib/features/device_detail/bs01/wifi_settings/wifi_setup_design.md) 和 [详情控制器](../../../ble_app/lib/features/device_detail/bs01/bs01_detail_controller.dart) | `wifi` |
| BS01 BLE 数据点映射和收发 | [编解码注册表](../../../ble_app/lib/features/device_detail/bs01/ble/bs01_dp_codec.dart) 和 [适配器](../../../ble_app/lib/features/device_detail/bs01/ble/bs01_protocol_adapter.dart) | `bs01-ble`，涉及会话加 `bs01-session` |
| BS01 IoT 上报或详情状态 | [MQTT 解码](../../../ble_app/lib/features/device_detail/bs01/ble/bs01_iot_mqtt_decoder.dart) 和 [业务解析](../../../ble_app/lib/features/device_detail/bs01/bs01_detail_dp_parser.dart) | 按影响选 `bs01-iot`、`bs01-state`、`bs01-session` |
| 灯光页亮度、播放弹层亮度 | [灯光卡片](../../../ble_app/lib/features/device_detail/bs01/light/widgets/bs01_light_mode_card.dart) 和 [作息弹层](../../../ble_app/lib/features/device_detail/bs01/widgets/bs01_playback_sheet.dart) | 分别用 `brightness`、`playback` |
| 固件升级、查询版本、进度 | [升级控制器](../../../ble_app/lib/features/device_detail/bs01/firmware_update/bs01_firmware_update_controller.dart) | `ota`，界面变化加页面测试 |
| AR01 控制或上报 | [AR01 控制器](../../../ble_app/lib/features/device_detail/ar01/ar01_detail_controller.dart) | `ar01` |
| 登录态、会话失效 | [认证处理](../../../ble_app/lib/core/session/auth_handler.dart) | `login`，按登录方式加功能测试 |
| 多语言文案 | [资源说明](../../../ble_app/lib/l10n/README.md) | `l10n`，布局变化加对应页面测试 |

例如改动只在 BLE 通道收发且影响公共会话，可按实际差异挑这两个文件。

```bash
python3 -B ../ai-engineering/projects/ble_app/scripts/test_plan.py \
  test/shared/device_control/ble_device_control_channel_test.dart \
  test/shared/device_control/device_control_session_test.dart
```

工具会比对 Git 暂存、未暂存和未跟踪的测试文件。提示中可能包含开工前的改动，先核对归属。它无法从差异推断全部业务影响。还要查调用方、同一字段的消费者和未改动的既有测试。文件已迁移时用 `rg --files test` 查新位置。

## 首页与双链路

- **首连**。可用通道并发，首个成功即可进入详情，另一条继续连接。测 IoT 先成、BLE 先成、一边失败以及全部失败。成功导航次数必须可数。入口连点、按钮取消、系统返回、弹窗已被外部关闭都是不同路径。
- **资源归属**。相同 `deviceId` 复用应用级 session。取消、离开、登出时核对释放位置和幂等性。用挂起的 Future 构造迟到结果，断言不会跳错页面、复活旧会话或覆盖另一台设备。
- **活动通道**。已接入会话的命令在 BLE 在线时优先 BLE，断开后使用已连接的 IoT。等快照返回时若通道或 `epoch` 已变，旧请求必须失效。快照失败、两端离线都要查是否误发。发送失败清理相应 pending，切代清掉旧 pending。按当前策略只接收活动通道上报，核对设备、来源、代次及最终值。
- **前后台**。详情页及其子路由在前台才保持连接。`hidden` / `paused` 暂停，`inactive` 只是短暂失焦。后台退出详情再回前台，验证旧设备不会重启重连。对照 [会话说明](../../../ble_app/lib/shared/device_control/README.md)。

## 配网和换网分别验收

根 README 仍有 JSON 配网描述。先查 [真实 provider](../../../ble_app/lib/features/provision/provision_providers.dart) 指向的 `BleProvisionRepository`，再看 [配网说明第 5 节](../../../ble_app/lib/features/provision/README.md) 和 [仓库测试](../../../ble_app/test/features/provision/provision_ble_repository_test.dart)。当前走 `A5 5A` 数据帧。下表 DP 编号均为十六进制。

| 检查点 | 首次配网 | 已配对 BS01 换网 |
| --- | --- | --- |
| 身份 | 区分扫描到的蓝牙标识、物理 `deviceNumber` 和平台 `deviceId`。DP02 获取设备编号及产品信息，换凭证，DP11 认证 | 复用详情 session。DP11 仅用于配网 |
| 扫描 | DP13 逐帧累积，同名留最强。覆盖超时已有数据、无数据、换设备和中断 | BLE 的 DP13 等 `complete` 再更新列表。新扫描或切链路清掉半包，核对开放网络过滤和排序 |
| 成功 | 发 DP14 后等 DP10 的 `mqttConnected` 或 DP14 的 `mqttSubscribed`。只有 IPv4 时继续等待 | 先有待确认 SSID。BLE 收到 DP10 的 IPv4 位，或 DP14 有 IPv4 且 SSID 匹配时成功。IoT 以 `wifi_set_up` 上报的 SSID 匹配确认 |
| 反例 | 授权空列表、已绑定但无权、连接失败误报扫描失败、复位中状态 | 没发起换网却收到旧状态、SSID 不符、重复确认、切链路后旧扫描结果混入 |

改共用编解码时，从配网和详情各选能覆盖受影响字段的测试。底层帧再测截断、非法长度、拆包、连续帧和写入顺序。优先复用 [蓝牙替身](../../../ble_app/test/support/ble_fakes.dart) 与 [配网替身](../../../ble_app/test/support/provision_fakes.dart)，样本使用合成数据。

## BS01 指令与状态

1. 写出「入口 → controller 方法 → DP 标识和值 → 实际通道 → 上报解析 → 可见状态」。先核对 [通道装配](../../../ble_app/lib/app/device_control/device_session_providers.dart)。BS01 的 IoT 命令由 HTTP 请求发送，状态通过 MQTT 上报。AR01 的接线单独追踪。
2. 核对 `_sendCommand` 和 `_sendViaSession`。后者有 session 时服从活动通道，两路离线应失败。预览或单页测试可能没有 session，直接走 repository。用带 session 的测试才能证明路由正确。
3. 新 BLE DP 核对协议版本、双向标识映射、查询与写入、长度、字节序、可选位和坏帧。`null` 查询与数值 `0` 有不同含义。codec 校验结构，parser 负责业务范围。用已确认的字节样例核对结果，防止编码和解码同时写错却能互相还原。
4. 检查首连及重连时查询次数、来源、差量字段、另一台设备的上报、旧数据回跳。已有 `0x20` 定义仍需查 codec 注册和调用点。亮度与产品卡当前示例见 [EXAMPLE.md](EXAMPLE.md)。
5. 涉及升级或解绑，先核实实际页面调用和服务端结果。覆盖查版本超时、重复点击、消息归属、订阅解绑、失败后能否重试。按 [工作计划](../../../ble_app/docs/work_plan.md) 核对迁移状态，避免在响应不明时自动向另一条链路重复下发有副作用的操作。

## Flutter 页面与项目约定

- **业务放置**。优先在原 feature 完成。页面 State 只做渲染和短回调，业务逻辑超过 100 行必须拆分，纯布局行数另计。例外在对应 README 写明原因和计划。基础设施先找 `base_flutter`。涉及本地依赖时查 [pubspec.yaml](../../../ble_app/pubspec.yaml) 和实际被引用的源码。
- **Riverpod**。同步动作优先 `NotifierProvider`，异步状态用 `AsyncNotifierProvider`，只读一次性数据用 `FutureProvider`。新 controller 默认 `autoDispose`，长期共享对象说明生命周期。最小组件用 `ref.watch` 及 `select`，回调用 `ref.read(...notifier)`。DTO 和 BLE、MQTT、HTTP 留在数据边界。异步返回核对 `mounted` 及请求归属。
- **界面**。页面先选 `BasePage` 或 `BaseConsumerPage` 配 `BaseConsumerPageState`。复用 `CommonButton`、`CommonTextField`、`CommonText` 和主题样式。弹窗用 [AppDialog](../../../ble_app/lib/shared/widgets/app_dialog.dart)，普通加载弹窗保存句柄并关闭自身。图标、图片、滑块和滚轮先查 [共享组件](../../../ble_app/lib/shared/widgets/)。新资源子目录单独注册。验收小屏、长文案和操作中回退。
- **测试**。控制器优先 `ProviderContainer.test` 和依赖替身。页面测试参照 [首页测试](../../../ble_app/test/features/home/home_page_test.dart)，在需要可见性回调时于 `setUp` 设置 `VisibilityDetectorController.instance.updateInterval = Duration.zero`。用可控制的异步结果确定顺序，避免依靠固定等待时间。
- **翻译**。从 `app_en.arb` 和占位符元数据开始，同步 `app_zh.arb` 及需求涉及的语言，执行 `flutter gen-l10n`。UI 用 `context.l10n`，controller 返回错误码。生成文件随变更核对。当前有 8 份 ARB，[一致性测试](../../../ble_app/test/l10n/arb_consistency_test.dart) 只核对英中，其他语言逐项验收。
- **原生通知**。改 [Pigeon 输入](../../../ble_app/pigeons/notification_settings.dart) 后执行 `dart run pigeon --input pigeons/notification_settings.dart`。核对生成的 Dart、Kotlin、Swift 文件和两端注册，手测系统设置返回。参见 [原生通道指南](../../../ble_app/pigeons/README.md)。
- **会话与环境**。切账号、登出和切环境时检查凭证清理、MQTT 断开、设备会话释放、缓存隔离、客户端重建和路由。生产构建显式核对 `--dart-define=APP_ENV=production` 和日志面板，当前 [默认环境](../../../ble_app/lib/app/config/app_environment.dart) 是 `test`。交付材料里隐去真实账号、设备标识、SSID、密码、令牌、授权码和签名信息。

## 真机证据

只记录任务涉及的组合。示例为「BS01，固件版本，Android 或 iOS 版本，IoT 在线 → 蓝牙恢复 → 操作一次 → 收到哪路上报 → 灯和页面最终表现」。若只能跑替身测试，填「待真机」和最短复测步骤。HTTP 返回、BLE 写入成功、设备上报、用户看到的结果分别记录。
