#ifndef __I2C_H
#define __I2C_H

#include "stm32f10x.h"

// 引脚定义
#define I2C_SCL_PIN  GPIO_Pin_6
#define I2C_SDA_PIN  GPIO_Pin_7
#define I2C_PORT     GPIOB

// 函数声明
void I2C1_Init(void);
void I2C1_Write(unsigned char addr, unsigned char *data, unsigned char len);
int I2C1_Read(unsigned char addr, unsigned char *data, unsigned char len);

#endif /* __I2C_H */
