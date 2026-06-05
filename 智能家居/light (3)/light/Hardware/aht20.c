#include "aht20.h"
#include "delay.h"  // 延时函数头文件

AHT20_Data_TypeDef AHT20_Data;

/**
 * @brief  模拟I2C读取1个字节（复用OLED的GPIO）
 * @retval 读取到的字节
 */
uint8_t AHT20_I2C_ReadByte(void)
{
    uint8_t i, Byte = 0x00;
    OLED_W_SDA(1); // 释放SDA总线（由从机控制）
    for (i = 0; i < 8; i++)
    {
        Byte <<= 1;
        OLED_W_SCL(1); // SCL拉高，从机输出数据
        if (OLED_R_SDA()) { Byte |= 0x01; } // 读取SDA电平
        OLED_W_SCL(0); // SCL拉低，准备下一位
    }
    // 发送非应答（NACK），表示读取完成
    OLED_W_SDA(1);
    OLED_W_SCL(1);
    OLED_W_SCL(0);
    return Byte;
}

/**
 * @brief  AHT20发送I2C数据
 * @param  pData 要发送的数据缓冲区
 * @param  len   数据长度
 */
void AHT20_I2C_SendData(uint8_t *pData, uint16_t len)
{
    OLED_I2C_Start();              // I2C起始
    OLED_I2C_SendByte(AHT20_I2C_ADDR);// 发送AHT20写地址
    for (uint16_t i = 0; i < len; i++)
    {
        OLED_I2C_SendByte(pData[i]); // 发送数据
    }
    OLED_I2C_Stop();                 // I2C停止
}

/**
 * @brief  AHT20读取I2C数据
 * @param  pData 接收数据缓冲区
 * @param  len   读取长度
 */
void AHT20_I2C_ReadData(uint8_t *pData, uint16_t len)
{
    OLED_I2C_Start();                // I2C起始
    OLED_I2C_SendByte(AHT20_I2C_ADDR_R); // 发送AHT20读地址
    for (uint16_t i = 0; i < len; i++)
    {
        pData[i] = AHT20_I2C_ReadByte(); // 读取字节
    }
    OLED_I2C_Stop();                 // I2C停止
}

/**
 * @brief  AHT20复位
 */
void AHT20_Reset(void)
{
    uint8_t resetCmd = 0xBA;
    AHT20_I2C_SendData(&resetCmd, 1);
    Delay_ms(20); // 复位后等待20ms稳定
}

/**
 * @brief  AHT20初始化
 */
void AHT20_Init(void)
{
    uint8_t readBuffer;
    uint8_t initCmd[3] = {0xBE, 0x08, 0x00}; // 初始化命令

    Delay_ms(40); // 上电后等待40ms稳定

    // 读取状态寄存器，判断是否需要初始化
    AHT20_I2C_ReadData(&readBuffer, 1);
    AHT20_Data.status_reg = readBuffer; // 存储状态寄存器值
    if ((readBuffer & 0x08) == 0x00) // 校准位(bit3)未置1，发送初始化指令
    {
        AHT20_I2C_SendData(initCmd, 3);
        Delay_ms(10); // 等待校准完成
    }
}

/**
 * @brief  读取AHT20温湿度数据（结果存入全局结构体AHT20_Data）
 * @retval 0-成功，1-超时/失败
 */
uint8_t AHT20_ReadData(void)
{
    uint8_t measureCmd[3] = {0xAC, 0x33, 0x00}; // 测量命令
    uint8_t data[6];
    uint8_t timeout = 100; // 超时计数（100ms）

    // 发送测量命令
    AHT20_I2C_SendData(measureCmd, 3);

    // 等待测量完成（状态寄存器bit7为0表示完成）
    do
    {
        Delay_ms(1);
        AHT20_I2C_ReadData(data, 1); // 读取状态位
        AHT20_Data.status_reg = data[0]; // 更新状态寄存器值
    } while (((data[0] & 0x80) != 0) && (--timeout > 0));

    if (timeout == 0) { return 1; } // 测量超时

    // 读取完整6字节数据（状态+湿度+温度+校验）
    AHT20_I2C_ReadData(data, 6);

    // 计算湿度：原始值为20位，结果存入结构体
    AHT20_Data.humiRaw = ((uint32_t)data[1] << 12) | ((uint32_t)data[2] << 4) | (data[3] >> 4);
    AHT20_Data.humidity = (AHT20_Data.humiRaw / 1048576.0f) * 100.0f ;

    // 计算温度：原始值为20位，结果存入结构体
    AHT20_Data.tempRaw = ((uint32_t)(data[3] & 0x0F) << 16) | ((uint32_t)data[4] << 8) | data[5];
    AHT20_Data.temperature = (AHT20_Data.tempRaw / 1048576.0f) * 200.0f - 60.0f;

    return 0;
}

