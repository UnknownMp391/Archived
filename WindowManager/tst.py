import main
import pygame
import time
app=main.App()
def proc(self,event):
    if event[0]=="init":self.i=0
    if event[0]=="quit":pass
    if event[0]=="getfocus":pass
    if event[0]=="lostfocus":pass
    if event[0]=="keydown":pass
def update(self,tt):
    self.title=str(self.i)
    self.i+=1
    if self.i>255:self.i=0
    self.frame.fill((self.i%256,(self.i*3)%256,(self.i*7)%256))
win=app.addwindow((320,100),(10,10))
win.proc_event=proc
win.update=update

app()
