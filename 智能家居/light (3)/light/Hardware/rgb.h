#ifndef __RGB_LED_H
#define __RGB_LED_H

#include "stm32f10x.h"

// RGB颜色结构体（0~255亮度配置）
typedef struct
{
	uint8_t R; // 红色通道（PB13/TIM1_CH1N）
	uint8_t G; // 绿色通道（PB14/TIM1_CH2N）
	uint8_t B; // 蓝色通道（PB15/TIM1_CH3N）
} RGB_Color_Struct;

#define RGB_PRESET_NUM 8 // 7种预设颜色数量

// 外部调用函数声明
void RGB_LED_Init(void);                                          // RGB初始化（简化版，无卡死风险）
void RGB_LED_Set_Color(uint8_t r_val, uint8_t g_val, uint8_t b_val); // 精准配置颜色
void RGB_LED_Switch_Color(void);                                  // 循环切换预设颜色

#endif
