#ifndef __VOICE_H
#define __VOICE_H

#include <stdio.h>

extern uint8_t Voice_RxPacket[2];				//定义接收数据包数组

void Voice_Init(void);                          //初始化，uart1，PA9-TXD,PA10-RXD波特率9600，
void Serial_SendByte(uint8_t Byte);             //发送1byte数据
void Serial_SendArray(uint8_t *Array, uint16_t Length);    //发送数组数据
void Serial_SendString(char *String);
void Serial_Printf(char *format, ...);         //串口输出printf函数

void Voice_Send_Temp(uint8_t *Serial_Temp);    //发送浓度数据
void Voice_Send_Smog(uint8_t *Serial_Smog);    //发送温度数据
void Voice_Send_hunidity(uint8_t *Serial_humi);//发送湿度数据
void Voice_Contr_LED(void);                    //根据接受的数据控制led
uint8_t Serial_GetRxFlag(void);                //获取串口接受标志位

#endif
