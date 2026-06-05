#include "stm32f10x.h"                  // Device header
#include "LED.h"                         // 包含LED_Turn()函数声明
#include "rgb.h"

// 全局键码缓存（0=无按键，1=PB12有效触发，2=PA8有效触发）
static uint8_t Key_Num = 0;
// 按键状态标志（分别对应PB12和PA8，防止单次按压重复触发）
static uint8_t Key12_Pressed_Flag = 0;   // PB12触发标志：0=可触发，1=已触发
static uint8_t Key8_Pressed_Flag = 0;    // PA8触发标志：0=可触发，1=已触发
#define KEY_RESET_DELAY 50              // 标志自动重置延时（50ms，兼顾防抖和连续按）

/**
  * 函    数：按键初始化（中断式，PB12/PA8上拉输入，下降沿触发，高优先级）
  * 说    明：支持快速连续按，不依赖按键松手，两个按键独立工作
  */
void Key_Init(void)
{
	/*开启时钟*/
	RCC_APB2PeriphClockCmd(RCC_APB2Periph_GPIOB | RCC_APB2Periph_GPIOA, ENABLE);	// 开启GPIOB（PB12）、GPIOA（PA8）时钟
	RCC_APB2PeriphClockCmd(RCC_APB2Periph_AFIO, ENABLE);		// 开启AFIO时钟（外部中断必需）
	
	/*GPIO初始化（PB12 上拉输入）*/
	GPIO_InitTypeDef GPIO_InitStructure;
	GPIO_InitStructure.GPIO_Mode = GPIO_Mode_IPU;				// 上拉输入，按键未按下为高电平
	GPIO_InitStructure.GPIO_Pin = GPIO_Pin_12;					// PB12引脚
	GPIO_InitStructure.GPIO_Speed = GPIO_Speed_10MHz;			// 降低速率，减少电平抖动
	GPIO_Init(GPIOB, &GPIO_InitStructure);
	
	/*GPIO初始化（PA8 上拉输入，替换原PB13）*/
	GPIO_InitStructure.GPIO_Mode = GPIO_Mode_IPU;				// 上拉输入，按键未按下为高电平
	GPIO_InitStructure.GPIO_Pin = GPIO_Pin_8;					// PA8引脚（替换PB13）
	GPIO_InitStructure.GPIO_Speed = GPIO_Speed_10MHz;			// 降低速率，减少电平抖动
	GPIO_Init(GPIOA, &GPIO_InitStructure);
	
	/*外部中断引脚映射*/
	GPIO_EXTILineConfig(GPIO_PortSourceGPIOB, GPIO_PinSource12);	// PB12 → EXTI_Line12
	GPIO_EXTILineConfig(GPIO_PortSourceGPIOA, GPIO_PinSource8);	// PA8 → EXTI_Line8（替换原PB13映射）
	
	/*EXTI外部中断初始化（PB12）*/
	EXTI_InitTypeDef EXTI_InitStructure;
	EXTI_InitStructure.EXTI_Line = EXTI_Line12;				// PB12对应中断线
	EXTI_InitStructure.EXTI_LineCmd = ENABLE;					// 使能该中断线
	EXTI_InitStructure.EXTI_Mode = EXTI_Mode_Interrupt;			// 中断模式
	EXTI_InitStructure.EXTI_Trigger = EXTI_Trigger_Falling;		// 下降沿触发（按键按下瞬间）
	EXTI_Init(&EXTI_InitStructure);
	
	/*EXTI外部中断初始化（PA8，替换原PB13）*/
	EXTI_InitStructure.EXTI_Line = EXTI_Line8;					// PA8对应中断线（替换EXTI_Line13）
	EXTI_InitStructure.EXTI_LineCmd = ENABLE;					// 使能该中断线
	// 其他参数（模式、触发方式）与PB12一致，无需重复配置
	EXTI_Init(&EXTI_InitStructure);
	
	/*NVIC中断配置（高优先级，确保不被阻塞）*/
	NVIC_PriorityGroupConfig(NVIC_PriorityGroup_2);
	
	// 配置PB12对应的EXTI15_10中断组
	NVIC_InitTypeDef NVIC_InitStructure;
	NVIC_InitStructure.NVIC_IRQChannel = EXTI15_10_IRQn;		// PB12属于EXTI15_10中断组
	NVIC_InitStructure.NVIC_IRQChannelCmd = ENABLE;				// 使能中断通道
	NVIC_InitStructure.NVIC_IRQChannelPreemptionPriority = 1;	// 抢占优先级1（高优先级）
	NVIC_InitStructure.NVIC_IRQChannelSubPriority = 0;			// 响应优先级0（最高）
	NVIC_Init(&NVIC_InitStructure);
	
	// 配置PA8对应的EXTI9_5中断组（新增，PA8属于EXTI9_5中断组）
	NVIC_InitStructure.NVIC_IRQChannel = EXTI9_5_IRQn;			// PA8属于EXTI9_5中断组（替换原EXTI15_10）
	NVIC_InitStructure.NVIC_IRQChannelCmd = ENABLE;				// 使能中断通道
	NVIC_InitStructure.NVIC_IRQChannelPreemptionPriority = 1;	// 抢占优先级1（与PB12一致）
	NVIC_InitStructure.NVIC_IRQChannelSubPriority = 1;			// 响应优先级1（略低于PB12）
	NVIC_Init(&NVIC_InitStructure);
}

