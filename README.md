# NBT仪表

面向原始 **BMW NBT／ID4（x86 QNX）** 的独立车辆仪表开发项目。
设计方向：**电脑识别车辆并匹配配置，NBT 只保存选定数据项，负责采集和显示。**
车机端优先复用原始 ID4 的运动仪表页面，沿用原厂双表盘和交互。

**当前为电脑端配置准备原型：没有可刷写的温度表插件，实车验证配置数为 0。**
首个候选验证车型是用户提供的 **2014 F20／N13**，尚未取得实际 ECU 身份或验证数据流。
不宣称已支持全部 NBT 车型。

## 已实现

- 通过用户指定的车辆网关，以 HSFZ／UDS 读取 VIN、厂商零件号、软件号与软件版本。
- 只允许 `22 F190/F187/F188/F189` 四个身份请求，没有任意诊断命令入口。
- 核对预期 VIN；按 ECU 地址、零件号、软件号和软件版本精确匹配。
- 导入本地身份报告，生成 `deployable=false` 的待验证任务包。
- 未知、缺失、冲突或歧义匹配均拒绝生成部署数据；修改任务包标志不能绕过验证库。
- 独立中文窗口与命令行；不依赖旧 CarPlay 安装器，不修改旧电脑端版本。

## 运行

源码需要 Python 3.10+；核心与测试仅使用标准库，窗口需要 Tkinter。
macOS／Windows 使用已包含 Tkinter 的 Python；Linux 可能需要单独安装系统 Tk 支持。
当前独立仓库只提供源码，没有新的桌面 EXE／APP 发行包。

在仓库目录执行：

```sh
python -m vehicle_gauges gui
```

窗口不会自动连接车辆。连车后填写**车辆网关 IPv4，而不是车机 IP**，核对 ECU 地址，点击读取身份。
默认 ECU 地址 `12` 只是候选值，需结合车辆诊断记录核对；不自动扫描网段或遍历 ECU。
VIN 可用于核对，不能单靠 VIN 或“N13”标签推断实际安装的发动机 ECU。

也可以使用命令行：

```sh
python -m vehicle_gauges identify --gateway YOUR_GATEWAY_IP --ecu 12 --output identity-private.json
python -m vehicle_gauges plan --report identity-private.json --vehicle "2014 F20 N13" --output needs-validation.json
python -m unittest discover -v
```

原始身份报告包含 VIN，仅保留本机，不自动上传。新项目使用自己的 `NBTGauges` 数据目录：
macOS 在 `~/Library/Application Support/NBTGauges`，Windows 在 `%LOCALAPPDATA%\NBTGauges`。
导出任务包使用 VIN 的 SHA-256 绑定，没有 VIN 明文，但哈希不是强匿名保证。

## ID4 原厂运动仪表

本地 ID4 镜像已确认包含原厂表盘资产和指针更新逻辑。新增读数按两组双表盘设计：水温／油温、涡轮压力／水温。原厂功率／扭矩页保留在适配方案中。

在电脑上打开模拟台，可切换两组表盘、滑动调整模拟读数、取消勾选模拟数据缺失：

```sh
python -m vehicle_gauges id4-window
```

也可以在命令行检查两组表盘的模拟输入：

```sh
python -m vehicle_gauges id4-preview --coolant 92 --oil 108
python -m vehicle_gauges id4-preview --page boost --boost 0.8 --coolant 92
```

命令输出模拟读数、示例量程和指针位置（0–1）。涡轮压力以 bar 表示相对大气压的表压。模拟台和命令目前在电脑上运行，车机界面仍待接入。
固件版本证据和后续适配项见 [ID4 原厂仪表分析](docs/id4-native-gauges.md)。

### 仿真镜像下载

[下载 ID4／HU_NBT 003_009_004 x86 仿真镜像（约 250 MiB）](https://media.githubusercontent.com/media/DAviS0d/BMW-NBT-Emulator/08279f65cdb6e5603d1bb8e2037f84c7b72db670/work/bridge-v2/ifs/walthread_keyboard_dma_v2_prio.ifs)
来自 [BMW NBT Emulator](https://github.com/DAviS0d/BMW-NBT-Emulator/tree/08279f65cdb6e5603d1bb8e2037f84c7b72db670)，下载固定在该项目的具体提交。
这是基于原厂 ID4 固件制作的 QEMU 仿真镜像，仅用于电脑仿真。

下载后可运行 `shasum -a 256 walthread_keyboard_dma_v2_prio.ifs` 校验。预期 SHA-256 为 `3e8a20915913e31427ac91b1f5184bc2f51acbdbc4ea7d127332a0f7773cb48b`。

## 后续开发

1. 取得真实 N13 ECU 身份报告，确认水温、油温、压力的读取标识、布局和换算，并对照独立参考读数。
2. 建立经实车验证的精确配置库。不能把通用 `F4xx` 映射直接当成所有 BMW ECU 的支持保证。
3. 验证原厂双表盘的标签、单位、量程和数据绑定，再接入原始 x86 NBT 的轻量采集器。
4. 逐个增加其他 ECU 配置，并验证安装、备份、恢复和运行负载。

拟定采集策略：温度 1 Hz、压力最多 4 Hz、单个在途请求、离开页面停采、数据过期显示不可用、ECU 身份变化停采。
这些是后续 QNX 端的设计要求，尚未实现或实测负载下降；不以水温替代油温，也不显示伪造实时数据。

目前没有车辆写入、刷机、复位、安全访问或诊断会话切换功能。
来源及许可证见 [NOTICE.md](NOTICE.md) 与 [LICENSE](LICENSE)。
