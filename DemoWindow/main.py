import tkinter,time,os
def noify(data=""):
    tk=tkinter.Tk()
    l=""
    l+="Message:%s\nTime:%s\nEnviron:\n"%(data,time.time())
    for k in os.environ:
        l+="{}={}\n".format(k,os.environ[k])
    l=l.split("\n")
    scr=tkinter.Scrollbar(tk)
    label=tkinter.Listbox(tk,yscrollcommand=scr.set)
    scr["command"]=label.yview
    label.pack(fill="both",expand=True,anchor="w",side="left")
    scr.pack(fill="y",side="right")
    for i in l:
        label.insert("end",i)
    tk.mainloop()
