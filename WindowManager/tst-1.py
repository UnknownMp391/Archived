import main,wave
import pygame
import moviepy,pyaudio
from moviepy.editor import VideoFileClip,vfx
from moviepy import editor as edit
import time
app=main.App()
app.cfg.size=(1850,1000)
p = pyaudio.PyAudio()
wf=wave.open("./1.wav")
chi=True
schi=False
def cb(data,fc,ti,sts):
    global chi
    while chi:time.sleep(0.01)
    chi=True
    data = wf.readframes(fc)
    return data,pyaudio.paContinue
def proc(self,event):
    if event[0]=="init":
        self.vframe=self.frame
        self.vdofile=VideoFileClip("./1.mp4")
        self.time=0
        self.play=True
        self.stream = p.open(format=p.get_format_from_width(wf.getsampwidth()),
                    channels=wf.getnchannels(),
                    rate=wf.getframerate(),
                    output=True,
                    stream_callback=cb,
                    frames_per_buffer=int(wf.getframerate()/30))
    if event[0]=="quit":
        global schi
        schi=True
        while not chi:time.sleep(0.05)
        self.stream.stop_stream()
        self.stream.close()
        p.terminate()
    if event[0]=="getfocus":
        self.play=True
    if event[0]=="lostfocus":
        self.frame.fill((0,255,0))
        self.play=False
    if event[0]=="keydown":
        self.play=not self.play
def update(self,tt):
    global chi
    self.time+=tt
    if chi:
        chi=False
        try:self.vframe=pygame.surfarray.make_surface(self.vdofile.get_frame(self.time).swapaxes(0,1))
        except:
            self.time=0
            wf.setpos(0)
    if schi:
        print("boom")
        chi==False
    self.frame.blit(self.vframe,(0,0))
win=app.addwindow((1280,720),(10,10))
win.proc_event=proc
win.update=update
app()
