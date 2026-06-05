#include "beep.h"
#include "delay.h"  // 需要包含延时函数头文件

// 蜂鸣器引脚定义
#define BEEP_PORT    GPIOB
#define BEEP_PIN     GPIO_Pin_3

/*
************************************************************
*	函数名称：	Beep_Init
*
*	函数功能：	蜂鸣器初始化
*
*	入口参数：	无
*
*	返回参数：	无
*
*	说明：		使用PB3，需要禁用JTAG功能
************************************************************
*/
void Beep_Init(void)
{
    GPIO_InitTypeDef GPIO_InitStructure;
    
    // 使能GPIOB时钟
    RCC_APB2PeriphClockCmd(RCC_APB2Periph_GPIOB, ENABLE);
    
    // 使能AFIO时钟，用于重映射
    RCC_APB2PeriphClockCmd(RCC_APB2Periph_AFIO, ENABLE);
    
    // 禁用JTAG功能，释放PB3(JTDO)作为普通IO
    GPIO_PinRemapConfig(GPIO_Remap_SWJ_JTAGDisable, ENABLE);
    
    // 配置PB3为推挽输出，50MHz
    GPIO_InitStructure.GPIO_Pin = BEEP_PIN;
    GPIO_InitStructure.GPIO_Mode = GPIO_Mode_Out_PP;      // 推挽输出
    GPIO_InitStructure.GPIO_Speed = GPIO_Speed_50MHz;
    GPIO_Init(BEEP_PORT, &GPIO_InitStructure);
    
    // 初始状态：关闭蜂鸣器（输出高电平）
    GPIO_SetBits(BEEP_PORT, BEEP_PIN);
}

/*
************************************************************
*	函数名称：	Beep_On
*
*	函数功能：	打开蜂鸣器
*
*	入口参数：	无
*
*	返回参数：	无
*
*	说明：		低电平驱动，输出低电平
************************************************************
*/
void Beep_On(void)
{
    GPIO_ResetBits(BEEP_PORT, BEEP_PIN);  // 输出低电平，蜂鸣器响
}

/*
************************************************************
*	函数名称：	Beep_Off
*
*	函数功能：	关闭蜂鸣器
*
*	入口参数：	无
*
*	返回参数：	无
*
*	说明：		输出高电平，关闭蜂鸣器
************************************************************
*/
void Beep_Off(void)
{
    GPIO_SetBits(BEEP_PORT, BEEP_PIN);    // 输出高电平，蜂鸣器停止
}
