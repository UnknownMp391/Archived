#include "include.h"
#include "lcd/lcd.h"
#include <stdio.h>
#include <string.h>
#include "printf_lcd.h"

// 背光参数
#define BLK_ON GPIO_resetBitValue(GPIO3, PIN2)  // 开启背光
#define BLK_OFF GPIO_setBitValue(GPIO3, PIN2)   // 关闭背光
#define BLK_TIMEOUT 8

#define SEC_TIMEOUT 30
#define TIM1_TIMEOUT 4096

// 时间定义
#define TIME_HOUR 24
#define TIME_MINUTE 60
#define TIME_SECOND 60

// 按键状态读取
#define GET_KEY_C !(key_port&0b00000001)
#define GET_KEY_R !(key_port&0b00000010)
#define GET_KEY_L !(key_port&0b00000100)
#define GET_KEY_U !(key_port&0b00001000)
#define GET_KEY_D !(key_port&0b00010000)

// 模式
#define MODE_MAIN 0
#define MODE_SET_HOU 1
#define MODE_SET_MIN 2
#define MODE_SET_SEC 3
#define MODE_FASTBOOT 200

//
#define STARTUP_BITMAP 0x1000

__bit key_c = 0, key_l = 0, key_r = 0, key_u = 0, key_d = 0;
__bit lkey_c = 0, lkey_l = 0, lkey_r = 0, lkey_u = 0, lkey_d = 0;
unsigned int __xdata tim1_timeout = TIM1_TIMEOUT;
unsigned char __xdata blk_cnt = 0, blk_max = BLK_TIMEOUT, tim1_cnt = 0, tim1_max = SEC_TIMEOUT;
unsigned long long int __xdata sys_time = 0, sys_second = 0;
byte __xdata time_hour = 0, time_minute = 0, time_second = 0;
byte __xdata key_port = 0xff;
__bit flag_beat = 0, flag_second = 0, blk_on = 0;
byte key_mode = 0, key_lmode = 0;
// 函数声明
void on_key(void);
void off_key(void);
void on_key_c(void);
void off_key_c(void);
void on_key_l(void);
void off_key_l(void);
void on_key_r(void);
void off_key_r(void);
void on_key_u(void);
void off_key_u(void);
void on_key_d(void);
void off_key_d(void);
void trig_blk(void);
void tim0_tsr(void);
void switch_mode(byte target);
// 更新按键状态
void update_key(void) {
	key_port = GPIO_getPortValue(GPIO0);
	
	key_c = GET_KEY_C;
	if (lkey_c) {
		if (!key_c) {
			lkey_c = 0;
			off_key();
			off_key_c();
		}
	}else{
    	if (key_c) {
    		lkey_c = 1;
    		on_key();
        	on_key_c();
        }
    }

	key_l = GET_KEY_L;
	if (lkey_l) {
		if (!key_l) {
			lkey_l = 0;
			off_key();
			off_key_l();
		}
	}else{
    	if (key_l) {
    		lkey_l = 1;
    		on_key();
        	on_key_l();
        }
    }

	key_r = GET_KEY_R;
	if (lkey_r) {
		if (!key_r) {
			lkey_r = 0;
			off_key();
			off_key_r();
		}
	}else{
    	if (key_r) {
    		lkey_r = 1;
    		on_key();
        	on_key_r();
        }
    }

	key_u = GET_KEY_U;
	if (lkey_u) {
		if (!key_u) {
			lkey_u = 0;
			off_key();
			off_key_u();
		}
	}else{
    	if (key_u) {
    		lkey_u = 1;
    		on_key();
        	on_key_u();
        }
    }

	key_d = GET_KEY_D;
	if (lkey_d) {
		if (!key_d) {
			lkey_d = 0;
			off_key();
			off_key_d();
		}
	}else{
    	if (key_d) {
    		lkey_d = 1;
    		on_key();
        	on_key_d();
        }
    }
}

// 通用按键按下处理函数
void on_key(void) {
    trig_blk();  // 触发背光
}

// 各按键按下时的处理函数
void on_key_c(void) { }

