#ifndef __PWM_H
#define __PWM_H

#define PWM_ARR_VALUE 999

void PWM_Double_Init(void);
void PWM_SetDuty_Ch1(uint16_t duty);
void PWM_SetDuty_Ch2(uint16_t duty);

#endif
