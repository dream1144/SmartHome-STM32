#include "stm32f10x.h"
#include "oled.h"
#include "led.h"
#include "key.h"
#include "voice.h"
#include "ad.h"
#include "aht20.h"
#include "PWM.h"
#include "delay.h"
#include "rgb.h"
#include "usart.h"
#include "beep.h"

float humi, temp,	smog,	light;  //定义传感器获取的值
char message[50];            //串口传输数组备用
int ledpl = 0;
uint8_t voice[30];           //语音模块传输数组备用，前5个用于接受，后面变为要发送的数据
uint8_t KeyNum;			        //定义用于接收按键键码的变量
uint8_t Uart_led;

//声明子函数方便调用
void show_data(void);      
void voice_send(void);
void System_Clock_Config_72MHz(void);
void breathe(void);




int main(void)
{
	System_Clock_Config_72MHz();
	
	/*模块初始化*/
	Delay_ms(20);
	OLED_Init();		//OLED初始化
	LED_Init();		    //LED初始化
	AD_Init();       //ad初始化
	AHT20_Init();    //ah20初始化
	Key_Init();			//按键初始化
  uart_Init();
	Beep_Init();
  PWM_Double_Init();
  RGB_LED_Init();
	Voice_Init();		//语音模块串口初始化
  Delay_ms(500);

	  OLED_ShowImage(0, 0, 64, 64, houseData);
   // 2. 右半屏上半部分（64~127列，0~3页）显示“智能”
  OLED_ShowChinese32x32(0, 64, 0);  // 64列显示“智”（索引0）
  OLED_ShowChinese32x32(0, 96, 1);  // 96列显示“能”（索引1）
    
   // 3. 右半屏下半部分（64~127列，4~7页）显示“家居”
  OLED_ShowChinese32x32(4, 64, 2);  // 64列显示“家”（索引2）
  OLED_ShowChinese32x32(4, 96, 3);  // 96列显示“居”（索引3）
	
	Delay_s(1);
	OLED_Clear();
	while (1)
	{	
		// 先获取各种数据
		AHT20_ReadData();		//获取温湿度
		humi	=	AHT20_Data.humidity;
		temp	=	AHT20_Data.temperature;
		smog	=	MQ7_GetData_PPM();          //获取烟雾浓度
		light	=	AD_GetValue(ADC_Channel_0);						//获取光照强度
		KeyNum	=	Key_GetNum();					//获取按键值
		
		//oled显示数据
		show_data();
		
		//给语音模块传数据
	  voice_send();
		
		//给WiFi传数据
	  Uart_Send_Temp(voice+10);		//串口发送数据包temp
		Uart_Send_hunidity(voice+20);//串口发送数据包humi
		Uart_led = !GPIO_ReadOutputDataBit(GPIOB, GPIO_Pin_1);
	  Uart_Send_led(Uart_led);//串口发送数据包led状态

	
		
		//开始逻辑判断处理驱动，优先级暂定
		if (Serial_GetRxFlag() == 1){	//如果接收到数据包
			Voice_Contr_LED();
				}

			//开始逻辑判断处理驱动，优先级暂定
		if (Uart_GetRxFlag() == 1){	//如果接收到数据包
			Uart_Contr_LED();
				}
	
			
		//烟雾报警
		if ( smog >	5 )		
		{	
        PWM_SetDuty_Ch1(500);
        Beep_On();			
		}else{
			  PWM_SetDuty_Ch1(0);
        Beep_Off();				
				}
		
		//亮度调节
	  if(light < 500 ){
			PWM_SetDuty_Ch2(0);	
		}else if(light <1500 ){
			PWM_SetDuty_Ch2(150);
		}else{
			PWM_SetDuty_Ch2(900);
		}			 
				
		Delay_ms(1000);
	}
}

