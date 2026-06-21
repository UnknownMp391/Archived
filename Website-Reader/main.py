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
    port=8080
    #SSL
    ssl_enable=False
    ssl_context=('server/server.crt', 'server/server.key')
    #Paths
    htmlpath="./htmls/"
    readerpath="./static/reader.pool"
    jsonpath="./data.json"
    rootimgpath="./static/rootimg.pool"
    #Charset
    htmlcharset="utf-8"
    filecharset='utf-8'
    #Time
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
#Init
utils.update_from_json()
def root():
    ret=utils.readhtml("root.html")
    return ret
def reader():
    lst=os.listdir(config.readerpath)
    thi='<a href="/reader/read/?id=%s">%s</a>'
    pl=[]
    for l in lst:pl.append(thi%(l,l))
    pl.sort()
    pl="<br/>".join(pl)
    ret=utils.readhtml("reader.html")%pl
    return ret
def read():
    arg=request.args
    if "id" in arg:
        fid=arg["id"]
        lst=os.listdir(config.readerpath)
        if fid in lst:
            with open(os.path.join(config.readerpath,fid)) as f:
                ln=f.readline().strip()
                da=f.read().replace("\n","<br/>")
            pd=cache.data["pdata"]
            if fid not in pd:
                pd[fid]=[]
                rpd="无留言"
            else:
                if pd[fid]:
                    rpd="<br/><br/>".join(pd[fid])
                else:
                    rpd="无留言"
            cd=cache.data["count"]
            if fid not in cd:cd[fid]=1
            else:cd[fid]+=1
            utils.update_to_json()
            html=utils.readhtml("read.html")%(fid,ln,cd[fid],da,fid,rpd)
            return html
        else:return "Not found"
    else:return "Bad arg"
def submint(fid):
    arg=request.args
    if "content" in arg:
        if arg["content"].strip(" \n\r"):
            pd=cache.data["pdata"]
            if fid not in pd:pd[fid]=[]
            print("Submint:",arg["content"])
            if arg["content"].strip(" \n\r") not in pd[fid]:pd[fid].append(arg["content"].strip(" \n\r"))
            utils.update_to_json()
    return utils.readhtml("submint.html")%("/reader/read/?id=%s"%fid)
def manager_root():
    lst=os.listdir(config.readerpath)
    thi='<a href="/reader/manage/%s">%s</a>'
    pl=[]
    for l in lst:pl.append(thi%(l,l))
    pl.sort()
    pl="<br/>".join(pl)
    html=utils.readhtml("manager_root.html")%pl
    return html
def manager_page(fid):
    pd=cache.data["pdata"]
    cd=cache.data["count"]
    if fid not in pd:pd[fid]=[]
    if fid not in cd:cd[fid]=0
    utils.update_to_json()
    pd=pd[fid]
    cd=cd[fid]
    thi='%s<br/><a href="/reader/manage_delp/%s?content=%s">删除</a>'
    pl=[]
    for p in pd:pl.append(thi%(p,fid,parse.quote(p)))
    html=utils.readhtml("manager_page.html")%(fid,cd,fid,"<br/><br/>".join(pl))
    return html
def manager_cleancnt(fid="1"):
    cache.data["count"][fid]=0
    return utils.readhtml("template_red.html")%("/reader/manage/%s"%fid)
def manager_delp(fid="1"):
    arg=request.args
    if "content" in arg:cache.data["pdata"][fid].remove(arg["content"])
    return utils.readhtml("template_red.html")%("/reader/manage/%s"%fid)
enables.append(["/",root])
enables.append(["/reader/",reader])
enables.append(["/reader/read/",read])
enables.append(["/reader/submint/<fid>/",submint])
enables.append(["/reader/manage/",manager_root])
enables.append(["/reader/manage/<fid>/",manager_page])
enables.append(["/reader/manage_cleancnt/<fid>/",manager_cleancnt])
enables.append(["/reader/manage_delp/<fid>/",manager_delp])
app=flask.Flask(config.name)
for part in enables:
    if part not in disables:
        path,target,*keyargs=part
        if keyargs:keyargs=keyargs[0]
        app.route(path,*keyargs)(target)
if config.ssl_enable:
    app.run(host=config.ip,port=config.port,debug=config.debug,ssl_context=config.ssl_context)
else:
    app.run(host=config.ip,port=config.port,debug=config.debug)
utils.update_to_json()
