#!/bin/python3
import flask,os,bs4,random,json,time
from urllib import parse,request as ureq
from flask import request,url_for
enables,disables=[],[]
class Config:
    #General
    name=""
    #Address
    ip="0.0.0.0"
    port=8091
    #SSL
    ssl_enable=False
    ssl_context=('server/server.crt', 'server/server.key')
    #Paths
    htmlpath="./htmls/"
    jsonpath="./data.json"
    recordpath="./data/records/"
    #Charset
    htmlcharset="utf-8"
    filecharset='utf-8'
    #Time
    timegap=0.1
    #Debug
    debug=False
    #Useless
    user_agent="Mozilla/5.0 (X11; Ubuntu; Linux x86_64; rv:108.0) Gecko/20100101 Firefox/108.0"
class Utils:
    def readhtml(self,path):
        with open(os.path.join(config.htmlpath,path),"r",encoding=config.htmlcharset) as file:
            ret=file.read()
        return ret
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
class Cache:
    data={}
config=Config()
utils=Utils()
cache=Cache()
utils.update_from_json()
def root():
    ret=utils.readhtml("root.html")
    return ret
def post():
    ct=time.time()
    n=request.form.get("name",type=str,default="")
    s=request.form.get("song",type=str,default="")
    o=request.form.get("own",type=str,default="")
    m=request.form.get("mv",type=bool,default=False)
    b=request.form.get("blur",type=bool,default=False)
    if n not in cache.data["lposttime"]:cache.data["lposttime"][n]=0
    if ct-cache.data["lposttime"][n]>config.timegap:
        cache.data["lposttime"][n]=ct
        utils.update_to_json()
        f=open(config.recordpath+"%s-%s.rec"%(n,ct),"a")
        f.write("%s\n%s\n%s\n%s\n%s\n%s\n"%(ct,n,s,o,m,b))
        print("新记录 时间:%s\n姓名:%s\n歌名/歌手:%s/%s\n%s/%s"%(ct,n,s,o,m,b))
        f.close()
        return utils.readhtml("post-scucess.html")%(ct,n,s,o,m,b)
    else:
        print("过于频繁 时间:%s/%s\n姓名:%s"%(ct,ct-cache.data["lposttime"][n],n))
        return utils.readhtml("post-failed.html")%max(0,min(config.timegap,config.timegap-(ct-cache.data["lposttime"][n])))
def slist():
    ret=utils.readhtml("list.html")
    d=os.listdir(config.recordpath)
    l={}
    for i in d:
        f=open(os.path.join(config.recordpath,i))
        r=f.read()
        f.close()
        lr=r.split("\n")
        if lr[2].strip()=="无":
            l[float(lr[0])]="自点 %s"%lr[1]
        else:
            if lr[3].strip():
                l[float(lr[0])]="%s 歌手:%s"%(lr[2],lr[3])
            else:
                l[float(lr[0])]=lr[2]
            if lr[4].strip()=="True":
                l[float(lr[0])]+=" MV"
    s=[]
    for k in sorted(list(l.keys())):s.append(l[k])
    ss="<br/>".join(s)
    return ret%ss
enables.append(["/",root])
enables.append(["/list",slist])
enables.append(["/post",post,{"methods":["POST"]}])

app=flask.Flask(config.name)
for part in enables:
    if part not in disables:
        path,target,*keyargs=part
        keyarg={}
        if keyargs:keyarg=keyargs[0]
        print(path,keyarg)
        app.route(path,**keyarg)(target)
if config.ssl_enable:
    app.run(host=config.ip,port=config.port,debug=config.debug,ssl_context=config.ssl_context)
else:
    app.run(host=config.ip,port=config.port,debug=config.debug)
utils.update_to_json()