void show_data(void)
{
  // 显示湿度
	OLED_ShowString(1, 1, "Humi:");
	OLED_ShowNum(1, 6, (uint16_t)humi, 2);
	OLED_ShowChar(1, 8, '.');
	OLED_ShowNum(1, 9, (uint16_t)(humi*10)%10, 1);
	OLED_ShowString(1, 10, "%");

	// 显示温度
	OLED_ShowString(2, 1, "Temp:");
	OLED_ShowNum(2, 6, (uint16_t)temp, 2);
	OLED_ShowChar(2, 8, '.');
	OLED_ShowNum(2, 9, (uint16_t)(temp*10)%10, 1);
	OLED_ShowString(2, 10, "C");
	
	//显示一氧化碳浓度和光照强度
	OLED_ShowString(3, 1, "smog:");
	OLED_ShowNum(3, 6, (uint16_t)smog, 2);
	OLED_ShowChar(3, 8, '.');
	OLED_ShowNum(3, 9, (uint16_t)(smog*10)%10, 1);
  OLED_ShowString(3, 10, "PPM");	
	OLED_ShowString(4, 1, "light:");
	OLED_ShowNum(4, 7, (uint16_t)light, 4);	
	
}
void voice_send(void)
{
		// 数据处理
    // 步骤1：提取float的整数部分
    int32_t int_smog = (int32_t)smog; // 截断小数，得到32位整数
	  int32_t int_temp = (int32_t)temp; // 截断小数，得到32位整数
	  int32_t int_humi = (int32_t)humi; // 截断小数，得到32位整数
    uint8_t *int_byte_ptr1 = (uint8_t *)&int_smog; // 按字节访问整数
	  uint8_t *int_byte_ptr2 = (uint8_t *)&int_temp; // 按字节访问整数
	  uint8_t *int_byte_ptr3 = (uint8_t *)&int_humi; // 按字节访问整数

    // 步骤2：按小端模式（低位字节在前）存入uint8数组（常用硬件存储模式）
    for (uint8_t i = 0; i < 4; i++)
    {
        voice[i] = int_byte_ptr1[i];
			  voice[i+10] = int_byte_ptr2[i];
			  voice[i+20] = int_byte_ptr3[i];
    }

		Voice_Send_Smog(voice);		//串口发送数据包somg
		Voice_Send_Temp(voice+10);		//串口发送数据包temp
		Voice_Send_hunidity(voice+20);//串口发送数据包humi
}

void System_Clock_Config_72MHz(void)
{
	// 1. 使能外部高速时钟（HSE），并等待时钟稳定
	RCC_HSEConfig(RCC_HSE_ON);
	while (RCC_GetFlagStatus(RCC_FLAG_HSERDY) == RESET); // 等待HSE就绪
	
	// 2. 配置FLASH预取指缓存，适应72MHz主频（必须配置，否则程序运行异常）
	FLASH_PrefetchBufferCmd(FLASH_PrefetchBuffer_Enable);
	FLASH_SetLatency(FLASH_Latency_2); // 配置FLASH等待周期为2个时钟周期
	
	// 3. 配置AHB总线、APB1总线、APB2总线分频
	RCC_HCLKConfig(RCC_SYSCLK_Div1);    // AHB总线分频 = 1（HCLK = 72MHz）
	RCC_PCLK1Config(RCC_HCLK_Div2);     // APB1总线分频 = 2（PCLK1 = 36MHz，最大支持36MHz）
	RCC_PCLK2Config(RCC_HCLK_Div1);     // APB2总线分频 = 1（PCLK2 = 72MHz）
	
	// 4. 配置PLL时钟源和倍频系数（HSE作为PLL源，倍频9倍：8MHz * 9 = 72MHz）
	RCC_PLLConfig(RCC_PLLSource_HSE_Div1, RCC_PLLMul_9);
	
	// 5. 使能PLL，并等待PLL稳定
	RCC_PLLCmd(ENABLE);
	while (RCC_GetFlagStatus(RCC_FLAG_PLLRDY) == RESET); // 等待PLL就绪
	
	// 6. 将PLL输出作为系统时钟（SYSCLK = 72MHz）
	RCC_SYSCLKConfig(RCC_SYSCLKSource_PLLCLK);
	
	// 7. 等待系统时钟切换完成
	while (RCC_GetSYSCLKSource() != 0x08); // 0x08表示SYSCLK来源于PLL
}
