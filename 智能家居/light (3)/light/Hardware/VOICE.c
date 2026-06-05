#include "stm32f10x.h"                  // Device header
#include "LED.h"
#include <stdio.h>
#include <stdarg.h>

uint8_t Voice_RxPacket[2];				//定义接收数据包数组
uint8_t Voice_RxFlag;					//定义接收数据包标志位

/**
  * 函    数：串口初始化（USART3，PB10/TX & PB11/RX）
  * 参    数：无
  * 返 回 值：无
  */
void Voice_Init(void)
{
	/*开启时钟*/
	RCC_APB1PeriphClockCmd(RCC_APB1Periph_USART3, ENABLE);	//开启USART3的时钟（APB1总线）
	RCC_APB2PeriphClockCmd(RCC_APB2Periph_GPIOB, ENABLE);	//开启GPIOB的时钟（PB10/PB11）
	
	/*GPIO初始化（TX引脚：PB10，复用推挽输出）*/
	GPIO_InitTypeDef GPIO_InitStructure;
	GPIO_InitStructure.GPIO_Mode = GPIO_Mode_AF_PP;
	GPIO_InitStructure.GPIO_Pin = GPIO_Pin_10;
	GPIO_InitStructure.GPIO_Speed = GPIO_Speed_50MHz;
	GPIO_Init(GPIOB, &GPIO_InitStructure);					//初始化PB10
	
	/*GPIO初始化（RX引脚：PB11，上拉输入）*/
	GPIO_InitStructure.GPIO_Mode = GPIO_Mode_IPU;
	GPIO_InitStructure.GPIO_Pin = GPIO_Pin_11;
	GPIO_InitStructure.GPIO_Speed = GPIO_Speed_50MHz;
	GPIO_Init(GPIOB, &GPIO_InitStructure);					//初始化PB11
	
	/*USART3初始化*/
	USART_InitTypeDef USART_InitStructure;					//定义结构体变量
	USART_InitStructure.USART_BaudRate = 9600;				//波特率9600
	USART_InitStructure.USART_HardwareFlowControl = USART_HardwareFlowControl_None;	//无硬件流控制
	USART_InitStructure.USART_Mode = USART_Mode_Tx | USART_Mode_Rx;	//开启发送和接收模式
	USART_InitStructure.USART_Parity = USART_Parity_No;		//无奇偶校验
	USART_InitStructure.USART_StopBits = USART_StopBits_1;	//1位停止位
	USART_InitStructure.USART_WordLength = USART_WordLength_8b;		//8位数据位
	USART_Init(USART3, &USART_InitStructure);				//配置USART3
	
	/*中断输出配置*/
	USART_ITConfig(USART3, USART_IT_RXNE, ENABLE);			//开启USART3接收数据中断
	
	/*NVIC中断分组*/
	NVIC_PriorityGroupConfig(NVIC_PriorityGroup_2);			//配置NVIC为分组2
	
	/*NVIC配置*/
	NVIC_InitTypeDef NVIC_InitStructure;					//定义结构体变量
	NVIC_InitStructure.NVIC_IRQChannel = USART3_IRQn;		//选择USART3中断通道
	NVIC_InitStructure.NVIC_IRQChannelCmd = ENABLE;			//使能该中断通道
	NVIC_InitStructure.NVIC_IRQChannelPreemptionPriority = 1;		//抢占优先级1
	NVIC_InitStructure.NVIC_IRQChannelSubPriority = 1;		//响应优先级1
	NVIC_Init(&NVIC_InitStructure);							//配置NVIC
	
	/*USART3使能*/
	USART_Cmd(USART3, ENABLE);								//使能USART3
}

/**
  * 函    数：USART3发送一个字节
  * 参    数：Byte 要发送的一个字节
  * 返 回 值：无
  */
void Serial_SendByte(uint8_t Byte)
{
	USART_SendData(USART3, Byte);		//写入数据到USART3数据寄存器
	while (USART_GetFlagStatus(USART3, USART_FLAG_TXE) == RESET);	//等待发送完成
}

/**
  * 函    数：USART3发送一个数组
  * 参    数：Array 要发送数组的首地址
  * 参    数：Length 要发送数组的长度
  * 返 回 值：无
  */
void Serial_SendArray(uint8_t *Array, uint16_t Length)
{
	uint16_t i;
	for (i = 0; i < Length; i ++)		//遍历数组
	{
		Serial_SendByte(Array[i]);		//依次发送每个字节
	}
}

/**
  * 函    数：USART3发送一个字符串
  * 参    数：String 要发送字符串的首地址
  * 返 回 值：无
  */
void Serial_SendString(char *String)
{
	uint8_t i;
	for (i = 0; String[i] != '\0'; i ++)//遍历字符串，遇到结束符停止
	{
		Serial_SendByte(String[i]);		//依次发送每个字符
	}
}

/**
  * 函    数：次方函数（内部使用）
  * 返 回 值：返回值等于X的Y次方
  */
uint32_t Serial_Pow(uint32_t X, uint32_t Y)
{
	uint32_t Result = 1;	//结果初值1
	while (Y --)			//执行Y次累乘
	{
		Result *= X;
	}
	return Result;
}

/**
  * 函    数：USART3发送数字
  * 参    数：Number 要发送的数字，范围：0~4294967295
  * 参    数：Length 要发送数字的长度，范围：0~10
  * 返 回 值：无
  */
