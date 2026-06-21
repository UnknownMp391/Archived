#include "include.h"
#include <stdio.h>

void delay_us(uint16_t us) {
    while (us--) {
        __asm__("nop");__asm__("nop");__asm__("nop");__asm__("nop");
    }
}

uint16_t Measure_Distance(void) {
    uint16_t time = 0;
    GPIO_resetBitValue(GPIO1,PIN0);  // 确保低电平开始
    delay_us(2);  // 等待2微秒
    GPIO_setBitValue(GPIO1,PIN0);   // 发射10微秒高电平
    delay_us(10);
    GPIO_resetBitValue(GPIO1,PIN0); // 拉低结束
    while (!GPIO_getBitValue(GPIO1,PIN1));  // 等待ECHO拉高
	TIM_cmd(TIM1, DISABLE);
    TIM_setValue(TIM1, 0);  // 清零计数器
    TIM_cmd(TIM1, ENABLE);  // 开始计时
    while (GPIO_getBitValue(GPIO1,PIN1));
    TIM_cmd(TIM1, DISABLE);
    time = TIM_getValue(TIM1);
    return time;
}

uint16_t translate(float x){;
	float y;
	y = ((((x / 58) - 7) / 2) + 5) * 10;
	return (uint16_t)y;
}

char __xdata temp_string[64];
uint16_t dis,ldis;

void setup(void) {
	UART_init(38400);
	UART_sendString("Test\n");
    TIM_configTypeDef __xdata timerConfig;
    timerConfig.function = TIM_function_tim;
    timerConfig.interruptState = DISABLE;  // 禁用中断
    timerConfig.mode = TIM_mode_1;
    TIM_config(TIM1, &timerConfig);
}

void loop(void) {
	dis = translate((float)Measure_Distance());
	if (ldis != dis) {
		sprintf(temp_string,"UART: %d\n",dis);
		UART_sendString(temp_string);
	}
	ldis = dis;
	sleep(10);
}