void on_key_l(void) {
	switch (key_mode) {
		case MODE_SET_HOU: {
			if (time_hour == 0) {
				time_hour = TIME_HOUR - 1;
			} else {
				time_hour--;
			}
			LCD_SetWin(2, 1);
    		printf_small("%d:%d:%d ", time_hour, time_minute, time_second);
			break;
		}
		case MODE_SET_MIN: {
			if (time_minute == 0) {
				time_minute = TIME_MINUTE - 1;
			} else {
				time_minute--;
			}
			LCD_SetWin(2, 1);
    		printf_small("%d:%d:%d ", time_hour, time_minute, time_second);
			break;
		}
		case MODE_SET_SEC: {
			if (time_second == 0) {
				time_second = TIME_SECOND - 1;
			} else {
				time_second--;
			}
			LCD_SetWin(2, 1);
    		printf_small("%d:%d:%d ", time_hour, time_minute, time_second);
			break;
		}
	}
}

void on_key_r(void) {
	switch (key_mode) {
		case MODE_SET_HOU: {
			if (time_hour >= TIME_HOUR) {
				time_hour = 0;
			} else {
				time_hour++;
			}
			LCD_SetWin(2, 1);
    		printf_small("%d:%d:%d ", time_hour, time_minute, time_second);
			break;
		}
		case MODE_SET_MIN: {
			if (time_minute >= TIME_MINUTE) {
				time_minute = 0;
			} else {
				time_minute++;
			}
			LCD_SetWin(2, 1);
    		printf_small("%d:%d:%d ", time_hour, time_minute, time_second);
			break;
		}
		case MODE_SET_SEC: {
			if (time_second >= TIME_SECOND) {
				time_second = 0;
			} else {
				time_second++;
			}
			LCD_SetWin(2, 1);
    		printf_small("%d:%d:%d ", time_hour, time_minute, time_second);
			break;
		}
	}
}

void on_key_u(void) {
	if (key_mode == MODE_FASTBOOT) {
		switch_mode(MODE_MAIN);
	}else if (key_mode == MODE_MAIN) {
		switch_mode(MODE_FASTBOOT);
	}
}
void on_key_d(void) {
	switch (key_mode) {
		case MODE_MAIN: {
			switch_mode(MODE_SET_HOU);
			break;
		}
		case MODE_SET_HOU: {
			switch_mode(MODE_SET_MIN);
			break;
		}
		case MODE_SET_MIN: {
			switch_mode(MODE_SET_SEC);
			break;
		}
		case MODE_SET_SEC: {
			switch_mode(MODE_MAIN);
			break;
		}
	}
}

// 通用按键释放处理函数
void off_key(void) { }

// 按键释放时的空处理函数
void off_key_c(void) { }

void off_key_l(void) { }

void off_key_r(void) { }

void off_key_u(void) { }

void off_key_d(void) { }

// 触发背光并启动定时器
void trig_blk(void) {
    BLK_ON;                 // 打开背光
    blk_on = 1;
}

void tim1_isr(void) __interrupt(TF1_VECTOR) {
    sys_time++;
    flag_beat = 1;
    tim1_cnt++;
    if (tim1_cnt > tim1_max) {
    	tim1_cnt = 0;
    	sys_second++;
    	flag_second = 1;
    }
    TIM_setValue(TIM1, tim1_timeout);
}

void time_update(void) {
	time_second++;
	if (time_second >= TIME_SECOND) {
		time_second = 0;
		time_minute++;
		if (time_minute >= TIME_MINUTE) {
			time_minute = 0;
			time_hour++;
			if (time_hour >= TIME_HOUR) {
				time_hour = 0;
			}
		}
	}
}

void draw_time(void) {
	LCD_SetWin(2, 1);
	LCD_Print("\xb5\xb1\xc7\xb0\xca\xb1\xbc\xe4");
	LCD_SetWin(2, 2);
    printf_small("%d:%d:%d ", time_hour, time_minute, time_second);
	LCD_SetWin(0, 2);
}

/*void draw_bitmap(void) {
	LCD_WriteCmd(0x34);
	LCD_WriteCmd(0x36);
	word __xdata addr=STARTUP_BITMAP;
	for (byte y = 0; y < 32; y++) {
		LCD_WriteCmd(0x80+y);
		LCD_WriteCmd(0x80);
		for (byte x = 0; x < 16; x++) {
			LCD_WriteData(EPRM_read(addr));
			addr++;
			LCD_WriteData(EPRM_read(addr));
			addr++;
			sleep(100);
		}
	}
	while(1);
	//LCD_WriteCmd(0x30);
}*/