void Serial_SendNumber(uint32_t Number, uint8_t Length)
{
	uint8_t i;
	for (i = 0; i < Length; i ++)		//遍历数字的每一位
	{
		Serial_SendByte(Number / Serial_Pow(10, Length - i - 1) % 10 + '0');	//发送每位数字
	}
}

/**
  * 函    数：printf底层重定向函数（USART3）
  * 参    数：保持原始格式即可
  * 返 回 值：保持原始格式即可
  */
int fputc(int ch, FILE *f)
{
	Serial_SendByte(ch);			//将printf输出重定向到USART3
	return ch;
}

/**
  * 函    数：自定义格式化打印函数（USART3）
  * 参    数：format 格式化字符串
  * 参    数：... 可变参数列表
  * 返 回 值：无
  */
void Serial_Printf(char *format, ...)
{
	char String[100];				//定义存放格式化字符串的数组
	va_list arg;					//可变参数列表变量
	va_start(arg, format);			//初始化参数列表
	vsprintf(String, format, arg);	//格式化字符串到数组
	va_end(arg);					//结束参数列表操作
	Serial_SendString(String);		//发送格式化后的字符串
}

/**
  * 函    数：USART3发送Smog数据包
  * 参    数：Serial_Smog 烟雾浓度数组首地址（uint8_t，长度4）
  * 返 回 值：无
  * 说    明：数据包格式：包头AA 55 01 + 4字节数据 + 包尾55 AA
  */
void Voice_Send_Smog(uint8_t *Serial_Smog)
{
	Serial_SendByte(0xAA);
	Serial_SendByte(0x55);
	Serial_SendByte(0x01);
	Serial_SendArray(Serial_Smog, 4);
	Serial_SendByte(0x55);
	Serial_SendByte(0xAA);
}

/**
  * 函    数：USART3发送Temp数据包
  * 参    数：Serial_Temp 温度数组首地址（uint8_t，长度4）
  * 返 回 值：无
  * 说    明：数据包格式：包头AA 55 02 + 4字节数据 + 包尾55 AA
  */
void Voice_Send_Temp(uint8_t *Serial_Temp)
{
	Serial_SendByte(0xAA);
	Serial_SendByte(0x55);
	Serial_SendByte(0x02);
	Serial_SendArray(Serial_Temp, 4);
	Serial_SendByte(0x55);
	Serial_SendByte(0xAA);
}

/**
  * 函    数：USART3发送humidity数据包
  * 参    数：Serial_humi 湿度数组首地址（uint8_t，长度4）
  * 返 回 值：无
  * 说    明：数据包格式：包头AA 55 03 + 4字节数据 + 包尾55 AA
  */
void Voice_Send_hunidity(uint8_t *Serial_humi)
{
	Serial_SendByte(0xAA);
	Serial_SendByte(0x55);
	Serial_SendByte(0x03);
	Serial_SendArray(Serial_humi, 4);
	Serial_SendByte(0x55);
	Serial_SendByte(0xAA);
}

/**
  * 函    数：获取USART3接收数据包标志位
  * 参    数：无
  * 返 回 值：0=未接收，1=已接收（返回后标志位自动清零）
  */
uint8_t Serial_GetRxFlag(void)
{
	if (Voice_RxFlag == 1)			//判断标志位
	{
		Voice_RxFlag = 0;			//自动清零
		return 1;
	}
	return 0;
}

/**
  * 函    数：语音模块通过USART3控制LED
  * 参    数：无
  * 返 回 值：无
  */
void Voice_Contr_LED(void)
{
	if(*Voice_RxPacket == (uint8_t) 0x01){
		LED1_ON();
	}else{
		LED1_OFF();
	}	
}

/**
  * 函    数：USART3中断服务函数
  * 参    数：无
  * 返 回 值：无
  * 注意事项：无需手动调用，中断触发后自动执行，函数名不可修改
  */
void USART3_IRQHandler(void)
{
	static uint8_t RxState = 0;		//状态机状态
	static uint8_t pRxPacket = 0;	//接收数据索引
	uint8_t RxData;
	
	//仅处理接收非空中断
	if (USART_GetITStatus(USART3, USART_IT_RXNE) == SET)		
	{
		RxData = USART_ReceiveData(USART3);				//读取USART3接收数据
		
		switch(RxState)
		{
			//状态0：等待包头第1字节（0xAA）
			case 0:
				if (RxData == 0xAA)
				{
					RxState = 1;	//收到AA，进入状态1
				}
				break;
			
			//状态1：包头验证后，接收数据
			case 1:
				Voice_RxPacket[pRxPacket] = RxData;	//存入接收缓冲区
				pRxPacket++;
				RxState = 2;		//进入状态2，等待包尾
				break;
			
			//状态2：等待包尾（0xAA）
			case 2:
				if (RxData == 0xAA)	//验证包尾
				{
					RxState = 0;	//状态复位
					pRxPacket = 0;	//索引复位
					Voice_RxFlag = 1;	//接收成功，标志位置1
				}
				else
				{
					//包尾不匹配，异常复位
					RxState = 0;
					pRxPacket = 0;
				}
				break;
			
			//异常状态：强制复位
			default:
				RxState = 0;
				pRxPacket = 0;
				break;
		}
	}
}
