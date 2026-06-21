import serial
import pygame
from pygame.locals import *
from OpenGL.GL import *
from OpenGL.GLU import *
import time

# 串口设置
ser = serial.Serial('/dev/ttyUSB2', 115200)  # 修改为你的串口端口

# 初始化姿态角
pitch = 0.0
roll = 0.0
yaw = 0.0

# 从串口读取数据
def read_serial():
    global pitch, roll, yaw
    if ser.in_waiting > 0:
        line = ser.readline()
        try:
            line = line.decode('utf-8').strip()
            try:
                # 解析串口数据
                pitch, roll, yaw = map(float, line.split())
            except ValueError:
                pass  # 跳过错误行
        except UnicodeDecodeError:
            print(line)

# 绘制立方体
def draw_cube():
    glBegin(GL_QUADS)
    # 前面
    glColor3f(1, 0, 0)  # 红色
    glVertex3f(1, 1, -1)
    glVertex3f(-1, 1, -1)
    glVertex3f(-1, -1, -1)
    glVertex3f(1, -1, -1)
    # 后面
    glColor3f(0, 1, 0)  # 绿色
    glVertex3f(1, -1, 1)
    glVertex3f(-1, -1, 1)
    glVertex3f(-1, 1, 1)
    glVertex3f(1, 1, 1)
    # 顶面
    glColor3f(0, 0, 1)  # 蓝色
    glVertex3f(1, 1, 1)
    glVertex3f(-1, 1, 1)
    glVertex3f(-1, 1, -1)
    glVertex3f(1, 1, -1)
    # 底面
    glColor3f(1, 1, 0)  # 黄色
    glVertex3f(1, -1, -1)
    glVertex3f(-1, -1, -1)
    glVertex3f(-1, -1, 1)
    glVertex3f(1, -1, 1)
    # 左面
    glColor3f(1, 0, 1)  # 紫色
    glVertex3f(-1, 1, 1)
    glVertex3f(-1, 1, -1)
    glVertex3f(-1, -1, -1)
    glVertex3f(-1, -1, 1)
    # 右面
    glColor3f(0, 1, 1)  # 青色
    glVertex3f(1, 1, -1)
    glVertex3f(1, 1, 1)
    glVertex3f(1, -1, 1)
    glVertex3f(1, -1, -1)
    glEnd()

# 绘制坐标轴
def draw_axes():
    glBegin(GL_LINES)
    
    # X轴正方向 红色
    glColor3f(1, 0, 0)
    glVertex3f(0, 0, 0)
    glVertex3f(2, 0, 0)
    
    # X轴负方向 青色
    glColor3f(0, 1, 1)
    glVertex3f(0, 0, 0)
    glVertex3f(-2, 0, 0)

    # Y轴正方向 绿色
    glColor3f(0, 1, 0)
    glVertex3f(0, 0, 0)
    glVertex3f(0, 2, 0)
    
    # Y轴负方向 紫色
    glColor3f(1, 0, 1)
    glVertex3f(0, 0, 0)
    glVertex3f(0, -2, 0)

    # Z轴正方向 蓝色
    glColor3f(0, 0, 1)
    glVertex3f(0, 0, 0)
    glVertex3f(0, 0, 2)
    
    # Z轴负方向 黄色
    glColor3f(1, 1, 0)
    glVertex3f(0, 0, 0)
    glVertex3f(0, 0, -2)

    glEnd()

# 初始化 Pygame 和 OpenGL
pygame.init()
display = (800, 600)
display = (0, 0)
screen = pygame.display.set_mode(display, FULLSCREEN | DOUBLEBUF | OPENGL)
display = screen.get_rect()
display = (display[2], display[3])
gluPerspective(45, (display[0] / display[1]), 0.1, 50.0)
glTranslatef(0.0, 0.0, -5)

glEnable(GL_DEPTH_TEST)

gain = 1

# 主循环
while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            ser.close()

    # 读取串口数据
    read_serial()

    # 清除和重置
    glClear(GL_COLOR_BUFFER_BIT | GL_DEPTH_BUFFER_BIT)
    glPushMatrix()

    # 根据 pitch、roll 和 yaw 设置旋转
    glRotatef(pitch * gain, 1, 0, 0)
    glRotatef(-roll * gain, 0, 0, 1)
    glRotatef(yaw * gain, 0, 1, 0)


    # 绘制立方体
    draw_cube()
    draw_axes()

    # 恢复初始矩阵
    glPopMatrix()
    pygame.display.flip()
