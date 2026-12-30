# Android

从 Gradle 插件、模块名、Build Type、Flavor、SDK 配置和合并后的清单定位目标变体。混合应用同时沿上层调用与原生回调核对参数。

- 遇到系统权限、蓝牙或通知，覆盖运行时拒绝、系统设置返回、应用回到前台和 Activity 重建。检查注册与释放是否成对，回调归属哪个生命周期。
- 核对协程作用域和调度器、主线程阻塞、配置变更与进程恢复。旧系统和新系统的权限或 API 差异要有对应观测。
- 用项目 wrapper 查看实际任务。常见 Debug 检查有 `./gradlew :app:testDebugUnitTest` 和 `./gradlew :app:lintDebug`。涉及打包时按变体验证 ABI、资源压缩、混淆及签名配置来源。真机安装、升级和运行结果分别记录。
