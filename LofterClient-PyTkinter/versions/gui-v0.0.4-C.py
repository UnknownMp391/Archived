from urllib import request
import bs4,zlib,gzip,struct,time,random,html5lib
import tkinter as tnr
from tkinter import ttk
class App:
    user_agent="Mozilla/5.0 (X11; Ubuntu; Linux x86_64; rv:108.0) Gecko/20100101 Firefox/108.0"
    sca="\u2003"
    const_tuple=tuple()
    def getpage(self,url):
        print(url)
        req=request.Request(url)
        req.add_header("User-Agent",self.user_agent)
        resp=request.urlopen(req)
        data=resp.read()
        cpbs=bs4.BeautifulSoup(data.decode("utf-8"),"html5lib")
        try:
            title=cpbs.findAll("a",href=url)[2].text
        except:print(-1,0);title=""
        ftgt=cpbs.find("div",class_="content")
        if ftgt:
            ret=ftgt.text.strip()[len(title):].strip().replace(self.sca,"")\
                .replace("\r\n","\n")\
                .replace("\t","")\
                .replace("\n\n","\n")
        else:print(-1,1);ret=""
        try:
            nurl=cpbs.find("a",id="__next_permalink__")["href"]
        except:nurl=""
        try:
            purl=cpbs.find("a",id="__prev_permalink__")["href"]
        except:purl=""
        return [title,ret,purl,nurl]
    def __init__(self):
        self.tk=tnr.Tk()
        self.menu=None
        self.mainpanel=tnr.PanedWindow(self.tk,orient="horizontal")
        self.mainpanel.pack(fill="both",expand=True)
        self.tabs=tnr.StringVar(self.tk)
        #self.tabs.set(list(range(100)))
        self.tablistframe=tnr.Frame(self.mainpanel)
        #self.tablistframe.pack(fill="both",expand=True)
        self.tabbar=tnr.Scrollbar(self.tablistframe)
        self.tablist=tnr.Listbox(self.tablistframe,selectmode="browse",\
                                 listvariable=self.tabs,\
                                 yscrollcommand=self.tabbar.set)
        self.tablist.bind("<Double-Button-1>",self.addpage_handle)
        self.tabbar.config(command=self.tablist.yview)
        self.tabdelete=tnr.Button(self.tablistframe,text="Delete",\
                                 command=self.tabdel)
        self.tabdelete.pack(side="bottom",fill="x")
        self.tablist.pack(side="left",fill="both",expand=True)
        self.tabbar.pack(side="right",fill="y")
        self.mainpanel.add(self.tablistframe)
        self.pageframe=tnr.Frame(self.mainpanel)
        self.contframe=tnr.Frame(self.pageframe)
        self.titlelabel=tnr.Label(self.pageframe,text="Title",anchor="w")
        self.titlelabel.pack(fill="x")
        self.contbary=tnr.Scrollbar(self.contframe)
        self.contbox=tnr.Text(self.contframe,\
                              yscrollcommand=self.contbary.set,width=0,height=0)
        self.contbary.config(command=self.contbox.yview)
        self.contbox.pack(side="left",fill="both",expand=True)
        self.contbary.pack(side="right",fill="y")
        self.contframe.pack(fill="both",expand=True)
        self.butframe=tnr.Frame(self.pageframe)
        self.prevbutton=tnr.Button(self.butframe,text="Prev")
        self.nextbutton=tnr.Button(self.butframe,text="Next")
        self.prevbutton.pack(side="left",fill="x")
        self.nextbutton.pack(side="right",fill="x")
        self.butframe.pack(fill="x")
        self.mainpanel.add(self.pageframe)
        #define
        self.tab=[]
        self.tabl=[]
        #ext
        self.urlv=tnr.StringVar()
        self.urlframe=tnr.Frame(self.tk)
        self.urltext=tnr.Entry(self.urlframe,textvariable=self.urlv)
        self.urltext.pack(fill="x",anchor="w")
        self.urlgo=tnr.Button(self.urlframe,text="Go",command=self.go)
        self.urlgo.pack(fill="x",anchor="e")
        self.urlframe.pack(fill="x")
        #define
        self.oldstab=None
        self.checkcount=0
        self.curpage=None
        self.candel=False
    def __call__(self):
        self.tk.geometry("800x600")
        self.run=True
        self.tk.protocol("WM_DELETE_WINDOW",self.destroy)
        #self.addpage()
        while self.run:
            self.tk.update()
            time.sleep(0.01)
            self.checkcount+=1
            if self.checkcount>=10:
                self.check()
                self.checkcount=0
    def go(self):
        self.get(self.urlv.get())
    def get(self,url):
        self.makepage()
        self.tab[self.curpage][0]=url
        try:
            data=self.getpage(self.tab[self.curpage][0])
            self.tab[self.curpage][1]=data
            self.changepage(True)
            self.updatetabtitle()
        except:
            self.urlv.set("Error")
            raise
    def updatetabtitle(self):
        self.tablist.delete(self.curpage)
        self.tabl[self.curpage]=self.tab[self.curpage][1][0]
        self.tablist.insert(self.curpage,self.tab[self.curpage][1][0])
    def makepage(self):
        #print(self.curpageself.const_tuple)
        if self.curpage==None or self.curpage==self.const_tuple:
            pageid=self.addpage()
            self.tablist.select_set(pageid)
            self.check()
    def check(self):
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
        ##print(100,l)
        #ll=[]
        #for i in range(4):ll.append(str(random.random()))
        #self.tab[l]=["",[str(random.random()),str('\n'.join(ll)),"",""]]
        self.tab[l]=["",["None","","",""]]
        self.tablist.insert(l,self.tab[l][1][0])
        self.tabl[l]=self.tab[l][1][0]
        return l
        ###print(2,self.tab,self.tabl)
    def addpage_handle(self,event):self.addpage()
    def changepage(self,force=False):
        self.cleancont()
        tbsize=self.tablist.size()
        if (self.curpage!=self.curstab or force) and self.curstab!=self.const_tuple and tbsize and self.curstab<tbsize:
            self.curpage=self.curstab
            self.cleancont()
            #print(self.curpage,len(self.tab)-len(self.tabl))
            self.contbox.insert(1.0,self.tab[self.curpage][1][1])
            self.urlv.set(self.tab[self.curpage][0])
            self.titlelabel["text"]=self.tab[self.curpage][1][0]
    def getid(self):
        '''i=0
        k=list(self.tab.keys())
        while i in k:
            i+=1
        return i'''
        self.tab.append(None)
        self.tabl.append(None)
        return len(self.tab)-1
    def tabdel(self,*event):
        if self.tablist.size() and self.candel:
            index=self.curpage
            #print(index)
            del self.tab[index]
            del self.tabl[index]
            #print(30,self.tab,self.tabl,self.oldstab,self.curstab)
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
