#ifndef __OLED_H
#define __OLED_H

extern const uint8_t openlightData[] ;
extern const uint8_t closelightData[];
extern const uint8_t houseData[1024];
extern const uint8_t zh32x32[][132];
extern const uint8_t jj32x32[][132];

void OLED_Init(void);
void OLED_Clear(void);
void OLED_I2C_Start(void);
void OLED_I2C_Stop(void);
void OLED_I2C_SendByte(uint8_t Byte);
void OLED_WriteCommand(uint8_t Command);
void OLED_ShowImage(uint8_t Y, uint8_t X, uint8_t Width, uint8_t Height, const uint8_t *ImageData);
void OLED_ShowChinese32x32(uint8_t StartPage, uint8_t StartCol, uint8_t Index);
void OLED_ShowChar(uint8_t Line, uint8_t Column, char Char);
void OLED_ShowString(uint8_t Line, uint8_t Column, char *String);
void OLED_ShowNum(uint8_t Line, uint8_t Column, uint32_t Number, uint8_t Length);
void OLED_ShowSignedNum(uint8_t Line, uint8_t Column, int32_t Number, uint8_t Length);
void OLED_ShowHexNum(uint8_t Line, uint8_t Column, uint32_t Number, uint8_t Length);
void OLED_ShowBinNum(uint8_t Line, uint8_t Column, uint32_t Number, uint8_t Length);
uint8_t OLED_R_SDA(void);

#define OLED_W_SCL(x)		GPIO_WriteBit(GPIOB, GPIO_Pin_8, (BitAction)(x))
#define OLED_W_SDA(x)		GPIO_WriteBit(GPIOB, GPIO_Pin_9, (BitAction)(x))

#endif
