import socket,base64,os,zlib
version="v1.0.0"
print("Welcome to Hacker {}!".format(version))
run=True
def read(s):
    buf=b''
    tbuf=s.recv(1)
    run=bool(tbuf)
    while run:
        if tbuf=="$":
            run=False
        else:
            buf+=tbuf
            tbuf=s.recv(1)
    if buf:
        return buf
    else:
        return
def send(s,d):
    c=zlib.compress(d.encode("utf-7"))
    r=base64.b64encode(c)
    s.sendall(r+b"$")
while run:
    raw=input("Hacker> ")
    cmd=raw.split(' ')
    if cmd:
        if cmd[0]:
            proc=True
        else:
            proc=False
    else:
        proc=False
    if proc:
        args=cmd[1:]
        cmd=cmd[0]
        if cmd=="pass":pass
        elif cmd=="exit":
            run=False
            break
        elif cmd=="version":
            print("Hacker {}".format(version))
        elif cmd=="connect":
            if len(args)>=2:
                addr=args[0]
                try:
                    port=int(args[1])
                except:port=1306
                print('Connecting...',end='')
                try:
                    s=socket.socket()
                    s.connect((addr,port))
                    #tsys=read(s)
                    print("OK\nStarting Shell...")
                    crun=True
                    while crun:
                        craw=input('Hacker '+addr+':'+str(port)+'> ')
                        ccmd=craw.split(" ")
                        if ccmd:
                            if ccmd[0]:
                                cproc=True
                            else:
                                cproc=False
                        else:   
                            cproc=False
                        if cproc:
                            cargs=ccmd[1:]
                            ccmd=ccmd[0]
                            if ccmd=="exit":
                                run=False
                                break
                            elif ccmd=="stop":
                                send(s,"stop")
                            elif ccmd=="msg":
                                send(s,"msg "+' '.join(cargs))
                            elif ccmd=="execute":
                                send(s,"execute "+' '.join(cargs))
                            elif ccmd=="run":
                                send(s,"run "+' '.join(cargs))
                except Exception as e:print(e)
                finally:
                    try:s.close()
                    except:pass
            else:
                print('Usage: connect addr [port]')
                
