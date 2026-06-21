from urllib import request
import bs4,zlib,gzip,struct,time,random,html5lib,os
from PIL import Image,ImageTk
import tkinter as tnr
from tkinter import ttk
class App:
    user_agent="Mozilla/5.0 (X11; Ubuntu; Linux x86_64; rv:108.0) Gecko/20100101 Firefox/108.0"
    sca="\u2003"
    const_tuple=tuple()
    chuck=1048576
    imagewid=500
    def recv(self,url):
        req=request.Request(url)
        req.add_header("User-Agent",self.user_agent)
        resp=request.urlopen(req)
        buf=resp.read(self.chuck)
        self.cachef.write(buf)
        while buf:
            buf=resp.read(self.chuck)
            self.cachef.write(buf)
            self.tk.update()
    def getpage(self,url):
        print(url)
        req=request.Request(url)
        req.add_header("User-Agent",self.user_agent)
        resp=request.urlopen(req)
        data=resp.read()
        cpbs=bs4.BeautifulSoup(data.decode("utf-8"),"html5lib")
        try:
            title=cpbs.find("title").text
            tl=len(title)
        except:
            title="/";tl=0
        ret=""
        ftgt=cpbs.find("div",class_="content")
        if ftgt:ret=ftgt.text
        else:
            ftgt=cpbs.find("div",class_="txtcont")
            if ftgt:ret=ftgt.text
            else:
                ftgt=cpbs.find("div",class_="text")
                if ftgt:ret=ftgt.text
                else:
                    ftgt=cpbs.find("div",class_="post-ctc")
                    if ftgt:ret=ftgt.text
        ret=ret.strip()
        if ret.startswith(title):
            ret=ret[tl:]
        ret=ret.strip().replace(self.sca,"")\
                .replace("\t","")\
                .replace("\n\n","\n")
        try:
            nurl=cpbs.find("a",id="__next_permalink__")["href"]
        except:nurl=""
        try:
            purl=cpbs.find("a",id="__prev_permalink__")["href"]
        except:purl=""
        ip=[]
        self.titlelabel["text"]="加载中"
        try:imgs=cpbs.find("div",class_="content").findAll("img")
        except:imgs=[]
        il=len(imgs)/100
        cnt=0
        rip=[]
        for img in imgs:
            url=self.imgurltrunc(img["src"])
            #print(url)
            self.cachef=open("./cache/1.png","wb")
            if not url.startswith("https://"):url="https:"+url
            self.recv(url)
            self.cachef.close()
            img=Image.open("./cache/1.png")
            rip.append(img)
            i=ImageTk.PhotoImage(img.resize((int(self.imagewid/(img.height/img.width)),self.imagewid)))
            cnt+=1
            self.titlelabel["text"]="加载中 %.2f%%"%(cnt/il)
            ip.append(i)
        return [title,ret,purl,nurl,ip,rip]
    def __init__(self):
        os.chdir(os.path.dirname(__file__))
        try:
            os.mkdir("cache")
        except:
            pass
        self.tk=tnr.Tk()
        self.menu=None
        self.mainpanel=tnr.PanedWindow(self.tk,orient="horizontal")
        self.mainpanel.pack(fill="both",expand=True)
        self.tabs=tnr.StringVar(self.tk)
        self.tablistframe=tnr.Frame(self.mainpanel)
        self.tabbar=tnr.Scrollbar(self.tablistframe)
        self.tablist=tnr.Listbox(self.tablistframe,selectmode="browse",\
                                 listvariable=self.tabs,\
                                 yscrollcommand=self.tabbar.set)
        self.tablist.bind("<Double-Button-1>",self.addpage_handle)
        self.tabbar.config(command=self.tablist.yview)
        self.tabdelete=tnr.Button(self.tablistframe,text="删除",\
                                 command=self.tabdel)
        self.tabdelete.pack(side="bottom",fill="x")
        self.tablist.pack(side="left",fill="both",expand=True)
        self.tabbar.pack(side="right",fill="y")
        self.mainpanel.add(self.tablistframe)
        self.pageframe=tnr.Frame(self.mainpanel)
        self.contframe=tnr.Frame(self.pageframe)
        self.titlelabel=tnr.Label(self.pageframe,text="",anchor="w")
        self.titlelabel.pack(fill="x")
        self.contbary=tnr.Scrollbar(self.contframe)
        self.contbox=tnr.Text(self.contframe,\
                              yscrollcommand=self.contbary.set,width=0,height=0,\
                              font=("",10))
        self.contbary.config(command=self.contbox.yview)
        self.contbox.pack(side="left",fill="both",expand=True)
        self.contbary.pack(side="right",fill="y")
        self.contframe.pack(fill="both",expand=True)
        self.butframe=tnr.Frame(self.pageframe)
        self.prevbutton=tnr.Button(self.butframe,text="上一个",command=self.prev,state="disabled")
        self.nextbutton=tnr.Button(self.butframe,text="下一个",command=self.next,state="disabled")
        self.nextbutton.pack(side="right",fill="x")
        self.prevbutton.pack(side="right",fill="x")
        self.imgsize=tnr.Scale(self.butframe,from_=50,to=1000,orient="horizontal",command=self.imgresize_handle)
        self.fontsize=tnr.Scale(self.butframe,from_=1,to=40,orient="horizontal",command=self.changefont)
        self.fontsize.pack(side="left",fill="x")
        self.imgsize.pack(side="left",fill="x")
        #self.imgsize.bind("<ButtonRelease-1>",self.imgresize_handle)
        #self.imgsize.bind("<ButtonRelease-3>",self.imgresize_handle)
        self.fontsize.set(10)
        self.butframe.pack(fill="x")
        self.mainpanel.add(self.pageframe)
        self.tab=[]
        self.tabl=[]
        self.urlv=tnr.StringVar()
        self.urlframe=tnr.Frame(self.tk)
        self.urltext=tnr.Entry(self.urlframe,textvariable=self.urlv)
        self.urltext.pack(fill="x",anchor="w")
        self.urltext.bind("<Return>",self.go)
        self.urlframe.pack(fill="x")
        self.oldstab=None
        self.checkcount=0
        self.curpage=None
        self.candel=False
    def imgresize(self,size):
        if self.imagewid!=size:
            self.imagewid=size
            if self.curpage!=None:
                ip=[]
                ll=self.tab[self.curpage][1][5]
                #print(ll)
                il=len(ll)
                cnt=0
                for i in ll:
                    ri=ImageTk.PhotoImage(i.resize((int(self.imagewid/(i.height/i.width)),self.imagewid)))
                    cnt+=1
                    ip.append(ri)
                self.tab[self.curpage][1][4]=ip
                self.changepage(True)
    def imgresize_handle(self,event=None):
        self.imgresize(round(float(self.imgsize.get())))
    def imgurltrunc(self,url):
        if '?' in url:url=url[:url.index("?")]
        return url
    def changefont(self,val):self.contbox["font"]=("",int(val))
    def __call__(self):
        self.tk.geometry("800x600")
        self.run=True
        self.tk.protocol("WM_DELETE_WINDOW",self.destroy)
        while self.run:
            self.tk.update()
            time.sleep(0.01)
            self.checkcount+=1
            if self.checkcount>=5:
                self.check()
                self.checkcount=0
    def go(self,event):self.get(self.urlv.get())
    def get(self,url):
        self.makepage()
        if self.tab[self.curpage][0]!=url:
            self.tab[self.curpage][0]=url
            try:
                data=self.getpage(self.tab[self.curpage][0])
                self.tab[self.curpage][1]=data
                self.updatetabtitle()
                self.changepage(True)
            except:
                self.titlelabel["text"]="错误"
                raise
    def updatetabtitle(self):
        self.tablist.delete(self.curpage)
        self.tabl[self.curpage]=self.tab[self.curpage][1][0]
        self.tablist.insert(self.curpage,self.tab[self.curpage][1][0])
        self.tablist.select_set(self.curpage)
    def makepage(self):
        if self.curpage==None or self.curpage==self.const_tuple:
            pageid=self.addpage()
            self.tablist.select_set(pageid)
            self.check()
        tbsize=self.tablist.size()
        if self.curpage!=None:
            if self.curpage>=tbsize:self.curpage=tbsize-1
    def check(self):
        if self.run:
            self.curstab=self.tablist.curselection()
            if self.curstab!=():
                self.candel=True
                self.curstab=self.curstab[0]
                if self.curstab!=self.oldstab:
                    self.oldstab=self.curstab
                    self.changepage(self.curstab)
            else:
                self.candel=False
    def addpage(self):
        l=self.getid()
        self.tab[l]=["",["空白","","","",[],[]]]
        self.tablist.insert(l,self.tab[l][1][0])
        self.tabl[l]=self.tab[l][1][0]
        if self.curpage!=None:
            self.tablist.select_clear("active")
        self.tablist.select_set(l)
        return l
    def addpage_handle(self,event):self.addpage()
    def changepage(self,force=False):
        tbsize=self.tablist.size()
        if self.curpage!=None:
            if self.curpage>=tbsize:self.curpage=tbsize-1
        if (self.curpage!=self.curstab or force)and self.curstab!=self.const_tuple and tbsize:
            if self.curstab<tbsize:
                self.curpage=self.curstab
                self.cleancont()
                self.contbox.insert(1.0,self.tab[self.curpage][1][1])
                for i in self.tab[self.curpage][1][4]:
                    self.contbox.insert("end","\n")
                    self.contbox.image_create("end",image=i)
                self.urlv.set(self.tab[self.curpage][0])
                self.titlelabel["text"]=self.tab[self.curpage][1][0]
                if self.tab[self.curpage][1][3]:
                    self.prevbutton["state"]="normal"
                else:
                    self.prevbutton["state"]="disabled"
                if self.tab[self.curpage][1][2]:
                    self.nextbutton["state"]="normal"
                else:
                    self.nextbutton["state"]="disabled"
    def next(self):self.get(self.tab[self.curpage][1][2])
    def prev(self):self.get(self.tab[self.curpage][1][3])
    def getid(self):
        self.tab.append(None)
        self.tabl.append(None)
        return len(self.tab)-1
    def tabdel(self,*event):
        if self.tablist.size() and self.candel:
            index=self.curpage
            del self.tab[index]
            del self.tabl[index]
            self.tablist.delete(self.curpage)
            self.changepage(True)
    def cleancont(self):
        self.contbox.delete(1.0,"end")
        self.urlv.set("")
        self.titlelabel["text"]=""
    def destroy(self,*event):
        self.tk.destroy()
        self.run=False
app=App()
app()
