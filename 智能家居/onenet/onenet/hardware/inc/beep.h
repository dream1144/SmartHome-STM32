#ifndef _BEEP_H_  //定义蜂鸣器模块
#define _BEEP_H_





typedef struct
{

	_Bool Beep_Status;  //设置布尔类型

} BEEP_INFO;

#define BEEP_ON		1   //蜂鸣器开启

#define BEEP_OFF	0   //蜂鸣器关闭

extern BEEP_INFO beep_info;  //从其它模块引入


void Beep_Init(void);  //初始化

void Beep_Set(_Bool status);  //控制蜂鸣器的状态


#endif
