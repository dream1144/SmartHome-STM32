#include "rgb.h"

// 7种预设颜色（静态全局变量，仅本文件可见）
static const RGB_Color_Struct g_RGB_Preset_Colors[] = {
	{0,0,0},         // 灭
	{255, 0, 0},     // 纯红
	{0, 255, 0},     // 纯绿
	{0, 0, 255},     // 纯蓝
	{255, 255, 0},   // 黄色
	{255, 0, 255},   // 紫色
	{0, 255, 255},   // 青色
	{255, 255, 255}  // 白色
};

static uint8_t g_Current_Color_Index = 0; // 当前颜色索引

/**
 * @brief  RGB LED初始化（适配PB13-PB15，简化版，无卡死风险）
 */
void RGB_LED_Init(void)
{
	/* 1. 开启必需时钟（TIM1属于APB2总线，PB13-PB15属于GPIOB）*/
	RCC_APB2PeriphClockCmd(RCC_APB2Periph_GPIOB | RCC_APB2Periph_AFIO | RCC_APB2Periph_TIM1, ENABLE);

	/* 2. GPIO初始化（PB13/PB14/PB15 复用推挽输出，PWM专用）*/
	GPIO_InitTypeDef GPIO_InitStructure;
	GPIO_InitStructure.GPIO_Mode = GPIO_Mode_AF_PP;
	GPIO_InitStructure.GPIO_Pin = GPIO_Pin_13 | GPIO_Pin_14 | GPIO_Pin_15;
	GPIO_InitStructure.GPIO_Speed = GPIO_Speed_50MHz;
	GPIO_Init(GPIOB, &GPIO_InitStructure);

	/* 3. TIM1时基配置（稳定参数，无计算异常，支持0~255亮度）*/
	TIM_TimeBaseInitTypeDef TIM_TimeBaseStructure;
	TIM_TimeBaseStructure.TIM_Period = 255;                    // 自动重装值255，对应0~255亮度
	TIM_TimeBaseStructure.TIM_Prescaler = 71;                  // 预分频系数71，72MHz→1MHz，PWM无频闪
	TIM_TimeBaseStructure.TIM_ClockDivision = TIM_CKD_DIV1;
	TIM_TimeBaseStructure.TIM_CounterMode = TIM_CounterMode_Up;
	TIM_TimeBaseStructure.TIM_RepetitionCounter = 0;           // TIM1专属，设为0即可
	TIM_TimeBaseInit(TIM1, &TIM_TimeBaseStructure);

	/* 4. PWM通用配置（输出使能，极性适配共阴LED，无冗余）*/
	TIM_OCInitTypeDef TIM_OCInitStructure;
	TIM_OCInitStructure.TIM_OCMode = TIM_OCMode_PWM1;
	TIM_OCInitStructure.TIM_OutputState = TIM_OutputState_Enable;
	TIM_OCInitStructure.TIM_OutputNState = TIM_OutputNState_Enable; // 使能互补通道（关键，PB13-PB15依赖）
	TIM_OCInitStructure.TIM_OCPolarity = TIM_OCPolarity_High;
	TIM_OCInitStructure.TIM_OCNPolarity = TIM_OCNPolarity_High;    // 互补通道极性，适配共阴LED
	TIM_OCInitStructure.TIM_OCIdleState = TIM_OCIdleState_Reset;
	TIM_OCInitStructure.TIM_OCNIdleState = TIM_OCNIdleState_Reset;
	TIM_OCInitStructure.TIM_Pulse = 0;                          // 初始熄灭状态

	/* 5. 红/绿/蓝通道初始化（对应PB13-PB15，基础配置）*/
	// 红通道（PB13/TIM1_CH1N）
	TIM_OC1Init(TIM1, &TIM_OCInitStructure);
	TIM_OC1PreloadConfig(TIM1, TIM_OCPreload_Enable);
	// 绿色通道（PB14/TIM1_CH2N）
	TIM_OC2Init(TIM1, &TIM_OCInitStructure);
	TIM_OC2PreloadConfig(TIM1, TIM_OCPreload_Enable);
	// 蓝通道（PB15/TIM1_CH3N）
	TIM_OC3Init(TIM1, &TIM_OCInitStructure);
	TIM_OC3PreloadConfig(TIM1, TIM_OCPreload_Enable);

	/* 6. 全局使能（TIM1需要先使能主输出，再启动计数器，简洁高效）*/
	TIM_CtrlPWMOutputs(TIM1, ENABLE); // TIM1专属：使能PWM主输出（关键，否则无输出）
	TIM_ARRPreloadConfig(TIM1, ENABLE);
	TIM_Cmd(TIM1, ENABLE);
}

/**
 * @brief  精准配置RGB颜色（0~255亮度，无参数溢出，对应PB13-PB15）
 */
void RGB_LED_Set_Color(uint8_t r_val, uint8_t g_val, uint8_t b_val)
{
	// 简单参数保护，避免异常赋值
	uint16_t r = r_val;
	uint16_t g = g_val;
	uint16_t b = b_val;

	if(r > 255) r = 255;
	if(g > 255) g = 255;
	if(b > 255) b = 255;

	// 通道精准对应：PB13(TIM1_CH1N)=红、PB14(TIM1_CH2N)=绿、PB15(TIM1_CH3N)=蓝
	TIM_SetCompare1(TIM1, r);
	TIM_SetCompare2(TIM1, g);
	TIM_SetCompare3(TIM1, b);
}

/**
 * @brief  循环切换7种预设颜色（调用一次切换一种，无卡死逻辑）
 */
void RGB_LED_Switch_Color(void)
{
	// 加载当前预设颜色
	RGB_LED_Set_Color(
		g_RGB_Preset_Colors[g_Current_Color_Index].R,
		g_RGB_Preset_Colors[g_Current_Color_Index].G,
		g_RGB_Preset_Colors[g_Current_Color_Index].B
	);

	// 索引循环自增，无溢出卡死
	g_Current_Color_Index++;
	if(g_Current_Color_Index >= RGB_PRESET_NUM)
	{
		g_Current_Color_Index = 0;
	}
}
