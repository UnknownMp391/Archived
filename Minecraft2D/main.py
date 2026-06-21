import pygame,os,json,random
from sys import exit
import pygame,tkinter as tnr
from pygame import draw,image,transform
from pygame.locals import QUIT,MOUSEBUTTONDOWN,MOUSEBUTTONUP,MOUSEMOTION,KEYDOWN,KEYUP,TEXTINPUT
random.seed('I hate Minecraft')
CHUCK_SZIE=16
BLOCK_SIZE=16
BLOCK_SHOW_SCALE=2
SHOW_BLOCK_W=64
SHOW_BLOCK_H=32
DATA_DIR=r'./data'
LANG_NAME='zh_CN'
BLOCK_SHOW_SIZE=int(BLOCK_SIZE*BLOCK_SHOW_SCALE)
class NoExtend():
     class ExtendError(Exception):pass
     def __init__(self):
          raise self.ExtendError
class Draw_():
     def __init__(self,screen):
          self.screen=screen
class ApplicationItem():
     def __init__(self,application):
          self.application=application
class Value():
     id=0
     playerdefaultskinpath='%s/core/default/skin.png'%DATA_DIR
     playerhanddefaultpath='%s/core/default/hand.png'%DATA_DIR
     mine=False
     place=False
     SWO=False
     SHO=False
     movecode=0
     mousepos=(0,0)
class Temp():pass
class TextureLoader(NoExtend):
     def __init__(self):
          NoExtend.__init__(self)
     def get(texturename,tid='$'):
          global Value
          name=texturename.split(':',1)[1]
          if texturename in Value.application.texture:
               return Value.application.texture[texturename]
          else:
               img_=image.load('%s/core/texture/%s.png'%(DATA_DIR,name))
               img=transform.scale(img_,(BLOCK_SHOW_SIZE,BLOCK_SHOW_SIZE))
               Value.application.texture[texturename]=img
               return Value.application.texture[texturename]
     def gets(texturenamelist,tid='$'):
          textures=[]
          for texturename in texturenamelist:
               textures.append(TextureLoader.get(texturename,tid))
          return textures
