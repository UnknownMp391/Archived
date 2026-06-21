#!/bin/python3
import pygame,random,time
from pygame.locals import *
import tkinter as tnr
class Window:
    root=None
    def __init__(self,*args,**kwds):
        self.reset(*args,**kwds)
    def update(self,self1,tt):pass
    def proc_event(self,self1,event):pass
    def resize(self,size):
        self.w,self.h=size
        of=self.frame
        self.frame=pygame.surface.Surface(size)
        self.frame.blit(of,(0,0))
    def reset(self,img=(1,1),pos=(0,0),title="Window"):
        self.x,self.y=pos
        self.title=title
        if type(img)==tuple:self.frame=pygame.surface.Surface(img)
        elif type(img)==str:
            try:self.frame=pygame.image.load(img)
            except:self.frame=pygame.surface.Surface(img)
        else:self.frame=img
        self.w,self.h=self.frame.get_rect()[2:]
class App:
    def __init__(self):
        try:
            pygame.init()
            pygame.font.init()
            self.cfg=self.Cfg(self)
            self.clock=pygame.time.Clock()
            self.curpos=(0,0)
            self.curx,self.cury=self.curpos
            self.mouse=[False,False,False,False,False]
            self.mouseclick=[False,False,False,False,False]
            self.init()
        except:
            pygame.quit()
            raise
    def __call__(self):
        self.postinit()
        self.size=self.cfg.size
        self.fps=self.cfg.fps
        self.screen=pygame.display.set_mode(self.size)
        pygame.display.set_caption(self.cfg.gtitle)
        try:
            self.run=True
            self.curtime=self.oldtime=time.time()
            while self.run:
                for event in pygame.event.get():
                    if event.type==QUIT:
                        self.run=False
                        break
                    if event.type==MOUSEMOTION:
                        self.curpos=event.pos
                        self.curx,self.cury=self.curpos
                        if self.curobj:
                            x,y=event.pos[0]-self.curobj.x,event.pos[1]-self.curobj.y-self.cfg.titleh
                            if x>=0 and y>=0:self.curobj.proc_event(self.curobj,("mousemotion",(x,y),event.rel,event.buttons))
                    if event.type==KEYDOWN:
                        if self.curobj:self.curobj.proc_event(self.curobj,("keydown",event.unicode,event.key,event.mod,event.scancode))
                    if event.type==KEYUP:
                        if self.curobj:self.curobj.proc_event(self.curobj,("keyup",event.unicode,event.key,event.mod,event.scancode))
                    if event.type==MOUSEBUTTONUP:
                        self.mouse[event.button-1]=False
                        self.mouseclick[event.button-1]=False
                        if self.curobj:
                            x,y=event.pos[0]-self.curobj.x,event.pos[1]-self.curobj.y-self.cfg.titleh
                            if x>=0 and y>=0:self.curobj.proc_event(self.curobj,("mouseup",(x,y),event.button))
                    if event.type==MOUSEBUTTONDOWN:
                        self.mouse[event.button-1]=True
                        self.mouseclick[event.button-1]=True
                        if self.curobj:
                            x,y=event.pos[0]-self.curobj.x,event.pos[1]-self.curobj.y-self.cfg.titleh
                            if x>=0 and y>=0:self.curobj.proc_event(self.curobj,("mousedown",(x,y),event.button))
                self.screen.fill(self.cfg.bgc)
                self.draw()
                self.mouseclick=[False,False,False,False,False]
                pygame.display.update()
                self.clock.tick(self.fps)
        except:
            self.postquit()
            pygame.quit()
            try:self.tk.destroy()
            except:pass
            raise
        else:
            self.postquit()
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
    def addwindow(self,*args,**kwds):
        window=Window(*args,**kwds)
        window.root=self
        self.objs.append(window)
        return window
    def renfont(self,text,fc,bc=None):
        return self.cfg.font.render(text,False,fc,bc)
    def sizefont(self,text):return self.cfg.font.size(text)
    class Cfg:
        gtitle="Wm"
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
        fontname="simhei"
        fontsize=20
        titlehgap=8
        titlewgap=3
        resizegap=8
        closert="Close"
        def __init__(self,root):
            self.root=root
            self.font=pygame.font.SysFont(self.fontname,self.fontsize,bold=False,italic=False)
            self.closebw=self.closebh=self.titleh=self.font.get_height()+self.titlehgap*2
    def init(self):
        self.moving=False
        self.dismove=False
        self.resizing=False
        self.resizemode=-1
        self.resizerawx=0
        self.resizerawy=0
        self.resizerawcx=0
        self.resizerawcy=0
        self.resizetx=0
        self.resizety=0
        self.resizecx=0
        self.resizecy=0
        self.resizeoffest=0
        self.moveoffest=(0,0)
        self.curobj=None
        self.menuing=False
        self.menupos=(0,0)
        self.objs=[]
        self.flag_closet=False
    def postinit(self):
        for obj in self.objs:
            obj.proc_event(obj,("init",))
    def postquit(self):
        for obj in self.objs:
            obj.proc_event(obj,("quit",))
    def draw(self):
        if not (self.moving or self.menuing or self.resizing):
            if self.mouseclick[0] or self.mouseclick[2]:
                choose=self.curobj
                for obj in self.objs:
                    if self.de_over(self.curx,self.cury,obj):
                        choose=obj
                        break
                if choose==None:
                    self.curobj=None  
                if self.curobj!=choose:
                    if self.curobj:self.curobj.proc_event(self.curobj,("lostfocus",))
                    self.curobj=choose
                    if self.curobj:self.curobj.proc_event(self.curobj,("getfocus",))
                    self.objs.remove(choose)
                    self.objs.insert(0,choose)
                if self.curobj!=None and not self.resizing:
                    relx=self.curx-self.curobj.x
                    rely=self.cury-self.curobj.y
                    if rely>=-self.cfg.resizegap and rely<=self.curobj.h+self.cfg.titleh+self.cfg.resizegap:
                        self.resizerawx=self.curobj.x
                        self.resizerawy=self.curobj.y
                        self.resizerawcx=self.curx
                        self.resizerawcx=self.cury
                        if relx>=-self.cfg.resizegap and relx<=self.cfg.resizegap:
                            self.resizing=True
                            self.resizemode=0
                            self.resizetx=self.curobj.x+self.curobj.w
                            self.resizety=self.curobj.y+self.curobj.h+self.cfg.titleh
                            self.resizecx=self.curobj.x
                            self.resizecy=self.curobj.y
                            self.resizeoffest=relx
                        elif relx-self.curobj.w>=-self.cfg.resizegap and relx-self.curobj.w<=self.cfg.resizegap:
                            self.resizing=True
                            self.resizemode=2
                            self.resizetx=self.curobj.x
                            self.resizety=self.curobj.y
                            self.resizecx=self.curobj.x+self.curobj.w
                            self.resizecy=self.curobj.y+self.curobj.h+self.cfg.titleh
                            self.resizeoffest=relx-self.curobj.w
                    if not self.resizing:
                        if relx>=-self.cfg.resizegap and rely<=self.curobj.w+self.cfg.resizegap:
                            self.resizerawx=self.curobj.x
                            self.resizerawy=self.curobj.y
                            self.resizerawcx=self.curx
                            self.resizerawcx=self.cury
                            if rely>=-self.cfg.resizegap and rely<=self.cfg.resizegap:
                                self.resizing=True
                                self.resizemode=3
                                self.resizetx=self.curobj.x+self.curobj.w
                                self.resizety=self.curobj.y+self.curobj.h+self.cfg.titleh
                                self.resizecx=self.curobj.x
                                self.resizecy=self.curobj.y
                                self.resizeoffest=rely
                            elif rely-self.cfg.titleh-self.curobj.h>=-self.cfg.resizegap and rely-self.cfg.titleh-self.curobj.h<=self.cfg.resizegap:
                                self.resizing=True
                                self.resizemode=1
                                self.resizetx=self.curobj.x
                                self.resizety=self.curobj.y
                                self.resizecx=self.curobj.x+self.curobj.w
                                self.resizecy=self.curobj.y+self.curobj.h+self.cfg.titleh
                                self.resizeoffest=rely-self.curobj.h-self.cfg.titleh
                                
                if not self.resizing and self.curobj!=None:
                    if self.de_over(self.curx,self.cury,obj):
                        if not self.dismove and (self.curobj.w-relx>=self.cfg.closebw or rely>=self.cfg.closebh) or self.curobj.w<=self.cfg.closebw+self.cfg.closebgap:
                            self.moving=True
                            self.moveoffest=relx,rely
                        else:
                            if not self.curobj.proc_event(self.curobj,("quit",)):
                                self.objs.remove(self.curobj)
                                if len(self.objs)>0:
                                    self.curobj=self.objs[0]
                                    self.dismove=False
                                else:
                                    self.curobj=None
        else:
            if self.mouse[0]:
                if self.curobj!=None and not self.dismove and not self.menuing:
                    if self.moving:
                        self.curobj.x=self.curx-self.moveoffest[0]
                        self.curobj.y=self.cury-self.moveoffest[1]
                if self.resizing:
                    if self.resizemode==0:
                        if self.curx<self.resizetx:self.resizecx=self.curx-self.resizeoffest
                    elif self.resizemode==2:
                        if self.curx>self.resizetx:self.resizecx=self.curx-self.resizeoffest
                    elif self.resizemode==3:
                        if self.cury<self.resizety-self.cfg.titleh:self.resizecy=self.cury-self.resizeoffest
                    elif self.resizemode==1:
                        if self.cury>self.resizety+self.cfg.titleh:self.resizecy=self.cury-self.resizeoffest
            else:
                self.moving=False
                self.dismove=False
                if self.resizing:
                    if self.curobj!=None:
                        if self.resizemode==0 or self.resizemode==3:
                            self.curobj.x=self.resizecx
                            self.curobj.y=self.resizecy
                        self.curobj.resize((abs(self.resizetx-self.resizecx),abs(self.resizety-self.resizecy)-self.cfg.titleh))
                    self.resizing=False
            if self.mouseclick[0]:
                self.menuing=False
                self.dismove=False
                self.moving=False
                if self.flag_closet:
                    self.flag_closet=False
                    if not self.curobj.proc_event(self.curobj,("quit",)):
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
        self.curtime=time.time()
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
                closets=self.sizefont(self.cfg.closert)
                if closets[0]>=width:width=closets[0]
                height+=self.cfg.titlehgap*2+closets[1]
                pygame.draw.rect(self.screen,self.cfg.titleac,(self.menupos[0],self.menupos[1],width+self.cfg.titlewgap*2,height))
                x,y=self.menupos[0]+self.cfg.titlewgap,self.menupos[1]+(0*2+1)*self.cfg.titlehgap
                if self.de_over_num(self.curx,self.cury,x,y,*self.sizefont(self.cfg.closert)):
                    self.screen.blit(self.renfont(self.cfg.closert,self.cfg.fontc,self.cfg.titlec),(x,y))
                    self.flag_closet=True
                else:
                    self.screen.blit(self.renfont(self.cfg.closert,self.cfg.fontc,self.cfg.titleac),(x,y))
                    self.flag_closet=False
            elif self.resizing:
                pygame.draw.line(self.screen,self.cfg.titleac,(self.resizecx,self.resizecy),(self.resizetx,self.resizecy))
                pygame.draw.line(self.screen,self.cfg.titleac,(self.resizecx,self.resizety),(self.resizetx,self.resizety))
                pygame.draw.line(self.screen,self.cfg.titleac,(self.resizecx,self.resizecy),(self.resizecx,self.resizety))
                pygame.draw.line(self.screen,self.cfg.titleac,(self.resizetx,self.resizecy),(self.resizetx,self.resizety))

            self.objs[cnt].update(self.objs[cnt],self.curtime-self.oldtime)
            self.oldtime=self.curtime
            cnt-=1
if __name__=="__main__":
    app=App()
    app.cfg.size=(800,600)
    def proc(self,event):
        if event[0]=="init":self.i=0
        if event[0]=="quit":pass
        if event[0]=="getfocus":pass
        if event[0]=="lostfocus":pass
        if event[0]=="keydown":pass
    def update(self,tt):
        self.title=str(self.i)
        self.i+=1
        self.frame.fill((100,240,230))
    win=app.addwindow((320,100),(200,200))
    win.proc_event=proc
    win.update=update
    app()
