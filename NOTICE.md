# 来源与独立项目边界

本项目为“ NBT仪表 ”独立源码项目，采用 GPL-3.0-only，见 LICENSE。

初始识别、配置准备界面及测试来自本账号的
[ID4-Carplay-Optimized](https://github.com/ch549235962/ID4-Carplay-Optimized/tree/18d50dba205be5e2e94d9afe1b7d3958f96646b4/vehicle_gauges)，
导出自提交 `18d50dba205be5e2e94d9afe1b7d3958f96646b4`。
本项目移除了对 CarPlay 安装器模块的依赖，新增独立本地存储和 GUI 启动入口。

没有复制用户 VIN、身份报告、SSH 密钥、配对材料、固件、QNX SDK、BMW 库或已有电脑端二进制。
创建本项目不更新或替换此前的电脑端、桌面程序或 CarPlay 仓库。

协议事实参考：
- https://github.com/HadiCherkaoui/klartext/blob/main/docs/protocol-reference.md
- https://github.com/HadiCherkaoui/klartext/blob/main/docs/standard-pids.md
- https://github.com/gediz/bmw-unified-db

未复制上述参考项目的协议实现或数据库。BMW、NBT 与 QNX 等名称分别属于相应权利人；本项目为独立开发项目。

原始 ID4 的静态 HMI 插件结构与 ABI 依据 [nbt-android-auto 的 x86 插件验证记录](https://github.com/JayJay3071/nbt-android-auto/blob/3d1a4164e7b58b519f65149d558fb72983a5e6e3/docs/history/IDRIVE-HELLO.md)。本项目的三表盘由本项目代码绘制，构建使用的 BMW 库来自本地镜像。