class Player(Draw_,ApplicationItem):
     name="Mcmp"
     speed=0.21
     pos=[0,-1]
     def __init__(self,application,name=None,skin=None):
          Draw_.__init__(self,application.screen)
          ApplicationItem.__init__(self,application)
          self.application=application
          self.skin=skin
          rect=self.skin.get_rect()
          self.size=(rect[2],rect[3])
          self.skinsize=(self.size[0],self.size[1])
          self.showpos=[application.W//2-self.skinsize[0]//2,application.H//2-self.skinsize[1]//2]
          if SHOW_BLOCK_W%2==0:Value.SWO=True
          if SHOW_BLOCK_H%2==0:Value.SHO=True
          if Value.SWO:self.showpos[0]-=self.size[0]//2
          if Value.SHO:self.showpos[1]-=self.size[1]//2
          self.id=Value.id
          Value.id+=1
     def draw(self):
          self.screen.blit(self.skin,self.showpos)
     def update(self):
          self.update_pos()
     def update_pos(self):
          if Value.movecode==1:Temp.playeroffest=[0,-self.speed]
          elif Value.movecode==2:Temp.playeroffest=[-self.speed,0]
          elif Value.movecode==3:Temp.playeroffest=[0,self.speed]
          elif Value.movecode==4:Temp.playeroffest=[self.speed,0]
          if Value.movecode:
               self.pos[0]+=Temp.playeroffest[0]
               self.pos[1]+=Temp.playeroffest[1]
class Thing(ApplicationItem,Draw_):
     def __init__(self,application):
          ApplicationItem.__init__(self,application)
          Draw_.__init__(self,application.screen)
class Block(Thing):
     size=[]
     def __init__(self,idname,unlocalname,texturename,body,application):
          Thing.__init__(self,application)
          self.idname=idname
          self.body=body
          self.unlocalname=unlocalname
          self.texturename=texturename
          self.nameid=unlocalname+'.name'
          if self.nameid not in application.lang:application.lang[self.nameid]=self.nameid
          self.name=application.lang[self.nameid]
          self.texture=TextureLoader.gets(self.texturename)
          for texture in self.texture:
               rect=texture.get_rect()
               self.size.append((rect[2],rect[3]))
     def draw(self,x,y):
          #print(self.idname,x,y)
          self.screen.blit(self.texture[0],(x*BLOCK_SHOW_SIZE-BLOCK_SHOW_SIZE*2,y*BLOCK_SHOW_SIZE-BLOCK_SHOW_SIZE*10))
class Item(Thing):
     def __init__(self,idname,unlocalname,texturename,application):
          Thing.__init__(self,application)
          self.idname=idname
          self.unlocalname=unlocalname
          self.texturename=texturename
          self.nameid=unlocalname+'.name'
          if self.nameid not in application.lang:application.lang[self.nameid]=self.nameid
          self.name=application.lang[self.nameid]
          self.texture=TextureLoader.get(self.texturename)
class Map(ApplicationItem,Draw_):
     data=[]
     def __init__(self,application):
          ApplicationItem.__init__(self,application)
          Draw_.__init__(self,application.screen)
          bs=list(self.application.block.keys())
          for y in range(SHOW_BLOCK_H):
               self.data.append([])
               for x in range(SHOW_BLOCK_W):self.data[y].append([[x,y],bs[random.randint(0,len(bs)-1)]])
          #print(self.data)
     def draw(self):
          for y in range(len(self.data)):
               for x in range(len(self.data[y])):
                    cbd=self.data[y][x]
                    cb=cbd[1]
                    pos=cbd[0]
                    ppos=self.application.player.pos
                    ox=pos[0]-ppos[0]
                    oy=pos[1]-ppos[1]
                    self.application.block[cb].draw(ox+SHOW_BLOCK_W//2+1,oy+SHOW_BLOCK_W//2+1)
class Hand(Draw_,ApplicationItem):
     def __init__(self,texture,player,application):
          Draw_.__init__(self,application.screen)
          ApplicationItem.__init__(self,application)
          self.texture=transform.scale(texture,(BLOCK_SHOW_SIZE//2,BLOCK_SHOW_SIZE//2))
          self.cnstoffset=BLOCK_SHOW_SIZE//4
          self.player=player
          self.playeroffset=self.player.skinsize[0]//4
          print(self.playeroffset)
          self.textureoffset=self.texture.get_rect()[2]//2
          self.face=0
     def draw(self):
          if self.face==0:self.screen.blit(self.texture,(self.player.showpos[0]+self.playeroffset*2-self.textureoffset,self.player.showpos[1]-self.cnstoffset))
          elif self.face==1:self.screen.blit(self.texture,(self.player.showpos[0]+self.playeroffset*2+self.textureoffset,self.player.showpos[1]+self.textureoffset+self.playeroffset-self.textureoffset))
          elif self.face==2:self.screen.blit(self.texture,(self.player.showpos[0]+self.playeroffset*2-self.textureoffset,self.player.showpos[1]+self.playeroffset*2+self.cnstoffset))
          elif self.face==3:self.screen.blit(self.texture,(self.player.showpos[0]-self.cnstoffset,self.player.showpos[1]+self.textureoffset+self.playeroffset-self.textureoffset))
     def update(self):
          mpos=Value.mousepos
          if mpos[0]<self.application.HW:
               if mpos[1]<self.application.HH:
                    if mpos[0]>mpos[1]:self.face=0
                    else:self.face=3
               else:
                    if mpos[0]>mpos[1]:self.face=2
                    else:self.face=3
          if mpos[0]>self.application.HW:
               if mpos[1]<self.application.HH:
                    if mpos[0]>mpos[1]:self.face=1
                    else:self.face=0
               else:
                    if mpos[0]>mpos[1]:self.face=1
                    else:self.face=2
class Application():
     lang={}
     block={}
     item={}
     texture={}
     def __init__(self,w,h):
          pygame.init()
          pygame.display.set_caption('classies-0.1.1')
          Value.application=self
          self.screen=pygame.display.set_mode((w,h))
          self.W=w
          self.HW=self.W//2
          self.H=h
          self.HH=self.H//2
          #modlists=os.listdir('./%s/mods'%DATA_DIR)
          blocks=os.listdir(r'%s/core/block'%DATA_DIR)
          items=os.listdir(r'%s/core/item'%DATA_DIR)
          auto_block=os.listdir(r'%s/core/texture'%DATA_DIR)
          lang=open(r'%s/core/lang/%s.json'%(DATA_DIR,LANG_NAME),encoding='utf-8')
          for l in lang.readlines():
               l=l.strip('\r\n')
               ls=l.split('=',1)
               self.lang[ls[0]]=ls[1]
          for block in blocks:
               bif=open(r'%s/core/block/%s'%(DATA_DIR,block),encoding='utf-8')
               bi=json.load(bif)
               b=Block(bi['name']['idname'],bi['name']['unlocal'],bi['texture'],bi['body'],self)
               self.block[':'.join(bi['name']['idname'])]=b
               bif.close()
          for item in items:
               iif=open(r'%s/core/item/%s'%(DATA_DIR,item),encoding='utf-8')
               ii=json.load(iif)
               i=Item(ii['name']['idname'],ii['name']['unlocal'],ii['texture'],self)
               self.item[':'.join(ii['name']['idname'])]=i
               iif.close()
          """for ab in auto_block:
               abl=ab.split('.',2)
               if abl[1]=='png':
                    if abl[0].endswith('_auto_block'):
          """
          skin=image.load(Value.playerdefaultskinpath)
          skin=transform.scale(skin,(BLOCK_SHOW_SIZE,BLOCK_SHOW_SIZE))
          Value.playerskindefault=skin
          hand=image.load(Value.playerhanddefaultpath)
          hand=transform.scale(hand,(BLOCK_SHOW_SIZE//8,BLOCK_SHOW_SIZE//8))
          Value.playerhanddefault=hand
     def __call__(self,*args,**kwds):
          self.player=Player(self,'Mcmp',Value.playerskindefault)
          self.map=Map(self)
          self.hand=Hand(Value.playerhanddefault,self.player,self)
          self.run=True
          while self.run:
               for event in pygame.event.get():
                    #print('[event@1:*]',event)
                    if event.type==QUIT:
                         self.run=False
                         break
                    elif event.type==MOUSEMOTION:Value.mousepos=event.pos
                    elif event.type==KEYDOWN:   
                         if event.unicode=="w":Value.movecode=1
                         elif event.unicode=="a":Value.movecode=2
                         elif event.unicode=="s":Value.movecode=3
                         elif event.unicode=="d":Value.movecode=4
                    elif event.type==KEYUP:
                         if event.unicode in "wasd":Value.movecode=0
                    elif event.type==MOUSEBUTTONDOWN:
                         if event.button==1:Value.mine=True
                         if event.button==3:Value.place=True
                    elif event.type==MOUSEBUTTONUP:Value.mine=Value.place=False
               self.screen.fill((0,222,255))
               self.map.draw()
               self.player.draw()
               self.player.update()
               self.hand.draw()
               self.hand.update()
               pygame.display.update()
          pygame.quit()





Application(int(SHOW_BLOCK_W*BLOCK_SHOW_SIZE),int(SHOW_BLOCK_H*BLOCK_SHOW_SIZE))()
