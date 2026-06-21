import socket,base64,os,zlib,threading,tkinter,subprocess
def _msg(msg,title):
    tk=tkinter.Tk()
    tk.title(title)
    label=tkinter.Label(text=msg,anchor=tkinter.NW)
    label.pack(fill=tkinter.BOTH,expand=True)
    tk.mainloop()
def msg(msg,title='Message'):
    threading.Thread(target=_msg,args=(msg,title)).start()
def read(s):
    buf=b''
    run=True
    tbuf=s.recv(1)
    while run:
        if tbuf==b"$" or tbuf==b'':
            run=False
            break
        else:
            print("Recv",tbuf)
            buf+=tbuf
            tbuf=s.recv(1)
    print("Buf",buf)
    return buf
def send(s,d):
    c=zlib.compress(d)
    r=base64.b64encode(c)
    s.sendall(r+b"$")
plst=[]
adr=("",1317)
servers=None
cs=None
try:
    servers=socket.socket()
    servers.bind(adr)
    servers.listen()
    srun=True
    while srun:
        cs,cdr=servers.accept()
        print("Connect from %s:%s"%cdr)
        crun=True
        while crun:
            rdata=read(cs)
            if rdata:
                rdata=zlib.decompress(base64.b64decode(rdata)).decode("utf-7")
                print("Recved",rdata)
                data=rdata.split(" ",1)
                if data[0]=="stop":
                    srun=crun=False
                    break
                elif data[0]=="msg":
                    msg(data[1])
                elif data[0]=="execute":
                    os.system(data[1])
                elif data[0]=="run":
                    ppp=subprocess.Popen(data[1],shell=True)
                    plst.append(ppp)
                else:pass
            else:
                crun=False
                cs.close()
except Exception as err:print(err)
finally:
    try:servers.close()
    except:pass
    try:cs.close()
    except:pass
    try:raise err
    except:print("No exception")
    index=0
    for p in plst:
        try:
            print("Wait program %s returned "%index,p.wait())
        except:
            print("Wait program %s failed"%index)
        index+=1
