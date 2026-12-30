# Java 与 JVM 服务

先看 `pom.xml` 或 Gradle 配置，定位实际模块、Java 版本、项目 wrapper 和 CI 使用的 profile。区分单元测试、带容器的集成测试和依赖外部服务的联调。

- 沿请求入口、校验、服务、持久化和返回值检查契约。对字段缺失、显式空值、旧客户端和序列化格式分别取样。
- 存储写入核对事务边界与真正的提交时机。使用 Spring 代理时检查自调用和异常回滚策略。外部发送、缓存更新和重试要能处理部分失败与并发重复。
- SQL 变化核对旧数据、唯一约束、迁移顺序和查询规模。内存测试库与生产方言有差异时补相应集成证据。
- 沿用现有测试命令。Maven 可按实际模块及用例使用 `./mvnw -Dtest=OrderServiceTest test`，Gradle 可用 `./gradlew :service:test --tests '*OrderServiceTest'`。核对确实执行了目标任务与用例。
