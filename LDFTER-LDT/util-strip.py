f=open("main.py")
of=open("main-strip.py","w")
while 1:
    l=f.readline()
    if l:
        if "self.log(" in l or "log_" in l or "init_log" in l:
            print(l.strip())
        else:
            of.write(l)
    else:
        break
f.close()
of.close()
