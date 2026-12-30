# Apple 平台与 Swift

识别使用的 workspace、project 或 Swift package，确认 scheme、target、构建配置、最低系统版本和模拟器或真机目的地。

- 核对主线程 UI 更新、任务取消、闭包持有、观察者释放，以及前后台切换时迟到的回调。权限变化覆盖首次授权、拒绝和从设置返回。
- 对原生桥接检查方法注册、参数编码、错误返回和目标文件的 target membership。核对能力声明与对应构建配置，尤其在多个 target 共用实现时。
- Swift package 按项目要求运行 `swift test --filter 用例名`。Xcode 项目复用 CI 的 `xcodebuild test` 参数和对应 destination，按需用 `-only-testing`。涉及蓝牙、推送或真实签名时写清真机验证条件。
