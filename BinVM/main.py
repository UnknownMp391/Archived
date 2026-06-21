#!/bin/python3
import time
inp="1.code"
lasttime=time.time()
def init():
    global ax,bx,cx,dx,cmpr,cptr,erron,stp,vcptr
    start=0
    ax=0
    bx=0
    cx=0
    dx=0
    cmpr=0
    cptr=0
    erron=0
    stp=start
    vcptr=0

f=open(inp,"rb")
rdata=f.read()
f.close()
data=[]
for i in rdata:data.append(i)
init()
run=True
cptr=stp
logindex=0
logg=True
def warp(intv):return intv
def log(*args,**kwds):
    if logg:
        global logindex,cptr
        print(logindex,cptr,"Log:",*args,**kwds)
        logindex+=1
def read(count=1,add=True,data=data):
    global ax,bx,cx,dx,cmpr,cptr,erron,stp
    global cptr
    d=data[cptr:cptr+count]
    if len(d)==1:d=d[0]
    log("Read",cptr,cptr+count,d)
    if add:cptr+=count
    return d
def get(addr,count,data=data):
    global ax,bx,cx,dx,cmpr,cptr,erron,stp
    dt=data[addr:addr+count]
    out=0
    po=1
    for i in reversed(dt):
        out+=i*po
        po*=2
    return warp(out)
def setv(addr,dst,leng,data=data):
    global ax,bx,cx,dx,cmpr,cptr,erron,stp
    dst%=2**leng
    o=[]
    while dst<=255:
        o.append(data%16)
        dst=dst//16
    o.append(dst)
    for i in range(len(o)-leng):o.append(0)
    o=reversed(o)
    data[addr:addr+len(o)]=o
def read1(count=1,add=True,data=data):
    global vcptr
    global ax,bx,cx,dx,cmpr,cptr,erron,stp
    d=data[vcptr:vcptr+count]
    if len(d)==1:d=d[0]
    log("Read1",vcptr,vcptr+count,d)
    if add:vcptr+=count
    return d
def getval(add=True,ext=False):
    global cptr,vcptr
    global ax,bx,cx,dx,cmpr,cptr,erron,stp
    vcptr=cptr
    srcreg=read1()
    log("Source register",srcreg)
    if srcreg==0:src=ax;srcflag=[srcreg]
    elif srcreg==1:src=bx;srcflag=[srcreg]
    elif srcreg==2:src=cx;srcflag=[srcreg]
    elif srcreg==3:src=dx;srcflag=[srcreg]
    elif srcreg==4:src=cmpr;srcflag=[srcreg]
    elif srcreg==5:src=cptr;srcflag=[srcreg]
    elif srcreg==6:src=erron;srcflag=[srcreg]
    elif srcreg==7:src=stp;srcflag=[srcreg]
    elif srcreg==250:src=read1(1);srcflag=[srcreg,src]
    elif srcreg==251:src=read1(2);srcflag=[srcreg,src]
    elif srcreg==252:src=read1(3);srcflag=[srcreg,src]
    elif srcreg==253:src=read1(4);srcflag=[srcreg,src]
    elif srcreg==254:
        memt=read1()
        memat=memt//16
        memdt=memt%16
        if memat==0:addr=read1(1)
        elif memat==0:addr=read1(1)
        elif memat==0:addr=read1(1)
        elif memat==0:addr=read1(1)
        else:return None,1
        if memdt==0:src=get(addr,1);srcflag=[srcreg,src,memat,memdt,addr]
        elif memdt==1:src=get(addr,2);srcflag=[srcreg,src,memat,memdt,addr]
        elif memdt==2:src=get(addr,4);srcflag=[srcreg,src,memat,memdt,addr]
        elif memdt==3:src=get(addr,8);srcflag=[srcreg,src,memat,memdt,addr]
        else:return None,2
    else:return None,0
    if add:cptr=vcptr
    log("Get",cptr,srcreg,src)
    if ext:return src,srcflag
    else:return src