void switch_mode(byte target) {
	if (target == key_mode) return;
	key_lmode = key_mode;
	key_mode = target;
	switch (key_mode) {
		case MODE_MAIN: {
			LCD_Clear();
			draw_time();
			break;
		}
		case MODE_SET_HOU: {
			LCD_Clear();
			LCD_SetWin(2, 1);
			printf_small("%d:%d:%d", time_hour, time_minute, time_second);
			LCD_SetWin(2, 2);
			LCD_Print("\xc9\xe8\xd6\xc3\xd0\xa1\xca\xb1");
			break;
		}
		case MODE_SET_MIN: {
			LCD_Clear();
			LCD_SetWin(2, 1);
			printf_small("%d:%d:%d", time_hour, time_minute, time_second);
			LCD_SetWin(2, 2);
			LCD_Print("\xc9\xe8\xd6\xc3\xb7\xd6\xd6\xd3");
			break;
		}
		case MODE_SET_SEC: {
			LCD_Clear();
			LCD_SetWin(2, 1);
			printf_small("%d:%d:%d", time_hour, time_minute, time_second);
			LCD_SetWin(2, 2);
			LCD_Print("\xc9\xe8\xd6\xc3\xc3\xeb");
			break;
		}
		case MODE_FASTBOOT: {
			LCD_Clear();
			LCD_SetWin(0, 0);
			LCD_Print("Fastboot\xc4\xa3\xca\xbd");
		}
	}
}

// 系统初始化设置
void setup(void) {
	// GPIO 配置
	GPIO_configPortValue(GPIO0,0xff);
	GPIO_configPortValue(GPIO1,0xff);
	GPIO_configPortValue(GPIO2,0xff);
	GPIO_configPortValue(GPIO3,0xff);
	GPIO_configPortValue(GPIO4,0xff);
    // UART 配置
    UART_configTypeDef uc;
    uc.baudrate = 9600;
    uc.baudGenerator = PERIPH_TIM_2;
    uc.interruptState = DISABLE;
    uc.interruptPriority = UTIL_interruptPriority_0;
    uc.mode = UART_mode_1;
    uc.multiBaudrate = ENABLE;
    uc.receiveState = ENABLE;
    UART_config(&uc);

    // 定时器配置
    TIM_configTypeDef tc;  
    tc.function = TIM_function_tim;
    tc.interruptState = ENABLE;
    tc.interruptPriority = UTIL_interruptPriority_0;
    tc.mode = TIM_mode_1;
    tc.value = 0;

    TIM_config(TIM1, &tc);
    TIM_setValue(TIM1, tim1_timeout);
    TIM_cmd(TIM1, ENABLE);
    
    // EEPROM 初始化
    EPRM_init();

    // 启用全局中断
    enableAllInterrupts();

    // LCD 屏幕初始化
    LCD12864_Init_Basic();
    LCD_Clear();
    LCD_SetWin(0, 0);
    
    // 开机屏幕
    BLK_ON;
    LCD_SetWin(2, 1);
    LCD_Print("\xbb\xb6\xd3\xad\xca\xb9\xd3\xc3");
    LCD_SetWin(3, 2);
    LCD_Print("\xca\xb1\xd6\xd3");
    LCD_SetWin(1, 3);
    LCD_Print("Ver 1.1.0");
    sleep(3000);
    
    trig_blk();

    
    // 开始主程序
    LCD_Clear();
    LCD_SetWin(0, 0);
    trig_blk();  // 初始化时触发一次背光
    
    flag_beat = 1;
    flag_second = 1;
}

// 主循环
void loop(void) {
    update_key();  // 不断检查按键状态
    if (flag_beat) {
    	flag_beat = 0;
    	P3_7=!P3_7;
    	if (flag_second) {
    		flag_second = 0;
    		P3_6=!P3_6;
    		if (blk_on) {
				blk_cnt++;
				if (blk_cnt >= blk_max) {
					blk_cnt = 0;
					BLK_OFF;
					blk_on = 0;
				}
			}
    		if (key_mode == MODE_MAIN) {
    			time_update();
    			draw_time();
    		}
    	}
    }
    if (key_mode == MODE_FASTBOOT) {
    	LCD_SetWin(0, 1);
    	LCD_Print("Enterd");
    	byte cmd;
    	unsigned int addr=0;
    	while (1) {
    		cmd=UART_recv();
    		UART_sendByte(0x01);
    		switch (cmd) {
    			case 0x01: {
    				addr=UART_recv() << 8| UART_recv();
    				UART_sendByte(0x02);
    				break;
    			}
    			case 0x02: {
    				EPRM_write(addr, UART_recv());
    				addr++;
    				UART_sendByte(0x02);
    				break;
    			}
    			default: {
    				UART_sendByte(0x03);
    			}
    		}
    	}
    }
}

