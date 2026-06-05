#include "stm32f10x.h"
#include "serial.h"
#include "LED.h"
#include <stdbool.h>  // 引入bool类型支持

// 匹配发送端：波特率9600，USART3（Serial模块）
#define SERIAL_USART USART3
#define SERIAL_BAUDRATE 9600

// 定义全局结构体变量，供外部调用
Ser_Data_TypeDef SER_Data;


// 接收相关变量
uint8_t Uart_RxPacket[4];	// 仅存储4字节数据（低位到高位）
uint8_t Uart_RxFlag;		// 接收完成标志位（1=完成）
uint8_t Uart_RxCmd;         // 接收的指令码（01=温度，02=湿度，03=LED）

/**
  * 函    数：初始化Serial模块（USART3，9600波特率）
  */
void Serial_Init(void)
{
	  /* 1. GPIO初始化 */
    GPIO_InitTypeDef GPIO_InitStructure;
	  USART_InitTypeDef USART_InitStructure;
	  NVIC_InitTypeDef NVIC_InitStructure;
    /*  使能时钟 */
    RCC_APB1PeriphClockCmd(RCC_APB1Periph_USART3, ENABLE);	// USART3时钟
    RCC_APB2PeriphClockCmd(RCC_APB2Periph_GPIOB, ENABLE);	// PB10/PB11时钟
	
    // TX：PB10 复用推挽输出
    GPIO_InitStructure.GPIO_Mode = GPIO_Mode_AF_PP;
    GPIO_InitStructure.GPIO_Pin = GPIO_Pin_10;
    GPIO_InitStructure.GPIO_Speed = GPIO_Speed_50MHz;
    GPIO_Init(GPIOB, &GPIO_InitStructure);
    // RX：PB11 上拉输入
    GPIO_InitStructure.GPIO_Mode = GPIO_Mode_IPU;
    GPIO_InitStructure.GPIO_Pin = GPIO_Pin_11;
    GPIO_Init(GPIOB, &GPIO_InitStructure);
	
    /* 3. USART初始化 */

    USART_InitStructure.USART_BaudRate = SERIAL_BAUDRATE;
    USART_InitStructure.USART_HardwareFlowControl = USART_HardwareFlowControl_None;
    USART_InitStructure.USART_Mode = USART_Mode_Tx | USART_Mode_Rx;
    USART_InitStructure.USART_Parity = USART_Parity_No;
    USART_InitStructure.USART_StopBits = USART_StopBits_1;
    USART_InitStructure.USART_WordLength = USART_WordLength_8b;
    USART_Init(SERIAL_USART, &USART_InitStructure);
	
    /* 4. 中断配置（仅开启接收中断） */
    USART_ITConfig(SERIAL_USART, USART_IT_RXNE, ENABLE);
	
    /* 5. NVIC配置 */
    NVIC_PriorityGroupConfig(NVIC_PriorityGroup_2);
    NVIC_InitStructure.NVIC_IRQChannel = USART3_IRQn;
    NVIC_InitStructure.NVIC_IRQChannelCmd = ENABLE;
    NVIC_InitStructure.NVIC_IRQChannelPreemptionPriority = 1;
    NVIC_InitStructure.NVIC_IRQChannelSubPriority = 2;
    NVIC_Init(&NVIC_InitStructure);
	
    /* 6. 使能USART3 */
    USART_Cmd(SERIAL_USART, ENABLE);
    
    /* 7. 初始化全局结构体 */
    SER_Data.humidity = 0;
    SER_Data.temperature = 0;
    SER_Data.led = false;
    Uart_RxFlag = 0;
    Uart_RxCmd = 0;
}

/**
  * 函    数：Serial发送一个字节
  */
void Serial_SendByte(uint8_t Byte)
{
    USART_SendData(SERIAL_USART, Byte);
    while (USART_GetFlagStatus(SERIAL_USART, USART_FLAG_TXE) == RESET);
}

/**
  * 函    数：Serial发送LED控制响应（给发送端）
  */
void Serial_SendLEDControl(uint8_t LedState)
{
    Serial_SendByte(0xAA);
    Serial_SendByte(LedState);
    Serial_SendByte(0xBB);
}

/**
  * 函    数：获取接收完成标志位（自动清零）
  */
