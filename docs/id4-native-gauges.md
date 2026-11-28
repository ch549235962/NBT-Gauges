# ID4 原厂运动仪表分析

原始 NBT／ID4 的功率／扭矩页沿用原厂双表盘。独立的「发动机仪表」页从左到右显示冷却液温度、机油温度、涡轮压力。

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

电脑端的 `id4-window` 同屏显示三只表。`id4-preview --page engine` 可查数值，水温 `92 °C`、油温 `108 °C` 和涡轮表压 `0.8 bar` 的指针位置分别为 `0.52`、约 `0.567` 和 `0.4`。示例量程是 `40–140 °C`、`40–160 °C` 和 `0–2 bar`，仅用于试算。超量程时保留读数，把指针限制在表端。无数据时隐藏指针，零增压仍显示 `0.00 bar`。

已从上述镜像读取原厂 2D Lua 脚本，在 Lua 5.1 中用模拟 HMI 函数执行。将三项归一化读数输入 `0–1` 的范围，水温、油温和涡轮压力分别点亮第 `22`、`24` 和 `17` 个指针位置（全表 `1–41`）。直接将 `92 °C` 连同 `40–140 °C` 原样送入脚本时，指针到了第 `39` 位。这确认了非零起始量程需要先扣除下限，再送入原厂 2D 指针模型。

Lua 测试只覆盖原厂 2D 指针脚本。三项读数使用单独的 HMI 插件页，原厂脚本目前用于比对显示行为。

## 原生插件原型

`native/engine_page.cpp` 提供 QNX x86 的静态页面工厂，`native/NbtEngineGauges.xml` 声明原厂 HMI 可识别的独立菜单入口和图像组件。入口暂放在已有 x86 NBT 插件验证过的「多媒体」类别。页面包含静态模拟读数，适合验证入口、版面和返回行为。原厂运动仪表仍位于「车辆信息」。

用本地 QNX 6.5 SDK 和当前仿真镜像对应的 `libAppFramework.A.so`、`libCoreFramework.A.so` 构建 `libNbtEngineGauges.so`。在 QNX 构建环境中把 `HMI_LIB_DIR` 指向两个库所在的目录，再运行以下命令：

```sh
python -m native.build_resources build/NbtEngineGauges
qcc -V4.4.2,gcc_ntox86_cpp-ne -shared -fPIC -fno-exceptions -fno-rtti -Wl,-z,defs \
  native/engine_page.cpp -L"$HMI_LIB_DIR" -lAppFramework.A -lCoreFramework.A \
  -o build/NbtEngineGauges/libNbtEngineGauges.so
```

资源生成需要 Pillow 10.1+。将构建得到的 `libNbtEngineGauges.so` 放进同一输出目录，再用独立仿真镜像验证：

```sh
python -m native.stage_emulator input.ifs build/NbtEngineGauges build/engine-test.ifs \
  --emulator-tools /path/to/BMW-NBT-Emulator/tools
```

镜像启动时把新插件复制到模拟器的临时磁盘，原厂页面文件保持原样。实时采集和画面更新尚待实现。

本地 `HU_NBT 003_009_004` 仿真中，原生菜单「多媒体 → Engine gauges」已成功打开插件页。这个入口在冷启动后会晚于主菜单出现。原生 RHMI 图像组件的内容宽度约为 308 像素，因此车机版竖排三个表盘。实际打开页面已确认冷却液温度 `92 °C`、机油温度 `108 °C`、涡轮表压 `0.80 bar` 同时完整显示。`build_resources --viewer-panel` 可生成更宽的横排预览，点击「原厂画面」即可返回运行中的 ID4。
