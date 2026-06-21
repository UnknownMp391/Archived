#!/bin/python3
import pygame,random
from pygame.locals import *
import tkinter as tnr
class Window:
    root=None
    def __init__(self,img=(1,1),pos=(0,0),title="Window"):
        self.x,self.y=pos
        self.title=title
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
            pygame.font.init()
            self.cfg=self.Cfg(self)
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
    def de_over_num(self,x,y,ox,oy,ow,oh):
        x1,x2=ox,ox+ow
        y1,y2=oy,oy+self.cfg.titleh
        if x>=x1 and x<=x2 and y>=y1 and y<=y2:return True
        else:return False
        return False
    def _creatw(self):
        self.addwindow("./1.png",(random.randint(0,self.size[0]),random.randint(0,self.size[1])))
        self.addwindow((40,40),(random.randint(0,self.size[0]),random.randint(0,self.size[1])))
    def addwindow(self,*args,**kwds):
        window=Window(*args,**kwds)
        window.root=self
        self.objs.append(window)
    def renfont(self,text,fc,bc=None):
        return self.cfg.font.render(text,False,fc,bc)
    def sizefont(self,text):return self.cfg.font.size(text)
    class Cfg:
        size=(1280,768)
        fps=64
        xgap=10
        ygap=10
        titlec=(200,200,200)
        titleac=(255,255,255)
        closebc=(255,0,0)
        fontc=(10,10,10)
        bgc=(0,0,0)
        closebgap=20
        fontname="notoserifcjksc"
        fontsize=20
        titlehgap=8
        titlewgap=3
        def __init__(self,root):
            self.root=root
            self.font=pygame.font.SysFont(self.fontname,self.fontsize,bold=False,italic=False)
            self.closebw=self.closebh=self.titleh=self.font.get_height()+self.titlehgap*2
    def init(self):
        self.moving=False
        self.dismove=False
        self.moveoffest=(0,0)
        self.curobj=None
        self.menuing=False
        self.menupos=(0,0)
        self.objs=[]
        self.flag_closet=False
        self._creatw()
    def draw(self):
        if not (self.moving or self.menuing):
            if self.mouseclick[0] or self.mouseclick[2]:
                choose=self.curobj
                for obj in self.objs:
                    if self.de_over(self.curx,self.cury,obj):
                        choose=obj
                        break
                if choose==None:
                    self.curobj=None  
                if self.curobj!=choose:
                    self.curobj=choose
                    self.objs.remove(choose)
                    self.objs.insert(0,choose)
                if self.curobj!=None and self.de_over(self.curx,self.cury,obj):
                    relx=self.curx-self.curobj.x
                    rely=self.cury-self.curobj.y
                    #print(self.curobj.w-relx)
                    if (self.curobj.w-relx>=self.cfg.closebw or rely>=self.cfg.closebh) or self.curobj.w<=self.cfg.closebw+self.cfg.closebgap:
                        self.moving=True
                        self.moveoffest=relx,rely
                    else:
                        #self.dismove=True
                        if not self.curobj.proc_close(self.curobj):
                            self.objs.remove(self.curobj)
                            if len(self.objs)>0:
                                self.curobj=self.objs[0]
                                self.dismove=False
                            else:
                                self.curobj=None
        else:
            if self.mouse[0]:
                if self.curobj!=None and not self.dismove and not self.menuing:
                    self.curobj.x=self.curx-self.moveoffest[0]
                    self.curobj.y=self.cury-self.moveoffest[1]
            else:
                self.moving=False
                self.dismove=False
            if self.mouseclick[0]:
                self.menuing=False
                self.dismove=False
                self.moving=False
                if self.flag_closet:
                    self.flag_closet=False
                    if not self.curobj.proc_close(self.curobj):
                        self.objs.remove(self.curobj)
                        self.moving=False
                        self.dismove=False
                        if len(self.objs)>0:
                            self.curobj=self.objs[0]
                        else:
                            self.curobj=None
        if self.mouseclick[2] and self.curobj:
            if self.de_over(self.curx,self.cury,self.curobj):
                self.menupos=self.curpos
                self.menuing=True
                self.dismove=True
        cnt=len(self.objs)-1
        while cnt>=0:
            if self.curobj==self.objs[cnt]:
                pygame.draw.rect(self.screen,self.cfg.titleac,(self.objs[cnt].x,self.objs[cnt].y,self.objs[cnt].w,self.cfg.titleh))
                fnt=self.cfg.font.render(self.objs[cnt].title,False,self.cfg.fontc,self.cfg.titleac)
                self.screen.blit(fnt,(self.objs[cnt].x+self.cfg.titlewgap,self.objs[cnt].y+self.cfg.titlehgap),(0,0,self.objs[cnt].w-self.cfg.titlewgap,self.cfg.titleh))
            else:
                pygame.draw.rect(self.screen,self.cfg.titlec,(self.objs[cnt].x,self.objs[cnt].y,self.objs[cnt].w,self.cfg.titleh))
                fnt=self.cfg.font.render(self.objs[cnt].title,False,self.cfg.fontc,self.cfg.titlec)
                self.screen.blit(fnt,(self.objs[cnt].x+self.cfg.titlewgap,self.objs[cnt].y++self.cfg.titlehgap),(0,0,self.objs[cnt].w-self.cfg.titlewgap,self.cfg.titleh))
            if self.objs[cnt].w>self.cfg.closebw+self.cfg.closebgap:pygame.draw.rect(self.screen,self.cfg.closebc,(self.objs[cnt].x+self.objs[cnt].w-self.cfg.closebw,self.objs[cnt].y,self.cfg.closebw,self.cfg.closebh))
            self.screen.blit(self.objs[cnt].frame,(self.objs[cnt].x,self.objs[cnt].y+self.cfg.titleh))
            if self.menuing and self.curobj==self.objs[cnt]:
                width=0
                height=0
                closert="关闭"
                closets=self.sizefont(closert)
                if closets[0]>=width:width=closets[0]
                height+=self.cfg.titlehgap*2+closets[1]
                pygame.draw.rect(self.screen,self.cfg.titleac,(self.menupos[0],self.menupos[1],width+self.cfg.titlewgap*2,height))
                x,y=self.menupos[0]+self.cfg.titlewgap,self.menupos[1]+(0*2+1)*self.cfg.titlehgap
                if self.de_over_num(self.curx,self.cury,x,y,*self.sizefont(closert)):
                    self.screen.blit(self.renfont(closert,self.cfg.fontc,self.cfg.titlec),(x,y))
                    self.flag_closet=True
                else:self.screen.blit(self.renfont(closert,self.cfg.fontc,self.cfg.titleac),(x,y))
            self.objs[cnt].update(self.objs[cnt])
            cnt-=1
app=App()
app()
