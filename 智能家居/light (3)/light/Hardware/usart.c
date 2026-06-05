#include "stm32f10x.h"                  // Device header
#include "LED.h"
#include <stdio.h>
#include <stdarg.h>

uint8_t Uart_RxPacket[10];				// 接收数据包缓冲区
uint8_t Uart_RxFlag;					// 接收数据包标志位
uint8_t led_s;

/**
  * 函    数：初始化USART1（PA9/TX & PA10/RX）
  * 参    数：无
  * 返 回 值：无
  */
void uart_Init(void)
{
	/* 使能时钟 */
	RCC_APB2PeriphClockCmd(RCC_APB2Periph_USART1, ENABLE);	// 使能USART1时钟（APB2总线）
	RCC_APB2PeriphClockCmd(RCC_APB2Periph_GPIOA, ENABLE);	// 使能GPIOA时钟（PA9/PA10引脚）
	
	/* GPIO初始化（TX引脚：PA9，复用推挽输出） */
	GPIO_InitTypeDef GPIO_InitStructure;
	GPIO_InitStructure.GPIO_Mode = GPIO_Mode_AF_PP;
	GPIO_InitStructure.GPIO_Pin = GPIO_Pin_9;
	GPIO_InitStructure.GPIO_Speed = GPIO_Speed_50MHz;
	GPIO_Init(GPIOA, &GPIO_InitStructure);					// 初始化PA9
	
	/* GPIO初始化（RX引脚：PA10，上拉输入） */
	GPIO_InitStructure.GPIO_Mode = GPIO_Mode_IPU;
	GPIO_InitStructure.GPIO_Pin = GPIO_Pin_10;
	GPIO_InitStructure.GPIO_Speed = GPIO_Speed_50MHz;
	GPIO_Init(GPIOA, &GPIO_InitStructure);					// 初始化PA10
	
	/* USART1初始化 */
	USART_InitTypeDef USART_InitStructure;					// 定义结构体变量
	USART_InitStructure.USART_BaudRate = 9600;				// 波特率9600
	USART_InitStructure.USART_HardwareFlowControl = USART_HardwareFlowControl_None;	// 无硬件流控制
	USART_InitStructure.USART_Mode = USART_Mode_Tx | USART_Mode_Rx;	// 发送和接收模式
	USART_InitStructure.USART_Parity = USART_Parity_No;		// 无校验位
	USART_InitStructure.USART_StopBits = USART_StopBits_1;	// 1个停止位
	USART_InitStructure.USART_WordLength = USART_WordLength_8b;		// 8位数据位
	USART_Init(USART1, &USART_InitStructure);				// 初始化USART1
	
	/* 中断配置 */
	USART_ITConfig(USART1, USART_IT_RXNE, ENABLE);			// 使能USART1接收中断
	
	/* NVIC中断分组 */
	NVIC_PriorityGroupConfig(NVIC_PriorityGroup_2);			// 配置NVIC为分组2
	
	/* NVIC初始化 */
	NVIC_InitTypeDef NVIC_InitStructure;					// 定义结构体变量
	NVIC_InitStructure.NVIC_IRQChannel = USART1_IRQn;		// 选择USART1中断通道
	NVIC_InitStructure.NVIC_IRQChannelCmd = ENABLE;			// 使能中断通道
	NVIC_InitStructure.NVIC_IRQChannelPreemptionPriority = 1;		// 抢占优先级1
	NVIC_InitStructure.NVIC_IRQChannelSubPriority = 1;		// 响应优先级1
	NVIC_Init(&NVIC_InitStructure);							// 初始化NVIC
	
	/* USART1使能 */
	USART_Cmd(USART1, ENABLE);								// 使能USART1
}

/**
  * 函    数：USART1发送一个字节
  * 参    数：Byte 要发送的一个字节
  * 返 回 值：无
  */
void Uart_SendByte(uint8_t Byte)
{
	USART_SendData(USART1, Byte);		// 将数据写入USART1数据寄存器
	while (USART_GetFlagStatus(USART1, USART_FLAG_TXE) == RESET);	// 等待发送完成
}

/**
  * 函    数：USART1发送一个数组
  * 参    数：Array 要发送的数组的首地址
  * 参    数：Length 要发送的数组的长度
  * 返 回 值：无
  */
void Uart_SendArray(uint8_t *Array, uint16_t Length)
{
	uint16_t i;
	for (i = 0; i < Length; i ++)		// 循环发送
	{
		Uart_SendByte(Array[i]);		// 调用发送字节函数
	}
}

/**
  * 函    数：USART1发送一个字符串
  * 参    数：String 要发送的字符串的首地址
  * 返 回 值：无
  */
void Uart_SendString(char *String)
{
	uint8_t i;
	for (i = 0; String[i] != '\0'; i ++)// 循环发送每个字符直到字符串结束
	{
		Uart_SendByte(String[i]);		// 调用发送字节函数
	}
}

/**
  * 函    数：内部使用的幂运算函数
  * 返 回 值：返回X的Y次方
  */
uint32_t Uart_Pow(uint32_t X, uint32_t Y)
{
	uint32_t Result = 1;	// 结果初始化为1
	while (Y --)			// 执行Y次循环
	{
		Result *= X;
	}
	return Result;
}

