#include "stm32f10x.h"

// 双路PWM宏定义：PA6(TIM3_CH1) + PA7(TIM3_CH2)
#define PWM1_TIMER        TIM3        
#define PWM1_GPIO_PORT    GPIOA       
#define PWM1_GPIO_PIN     GPIO_Pin_6  // 第一路PWM：PA6
#define PWM2_GPIO_PIN     GPIO_Pin_7  // 第二路PWM：PA7
#define PWM_RCC_TIMER     RCC_APB1Periph_TIM3
#define PWM_RCC_GPIO      RCC_APB2Periph_GPIOA

// PWM核心参数（1ms周期，1000Hz频率）
#define PWM_ARR_VALUE     999         
#define PWM_PSC_VALUE     71          

/**
 * @brief  双路PWM初始化（PA6+PA7，TIM3_CH1+TIM3_CH2）
 * @param  无
 * @retval 无
 */
void PWM_Double_Init(void)
{
    // 1. 使能时钟（GPIOA + TIM3）
    RCC_APB2PeriphClockCmd(PWM_RCC_GPIO, ENABLE);
    RCC_APB1PeriphClockCmd(PWM_RCC_TIMER, ENABLE);
    
    // 2. 配置PA6/PA7为复用推挽输出
    GPIO_InitTypeDef GPIO_InitStructure;
    GPIO_InitStructure.GPIO_Pin = PWM1_GPIO_PIN | PWM2_GPIO_PIN; // 同时配置两路引脚
    GPIO_InitStructure.GPIO_Mode = GPIO_Mode_AF_PP;              // 复用推挽输出
    GPIO_InitStructure.GPIO_Speed = GPIO_Speed_50MHz;
    GPIO_Init(PWM1_GPIO_PORT, &GPIO_InitStructure);
    
    // 3. 配置定时器3基本时基参数
    TIM_TimeBaseInitTypeDef TIM_TimeBaseStructure;
    TIM_TimeBaseStructure.TIM_Period = PWM_ARR_VALUE;    // 自动重装载值
    TIM_TimeBaseStructure.TIM_Prescaler = PWM_PSC_VALUE;  // 预分频系数
    TIM_TimeBaseStructure.TIM_ClockDivision = TIM_CKD_DIV1;
    TIM_TimeBaseStructure.TIM_CounterMode = TIM_CounterMode_Up;
    TIM_TimeBaseInit(PWM1_TIMER, &TIM_TimeBaseStructure);
    
    // 4. 配置CH1（PA6）PWM输出模式
    TIM_OCInitTypeDef TIM_OCInitStructure;
    TIM_OCInitStructure.TIM_OCMode = TIM_OCMode_PWM1;            // PWM模式1
    TIM_OCInitStructure.TIM_OutputState = TIM_OutputState_Enable;// 使能输出
    TIM_OCInitStructure.TIM_OCPolarity = TIM_OCPolarity_High;    // 高电平有效
    TIM_OCInitStructure.TIM_Pulse = 0;                           // 初始占空比0
    TIM_OC1Init(PWM1_TIMER, &TIM_OCInitStructure);               // 配置CH1
    
    // 5. 配置CH2（PA7）PWM输出模式（参数与CH1一致，仅初始化函数不同）
    TIM_OC2Init(PWM1_TIMER, &TIM_OCInitStructure);               // 配置CH2
    
    // 6. 使能预装载及定时器
    TIM_OC1PreloadConfig(PWM1_TIMER, TIM_OCPreload_Enable); // CH1预装载使能
    TIM_OC2PreloadConfig(PWM1_TIMER, TIM_OCPreload_Enable); // CH2预装载使能
    TIM_ARRPreloadConfig(PWM1_TIMER, ENABLE);               // ARR预装载使能
    TIM_Cmd(PWM1_TIMER, ENABLE);                            // 启动定时器3
}

/**
 * @brief  设置第一路PWM占空比（PA6/TIM3_CH1）
 * @param  duty: 占空比（0~999，对应0%~100%）
 * @retval 无
 */
void PWM_SetDuty_Ch1(uint16_t duty)
{
    if(duty > PWM_ARR_VALUE) duty = PWM_ARR_VALUE;
    TIM_SetCompare1(PWM1_TIMER, duty); // 标准库正确函数：TIM_SetCompare1
}

/**
 * @brief  设置第二路PWM占空比（PA7/TIM3_CH2）
 * @param  duty: 占空比（0~999，对应0%~100%）
 * @retval 无
 */
void PWM_SetDuty_Ch2(uint16_t duty)
{
    if(duty > PWM_ARR_VALUE) duty = PWM_ARR_VALUE;
    TIM_SetCompare2(PWM1_TIMER, duty); // 标准库正确函数：TIM_SetCompare2
}
