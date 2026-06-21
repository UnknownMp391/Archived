#include <ctype.h>
#include <stdio.h>
#include <string.h>
#include "include.h"
#include "lcd.h"

#define UART_BAUD 57600
#define BUFFER_SIZE 63
#define CMDS_LEN 0
#define CMD_LEN 4
#define CMD_SEP ' '
#define SYSTEM_TIM_1 2
//Override
#if ((__SDCC_VERSION_MAJOR > 3) || ((__SDCC_VERSION_MAJOR == 3 ) && (__SDCC_VERSION_MINOR >= 7)))
typedef int PUTCHAR_T;
typedef int PUTCHAR_CH_T;
#else
typedef void PUTCHAR_T;
typedef char PUTCHAR_CH_T;
#endif
//Predefine
PUTCHAR_T putchar(PUTCHAR_CH_T ch);
byte cmdcmp(const char src[],const char dst[]);
void action_unknown();
void action_help();
void action_clear();
void action_reboot_ua();
void action_reboot_isp();
void action_run();
void suprise_fantasy();
void setup(void);
void loop();
void uart_isr(void) __interrupt (SI0_VECTOR);
__bit output_sel=0;
//Utils
PUTCHAR_T putchar(PUTCHAR_CH_T ch){
	if(output_sel){
		switch(ch){
			case '\r':{
				break;
			}
			case '\n':{
				break;
			}
			default:{
				LCD_WriteData((char)ch);
			}
		}
	}else{
		UART_sendByte((char)ch);
	}
	#if ((__SDCC_VERSION_MAJOR > 3) || ((__SDCC_VERSION_MAJOR == 3 ) && (__SDCC_VERSION_MINOR >= 7)))
	return ch;
	#endif
}
byte cmdcmp(const char src[],const char dst[]){
	word __xdata cmpi,cmpl;
	cmpl=strlen(dst);
	for(cmpi=0;cmpi<strlen(src);cmpi++){
		if(src[cmpi]==CMD_SEP){
			break;
		}
	}
	if(cmpi!=cmpl){
		return 0;
	}
	for(word __xdata i=0;i<cmpi;i++){
		if(src[i]!=dst[i]){
			return 0;
		}
	}
	return cmpi;
}
//Type
typedef void (*command_func)(void);
typedef struct{
	char *command;
	command_func action;
	char *description;
}command_action;
//Variable
unsigned long long int __xdata time_sys=0;
byte __xdata time_sys1=0;
char __xdata rx_buffer[BUFFER_SIZE+1]={0};
byte __xdata rx_ptr=0,command_arg_size=0;
__bit rx_finish=0,rx_enable=0,ctrl_dec=0,ctrl_trm=0,ctrl_ent=0;
char __xdata *command_arg;
//Const
const char __code ps1[]="> ";
const char __code terminal_message[]="\
单片机Bootloader 版本:11.45.14\n\r\
当前设备:宏晶科技 STC89C52RC\n\r\
架构:Intel MCS-51\n\r\
晶振频率:11.0592MHz\n\r\
分频周期:6T\n\r\
内存(SRAM):512B=128(DATA)+128(IDATA)+256(XDATA)\n\r\
闪存(FLASH):14KB(512B每扇区)=8(程序)+6(用户)\n\r\
定时器/计数器:3\n\r\
串口:1(USART)\n\r\
看门狗:有\n\r\
\n";
static const __code command_action command_table[]={
	{"help",action_help,"显示帮助菜单"},
	{"?",action_help,"和help一样"},
	{"run",action_run,"运行目标程序"},
	{"clear",action_clear,"清屏"},
	{"reboot",action_reboot_ua,"重启单片机"},
	{"rebootisp",action_reboot_isp,"重启单片机至系统ISP"},
	{"echo",action_echo,"打印参数"},
	{"fantasy",suprise_fantasy,""},
	{"van",suprise_fantasy,""},
	{"systime",action_systime,"获取系统时钟"},
	{"timeloop",action_timeloop,"循环获取系统时钟"},
	{"lcd",action_lcd,"操作LCD"},
	{"timelooplcd",action_timelooplcd,"在LCD循环显示系统时钟"},
};
//Funtion action
void action_unknown(){
	printf_small("不~不要什~么~都弄~进来啊~~~~啊~\n\r");
}
void action_help(){
	for(word __xdata cmd_index=0;cmd_index<(sizeof(command_table)/sizeof(command_action));cmd_index++){
		word length=strlen(command_table[cmd_index].description);
		if(length){
			printf_small("%s: %s\n\r",command_table[cmd_index].command,command_table[cmd_index].description);
		}
	}
}
void action_lcd(){
	if(command_arg_size>=1){
		switch(command_arg[0]){
			case 'c':{
				LCD_Clear();
				break;
			}
			case 'p':{
				if(command_arg_size>=2){
					if(command_arg[1]==' '){
						command_arg+=2;
					}else{
						command_arg++;
					}
				}
				LCD_Print(command_arg);
				break;
			}
            case 's': {
                byte __xdata x = 0, y = 0;
                char *arg = command_arg + 1;  // 跳过's'
                
                // 解析第一个数字
                while (*arg == ' ') arg++;  // 跳过空格
                while (*arg >= '0' && *arg <= '9') {
                    x = x * 10 + (*arg - '0');
                    arg++;
                }
                
                // 跳过空格
                while (*arg == ' ') arg++;
                
                // 解析第二个数字
                while (*arg >= '0' && *arg <= '9') {
                    y = y * 10 + (*arg - '0');
                    arg++;
                }
                
                LCD1602_SetWin(x, y);
                break;
            }
		}
	}else{
		printf_small("未提供参数!\n\r");
	}
}
void action_clear(){
	UART_sendByte(0x0c);
}
void action_reboot_ua(){
	printf_small("重启单片机...\n\r");
	MCU_reboot();
}
void action_reboot_isp(){
	printf_small("重启单片机至系统ISP...\n\r");
	MCU_rebootISP();
}
void action_echo(){
	if(command_arg_size){
		printf_small(command_arg);
	}
	printf_small("\n\r");
}
void action_systime(){
	printf_small("当前系统时钟:0x%x\n\r",(word)time_sys);
}
void action_timeloop(){
	unsigned long long int __xdata ltim=time_sys;
	while(1){
		if(ltim!=time_sys){
			printf_small("当前系统时钟:0x%x\n\r",(word)time_sys);
			ltim=time_sys;
		}
	}
}
void action_timelooplcd(){
	unsigned long long int __xdata ltim=time_sys;
	LCD_Clear();
	LCD1602_SetWin(0,0);
	LCD_Print("System time:");
	while(1){
		if((time_sys-ltim)>0x1){
			LCD1602_SetWin(0,1);
			output_sel=true;
			printf_small("%d",(word)time_sys);
			output_sel=false;
			ltim=time_sys;
		}
	}
}
void action_run(){
	action_timelooplcd();
}
void suprise_fantasy(){
	printf_small("My name is Van.\n\rI’m an artist. I’m a performance artist.\n\rI’m hired for people to fulfill their fantasies.\n\rTheir deep, dark fantasies.\n\rhttps://www.vandarkholme.com/welcome/\n\r----By Van Darkholme\n\r");
}
//Funtion main
void setup(void){
	//XRAM
	MEM_cmd_internalExtendedRam(ENABLE);
	//Timer
	TIM_configTypeDef __xdata tc;
	tc.function		  = TIM_function_tim;
	tc.interruptState	= ENABLE;
	tc.interruptPriority = UTIL_interruptPriority_0;
	tc.mode			  = TIM_mode_1;
	tc.value			 = 0;
	TIM_config(TIM0,&tc);
	//UART
	UART_configTypeDef __xdata uc;
	uc.baudrate		  = UART_BAUD;
	uc.baudGenerator	 = PERIPH_TIM_2;
	uc.interruptState	= ENABLE;
	uc.interruptPriority = UTIL_interruptPriority_0;
	uc.mode			  = UART_mode_1;
	uc.multiBaudrate	 = ENABLE;
	uc.receiveState	  = ENABLE;
	UART_config(&uc);
	enableAllInterrupts();
	TIM_cmd(TIM0, ENABLE);
	//Startup
	LCD1602_Init();
	LCD1602_SetWin(0,0);
	ctrl_dec=true;
	printf_small("\n\r敲击任意按键进入BootLoader\n\r");
}
void loop(){
	if(ctrl_ent){
		ctrl_ent=0;
		ctrl_dec=0;
		ctrl_trm=1;
		//UART_sendByte(0x0c);
		printf_small(terminal_message);
		printf_small(ps1);
		rx_enable=1;
	}
	if(ctrl_dec){
		if(time_sys>4){
			ctrl_dec=false;
		}
	}else{
		if(ctrl_trm){
			if(rx_finish){
				rx_enable=0;
				rx_finish=0;
				//Process
				if(rx_ptr){
					__bit cmpn=1;
					for(word __xdata cmd_index=0;cmd_index<(sizeof(command_table)/sizeof(command_action));cmd_index++){
						byte __xdata cmpr=cmdcmp(rx_buffer,command_table[cmd_index].command);
						if(cmpr){
							cmpn=0;
							command_arg=rx_buffer+1+cmpr;
							command_arg_size=rx_ptr-cmpr;
							if(rx_buffer[rx_ptr-1]==CMD_SEP){
								command_arg_size--;
							}
							command_table[cmd_index].action();
							break;
						}
					}
					if(cmpn){
						action_unknown();
					}
				}
				printf_small(ps1);
				rx_ptr=0;
				rx_enable=1;
			}
		}else{
			action_run();
		}
	}
}
void uart_isr(void) __interrupt (SI0_VECTOR){
	disableAllInterrupts();
	if(UART_isReceived()){
		UART_resetReceived();
		if(rx_enable){
			char __xdata rx_buf=UART_getByte();
			switch(rx_buf){
				case('\b'):{
					if(rx_ptr>0){
						rx_ptr--;
						printf_small("\b \b");
					}
					break;
				}
				case('\r'):{
					printf_small("\n\r");
					rx_finish=1;
					rx_buffer[rx_ptr]='\0';
					break;
				}
				default:{
					if(rx_ptr<BUFFER_SIZE){
						if(rx_buf>31 && rx_buf<127){
							rx_buffer[rx_ptr]=rx_buf;
							rx_ptr++;
							UART_sendByte(rx_buf);
						}
					}
				}
			}
		}else{
			if(ctrl_dec){
				ctrl_ent=1;
			}
		}
	}
	enableAllInterrupts();
}
void tim0_isr(void) __interrupt(TF0_VECTOR){
	time_sys1++;
	if(time_sys1>=SYSTEM_TIM_1){
		time_sys1=0;
		time_sys++;
	}
}
