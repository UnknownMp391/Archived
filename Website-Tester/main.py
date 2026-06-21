#!/bin/python3
import flask,os,random,json,time
from urllib import parse,request as ureq
from flask import request,url_for,make_response
import atexit
@atexit.register
def onexit():
    print("Exit trigger running")
    utils.exit()
enables,disables=[],[]
class Config:
    #General
    name=""
    #Address
    ip="0.0.0.0"
    port=9001
    #SSL
    ssl_enable=False
    ssl_context=('server/server.crt', 'server/server.key')
    #Paths
    htmlpath="./htmls/"
    segpath="./htmls/seg/"
    datapath="./data/"
    jsonpath="./data.json"
    #Charset
    htmlcharset="utf-8"
    segcharset='utf-8'
    filecharset='utf-8'
    #Time
    #Debug
    debug=False
    #Useless
    user_agent="Mozilla/5.0 (X11; Ubuntu; Linux x86_64; rv:108.0) Gecko/20100101 Firefox/108.0"
    #Other
    tokenchars="abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
class Utils:
    def exit(self):
        self.update_to_json()
    def readhtml_real(self,path):
        with open(os.path.join(config.htmlpath,path),"r",encoding=config.htmlcharset) as file:
            ret=file.read()
        return ret
    def readseg_real(self,path):
        with open(os.path.join(config.segpath,path),"r",encoding=config.segcharset) as file:
            ret=file.read()
        return ret
    def readhtml(self,path):
        return cache.htmlcache.get(path)
    def readseg(self,path):
        return cache.segcache.get(path)
    def read(self,path):
        with open(path,encoding=config.filecharset) as f:
            ret=f.read()
        return ret
    def write(self,path,data):
        with open(path,"w",encoding=config.filecharset) as f:
            ret=f.write(data)
        return ret
    def update_to_json(self):
        self.write(config.jsonpath,json.dumps(cache.data))
    def update_from_json(self):
        f=open(config.jsonpath)
        r=f.read()
        f.close()
        cache.data=json.loads(r)
    escs={"\\":"\\","s":" "}
    def escape(self,string):
        ol=[]
        mode=False
        st=0
        rd=True
        for i in range(len(string)):
            char=string[i]
            if mode:
                mode=False
                if char=="\\":
                    ol.append("\\")
                elif char in self.escs:
                    tc=self.escs[char]
                    ol.append(tc)
                else:
                    ol.append("\\")
                    ol.append(char)
            else:
                if char=="\\":
                    mode=True
                    rd=False
                    ol.append(string[st:i])
                    st=i+2
        if rd:
            ol.append(string)
        else:
            ol.append(string[st:])
        return ''.join(ol)
    def maketoken(self,l):
        token=""
        for i in range(l):
            token+=random.choice(config.tokenchars)
        return token
    #Define
    options={"R":["required","required"]}
    def gencookies(self,l=8):
        token=self.gentoken(cache.data["cookies"])
        cache.data["cookies"][token]=self.getbid(token)
        return token
    def gentoken(self,pl,l=8):
        grun=True
        while grun:
            for i in range(l):
                token=self.maketoken(l)
                if token not in pl:
                    grun=False
                    break
            l+=1
        return token
    def getquest(self,qn):
        global config
        if qn in cache.quest:
            return cache.quest[qn]
        else:
            f=open(config.datapath+"quests/"+qn+"/content")
            content=f.read()
            f.close()
            f=open(config.datapath+"quests/"+qn+"/config")
            r=f.read()
            f.close()
            rconfig={"safe.password.enable":False,"safe.password":'',"limit.do.user":-1}
            for l in r.split("\n"):
                l=l.strip()
                if l:
                    ll=l.split("=",1)
                    if ll[0] in rconfig:
                        if type(rconfig[ll[0]])==bool:
                            if ll[1].lower()=="true":
                                rconfig[ll[0]]=True
                            else:
                                rconfig[ll[0]]=False
                        else:rconfig[ll[0]]=type(rconfig[ll[0]])(ll[1])
            f=open(config.datapath+"quests/"+qn+"/form")
            r=f.read()
            f.close()
            form=[]
            for l in r.split("\n"):
                l=l.strip()
                if l and not l.startswith("#"):
                    ls=l.split(" ")
                    mode=None
                    name,showt=ls[1].split("/",1)
                    temp=ls[0].split("/",1)
                    option=[]
                    ls[0]=temp[0]
                    if len(temp)==2:
                        for o in temp[1]:
                            if o in self.options:
                                option.append("=",join(self.options[o]))
                    if ls[0]=="E":
                        mode=0
                        choose=[]
                        if len(ls)>=3:
                            default=' '.join(ls[2:])
                            default=self.escape(default)
                        else:
                            default=''
                    elif ls[0]=="S":
                        if len(ls)>=4:
                            mode=1
                            default=int(ls[2])
                            chss=ls[3:]
                            choose=[]
                            for i in chss:
                                choose.append(self.escape(i))
                            default%=len(choose)
                    elif ls[0]=="M":
                        if len(ls)>=4:
                            mode=2
                            chss=ls[2:]
                            choose=[]
                            for i in chss:
                                choose.append(self.escape(i))
                            default%=len(choose)
                    if mode!=None:
                        form.append([name,showt,' '.join(option),mode,choose,default])
            cache.quest[qn]=[content,rconfig,form]
            if qn not in cache.quest_verifyd_token:
                cache.quest_verifyd_token[qn]=[]
            return cache.quest[qn]
    def pullcookies(self):
        token=request.cookies.get("token")
        if  token not in cache.data["cookies"]:
            token=self.gencookies()
            cache.data["cookies"][token]=self.getbid(token)
        return token,self.getbid(token)
    def pushcookies(self,token,data):
        resp=make_response(data)
        resp.set_cookie("token",token,max_age=40000000)
        return resp
    def getbid(self,token):
        if token in cache.data["id"]:
            return cache.data["id"][token]
        else:
            bid=self.maketoken(16)
            cache.data["id"][bid]=token
            return bid
    def renderquest(self,quest):
        content=quest[0]
        forml=[]
        forms=quest[2]
        for entry in forms:
            name,text,option,mode,choose,default=entry
            if mode==0:
                stext=utils.readseg("quest-form-mode-0")
                rtext=stext%(text,name,name,default.strip(),option)
                forml.append(rtext)
            elif mode==1:
                stext=utils.readseg("quest-form-mode-1-0")
                srtext=utils.readseg("quest-form-mode-1-1")
                rl=[]
                for ch in choose:
                    rtext=srtext%(ch,name,ch,option,ch)
                    rl.append(rtext)
                #print(stext%(text,"".join(rl)))
                forml.append(stext%(text,"".join(rl)))
        return "<br/><br/>".join(forml)
