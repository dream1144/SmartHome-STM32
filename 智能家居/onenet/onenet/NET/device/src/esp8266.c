/**
	************************************************************
	************************************************************
	************************************************************
	*	文件名： 	esp8266.c
	*
	*	作者： 		张继瑞
	*
	*	日期： 		2017-05-08
	*
	*	版本： 		V1.0
	*
	*	说明： 		ESP8266的简单驱动
	*
	*	修改记录：	
	************************************************************
	************************************************************
	************************************************************
**/

//单片机头文件
#include "stm32f10x.h"

//网络设备驱动
#include "esp8266.h"

//硬件驱动
#include "delay.h"
#include "usart.h"

//C库
#include <string.h>
#include <stdio.h>
#include "oled.h"





unsigned char esp8266_buf[128];
unsigned short esp8266_cnt = 0, esp8266_cntPre = 0;// ESP8266 数据接收缓冲区
                                                  // 用于存储从 ESP8266 模块接收到的原始字节数据
                                                 // 数组大小为 128 字节，根据实际通信数据量可调整


//==========================================================
//	函数名称：	ESP8266_Clear
//
//	函数功能：	清空缓存
//
//	入口参数：	无
//
//	返回参数：	无
//
//	说明：		
//==========================================================
void ESP8266_Clear(void)
{

	memset(esp8266_buf, 0, sizeof(esp8266_buf));// 使用memset函数将缓冲区全部填充为0
                                                // 参数1: esp8266_buf - 要清零的缓冲区起始地址
                                                // 参数2: 0 - 要设置的字节值（0表示清零）
                                                // 参数3: sizeof(esp8266_buf) - 缓冲区的大小（字节数）
	esp8266_cnt = 0;                            // 将数据计数器清零
                                                // 表示当前缓冲区中没有有效数据

}

//==========================================================
//	函数名称：	ESP8266_WaitRecive
//
//	函数功能：	等待接收完成
//
//	入口参数：	无
//
//	返回参数：	REV_OK-接收完成		REV_WAIT-接收超时未完成
//
//	说明：		循环调用检测是否接收完成
//==========================================================
_Bool ESP8266_WaitRecive(void)
{

	if(esp8266_cnt == 0) 							//如果接收计数为0 则说明没有处于接收数据中，所以直接跳出，结束函数
		return REV_WAIT;
		
	if(esp8266_cnt == esp8266_cntPre)				//如果上一次的值和这次相同，则说明接收完毕
	{
		esp8266_cnt = 0;							//清0接收计数
			
		return REV_OK;								//返回接收完成标志
	}
		
	esp8266_cntPre = esp8266_cnt;					//置为相同
	
	return REV_WAIT;								//返回接收未完成标志

}

//==========================================================
//	函数名称：	ESP8266_SendCmd
//
//	函数功能：	发送命令
//
//	入口参数：	cmd：命令
//				res：需要检查的返回指令
//
//	返回参数：	0-成功	1-失败
//
//	说明：		
//==========================================================
_Bool ESP8266_SendCmd(char *cmd, char *res)
{
	
	unsigned char timeOut = 200;            // 超时计数器，初始值200，每循环一次递减，每次循环等待10ms
                                           // 总超时时间 = 200 * 10ms = 2秒

	Usart_SendString(USART2, (unsigned char *)cmd, strlen((const char *)cmd));          // 通过USART2发送AT指令到ESP8266模块
                                                                                       // 参数1: USART2 - 串口编号
                                                                                      // 参数2: cmd - 要发送的指令字符串
                                                                                     // 参数3: 指令字符串长度
	
	while(timeOut--)
	{
		if(ESP8266_WaitRecive() == REV_OK)							//如果收到数据
		{
			if(strstr((const char *)esp8266_buf, res) != NULL)		//如果检索到关键词
			{
				ESP8266_Clear();									//清空缓存
				
				return 0;
			}
		}
		
		delayms(10);
	}
	
	return 1;

}

//==========================================================
//	函数名称：	ESP8266_SendData
//
//	函数功能：	发送数据
//
//	入口参数：	data：数据
//				len：长度
//
//	返回参数：	无
//
//	说明：		
//==========================================================
void ESP8266_SendData(unsigned char *data, unsigned short len)
{

	char cmdBuf[32];
	
	ESP8266_Clear();								//清空接收缓存
	sprintf(cmdBuf, "AT+CIPSEND=%d\r\n", len);		//发送命令
	if(!ESP8266_SendCmd(cmdBuf, ">"))				//收到‘>’时可以发送数据
	{
		Usart_SendString(USART2, data, len);		//发送设备连接请求数据
	}

}

