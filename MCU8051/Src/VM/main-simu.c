#include "include.h"

#define MEMORY_SIZE 64

uint16_t pc,sp;

int16_t cmp;

uint16_t __xdata ax,bx,cx,dx;

uint8_t seg_type;

uint16_t seg_data,seg_addr;

uint8_t __xdata memory[64];

void memory_write(uint16_t addr,uint8_t data) {
	memory[addr % MEMORY_SIZE] = data;
}

uint8_t memory_read(uint16_t addr) {
	return memory[addr % MEMORY_SIZE];
}

void memory_write16(uint16_t addr,uint16_t data) {
	memory_write(addr, data >> 8);
	memory_write(addr + 1, data & 0B11111111);
}

uint16_t memory_read16(uint16_t addr) {
	return memory_read(addr) << 8 | memory_read(addr + 1); 
}

void stack_push(uint16_t data) {
	memory_write16(sp, data);
	sp += 2;
	sp %= MEMORY_SIZE;
}

uint16_t stack_pop(void) {
	sp -= 2;
	sp %= MEMORY_SIZE;
	return memory_read16(sp);
}

void setup(void) {
	MEM_cmd_internalExtendedRam(ENABLE);
	EPRM_init();
	UART_init(9600);
	UART_sendString("Startup.");
	pc = 0;
}

uint8_t __code code[] = {0x10,0xe0,0x00,0x00,0x00,0x01, 0x01,0x30,0xe0,0x00,0x00};

// void CODE_read(uint16_t addr) return EPRM_read(addr);
uint8_t CODE_read(uint16_t addr) { return EPRM_read(addr); }

void seg_read(void) {
	seg_type = CODE_read(pc++);
	switch (seg_type) {
		case 0x00: { // 读 8B 立即数
			seg_data = CODE_read(pc++);
			break;
		}
		case 0x01: { // 读 16B 立即数
			seg_data = CODE_read(pc++) << 8 | CODE_read(pc++);
			break;
		}
		case 0x10: { // 读 AX 寄存器
			seg_data = ax;
			break;
		}
		case 0x11: { // 读 BX 寄存器
			seg_data = bx;
			break;
		}
		case 0x12: { // 读 CX 寄存器
			seg_data = cx;
			break;
		}
		case 0x13: { // 读 DX 寄存器
			seg_data = dx;
			break;
		}
		case 0x20: { // 读 PC 程序地址寄存器
			seg_data = pc;
			break;
		}
		case 0x21: { // 读栈寄存器
			seg_data = sp;
			break;
		}
        case 0x30: { // 读 P0 端口寄存器
            seg_data = GPIO_getPortValue(GPIO0);
            break;
        }
        case 0x31: { // 读 P1 端口寄存器
            seg_data = GPIO_getPortValue(GPIO1);
            break;
        }
        case 0x32: { // 读 P2 端口寄存器
            seg_data = GPIO_getPortValue(GPIO2);
            break;
        }
        case 0x33: { // 读 P3 端口寄存器
            seg_data = GPIO_getPortValue(GPIO3);
            break;
        }
        case 0x34: { // 读 P4 端口寄存器
            seg_data = GPIO_getPortValue(GPIO4);
            break;
        }
        case 0xE0: { // 读 8B 内存
        	seg_read();
        	seg_addr = seg_data;
        	seg_data = memory_read(seg_addr);
        	seg_type = 0xE0;
        	break;
        }
        case 0xE1: { // 读 16B 内存
        	seg_read();
        	seg_addr = seg_data;
        	seg_data = memory_read16(seg_addr);
        	seg_type = 0xE1;
        	break;
        }
	}
}

void seg_write(void) {
	switch (seg_type) {
		case 0x10: { // 写 AX 寄存器
			ax = seg_data;
			break;
		}
		case 0x11: { // 写 BX 寄存器
			bx = seg_data;
			break;
		}
		case 0x12: { // 写 CX 寄存器
			cx = seg_data;
			break;
		}
		case 0x13: { // 写 DX 寄存器
			dx = seg_data;
			break;
		}
		case 0x20: { // 写栈寄存器
			sp = seg_data;
			break;
		}
		case 0x30: { // 写 P0 端口寄存器
            GPIO_configPortValue(GPIO0,seg_data);
            break;
        }
		case 0x31: { // 写 P1 端口寄存器
            GPIO_configPortValue(GPIO1,seg_data);
            break;
        }
		case 0x32: { // 写 P2 端口寄存器
            GPIO_configPortValue(GPIO2,seg_data);
            break;
        }
		case 0x33: { // 写 P3 端口寄存器
            GPIO_configPortValue(GPIO3,seg_data);
            break;
        }
		case 0x34: { // 写 P3 端口寄存器
            GPIO_configPortValue(GPIO4,seg_data);
            break;
        }
        case 0xA0: { // 写串口寄存器
        	UART_sendByte(seg_data);
        	break;
        }
        case 0xE0: { // 写 8B 内存
        	uint8_t data = seg_data;
        	seg_read(); // 读取地址
        	memory_write(seg_addr, data);
        	break;
        }
        case 0xE1: { // 写 16B 内存
        	uint16_t data = seg_data;
        	seg_read(); // 读取地址
        	memory_write16(seg_addr, data);
        	break;
        }
	}
}

void loop(void) {
	uint8_t code = CODE_read(pc++); // 取指令
	GPIO_setBitValue(GPIO3, PIN3);
	switch (code) {
		case 0x00: break; // NOP 空指令
		case 0xFF: while(1); // HALT 挂起
		case 0x01: { // MOV 移动
			seg_read();
			uint8_t data = seg_data;
			seg_read();
			seg_data = data;
			seg_write();
			break;
		}
		case 0x03: { // JMP 跳转
			seg_read();
			pc = seg_data;
			break;
		}
		case 0x04: { // CALL 调用
			seg_read();
			stack_push(pc);
			pc = seg_data;
			break;
		}
		case 0x06: // 暂无中断实现 兼容性考虑 RETI == RET
		case 0x05: { // RET 返回
			pc = stack_pop();
			break;
		}
		case 0x07: { // CMP 比较
			seg_read();
			cmp = seg_data;
			seg_read();
			cmp -= seg_data;
			break;
		}
		case 0x08: { // JMP WHEN < 0
			seg_read();
			if (cmp < 0) pc = seg_data;
			break;
		}
		case 0x09: { // JMP WHEN = 0
			seg_read();
			if (cmp == 0) pc = seg_data;
			break;
		}
		case 0x0A: { // JMP WHEN > 0
			seg_read();
			if (cmp > 0) pc = seg_data;
			break;
		}
		case 0x0B: { // CALL WHEN < 0
			seg_read();
			if (cmp < 0) {
				stack_push(pc);
				pc = seg_data;
			}
			break;
		}
		case 0x0C: { // CALL WHEN = 0
			seg_read();
			if (cmp == 0) {
				stack_push(pc);
				pc = seg_data;
			}
			break;
		}
		case 0x0D: { // CALL WHEN > 0
			seg_read();
			if (cmp > 0) {
				stack_push(pc);
				pc = seg_data;
			}
			break;
		}
		case 0x10: { // ADD 加法
			seg_read();
			uint8_t data = seg_data;
			seg_read();
			seg_data += data;
			seg_write();
			break;
		}
		case 0x11: { // SUB 减法
			seg_read();
			uint8_t data = seg_data;
			seg_read();
			seg_data -= data;
			seg_write();
			break;
		}
	}
	GPIO_resetBitValue(GPIO3, PIN3);
}
