#!/bin/python3
import pygame,random
from pygame.locals import *
import tkinter as tnr
class Window:
    def __init__(self,img=(1,1),pos=(0,0)):
        self.x,self.y=pos
        if type(img)==tuple:self.frame=pygame.surface.Surface(img)
        elif type(img)==str:
            try:self.frame=pygame.image.load(img)
            except:self.frame=pygame.surface.Surface(img)
        else:self.frame=img
        self.w,self.h=self.frame.get_rect()[2:]
    def update(self,self1):pass
    def proc_close(self,self1):pass
class App:
    def __init__(self):
        try:
            pygame.init()
            self.size=self.cfg.size
            self.fps=self.cfg.fps
            self.screen=pygame.display.set_mode(self.size)
            self.clock=pygame.time.Clock()
            self.curpos=(0,0)
            self.curx,self.cury=self.curpos
            #self.lcurpos=self.curpos
            self.mouse=[False,False,False,False,False]
            self.mouseclick=[False,False,False,False,False]
            self.fixfps_count=0
            self.fixfps_max=self.fps
            self.tk=tnr.Tk()
            self.fpsl=tnr.Label(self.tk,text="0",anchor="w")
            self.fpsl.pack(fill="x",expand=False)
        except:
            pygame.quit()
            raise
    def __call__(self):
        try:
            self.run=True
            self.init()
            while self.run:
                for event in pygame.event.get():
                    #print(event)
                    if event.type==QUIT:
                        self.run=False
                        break
                    if event.type==MOUSEMOTION:
                        self.curpos=event.pos
                        self.curx,self.cury=self.curpos
                    if event.type==KEYDOWN:
                        if event.unicode=="n":
                            self._creatw()
                    if event.type==MOUSEBUTTONUP:
                        self.mouse[event.button-1]=False
                        self.mouseclick[event.button-1]=False
                    if event.type==MOUSEBUTTONDOWN:
                        self.mouse[event.button-1]=True
                        self.mouseclick[event.button-1]=True
                self.screen.fill(self.cfg.bgc)
                self.draw()
                self.mouseclick=[False,False,False,False,False]
                pygame.display.update()
                self.tk.update()
                self.clock.tick(self.fps)
                self.fixfps_count+=1
                if self.fixfps_count>=self.fixfps_max:
                    self.fps-=(self.clock.get_fps()-self.cfg.fps)
                    self.fixfps_count=0
                    self.fpsl["text"]=str(round(self.clock.get_fps(),2))
        except:
            pygame.quit()
            try:self.tk.destroy()
            except:pass
            raise
        else:
            pygame.quit()
            try:self.tk.destroy()
            except:pass
    def de_over(self,x,y,obj):
        x1,x2=obj.x,obj.x+obj.w
        y1,y2=obj.y,obj.y+self.cfg.titleh
        if x>=x1 and x<=x2 and y>=y1 and y<=y2:return True
        else:return False
        return False
    class cfg:
        size=(1280,768)
        fps=64
        xgap=10
        ygap=10
        titleh=32
        titlec=(255,255,255)
        closebc=(255,0,0)
        bgc=(0,0,0)
        closebw=32
        closebh=32
        closebgap=20
    def init(self):
        self.moving=False
        self.dismove=False
        self.moveoffest=(0,0)
        self.curobj=None
        self.objs=[]
        self._creatw()
    def _creatw(self):
        o1=Window("./1.png",(random.randint(0,self.size[0]),random.randint(0,self.size[1])))
        self.objs.append(o1)
        o1=Window((40,40),(random.randint(0,self.size[0]),random.randint(0,self.size[1])))
        self.objs.append(o1)
    def draw(self):
        if not self.moving:
            if self.mouseclick[0]:
                choose=None
                for obj in self.objs:
                    if self.de_over(self.curx,self.cury,obj):
                        choose=obj
                        break
                if choose==None:
                    self.curobj=None  
                elif self.curobj!=choose:
                    self.curobj=choose
                    self.objs.remove(choose)
                    self.objs.insert(0,choose)
                if self.curobj!=None:
                    relx=self.curx-self.curobj.x
                    rely=self.cury-self.curobj.y
                    #print(self.curobj.w-relx)
                    if self.curobj.w-relx>=self.cfg.closebw or rely>=self.cfg.closebh or self.curobj.w<=self.cfg.closebw+self.cfg.closebgap:
                        self.moving=True
                        self.moveoffest=relx,rely
                    else:
                        self.dismove=True
                        if not self.curobj.proc_close(self.curobj):
                            self.objs.remove(self.curobj)
                            if len(self.objs)>0:
                                self.curobj=self.objs[0]
                            else:
                                self.curobj=None
        else:
            if self.mouse[0]:
                if self.curobj!=None and not self.dismove:
                    self.curobj.x=self.curx-self.moveoffest[0]
                    self.curobj.y=self.cury-self.moveoffest[1]
            else:
                self.moving=False
                self.dismove=False
        cnt=len(self.objs)-1
        while cnt>=0:
            pygame.draw.rect(self.screen,self.cfg.titlec,(self.objs[cnt].x,self.objs[cnt].y,self.objs[cnt].w,self.cfg.titleh))
            if self.objs[cnt].w>self.cfg.closebw+self.cfg.closebgap:pygame.draw.rect(self.screen,self.cfg.closebc,(self.objs[cnt].x+self.objs[cnt].w-self.cfg.closebw,self.objs[cnt].y,self.cfg.closebw,self.cfg.closebh))
            self.screen.blit(self.objs[cnt].frame,(self.objs[cnt].x,self.objs[cnt].y+self.cfg.titleh))
            self.objs[cnt].update(self.objs[cnt])
            cnt-=1
app=App()
app()
