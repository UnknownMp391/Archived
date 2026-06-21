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
    port=9003
    #SSL
    ssl_enable=False
    ssl_context=('server/server.crt', 'server/server.key')
    #Paths
    htmlpath="./htmls/"
    segpath="./htmls/seg/"
    datapath="./data/"
    jsonpath="./data.json"
    questspath="./data/quests/"
    ansrspath="./data/answers/"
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
        cache.account.update()
        cache.quest.update()
    def mkdir(self,*path):
        if not os.path.isdir(os.path.join(*path)):
            os.makedirs(os.path.join(*path))
    def readhtml_real(self,path):
        with open(os.path.join(config.htmlpath,path),"r",encoding=config.htmlcharset) as file:
            ret=file.read()
        return ret
    def readseg_real(self,path):
        with open(os.path.join(config.segpath,path),"r",encoding=config.segcharset) as file:
            ret=file.read()
        return ret
    def readhtml(self,path):
        return self.readhtml_real(path)
        return cache.htmlcache.get(path)
    def readseg(self,path):
        return self.readseg_real(path)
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
    def pullcookies(self):
        token=request.cookies.get("token")
        if token not in cache.data["id"]:
            token=self.gentoken(cache.data["token"],16)
            bid=self.gentoken(cache.data["id"],64)
            print('New id',bid,token)
            cache.data["id"][token]=bid
            cache.data["token"][bid]=token
            utils.update_to_json()
        else:
            bid=cache.data["id"][token]
            ntoken=self.gentoken(cache.data["token"],16)
            print("New token",bid,ntoken)
            del cache.data["id"][token]
            cache.data["id"][ntoken]=bid
            cache.data["token"][bid]=ntoken
            token=ntoken
        rip,cip=self.remote_ip()
        rip=rip.strip()
        cip=cip.strip()
        if bid not in cache.bip:
            cache.bip[bid]=[]
        if bid not in cache.cip:
            cache.cip[bid]=[]
        if rip not in cache.bip[bid]:
            cache.bip[bid].append(rip)
        if cip not in cache.cip[bid]:
            cache.cip[bid].append(cip)
        return token,cache.data["id"][token],rip
    def pushcookies(self,token,data):
        resp=make_response(data+"<br/><br/><style type=\"text/css\">.--usertrack-id-seg{color:#808080}</style><span class=\"--usertrack-id-seg\">你的游览器ID:"+cache.data["id"][token]+" IP:"+"%s(%s)"%self.remote_ip()+"</span>")
        resp.set_cookie("token",token,max_age=40000000)
        return resp
    def account_login(self,uid,bid):
        cache.data["uid"][bid]=uid
        if uid not in cache.data["buid"]:
            cache.data["buid"][uid]=[bid]
        else:
            cache.data["buid"][uid].append(bid)
        utils.update_to_json()
    def account_logout(self,uid,bid):
        if bid in cache.data["uid"]:
            del cache.data["uid"][bid]
        if bid in cache.data["buid"][uid]:
            cache.data["buid"][uid].remove(bid)
        utils.update_to_json()
    def account_logout_uid(self,uid):
        for bid in cache.data["buid"][uid]:
            del cache.data["uid"][bid]
        cache.data["buid"][uid]=[]
        utils.update_to_json()
    def account_logout_bid(self,bid):
        uid=cache.data["uid"][bid]
        del cache.data["uid"][bid]
        cache.data["buid"][uid].remove(bid)
        utils.update_to_json()
    def pullaccount(self,bid):
        if bid in cache.data["uid"]:
            return cache.data["uid"][bid]
        else:
            return None
    def remote_ip(self):
        client_ip = request.headers.get('X-Forwarded-For')
        if client_ip:
            clp=client_ip.split(',')
            client_ip = clp[0]
            if len(clp)>1:
                cdn_ip=clp[1]
            else:
                cdn_ip=clp[0]
        else:
            client_ip = request.remote_addr
            cdn_ip=client_ip
        return client_ip,cdn_ip
    def getrip(self,bid):
        if bid in cache.bip:
            return cache.bip[bid]
        else:
            return ''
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
class AccountManager:
    def __init__(self):
        self.accounts=cache.data["accounts"]
    def update(self):
        cache.data["accounts"]=self.accounts
        utils.update_to_json()
    def add(self,username,password,ctime,uid=None):
        if uid==None:
            tim=time.time()
            tim=int(tim)+int((tim-round(tim))*10000000)
            while tim in self.accounts:
                tim+=1
            uid=tim
        self.accounts[uid]=[username,password,ctime]
        self.update()
        return uid
    def delete(self,uid):
        if uid in self.accounts:
            del self.accounts["uid"]
            self.update()
    def username(self,uid,username):
        if uid in self.accounts:
            self.accounts[uid][0]=username
            self.update()
    def password(self,uid,password):
        if uid in self.accounts:
            self.accounts[uid][1]=password
            self.update()
    def get(self,uid):
        if uid in self.accounts:
            return (self.accounts[uid][0],self.accounts[uid][2])