//==========================================================
//	函数名称：	ESP8266_GetIPD
//
//	函数功能：	获取平台返回的数据
//
//	入口参数：	等待的时间(乘以10ms)
//
//	返回参数：	平台返回的原始数据
//
//	说明：		不同网络设备返回的格式不同，需要去调试
//				如ESP8266的返回格式为	"+IPD,x:yyy"	x代表数据长度，yyy是数据内容
//==========================================================
unsigned char *ESP8266_GetIPD(unsigned short timeOut)  //
{

	char *ptrIPD = NULL;   //// 定义指针用于搜索IPD数据头
	
	do
	{
		if(ESP8266_WaitRecive() == REV_OK)								//如果接收完成
		{                                                               // "+IPD"是ESP8266网络数据的标识头，如：+IPD,5:hello
			ptrIPD = strstr((char *)esp8266_buf, "IPD,");				//搜索“IPD”头
			if(ptrIPD == NULL)											//如果没找到，可能是IPD头的延迟，还是需要等待一会，但不会超过设定的时间
			{
				//UsartPrintf(USART_DEBUG, "\"IPD\" not found\r\n");
			}
			else
			{
				ptrIPD = strchr(ptrIPD, ':');							//找到':'
				if(ptrIPD != NULL)                                      // 指针移动到冒号后面，指向实际数据区
				{
					ptrIPD++;
					return (unsigned char *)(ptrIPD);                   //返回数据区指针
				}
				else
					return NULL;                                        //返回空指针表示数据格式错误
				
			}
		}
		
		delayms(5);													//延时等待
	} while(timeOut--);
	
	return NULL;														//超时还未找到，返回空指针

}

//==========================================================
//	函数名称：	ESP8266_Init
//
//	函数功能：	初始化ESP8266
//
//	入口参数：	无
//
//	返回参数：	无
//
//	说明：		
//==========================================================
void ESP8266_Init(void)
{	
	ESP8266_Clear();                                   //1. 清空ESP8266接收缓冲区，确保从干净状态开始
	
	UsartPrintf(USART_DEBUG, "1. AT\r\n");
	OLED_ShowStr(0,2,(uint8_t *)"1. AT        ",2);    // 循环发送"AT\r\n"指令，直到收到"OK"响应
	while(ESP8266_SendCmd("AT\r\n", "OK"))
		delayms(500);
	
	UsartPrintf(USART_DEBUG, "2. AT+RST\r\n");        // 发送重启指令，等待模块返回"OK"
	OLED_ShowStr(0,2,(uint8_t *)"2. AT+RST      ",2);
	while(ESP8266_SendCmd("AT+RST\r\n", "OK"))
		delayms(500);
	
	UsartPrintf(USART_DEBUG, "3. CWMODE\r\n");         // AT+CWMODE=1 设置为STA模式
                                                      // 模式1: Station模式（客户端，连接路由器）
                                                     // 模式2: AP模式（热点，其他设备可连接）
                                                    // 模式3: STA+AP模式（两种模式同时工作）
	OLED_ShowStr(0,2,(uint8_t *)"3. CWMODE    ",2);
	while(ESP8266_SendCmd("AT+CWMODE=1\r\n", "OK"))
		delayms(500);
	
	UsartPrintf(USART_DEBUG, "4. AT+CWDHCP\r\n");// AT+CWDHCP=1,1 启用STA模式的DHCP
                                                // 参数1: 1表示开启（0表示关闭）
                                               // 参数2: 1表示STA模式（2表示AP模式，3表示两者）
	                                          // 步骤4: 启用DHCP自动获取IP地址  
	OLED_ShowStr(0,2,(uint8_t *)"4. AT+CWDHCP     ",2);
	while(ESP8266_SendCmd("AT+CWDHCP=1,1\r\n", "OK"))
		delayms(500);
	
	UsartPrintf(USART_DEBUG, "5. CWJAP\r\n");                  // 步骤5: 连接到指定WiFi网络
	OLED_ShowStr(0,2,(uint8_t *)"5. CWJAP        ",2);        // ESP8266_WIFI_INFO 应包含WiFi连接指令，如："AT+CWJAP=\"SSID\",\"PASSWORD\"\r\n"
                                                             // 等待响应中包含"GOT IP"，表示已成功获取IP地址
	while(ESP8266_SendCmd(ESP8266_WIFI_INFO, "GOT IP"))
		delayms(500);
	
	UsartPrintf(USART_DEBUG, "6. CIPSTART\r\n");        // 步骤6: 连接到OneNet物联网平台
	OLED_ShowStr(0,2,(uint8_t *)"6. CIPSTART     ",2);       // ESP8266_ONENET_INFO 应包含OneNet连接指令
                                                            // 例如："AT+CIPSTART=\"TCP\",\"183.230.40.39\",80\r\n"
                                                           // 等待响应中包含"CONNECT"，表示TCP连接建立成功
	while(ESP8266_SendCmd(ESP8266_ONENET_INFO, "CONNECT"))
		delayms(500);
	
	UsartPrintf(USART_DEBUG, "7. ESP8266 Init OK\r\n");   // 步骤7: 初始化完成
	OLED_ShowStr(0,2,(uint8_t *)"ESP8266 Init OK ",2);    // 此处可以添加后续初始化操作，如设置传输模式等

}

//==========================================================
//	函数名称：	USART2_IRQHandler
//
//	函数功能：	串口2收发中断
//
//	入口参数：	无
//
//	返回参数：	无
//
//	说明：		
//==========================================================
void USART2_IRQHandler(void)
{

	if(USART_GetITStatus(USART2, USART_IT_RXNE) != RESET) //接收中断
	{
		if(esp8266_cnt >= sizeof(esp8266_buf))	esp8266_cnt = 0; //防止串口被刷爆
		esp8266_buf[esp8266_cnt++] = USART2->DR;
		
		USART_ClearFlag(USART2, USART_FLAG_RXNE);
	}

}
