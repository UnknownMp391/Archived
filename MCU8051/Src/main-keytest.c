#include "include.h"
#include "lcd/lcd.h"
void setup(void){
	UART_configTypeDef uc;
	uc.baudrate		     = 57600;
	uc.baudGenerator	 = PERIPH_TIM_2;
	uc.interruptState	 = DISABLE;
	uc.interruptPriority = UTIL_interruptPriority_0;
	uc.mode			     = UART_mode_1;
	uc.multiBaudrate	 = ENABLE;
	uc.receiveState	     = ENABLE;
	UART_config(&uc);
	EPRM_init();
	LCD12864_Init_Basic();
}


void loop(void){
	/*LCD12864_PrintPage(
	"\xbb\xad\xc9\xc8\xb8\xfc\xd0\xc2!",
	"\xd0\xbb\xbe\xaf  \xc7\xf4\xbd\xfb  \xbb\xa8\xc9\xd9",
	"\xbb\xa5\xc1\xc3",
	"");*/
	LCD_Clear();
	LCD_SetWin(0,0);
	LCD_Print("\xbb\xad\xc9\xc8\xb8\xfc\xd0\xc2!");
	sleep(1500);
	LCD_SetWin(0,1);
	LCD_Print("\xd0\xbb\xbe\xaf");
	sleep(1000);
	LCD_SetWin(3,1);
	LCD_Print("\xc7\xf4\xbd\xfb");
	sleep(1000);
	LCD_SetWin(6,1);
	LCD_Print("\xbb\xa8\xc9\xd9");
	sleep(1000);
	LCD_SetWin(0,2);
	LCD_Print("\xbb\xa5\xc1\xc3");
	sleep(2000);
	LCD_SetWin(0,3);
	for(byte i=0;i<3;i++){
		LCD_Print("\xb8\xfc");
		sleep(800);
	}
	LCD_Print("!");
	sleep(2500);
}