def setval(dst,add=True):
    global ax,bx,cx,dx,cmpr,cptr,erron,stp
    global cptr
    log("Set",dst)
    vcptr=cptr
    srcreg=read1()
    log("Target register",srcreg)
    if srcreg==0:ax=dst
    elif srcreg==1:bx=dst
    elif srcreg==2:cx=dst
    elif srcreg==3:dx=dst
    elif srcreg==4:cmpr=dst
    elif srcreg==5:cptr=dst
    elif srcreg==6:erron=dst
    elif srcreg==7:stp=dst
    elif srcreg==250:src=read1(1)
    elif srcreg==251:src=read1(2)
    elif srcreg==252:src=read1(3)
    elif srcreg==253:src=read1(4)
    elif srcreg==254:
        memt=read1()
        memat=memt//16
        memdt=memt%16
        if memat==0:addr=read1(1)
        elif memat==0:addr=read1(1)
        elif memat==0:addr=read1(1)
        elif memat==0:addr=read1(1)
        else:return None,1
        if memdt==0:setv(addr,dst,1)
        elif memdt==1:setv(addr,dst,1)
        elif memdt==2:setv(addr,dst,1)
        elif memdt==3:setv(addr,dst,1)
        else:return None,2
    else:return None,0
    if add:cptr=vcptr+1;
    return True
def setat(flg,tgt):
    global ax,bx,cx,dx,cmpr,cptr,erron,stp
    if len(flg)==1:
        if flg[0]==0:ax=tgt
        elif flg[0]==1:bx=tgt
        elif flg[0]==2:cx=tgt
        elif flg[0]==3:dx=tgt
        elif flg[0]==4:cmpr=tgt
        elif flg[0]==5:cptr=tgt
        elif flg[0]==6:erron=tgt
        elif flg[0]==7:stp=tgt
    elif len(flg)==4:
        setv(flg[4],tgt,flg[2])
while run:
    cmd=read()
    log("Call",cptr-1,cmd)
    if cmd==0:log("NOP")
    elif cmd==1:
        log("MOV")
        d=getval()
        log("MOV Src",d)
        setval(d)
    elif cmd==2:
        log("INT")
        intn=getval()
        if intn==0:
            log("INT power")
            if ax==0:log("INT power getstat !pass")
            elif ax==1:log("INT power stop",bx);break
            elif ax==2:
                log("INT power restart")
                cptr=stp
            elif ax==3:
                log("INT power reset")
                init()
                cptr=stp
        elif intn==1:
            log("INT base IO")
            if ax==0:
                log("INT base IO output char",bx)
                print(chr(bx),end="")
            elif ax==1:
                log("INT base IO output section length",bx,cx,bx+cx)
                for i in range(bx,bx+cx):print(chr(data[i]),end="")
            elif ax==2:
                log("INT base IO output section pos",bx,cx,cx-bx)
                for i in range(bx,cx):print(print(data[i]),end="")
    elif cmd==3:
        log("JMP")
        tpos=getval()
        cptr=tpos
    elif cmd==4:
        log("ADD")
        src=getval()
        log("ADD src",src)
        dst,flg=getval(False,ext=True)
        log("ADD dst",dst)
        tgt=src+dst
        log("ADD result",tgt)
        setat(flg,tgt)
        cptr+=1
    elif cmd==5:
        log("SUB")
        src=getval()
        log("SUB src",src)
        dst,flg=getval(False,ext=True)
        log("SUB dst",dst)
        tgt=dst-src
        log("SUB result",tgt)
        setat(flg,tgt)
        cptr+=1
    else:log("END");break
    ctime=time.time()
    tt=ctime-lasttime
    lasttime=ctime
    log("Cur register",ax,bx,cx,dx,cmpr,cptr,erron,stp,"Time",tt)
    #cptr+=1
