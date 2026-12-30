# 共享连接信息中 authCode 的约束

**行为基线**　`074d8d5`，2026-12-29。接口返回的同一份 MQTT 连接信息供两个流程使用。对照 [共享模型](../../../../ble_app/lib/shared/models/mqtt_connection_info.dart) 和 [配网凭证仓库](../../../../ble_app/lib/features/provision/provision_auth_repository.dart)。

| 给定条件 | 调用入口 | 期望结果 | 现有证据 |
| --- | --- | --- | --- |
| 其他必需字段有效，`authCode` 为 null 或缺失 | `MqttConnectionInfo` 解析 | 可解析，字段保留为空，IoT 建链继续后续步骤 | [首页连接测试](../../../../ble_app/test/features/home/home_connection_controller_test.dart) 断言这两类输入的解析结果 |
| 取连接信息成功，缺少可用授权码 | `HttpProvisionAuthRepository.fetchCredentials` | 在配网认证前抛出格式异常 | [配网认证测试](../../../../ble_app/test/features/provision/provision_auth_repository_test.dart) 覆盖缺失字段 |
| 授权码有效 | 配网凭证传入 DP11 编码器 | 认证字段按 8 字节小端写入 | [协议测试](../../../../ble_app/test/features/provision/provision_ble_protocol_test.dart) 覆盖编码及非法输入 |

**验收边界**　`credentials` 选择前两行的测试文件。编码发生变化时追加最后一行的协议用例。检查空字符串与纯空白输入时额外核对 trim 分支。连接信息解析成功只证明前置条件满足，真实 MQTT 连接还要观察 broker 握手结果。
