# 智能家居系统 (Smart Home System)

基于 **STM32F103C8** 双 MCU 架构的物联网智能家居系统，实现环境感知、本地控制、语音交互与 OneNet 云端远程管理。

## 系统架构

```
传感器 → STM32(light) → USART → STM32(onenet) → ESP8266 → WiFi → OneNet 云平台 → 手机APP/小程序
```

| 模块 | 定位 | 核心职责 |
|------|------|----------|
| **light** | 本地感知控制端 | 传感器采集、OLED 显示、语音控制、设备联动 |
| **onenet** | 物联网云端网关 | WiFi 联网、MQTT 接入 OneNet、数据上报、远程指令接收 |

## 硬件清单

### 主控
- STM32F103C8 × 2（ARM Cortex-M3, 64KB Flash, 20KB SRAM）

### 传感器
| 传感器 | 型号 | 协议 | 所属模块 |
|--------|------|------|----------|
| 温湿度 | AHT20 | I2C | light |
| 温湿度 | DHT11 | One-Wire | onenet |
| CO 气体 | MQ-7 | ADC | light |
| 光照 | 光敏电阻 | ADC | light |

### 执行器与交互
| 组件 | 接口 | 所属模块 |
|------|------|----------|
| 0.96" OLED (128x64) | I2C (SSD1306) | 两个模块各一个 |
| RGB LED | TIM1 三路 PWM | light |
| 照明灯 | TIM3 CH2 PWM | light |
| 直流风扇 | TIM3 CH1 PWM | light |
| 蜂鸣器 | GPIO | 两个模块各一个 |
| 语音模块 | USART3 (9600bps) | light |
| 按键 | GPIO (EXTI) | 两个模块 |

### 通信
| 组件 | 说明 |
|------|------|
| ESP8266 | WiFi SoC, AT 固件, STA 模式 |
| CH340C | USB-TTL 串口调试 |

## 开发环境

| 工具 | 说明 |
|------|------|
| IDE | Keil MDK-ARM μVision5 |
| 固件库 | STM32F10x Standard Peripherals Library V3.5 |
| 编译器 | ARM Compiler 5 (armcc) |
| 调试/烧录 | ST-Link (SWD) |
| 云平台 | 中国移动 OneNet |
| 前端 | UniApp（微信小程序 / Android / H5） |

## 快速开始

### 1. 克隆仓库

```bash
git clone https://github.com/dream1144/SmartHome-STM32.git
```

### 2. 打开工程

用 Keil μVision5 分别打开两个模块的工程文件：

- **light 模块：** `智能家居/light (3)/light/Project.uvprojx`
- **onenet 模块：** `智能家居/onenet/onenet/05_onenet_publish_test.uvprojx`

### 3. 硬件连接

#### light 模块接线

| STM32 引脚 | 连接外设 |
|------------|----------|
| PB8, PB9 | AHT20 + OLED (I2C) |
| PA1 | MQ-7 CO 传感器 (ADC) |
| PA0 | 光敏电阻 (ADC) |
| PA6 | 风扇 (TIM3 CH1 PWM) |
| PA7 | 照明灯 (TIM3 CH2 PWM) |
| PB13, PB14, PB15 | RGB LED (TIM1 CH1N/2N/3N) |
| PB1 | LED 指示灯 |
| PB3 | 蜂鸣器（需禁用 JTAG） |
| PB12 | 按键1（LED 切换） |
| PA8 | 按键2（RGB 切换） |
| PA9, PA10 | 连接 onenet 模块 (USART1, 9600bps) |
| PB10, PB11 | 连接语音模块 (USART3, 9600bps) |

#### onenet 模块接线

| STM32 引脚 | 连接外设 |
|------------|----------|
| PA1 | DHT11 温湿度传感器 |
| PA2, PA3 | ESP8266 (USART2, 115200bps) |
| PA9, PA10 | 串口调试 (USART1, 115200bps) |
| PB10, PB11 | 连接 light 模块 (USART3, 9600bps) |
| PC13, PC8, PA12, PC10 | LED 指示灯 |
| PC0 | 蜂鸣器 |
| PC5 | 按键 |

### 4. 配置 OneNet 和 WiFi

在 `智能家居/onenet/onenet/NET/device/inc/esp8266.h` 中修改：

```c
#define ESP8266_WIFI_INFO    "AT+CWJAP=\"你的WiFi名\",\"你的WiFi密码\"\r\n"
```