uint8_t Serial_GetRxFlag(void)
{
    if (Uart_RxFlag == 1)
    {
        Uart_RxFlag = 0;
        return 1;
    }
    return 0;
}

/**
  * 函    数：清除接收标志位
  */
void Serial_ClearRxFlag(void)
{
    Uart_RxFlag = 0;
}

/**
  * 函    数：获取接收的指令码
  */
uint8_t Serial_GetCommand(void)
{
    return Uart_RxCmd;
}

/**
  * 函    数：将4字节低位到高位的数据还原为32位整数
  * 输    入：4字节数组（低位在前）
  * 输    出：32位整数（直接还原，无浮点转换）
  */
static int32_t Serial_ByteToInt(uint8_t *byte_arr)
{
    // 低位到高位拼接：byte[0]=最低位，byte[3]=最高位
    return (int32_t)(
        ((uint32_t)byte_arr[3] << 24) | 
        ((uint32_t)byte_arr[2] << 16) | 
        ((uint32_t)byte_arr[1] << 8)  | 
        (uint32_t)byte_arr[0]
    );
}

/**
  * 函    数：USART3中断服务函数（核心：解析AA+指令+4字节整数+BB）
  * 关键修正：1=温度，2=湿度；数据为纯整数，无浮点转换
  */
void USART3_IRQHandler(void)
{
    static uint8_t RxState = 0;	// 状态机：0=等待包头AA，1=接收指令码，2=接收数据，3=等待包尾BB
    static uint8_t RxDataCnt = 0; // 数据字节计数（0-3）
    uint8_t RxData;
	
    // 仅处理接收非空中断
    if (USART_GetITStatus(SERIAL_USART, USART_IT_RXNE) == SET)		
    {
        RxData = USART_ReceiveData(SERIAL_USART); // 读取接收字节
		
        switch(RxState)
        {
            // 状态0：等待包头0xAA
            case 0:
                if (RxData == 0xAA)
                {
                    RxState = 1;       // 进入接收指令码状态
                    RxDataCnt = 0;     // 数据计数清零
                    Uart_RxCmd = 0;    // 指令码清零
                }
                break;
			
            // 状态1：接收指令码（修正：01=温度，02=湿度，03=LED）
            case 1:
                if (RxData == 0x01 || RxData == 0x02 || RxData == 0x03)
                {
                    Uart_RxCmd = RxData; // 存储指令码
                    RxState = 2;         // 进入接收数据状态
                }
                else
                {
                    RxState = 0; // 指令码非法，复位状态机
                }
                break;
			
            // 状态2：接收数据（湿度/温度=4字节整数，LED=1字节）
            case 2:
                // 存储当前字节（低位到高位）
                Uart_RxPacket[RxDataCnt] = RxData;
                RxDataCnt++;
				
                // 判断数据接收是否完成
                if ((Uart_RxCmd == 0x01 || Uart_RxCmd == 0x02) && RxDataCnt >= 4)
                {
                    // 温度/湿度：4字节整数接收完成，直接还原为整数（无浮点转换）
									  int32_t raw_val = Serial_ByteToInt(Uart_RxPacket);
                    RxState = 3;
                 
                    if (Uart_RxCmd == 0x01)
                    {
                        SER_Data.temperature = raw_val; // 01=温度
                    }
                    else if (Uart_RxCmd == 0x02)
                    {
                        SER_Data.humidity = raw_val;    // 02=湿度
                    }
                }
                else if (Uart_RxCmd == 0x03 && RxDataCnt >= 1)
                {
                    // LED：1字节接收完成
                    RxState = 3;
                    SER_Data.led = (RxData != 0) ? true : false; // 0=关，非0=开
                }
                break;
			
            // 状态3：等待包尾0xBB
            case 3:
                if (RxData == 0xBB)
                {
                    // 数据包接收完成，置位标志位
                    Uart_RxFlag = 1;
                }
                // 无论包尾是否正确，都复位状态机
                RxState = 0;
                RxDataCnt = 0;
                break;
			
            // 异常状态：复位
            default:
                RxState = 0;
                RxDataCnt = 0;
                break;
        }
		
        // 清除中断标志位（避免重复触发）
        USART_ClearITPendingBit(SERIAL_USART, USART_IT_RXNE);
    }
}
