#include "stm32f10x.h"                  // Device header
#include "delay.h"                      // 延时函数库
#include <math.h>

/************************ 原有ADC源代码（完全不变，复制粘贴你的原始代码） ************************/
/**
  * 函    数：AD初始化
  * 参    数：无
  * 返 回 值：无
  * 说    明：采集引脚改为PA0、PA1（原PA1、PA2），保持双通道灵活采集特性
  */
void AD_Init(void)
{
	/*开启时钟*/
	RCC_APB2PeriphClockCmd(RCC_APB2Periph_ADC1, ENABLE);	//开启ADC1的时钟
	RCC_APB2PeriphClockCmd(RCC_APB2Periph_GPIOA, ENABLE);	//开启GPIOA的时钟（无需修改，PA0仍属于GPIOA）
	
	/*设置ADC时钟*/
	RCC_ADCCLKConfig(RCC_PCLK2_Div6);						//选择时钟6分频，ADCCLK = 72MHz / 6 = 12MHz（无需修改）
	
	/*GPIO初始化*/
	GPIO_InitTypeDef GPIO_InitStructure;
	GPIO_InitStructure.GPIO_Mode = GPIO_Mode_AIN;
	GPIO_InitStructure.GPIO_Pin = GPIO_Pin_1 | GPIO_Pin_0;	// 修改：引脚从PA1|PA2 改为 PA1|PA0
	GPIO_InitStructure.GPIO_Speed = GPIO_Speed_50MHz;		// 模拟输入模式下速率配置不生效，保持原有值即可
	GPIO_Init(GPIOA, &GPIO_InitStructure);					//将PA1、PA0引脚初始化为模拟输入（同步修改注释）
	
	/*不在此处配置规则组序列，而是在每次AD转换前配置，这样可以灵活更改AD转换的通道（无需修改）*/
	
	/*ADC初始化*/
	ADC_InitTypeDef ADC_InitStructure;						//定义结构体变量
	ADC_InitStructure.ADC_Mode = ADC_Mode_Independent;		//模式，选择独立模式，即单独使用ADC1
	ADC_InitStructure.ADC_DataAlign = ADC_DataAlign_Right;	//数据对齐，选择右对齐
	ADC_InitStructure.ADC_ExternalTrigConv = ADC_ExternalTrigConv_None;	//外部触发，使用软件触发，不需要外部触发
	ADC_InitStructure.ADC_ContinuousConvMode = DISABLE;		//连续转换，失能，每转换一次规则组序列后停止
	ADC_InitStructure.ADC_ScanConvMode = DISABLE;			//扫描模式，失能，只转换规则组的序列1这一个位置
	ADC_InitStructure.ADC_NbrOfChannel = 1;					//通道数，为1，仅在扫描模式下，才需要指定大于1的数，在非扫描模式下，只能是1
	ADC_Init(ADC1, &ADC_InitStructure);						//将结构体变量交给ADC_Init，配置ADC1
	
	/*ADC使能*/
	ADC_Cmd(ADC1, ENABLE);									//使能ADC1，ADC开始运行
	
	/*ADC校准*/
	ADC_ResetCalibration(ADC1);								//固定流程，内部有电路会自动执行校准
	while (ADC_GetResetCalibrationStatus(ADC1) == SET);
	ADC_StartCalibration(ADC1);
	while (ADC_GetCalibrationStatus(ADC1) == SET);
}

/**
  * 函    数：获取AD转换的值
  * 参    数：ADC_Channel 指定AD转换的通道，范围：ADC_Channel_x，其中x可以是0/1
  * 返 回 值：AD转换的值，范围：0~4095
  */
uint16_t AD_GetValue(uint8_t ADC_Channel)
{
	ADC_RegularChannelConfig(ADC1, ADC_Channel, 1, ADC_SampleTime_55Cycles5);	//在每次转换前，根据函数形参灵活更改规则组的通道1
	ADC_SoftwareStartConvCmd(ADC1, ENABLE);					//软件触发AD转换一次
	while (ADC_GetFlagStatus(ADC1, ADC_FLAG_EOC) == RESET);	//等待EOC标志位，即等待AD转换结束
	return ADC_GetConversionValue(ADC1);					//读数据寄存器，得到AD转换的结果
}

// MQ7配置常量（局部定义，不侵入原有ADC代码）
#define MQ7_READ_TIMES      10      // 多次采样取平均，减少噪声
#define MQ7_VCC             5.0f    // 传感器供电电压（5V）
#define MQ7_ADC_RESOLUTION  4096.0f // 12位ADC分辨率（0~4095）
#define MQ7_RL_RATIO        0.5f    // 负载电阻配比系数（根据硬件电路调整）
#define MQ7_CHANNEL         ADC_Channel_1  // MQ7固定使用PA1，对应ADC通道1

uint16_t MQ7_ADC_Read(void)
{
	//设置指定ADC的规则组通道，采样时间
	return AD_GetValue(ADC_Channel_1);
}

uint16_t MQ7_GetData(void)
{
	uint32_t  tempData = 0;
	for (uint8_t i = 0; i < MQ7_READ_TIMES; i++)
	{
		tempData += MQ7_ADC_Read();
		Delay_ms(5);
	}

	tempData /= MQ7_READ_TIMES;
	return tempData;
}


float MQ7_GetData_PPM(void)
{
	float  tempData = 0;
	

	for (uint8_t i = 0; i < MQ7_READ_TIMES; i++)
	{
		tempData += MQ7_ADC_Read();
		Delay_ms(5);
	}
	tempData /= MQ7_READ_TIMES;
	
	float Vol = (tempData*5/4096);
	float RS = (5-Vol)/(Vol*0.5);
	float R0=6.64;
	
	float ppm = pow(11.5428*R0/RS, 0.6549f);
	
	return ppm;
}