/**
  * 函    数：USART1发送数字
  * 参    数：Number 要发送的数字，范围0~4294967295
  * 参    数：Length 要发送的数字的长度，范围0~10
  * 返 回 值：无
  */
void Uart_SendNumber(uint32_t Number, uint8_t Length)
{
	uint8_t i;
	for (i = 0; i < Length; i ++)		// 循环发送数字的每一位
	{
		Uart_SendByte(Number / Uart_Pow(10, Length - i - 1) % 10 + '0');	// 发送每一位数字
	}
}

/**
  * 函    数：格式化打印函数，输出到USART1
  * 参    数：format 格式化字符串
  * 参    数：... 可变参数列表
  * 返 回 值：无
  */
void Uart_Printf(char *format, ...)
{
	char String[100];				// 定义格式化字符串缓冲区
	va_list arg;					// 定义可变参数列表变量
	va_start(arg, format);			// 初始化可变参数列表
	vsprintf(String, format, arg);	// 格式化字符串到缓冲区
	va_end(arg);					// 结束可变参数列表
	Uart_SendString(String);		// 发送格式化后的字符串
}

/**
  * 函    数：USART1发送Temp数据包
  * 参    数：Uart_Temp 温度数据的地址（uint8_t数组，4个元素）
  * 返 回 值：无
  * 说    明：数据包格式为 帧头AA 55 02 + 4字节数据 + 帧尾55 AA
  */
void Uart_Send_Temp(uint8_t *Uart_Temp)
{
	Uart_SendByte(0xAA);
	Uart_SendByte(0x01);
	Uart_SendArray(Uart_Temp, 4);
	Uart_SendByte(0xBB);
}

/**
  * 函    数：USART1发送humidity数据包
  * 参    数：Uart_humi 湿度数据的地址（uint8_t数组，4个元素）
  * 返 回 值：无
  * 说    明：数据包格式为 帧头AA 55 03 + 4字节数据 + 帧尾55 AA
  */
void Uart_Send_hunidity(uint8_t *Uart_humi)
{
	Uart_SendByte(0xAA);
	Uart_SendByte(0x02);
	Uart_SendArray(Uart_humi, 4);
	Uart_SendByte(0xBB);
}

/**
  * 函    数：USART1发送led数据包
  * 参    数：Uart_humi 湿度数据的地址（uint8_t数组，4个元素）
  * 返 回 值：无
  * 说    明：数据包格式为 帧头AA 55 03 + 4字节数据 + 帧尾55 AA
  */
void Uart_Send_led(uint8_t Uart_led)
{ 
	Uart_SendByte(0xAA);
	Uart_SendByte(0x03);
	Uart_SendByte(Uart_led);
	Uart_SendByte(0xBB);
}

/**
  * 函    数：获取USART1接收数据包的标志位
  * 参    数：无
  * 返 回 值：0=未接收，1=已接收（获取后标志位自动清零）
  */
uint8_t Uart_GetRxFlag(void)
{
	if (Uart_RxFlag == 1)			// 判断标志位
	{
		Uart_RxFlag = 0;			// 自动清零
		return 1;
	}
	return 0;
}

/**
  * 函    数：通过USART1接收数据控制LED
  * 参    数：无
  * 返 回 值：无
  */
void Uart_Contr_LED(void)
{
	if(*Uart_RxPacket == (uint8_t) 0x01){
		LED1_ON();
	}else{
		LED1_OFF();
	}	
}

/**
  * 函    数：USART1中断服务函数
  * 参    数：无
  * 返 回 值：无
  * 注    意：此函数为中断函数，中断触发时自动执行，请勿手动调用
  */
void USART1_IRQHandler(void)
{
	static uint8_t RxState = 0;		// 状态机状态
	static uint8_t pRxPacket = 0;	// 接收数据计数
	uint8_t RxData;
	
	// 检查接收中断标志位
	if (USART_GetITStatus(USART1, USART_IT_RXNE) == SET)		
	{
		RxData = USART_ReceiveData(USART1);				// 读取USART1接收数据
		
		switch(RxState)
		{
			// 状态0：等待帧头第1字节（0xAA）
			case 0:
				if (RxData == 0xAA)
				{
					RxState = 1;	// 收到AA进入状态1
				}
				break;
			
			// 状态1：帧头验证后，接收数据
			case 1:
				Uart_RxPacket[pRxPacket] = RxData;	// 存储接收数据
				pRxPacket++;
				RxState = 2;		// 进入状态2等待帧尾
				break;
			
			// 状态2：等待帧尾（0xBB）
			case 2:
				if (RxData == 0xBB)	// 验证帧尾
				{
					RxState = 0;	// 状态复位
					pRxPacket = 0;	// 计数复位
					Uart_RxFlag = 1;	// 接收成功，标志位置1
				}
				else
				{
					// 帧尾不匹配，异常复位
					RxState = 0;
					pRxPacket = 0;
				}
				break;
			
			// 异常状态强制复位
			default:
				RxState = 0;
				pRxPacket = 0;
				break;
		}
	}
}