/**
  * 函    数：按键标志延时重置（内部调用，无需外部调用）
  * 参    数：key_flag 要重置的标志位指针（区分PB12/PA8标志）
  * 说    明：50ms后自动重置对应按键标志，支持快速连续按
  */
static void Key_Reset_Flag_Delay(uint8_t *key_flag)
{
	uint32_t delay_cnt = 0;
	// 简单延时（基于72MHz主频，约50ms，可根据需要调整）
	while(delay_cnt < (72000000 / 1000 * KEY_RESET_DELAY / 1000))
	{
		delay_cnt++;
	}
	*key_flag = 0; // 延时后重置对应标志，允许下次按压触发
}

/**
  * 函    数：获取按键键码（非阻塞）
  * 返 回 值：0=无按键，1=PB12有效触发，2=PA8有效触发
  * 说    明：读取后自动清零键码，避免重复响应
  */
uint8_t Key_GetNum(void)
{
	uint8_t temp = Key_Num;
	if (temp != 0)
	{
		Key_Num = 0;	// 读取后立即清零，防止重复触发外设
	}
	return temp;
}

/**
  * 函    数：EXTI15_10_IRQHandler中断服务函数（处理PB12按键）
  * 说    明：PB12属于EXTI15_10中断组，独立处理，不与PA8冲突
  */
void EXTI15_10_IRQHandler(void)
{
	// 处理PB12按键中断
	if(EXTI_GetITStatus(EXTI_Line12) != RESET)
	{
		EXTI_ClearITPendingBit(EXTI_Line12);	// 清除PB12中断标志
		uint8_t gpio_state = GPIO_ReadInputDataBit(GPIOB, GPIO_Pin_12);
		
		// 触发条件：按键按下（低电平）+ PB12标志可触发
		if (gpio_state == 0 && Key12_Pressed_Flag == 0)
		{
			LED1_Turn();	// PB12触发：翻转LED电平（可自定义其他功能）
			Key12_Pressed_Flag = 1;	// 标记PB12已触发
			Key_Num = 1;	// PB12对应键码1
			Key_Reset_Flag_Delay(&Key12_Pressed_Flag); // 延时重置PB12标志
		}
	}
}

/**
  * 函    数：EXTI9_5_IRQHandler中断服务函数（处理PA8按键，替换原PB13）
  * 说    明：PA8属于EXTI9_5中断组，独立处理，不与PB12、RGB冲突
  */
void EXTI9_5_IRQHandler(void)
{
	// 处理PA8按键中断（替换原PB13）
	if(EXTI_GetITStatus(EXTI_Line8) != RESET)
	{
		EXTI_ClearITPendingBit(EXTI_Line8);	// 清除PA8中断标志
		uint8_t gpio_state = GPIO_ReadInputDataBit(GPIOA, GPIO_Pin_8);
		
		// 触发条件：按键按下（低电平）+ PA8标志可触发
		if (gpio_state == 0 && Key8_Pressed_Flag == 0)
		{
			RGB_LED_Switch_Color();	// PA8触发：切换RGB颜色
			Key8_Pressed_Flag = 1;	// 标记PA8已触发
			Key_Num = 2;	// PA8对应键码2
			Key_Reset_Flag_Delay(&Key8_Pressed_Flag); // 延时重置PA8标志
		}
	}
}
