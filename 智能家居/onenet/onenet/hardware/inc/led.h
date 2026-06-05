#ifndef _LED_H_
#define _LED_H_





typedef struct
{

	_Bool Led4Sta;
	_Bool Led5Sta;
	_Bool Led6Sta;
	_Bool Led7Sta;

} LED_STATUS;

extern LED_STATUS led_status;  //从其它模块引入led status


typedef enum
{

	LED_OFF = 0,               //led关
	LED_ON                     //led开

} LED_ENUM;


void Led_Init(void);          //led初始化

void Led4_Set(LED_ENUM status);   //led4设置

void Led5_Set(LED_ENUM status);   //led5设置

void Led6_Set(LED_ENUM status);   //led6设置

void Led7_Set(LED_ENUM status);   //led7设置


#endif
