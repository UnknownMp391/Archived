#!/bin/python3
import pygame
import pygame.display
from random import random,randint,seed
from PIL.Image import open as imgopen
seed("天官赐福,百无禁忌")
from pygame.locals import *
from OpenGL.GL import *
from OpenGL.GLU import *
import numpy as np
import math,time
import tkinter as tnr
updfov=True
fov=70
pg=pygame
run=True
mousedown=False
rel=erel=srel=[0,0]
pg.init()
windowSize=(800,600)
#windowSize=(0,0)
controkey=(119,97,115,100,122,120,99)
contro=shifte=False
poso=[0,0,0]
tgt=[0,0,0]
posor=1
posoa=posor
posc=False
uni=puni=''
deg=upc=0,0
rel=[0,0]
relr=1
rela=relr
tgtfps=30
tgtfps=1/tgtfps
tgtpos=[0,0,0]
if windowSize[0]==0 and windowSize[1]==0:
    flg=FULLSCREEN
else:
    flg=0
srf=pg.display.set_mode(windowSize,DOUBLEBUF|OPENGL|flg)
windowSize=srf.get_rect()[2:]
center=round(windowSize[0]/2),round(windowSize[1]/2)
width,height=windowSize
asc=width/height
def handleEvents():
    global shifte,contro,run,mousedown,rel,rela,relr,srel,erel,poso,posoa,posc,uni,deg,poso,puni,fov,updfov
    for event in pg.event.get():
        #print(event)
        if event.type == pg.QUIT:
            run=False
            break
        elif event.type == pg.KEYDOWN:
            #print(event.scancode)
            if event.key==1073741906:
                rel[1]+=rela
            if event.key==1073741905:
                rel[1]-=rela
            if event.key==1073741903:
                rel[0]-=rela
            if event.key==1073741904:
                rel[0]+=rela
            if event.scancode==224:
                contro=True
            if event.scancode==225:
                shifte=True
            if event.unicode=="r":
                run=False
                break
            uni=event.key
            if uni in controkey:
                puni=uni
        elif event.type == pg.KEYUP:
            if event.scancode==224:
                contro=False
            if event.scancode==225:
                shifte=False
            uni=-1
            if event.key in controkey:
                puni=''
        elif event.type== pg.MOUSEBUTTONDOWN:
            mousedown=True
            srel=event.pos
        elif event.type== pg.MOUSEBUTTONUP:
            mousedown=False
        elif event.type== pg.MOUSEMOTION:
            if event.rel[0] or event.rel[1]:
                srel=erel
                erel=event.pos
                sam=1
                if mousedown:
                    rel[0]-=(erel[0]-srel[0])/sam
                    rel[1]-=(erel[1]-srel[1])/sam
    if contro:
        posoa=posor*10
        rela=relr*10
    elif shifte:
        posoa=posor/10
        rela=relr/10
    else:
        posoa=posor
        rela=relr
    if puni:
        if puni==119:
            x=posoa*math.sin(math.radians(deg))
            y=posoa*math.cos(math.radians(deg))
            poso[0]-=x
            poso[2]-=y
        if puni==115:
            x=posoa*math.sin(math.radians(deg))
            y=posoa*math.cos(math.radians(deg))
            poso[0]+=x
            poso[2]+=y
        if puni==97:
            x=posoa*math.sin(math.radians(deg-90))
            y=posoa*math.cos(math.radians(deg-90))
            poso[0]+=x
            poso[2]+=y
        if puni==100:
            x=posoa*math.sin(math.radians(deg+90))
            y=posoa*math.cos(math.radians(deg+90))
            poso[0]+=x
            poso[2]+=y
        if puni==122:
            fov-=1
            updfov=True
        if puni==99:
            fov+=1
            updfov=True
        if puni==120:
            fov=70
            updfov=True
glEnable(GL_DEPTH_TEST)
glViewport(0,0,width,height)
def doDrawingFlags():
    global fov,upc,deg,updfov
    if updfov:
        if fov<0:fov=0
        elif 180<=fov:
            fov=179.9
        glMatrixMode(GL_PROJECTION)
        glLoadIdentity()
        gluPerspective(fov,asc,0.1,5000);
        glMatrixMode(GL_MODELVIEW)
        updfov=False
    glLoadIdentity()
    upc=rel[1]
    if upc>=90:
        upc=90
    elif upc<=-90:
        upc=-90
    rel[1]=upc
    upc=180-upc
    dec=rel[0]
    deg=dec%360
    rel[0]=deg
    upcc=math.cos(math.radians(upc))
    tgt=math.sin(math.radians(deg))*upcc,math.sin(math.radians(upc)),math.cos(math.radians(deg))*upcc
    gluLookAt(*poso,poso[0]+tgt[0],poso[1]+tgt[1],poso[2]+tgt[2],0,1,0)
    '''linel=64
    glBegin(GL_LINES)
    glColor3f(1,0,0)
    glVertex3f(0,0,0)
    glVertex3f(rad,0,0)
    glColor3f(0,1,0) 
    glVertex3f(0,rad,0)
    glVertex3f(0,0,0)
    glColor3f(0,0,1) 
    glVertex3f(0,0,rad)
    glVertex3f(0,0,0)
    glColor3f(0,1,1) 
    glVertex3f(0,0,0)
    glVertex3f(radh,0,0)
    glColor3f(1,0,1) 
    glVertex3f(0,radh,0)
    glVertex3f(0,0,0)
    glColor3f(1,1,0) 
    glVertex3f(0,0,radh)
    glVertex3f(0,0,0)
    glEnd()'''
glEnable(GL_CULL_FACE)
import ctypes
cdl=ctypes.CDLL("./acc.so")
def doDrawing():
    glColor3ub(253,190,130)
    cdl.draw()
stime=time.time()
index=0
pygame.mouse.set_pos(center)
while run:
    cstime=time.time()
    handleEvents()
    glClear(GL_COLOR_BUFFER_BIT|GL_DEPTH_BUFFER_BIT)
    doDrawingFlags()
    doDrawing()
    cetime=time.time()
    try:cttime=(cttime+cetime-cstime)*0.5
    except:cttime=cetime-cstime
    index+=1
    pg.display.flip()
    #tk.update()
    time.sleep(tgtfps)
etime=cetime
try:tk.destroy()
except:pass
pg.quit()
ttime=etime-stime
fps=1/cttime
print("Avg Fps %s in %ss"%(fps,ttime))
