#!/usr/bin/env python3
"""生成智能家居系统项目报告 Word 文档"""

from docx import Document
from docx.shared import Pt, Inches, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.section import WD_ORIENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import os

# ============================================================
# 工具函数
# ============================================================

def set_cell_border(cell, **kwargs):
    """设置单元格边框"""
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    tcBorders = OxmlElement('w:tcBorders')
    for edge in ('start', 'top', 'end', 'bottom', 'insideH', 'insideV'):
        edge_data = kwargs.get(edge)
        if edge_data:
            element = OxmlElement(f'w:{edge}')
            for attr in ['sz', 'val', 'color', 'space']:
                if attr in edge_data:
                    element.set(qn(f'w:{attr}'), str(edge_data[attr]))
            tcBorders.append(element)
    tcPr.append(tcBorders)


def set_run_font(run, font_name_cn, font_name_en, size_pt, bold=False, color=None):
    """设置 run 的中英文字体"""
    run.font.size = Pt(size_pt)
    run.bold = bold
    run.font.name = font_name_en
    r = run._element
    rPr = r.get_or_add_rPr()
    rFonts = OxmlElement('w:rFonts')
    rFonts.set(qn('w:eastAsia'), font_name_cn)
    rFonts.set(qn('w:ascii'), font_name_en)
    rFonts.set(qn('w:hAnsi'), font_name_en)
    rPr.insert(0, rFonts)
    if color:
        run.font.color.rgb = RGBColor(*color)


def add_paragraph_with_font(doc, text, style=None, font_cn='宋体', font_en='Times New Roman',
                             size=12, bold=False, alignment=None, color=None, space_after=6):
    """添加段落并设置中英文字体"""
    p = doc.add_paragraph(style=style)
    if alignment is not None:
        p.alignment = alignment
    p.paragraph_format.space_after = Pt(space_after)
    run = p.add_run(text)
    set_run_font(run, font_cn, font_en, size, bold, color)
    return p


def add_code_block(doc, code_text):
    """添加代码块（灰色背景的等宽字体段落）"""
    for line in code_text.strip().split('\n'):
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.left_indent = Cm(0.5)
        # 添加灰色底纹
        pPr = p._element.get_or_add_pPr()
        shd = OxmlElement('w:shd')
        shd.set(qn('w:val'), 'clear')
        shd.set(qn('w:color'), 'auto')
        shd.set(qn('w:fill'), 'F2F2F2')
        pPr.append(shd)
        run = p.add_run(line)
        set_run_font(run, '宋体', 'Consolas', 9, color=(0, 0, 0))


def add_heading_styled(doc, text, level):
    """添加带中文字体的标题"""
    h = doc.add_heading(text, level=level)
    for run in h.runs:
        set_run_font(run, '黑体', 'Arial', {0: 22, 1: 16, 2: 14, 3: 12}.get(level, 12), bold=True)
    return h


