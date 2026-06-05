#ifndef __AHT20_H
#define __AHT20_H

#include "stm32f10x.h"
#include "oled.h"  // 包含OLED底层（复用I2C函数）

// AHT20 I2C地址（7位地址0x38 << 1 = 0x70，写操作）
#define AHT20_I2C_ADDR    0x70
#define AHT20_I2C_ADDR_R  0x71  // 读操作地址（0x38<<1 | 1）

typedef struct
{
    // 原始数据
    uint32_t humiRaw;       // AHT20湿度原始20位值（0~1048575）
    uint32_t tempRaw;       // AHT20温度原始20位值（0~1048575）
    uint8_t  status_reg;    // AHT20状态寄存器值
    // 最终结果
    float    humidity;      // 实际湿度（%RH，浮点型）
    float    temperature;   // 实际温度（℃，浮点型）
} AHT20_Data_TypeDef;

// 声明全局结构体变量（外部文件可通过该声明访问）
extern AHT20_Data_TypeDef AHT20_Data;

// 函数声明
void AHT20_Init(void);                // AHT20初始化
uint8_t AHT20_ReadData(void); // 读取温湿度
void AHT20_Reset(void);               // AHT20复位

#endif
