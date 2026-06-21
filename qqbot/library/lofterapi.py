from urllib import parse as ulibp,request as ulib
import json
from . import config

class LOFTERAPI():
    USER_AGENT='LOFTER-Android 7.3.4 (PRA-AL00X; Android 8.0.0; null) WIFI'
    def __init__(self,config):
        self.recommend_offset=0
        self.config=config
        self.headers={
            "User-Agent":self.USER_AGENT,
            "deviceid":"",
            "LOFTER-PHONE-LOGIN-AUTH":""
        }
        self.cookies=self.config["cookies"]
        self.headers["deviceid"]=self.config["devid"]
        self.headers["LOFTER-PHONE-LOGIN-AUTH"]=self.config["LPLA"]
    def updatecookie(self,data=None):
        if data==None:
            if self.cookies:
                cookie=""
                for key,value in self.cookies.items():
                    cookie+="%s=%s;"%(key,value)
                return cookie
        else:
            return
            for entry in data.split(";"):
                key,value=entry.split("=",1)
                self.cookies[key]=value
    def __call__(self):
        self.config["cookies"]=self.cookies
        return self.config
    def api_get(self,url):
        if self.cookies:
            self.headers["Cookie"]=self.updatecookie()
        else:
            if "Cookie" in self.headers:
                del self.headers["Cookie"]
        request=ulib.Request(url,headers=self.headers)
        response=ulib.urlopen(request)
        result=response.read()
        response.close()
        if "Set-Cookie" in response.headers:
            self.updatecookie(response.headers["Set-Cookie"])
        return json.loads(result)
    def api_get_raw(self,url):
        if self.cookies:
            self.headers["Cookie"]=self.updatecookie()
        else:
            if "Cookie" in self.headers:
                del self.headers["Cookie"]
        request=ulib.Request(url,headers=self.headers)
        response=ulib.urlopen(request)
        result=response.read()
        response.close()
        if "Set-Cookie" in response.headers:
            self.updatecookie(response.headers["Set-Cookie"])
        return result
    def api_post(self,url,data=b""):
        global allr,allp
        if type(data)==str:
            data=data.encode("utf-8")
        if self.cookies:
            self.headers["Cookie"]=self.updatecookie()
        else:
            if "Cookie" in self.headers:
                del self.headers["Cookie"]
        request=ulib.Request(url,method="POST",data=data,headers=self.headers)
        allr=request
        response=ulib.urlopen(request)
        allp=response
        result=response.read()
        response.close()
        if "Set-Cookie" in response.headers:
            self.updatecookie(response.headers["Set-Cookie"])
        return json.loads(result)
    def recommend(self,count=None):
        ret=self.api_get("https://api.lofter.com/recommend/exploreRecom.json?product=lofter-android-7.7.6&supportposttypes=1%2C2%2C3%2C4%2C5%2C6%&"+"offset=%i"%self.recommend_offset)
        if "code" in ret:
            if 0==ret["code"]:
                self.recommend_offset+=ret["data"]["offset"]
                return 0,ret["data"]["list"]
            else:
                return ret["code"],ret["desc"]
        else:
            return -1,ret
    def detail(self,bid,pid):
        ret=lftapi.api_post("https://api.lofter.com/oldapi/post/detail.api","product=lofter-android-7.3.4&targetblogid=%i&supportposttypes=1,2,3,4,5,6&offset=0&postdigestnew=1&postid=%i&blogId=%i&checkpwd=1&needgetpoststat=1"%(bid,pid,bid))
        if "meta" in ret:
            if ret["meta"]["status"]==200:
                return 0,ret["response"]["posts"][0]
            else:
                return ret["meta"]["status"],ret["meta"]["msg"]
        else:
            return -1,ret
