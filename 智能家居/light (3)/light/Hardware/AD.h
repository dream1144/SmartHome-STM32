#ifndef __AD_H
#define __AD_H

#include "stm32f10x.h"  // STM32核心库头文件

// 函数声明（仅保留模拟输入模式相关功能）
void AD_Init(void);                  // ADC初始化（适配MQ7 AO引脚）
uint16_t AD_GetValue(uint8_t ADC_Channel);  // 单个通道ADC单次采集
float MQ7_GetData_PPM(void);         // MQ7一氧化碳浓度（PPM）计算

#endif
