/****************************物联网应用系统—STM32+ESP8266_AT-Onenet云远程控制***********************************
功    能：物联网应用系统—STM32+ESP8266_AT-Onenet云远程控制
          上电后，系统开始初始化ESP8266,OLED显示初始化步骤；
					然后，OLED显示温度湿度，LED灯的开关信息；
					当手机端微信小程序APP或网页端点击开灯、关灯按钮时，开发板上的LED灯动作，OLED屏同时显示开关状态
					当使能调试信息输出时，串行口1显示信息
					同时Onenet云平台物模型数据同步更新
硬件资源：STM32F103核心板
          WIFI模块
					STLINK
					DHT11温湿度传感器
					OLED屏-I2C总线
					按键与蜂鸣器
软件资源：USART1
					USART2
					TIMER2
接    线：（1）电脑通过USB线，开发板板载USB转口芯片CH340C,接在单片机串口1上；
	        （2）WIFI模块插在开发板的接口上，内部接单片机的串行口2.
          （3）DHT11模块插到开发板H1接口
          （4）OLED屏插到开发板H7接口				 
注  意：APP采用uniapp开发，可输出微信小程序、网页控制、安卓手机APP
       
 *************************************************************************************************************/ 

//单片机头文件
#include "stm32f10x.h"

//硬件驱动
#include "delay.h"
#include "usart.h"
#include "beep.h"
#include "oled.h"
#include "SERIAL.h"
#include "key.h"
#include "led.h"
//网络协议层
#include "onenet.h"
//网络设备
#include "esp8266.h"
//C库
#include <string.h>
#include "stdio.h"


/*
************************************************************
*	函数名称：	Hardware_Init
*
*	函数功能：	硬件初始化
*
*	入口参数：	无
*
*	返回参数：	无
*
*	说明：		初始化单片机功能以及外接设备
************************************************************
*/
void Hardware_Init(void)
{
	
	NVIC_PriorityGroupConfig(NVIC_PriorityGroup_2);	//中断控制器分组设置
	delay_Init();																		//systick初始化	
	Usart1_Init(115200);														//串口1，打印信息用	
	Usart2_Init(115200);														//串口2，驱动ESP8266用
  Serial_Init();					//DHT11初始化
	OLED_Init();					//OLED初始化
	key_Init();						//key初始化
	Led_Init();						//LED初始化
	
	OLED_CLS();
	OLED_ShowStr(0,0,(uint8_t *)"Iot Onenet test ",2);
  UsartPrintf(USART_DEBUG, " Hardware init OK\r\n");	
}

/*
************************************************************
*	函数名称：	main
*
*	函数功能：	
*
*	入口参数：	无
*
*	返回参数：	0
*
*	说明：		
************************************************************
*/
unsigned char index_led;
int main(void)
{
	
	unsigned short timeCount = 0;	//发送间隔变量
	
	unsigned char *dataPtr = NULL;
	char buf[20];
	char oled_ledsta[20];
	
	Hardware_Init();				//初始化外围硬件	
	ESP8266_Init();					//初始化ESP8266	
	while(OneNet_DevLink())			//接入OneNET
		delayms(500);	
	OLED_ShowStr(0,6,(uint8_t *)"LED:OFF ",2);
	Beep_Set(BEEP_ON);				//鸣叫提示接入成功
	delayms(250);
	Beep_Set(BEEP_OFF);
	OneNET_Subscribe();
	while(1)
	{	
		if(key_num ==0x01)										//当KEY1按下时
		{
				if(led_status.Led4Sta == LED_ON){  //原来亮					  
					  led_status.Led4Sta = LED_OFF;
					  OLED_ShowStr(0,6,(uint8_t *)"LED:OFF ",2);
				}
				else{																//原来灭
						led_status.Led4Sta = LED_ON;
						OLED_ShowStr(0,6,(uint8_t *)"LED:ON  ",2);
				}
				key_num = 0;		
		}
		if(index_led == 1)					//LED灯轮询时间到
		{
				index_led = 0;
			  Led4_Set(led_status.Led4Sta);
			  led_status.Led4Sta = SER_Data.led;
			  memset(oled_ledsta, 0, sizeof(oled_ledsta));  // 清空缓冲区，避免脏数据干扰
        snprintf(oled_ledsta, sizeof(oled_ledsta), "LED:%s", SER_Data.led ? "ON ":"OFF");
        OLED_ShowStr(0,6,(uint8_t *)oled_ledsta,2);				
		}
		if(++timeCount >= 100)									//发送间隔5s
		{
			sprintf(buf,"Tem:%d  Hum:%d",SER_Data.temperature,SER_Data.humidity);
			OLED_ShowStr(0,4,(uint8_t *)buf,2);
			UsartPrintf(USART_DEBUG, "OneNet_SendData\r\n");
			OneNet_SendData();									//发送数据
			
			timeCount = 0;
			ESP8266_Clear();
		}
		
		dataPtr = ESP8266_GetIPD(0);					//获取平台返回的数据
		if(dataPtr != NULL)
			OneNet_RevPro(dataPtr);							//解析数据
		
		delayms(10);	 
	}

}
