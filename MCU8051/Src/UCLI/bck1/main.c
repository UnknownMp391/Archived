#include "include.h"
#include <stdio.h>

void delay_us(uint16_t us) {
    while (us--) {
        __asm__("nop");
        __asm__("nop");
    }
}

void print_u16(char *name,uint16_t value){
	char __xdata temp_string[6];
	UART_sendString(name);
	sprintf(temp_string,"%d",value);
	UART_sendString(temp_string);
	UART_sendByte('\n');
}

uint16_t zero,timer;

float __xdata a,b,c;

void setup(void) {
	UART_init(38400);
	UART_sendString("Test\n");
    TIM_configTypeDef __xdata timerConfig;
    timerConfig.function = TIM_function_tim;
    timerConfig.interruptState = DISABLE;  // 禁用中断
    timerConfig.mode = TIM_mode_1;
    TIM_config(TIM1, &timerConfig);
	TIM_cmd(TIM1, DISABLE);
    TIM_setValue(TIM1, 0);
    TIM_cmd(TIM1, ENABLE);
    TIM_cmd(TIM1, DISABLE);
    zero = TIM_getValue(TIM1);
    a = 0;
    b = 0;
    a--;
    b-=3;
}

void loop(void) {
	TIM_setValue(TIM1, 0);
    TIM_cmd(TIM1, ENABLE);
    c = a / b;
    TIM_cmd(TIM1, DISABLE);
    timer = TIM_getValue(TIM1) - zero;
    print_u16("Timer: ",timer);
	sleep(100);
}