class ReadCache:
    def __init__(self,proc):
        self.cache={}
        self.proc=proc
    def get(self,key):
        if key in self.cache:
            return self.cache[key]
        else:
            value=self.proc(key)
            self.cache[key]=value
            return value
    def release(self,key):
        if key in self.cache:
            del self.cache[key]
    def releaseall(self,key):
        self.cache={}
class Cache:
    def __init__(self):
        self.htmlcache=ReadCache(utils.readhtml_real)
        self.segcache=ReadCache(utils.readseg_real)
    htmlcache=None
    segcache=None
    data={}
    cache={}
    quest={}
    quest_verifyd_token={}
config=Config()
utils=Utils()
cache=Cache()
utils.update_from_json()
def root():
    token,bid=utils.pullcookies()
    print("Browser Token",token)
    print("Browser ID",bid)
    ret=utils.readhtml("index.html")
    quests=os.listdir(config.datapath+"quests")
    fmt="<a href=\"/quest/%s/\">%s</a><br/>"
    ol=[]
    for quest in quests:
        ol.append(fmt%(quest,quest))
    return utils.pushcookies(token,ret%("".join(ol)))
def quest_page(qname):
    token,bid=utils.pullcookies()
    quests=os.listdir(config.datapath+"quests")
    if qname in quests:
        quest=utils.getquest(qname)
        if quest[1]["safe.password.enable"]:
            ret=utils.readhtml("quest_needverify.html")%(qname,qname)
        else:
            ret=utils.readhtml("quest_redirect.html")%(qname,qname)
    else:
        ret=utils.readhtml("quest_notfound.html")%qname
    return utils.pushcookies(token,ret)
def quest_quest(qname):
    token,bid=utils.pullcookies()
    quests=os.listdir(config.datapath+"quests")
    if qname in quests:
        quest=utils.getquest(qname)
        if quest[1]["safe.password.enable"]:
            args=request.args.to_dict()
            if "token" in args:
                atoken=args["token"]
                if atoken in cache.quest_verifyd_token[qname]:
                    cache.quest_verifyd_token[qname].remove(atoken)
                    ret=utils.readhtml("quest_form.html")%(qname,qname,quest[0],qname,utils.renderquest(utils.getquest(qname)))
                else:
                    ret="您无权访问此页面!1"
            else:
                ret="您无权访问此页面!"
        else:
            ret=utils.readhtml("quest_form.html")%(qname,qname,quest[0],qname,utils.renderquest(utils.getquest(qname)))
    else:
        ret=utils.readhtml("quest_notfound.html")%qname
    return utils.pushcookies(token,ret)
def quest_verify(qname):
    token,bid=utils.pullcookies()
    form=request.form.to_dict()
    if "password" in form:
        passwd=form["password"]
        if passwd==utils.getquest(qname)[1]["safe.password"]:
            atoken=utils.gentoken(cache.quest_verifyd_token[qname],64)
            cache.quest_verifyd_token[qname].append(atoken)
            ret=utils.readhtml("quest_verifyed.html")%(qname,atoken)
        else:
            ret=utils.readhtml("quest_verifyerror.html")%qname
    else:
        ret=utils.readhtml("quest_verifyerrror.html")%qname
    return utils.pushcookies(token,ret)
def quest_post(qname):
    ct=time.time()
    token,bid=utils.pullcookies()
    quest=utils.getquest(qname)
    form=request.form.to_dict()
    dl=[]
    for e in quest[2]:
        k=e[0]
        if k in form:
            v=form[k]
        else:
            k=""
        dl.append(v)
    if not os.path.exists(config.datapath+("results/%s/"%qname)):
        os.mkdir(config.datapath+("results/%s/"%qname))
    f=open(config.datapath+("/results/%s/"%qname)+bid+"-"+str(ct),"w")
    for i in dl:
        f.write(i)
        f.write("\n")
    f.close()
    ret=utils.readhtml("quest_finish.html")
    return utils.pushcookies(token,ret)
enables.append(("/",root))
enables.append(("/quest/<qname>/",quest_page))
enables.append(("/quest_quest/<qname>/",quest_quest))
enables.append(("/quest_verify/<qname>/",quest_verify,{"methods":["POST"]}))
enables.append(("/quest_post/<qname>/",quest_post,{"methods":["POST"]}))
app=flask.Flask(config.name)
for part in enables:
    if part not in disables:
        path,target,*keyargs=part
        if keyargs:keyargs=keyargs[0]
        else:keyargs={}
        app.route(path,**keyargs)(target)
if config.ssl_enable:
    app.run(host=config.ip,port=config.port,debug=config.debug,ssl_context=config.ssl_context)
else:
    app.run(host=config.ip,port=config.port,debug=config.debug)
print("Exit normal running")
utils.exit()
