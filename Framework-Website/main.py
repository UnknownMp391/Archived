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
    port=9001
    #SSL
    ssl_enable=False
    ssl_context=('server/server.crt', 'server/server.key')
    #Paths
    htmlpath="./htmls/"
    datapath="./data/"
    jsonpath="./data.json"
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
utils.update_from_json()
def root():return utils.readhtml("index.html")

enables.append(("/",root))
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
