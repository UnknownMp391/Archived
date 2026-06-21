#include <ctype.h>
#include <stdio.h>
#include <string.h>
#include "include.h"

#define UART_BAUD 9600
#define BUFFER_SIZE 40
#define CMDS_LEN 0
#define CMD_LEN 4
#define CMD_SEP ' '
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
//Utils
PUTCHAR_T putchar(PUTCHAR_CH_T ch){
    UART_sendByte((char)ch);
    #if ((__SDCC_VERSION_MAJOR > 3) || ((__SDCC_VERSION_MAJOR == 3 ) && (__SDCC_VERSION_MINOR >= 7)))
    return ch;
    #endif
}
byte cmdcmp(const char src[],const char dst[]){
	word cmpi,cmpl;
	cmpl=strlen(dst);
	for(cmpi=0;cmpi<strlen(src);cmpi++){
		if(src[cmpi]==CMD_SEP){
			break;
		}
	}
	if(cmpi!=cmpl){
		return 0;
	}
	for(word i=0;i<cmpi;i++){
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
char __xdata rx_buffer[BUFFER_SIZE+1]={0};
byte rx_ptr=0;
__bit rx_finish=0,rx_enable=0;
//Const
const char ps1[]="> ";
const char terminal_message[]="MCU Console Version:11.45.14\n\rDevice:STC89C52RC@33.1776MHz/6T\n\r\n";
static const command_action command_table[]={
	{"help",action_help,"Show the help menu"},
	{"?",action_help,"Same as help command"},
	{"run",action_run,"Run the target program"},
	{"clear",action_clear,"Clear the screen"},
	{"reboot",action_reboot_ua,"Reboot the MCU"},
	{"rebootisp",action_reboot_isp,"Reboot the MCU to ISP"},
	{"fantasy",suprise_fantasy,""},
	{"van",suprise_fantasy,""},
};
//Funtion action
void action_unknown(){
	UART_sendString("What are you fucking saying!\n\r");
}
void action_help(){
	for(word cmd_index=0;cmd_index<(sizeof(command_table)/sizeof(command_action));cmd_index++){
		word length=strlen(command_table[cmd_index].description);
		if(length){
			printf("%s: %s\n\r",command_table[cmd_index].command,command_table[cmd_index].description);
		}
	}
}
void action_clear(){
	UART_sendByte(0x0c);
}
void action_reboot_ua(){
	UART_sendString("Rebooting MCU...\n\r");
	MCU_reboot();
}
void action_reboot_isp(){
	UART_sendString("Rebooting MCU to ISP...\n\r");
	MCU_rebootISP();
}
void action_run(){
}
void suprise_fantasy(){
	UART_sendString("My name is Van.\n\rI’m an artist. I’m a performance artist.\n\rI’m hired for people to fulfill their fantasies.\n\rTheir deep, dark fantasies.\n\r----By Van Darkholme\n\r");
}
//Funtion main
void setup(void){
	//XRAM
	MEM_cmd_internalExtendedRam(ENABLE);
	//UART
    UART_configTypeDef uc;
    uc.baudrate          = UART_BAUD;
    uc.baudGenerator     = PERIPH_TIM_2;
    uc.interruptState    = ENABLE;
    uc.interruptPriority = UTIL_interruptPriority_0;
    uc.mode              = UART_mode_1;
    uc.multiBaudrate     = DISABLE;
    uc.receiveState      = ENABLE;
    UART_config(&uc);
    enableAllInterrupts();
    //Startup
    UART_sendByte(0x0c);
    UART_sendString("Startup system....\n\r");
    UART_sendString(terminal_message);
    UART_sendString(ps1);
    rx_enable=1;
}
void loop(){
	if(rx_finish){
		rx_enable=0;
		rx_finish=0;
		//Process
		if(rx_ptr){
			__bit cmpn=1;
			for(word cmd_index=0;cmd_index<(sizeof(command_table)/sizeof(command_action));cmd_index++){
				byte cmpr=cmdcmp(rx_buffer,command_table[cmd_index].command);
				if(cmpr){
					cmpn=0;
					command_table[cmd_index].action();
					break;
				}
			}
			if(cmpn){
				action_unknown();
			}
		}
		UART_sendString(ps1);
		rx_ptr=0;
		rx_enable=1;
	}
}
void uart_isr(void) __interrupt (SI0_VECTOR){
    disableAllInterrupts();
    if(UART_isReceived()){
    	UART_resetRecived();
    	if(rx_enable){
			char rx_buf=UART_getByte();
			switch(rx_buf){
				case('\b'):{
					if(rx_ptr>0){
						rx_ptr--;
						UART_sendString("\b \b");
					}
					break;
				}
				case('\r'):{
					UART_sendString("\n\r");
					rx_finish=1;
					rx_buffer[rx_ptr]='\0';
					break;
				}
				default:{
					if(rx_ptr<=BUFFER_SIZE){
						if(rx_buf>31 && rx_buf<127){
							rx_buffer[rx_ptr]=rx_buf;
							rx_ptr++;
							UART_sendByte(rx_buf);
						}else{
							//UART_sendByte('*');
						}
					}
				}
			}
		}
    }else{
    	if(UART_isTransmitted()){
    		//
    	}
    }
    enableAllInterrupts();
}
