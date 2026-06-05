#ifndef __SERIAL_H
#define __SERIAL_H

#include <stdbool.h>
#include "stm32f10x.h"

// 结构体声明（湿度/温度改为整数类型）
typedef struct
{
    int32_t  humidity;        // 实际湿度（整数）
    int32_t  temperature;     // 实际温度（整数）
    bool     led;             // LED状态
} Ser_Data_TypeDef;

// 外部变量声明（供其他文件调用）
extern Ser_Data_TypeDef SER_Data;

// 函数声明
void Serial_Init(void);
void Serial_SendByte(uint8_t Byte);
void Serial_SendLEDControl(uint8_t LedState);
uint8_t Serial_GetRxFlag(void);
void Serial_ClearRxFlag(void);
uint8_t Serial_GetCommand(void);

#endif