class QuestManager:
    def __init__(self,qpath,apath):
        self.qpath=qpath
        self.apath=apath
        self.cache={}
        self.ansrs={}
        utils.mkdir(qpath)
        utils.mkdir(apath)
        for uid in cache.data["accounts"]:
            suid=str(uid)
            utils.mkdir(qpath,suid)
            utils.mkdir(apath,suid)
            print("Load quest for",uid)
            for qid in os.listdir(os.path.join(qpath,suid)):
                print("Load quest",qid)
                if os.path.isfile(os.path.join(apath,suid,qid)):
                    ap=os.path.join(apath,suid,qid)
                    with open(ap) as file:
                        r=file.readlines()
                    ansrs=[]
                    for i in r:
                        j=i.strip()
                        if j:
                            tuid,tbid,tim,dati=j.split(" ",3)
                            ansrs.append((tuid,tbid,tim,dati))
                    print("Load answer", len(ansrs))
                    self.ansrs[(uid,qid)]=ansrs
                else:
                    with open(os.path.join(apath,str(uid),qid),"w") as file:
                        pass
    def questslist(self,uid):
        return os.listdir(os.path.join(self.qpath,str(uid)))
    def questdetail(self,uid,qid):
        uqid=(uid,qid)
        if uqid in self.cache:
            return self.cache[uqid]
        else:
            return self.questload(uid,qid)
    def questload(self,uid,qid):
        uqid=(uid,qid)
        qp=os.path.join(self.qpath,str(uid),qid)
        if os.path.isfile(qp):
            with open(qp) as file:
                header,*cont=file.readlines()
            header=json.loads(header)
            data=[]
            for i in cont:
                j=i.strip()
                if j and j not in data:
                    data.append(j)
            self.cache[uqid]=(header,data)
            return self.cache[uqid]
        else:
            return False
    def questadd(self,name,cont,uid,typ,data,anno=False,private=False):
        qid=utils.gentoken(self.questslist(uid),32)
        header=[name,cont,typ,anno,private]
        self.cache[(uid,qid)]=(header,data)
        data="\n".join(data)
        header=json.dumps(header)
        qp=os.path.join(self.qpath,str(uid),qid)
        with open(qp,"w") as file:
            file.write(header)
            file.write("\n")
            file.write(data)
        with open(os.path.join(self.apath,str(uid),qid),"w") as file:
            pass
        return qid
    def ansradd(self,uid,qid,tuid,tbid,tim,data):
        uqid=(uid,qid)
        if uqid in self.ansrs:
            self.ansrs[uqid].append((tuid,tbid,tim,data))
    def ansrget(self,uid,qid):
        uqid=(uid,qid)
        if uqid in self.ansrs:
            return self.ansrs[uqid]
        else:
            return []
    def update(self):
        for uid in cache.data["accounts"]:
            for qid in self.questslist(uid):
                uqid=(uid,qid)
                ap=os.path.join(self.   apath,str(uid),qid)
                with open(ap,"w") as file:
                    for data in self.ansrs[uqid]:
                        file.write(" ".join(data))
                        file.write("\n")
class Cache:
    def __init__(self):
        self.htmlcache=ReadCache(utils.readhtml_real)
        self.segcache=ReadCache(utils.readseg_real)
    htmlcache=None
    segcache=None
    account=None
    quest=None
    data={}
    cache={}
    bip={}
    cip={}
config=Config()
utils=Utils()
cache=Cache()
utils.update_from_json()
cache.account=AccountManager()
cache.quest=QuestManager(config.questspath,config.ansrspath)
def root():
    token,bid,rip=utils.pullcookies()
    uid=utils.pullaccount(bid)
    ret=utils.readhtml("index.html")
    if uid:
        account=cache.account.get(uid)
        accseg=utils.readseg("account_information")%account[0]
    else:
        accseg=utils.readseg("account_new")
    ret=ret%(accseg)
    return utils.pushcookies(token,ret)
enables.append(("/",root))
def account():
    token,bid,rip=utils.pullcookies()
    uid=utils.pullaccount(bid)
    ret=utils.readhtml("account.html")
    if uid:
        account=cache.account.get(uid)
        accseg=utils.readseg("account_information")%account[0]
        sesbsegr=utils.readseg("session_broswer")
        sl=[]
        index=0
        for abid in cache.data["buid"][uid]:
            index+=1
            tip=utils.getrip(abid)
            if bid==abid:
                sesbseg=sesbsegr+" 本设备"
            else:
                sesbseg=sesbsegr
            sl.append(sesbseg%(index,abid,",".join(tip)))
        sessionseg="<br/>".join(sl)
    else:
        accseg=utils.readseg("account_new")+"<br/>您还未登陆!"
        sessionseg=""
    ret=ret%(accseg,sessionseg)
    return utils.pushcookies(token,ret)