def add_table_with_style(doc, headers, rows, col_widths=None):
    """添加格式化表格"""
    table = doc.add_table(rows=len(rows) + 1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = 'Table Grid'

    # 表头
    for i, header in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = ''
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run(header)
        set_run_font(run, '黑体', 'Arial', 10, bold=True, color=(255, 255, 255))
        # 深蓝背景
        tcPr = cell._tc.get_or_add_tcPr()
        shd = OxmlElement('w:shd')
        shd.set(qn('w:val'), 'clear')
        shd.set(qn('w:color'), 'auto')
        shd.set(qn('w:fill'), '2F5496')
        tcPr.append(shd)

    # 数据行
    for r, row in enumerate(rows):
        for c, val in enumerate(row):
            cell = table.rows[r + 1].cells[c]
            cell.text = ''
            p = cell.paragraphs[0]
            run = p.add_run(str(val))
            set_run_font(run, '宋体', 'Times New Roman', 10)
            # 隔行变色
            if r % 2 == 1:
                tcPr = cell._tc.get_or_add_tcPr()
                shd = OxmlElement('w:shd')
                shd.set(qn('w:val'), 'clear')
                shd.set(qn('w:color'), 'auto')
                shd.set(qn('w:fill'), 'D6E4F0')
                tcPr.append(shd)

    if col_widths:
        for i, width in enumerate(col_widths):
            for row in table.rows:
                row.cells[i].width = Cm(width)

    doc.add_paragraph()  # 表后空行
    return table


def add_bullet(doc, text, level=0):
    """添加项目符号列表"""
    p = doc.add_paragraph(style='List Bullet')
    p.clear()
    run = p.add_run(text)
    set_run_font(run, '宋体', 'Times New Roman', 11)
    if level > 0:
        p.paragraph_format.left_indent = Cm(1.5 * (level + 1))
    return p


# ============================================================
# 文档生成
# ============================================================

def generate_report():
    doc = Document()

    # ---- 页面设置 ----
    section = doc.sections[0]
    section.page_width = Cm(21)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(2.54)
    section.bottom_margin = Cm(2.54)
    section.left_margin = Cm(3.18)
    section.right_margin = Cm(3.18)

    # ================================================================
    # 封面
    # ================================================================
    for _ in range(6):
        doc.add_paragraph()

    add_paragraph_with_font(doc, '智能家居系统', font_cn='黑体', font_en='Arial',
                             size=36, bold=True, alignment=WD_ALIGN_PARAGRAPH.CENTER,
                             color=(47, 84, 150), space_after=12)
    add_paragraph_with_font(doc, '项目技术报告', font_cn='黑体', font_en='Arial',
                             size=28, bold=True, alignment=WD_ALIGN_PARAGRAPH.CENTER,
                             color=(47, 84, 150), space_after=30)

    add_paragraph_with_font(doc, '基于 STM32F103C8 双 MCU 架构的物联网智能家居系统', font_cn='宋体', font_en='Arial',
                             size=14, alignment=WD_ALIGN_PARAGRAPH.CENTER, color=(100, 100, 100), space_after=40)

    cover_info = [
        '项目平台：STM32F103C8 (ARM Cortex-M3)',
        '通信协议：USART / MQTT v3.1.1 / WiFi (ESP8266)',
        '云平台：中国移动 OneNet 物联网开放平台',
        '开发环境：Keil MDK-ARM μVision5',
        '固件库：STM32F10x Standard Peripherals Library V3.5',
    ]
    for info in cover_info:
        add_paragraph_with_font(doc, info, font_cn='宋体', font_en='Arial',
                                 size=11, alignment=WD_ALIGN_PARAGRAPH.CENTER,
                                 color=(80, 80, 80), space_after=4)

    doc.add_page_break()

    # ================================================================
    # 目录占位
    # ================================================================
    add_heading_styled(doc, '目  录', 1)
    add_paragraph_with_font(doc, '（请在 Word 中插入自动目录：引用 → 目录 → 自动目录）',
                             font_cn='宋体', font_en='Arial', size=10, color=(150, 150, 150))
    doc.add_page_break()

    # ================================================================
    # 一、项目概述
    # ================================================================
    add_heading_styled(doc, '一、项目概述', 1)

    add_paragraph_with_font(doc, '本项目是一个基于 STM32F103C8 微控制器的智能家居物联网系统，由两个子模块通过 USART 串口互联协同工作，实现了从环境感知、本地控制到云端远程管理的完整闭环。')

    add_heading_styled(doc, '1.1 系统组成', 2)

    add_table_with_style(doc,
        ['模块', '定位', '核心职责', '主要外设'],
        [
            ['light', '本地感知控制端', '环境数据采集、传感器驱动、OLED 显示、\n语音识别控制、设备联动', 'AHT20、MQ-7、光敏电阻、OLED、\n语音模块、RGB LED、风扇、照明灯、蜂鸣器'],
            ['onenet', '物联网云端网关', 'WiFi 联网、MQTT 接入 OneNet 平台、\n数据上报、远程控制指令接收', 'ESP8266、DHT11、OLED、LED、按键、蜂鸣器'],
        ],
        col_widths=[2, 2.5, 4.5, 5.5]
    )

    add_heading_styled(doc, '1.2 系统架构', 2)
    add_paragraph_with_font(doc, '整体数据流路径如下：')

    arch_text = """传感器 (AHT20/MQ-7/光敏/DHT11)
    │
    ▼
┌──────────────────────────────┐
│   STM32 (light 模块)          │
│   • 传感器数据采集            │
│   • OLED 显示                 │
│   • 语音控制                  │
│   • 烟雾报警联动              │
│   • 自适应调光                │
└──────────┬───────────────────┘
           │ USART1 (自定义帧协议, 9600bps)
           ▼
┌──────────────────────────────┐
│   STM32 (onenet 模块)         │
│   • ESP8266 WiFi 驱动         │
│   • MQTT 协议栈               │
│   • OneNet 鉴权与数据上报     │
│   • 远程指令接收解析           │
└──────────┬───────────────────┘
           │ USART2 (AT指令, 115200bps)
           ▼
┌──────────────────────────────┐
│   ESP8266 WiFi SoC            │
│   AT 固件, STA 模式            │
└──────────┬───────────────────┘
           │ IEEE 802.11 b/g/n
           ▼
┌──────────────────────────────┐
│   中国移动 OneNet 云平台       │
│   设备管理 / 物模型 / 规则引擎  │
└──────────┬───────────────────┘
           │ HTTPS / MQTT
           ▼
┌──────────────────────────────┐
│   UniApp 跨平台前端           │
│   微信小程序 / Android / H5   │
└──────────────────────────────┘"""

    add_code_block(doc, arch_text)

    # ================================================================
    # 二、MCU 平台与开发环境
    # ================================================================
    add_heading_styled(doc, '二、MCU 平台与开发环境', 1)

    add_heading_styled(doc, '2.1 主控芯片', 2)
    add_paragraph_with_font(doc, '系统采用意法半导体 STM32F103C8 作为主控芯片，该芯片基于 ARM Cortex-M3 32 位 RISC 内核，是当前嵌入式 IoT 领域最成熟、应用最广泛的中低端 MCU 之一。')

    add_table_with_style(doc,
        ['参数', '规格'],
        [
            ['内核', 'ARM Cortex-M3 32-bit RISC'],
            ['最大主频', '72 MHz'],
            ['Flash 存储器', '64 KB'],
            ['SRAM', '20 KB'],
            ['工作电压', '2.0V ~ 3.6V'],
            ['封装', 'LQFP48'],
            ['GPIO 数量', '37 个（部分与复用功能共享）'],
            ['定时器', '高级定时器×1 (TIM1), 通用定时器×3 (TIM2/3/4)'],
            ['USART', '3 路 (USART1/2/3)'],
            ['ADC', '2 个 12 位 SAR-ADC (最多 10 通道)'],
            ['I2C', '2 路 (I2C1/2)'],
            ['SPI', '2 路 (SPI1/2)'],
            ['DMA', '7 通道'],
        ],
        col_widths=[4, 11]
    )

    add_heading_styled(doc, '2.2 系统时钟配置', 2)
    add_paragraph_with_font(doc, '系统时钟树采用 HSE (外部高速晶振) 作为时钟源，经 PLL 倍频后驱动系统总线：')
    add_code_block(doc, """时钟源：HSE = 8 MHz (外部石英晶振)
PLL 配置：PLLMUL = ×9 → PLLCLK = 72 MHz
系统时钟：SYSCLK = PLLCLK = 72 MHz
AHB 总线：HCLK = SYSCLK ÷ 1 = 72 MHz
APB1 总线：PCLK1 = HCLK ÷ 2 = 36 MHz (最大限制)
APB2 总线：PCLK2 = HCLK ÷ 1 = 72 MHz

关键外设时钟源：
- USART1: APB2 (72 MHz)
- USART2/3: APB1 (36 MHz)
- TIM1: APB2 × 2 = 144 MHz (定时器时钟倍频)
- TIM3: APB1 × 2 = 72 MHz
- ADC1: APB2 ÷ 6 = 12 MHz (ADC 最大 14 MHz)
- I2C1: APB1 (36 MHz)""")

    add_heading_styled(doc, '2.3 开发工具链', 2)
    add_table_with_style(doc,
        ['工具', '说明'],
        [
            ['IDE', 'Keil MDK-ARM μVision5'],
            ['编译器', 'ARM Compiler 5 (armcc)'],
            ['固件库', 'STM32F10x Standard Peripherals Library V3.5'],
            ['调试器', 'ST-Link / V2 (SWD 两线调试接口)'],
            ['串口工具', 'CH340C USB-TTL (用于调试日志输出)'],
            ['烧录方式', 'ST-Link SWD 或串口 ISP'],
        ],
        col_widths=[4, 11]
    )

    add_heading_styled(doc, '2.4 NVIC 中断优先级配置', 2)
    add_paragraph_with_font(doc, '系统采用 NVIC 优先级分组 2（2 位抢占优先级 + 2 位响应优先级），中断向量表配置如下：')
    add_table_with_style(doc,
        ['中断源', '抢占优先级', '响应优先级', '功能'],
        [
            ['SysTick', '0', '0', '系统滴答定时器（延时基准）'],
            ['USART1_IRQ', '1', '0', 'light 模块间通信接收'],
            ['USART2_IRQ', '1', '0', 'onenet ESP8266 数据接收'],
            ['USART3_IRQ', '1', '0', '语音模块 / 模块间通信接收'],
            ['EXTI9_5_IRQ', '2', '0', 'PA8 按键中断 (RGB 切换)'],
            ['EXTI15_10_IRQ', '2', '0', 'PB12 按键中断 (LED 切换)'],
        ],
        col_widths=[4, 3, 3, 5.5]
    )

    # ================================================================
    # 三、light 模块 — 详细设计
    # ================================================================
    add_heading_styled(doc, '三、light 模块 — 详细设计', 1)

    add_paragraph_with_font(doc, 'light 模块是整个系统的感知与控制核心，负责环境数据的实时采集、本地显示、语音交互和设备联动控制。'
                             '模块基于 STM32F103C8 设计，外接 AHT20 温湿度传感器、MQ-7 一氧化碳传感器、光敏电阻、'
                             '0.96 寸 OLED 显示屏、语音识别模块、RGB LED、直流风扇和照明灯等外设。')

    # 3.1 AHT20
    add_heading_styled(doc, '3.1 AHT20 温湿度传感器采集', 2)

    add_heading_styled(doc, '硬件接口', 3)
    add_paragraph_with_font(doc, 'AHT20 通过 I2C 总线与 STM32 通信。由于 STM32F103C8 硬件 I2C 存在一定的稳定性问题，'
                             '本系统采用 GPIO 模拟 I2C 时序的方式（Bit-banging I2C），使用 PB8 作为 SCL 时钟线、PB9 作为 SDA 数据线。')
    add_table_with_style(doc,
        ['参数', '值'],
        [
            ['通信协议', 'I2C (GPIO 模拟)'],
            ['SCL 引脚', 'PB8 (开漏输出 + 上拉)'],
            ['SDA 引脚', 'PB9 (开漏输出 + 上拉)'],
            ['7 位从机地址', '0x38 (写: 0x70, 读: 0x71)'],
            ['供电电压', '2.2V ~ 5.5V (典型 3.3V)'],
            ['温度精度', '±0.3°C'],
            ['湿度精度', '±2% RH'],
            ['测量范围', '温度: -40 ~ +85°C, 湿度: 0 ~ 100% RH'],
        ],
        col_widths=[4, 11]
    )

    add_heading_styled(doc, 'I2C 模拟时序实现', 3)
    add_paragraph_with_font(doc, '在 OLED.c 中实现了完整的 I2C 主机时序（与 OLED 共用 I2C 总线，通过不同从机地址区分）：')
    add_code_block(doc, """// I2C 起始条件：SCL 高电平时 SDA 产生下降沿
void I2C_Start(void) {
    SDA_OUT();         // SDA 设为输出
    SDA_H; SCL_H;
    delay_us(4);
    SDA_L;             // SDA 下降沿
    delay_us(4);
    SCL_L;             // 钳住总线
}

// I2C 停止条件：SCL 高电平时 SDA 产生上升沿
void I2C_Stop(void) {
    SDA_OUT();
    SDA_L; SCL_H;
    delay_us(4);
    SDA_H;             // SDA 上升沿
    delay_us(4);
}

// I2C 发送一个字节 (MSB 优先)
void I2C_SendByte(uint8_t data) {
    for (uint8_t i = 0; i < 8; i++) {
        if (data & 0x80) SDA_H; else SDA_L;
        delay_us(2);
        SCL_H; delay_us(4);
        SCL_L;
        data <<= 1;
    }
    // 第 9 个时钟：释放 SDA 接收 ACK（本实现不检查 ACK）
    SDA_IN();
    SCL_H; delay_us(4);
    SCL_L;
}""")

    add_heading_styled(doc, 'AHT20 工作流程', 3)
    add_paragraph_with_font(doc, 'AHT20 的完整数据采集流程分为初始化、触发测量、读取数据三个阶段，详细步骤如下：')

    add_paragraph_with_font(doc, '阶段一：初始化与校准检查', bold=True)
    add_code_block(doc, """void AHT20_Init(void) {
    I2C_Start();
    I2C_SendByte(0x70);        // 写地址
    I2C_SendByte(0xBE);        // 初始化命令
    I2C_SendByte(0x08);
    I2C_SendByte(0x00);
    I2C_Stop();
    Delay_ms(10);               // 等待校准完成 (MAX 10ms)

    // 读取状态寄存器，检查 Bit3 (CAL Enable)
    // 若未置位则需重新初始化
    I2C_Start();
    I2C_SendByte(0x71);        // 读地址
    uint8_t status = I2C_ReadByte();
    I2C_Stop();
    // 若 (status & 0x08) == 0，则校准失败，重新发送初始化
}""")

    add_paragraph_with_font(doc, '阶段二：触发测量', bold=True)
    add_code_block(doc, """void AHT20_StartMeasure(void) {
    I2C_Start();
    I2C_SendByte(0x70);       // 写地址
    I2C_SendByte(0xAC);       // 触发测量命令
    I2C_SendByte(0x33);
    I2C_SendByte(0x00);
    I2C_Stop();
}""")

    add_paragraph_with_font(doc, '阶段三：轮询读取数据', bold=True)
    add_code_block(doc, """void AHT20_ReadData(void) {
    uint8_t timeout = 0;
    // 轮询状态寄存器 Bit7 (Busy 标志)，最长等待 100ms
    do {
        I2C_Start();
        I2C_SendByte(0x71);    // 读地址
        AHT20_Data.status_reg = I2C_ReadByte();
        I2C_Stop();
        Delay_ms(1);
        timeout++;
    } while ((AHT20_Data.status_reg & 0x80) && timeout < 100);

    // 读取 6 字节原始数据
    uint8_t buf[6];
    I2C_Start();
    I2C_SendByte(0x71);
    for (int i = 0; i < 6; i++) {
        buf[i] = I2C_ReadByte();
        if (i < 5) I2C_SendAck(0);  // ACK
        else       I2C_SendAck(1);  // NACK (最后字节)
    }
    I2C_Stop();

    // 拼接 20 位原始值
    // buf[1]~buf[2] + buf[3]高4位 = 湿度原始值 (20bit)
    AHT20_Data.humiRaw = (buf[1] << 12) | (buf[2] << 4) | (buf[3] >> 4);
    // buf[3]低4位 + buf[4]~buf[5] = 温度原始值 (20bit)
    AHT20_Data.tempRaw = ((buf[3] & 0x0F) << 16) | (buf[4] << 8) | buf[5];

    // 转换为物理量
    AHT20_Data.humidity = (AHT20_Data.humiRaw / 1048576.0f) * 100.0f;
    AHT20_Data.temperature = (AHT20_Data.tempRaw / 1048576.0f) * 200.0f - 60.0f;
}""")

    add_heading_styled(doc, '数据转换数学原理', 3)
    add_paragraph_with_font(doc, 'AHT20 芯片手册规定：20 位原始值与物理量的转换关系由以下公式定义：')
    add_code_block(doc, """相对湿度 (%RH) = (humiRaw / 2^20) × 100%
                = (humiRaw / 1,048,576) × 100%

温度 (°C)     = (tempRaw / 2^20) × 200°C − 60°C
              = (tempRaw / 1,048,576) × 200 − 60""")
    add_paragraph_with_font(doc, '其中：humiRaw 和 tempRaw 均为 20 位无符号整数（0 ~ 1,048,575）。'
                             '温度公式中的 -60°C 为传感器的最低测量温度偏移量，200°C 为测量跨度。')

    # 3.2 MQ-7
    add_heading_styled(doc, '3.2 MQ-7 一氧化碳传感器与光敏电阻 (ADC)', 2)

    add_heading_styled(doc, '硬件接口', 3)
    add_paragraph_with_font(doc, 'MQ-7 传感器和光敏电阻均通过 STM32 的 12 位 SAR-ADC 外设进行采集，共用 ADC1 的不同通道。')
    add_table_with_style(doc,
        ['参数', 'MQ-7 (CO 传感器)', '光敏电阻 (光照)'],
        [
            ['ADC 外设', 'ADC1', 'ADC1'],
            ['ADC 通道', '通道 1 (CH1)', '通道 0 (CH0)'],
            ['GPIO 引脚', 'PA1', 'PA0'],
            ['分辨率', '12 bit (0 ~ 4095)', '12 bit (0 ~ 4095)'],
            ['参考电压', '3.3V (内部 VREF)', '3.3V (内部 VREF)'],
            ['采样时间', '55.5 周期', '55.5 周期'],
            ['触发方式', '软件触发 (Software Trigger)', '软件触发'],
            ['转换模式', '单次转换 (Single)', '单次转换'],
            ['数据对齐', '右对齐', '右对齐'],
        ],
        col_widths=[3, 5.5, 5.5]
    )

    add_heading_styled(doc, 'ADC 初始化配置', 3)
    add_code_block(doc, """void ADC_Configuration(void) {
    ADC_InitTypeDef ADC_InitStructure;
    GPIO_InitTypeDef GPIO_InitStructure;

    // 1. 时钟使能
    RCC_APB2PeriphClockCmd(RCC_APB2Periph_GPIOA | RCC_APB2Periph_ADC1, ENABLE);
    RCC_ADCCLKConfig(RCC_PCLK2_Div6);  // ADCCLK = 72MHz / 6 = 12MHz

    // 2. GPIO 配置为模拟输入
    GPIO_InitStructure.GPIO_Pin = GPIO_Pin_0 | GPIO_Pin_1;
    GPIO_InitStructure.GPIO_Mode = GPIO_Mode_AIN;  // 模拟输入
    GPIO_Init(GPIOA, &GPIO_InitStructure);

    // 3. ADC 工作参数
    ADC_InitStructure.ADC_Mode = ADC_Mode_Independent;    // 独立模式
    ADC_InitStructure.ADC_ScanConvMode = DISABLE;          // 非扫描模式
    ADC_InitStructure.ADC_ContinuousConvMode = DISABLE;    // 单次转换
    ADC_InitStructure.ADC_ExternalTrigConv = ADC_ExternalTrigConv_None; // 软件触发
    ADC_InitStructure.ADC_DataAlign = ADC_DataAlign_Right; // 右对齐
    ADC_InitStructure.ADC_NbrOfChannel = 1;                // 每次转换 1 通道
    ADC_Init(ADC1, &ADC_InitStructure);

    ADC_Cmd(ADC1, ENABLE);  // 使能 ADC1

    // 4. 校准 (上电后必须执行)
    ADC_ResetCalibration(ADC1);
    while(ADC_GetResetCalibrationStatus(ADC1));
    ADC_StartCalibration(ADC1);
    while(ADC_GetCalibrationStatus(ADC1));
}""")

    add_heading_styled(doc, 'MQ-7 PPM 浓度计算公式推导', 3)
    add_paragraph_with_font(doc, 'MQ-7 传感器的核心是 SnO₂ 半导体气敏元件，其电阻值 RS 随 CO 浓度升高而降低。'
                             '传感器与负载电阻 RL 串联分压，通过测量分压点的电压来推算传感器电阻，再经由特性曲线拟合公式计算出 CO 浓度。')

    add_paragraph_with_font(doc, '第一步：电压采集与平均滤波', bold=True)
    add_code_block(doc, """// 连续采样 10 次取平均值，降低 ADC 噪声
uint32_t adc_sum = 0;
for (int i = 0; i < 10; i++) {
    ADC_SoftwareStartConvCmd(ADC1, ENABLE);
    while (!ADC_GetFlagStatus(ADC1, ADC_FLAG_EOC));
    adc_sum += ADC_GetConversionValue(ADC1);
}
float adc_avg = adc_sum / 10.0f;""")

    add_paragraph_with_font(doc, '第二步：ADC 值转换为电压', bold=True)
    add_code_block(doc, """// VCC = 5V, ADC 分辨率 12 bit = 4096 级
// Vout = ADC_Value × (VREF / 4096)
float Vout = adc_avg * 5.0f / 4096.0f;""")

    add_paragraph_with_font(doc, '第三步：计算传感器电阻 RS', bold=True)
    add_code_block(doc, """// MQ-7 传感器模块电路：
//   VCC ── RS (传感器) ──┬── Vout ── ADC
//                        │
//                        RL (负载电阻 = 1kΩ)
//                        │
//                       GND
//
// Vout = VCC × RL / (RS + RL)
//  → RS = (VCC - Vout) × RL / Vout
//     = (5 - Vout) × 1000 / Vout                      (RL = 1000Ω)
//     = (5 - Vout) / (Vout × 0.001)
//     = (5 - Vout) / (Vout × 0.5)  ← 代码中使用了归一化 RL 值

float RS = (5.0f - Vout) / (Vout * 0.5f);  // 其中 0.5 为归一化系数""")

    add_paragraph_with_font(doc, '第四步：PPM 浓度计算（幂律拟合）', bold=True)
    add_code_block(doc, """// MQ-7 灵敏度特性曲线：RS/R0 比值与气体浓度的关系近似幂函数
// RS/R0 = A × C^B
//  → C = (A × R0 / RS)^(1/B)
//
// 参数标定 (洁净空气中 R0 ≈ 6.64, 取决于具体传感器批次)：
#define R0      6.64f        // 传感器在 100ppm CO 中的 RS/R0 比值标定值
#define COEFF_A 11.5428f     // 特性曲线系数 A (浓度 1 时的 RS/R0)
#define EXP_B   0.6549f      // 特性曲线指数 B (双对数斜率)
//
// PPM = pow(COEFF_A × R0 / RS, EXP_B)
//     = (11.5428 × 6.64 / RS)^0.6549

float ppm = pow(COEFF_A * R0 / RS, EXP_B);""")

    add_paragraph_with_font(doc, '关于 MQ-7 特性曲线：MQ-7 对 CO 的灵敏度在 20ppm~2000ppm 范围内近似满足 '
                             'RS/R0 = 11.5428 × C^(-0.6549)，取反函数即得到上述 PPM 计算公式。'
                             '参数 COEFF_A 和 EXP_B 通过对数据手册中的灵敏度曲线进行幂函数拟合获得。')

    add_heading_styled(doc, '光敏电阻读取', 3)
    add_paragraph_with_font(doc, '光敏电阻直接读取 ADC 值（0~4095）作为相对光照强度，不做物理量（Lux）换算。'
                             '值越大表示环境越亮（光照越强），值越小表示环境越暗。此值供自适应调光逻辑使用（详见 3.10 节）。')

    # 3.3 OLED
    add_heading_styled(doc, '3.3 OLED 显示屏驱动 (SSD1306)', 2)

    add_heading_styled(doc, '硬件接口', 3)
    add_paragraph_with_font(doc, '采用 0.96 英寸 OLED 显示模块，驱动芯片为 SSD1306，分辨率为 128×64 像素，'
                             '通过 I2C 接口与 MCU 通信（与 AHT20 共用 I2C 总线）。')
    add_table_with_style(doc,
        ['参数', '值'],
        [
            ['显示尺寸', '0.96 英寸'],
            ['分辨率', '128 × 64 像素'],
            ['驱动芯片', 'SSD1306'],
            ['通信接口', 'I2C (GPIO 模拟)'],
            ['SCL 引脚', 'PB8'],
            ['SDA 引脚', 'PB9'],
            ['从机地址', '0x78 (写: 0x78, 与 AHT20 的 0x38 区分)'],
            ['显示颜色', '单色 (白光 / 蓝光)'],
            ['工作电压', '3.3V'],
        ],
        col_widths=[4, 11]
    )

    add_heading_styled(doc, 'SSD1306 显示存储模型', 3)
    add_paragraph_with_font(doc, 'SSD1306 将 128×64 像素的屏幕划分为 8 个"页"（Page 0~7），每页包含 8 行像素 × 128 列。'
                             '每一列对应 1 字节的显示数据，该字节的 8 个位分别控制该列中 8 行像素的点亮状态（1=亮, 0=灭）。')
    add_code_block(doc, """屏幕坐标映射：
  Page 0 (COM0~COM7)  ── 屏幕最顶部 8 行
  Page 1 (COM8~COM15) ── ...
  ...
  Page 7 (COM56~COM63) ── 屏幕最底部 8 行

坐标定位方式（两步）：
  1. Y 坐标 (页地址):   命令 0xB0 | page_number  (设置当前页 0~7)
  2. X 坐标 (列地址):   命令 0x00 | (col & 0x0F) → 0x10 | (col >> 4)
                       (分别设置列地址的低 4 位和高 4 位，范围 0~127)""")

    add_heading_styled(doc, 'I2C 命令/数据发送区分', 3)
    add_paragraph_with_font(doc, 'SSD1306 通过 I2C 控制字节区分命令和数据：控制字节 0x00 表示后续字节为命令，0x40 表示后续字节为显示数据。')
    add_code_block(doc, """// 写命令
void OLED_WriteCmd(uint8_t cmd) {
    I2C_Start();
    I2C_SendByte(0x78);   // 从机地址
    I2C_SendByte(0x00);   // 控制字节：命令
    I2C_SendByte(cmd);    // 命令数据
    I2C_Stop();
}

// 写数据
void OLED_WriteData(uint8_t data) {
    I2C_Start();
    I2C_SendByte(0x78);   // 从机地址
    I2C_SendByte(0x40);   // 控制字节：数据
    I2C_SendByte(data);   // 显示数据
    I2C_Stop();
}""")

    add_heading_styled(doc, 'SSD1306 初始化序列', 3)
    add_paragraph_with_font(doc, '初始化包含 17 条命令，用于配置显示方向、电荷泵、对比度等参数：')
    add_code_block(doc, """void OLED_Init(void) {
    OLED_WriteCmd(0xAE);  // 1. 关闭显示 (Display OFF)
    OLED_WriteCmd(0x80);  // 2. 时钟分频/振荡器频率
    OLED_WriteCmd(0x3F);  // 3. 多路复用比 64
    OLED_WriteCmd(0x00);  // 4. 显示偏移 0
    OLED_WriteCmd(0x40);  // 5. 显示起始行 0
    OLED_WriteCmd(0xA1);  // 6. 段重映射 (左右反置)
    OLED_WriteCmd(0xC8);  // 7. COM 扫描方向 (上下反置)
    OLED_WriteCmd(0x12);  // 8. COM 引脚硬件配置
    OLED_WriteCmd(0xCF);  // 9. 对比度 0xCF
    OLED_WriteCmd(0xF1);  // 10. 预充电周期
    OLED_WriteCmd(0x30);  // 11. VCOMH 电压
    OLED_WriteCmd(0xA4);  // 12. 全屏显示关闭 (正常模式)
    OLED_WriteCmd(0xA6);  // 13. 正常显示 (非反色)
    OLED_WriteCmd(0x14);  // 14. 电荷泵使能
    OLED_WriteCmd(0xAF);  // 15. 开启显示 (Display ON)
}""")

    add_heading_styled(doc, 'ASCII 字符显示', 3)
    add_paragraph_with_font(doc, '使用 8×16 像素字库 OLED_F8x16[]，每个字符占 2 页（16 行），先写上半页 8 字节再写下半页 8 字节。')
    add_code_block(doc, """void OLED_ShowChar(uint8_t x, uint8_t y, char ch) {
    uint8_t c = ch - ' ';  // 字库偏移（从空格开始）
    // 上半页 (8 行)
    OLED_SetPos(x, y);
    for (uint8_t i = 0; i < 8; i++)
        OLED_WriteData(OLED_F8x16[c * 16 + i]);
    // 下半页 (8 行)
    OLED_SetPos(x, y + 1);
    for (uint8_t i = 0; i < 8; i++)
        OLED_WriteData(OLED_F8x16[c * 16 + i + 8]);
}""")

    add_heading_styled(doc, '中文汉字显示', 3)
    add_paragraph_with_font(doc, '采用 32×32 点阵字库，使用 PCtoLCD2002 取模软件预先提取"智能家居"四个汉字的点阵数据，'
                             '每个字占 128 字节（4 页 × 32 列），逐页逐列写入 OLED 显示缓冲。')
    add_code_block(doc, """// "智"字的 32x32 点阵数据 (取模方式: 逐列式, 从上到下, 从左到右)
unsigned char code HanZi_Zhi[] = {
    0x00,0x00,0x00,0x00, 0x00,0x00,0x00,0x00,
    // ... 共 128 字节
};

void OLED_ShowChinese(uint8_t x, uint8_t y, uint8_t index) {
    // 4 页 × 32 列 = 128 字节
    for (uint8_t page = 0; page < 4; page++) {
        OLED_SetPos(x, y + page);
        for (uint8_t col = 0; col < 32; col++) {
            OLED_WriteData(ChineseFont[index][page * 32 + col]);
        }
    }
}""")

    add_heading_styled(doc, 'BMP 位图图标显示', 3)
    add_paragraph_with_font(doc, '系统预置了房屋图标、开灯图标、关灯图标三个 BMP 位图，通过取模软件将图片转换为 1-bit 位图数组，'
                             '按同样的逐页逐列方式写入 OLED 显示。在主循环中根据 LED 状态动态切换显示开灯/关灯图标。')

    # 3.4 语音模块
    add_heading_styled(doc, '3.4 语音识别模块交互', 2)

    add_heading_styled(doc, '硬件接口', 3)
    add_table_with_style(doc,
        ['参数', '发送 (TX)', '接收 (RX)'],
        [
            ['USART 外设', 'USART3', 'USART3'],
            ['GPIO 引脚', 'PB10 (USART3_TX)', 'PB11 (USART3_RX)'],
            ['波特率', '9600 bps', '9600 bps'],
            ['数据位', '8', '8'],
            ['停止位', '1', '1'],
            ['校验位', '无', '无'],
            ['中断', '不使用 (轮询发送)', 'USART3_IRQn (中断接收)'],
        ],
        col_widths=[3, 5.5, 5.5]
    )

    add_heading_styled(doc, '接收协议（语音指令）', 3)
    add_paragraph_with_font(doc, '语音模块通过 USART3 向 STM32 发送语音识别结果，使用三状态机解帧。帧格式极简：'
                             'AA + 指令码 (1B) + AA。')
    add_code_block(doc, """语音指令帧格式 (接收):
┌─────┬─────┬─────┐
│ AA  │ CMD │ AA  │
│1Byte│1Byte│1Byte│
└─────┴─────┴─────┘
  帧头   指令  帧尾

指令码定义:
  0x01 = 开灯 (Turn ON)
  其他 = 关灯 (Turn OFF)

接收状态机 (VOICE.c):
  状态 0: 等待 0xAA (帧头)
         → 收到 0xAA → 进入状态 1
  状态 1: 接收指令码
         → 存入 voice_cmd → 进入状态 2
  状态 2: 等待 0xAA (帧尾)
         → 收到 0xAA → 帧接收完成，置标志位 Voice_Flag = 1
         → 未收到 → 回状态 0 (丢弃不完整帧)""")

    add_heading_styled(doc, '发送协议（传感器数据播报）', 3)
    add_paragraph_with_font(doc, '主循环中将传感器数据通过自定义帧格式发回语音模块，供其播报：')
    add_code_block(doc, """传感器数据播报帧格式 (发送):
┌─────┬─────┬─────┬──────────────────┬─────┬─────┐
│ AA  │ 55  │ CMD │ Data (4B LE)     │ 55  │ AA  │
│1Byte│1Byte│1Byte│    4 Bytes       │1Byte│1Byte│
└─────┴─────┴─────┴──────────────────┴─────┴─────┘
  帧头1 帧头2 指令码 int32 小端序数据  帧尾1 帧尾2

指令码:
  0x01 = CO 浓度 (烟雾值, int32 LE)
  0x02 = 温度 (int32 LE, 单位 °C)
  0x03 = 湿度 (int32 LE, 单位 %RH)""")

    # 3.5 PWM
    add_heading_styled(doc, '3.5 PWM 双路输出（风扇 + 照明灯）', 2)

    add_heading_styled(doc, '硬件接口', 3)
    add_table_with_style(doc,
        ['参数', '风扇 (FAN)', '照明灯 (LAMP)'],
        [
            ['定时器', 'TIM3', 'TIM3'],
            ['通道', 'CH1', 'CH2'],
            ['GPIO 引脚', 'PA6 (复用推挽输出)', 'PA7 (复用推挽输出)'],
            ['PWM 频率', '1 kHz', '1 kHz'],
            ['占空比范围', '0 ~ 999 (0% ~ 100%)', '0 ~ 999 (0% ~ 100%)'],
            ['PWM 模式', 'PWM Mode 1', 'PWM Mode 1'],
            ['输出极性', '高电平有效', '高电平有效'],
        ],
        col_widths=[3, 5.5, 5.5]
    )

    add_heading_styled(doc, 'TIM3 初始化配置', 3)
    add_code_block(doc, """void PWM_Init(void) {
    TIM_TimeBaseInitTypeDef TIM_TimeBaseStructure;
    TIM_OCInitTypeDef TIM_OCInitStructure;
    GPIO_InitTypeDef GPIO_InitStructure;

    // 1. 时钟使能
    RCC_APB2PeriphClockCmd(RCC_APB2Periph_GPIOA, ENABLE);
    RCC_APB1PeriphClockCmd(RCC_APB1Periph_TIM3, ENABLE);  // TIM3 on APB1

    // 2. GPIO 配置 (PA6=CH1, PA7=CH2) 复用推挽输出
    GPIO_InitStructure.GPIO_Pin = GPIO_Pin_6 | GPIO_Pin_7;
    GPIO_InitStructure.GPIO_Mode = GPIO_Mode_AF_PP;   // 复用推挽输出
    GPIO_InitStructure.GPIO_Speed = GPIO_Speed_50MHz;
    GPIO_Init(GPIOA, &GPIO_InitStructure);

    // 3. 时基配置
    //    TIM3 时钟 = APB1 × 2 = 36MHz × 2 = 72MHz (APB1 预分频≠1 时定时器时钟倍频)
    //    预分频 = 71 → 计数器时钟 = 72MHz / (71+1) = 1MHz
    //    自动重装载 = 999 → PWM 周期 = 1000 × 1μs = 1ms → f_PWM = 1kHz
    TIM_TimeBaseStructure.TIM_Period = 999;       // ARR
    TIM_TimeBaseStructure.TIM_Prescaler = 71;     // PSC
    TIM_TimeBaseStructure.TIM_ClockDivision = 0;
    TIM_TimeBaseStructure.TIM_CounterMode = TIM_CounterMode_Up;
    TIM_TimeBaseInit(TIM3, &TIM_TimeBaseStructure);

    // 4. CH1 输出比较配置 (PA6 = 风扇)
    TIM_OCInitStructure.TIM_OCMode = TIM_OCMode_PWM1;      // PWM 模式 1
    TIM_OCInitStructure.TIM_OutputState = TIM_OutputState_Enable;
    TIM_OCInitStructure.TIM_Pulse = 0;                      // 初始占空比 0
    TIM_OCInitStructure.TIM_OCPolarity = TIM_OCPolarity_High; // 高电平有效
    TIM_OC1Init(TIM3, &TIM_OCInitStructure);
    TIM_OC1PreloadConfig(TIM3, TIM_OCPreload_Enable);       // 预装载使能

    // 5. CH2 输出比较配置 (PA7 = 照明灯)
    TIM_OCInitStructure.TIM_Pulse = 0;
    TIM_OC2Init(TIM3, &TIM_OCInitStructure);
    TIM_OC2PreloadConfig(TIM3, TIM_OCPreload_Enable);

    TIM_Cmd(TIM3, ENABLE);  // 使能 TIM3
}""")

    add_heading_styled(doc, '占空比调节接口', 3)
    add_code_block(doc, """// 风扇占空比设置 (0~999, 对应 0%~100%)
void PWM_SetFan(uint16_t duty) {
    TIM_SetCompare1(TIM3, duty);  // 更新 CCR1
}

// 照明灯占空比设置 (0~999)
void PWM_SetLamp(uint16_t duty) {
    TIM_SetCompare2(TIM3, duty);  // 更新 CCR2
}""")

    # 3.6 RGB LED
    add_heading_styled(doc, '3.6 RGB LED PWM 调色', 2)

    add_heading_styled(doc, '硬件接口与特性', 3)
    add_paragraph_with_font(doc, 'RGB LED 使用高级定时器 TIM1 的三路互补输出通道实现全彩控制。'
                             '采用共阳极 RGB LED 模块，因此 PWM 占空比与亮度成反比（占空比越小，LED 越亮）。')
    add_table_with_style(doc,
        ['参数', '红色 (R)', '绿色 (G)', '蓝色 (B)'],
        [
            ['定时器', 'TIM1', 'TIM1', 'TIM1'],
            ['通道', 'CH1N (互补)', 'CH2N (互补)', 'CH3N (互补)'],
            ['GPIO 引脚', 'PB13', 'PB14', 'PB15'],
            ['PWM 频率', '约 3.9 kHz', '约 3.9 kHz', '约 3.9 kHz'],
            ['分辨率', '256 级 (0~255)', '256 级 (0~255)', '256 级 (0~255)'],
            ['极性', '共阳极 (低占空比=亮)', '共阳极 (低占空比=亮)', '共阳极 (低占空比=亮)'],
        ],
        col_widths=[3, 4, 4, 4]
    )

    add_heading_styled(doc, 'TIM1 高级定时器配置要点', 3)
    add_paragraph_with_font(doc, 'TIM1 作为高级定时器，与通用定时器 TIM3 的关键区别是需要额外配置：'
                             '1) 死区时间寄存器 (TIM_BDTR)；2) 主输出使能 MOE (Main Output Enable)。'
                             '这两个配置是高级定时器互补输出通道正常工作的必要前提。')
    add_code_block(doc, """void RGB_Init(void) {
    TIM_TimeBaseInitTypeDef TIM_TimeBaseStructure;
    TIM_OCInitTypeDef TIM_OCInitStructure;
    TIM_BDTRInitTypeDef TIM_BDTRInitStructure;
    GPIO_InitTypeDef GPIO_InitStructure;

    // 1. 时钟使能 (TIM1 on APB2, AFIO for remap)
    RCC_APB2PeriphClockCmd(RCC_APB2Periph_GPIOB | RCC_APB2Periph_TIM1 |
                           RCC_APB2Periph_AFIO, ENABLE);

    // 2. GPIO 配置为复用推挽输出
    GPIO_InitStructure.GPIO_Pin = GPIO_Pin_13 | GPIO_Pin_14 | GPIO_Pin_15;
    GPIO_InitStructure.GPIO_Mode = GPIO_Mode_AF_PP;
    GPIO_InitStructure.GPIO_Speed = GPIO_Speed_50MHz;
    GPIO_Init(GPIOB, &GPIO_InitStructure);

    // 3. 时基配置
    //    TIM1 时钟 = APB2 × 2 = 72MHz × 2 = 144MHz? NO!
    //    因为 APB2 预分频 = 1，定时器时钟 = APB2 = 72MHz
    //    预分频 = 71 → 计数器时钟 = 72MHz / 72 = 1MHz
    //    自动重装载 = 255 → PWM 周期 = 256μs → f_PWM ≈ 3906Hz
    TIM_TimeBaseStructure.TIM_Period = 255;
    TIM_TimeBaseStructure.TIM_Prescaler = 71;
    TIM_TimeBaseStructure.TIM_ClockDivision = 0;
    TIM_TimeBaseStructure.TIM_CounterMode = TIM_CounterMode_Up;
    TIM_TimeBaseStructure.TIM_RepetitionCounter = 0;
    TIM_TimeBaseInit(TIM1, &TIM_TimeBaseStructure);

    // 4. 三路 PWM 输出配置 (互补通道 CH1N/CH2N/CH3N)
    TIM_OCInitStructure.TIM_OCMode = TIM_OCMode_PWM1;
    TIM_OCInitStructure.TIM_OutputState = TIM_OutputState_Enable;
    TIM_OCInitStructure.TIM_OutputNState = TIM_OutputNState_Enable; // 互补输出使能
    TIM_OCInitStructure.TIM_Pulse = 255;         // 初始占空比 (共阳极, 255=全灭)
    TIM_OCInitStructure.TIM_OCPolarity = TIM_OCPolarity_High;
    TIM_OCInitStructure.TIM_OCNPolarity = TIM_OCNPolarity_High;
    TIM_OCInitStructure.TIM_OCIdleState = TIM_OCIdleState_Reset;
    TIM_OCInitStructure.TIM_OCNIdleState = TIM_OCNIdleState_Reset;

    TIM_OC1Init(TIM1, &TIM_OCInitStructure);      // CH1N → PB13 (R)
    TIM_OC2Init(TIM1, &TIM_OCInitStructure);      // CH2N → PB14 (G)
    TIM_OC3Init(TIM1, &TIM_OCInitStructure);      // CH3N → PB15 (B)

    // 5. 死区与刹车配置 (高级定时器必需)
    TIM_BDTRInitStructure.TIM_OSSRState = TIM_OSSRState_Enable;
    TIM_BDTRInitStructure.TIM_OSSIState = TIM_OSSIState_Enable;
    TIM_BDTRInitStructure.TIM_LOCKLevel = TIM_LOCKLevel_OFF;
    TIM_BDTRInitStructure.TIM_DeadTime = 0;        // 死区时间 (此处不需要)
    TIM_BDTRInitStructure.TIM_Break = TIM_Break_Disable;
    TIM_BDTRInitStructure.TIM_BreakPolarity = TIM_BreakPolarity_High;
    TIM_BDTRInitStructure.TIM_AutomaticOutput = TIM_AutomaticOutput_Enable;
    TIM_BDTRConfig(TIM1, &TIM_BDTRInitStructure);

    // 6. ⚠️ 高级定时器关键步骤：使能主输出 MOE
    //    不执行此步骤，TIM1 的 CH1N/CH2N/CH3N 将无任何 PWM 信号输出！
    TIM_CtrlPWMOutputs(TIM1, ENABLE);

    TIM_Cmd(TIM1, ENABLE);
}""")

    add_heading_styled(doc, '7 种预设颜色定义', 3)
    add_code_block(doc, """// 共阳极 RGB LED：占空比 0 = 最亮, 255 = 熄灭
// 以下颜色值为 CCR 占空比值 (非 RGB 亮度值)
typedef enum {
    RED    = 0,  // R=0,   G=255, B=255  → 纯红
    GREEN  = 1,  // R=255, G=0,   B=255  → 纯绿
    BLUE   = 2,  // R=255, G=255, B=0    → 纯蓝
    YELLOW = 3,  // R=0,   G=0,   B=255  → 黄色 (红+绿)
    PURPLE = 4,  // R=0,   G=255, B=0    → 紫色 (红+蓝)
    CYAN   = 5,  // R=255, G=0,   B=0    → 青色 (绿+蓝)
    WHITE  = 6,  // R=0,   G=0,   B=0    → 白色 (全亮)
} Color_TypeDef;

void RGB_SetColor(Color_TypeDef color) {
    switch (color) {
        case RED:    TIM_SetCompare1(TIM1, 0);
                     TIM_SetCompare2(TIM1, 255);
                     TIM_SetCompare3(TIM1, 255); break;
        case GREEN:  TIM_SetCompare1(TIM1, 255);
                     TIM_SetCompare2(TIM1, 0);
                     TIM_SetCompare3(TIM1, 255); break;
        case BLUE:   TIM_SetCompare1(TIM1, 255);
                     TIM_SetCompare2(TIM1, 255);
                     TIM_SetCompare3(TIM1, 0);   break;
        case YELLOW: TIM_SetCompare1(TIM1, 0);
                     TIM_SetCompare2(TIM1, 0);
                     TIM_SetCompare3(TIM1, 255); break;
        case PURPLE: TIM_SetCompare1(TIM1, 0);
                     TIM_SetCompare2(TIM1, 255);
                     TIM_SetCompare3(TIM1, 0);   break;
        case CYAN:   TIM_SetCompare1(TIM1, 255);
                     TIM_SetCompare2(TIM1, 0);
                     TIM_SetCompare3(TIM1, 0);   break;
        case WHITE:  TIM_SetCompare1(TIM1, 0);
                     TIM_SetCompare2(TIM1, 0);
                     TIM_SetCompare3(TIM1, 0);   break;
    }
}""")

    # 3.7 蜂鸣器与按键
    add_heading_styled(doc, '3.7 蜂鸣器与按键', 2)

    add_heading_styled(doc, '蜂鸣器', 3)
    add_paragraph_with_font(doc, '蜂鸣器使用 GPIO PB3 控制。PB3 默认复用为 JTAG 调试接口的 JTDO 功能，'
                             '因此需要先通过 AFIO 重映射关闭 JTAG 功能（保留 SWD），才能将 PB3 作为普通 GPIO 使用。')
    add_code_block(doc, """void Beep_Init(void) {
    GPIO_InitTypeDef GPIO_InitStructure;

    RCC_APB2PeriphClockCmd(RCC_APB2Periph_GPIOB | RCC_APB2Periph_AFIO, ENABLE);
    GPIO_PinRemapConfig(GPIO_Remap_SWJ_JTAGDisable, ENABLE); // 关闭JTAG，保留SWD

    GPIO_InitStructure.GPIO_Pin = GPIO_Pin_3;
    GPIO_InitStructure.GPIO_Mode = GPIO_Mode_Out_PP;  // 推挽输出
    GPIO_InitStructure.GPIO_Speed = GPIO_Speed_50MHz;
    GPIO_Init(GPIOB, &GPIO_InitStructure);

    Beep_Off();  // 初始关闭: PB3 = 1 (低电平有效蜂鸣器, 高电平=关闭)
}""")

    add_heading_styled(doc, '按键中断', 3)
    add_paragraph_with_font(doc, '两个按键分别连接 PB12 和 PA8，配置为 GPIO 上拉输入 + 外部中断下降沿触发。'
                             '按键按下时 GPIO 由高变低，触发 EXTI 中断，在中断服务函数中通过软件标志位实现去抖动。')
    add_code_block(doc, """// 按键硬件配置
void Key_Init(void) {
    GPIO_InitTypeDef GPIO_InitStructure;
    EXTI_InitTypeDef EXTI_InitStructure;
    NVIC_InitTypeDef NVIC_InitStructure;

    RCC_APB2PeriphClockCmd(RCC_APB2Periph_GPIOB | RCC_APB2Periph_GPIOA |
                           RCC_APB2Periph_AFIO, ENABLE);

    // PB12: 上拉输入, EXTI Line 12, 下降沿触发
    GPIO_InitStructure.GPIO_Pin = GPIO_Pin_12;
    GPIO_InitStructure.GPIO_Mode = GPIO_Mode_IPU;  // 上拉输入
    GPIO_Init(GPIOB, &GPIO_InitStructure);
    GPIO_EXTILineConfig(GPIO_PortSourceGPIOB, GPIO_PinSource12);
    EXTI_InitStructure.EXTI_Line = EXTI_Line12;
    EXTI_InitStructure.EXTI_Mode = EXTI_Mode_Interrupt;
    EXTI_InitStructure.EXTI_Trigger = EXTI_Trigger_Falling;
    EXTI_InitStructure.EXTI_LineCmd = ENABLE;
    EXTI_Init(&EXTI_InitStructure);

    // PA8: 上拉输入, EXTI Line 8, 下降沿触发
    GPIO_InitStructure.GPIO_Pin = GPIO_Pin_8;
    GPIO_Init(GPIOA, &GPIO_InitStructure);
    GPIO_EXTILineConfig(GPIO_PortSourceGPIOA, GPIO_PinSource8);
    EXTI_InitStructure.EXTI_Line = EXTI_Line8;
    EXTI_Init(&EXTI_InitStructure);

    // NVIC 配置 (两组中断)
    NVIC_InitStructure.NVIC_IRQChannel = EXTI15_10_IRQn;  // PB12
    NVIC_InitStructure.NVIC_IRQChannelPreemptionPriority = 2;
    NVIC_InitStructure.NVIC_IRQChannelSubPriority = 0;
    NVIC_InitStructure.NVIC_IRQChannelCmd = ENABLE;
    NVIC_Init(&NVIC_InitStructure);

    NVIC_InitStructure.NVIC_IRQChannel = EXTI9_5_IRQn;    // PA8
    NVIC_Init(&NVIC_InitStructure);
}

// 软件去抖动 (在中断服务函数中)
void EXTI15_10_IRQHandler(void) {
    if (EXTI_GetITStatus(EXTI_Line12)) {
        static uint32_t last_tick = 0;
        if (SysTick_Get() - last_tick > 50) {  // 50ms 去抖
            LED_Toggle();       // PB12 → 切换 LED 状态
            last_tick = SysTick_Get();
        }
        EXTI_ClearITPendingBit(EXTI_Line12);
    }
}""")

    # 3.8 USART1 模块间通信
    add_heading_styled(doc, '3.8 USART1 模块间通信（light → onenet）', 2)

    add_heading_styled(doc, '自定义帧协议设计', 3)
    add_paragraph_with_font(doc, 'light 模块通过 USART1 向 onenet 模块发送传感器数据。通信协议采用自定义帧格式，'
                             '以 AA/BB 作为帧边界标识，通过状态机解析，避免使用 Modbus 等较重协议。')
    add_code_block(doc, """帧格式:
┌─────┬─────┬────────────────┬─────┐
│ AA  │ CMD │   Data (N B)   │ BB  │
│0xAA │ 1B  │    N Bytes     │0xBB │
└─────┴─────┴────────────────┴─────┘
  帧头   指令     数据负载       帧尾

指令码定义:
  0x01 = 温度 (4 字节 int32, 小端序, 单位 ×100 以保留两位小数)
         例: 温度 25.63°C → int32 = 2563 → 字节序列 [0x03, 0x0A, 0x00, 0x00]
  0x02 = 湿度 (4 字节 int32, 小端序, 单位 ×100)
         例: 湿度 62.50% → int32 = 6250 → 字节序列 [0x6A, 0x18, 0x00, 0x00]
  0x03 = LED 状态 (1 字节, 0=关, 1=开)""")

    add_heading_styled(doc, '发送函数', 3)
    add_code_block(doc, """void Uart_Send_Temp(int32_t temp_x100) {
    uint8_t buf[6];
    buf[0] = 0xAA;       // 帧头
    buf[1] = 0x01;       // 指令: 温度
    buf[2] = temp_x100 & 0xFF;         // Bit[7:0]
    buf[3] = (temp_x100 >> 8) & 0xFF;  // Bit[15:8]
    buf[4] = (temp_x100 >> 16) & 0xFF; // Bit[23:16]
    buf[5] = (temp_x100 >> 24) & 0xFF; // Bit[31:24]
    // 帧尾 (在下一次发送时拼接, 或单独发送)
    for (int i = 0; i < 6; i++) USART_SendData(USART1, buf[i]);
    USART_SendData(USART1, 0xBB);  // 帧尾
}""")

    add_heading_styled(doc, '接收状态机（处理 onenet 下发的 LED 指令）', 3)
    add_code_block(doc, """// USART1 中断接收状态机 (3 状态)
void USART1_IRQHandler(void) {
    static uint8_t rx_state = 0;
    static uint8_t rx_index = 0;
    uint8_t data = USART_ReceiveData(USART1);

    switch (rx_state) {
        case 0:  // 等待帧头 0xAA
            if (data == 0xAA) { rx_state = 1; rx_index = 0; }
            break;
        case 1:  // 接收数据
            Uart_RxPacket[rx_index++] = data;
            if (rx_index >= expected_len)  // 根据指令码确定期望长度
                rx_state = 2;
            break;
        case 2:  // 等待帧尾 0xBB
            if (data == 0xBB) {
                Uart_Flag = 1;  // 接收完成标志
                // 解析指令: CMD=0x01 → LED_ON, 其他 → LED_OFF
                if (Uart_RxPacket[0] == 0x01) LED1_ON();
                else LED1_OFF();
            }
            rx_state = 0;
            break;
    }
}""")

    # 3.9 烟雾报警
    add_heading_styled(doc, '3.9 烟雾超标报警联动逻辑', 2)
    add_paragraph_with_font(doc, '系统实现了完整的烟雾报警自动联动控制，在主循环中每秒检测一次 CO 浓度并触发相应动作：')
    add_code_block(doc, """// 主循环中的烟雾报警逻辑 (main.c, 每 1s 执行一次)
if (CO_PPM > 5.0f) {
    // 烟雾超标 → 报警动作
    Beep_On();              // 蜂鸣器长鸣
    PWM_SetFan(500);        // 风扇 50% 转速排风 (500/999 ≈ 50%)
} else {
    // 恢复正常 → 解除报警
    Beep_Off();             // 关闭蜂鸣器
    PWM_SetFan(0);          // 风扇停转
}""")
    add_paragraph_with_font(doc, '阈值设计依据：MQ-7 传感器在洁净空气中输出接近于 0 PPM，'
                             '阈值 5 PPM 是经过实测确定的灵敏阈值，能够有效避免误触发同时保证对轻微 CO 泄漏的及时响应。')

    # 3.10 自适应调光
    add_heading_styled(doc, '3.10 光照自适应调光', 2)
    add_paragraph_with_font(doc, '根据光敏电阻 ADC 值自动调节照明灯亮度，实现三级自适应调光：')
    add_code_block(doc, """// 三级自适应调光 (main.c, 每 1s 执行一次)
uint16_t light_adc = Get_ADC_Light();  // 读取光照 ADC (0~4095)

if (light_adc < 500) {
    PWM_SetLamp(0);        // 环境暗 → 关闭照明灯 (省电)
} else if (light_adc < 1500) {
    PWM_SetLamp(150);      // 环境中等 → 15% 亮度 (150/999 ≈ 15%)
} else {
    PWM_SetLamp(900);      // 环境亮 → 90% 亮度 (强光下补光)
}""")
    add_paragraph_with_font(doc, '阈值 500 和 1500 基于实际室内环境测试确定，对应暗室、室内正常照明和强光直射三种典型场景。'
                             '当切换到 15% 挡位时，人眼感知的亮度变化较为平滑，不会产生突兀的闪烁感。')

    # 3.11 主循环
    add_heading_styled(doc, '3.11 主循环调度逻辑', 2)
    add_paragraph_with_font(doc, 'light 模块的主循环以约 1 秒为周期执行，采用轮询 + 中断混合架构。所有定时任务由主循环的软件计数器驱动，'
                             '事件驱动的任务（UART 接收、按键中断）在 ISR 中设置标志位，主循环轮询处理。')
    add_code_block(doc, """int main(void) {
    SystemClock_Config_72MHz();   // 时钟配置: HSE 8MHz → PLL×9 → 72MHz
    Delay_Init();                 // SysTick 初始化
    OLED_Init();                  // OLED 初始化
    OLED_ShowBootScreen();        // 启动画面: "智能家居" + 房屋图标
    AHT20_Init();                 // AHT20 初始化 + 校准检查
    ADC_Configuration();          // ADC1 初始化 (MQ-7 + 光敏)
    PWM_Init();                   // TIM3 双路 PWM (风扇 + 照明灯)
    RGB_Init();                   // TIM1 RGB PWM
    Uart_Init();                  // USART1 初始化 (与 onenet 通信)
    Voice_Init();                 // USART3 初始化 (语音模块)
    Beep_Init();                  // 蜂鸣器初始化
    Key_Init();                   // 按键 + EXTI 中断初始化
    LED_Init();                   // LED GPIO 初始化

    while (1) {
        // ===== 1. 传感器数据采集 =====
        AHT20_StartMeasure();
        Delay_ms(100);
        AHT20_ReadData();          // 温湿度
        float co_ppm = MQ7_ReadPPM();  // CO 浓度 (PPM)
        uint16_t light = Get_ADC_Light(); // 光照强度 (0~4095)

        // ===== 2. OLED 显示刷新 =====
        OLED_ShowSensorData(AHT20_Data.temperature, AHT20_Data.humidity,
                           co_ppm, light);

        // ===== 3. 数据发送 (语音模块) =====
        Voice_SendCO((int32_t)co_ppm);
        Voice_SendTemp((int32_t)(AHT20_Data.temperature * 100));
        Voice_SendHumi((int32_t)(AHT20_Data.humidity * 100));

        // ===== 4. 数据发送 (onenet 模块) =====
        Uart_Send_Temp((int32_t)(AHT20_Data.temperature * 100));
        Uart_Send_Humidity((int32_t)(AHT20_Data.humidity * 100));
        Uart_Send_LED(led_state);

        // ===== 5. 烟雾报警联动 =====
        if (co_ppm > 5.0f) { Beep_On();  PWM_SetFan(500); }
        else               { Beep_Off(); PWM_SetFan(0); }

        // ===== 6. 光照自适应调光 =====
        if (light < 500)       PWM_SetLamp(0);
        else if (light < 1500) PWM_SetLamp(150);
        else                   PWM_SetLamp(900);

        // ===== 7. 指令处理 =====
        if (Voice_Flag) {        // 语音指令
            if (voice_cmd == 0x01) LED_ON();
            else LED_OFF();
            Voice_Flag = 0;
        }
        if (Uart_Flag) {         // onenet 远程指令
            if (Uart_RxPacket[0] == 0x01) LED_ON();
            else LED_OFF();
            Uart_Flag = 0;
        }

        Delay_ms(1000);  // 1s 循环周期
    }
}""")

    # ================================================================
    # 四、onenet 模块 — 详细设计
    # ================================================================
    add_heading_styled(doc, '四、onenet 模块 — 详细设计', 1)

    add_paragraph_with_font(doc, 'onenet 模块是整个系统的物联网网关，负责将本地采集的传感器数据通过 WiFi 上报至'
                             '中国移动 OneNet 云平台，并接收云端下发的远程控制指令。模块通过 USART3 接收来自 light '
                             '模块的传感器数据，通过 USART2 驱动 ESP8266 WiFi 模块联网，内部集成完整 MQTT v3.1.1 '
                             '协议栈和 OneNet 鉴权体系。')

    # 4.1 DHT11
    add_heading_styled(doc, '4.1 DHT11 温湿度传感器采集', 2)

    add_heading_styled(doc, '硬件接口', 3)
    add_paragraph_with_font(doc, 'DHT11 采用单总线（One-Wire）协议，仅需一根数据线即可完成双向通信。'
                             'STM32 通过 GPIO PA1 与 DHT11 连接，通过切换 GPIO 的输入/输出模式来模拟单总线时序。')
    add_table_with_style(doc,
        ['参数', '值'],
        [
            ['通信协议', '单总线 (One-Wire)'],
            ['GPIO 引脚', 'PA1 (开漏输出 / 上拉输入)'],
            ['供电电压', '3.3V ~ 5.5V'],
            ['温度精度', '±2°C'],
            ['湿度精度', '±5% RH'],
            ['测量范围', '温度: 0 ~ 50°C, 湿度: 20 ~ 90% RH'],
            ['数据格式', '40 bit = 5 字节 (湿度整数+小数+温度整数+小数+校验和)'],
        ],
        col_widths=[4, 11]
    )

    add_heading_styled(doc, '单总线时序详解', 3)
    add_paragraph_with_font(doc, 'DHT11 的完整通信过程分为四个阶段：主机发起信号 → 从机响应 → 数据传输 → 校验。'
                             '以下详细描述各阶段的精确时序要求。')

    add_paragraph_with_font(doc, '阶段一：主机发起起始信号', bold=True)
    add_code_block(doc, """void DHT11_Start(void) {
    // 1. 主机拉低总线 ≥ 18ms (DHT11 检测到起始信号)
    DHT11_OUT();          // PA1 设为推挽输出
    DHT11_LOW();
    Delay_ms(20);         // 20ms > 18ms 最小要求

    // 2. 主机拉高总线 20~40μs (准备读取从机响应)
    DHT11_HIGH();
    Delay_us(30);

    // 3. 主机切换为输入模式，释放总线
    DHT11_IN();           // PA1 设为上拉输入
}""")

    add_paragraph_with_font(doc, '阶段二：从机响应', bold=True)
    add_code_block(doc, """// DHT11 检测到起始信号后:
//   - 拉低 80μs (响应信号)
//   - 拉高 80μs (准备发送数据)
// 主机等待低电平结束，再等待高电平结束，即进入数据接收阶段

uint8_t DHT11_CheckResponse(void) {
    uint8_t timeout = 0;

    // 等待 DHT11 拉低 (响应, 80μs)
    DHT11_IN();
    while (DHT11_READ() && timeout < 100) {
        Delay_us(1); timeout++;
    }
    if (timeout >= 100) return 0;  // 超时, 无响应

    // 等待 DHT11 拉高 (准备, 80μs)
    timeout = 0;
    while (!DHT11_READ() && timeout < 100) {
        Delay_us(1); timeout++;
    }
    if (timeout >= 100) return 0;

    return 1;  // 响应正常
}""")

    add_paragraph_with_font(doc, '阶段三：读取 40 位数据', bold=True)
    add_code_block(doc, """// 每 bit 的时序:
//   起始: 50μs 低电平
//   bit 0: 26~28μs 高电平
//   bit 1: 70μs 高电平
//
// 读取策略: 等待 50μs 低电平结束 → 延时 40μs (此时若为 bit 0 则已变低电平,
//          若为 bit 1 则仍为高电平) → 读取引脚状态

uint8_t DHT11_ReadByte(void) {
    uint8_t byte = 0;
    for (int i = 0; i < 8; i++) {
        // 等待低电平结束 (50μs)
        while (!DHT11_READ());
        // 延时 40μs 后采样 (在 bit 0 和 bit 1 的窗口之间)
        Delay_us(40);
        // 采样: 0 = 低电平, 1 = 高电平
        if (DHT11_READ()) {
            byte |= (1 << (7 - i));  // MSB 先出
            // 等待当前 bit 的高电平结束
            while (DHT11_READ());
        }
    }
    return byte;
}""")

    add_paragraph_with_font(doc, '阶段四：校验与数据还原', bold=True)
    add_code_block(doc, """uint8_t DHT11_ReadData(DHT11_Data_TypeDef *data) {
    uint8_t buf[5];

    DHT11_Start();
    if (!DHT11_CheckResponse()) return 0;  // 无响应

    for (int i = 0; i < 5; i++)
        buf[i] = DHT11_ReadByte();

    // 校验: 前 4 字节之和 = 第 5 字节
    if (buf[4] != (buf[0] + buf[1] + buf[2] + buf[3]))
        return 0;  // 校验失败

    // 数据还原 (DHT11 小数部分通常为 0)
    data->humidity    = (float)(buf[0] * 100 + buf[1]) / 100.0f;
    data->temperature = (float)(buf[2] * 100 + buf[3]) / 100.0f;
    return 1;
}""")

    # 4.2 ESP8266
    add_heading_styled(doc, '4.2 ESP8266 WiFi 模块驱动', 2)

    add_heading_styled(doc, '硬件接口', 3)
    add_table_with_style(doc,
        ['参数', '值'],
        [
            ['通信接口', 'USART2 (TX / RX)'],
            ['GPIO 引脚', 'PA2 (USART2_TX), PA3 (USART2_RX)'],
            ['波特率', '115200 bps'],
            ['工作模式', 'STA (Station, 客户端)'],
            ['IP 获取', 'DHCP 自动获取'],
            ['目标服务器', 'mqtts.heclouds.com (OneNet MQTT 服务器)'],
            ['目标端口', '1883 (TCP)'],
            ['WiFi SSID', 'www (可在 esp8266.h 中修改)'],
            ['WiFi 密码', 'www123456'],
        ],
        col_widths=[4, 11]
    )

    add_heading_styled(doc, 'AT 指令初始化 7 步流程', 3)
    add_paragraph_with_font(doc, 'ESP8266 通过 AT 指令集进行配置，初始化是一个严格的 7 步顺序流程，每步都需要等待模块返回确认响应后'
                             '才能进入下一步。若任一步超时或返回错误，初始化将失败。')
    add_table_with_style(doc,
        ['步骤', 'AT 指令', '功能', '期望响应', '超时时间'],
        [
            ['1', 'AT\\r\\n', '通信测试：确认模块正常响应', 'OK', '2s'],
            ['2', 'AT+RST\\r\\n', '软复位：恢复出厂默认配置', 'OK', '3s'],
            ['3', 'AT+CWMODE=1\\r\\n', '设置 WiFi 模式为 Station (客户端)', 'OK', '2s'],
            ['4', 'AT+CWDHCP=1,1\\r\\n', '开启 STA 模式 DHCP 自动获取 IP', 'OK', '2s'],
            ['5', 'AT+CWJAP="SSID","PWD"\\r\\n', '连接指定 WiFi 路由器', 'WIFI GOT IP', '15s'],
            ['6', 'AT+CIPSTART="TCP","mqtts.heclouds.com",1883\\r\\n', '建立 TCP 连接到 OneNet MQTT 服务器', 'CONNECT', '10s'],
            ['7', '（初始化完成）', '后续通过 AT+CIPSEND 发送 MQTT 报文', '—', '—'],
        ],
        col_widths=[1, 5.5, 5, 3.5, 1.5]
    )

    add_heading_styled(doc, '数据收发机制', 3)
    add_paragraph_with_font(doc, 'ESP8266 的数据收发采用 AT 指令封装模式，发送数据前需先发送 AT+CIPSEND 命令声明数据长度，'
                             '接收数据通过 USART2 中断存入环形缓冲区，上层轮询提取 +IPD 格式的响应。')
    add_code_block(doc, """// ===== 数据发送 =====
void ESP8266_SendData(uint8_t *data, uint16_t len) {
    char cmd[32];

    ESP8266_Clear();  // 清空接收缓冲区

    // 发送 AT+CIPSEND=<len>
    sprintf(cmd, "AT+CIPSEND=%d\\r\\n", len);
    USART2_SendString(cmd);

    // 等待 ">" 提示符 (超时 5s)
    if (!ESP8266_WaitResponse(">", 5000)) return;

    // 发送实际数据 (MQTT 报文)
    for (uint16_t i = 0; i < len; i++)
        USART2_SendByte(data[i]);

    // 等待 "SEND OK" 确认
    ESP8266_WaitResponse("SEND OK", 5000);
}

// ===== 数据接收 =====
// USART2 中断：逐字节存入 128 字节环形缓冲区 esp8266_buf[]
void USART2_IRQHandler(void) {
    if (USART_GetITStatus(USART2, USART_IT_RXNE)) {
        uint8_t ch = USART_ReceiveData(USART2);
        esp8266_buf[rx_write_idx] = ch;
        rx_write_idx = (rx_write_idx + 1) % 128;
        rx_count++;
    }
}

// 上层轮询提取 +IPD 格式数据
// ESP8266 响应格式: "+IPD,<len>:<data>"
uint16_t ESP8266_GetIPD(uint8_t *out_buf) {
    // 在 esp8266_buf 中搜索 "+IPD," 字符串
    char *ipd_ptr = strstr((char*)esp8266_buf, "+IPD,");
    if (!ipd_ptr) return 0;

    // 提取数据长度
    uint16_t data_len = atoi(ipd_ptr + 5);

    // 找到 ':' 分隔符，提取后续数据
    char *data_ptr = strchr(ipd_ptr, ':') + 1;
    memcpy(out_buf, data_ptr, data_len);

    return data_len;
}

// 接收完成检测：比较两次读取计数，相等说明本轮接收完毕
uint8_t ESP8266_ReceiveComplete(void) {
    static uint16_t last_count = 0;
    if (rx_count == last_count && rx_count > 0) {
        last_count = 0;
        return 1;  // 接收完成
    }
    last_count = rx_count;
    return 0;
}""")

    # 4.3 MQTT
    add_heading_styled(doc, '4.3 MQTT v3.1.1 协议栈（MqttKit）', 2)

    add_paragraph_with_font(doc, 'MqttKit 是一套纯 C 语言实现的完整 MQTT v3.1.1 协议栈，支持 CONNECT、PUBLISH、SUBSCRIBE、'
                             'PINGREQ 等核心消息类型。实现位于 onenet/NET/MQTT/ 目录下，总代码量约 1400 行。')

    add_heading_styled(doc, 'MQTT 报文结构', 3)
    add_paragraph_with_font(doc, '每个 MQTT 控制报文由三部分组成：固定报头 (Fixed Header)、可变报头 (Variable Header) 和有效载荷 (Payload)。')
    add_code_block(doc, """MQTT 报文结构:
┌───────────────────────────────────────────────────┐
│                   固定报头 (2~5 字节)               │
│  Byte1:  消息类型(4bit) + 标志位(4bit)              │
│  Byte2+: 剩余长度 (Remaining Length, 变长编码)      │
├───────────────────────────────────────────────────┤
│               可变报头 (取决于消息类型)              │
│  包含: PacketID, Topic Name 等                      │
├───────────────────────────────────────────────────┤
│                   有效载荷 (Payload)                │
│  包含: 实际消息内容 (JSON 数据等)                    │
└───────────────────────────────────────────────────┘

固定报头首字节编码:
  Bit[7:4] = MQTT 控制报文类型 (0~15)
  Bit[3:0] = 各消息类型的特定标志位

  类型码:
    1  = CONNECT      2  = CONNACK
    3  = PUBLISH      4  = PUBACK
    8  = SUBSCRIBE    9  = SUBACK
    12 = PINGREQ      13 = PINGRESP
    14 = DISCONNECT

剩余长度 (Remaining Length) 变长编码:
  每个字节的 Bit7 = 1 表示后续还有字节
  每个字节的 Bit[6:0] = 7 位数据
  最大 4 字节, 可表示 0 ~ 268,435,455""")

    add_heading_styled(doc, '核心数据结构', 3)
    add_code_block(doc, """// MQTT 报文缓冲区结构体
typedef struct Buffer {
    uint8  *_data;    // 指向报文数据缓冲区的指针
    uint32  _len;     // 当前已写入的数据长度
    uint32  _size;    // 缓冲区总容量
    uint8  _memFlag;  // 内存分配标志 (MEM_FLAG_ALLOC=动态, MEM_FLAG_STATIC=静态)
} MQTT_PACKET_STRUCTURE;

// 消息类型枚举
typedef enum {
    PKT_RESERVED    = 0,
    PKT_CONNECT     = 1,
    PKT_CONNACK     = 2,
    PKT_PUBLISH     = 3,
    PKT_PUBACK      = 4,
    PKT_PUBREC      = 5,
    PKT_PUBREL      = 6,
    PKT_PUBCOMP     = 7,
    PKT_SUBSCRIBE   = 8,
    PKT_SUBACK      = 9,
    PKT_UNSUBSCRIBE = 10,
    PKT_UNSUBACK    = 11,
    PKT_PINGREQ     = 12,
    PKT_PINGRESP    = 13,
    PKT_DISCONNECT  = 14,
} MqttPacketType;""")

    add_heading_styled(doc, '核心 API 函数', 3)
    add_table_with_style(doc,
        ['函数', '功能', '关键参数'],
        [
            ['MQTT_PacketConnect()', '组装 CONNECT 报文', 'ClientID, UserName, Password,\n'
             'KeepAlive(256s), CleanSession(1),\nWillFlag, WillQoS, WillTopic'],
            ['MQTT_PacketPublish()', '组装 PUBLISH 报文', 'PacketID, Topic, Payload,\nQoS(0), Retain, Dup'],
            ['MQTT_PacketSaveData()', '组装数据上报 PUBLISH 的\n固定头+可变头 (不含 Payload)', '设备ID, PayloadLen, 数据类型(JSON)'],
            ['MQTT_PacketSubscribe()', '组装 SUBSCRIBE 报文', 'PacketID, QoS 数组, Topic 数组,\nTopic 数量'],
            ['MQTT_UnPacketRecv()', '解析接收报文类型\n(读取固定头首字节高 4 位)', '原始数据指针 → 返回 MqttPacketType'],
            ['MQTT_UnPacketConnectAck()', '解析 CONNACK 报文\n提取返回码', '原始数据指针 → 返回码\n(0=成功, 1~5=错误类型)'],
            ['MQTT_UnPacketPublish()', '解析 PUBLISH 报文\n提取 Topic 和 Payload', '原始数据指针 → Topic + Payload'],
            ['MQTT_DeleteBuffer()', '释放报文缓冲区', '报文结构体指针'],
        ],
        col_widths=[4.5, 4.5, 6]
    )

    add_heading_styled(doc, 'MQTT 状态与连接参数', 3)
    add_code_block(doc, """// 本项目中 MQTT CONNECT 的配置参数:
MQTT_PacketConnect(
    PROID,           // Client ID = 产品ID "0a21k06NL6"
    auth_token,      // Username = HMAC-SHA1 鉴权 Token
    DEVICE_NAME,     // Password = 设备名 "d1"
    256,             // Keep Alive = 256 秒 (MQTT 心跳周期)
    1,               // Clean Session = 1 (不保留会话状态)
    0,               // Will Flag = 0 (无遗嘱消息)
    0,               // Will QoS = 0
    NULL, NULL,      // Will Topic, Will Message = NULL
    0,               // QoS = 0 (至多一次传递, 无确认)
    NULL, NULL       // IP, Port = NULL (由 ESP8266 TCP 连接处理)
);""")

    # 4.4 OneNet 鉴权
    add_heading_styled(doc, '4.4 OneNet 平台设备鉴权（HMAC-SHA1 Token）', 2)

    add_paragraph_with_font(doc, 'OneNet 物联网平台采用 HMAC-SHA1 签名算法进行设备身份认证。'
                             '设备在建立 MQTT 连接时，需要携带一个基于时间和设备信息生成的 Authorization Token，'
                             '平台验证通过后才允许设备接入。Token 生成是一个 6 步流水线过程。')

    add_heading_styled(doc, '鉴权配置参数', 3)
    add_code_block(doc, """// OneNet 平台设备凭证 (onenet.h)
#define PROID       "0a21k06NL6"                                     // 产品 ID
#define ACCESS_KEY  "bnF0UzhXYmZ5UDRwalVVVkh0RFhaQk8wNDlNNG1vNko="  // Base64 编码的 Access Key
#define DEVICE_NAME "d1"                                             // 设备名称
#define VERSION     "2018-10-31"                                     // API 版本
#define ET          1956499200                                        // Token 过期时间戳 (2032-01-01)""")

    add_heading_styled(doc, 'Step 1: Base64 解码 Access Key', 3)
    add_code_block(doc, """// Access Key 是 Base64 编码的 32 字节密钥，解码后得到原始二进制密钥
// "bnF0UzhXYmZ5UDRwalVVVkh0RFhaQk8wNDlNNG1vNko=" → 20 字节二进制数据
uint8_t decoded_key[32];
uint32_t key_len = base64_decode((uint8_t*)ACCESS_KEY, strlen(ACCESS_KEY),
                                  decoded_key);""")

    add_heading_styled(doc, 'Step 2: 组装待签名字符串', 3)
    add_code_block(doc, """// 待签名字符串格式 (换行符分隔):
// {et}\\n{METHOD}\\n{RESOURCE}\\n{VERSION}
//
// et       = "1956499200"           (过期 UTC 时间戳)
// METHOD   = "sha1"                 (签名算法)
// RESOURCE = "products/0a21k06NL6/devices/d1"  (资源路径)
// VERSION  = "2018-10-31"           (API 版本)
//
// 完整待签名字符串:
// "1956499200\\nsha1\\nproducts/0a21k06NL6/devices/d1\\n2018-10-31"

char sign_str[256];
snprintf(sign_str, sizeof(sign_str), "%ld\\n%s\\nproducts/%s/devices/%s\\n%s",
         ET, "sha1", PROID, DEVICE_NAME, VERSION);""")

    add_heading_styled(doc, 'Step 3: HMAC-SHA1 签名计算', 3)
    add_paragraph_with_font(doc, 'HMAC-SHA1 算法的核心是将密钥与消息通过两次哈希迭代产生 20 字节的消息认证码：')
    add_code_block(doc, """HMAC-SHA1 算法标准流程 (hmac_sha1.c 实现):

1. 密钥预处理:
   - 若 key_len > 64 字节 → key = SHA1(key), key_len = 20
   - 若 key_len < 64 字节 → 在 key 末尾填充 0x00 至 64 字节
   → 得到固定 64 字节的 k0[64]

2. 内层哈希:
   - 计算 k0_xor_ipad = k0[0..63] XOR 0x36 (逐字节)
   - 拼接: k0_xor_ipad[64] || message
   - 计算 SHA1 → 得到 20 字节内层摘要

3. 外层哈希:
   - 计算 k0_xor_opad = k0[0..63] XOR 0x5C (逐字节)
   - 拼接: k0_xor_opad[64] || 内层摘要[20]
   - 计算 SHA1 → 得到 20 字节最终 HMAC-SHA1 签名

// 调用接口:
uint8_t hmac_result[20];
hmac_sha1(decoded_key, key_len,
          (uint8_t*)sign_str, strlen(sign_str),
          hmac_result);""")

    add_heading_styled(doc, 'Step 4: Base64 编码', 3)
    add_code_block(doc, """// 将 20 字节 HMAC-SHA1 二进制结果编码为 Base64 字符串
// Base64 映射表: A-Z(0-25), a-z(26-51), 0-9(52-61), +(62), /(63)
// 每 3 字节 → 4 字符, 不足 3 字节用 '=' 补齐
//
// 20 字节 → 28 个 Base64 字符 (20÷3=6 组余 2 → 6×4 + 4 含1个=)
char b64_signature[32];
base64_encode(hmac_result, 20, (uint8_t*)b64_signature);""")

    add_heading_styled(doc, 'Step 5: URL 编码', 3)
    add_code_block(doc, """// 对 Base64 结果中的特殊字符进行 URL 编码转义
// Base64 字符集中可能出现在 URL 中有特殊含义的字符:
//   +  → %2B     空格 → %20     /  → %2F     ?  → %3F
//   %  → %25     #    → %23     &  → %26     =  → %3D

void url_encode(char *str) {
    // 扫描 str, 遇到特殊字符时替换为 %XX 形式
    for (int i = 0; str[i]; i++) {
        switch (str[i]) {
            case '+':  replace(str, i, "%2B"); break;
            case ' ':  replace(str, i, "%20"); break;
            case '/':  replace(str, i, "%2F"); break;
            case '?':  replace(str, i, "%3F"); break;
            case '%':  replace(str, i, "%25"); break;
            case '#':  replace(str, i, "%23"); break;
            case '&':  replace(str, i, "%26"); break;
            case '=':  replace(str, i, "%3D"); break;
        }
    }
}""")

    add_heading_styled(doc, 'Step 6: 组装最终 Token', 3)
    add_code_block(doc, """// 组装完整的 Authorization Token (作为 MQTT CONNECT 的 Password)
// 格式:
// version=2018-10-31&res=products%2F{PROID}%2Fdevices%2F{DEVNAME}&et={ET}&method=sha1&sign={URL_ENCODED_SIGN}

char auth_token[512];
char res_encoded[128];
snprintf(res_encoded, sizeof(res_encoded),
         "products%%2F%s%%2Fdevices%%2F%s", PROID, DEVICE_NAME);
snprintf(auth_token, sizeof(auth_token),
    "version=%s&res=%s&et=%ld&method=sha1&sign=%s",
    VERSION, res_encoded, ET, url_encoded_sign);""")

    # 4.5 OneNet 数据交互
    add_heading_styled(doc, '4.5 OneNet 平台数据上报与指令接收', 2)

    add_heading_styled(doc, 'MQTT 连接建立', 3)
    add_code_block(doc, """uint8_t OneNet_DevLink(void) {
    MQTT_PACKET_STRUCTURE mqtt_pkt = {NULL, 0, 0, 0};

    // 1. 生成 Authorization Token
    char token[512];
    OneNET_Authorization(token, sizeof(token));

    // 2. 组装 MQTT CONNECT 报文
    MQTT_PacketConnect(PROID, token, DEVICE_NAME,
                       256,    // Keep Alive = 256s
                       1,      // Clean Session
                       0,      // Will Flag = 0
                       0,      // Will QoS = 0
                       NULL, NULL,  // Will Topic, Will Message
                       0,      // QoS = 0
                       NULL, NULL); // IP, Port (由 ESP8266 TCP 处理)

    // 3. 通过 ESP8266 发送 CONNECT 报文
    ESP8266_SendData(mqtt_pkt._data, mqtt_pkt._len);
    MQTT_DeleteBuffer(&mqtt_pkt);

    // 4. 等待 CONNACK 响应
    ESP8266_WaitResponse("CONNACK", 5000);

    // 5. 解析返回码
    if (MQTT_UnPacketConnectAck(recv_buf) == 0)
        return 1;  // 连接成功
    else
        return 0;  // 连接失败 (1=协议错误,2=ID非法,3=服务不可用,4=用户名密码错,5=未授权)
}""")

    add_heading_styled(doc, '物模型数据上报（每 5 秒）', 3)
    add_code_block(doc, """// OneNet 物模型 JSON 数据格式:
// {
//   "id": "123",
//   "params": {
//     "temp": {"value": 25.6},
//     "humi": {"value": 62.5},
//     "led":  {"value": true}
//   }
// }

void OneNet_SendData(void) {
    MQTT_PACKET_STRUCTURE mqtt_pkt = {NULL, 0, 0, 0};

    // 1. 填充 JSON Payload
    char payload[256];
    OneNet_FillBuf(payload);  // 组装 JSON 格式数据

    // 2. 组装 PUBLISH 报文头 (Topic = $sys/{PROID}/{device}/thing/property/post)
    char topic[128];
    snprintf(topic, sizeof(topic),
             "$sys/%s/%s/thing/property/post", PROID, DEVICE_NAME);
    MQTT_PacketSaveData(DEVICE_NAME, strlen(payload), (uint8_t*)payload,
                        &mqtt_pkt);

    // 3. 拼接 Payload 到报文尾部
    memcpy(mqtt_pkt._data + mqtt_pkt._len, payload, strlen(payload));
    mqtt_pkt._len += strlen(payload);

    // 4. 发送
    ESP8266_SendData(mqtt_pkt._data, mqtt_pkt._len);
    MQTT_DeleteBuffer(&mqtt_pkt);
}""")

    add_heading_styled(doc, 'Topic 订阅', 3)
    add_code_block(doc, """void OneNET_Subscribe(void) {
    MQTT_PACKET_STRUCTURE mqtt_pkt = {NULL, 0, 0, 0};

    // 订阅主题: $sys/{PROID}/{DEVICE_NAME}/thing/property/set
    // 此为 OneNet 物模型属性设置下发通道
    char topic[128];
    snprintf(topic, sizeof(topic),
             "$sys/%s/%s/thing/property/set", PROID, DEVICE_NAME);

    MQTT_PacketSubscribe(1,           // PacketID
                         0,           // QoS = 0
                         topic,       // Topic Filter
                         1,           // Topic 数量
                         &mqtt_pkt);

    ESP8266_SendData(mqtt_pkt._data, mqtt_pkt._len);
    MQTT_DeleteBuffer(&mqtt_pkt);
}""")

    add_heading_styled(doc, '远程指令接收与解析', 3)
    add_code_block(doc, """void OneNet_RevPro(uint8_t *data) {
    MQTT_PACKET_STRUCTURE mqtt_pkt = {NULL, 0, 0, 0};

    // 1. 解析接收的 MQTT 报文类型
    uint8_t pkt_type = MQTT_UnPacketRecv(data);
    if (pkt_type != PKT_PUBLISH) return;  // 只处理 PUBLISH 消息

    // 2. 提取 Topic 和 Payload
    char topic[128];
    uint8_t *payload;
    uint32_t payload_len;
    if (!MQTT_UnPacketPublish(data, topic, &payload, &payload_len))
        return;

    // 3. 在 Payload 中搜索 "led": 字段
    char *led_ptr = strstr((char*)payload, "\\"led\\":");
    if (!led_ptr) return;  // 非 LED 控制指令, 忽略

    // 4. 解析 LED 目标状态
    //    UniApp 格式: "led":true 或 "led":false
    if (strstr(led_ptr, "true")) {
        led_status.Led4Sta = 1;  // 开灯
    } else if (strstr(led_ptr, "false")) {
        led_status.Led4Sta = 0;  // 关灯
    }

    // 5. 转发控制指令到 light 模块
    Serial_SendLEDControl(led_status.Led4Sta);
}""")

    # 4.6 USART3 模块间通信
    add_heading_styled(doc, '4.6 USART3 模块间通信（接收 light 数据）', 2)

    add_paragraph_with_font(doc, 'onenet 模块通过 USART3 接收来自 light 模块的传感器数据。'
                             '接收端采用 4 状态机解帧，相比 light 端的 3 状态机多了一个"指令码验证"状态，'
                             '用于过滤非法指令码，提高通信可靠性。')

    add_code_block(doc, """// 4 状态接收状态机 (Serial.c)
void USART3_IRQHandler(void) {
    static uint8_t rx_state = 0;
    static uint8_t rx_cmd = 0;
    static uint8_t rx_idx = 0;
    static uint8_t rx_data[4];
    uint8_t data = USART_ReceiveData(USART3);

    switch (rx_state) {
        case 0:  // 等待帧头 0xAA
            if (data == 0xAA) {
                rx_state = 1;
                rx_idx = 0;
            }
            break;

        case 1:  // 接收指令码 (仅允许 0x01/0x02/0x03)
            if (data == 0x01 || data == 0x02 || data == 0x03) {
                rx_cmd = data;
                rx_state = 2;
            } else {
                rx_state = 0;  // 非法指令码, 复位状态机
            }
            break;

        case 2:  // 接收数据体
            rx_data[rx_idx++] = data;
            // 0x01/0x02 = 4 字节, 0x03 = 1 字节
            if ((rx_cmd <= 0x02 && rx_idx >= 4) ||
                (rx_cmd == 0x03 && rx_idx >= 1)) {
                rx_state = 3;
            }
            break;

        case 3:  // 等待帧尾 0xBB
            if (data == 0xBB) {
                // 将小端序数据还原为 int32_t
                if (rx_cmd == 0x01) {
                    SER_Data.temperature = rx_data[0]
                        | (rx_data[1] << 8)
                        | (rx_data[2] << 16)
                        | (rx_data[3] << 24);
                } else if (rx_cmd == 0x02) {
                    SER_Data.humidity = rx_data[0]
                        | (rx_data[1] << 8)
                        | (rx_data[2] << 16)
                        | (rx_data[3] << 24);
                } else if (rx_cmd == 0x03) {
                    SER_Data.led = rx_data[0];
                }
            }
            rx_state = 0;  // 回到初始状态
            break;
    }
}""")

    # 4.7 其他外设
    add_heading_styled(doc, '4.7 OLED + LED + 按键 + 蜂鸣器', 2)

    add_paragraph_with_font(doc, 'onenet 模块同样配备了 OLED 显示屏、多路 LED、按键和蜂鸣器等外设，'
                             '用于本地状态显示和用户交互。这些外设的实现与 light 模块类似，以下仅描述关键差异。')

    add_table_with_style(doc,
        ['外设', '接口', '功能说明'],
        [
            ['OLED', 'I2C 模拟 (同 light)', '显示 WiFi 连接步骤提示、温湿度数值、LED 状态'],
            ['LED4', 'GPIO PC13 (低电平有效)', '云端远程可控 LED (通过 OneNet 指令下发控制)'],
            ['LED5', 'GPIO PC8', '本地状态指示'],
            ['LED6', 'GPIO PA12', '本地状态指示'],
            ['LED7', 'GPIO PC10', '本地状态指示'],
            ['按键', 'GPIO PC5 (上拉输入)', '本地手动切换 LED4 状态'],
            ['蜂鸣器', 'GPIO PC0 (低电平有效)', 'OneNet 连接成功时短鸣提示'],
        ],
        col_widths=[3, 5, 7]
    )

    # 4.8 主循环
    add_heading_styled(doc, '4.8 主循环调度逻辑', 2)
    add_code_block(doc, """int main(void) {
    Hardware_Init();     // USART1/2/3, DHT11, OLED, Key, LED, Beep, Delay
    OLED_ShowString(0, 0, "WiFi Init...");

    // ===== 初始化阶段 =====
    if (!ESP8266_Init()) {           // ESP8266 AT 初始化 7 步流程
        OLED_ShowString(0, 2, "WiFi FAIL!");
        while(1);
    }
    OLED_ShowString(0, 2, "WiFi OK!     ");
    Beep_Short();                     // 短鸣提示 WiFi 连接成功

    if (!OneNet_DevLink()) {         // MQTT CONNECT + Token 鉴权
        OLED_ShowString(0, 4, "OneNet FAIL!");
        while(1);
    }
    OLED_ShowString(0, 4, "OneNet OK!     ");
    Beep_Short();                     // 短鸣提示 OneNet 连接成功

    OneNET_Subscribe();              // 订阅 property/set 主题

    uint32_t report_tick = 0;

    while (1) {
        // ===== 1. 按键扫描 (每循环) =====
        if (Key_IsPressed()) {
            led_status.Led4Sta = !led_status.Led4Sta;
            Led4_Set(led_status.Led4Sta);
        }

        // ===== 2. LED 状态刷新 (每 50ms) =====
        Led4_Set(led_status.Led4Sta); // 应用云端下发的 LED 状态
        OLED_ShowLEDStatus(led_status.Led4Sta);

        // ===== 3. 数据上报 (每 5 秒 = 100 × 50ms) =====
        if (++report_tick >= 100) {
            report_tick = 0;

            // 从 SER_Data 结构体获取 light 模块传来的数据
            // 读取 DHT11 本地传感器
            DHT11_ReadData(&dht11_data);

            // 组装 JSON 并通过 MQTT PUBLISH 上报
            OneNet_SendData();
        }

        // ===== 4. 云端指令处理 =====
        uint8_t ipd_data[256];
        uint16_t ipd_len = ESP8266_GetIPD(ipd_data);
        if (ipd_len > 0) {
            OneNet_RevPro(ipd_data);  // 解析 MQTT 报文中的控制指令
        }

        Delay_ms(50);  // 50ms 调度周期
    }
}""")

    # ================================================================
    # 五、通信协议详解
    # ================================================================
    add_heading_styled(doc, '五、通信协议详解', 1)

    add_paragraph_with_font(doc, '本系统涉及多层通信协议，从物理层的 UART 串口到应用层的 JSON 物模型，形成完整的 OSI 简化协议栈。')

    add_heading_styled(doc, '5.1 协议栈分层模型', 2)
    add_table_with_style(doc,
        ['OSI 层', '对应实现', '协议/格式', '运行位置'],
        [
            ['应用层', 'JSON 物模型 / 自定义串口帧', 'OneNet 物模型规范 / AA-BB 帧协议', 'onenet.c / usart.c'],
            ['传输层', 'MQTT v3.1.1', 'CONNECT/PUBLISH/SUBSCRIBE/PING/DISCONNECT', 'MqttKit.c'],
            ['安全层', 'HMAC-SHA1 Token 鉴权', 'HMAC-SHA1 + Base64 + URL Encode', 'hmac_sha1.c / base64.c'],
            ['网络层', 'TCP/IP', 'TCP 流式传输', 'ESP8266 AT 固件 (内置 lwIP)'],
            ['链路层', 'IEEE 802.11 b/g/n', 'WiFi MAC/PHY', 'ESP8266 WiFi 基带'],
            ['物理层', 'UART (TTL 电平)', '115200/9600 bps, 8N1', 'STM32 USART 外设'],
        ],
        col_widths=[2.5, 4, 5.5, 3.5]
    )

    add_heading_styled(doc, '5.2 自定义串口帧协议', 2)
    add_paragraph_with_font(doc, 'light 与 onenet 之间、light 与语音模块之间使用自定义帧协议，'
                             '以特定的帧头/帧尾字节作为帧边界，通过状态机进行解帧。')
    add_table_with_style(doc,
        ['通信路径', 'USART', '波特率', '帧格式', '指令码', '数据长度'],
        [
            ['light → onenet', 'USART1↔USART3', '9600', 'AA+CMD+Data+BB', '0x01=温度, 0x02=湿度, 0x03=LED', '4B/4B/1B'],
            ['light ← onenet', 'USART1↔USART3', '9600', 'AA+CMD+Data+BB', '0x01=开灯, 其他=关灯', '1B'],
            ['light ← 语音', 'USART3', '9600', 'AA+CMD+AA', '0x01=开灯, 其他=关灯', '1B'],
            ['light → 语音', 'USART3', '9600', 'AA+55+CMD+Data+55+AA', '0x01=CO, 0x02=温度, 0x03=湿度', '4B int32 LE'],
        ],
        col_widths=[2.8, 2.5, 1.5, 4.2, 3, 2]
    )

    add_heading_styled(doc, '5.3 状态机解帧设计', 2)
    add_paragraph_with_font(doc, '所有 UART 接收端均采用有限状态机 (FSM) 解帧，不依赖帧间间隔（超时），提高了实时性和可靠性。'
                             '状态机分为 3 状态（简单帧）和 4 状态（带指令码验证）两种。')
    add_code_block(doc, """3 状态机 (用于 light USART1 接收 / 语音模块接收):
  ┌─────────┐    0xAA    ┌─────────┐   收到数据   ┌─────────┐
  │ State 0 │ ────────→ │ State 1 │ ──────────→ │ State 2 │
  │ 等帧头   │           │ 收数据   │             │ 等帧尾   │
  └─────────┘           └─────────┘             └────┬────┘
       ↑                                              │
       └──────────────── 收到 0xBB ────────────────────┘
                        (帧完成 → 置标志 → 回 State 0)

4 状态机 (用于 onenet USART3 接收):
  ┌─────────┐  0xAA  ┌─────────┐ 合法CMD ┌─────────┐ 收完N字节 ┌─────────┐
  │ State 0 │ ────→ │ State 1 │ ──────→ │ State 2 │ ────────→ │ State 3 │
  │ 等帧头   │       │ 收指令码 │         │ 收数据体 │           │ 等帧尾   │
  └─────────┘       └────┬────┘         └─────────┘           └────┬────┘
                         │ 非法CMD                                   │
                         └────→ State 0 (丢弃)          收到 0xBB ←──┘
                                                        (帧完成)""")

    add_heading_styled(doc, '5.4 MQTT Topic 设计', 2)
    add_table_with_style(doc,
        ['Topic', '方向', '用途'],
        [
            ['$sys/{PROID}/{device}/thing/property/post', '设备 → 云', '设备属性数据上报（温湿度、LED状态）'],
            ['$sys/{PROID}/{device}/thing/property/set', '云 → 设备', '云端属性设置下发（LED 控制指令）'],
            ['$sys/{PROID}/{device}/thing/property/set_reply', '设备 → 云', '属性设置响应（本系统未使用）'],
        ],
        col_widths=[7.5, 2.5, 5]
    )

    # ================================================================
    # 六、技术栈总览
    # ================================================================
    add_heading_styled(doc, '六、技术栈总览', 1)

    add_heading_styled(doc, '6.1 MCU 底层技术', 2)
    add_table_with_style(doc,
        ['技术', '说明', '应用位置'],
        [
            ['系统时钟树', 'HSE 8MHz → PLL×9 → SYSCLK 72MHz; AHB÷1=72MHz; APB1÷2=36MHz; APB2÷1=72MHz', 'main.c (两个模块)'],
            ['SysTick 定时器', 'Cortex-M3 24-bit 系统定时器，实现 μs/ms/s 延时', 'Delay.c'],
            ['NVIC 中断管理', '优先级分组 2 (2bit 抢占 + 2bit 响应)', '各 UART/EXTI 驱动'],
            ['GPIO 多模式', '推挽输出、开漏输出、复用推挽、上拉输入、浮空输入、模拟输入', '各硬件驱动'],
            ['TIM 定时器', 'TIM1 高级定时器 (3 路互补 PWM)、TIM3 通用定时器 (2 路 PWM)', 'PWM.c / rgb.c'],
            ['USART 串口', '3 路 (USART1/2/3), 9600/115200 bps, 中断接收 + 轮询发送', 'usart.c / VOICE.c / Serial.c'],
            ['ADC 模数转换', '12 位 SAR-ADC, 独立模式, 软件触发, 采样时间 55.5 周期', 'AD.c'],
            ['EXTI 外部中断', '下降沿触发, 按键检测, 软件去抖 50ms', 'Key.c'],
            ['AFIO 重映射', 'JTAG 禁用 (释放 PB3), EXTI 线路映射', 'beep.c / Key.c'],
            ['RCC 时钟控制', '精细管理各外设时钟开关, 按需使能', '各驱动初始化'],
        ],
        col_widths=[3.5, 7, 5]
    )

    add_heading_styled(doc, '6.2 传感器技术', 2)
    add_table_with_style(doc,
        ['传感器', '型号', '协议', '采集量', '精度', '所属模块'],
        [
            ['温湿度传感器', 'AHT20', 'I2C (模拟)', '温度、湿度', '±0.3°C, ±2%RH', 'light'],
            ['温湿度传感器', 'DHT11', '单总线', '温度、湿度', '±2°C, ±5%RH', 'onenet'],
            ['CO 传感器', 'MQ-7', 'ADC', '一氧化碳浓度 (PPM)', 'PPM 级', 'light'],
            ['光照传感器', '光敏电阻', 'ADC', '环境光照 (0~4095)', '相对值', 'light'],
        ],
        col_widths=[2.8, 2, 2.5, 3, 3, 2]
    )

    add_heading_styled(doc, '6.3 执行器技术', 2)
    add_table_with_style(doc,
        ['执行器', '驱动方式', '控制精度', '功能'],
        [
            ['RGB LED', 'TIM1 3 路互补 PWM (PB13/14/15)', '256 级 (0~255)', '全彩调色，7 色预设 + 自定义'],
            ['照明 LED', 'TIM3 CH2 PWM (PA7)', '1000 级 (0~999)', '三级自适应调光 (0/15%/90%)'],
            ['直流风扇', 'TIM3 CH1 PWM (PA6)', '1000 级 (0~999)', '烟雾超标时 50% 转速排风'],
            ['蜂鸣器', 'GPIO 推挽输出', '开关 (高低电平)', '烟雾报警长鸣 / 联网成功短鸣'],
        ],
        col_widths=[3, 5, 3.5, 4.5]
    )

    add_heading_styled(doc, '6.4 通信与网络技术', 2)
    add_table_with_style(doc,
        ['技术/组件', '说明'],
        [
            ['USART 串口通信', '3 路独立 UART，支持 9600/115200 bps，中断驱动接收，自定义帧协议 + 状态机解帧'],
            ['I2C 总线', 'GPIO 模拟 I2C 时序 (Bit-banging)，挂载 AHT20 (0x38) + OLED (0x78) 两个从机'],
            ['单总线 (One-Wire)', 'GPIO 模式动态切换 (推挽输出 ↔ 上拉输入)，实现 DHT11 单总线时序'],
            ['ESP8266 WiFi SoC', 'AT 指令固件, STA 模式, DHCP, TCP Client, 7 步初始化流程, 环形缓冲接收'],
            ['MQTT v3.1.1', 'MqttKit 纯 C 实现 (~1400 行), QoS 0, KeepAlive 256s, 支持 CONNECT/PUBLISH/SUBSCRIBE 等'],
            ['中国移动 OneNet', '物联网开放平台, 物模型设备管理, MQTT 接入 (mqtts.heclouds.com:1883)'],
            ['HMAC-SHA1', '消息认证码算法, 64 字节密钥块, ipad/opad 双重哈希, 20 字节签名输出'],
            ['Base64', 'RFC 4648 标准编解码, 64 字符映射表, 用于密钥和签名的文本传输'],
            ['UniApp', '跨平台前端框架, 一套代码编译为微信小程序 / Android APP / H5 网页 (源代码不在本仓库)'],
        ],
        col_widths=[4.5, 11]
    )

    # ================================================================
    # 七、完整功能清单
    # ================================================================
    add_heading_styled(doc, '七、完整功能清单', 1)

    add_table_with_style(doc,
        ['#', '功能', '模块', '触发方式', '技术实现'],
        [
            ['1', '温湿度采集 (AHT20)', 'light', '自动 (1s 循环)', 'I2C 模拟时序, 20bit 原始值换算'],
            ['2', '温湿度采集 (DHT11)', 'onenet', '自动 (按需)', '单总线时序, 40bit 数据 + 校验和'],
            ['3', 'CO 浓度检测', 'light', '自动 (1s 循环)', 'ADC1 CH1, 10 次平均滤波, 幂律公式拟合'],
            ['4', '光照强度检测', 'light', '自动 (1s 循环)', 'ADC1 CH0, 相对值 0~4095'],
            ['5', 'OLED 中文图形显示', 'light', '上电显示', 'SSD1306 I2C, 128×64, 中文 32×32 + ASCII 8×16 + BMP'],
            ['6', 'OLED 状态显示', 'onenet', '实时', 'WiFi 步骤 + 传感器数值 + LED 状态'],
            ['7', '烟雾超标报警联动', 'light', '自动 (阈值触发)', 'CO > 5PPM → Beep ON + Fan 50%'],
            ['8', '烟雾恢复正常', 'light', '自动 (阈值恢复)', 'CO ≤ 5PPM → Beep OFF + Fan 0%'],
            ['9', '光照自适应调光', 'light', '自动 (三级)', 'ADC <500→0%, 500~1500→15%, ≥1500→90%'],
            ['10', '语音开关灯', 'light', '语音指令', 'USART3 帧协议 (0x01=开, 其他=关)'],
            ['11', '按键控制', 'light/onenet', '物理按键', 'EXTI 下降沿中断 + 50ms 软件去抖'],
            ['12', 'WiFi 联网', 'onenet', '上电自动', 'ESP8266 AT 指令 7 步初始化'],
            ['13', 'OneNet 设备接入', 'onenet', '上电自动', 'MQTT CONNECT + HMAC-SHA1 Token 鉴权'],
            ['14', '数据上报云端', 'onenet', '定时 (5s)', 'JSON 物模型 PUBLISH'],
            ['15', '手机远程控制', 'onenet', '云端下发', '订阅 property/set, JSON 解析 LED 指令'],
            ['16', '双模块串口通信', 'both', '自动 (1s)', 'AA+CMD+Data+BB 自定义帧, 状态机解帧'],
            ['17', '蜂鸣器提示', 'onenet', '联网成功', 'GPIO 短脉冲'],
            ['18', 'RGB LED 调色', 'light', '程序调用', 'TIM1 3 路互补 PWM, 256 级, 7 色预设'],
        ],
        col_widths=[1, 3.5, 2, 2.5, 7]
    )

    # ================================================================
    # 八、文件结构
    # ================================================================
    add_heading_styled(doc, '八、文件结构', 1)

    add_heading_styled(doc, '8.1 light 模块', 2)
    add_code_block(doc, """light/
├── User/                           # 应用层
│   ├── main.c                      # 主程序：时钟初始化 + 主循环调度
│   ├── stm32f10x_it.c/h            # 中断服务函数入口
│   └── stm32f10x_conf.h            # 标准外设库裁剪配置
├── Hardware/                       # 硬件抽象层 (HAL)
│   ├── aht20.c/h                   # AHT20 温湿度传感器驱动 (I2C 模拟)
│   ├── AD.c/h                      # ADC 初始化 + MQ-7 PPM 计算 + 光照采集
│   ├── OLED.c/h                    # SSD1306 OLED 驱动 (含 I2C 模拟时序)
│   ├── OLED_Font.h                 # ASCII 8×16 + 中文 32×32 + BMP 位图
│   ├── VOICE.c/h                   # 语音模块 USART3 通信
│   ├── usart.c/h                   # USART1 模块间通信 (自定义帧协议)
│   ├── PWM.c/h                     # TIM3 双路 PWM (风扇 PA6 + 照明灯 PA7)
│   ├── rgb.c/h                     # TIM1 RGB LED PWM (PB13/14/15)
│   ├── LED.c/h                     # LED1 GPIO 控制 (PB1)
│   ├── beep.c/h                    # 蜂鸣器 GPIO 控制 (PB3, JTAG 禁用)
│   ├── Key.c/h                     # 按键 EXTI 中断 (PB12/PA8)
│   └── i2c.c/h                     # 硬件 I2C1 驱动 (未使用)
├── System/
│   └── Delay.c/h                   # SysTick 精确延时 (μs/ms/s)
├── Start/                          # CMSIS 启动
│   ├── startup_stm32f10x_md.s      # 中断向量表 (MD = 中等容量 64KB Flash)
│   ├── core_cm3.c/h                # Cortex-M3 内核访问
│   └── system_stm32f10x.c/h        # 系统时钟初始化
├── Library/                        # STM32F10x 标准外设库 V3.5
│   ├── stm32f10x_gpio.c/h          # GPIO 驱动
│   ├── stm32f10x_usart.c/h         # USART 驱动
│   ├── stm32f10x_tim.c/h           # 定时器驱动
│   ├── stm32f10x_adc.c/h           # ADC 驱动
│   ├── stm32f10x_rcc.c/h           # 时钟控制
│   ├── stm32f10x_exti.c/h          # 外部中断
│   ├── stm32f10x_dma.c/h           # DMA 驱动
│   ├── stm32f10x_flash.c/h         # Flash 操作
│   ├── misc.c/h                    # NVIC 配置
│   └── ...                         # 其他外设驱动
└── Project.*                       # Keil μVision5 工程文件""")

    add_heading_styled(doc, '8.2 onenet 模块', 2)
    add_code_block(doc, """onenet/
├── user/                           # 应用层
│   ├── main.c                      # 主程序：初始化 → ESP8266 → OneNet → 主循环
│   ├── stm32f10x_it.c/h            # 中断服务函数入口
│   └── stm32f10x_conf.h            # 标准外设库裁剪配置
├── NET/                            # 网络协议栈
│   ├── MQTT/
│   │   ├── MqttKit.c/h             # MQTT v3.1.1 协议栈 (~1400行)
│   │   ├── Common.h                # 通用类型定义 (uint8/uint16/uint32)
│   │   ├── sample.c                # SDK 使用示例
│   │   └── SDK使用说明.txt          # 使用说明
│   ├── onenet/
│   │   ├── src/
│   │   │   ├── onenet.c            # OneNet 平台接口 (~630行)
│   │   │   ├── hmac_sha1.c         # HMAC-SHA1 算法 (~200行)
│   │   │   └── base64.c            # Base64 编解码 (~150行)
│   │   └── inc/                    # 对应头文件
│   └── device/
│       ├── src/
│       │   └── esp8266.c           # ESP8266 AT 驱动 (~300行)
│       └── inc/
│           └── esp8266.h           # WiFi/OneNet 配置宏
├── hardware/                       # 硬件抽象层
│   ├── src/
│   │   ├── DHT11.c                 # DHT11 单总线驱动 (PA1)
│   │   ├── Serial.c                # USART3 接收驱动 (模块间通信)
│   │   ├── oled.c/h                # OLED 驱动 (I2C 模拟)
│   │   ├── oledfont.h              # OLED 字库
│   │   ├── led.c/h                 # 多路 LED 控制
│   │   ├── beep.c/h                # 蜂鸣器控制
│   │   ├── key.c/h                 # 按键检测
│   │   ├── delay.c/h               # SysTick 延时
│   │   └── usart.c/h               # USART1(调试) + USART2(ESP8266)
│   └── inc/
├── fwlib/                          # STM32F10x 标准外设库 V3.5
│   ├── src/                        # 外设驱动源文件
│   └── inc/                        # 外设驱动头文件
├── core/                           # CMSIS 核心文件
│   ├── core_cm3.c/h                # Cortex-M3 内核访问
│   ├── stm32f10x.h                 # 寄存器定义
│   ├── system_stm32f10x.c/h        # 系统时钟初始化
│   └── startup_stm32f10x_hd.s      # 中断向量表 (HD = 大容量)
└── output/                         # 编译产物
    ├── *.hex                        # 烧录文件
    ├── *.axf                        # 调试文件
    └── *.o / *.d                    # 目标文件 / 依赖文件""")

    # ================================================================
    # 九、总结
    # ================================================================
    add_heading_styled(doc, '九、总结', 1)

    add_paragraph_with_font(doc, '本项目实现了一套从感知层到应用层的完整智能家居物联网系统，技术栈涵盖嵌入式 MCU 底层驱动、'
                             '多种传感器采集（I2C/ADC/One-Wire）、显示与交互（OLED/语音/按键）、执行器控制（PWM/GPIO）、'
                             '通信协议（自定义 UART 帧/MQTT v3.1.1）、网络安全（HMAC-SHA1 Token 鉴权）以及云平台集成'
                             '（中国移动 OneNet）。以下按技术层次总结：')

    summary_items = [
        ('感知层', '涵盖 AHT20（I2C）、DHT11（One-Wire）、MQ-7（ADC）、光敏电阻（ADC）四种传感器，'
                  '覆盖嵌入式系统最主流的三种外设接口协议。传感器数据经平均滤波和物理量换算后供上层使用。'),
        ('控制层', '双路 PWM（TIM3）驱动风扇和照明灯，实现烟雾报警联动与光照自适应三级调光；'
                  '三路互补 PWM（TIM1）驱动 RGB LED 实现全彩调色。全部 PWM 输出均支持运行时动态调节。'),
        ('交互层', '0.96 英寸 OLED（128×64）支持中文 32×32 点阵、ASCII 8×16 字符和 BMP 位图图标显示；'
                  '语音模块通过自定义 UART 帧协议实现语音识别控制与传感器数据播报；物理按键支持本地手动控制。'),
        ('通信层', '自定义 USART 帧协议（AA+CMD+Data+BB/AA）配合状态机解帧，实现双模块间及语音模块间的可靠通信；'
                  'ESP8266 AT 指令集驱动实现 WiFi 联网和 TCP 数据传输。'),
        ('网络层', 'MqttKit 纯 C 实现 MQTT v3.1.1 协议栈（~1400 行），支持 CONNECT/PUBLISH/SUBSCRIBE/PING/DISCONNECT；'
                  'MQTT QoS 0 传输模式 + 256s KeepAlive 心跳保持。'),
        ('安全层', 'HMAC-SHA1 + Base64 + URL 编码的三级 Token 鉴权流水线，6 步标准流程生成 Authorization Token，'
                  '确保设备在 OneNet 平台的安全接入。'),
        ('平台层', '中国移动 OneNet 物联网开放平台，物模型设备管理，JSON 格式数据上报与指令下发，'
                  '双向 MQTT 通信（property/post + property/set）。'),
        ('应用层', 'UniApp 跨平台前端框架，一套代码编译为微信小程序、Android APP 和 H5 网页，'
                  '实现跨终端的智能家居远程监控。'),
    ]

    for title, desc in summary_items:
        add_paragraph_with_font(doc, f'【{title}】{desc}')

    doc.add_paragraph()
    add_paragraph_with_font(doc, '— 报告结束 —', alignment=WD_ALIGN_PARAGRAPH.CENTER,
                             font_cn='黑体', font_en='Arial', size=12, color=(150, 150, 150))

    # ================================================================
    # 保存文档
    # ================================================================
    output_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), '智能家居系统项目报告.docx')
    doc.save(output_path)
    print(f'报告已生成: {output_path}')


if __name__ == '__main__':
    generate_report()
