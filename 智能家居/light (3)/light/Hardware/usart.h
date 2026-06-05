#ifndef __UART_H
#define __UART_H

#include "stm32f10x.h"

// 外部变量声明（UART接收相关）
extern uint8_t Uart_RxPacket[2];	// 接收数据包缓冲区
extern uint8_t Uart_RxFlag;		// 接收数据包标志位

// UART初始化函数
void uart_Init(void);				// 初始化USART1（含GPIO、中断配置）

// 发送功能函数
void Uart_SendByte(uint8_t Byte);							// 发送单个字节
void Uart_SendArray(uint8_t *Array, uint16_t Length);		// 发送数组
void Uart_SendString(char *String);						// 发送字符串
void Uart_SendNumber(uint32_t Number, uint8_t Length);		// 发送数字（指定长度）
int fputc(int ch, FILE *f);									// 重定向printf到USART1
void Uart_Printf(char *format, ...);						// 格式化发送（类似printf）

// 数据帧发送函数（针对特定通信协议）
void Uart_Send_Temp(uint8_t *Uart_Temp);		// 发送温度数据帧（协议：AA 01 + 4字节数据 + AA）
void Uart_Send_hunidity(uint8_t *Uart_humi);	// 发送湿度数据帧（协议：AA 02 + 4字节数据 + BB）

// 接收功能函数
uint8_t Uart_GetRxFlag(void);		// 获取接收完成标志位（自动清零标志）

// 应用功能函数
void Uart_Contr_LED(void);			// 通过UART接收的数据控制LED

void Uart_Send_led(uint8_t Uart_led);

// 中断服务函数声明（供启动文件调用，用户无需直接调用）
void USART1_IRQHandler(void);

#endif
