#include "stm32f10x.h"                  // Device header
#include "oled.h"
#include "Delay.h"

/**
  * 函    数：LED初始化
  * 参    数：无
  * 返 回 值：无
	*说明：输出口为PB1，默认值为高电平
  */
void LED_Init(void)
{
	/*开启时钟*/
	RCC_APB2PeriphClockCmd(RCC_APB2Periph_GPIOB, ENABLE);		// 修改：开启GPIOB时钟（原GPIOA）
	
	/*GPIO初始化*/
	GPIO_InitTypeDef GPIO_InitStructure;
	GPIO_InitStructure.GPIO_Mode = GPIO_Mode_Out_PP;
	GPIO_InitStructure.GPIO_Pin = GPIO_Pin_1;					// 修改：引脚从PA0改为PB1
	GPIO_InitStructure.GPIO_Speed = GPIO_Speed_50MHz;
	GPIO_Init(GPIOB, &GPIO_InitStructure);						// 修改：初始化GPIOB（原GPIOA）
	
	/*设置GPIO初始化后的默认电平*/
	GPIO_SetBits(GPIOB, GPIO_Pin_1);				// 修改：设置PB1引脚为高电平（原PA0）
}

/**
  * 函    数：LED1开启
  * 参    数：无
  * 返 回 值：无
  */
void LED1_ON(void)
{
	GPIO_ResetBits(GPIOB, GPIO_Pin_1);		// 修改：设置PB1引脚为低电平（原PA0，注释中PA1为笔误，已同步修正）
	OLED_Clear();
	OLED_ShowImage(0, 0, 50, 50, openlightData);
}

/**
  * 函    数：LED1关闭
  * 参    数：无
  * 返 回 值：无
  */
void LED1_OFF(void)
{
	GPIO_SetBits(GPIOB, GPIO_Pin_1);		// 修改：设置PB1引脚为高电平（原PA0，注释中PA1为笔误，已同步修正）
	OLED_Clear();
	OLED_ShowImage(0, 0, 50, 50, closelightData);
}

/**
  * 函    数：LED1状态翻转
  * 参    数：无
  * 返 回 值：无
  */
void LED1_Turn(void)
{
	if (GPIO_ReadOutputDataBit(GPIOB, GPIO_Pin_1) == 0)		// 修改：获取PB1输出寄存器状态（原PA0）
	{
		GPIO_SetBits(GPIOB, GPIO_Pin_1);					// 修改：设置PB1引脚为高电平（原PA0，注释中PA1为笔误，已同步修正）
		OLED_Clear();
		OLED_ShowImage(0, 0, 50, 50, closelightData);
	}
	else													//否则，即当前引脚输出高电平
	{
		GPIO_ResetBits(GPIOB, GPIO_Pin_1);					// 修改：设置PB1引脚为低电平（原PA0，注释中PA1为笔误，已同步修正）
		OLED_Clear();
		OLED_ShowImage(0, 0, 50, 50, openlightData);
	}
}