enables.append(("/account/",account))
def register():
    token,bid,rip=utils.pullcookies()
    uid=utils.pullaccount(bid)
    method=request.method
    if method=="GET":
        ret=utils.readhtml("register_start.html")
    elif method=="POST":
        form=request.form.to_dict()
        if "username" not in form or "password" not in form:
            ret=utils.readhtml("status/arg_error.html")
        else:
            username=form["username"]
            password=form["password"]
            tim=time.time()
            uid=cache.account.add(username,password,tim)
            utils.account_login(uid,bid)
            ret=utils.readhtml("register_finish.html")%(uid,username,cache.account.get(uid)[1])
    return utils.pushcookies(token,ret)
enables.append(("/account/register/",register,{"methods":["GET","POST"]}))
def questslist():
    token,bid,rip=utils.pullcookies()
    uid=utils.pullaccount(bid)
    method=request.method
    if uid:
        qlist=cache.quest.questslist(uid)
        dl=[]
        queseg=utils.readseg("quest_ul")
        index=0
        for qid in qlist:
            index+=1
            qhead,qdata=cache.quest.questdetail(uid,qid)
            qname,qcont,qtype,qann,qpriv=qhead
            anr=cache.quest.ansrget(uid,qid)
            anrl=len(anr)
            dl.append(queseg%(index,qname,qid,anrl))
        ret=utils.readhtml("quests.html")%(utils.readseg("account_information")%cache.account.get(uid)[0],len(qlist),"<br/>".join(dl))
    else:
        ret=utils.readhtml("status/nologin.html")
    return utils.pushcookies(token,ret)
enables.append(("/account/quests/",questslist))
def questsadd():
    token,bid,rip=utils.pullcookies()
    uid=utils.pullaccount(bid)
    method=request.method
    if uid:
        if method=="GET":
            ret=utils.readhtml("questadd_start.html")%utils.readseg("account_information")%cache.account.get(uid)[0]
        elif method=="POST":
            form=request.form.to_dict()
            if "name" not in form or "cont" not in form or "type" not in form or "data" not in form:
                ret=dick
            else:
                qname=form["name"]
                qcont=form["cont"].replace("\r","")
                qtype=form["type"]
                if "anno" in form:
                    qanno=True
                else:
                    qanno=False
                if "priv" in form:
                    qpriv=True
                else:
                    qpriv=False
                qdatar=form["data"].split("\n")
                qdata=[]
                for i in qdatar:
                    j=i.strip()
                    if j and j not in qdata:
                        qdata.append(j)
                qid=cache.quest.questadd(qname,qcont,uid,qtype,qdata,qanno,qpriv)
                ret=utils.readhtml("questadd_finish.html")%(utils.readseg("account_information")%cache.account.get(uid)[0],qname,qid,qcont.replace("\n","<br/>"))
    else:
        ret=utils.readhtml("status/nologin.html")
    return utils.pushcookies(token,ret)
enables.append(("/account/quests/add/",questsadd,{"methods":["GET","POST"]}))
def login():
    token,bid,rip=utils.pullcookies()
    uid=utils.pullaccount(bid)
    method=request.method
    if method=="GET":
        ret=utils.readhtml("login_start.html")%"请输入正确用户名以及密码"
    elif method=="POST":
        form=request.form.to_dict()
        if "username" not in form or "password" not in form:
            ret=utils.readhtml("status/arg_error.html")
        else:
            username=form["username"]
            password=form["password"]
            passwd=None
            for k in cache.account.accounts:
                user=cache.account.accounts[k]
                if user[0]==username:
                    passwd=user[1]
                    uid=k
            if password==passwd:
                utils.account_login(uid,bid)
                ret=utils.readhtml("login_finish.html")%(uid,username,cache.account.get(uid)[1])
            else:
                ret=utils.readhtml("login_start.html")%"用户名或密码错误!"
    return utils.pushcookies(token,ret)
enables.append(("/account/login/",login,{"methods":["GET","POST"]}))
def logout():
    token,bid,rip=utils.pullcookies()
    uid=utils.pullaccount(bid)
    if uid:
        utils.account_logout(uid,bid)
        ret=utils.readhtml("logout.html")
    else:
        ret="Error"
    return utils.pushcookies(token,ret)
enables.append(("/account/logout/",logout))
app=flask.Flask(config.name)
for part in enables:
    if part not in disables:
        path,target,*keyargs=part
        if keyargs:keyargs=keyargs[0]
        else:keyargs={}
        print(path)
        app.route(path,**keyargs)(target)
if config.ssl_enable:
    app.run(host=config.ip,port=config.port,debug=config.debug,ssl_context=config.ssl_context)
else:
    app.run(host=config.ip,port=config.port,debug=config.debug)
print("Exit normal running")
utils.exit()
