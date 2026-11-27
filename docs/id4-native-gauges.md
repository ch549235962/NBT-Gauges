# ID4 原厂运动仪表分析

目标是在原始 NBT／ID4 上使用车机内已有的运动仪表页面，保持原厂双表盘和操作方式。第一阶段验证水温、油温同时显示。涡轮压力需要另外验证轮换使用其中一个表位，或者使用另一组双表盘数据。

## 本地镜像证据

离线检查了本地 ID4 仿真镜像 `nbt-emulator-prio.ifs`。镜像大小 261,873,732 字节，SHA-256 为 `3e8a20915913e31427ac91b1f5184bc2f51acbdbc4ea7d127332a0f7773cb48b`。这是本地仿真用镜像的指纹，不能用它判断其他 ID4 固件版本是否兼容。

| 镜像内文件 | 已确认内容 |
| --- | --- |
| `boot/bin/HmiMain3D` | ELF32、Intel x86。含运动仪表数据表、更新逻辑和 2D 绘制辅助组件的符号信息。文件 SHA-256 为 `554b67d4d6317cfb1715d544874fae8ddd2c975be503c9e2514e2dc2f3a0d693`。 |
| `opt/hmi/data/ro/bmw/scene/scenestructure/sportInstruments_scene.ssf` | 运动仪表场景资源。 |
| `opt/hmi/data/ro/bmw/scene/meshes/sportinstruments/sportInstruments.nfx`、`sportInstruments_m.nfx` | 镜像包含两份运动仪表模型资源。 |
| `opt/hmi/data/ro/common/script/hmi_SportInstrument.lua` | 有 2D 指针和表圈更新逻辑，读取数据模型提供的数值和范围。原逻辑按量程跨度缩放数值，使用非零起点时必须验证传入值是否已经减去下限。 |

仓库用路径和校验值记录原厂文件，验证使用本地镜像。

## 当前验证范围

`id4-preview` 仅在电脑上推演两个表位。水温 `92 °C` 在示例量程 `40–140 °C` 中对应 `0.52`，油温 `108 °C` 在 `40–160 °C` 中约为 `0.567`。超量程时保留输入读数，把指针限制在表端。无数据时读数和指针位置均为空。示例量程用于试算。

下一步是在 ID4 仿真里确认能否通过现有数据接口同时更新标签、单位、刻度和指针，分别检查 2D 与 3D 表盘。当前固件检查和试算还没有验证这些改动能出现在原厂页面上，也没有验证实车数据。
