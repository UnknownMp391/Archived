import tkinter as tnr
from tkinter import messagebox as tnrmsg
from urllib import request as ulib
from urllib import parse as ulibp
import hashlib,os,sys,json,threading as thr,time,pprint,bs4,shutil,copy
from PIL import Image,ImageTk
import webbrowser
#LDFTER/Python(LDP)
class LDFTER_Python:
    CONFIG_PATH="./config.json"
    CONFIG={"account":{"login":False,"name":"","lid":0,"cookies":{},"uid":0,"bid":0,"bdm":"","token":"","devid":""},"cache":{"path":"./cache"}}
    CHUCK_SIZE=1024*1024*4
    TK_SLP=0.02
    API_HEADRES_UA={'User-Agent': 'LOFTER-Android 7.3.4 (PRA-AL00X; Android 8.0.0; null) WIFI'}
    DEBUG=True
    def log_thread(self,*args,**kwds):
        self.log_lock.acquire()
        self.log_default(*args,**kwds)
        self.log_lock.release()
    def log_default(self,*args,**kwds):
        if self.DEBUG:
            print(*args,**kwds)
    def init_log(self,threaded=False):
        if threaded:
            self.log_lock=thr.RLock()
            self.log=self.log_thread
        else:
            self.log=self.log_default
    def util_html_strip(self,string):
        bs4pr=bs4.BeautifulSoup(string,"html.parser")
        return bs4pr.text
    def util_text_autoreturn(self,string,length):
        lst=[]
        for i in range(0,len(string),length):
            lst.append(string[i:min(i+length,len(string))])
        return "\n".join(lst)
    def callback_menu_account_login(self):
        self.lock_login=False
        self.toplevel_login=tnr.Toplevel()
        self.toplevel_login.title("登陆")
        self.toplevel_login.geometry("400x320")
        self.label_login_head=tnr.Label(self.toplevel_login,text="登陆LOFTER账号",font=("",16))
        self.label_login_head.pack(fill="both",pady=20)
        self.frame_login_user=tnr.Frame(self.toplevel_login)
        self.frame_login_pass=tnr.Frame(self.toplevel_login)
        self.frame_login_user.pack(fill="both")
        self.frame_login_pass.pack(fill="both")
        self.label_login_user=tnr.Label(self.frame_login_user,text="手机号:")
        self.label_login_pass=tnr.Label(self.frame_login_pass,text="密码:")
        self.label_login_user.pack(side="left",padx=10,pady=10)
        self.label_login_pass.pack(side="left",padx=10,pady=10)
        self.entry_login_user=tnr.Entry(self.frame_login_user)
        self.entry_login_pass=tnr.Entry(self.frame_login_pass)
        self.entry_login_user.pack(fill="both",padx=16,pady=10)
        self.entry_login_pass.pack(fill="both",padx=16,pady=10)
        self.entry_login_pass.bind("<Return>",self.callback_login_login_bind)
        self.frame_login_button=tnr.Frame(self.toplevel_login)
        self.frame_login_button.pack(fill="both",padx=20,pady=20)
        self.button_login_login=tnr.Button(self.frame_login_button,text="确认",command=self.callback_login_login)
        self.button_login_cancel=tnr.Button(self.frame_login_button,text="取消",command=self.callback_login_cancel)
        self.button_login_login.pack(side="right",padx=40,pady=10)
        self.button_login_cancel.pack(side="left",padx=40,pady=10)
        self.label_login_status=tnr.Label(self.toplevel_login)
        self.label_login_status.pack()
    def callback_login_login(self):
        if not self.lock_login:
            self.lock_login=True
            self.label_login_status["text"]="登陆中..."
            self.tk.update()
            if self.config_get("account/login"):
                self.callback_menu_account_logout()
            user=self.entry_login_user.get()
            pas=self.entry_login_pass.get()
            self.log("Account login",user,pas)
            pash=hashlib.sha256(pas.encode("utf-8"))
            pash=pash.hexdigest()
            if user and pas:
                #ret=self.api_post("https://www.lofter.com/lpt/login.do?product=lofter-android-7.7.6","phone=%s&passport=%s&clientType=0&sourceType=0&type=0&deviceType=0"%(user,pash))
                ret=self.api_post("https://www.lofter.com/lpt/login.do?product=lofter-android-7.7.6","blogName=%s&password=%s"%(user,pash))
                ret=json.loads(ret)
                if ret["result"]==0:
                    self.log("Account login scucess")
                    self.label_login_status["text"]="登陆成功..."
                    self.tk.update()
                    self.config_set("account/login",True)
                    self.config_set("account/uid",ret["userid"])
                    self.config_set("account/bid",ret["userid"])
                    self.config_set("account/devid",ret["deviceid"])
                    self.config_set("account/token",ret["token"])
                    self.update_account()
                    self.toplevel_login.destroy()
                else:
                    self.log("Account login failed",ret["result"],ret["status"],ret["desc"])
                    if ret["status"]==460:
                        self.label_login_status["text"]="用户名或者密码错\nApp显示 "+ret["desc"]
                    if ret["status"]==420:
                        self.label_login_status["text"]="手机号格式错误\nApp显示 "+ret["desc"]
            else:
                self.log("Account login info error")
                self.label_login_status["text"]="请输入正确账号"
            self.lock_login=False
    def callback_login_login_bind(self,*args,**kwds):
        self.callback_login_login()
    def callback_login_cancel(self):
        self.toplevel_login.destroy()
    def callback_menu_account_logout(self):
        self.log("Account logout")
        if self.config_get("account/login"):
            ret=json.loads(self.api_get("https://api.lofter.com/v2.0/autoLogin.api?product=lofter-android-7.7.6"))
            self.config_set("account/uid",ret["response"]["userId"])
            self.config_set("account/login",False)
            self.config_set("account/token","")
            self.update_account()
        else:
            tnrmsg.showerror("错误","你还未登陆")
    def update_account(self):
        self.api_cookies={}
        self.config_writeback()
        self.init_api()
        self.config_writeback()
        self.config_dump()
        self.update_gui()
        self.recommend_list_lock.acquire()
        self.recommend_list=[]
        self.recommend_list_lock.release()
        self.text_recommend_main.delete(0.0,"end")
        self.init_recommend()
    def __init__(self):
        self.init_log(False)
        self.log("App init")
        self.init_util()
        self.init_config()
        self.init_cache()
        self.init_api()
        self.init_log(True)
        self.init_thread()
        self.init_blogif()
        self.init_image()
        self.init_gui()
        self.init_recommend()
        self.init_recommend_gui()
    def init_util(self):
        self.log("Util init")
        self.util_call_main_list=[]
        self.util_call_main_lock=thr.RLock()
        self.util_call_main_status=False
    def util_call_main(self,callback,*args,**kwds):
        self.util_call_main_lock.acquire()
        self.util_call_main_list.append((callback,args,kwds))
        self.log("Util call main post length",len(self.util_call_main_list))
        self.util_call_main_status=True
        self.util_call_main_lock.release()
    def init_config(self):
        self.log("Config init")
        self.config_load()
    def init_cache(self):
        self.log("Cache init")
        self.cache_load()
    def cache_load(self):
        self.log("Cache load")
        if os.path.isfile(self.config_get("cache/path")):
            self.cache_proper()
            self.cache_create()
        elif os.path.isdir(self.config_get("cache/path")):
            if os.path.isfile(os.path.join(self.config_get("cache/path"),"data.json")):
                f=open(os.path.join(self.config_get("cache/path"),"data.json"))
                try:
                    meta,cache=json.load(f)
                except:
                    self.log("Cache broken,refresh")
                    meta=[time.time(),time.time()]
                    cache=[]
                finally:
                    f.close()
                self.log("Attach to a exist cache created at",meta[0],"modifer at",meta[1],"with",len(cache),"records")
                self.cache=cache
                self.cache_count=meta[2]
                self.cache_ctime=meta[0]
                self.cache_mtime=meta[1]
            else:
                self.cache_proper()
                self.cache_create()
        else:
            self.cache_create()
    def cache_create(self):
        self.log("Cache create")
        os.mkdir(self.config_get("cache/path"))
        f=open(os.path.join(self.config_get("cache/path"),"data.json"),"w")
        f.close()
        self.cache_ctime=time.time()
        self.cache_mtime=time.time()
        self.cache_count=0
        self.cache={}
        self.cache_dump()
    def cache_dump(self):
        self.log("Cache save")
        self.cache_mtime=time.time()
        f=open(os.path.join(self.config_get("cache/path"),"data.json"),"w")
        json.dump([[self.cache_ctime,self.cache_mtime,self.cache_count],self.cache],f)
        f.close()
    def cache_exist(self,pth):
        self.log("Cache check",pth)
        if pth in self.cache:
            return True
        else:
            return False
    def cache_get(self,pth):
        self.log("Cache get",pth)
        if self.cache_exist(pth):
            return os.path.join(self.config_get("cache/path"),self.cache[pth])
        else:
            self.cache_add(pth,block=True)
            return self.cache_get(pth)
    def cache_add(self,pth,block=False):
        if pth in self.cache or pth in self.thread_cache_list:
            self.log("Cache add ignore",pth)
        else:
            self.log("Cache add",pth)
            urlp=ulibp.urlparse(pth,allow_fragments=True)
            extra=os.path.basename(urlp.path).split(".")[-1]
            self.thread_cache_push(pth,"%x.%s"%(self.cache_count,extra))
            self.cache_count+=1
            if block:
                evt=thr.Event()
                self.thread_cache_callback_events[pth]=evt
                while not evt.is_set():
                    self.tk.update()
                    time.sleep(self.TK_SLP)
                del self.thread_cache_callback_events[pth]
    def cache_proper(self):
        self.log("Cache proper")
        shutil.move(self.config_get("cache/path"),os.path.join(os.path.dirname(self.config_get("cache/path")),os.path.basename(self.config_get("cache/path")+(".old-%f"%time.time()))))
    def config_load(self):
        self.log("Config load")
        if not os.path.isfile(self.CONFIG_PATH):
            self.config_create()
        else:
            f=open(self.CONFIG_PATH)
            self.config=json.load(f)
            f.close()
        self.config_cache={}
    def config_create(self):
        self.log("Config create")
        self.config=self.CONFIG
        self.config_dump()
    def config_dump(self):
        f=open(self.CONFIG_PATH,"w")
        self.log("Config dump")
        json.dump(self.config,f)
        f.close()
    def config_writeback(self):
        self.log("Config writeback")
        self.config_set("account/cookies",self.api_cookies)
    def config_hit(self,key,norescu=False):
        self.log("Config hit",key)
        layers=key.split("/")
        current=self.config
        try:
            for layer in layers[:-1]:
                current=current[layer]
        except KeyError:
            self.log("Config hit miss",key)
            current=self.config
            miss_current=copy.deepcopy(self.CONFIG)
            for layer in layers[:-1]:
                miss_current=miss_current[layer]
                current[layer]=miss_current
            current[layers[-1]]=miss_current[layers[-1]]
            if norescu:
                raise
            self.config_hit(key,True)
        self.config_cache[key]=[current[layers[-1]],current]
    def config_get(self,key):
        if key not in self.config_cache:
            self.config_hit(key)
        self.log("Config get",key,self.config_cache[key][0])
        return self.config_cache[key][0]
    def config_set(self,key,value):
        if key not in self.config_cache:
            self.config_hit(key)
        self.config_cache[key][0]=value
        self.config_cache[key][1][key.split("/")[-1]]=value
        self.log("Config set",key,self.config_cache[key][0])
    def init_blogif(self):
        self.blogif={}
    def blogif_update(self,bid,bnk,bai):
        if bid not in self.blogif:
            self.log("BlogIf add",bid,bnk,bai)
            self.blogif[bid]=[bnk,bai]
            self.cache_add(bai)
        else:
            exist=self.blogif_get(bid)
            if bnk!=exist[0] or bai!=exist[1]:
                self.log("BlogIf update",bid,bnk,bai)
                self.blogif[bid][0]=bnk
                self.blogif[bid][1]=bai
                self.image_add(bai)
    def blogif_get(self,bid):
        self.log("BlogIf get",bid)
        if bid in self.blogif:
            return self.blogif[bid]
        else:
            raise Exception("Not impl Get blog infornamtion standalone")
    def blogif_avatar_get(self,bid,bs=64):
        self.log("BlogIf avatar get",bid)
        return self.image_get(self.blogif_get(bid)[1],bs)
    def init_api(self):
        self.log("API init")
        self.api_headers={}
        for key in self.API_HEADRES_UA:
            self.api_headers[key]=self.API_HEADRES_UA[key]
        if self.config_get("account/login"):
            self.api_headers["deviceid"]=self.config_get("account/devid")
            self.api_headers["LOFTER-PHONE-LOGIN-AUTH"]=self.config_get("account/token")
        self.init_api_cookies()
    def update_api_cookies(self,cookies):
        if cookies:
            for key in cookies:
                if key not in self.api_cookies:
                    self.api_cookies[key]=""
                if self.api_cookies[key]!=cookies[key]:
                    self.log("Update cookies",key,cookies[key])
                    self.api_cookies[key]=cookies[key]
    def update_statusbar(self):
        if self.config_get("account/login"):
            self.statusbar["text"]="已登录 名称:%s UID:%s BlogID:%s LID:%s BDM:%s"%(self.config_get("account/name"),self.config_get("account/uid"),self.config_get("account/bid"),self.config_get("account/lid"),self.config_get("account/bdm"))
        else:
            self.statusbar["text"]="未登录"
    def update_gui(self):
        self.update_statusbar()
        self.util_call_main(self.update_recommend_gui,10)
    def update_recommend(self,sync=False):
        if sync:
            self.log("Recommend update as sync mode")
            self.callback_update_recommand(self.api_get("https://api.lofter.com/recommend/exploreRecom.json?product=lofter-android-7.7.6&supportposttypes=1%2C2%2C3%2C4%2C5%2C6",False))
        else:
            self.log("Recommend update as ansync mode")
            self.api_get_ansync("https://api.lofter.com/recommend/exploreRecom.json?product=lofter-android-7.7.6&supportposttypes=1%2C2%2C3%2C4%2C5%2C6",self.callback_update_recommand)
    def callback_update_recommand(self,data):
        self.log("Recommend update api done")
        #f=open("debug/%s"%(time.time()),"w")
        #f.write(data)
        #f.close()
        data=json.loads(data)
        if data["code"]==0:
            self.log("Recommend update api data correct length",data["data"]["offset"])
            for post in data["data"]["list"]:
                if "title" in post["postData"]["postView"]:
                    r_title=post["postData"]["postView"]["title"]
                else:
                    r_title=""
                resu=[post["postData"]["postView"]["type"],
                      post["postData"]["postView"]["blogId"],
                      post["postData"]["postView"]["id"],
                      r_title,
                      self.util_html_strip(post["postData"]["postView"]["digest"]),
                      post["postData"]["postView"]["tagList"],
                      post["postData"]["postView"]["publishTime"],
                      (
                          post["postData"]["postCount"]["favoriteCount"],
                          post["postData"]["postCount"]["responseCount"],
                          post["postData"]["postCount"]["shareCount"],
                          post["postData"]["postCount"]["hotCount"],
                          post["postData"]["postCount"]["subscribeCount"],
                      ),
                      (post["blogInfo"]["blogName"],
                       post["blogInfo"]["blogNickName"],
                      ),
                      None
                    ]
                if resu[0]==2:
                    resu[9]=(
                        post["postData"]["postView"]["firstImage"]["orign"],
                        post["postData"]["postView"]["firstImage"]["ow"],
                        post["postData"]["postView"]["firstImage"]["oh"]
                    )
                    self.cache_add(resu[9][0])
                self.blogif_update(post["blogInfo"]["blogName"],post["blogInfo"]["blogNickName"],post["blogInfo"]["bigAvaImg"])
                self.log("Recommend update data",resu[0],resu[8][1],resu[3])
                self.recommend_list_lock.acquire()
                self.recommend_list.append(resu)
                self.recommend_list_lock.release()
        else:
            self.log("Recommend update api data error",data["code"],data["msg"])
    def init_recommend(self):
        self.log("Recommend init")
        self.recommend_list=[]
        self.recommend_list_lock=thr.RLock()
        self.update_recommend(True)
    def recommend_pop(self):
        self.recommend_list_lock.acquire()
        data=self.recommend_list[0]
        del self.recommend_list[0]
        recmlen=len(self.recommend_list)
        self.recommend_list_lock.release()
        self.log("Recommend pop current len",recmlen)
        if recmlen<=10:
            self.log("Recommend less,update")
            self.update_recommend()
        return data
    def callback_tk_configure(self,event):
        if event:
            if self.tk_height!=event.height or self.tk_width!=event.width:
                self.tk_height=self.tk.winfo_height()
                self.tk_width=self.tk.winfo_width()
                if self.tk_height!=event.height or self.tk_width!=event.width:
                    pass           
    def init_api_cookies(self):
        self.log("API Cookie init")
        self.api_cookies=self.config_get("account/cookies")
        self.api_cookie=""
        for key in self.api_cookies:
            self.api_cookie+="%s=%s;"%(key,self.api_cookies)
        self.api_headers["Cookie"]=self.api_cookie
    def api_post_sync(self,url,data=""):
        if type(data)==str:
            data=data.encode("utf-8")
        req=ulib.Request(url,method="POST",data=data,headers=self.api_headers)
        resp=ulib.urlopen(req)
        ret=resp.read()
        if "www.lofter" in url:
            print(url,data,self.api_headers)
            print(ret)
            raise
        resp.close()
        if "Set-Cookie" in resp.headers:
            cookie=resp.headers["Set-Cookie"]
            cookies={}
            if cookie:
                for entry in cookie.split(";"):
                    key,value=entry.split("=",1)
                    cookies[key]=value
        else:
            cookies={}
        return ret.decode("utf-8"),cookies
    def api_get_sync(self,url):
        req=ulib.Request(url,headers=self.api_headers)
        resp=ulib.urlopen(req)
        ret=resp.read()
        resp.close()
        if "Set-Cookie" in resp.headers:
            cookie=resp.headers["Set-Cookie"]
            cookies={}
            if cookie:
                for entry in cookie.split(";"):
                    if "=" in entry:
                        key,value=entry.split("=",1)
                        cookies[key]=value
        else:
            cookies={}
        return ret.decode("utf-8"),cookies
    def api_get_callback(self,ret):
        self.callback_api_get_data_ret=ret
        self.callback_api_get_event.set()
    def api_get(self,url,tk=True):
        self.log("API get",url)
        self.thread_api_push(0,url,"",self.api_get_callback)
        if tk:
            while not self.callback_api_get_event.is_set():
                self.tk.update()
                time.sleep(self.TK_SLP)
        else:
            self.callback_api_get_event.wait()
        self.callback_api_get_event.clear()
        return self.callback_api_get_data_ret
    def api_get_ansync(self,url,callback):
        self.log("API get ansync",url)
        self.thread_api_push(0,url,"",callback)
    def api_post_ansync(self,url,data,callback):
        self.log("API post ansync",url)
        self.thread_api_push(1,url,data,callback)
    def api_post_callback(self,ret):
        self.callback_api_post_data_ret=ret
        self.callback_api_post_event.set()
    def api_post(self,url,data="",tk=True):
        self.log("API post",url,"data",data)
        self.thread_api_push(1,url,data,self.api_post_callback)
        if tk:
            while not self.callback_api_post_event.is_set():
                self.tk.update()
                time.sleep(0.02)
        else:
            self.callback_api_post_event.wait()
        return self.callback_api_post_data_ret
    def api_detail(self,bid,pid):
        return json.loads(self.api_post("https://api.lofter.com/oldapi/post/detail.api","product=lofter-android-7.3.4&targetblogid=%s&supportposttypes=1,2,3,4,5,6&offset=0&postdigestnew=1&postid=%s&blogId=%s&checkpwd=1&needgetpoststat=1"%(bid,pid,bid)))
    def init_thread(self):
        self.log("Thread init")
        self.thread_api_event=thr.Event()
        self.callback_api_get_event=thr.Event()
        self.callback_api_post_event=thr.Event()
        self.thread_api_list=[]
        self.thread_api_list_lock=thr.RLock()
        self.thread_api_run=True
        self.thread_api=thr.Thread(target=self.thread_api,daemon=True)
        self.thread_cache_list_lock=thr.Lock()
        self.thread_cache_list_event=thr.Event()
        self.thread_cache_callback_events={}
        self.thread_cache_list=[]
        self.thread_cache_run=True
        self.thread_cache=thr.Thread(target=self.thread_cache,daemon=True)
        self.thread_api.start()
        self.thread_cache.start()
    def init_gui(self):
        self.log("GUI init")
        self.tk=tnr.Tk()
        self.tk.geometry("800x600")
        self.tk_width,self.tk_height=self.tk.winfo_width(),self.tk.winfo_height()
        self.tk.bind("<Configure>",self.callback_tk_configure)
        self.tk.title("LDFTER v1.0.0")
        self.menu=tnr.Menu(self.tk)
        self.menu_account=tnr.Menu(self.menu,tearoff=False)
        self.menu_account.add_command(label="登陆",command=self.callback_menu_account_login)
        self.menu_account.add_command(label="退出登陆",command=self.callback_menu_account_logout)
        self.menu_software=tnr.Menu(self.menu,tearoff=False)
        self.menu_software.add_command(label="关于LDFTER",command=self.callback_menu_software_about)
        self.menu_software.add_command(label="开发者主页",command=self.callback_menu_software_about_maker)
        self.menu.add_cascade(label="账号",menu=self.menu_account)
        self.menu.add_cascade(label="软件",menu=self.menu_software)
        self.statusbar=tnr.Label(self.tk,text="",anchor="w")
        self.statusbar.pack(side="bottom",fill="x")
        self.tk["menu"]=self.menu
        self.update_gui()
        self.frame_recommend_main=tnr.Frame(self.tk)
        self.frame_recommend_main.pack(fill="both",expand=True)
        self.text_recommend_main=tnr.Text(self.frame_recommend_main,yscrollcommand=self.callback_recommend_scroll)
        self.text_recommend_main.pack(side=tnr.LEFT,fill="both",expand=True)
    def callback_menu_software_about(self):
        tnrmsg.showinfo("关于","LDFTER v1.0.0 by UnknownMp\n开放的基于Python的第三方LOFTER客户端\n轻量,无广\nPS:前期开发,有亿点简陋")
    def callback_menu_software_about_maker(self):
        webbrowser.open("https://unknownmp.lofter.com")
    def callback_recommend_scroll(self,start=None,end=None):
        if start!=None and end!=None:
            end=float(end)
            if end>0.8:
                self.text_recommend_updating=True
                self.update_recommend_gui(2)
            else:
                self.text_recommend_updating=False
    def init_recommend_gui(self):
        self.log("Gui recommend init")
        self.text_recommend_updating=False
        self.recommend_current_list=[]
        self.util_call_main(self.update_recommend_gui,10)
    def init_image(self):
        self.log("Init")
        self.image={}
        self.image_raw={}
    def image_exist(self,pth,tw=0,th=0):
        self.log("Image check",pth,tw,th)
        if (pth,tw,th) in self.image:
            return True
        else:
            return False
    def image_get(self,pth,tw=0,th=0):
        self.log("Image get",pth,tw,th)
        if self.image_exist(pth,tw,th):
            return self.image[(pth,tw,th)]
        else:
            self.image_add(pth,tw,th)
            return self.image_get(pth,tw,th)
    def image_raw_get(self,pth):
        self.log("Image raw get",pth)
        if pth not in self.image_raw:
            return self.image_raw_add(pth)
        else:
            return self.image_raw[pth]
    def image_raw_add(self,pth):
        self.log("Image raw add",pth)
        if pth not in self.image_raw:
            self.image_raw[pth]=Image.open(self.cache_get(pth))
        return self.image_raw[pth]
    def image_add(self,pth,tw=0,th=0):
        if not self.image_exist(pth,tw,th):
            if tw==0 and th==0:
                img=Image.open(self.cache_get(pth))
                self.image_raw[pth]=img
            elif th==0 and tw!=0:
                rimg=self.image_raw_get(pth)
                rth=round(tw*(rimg.height/rimg.width))
                img=rimg.resize((tw,rth))
            elif tw==0 and th!=0:
                rimg=self.image_raw_get(pth)
                rtw=round(th*(rimg.width/rimg.height))
                img=rimg.resize((rtw,th))
            self.log("Image add",pth,tw,th)
            imgtk=ImageTk.PhotoImage(img)
            self.image[(pth,tw,th)]=imgtk
            return imgtk
    def util_callback_warp(self,callback,*args,**kwds):
        return lambda event=None:callback(event,*args,**kwds)
    def update_recommend_gui(self,count=1):
        self.log("Recommend GUI update",count)
        for i in range(count):
            cur=self.recommend_pop()
            def callback(event,bdm,bid,pid):
                webbrowser.open("https://%s.lofter.com/post/%x_%x"%(bdm,bid,pid))
            callback=self.util_callback_warp(callback,cur[8][0],cur[1],cur[2])
            cframe=tnr.Frame(self.text_recommend_main)
            cframe.bind("<Button-1>",callback)
            titlel=tnr.Label(cframe,text=cur[3],anchor="nw",font=("",20))
            if cur[0]==2:
                titlel["image"]=self.image_get(cur[9][0])
            titlel.pack(fill="x")
            titlel.bind("<Button-1>",callback)
            if cur[4]:
                digestl=tnr.Label(cframe,text=self.util_text_autoreturn(cur[4],40),anchor="nw")
                digestl.pack(fill="x")
                digestl.bind("<Button-1>",callback)
            tags=""
            for i in cur[5]:
                tags+="#"+i+" "
            tagl=tnr.Label(cframe,text=tags,anchor="nw",font=("",9))
            tagl.pack(fill="x")
            aurl=tnr.Label(cframe,text=cur[8][1],anchor="nw",font=("",8),image=self.blogif_avatar_get(cur[8][0]),compound="left")
            aurl.pack(fill="x")
            pbtl=tnr.Label(cframe,text=time.asctime(time.localtime(cur[6])),anchor="nw",font=("",8))
            pbtl.pack(fill="x")
            self.text_recommend_main.window_create(tnr.END,window=cframe)
            self.text_recommend_main.insert(tnr.END,"\n"+"="*30+"\n")
        self.text_recommend_main.mark_set("insert","end")
    def destroy(self):
        self.log("GUI destroy")
        self.run=False
    def thread_api_push(self,method,url,data,callback):
        self.log("Thread API push",method,url,data)
        self.thread_api_list_lock.acquire()
        self.thread_api_list.append((method,url,data,callback))
        self.thread_api_list_lock.release()
        self.thread_api_event.set()
    def thread_cache_push(self,pth,dst):
        self.log("Thread Cache push",pth,dst)
        self.thread_cache_list_lock.acquire()
        self.thread_cache_list.append((pth,dst))
        self.thread_cache_list_lock.release()
        self.thread_cache_list_event.set()
    def thread_api(self):
        self.log("Thread api")
        while self.thread_api_run:
            self.thread_api_event.wait()
            self.thread_api_event.clear()
            if self.thread_api_run:
                self.thread_api_list_lock.acquire()
                while self.thread_api_list:
                    method,url,data,callback=self.thread_api_list[0]
                    self.log("Multi api proc",method,url,data)
                    if method==0:
                        resp=self.api_get_sync(url)
                    if method==1:
                        resp=self.api_post_sync(url,data)
                    callback(resp[0])
                    self.update_api_cookies(resp[1])
                    del self.thread_api_list[0]
                self.thread_api_list_lock.release()
    def thread_cache(self):
        self.log("Thread cache")
        while self.thread_cache_run:
            self.thread_cache_list_event.wait()
            self.thread_cache_list_event.clear()
            if self.thread_cache_run:
                self.thread_cache_list_lock.acquire()
                while self.thread_cache_list:
                    pth,fm=self.thread_cache_list[0]
                    if pth in self.cache:
                        self.log("Cache ingore",pth,fm)
                    else:
                        self.log("Cache get",pth,fm)
                        dst=os.path.join(self.config_get("cache/path"),fm)
                        req=ulib.Request(pth,headers=self.api_headers)
                        resp=ulib.urlopen(req)
                        f=open(dst,mode="wb")
                        buf=resp.read(self.CHUCK_SIZE)
                        while buf:
                            f.write(buf)
                            buf=resp.read(self.CHUCK_SIZE)
                        f.close()
                        resp.close()
                        self.cache[pth]=fm
                    del self.thread_cache_list[0]
                self.thread_cache_list_lock.release()
    def __call__(self):
        self.log("App start")
        self.run=True
        self.tk.protocol("WM_DELETE_WINDOW", self.destroy)
        while self.run:
            self.tk.update()
            if self.util_call_main_status:
                self.log("Util call main")
                self.util_call_main_lock.acquire()
                for callback,args,kwds in self.util_call_main_list:
                    callback(*args,**kwds)
                    self.util_call_main_list=[]
                self.util_call_main_lock.release()
                self.util_call_main_status=False
            else:
                time.sleep(self.TK_SLP)
        self.tk.destroy()
        self.log("Save config")
        self.config_writeback()
        self.config_dump()
        self.cache_dump()
        self.log("App close")
ldfter_python=LDFTER_Python()
ldfter_python()
