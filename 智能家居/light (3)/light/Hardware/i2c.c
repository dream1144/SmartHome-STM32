#include "i2c.h"
#include "Delay.h"

/**
  * @brief  I2C初始化
  */
void I2C1_Init(void)
{
    GPIO_InitTypeDef gpio;
    I2C_InitTypeDef i2c;
    
    // 使能时钟
    RCC_APB2PeriphClockCmd(RCC_APB2Periph_GPIOB, ENABLE);
    RCC_APB1PeriphClockCmd(RCC_APB1Periph_I2C1, ENABLE);
    
    // 配置GPIO
    gpio.GPIO_Pin = I2C_SCL_PIN | I2C_SDA_PIN;
    gpio.GPIO_Mode = GPIO_Mode_AF_OD;
    gpio.GPIO_Speed = GPIO_Speed_50MHz;
    GPIO_Init(I2C_PORT, &gpio);
    
    // 配置I2C
    i2c.I2C_Mode = I2C_Mode_I2C;
    i2c.I2C_DutyCycle = I2C_DutyCycle_2;
    i2c.I2C_OwnAddress1 = 0x00;
    i2c.I2C_Ack = I2C_Ack_Enable;
    i2c.I2C_AcknowledgedAddress = I2C_AcknowledgedAddress_7bit;
    i2c.I2C_ClockSpeed = 100000;  // 100KHz
    
    I2C_Init(I2C1, &i2c);
    I2C_Cmd(I2C1, ENABLE);
}

/**
  * @brief  I2C写数据
  */
void I2C1_Write(unsigned char addr, unsigned char *data, unsigned char len)
{
    unsigned int timeout = 1000;
    
    // 等待总线空闲
    while(I2C_GetFlagStatus(I2C1, I2C_FLAG_BUSY) && timeout--);
    
    // 发送起始信号
    I2C_GenerateSTART(I2C1, ENABLE);
    timeout = 1000;
    while(!I2C_CheckEvent(I2C1, I2C_EVENT_MASTER_MODE_SELECT) && timeout--);
    
    // 发送地址
    I2C_Send7bitAddress(I2C1, addr, I2C_Direction_Transmitter);
    timeout = 1000;
    while(!I2C_CheckEvent(I2C1, I2C_EVENT_MASTER_TRANSMITTER_MODE_SELECTED) && timeout--);
    
    // 发送数据
    for(int i = 0; i < len; i++)
    {
        I2C_SendData(I2C1, data[i]);
        timeout = 1000;
        while(!I2C_CheckEvent(I2C1, I2C_EVENT_MASTER_BYTE_TRANSMITTED) && timeout--);
    }
    
    // 发送停止信号
    I2C_GenerateSTOP(I2C1, ENABLE);
}

/**
  * @brief  I2C读数据
  * @return 0:成功 1:失败
  */
int I2C1_Read(unsigned char addr, unsigned char *data, unsigned char len)
{
    unsigned int timeout = 1000;
    
    // 等待总线空闲
    while(I2C_GetFlagStatus(I2C1, I2C_FLAG_BUSY) && timeout--);
    if(timeout == 0) return 1;
    
    // 起始信号
    I2C_GenerateSTART(I2C1, ENABLE);
    timeout = 1000;
    while(!I2C_CheckEvent(I2C1, I2C_EVENT_MASTER_MODE_SELECT) && timeout--);
    if(timeout == 0) return 1;
    
    // 发送地址
    I2C_Send7bitAddress(I2C1, addr, I2C_Direction_Receiver);
    timeout = 1000;
    while(!I2C_CheckEvent(I2C1, I2C_EVENT_MASTER_RECEIVER_MODE_SELECTED) && timeout--);
    if(timeout == 0) return 1;
    
    // 接收数据
    for(int i = 0; i < len; i++)
    {
        if(i == len - 1)
        {
            I2C_AcknowledgeConfig(I2C1, DISABLE);
        }
        
        timeout = 1000;
        while(!I2C_CheckEvent(I2C1, I2C_EVENT_MASTER_BYTE_RECEIVED) && timeout--);
        if(timeout == 0)
        {
            I2C_AcknowledgeConfig(I2C1, ENABLE);
            return 1;
        }
        
        data[i] = I2C_ReceiveData(I2C1);
    }
    
    // 停止信号
    I2C_GenerateSTOP(I2C1, ENABLE);
    I2C_AcknowledgeConfig(I2C1, ENABLE);
    
    return 0;
}