在 `智能家居/onenet/onenet/NET/onenet/inc/onenet.h` 中修改：

```c
#define PROID       "你的产品ID"
#define ACCESS_KEY  "你的AccessKey"
#define DEVICE_NAME "你的设备名称"
```

### 5. 编译与烧录

1. 在 Keil 中分别编译两个工程
2. 通过 ST-Link 将 hex 文件烧录到对应的 STM32F103C8
3. light 模块上电后将自动开始传感器采集
4. onenet 模块上电后自动连接 WiFi → 连接 OneNet → 开始数据上报

## 模块间通信协议

light 与 onenet 通过 USART (9600bps) 使用自定义帧协议通信：

```
帧格式: AA + 指令码(1B) + 数据(N B) + BB

指令码:
  0x01 = 温度 (4 字节 int32 LE, 单位 ×100)
  0x02 = 湿度 (4 字节 int32 LE, 单位 ×100)
  0x03 = LED 状态 (1 字节, 0=关/1=开)
```

## MQTT Topic 说明

| Topic | 方向 | 用途 |
|-------|------|------|
| `$sys/{PROID}/{device}/thing/property/post` | 设备→云 | 传感器数据上报 (JSON) |
| `$sys/{PROID}/{device}/thing/property/set` | 云→设备 | 远程控制指令下发 |

数据上报 JSON 格式：
```json
{
  "id": "123",
  "params": {
    "temp": {"value": 25.6},
    "humi": {"value": 62.5},
    "led":  {"value": true}
  }
}
```

## 功能清单

| # | 功能 | 模块 | 触发方式 |
|---|------|------|----------|
| 1 | 温湿度采集 (AHT20) | light | 自动 (1s) |
| 2 | 温湿度采集 (DHT11) | onenet | 自动 |
| 3 | CO 浓度检测 | light | 自动 (1s) |
| 4 | 光照强度检测 | light | 自动 (1s) |
| 5 | OLED 中文图形显示 | 两者 | 上电显示 |
| 6 | 烟雾超标报警联动 | light | CO > 5 PPM |
| 7 | 光照自适应调光 | light | 三级自动 |
| 8 | 语音控制开关灯 | light | 语音指令 |
| 9 | 按键手动控制 | 两者 | 物理按键 |
| 10 | RGB LED 调色 | light | 7 色预设 |
| 11 | WiFi 联网 | onenet | 上电自动 |
| 12 | OneNet 云端接入 | onenet | 上电自动 |
| 13 | 传感器数据上报 | onenet | 定时 (5s) |
| 14 | 手机远程控制 | onenet | 云端下发 |

## 目录结构

```
├── 智能家居/
│   ├── light (3)/              # light 模块 Keil 工程
│   │   └── light/
│   │       ├── User/           # main.c + 中断服务
│   │       ├── Hardware/       # 传感器/执行器/通信驱动
│   │       ├── System/         # SysTick 延时
│   │       ├── Start/          # 启动代码
│   │       └── Library/        # STM32F10x 标准外设库 V3.5
│   ├── onenet/                 # onenet 模块 Keil 工程
│   │   └── onenet/
│   │       ├── user/           # main.c
│   │       ├── NET/            # 网络协议栈
│   │       │   ├── MQTT/       # MQTT v3.1.1 协议栈 (MqttKit)
│   │       │   ├── onenet/     # OneNet 平台接口 + HMAC-SHA1 + Base64
│   │       │   └── device/     # ESP8266 AT 驱动
│   │       ├── hardware/       # DHT11, OLED, LED, 按键等驱动
│   │       ├── fwlib/          # STM32F10x 标准外设库 V3.5
│   │       └── core/           # CMSIS 核心文件
│   └── 项目报告.md              # 项目详细文档
├── 智能家居系统项目报告.docx      # Word 版项目报告
└── generate_report.py           # Word 报告生成脚本
```

## 技术栈

- **MCU：** STM32F103C8, 72MHz, ARM Cortex-M3
- **传感器协议：** I2C (GPIO 模拟), One-Wire (单总线), ADC (12-bit SAR)
- **通信：** USART (自定义帧协议), MQTT v3.1.1, WiFi (ESP8266 AT 指令)
- **安全：** HMAC-SHA1 + Base64 + URL 编码 Token 鉴权
- **云平台：** 中国移动 OneNet (物模型, MQTT 接入)
- **前端：** UniApp 跨平台 (微信小程序/Android/H5)

## License

MIT
