import tkinter as tnr
from tkinter import messagebox as tnrmsg
from urllib import request as ulib
from urllib import parse as ulibp
import hashlib,os,sys,json,threading as thr,time,pprint,bs4

import webbrowser
#LDFTER/Python(LDP)
class LDFTER_Python:
    CONFIG_PATH="./config.json"
    CONFIG={"account":{"login":False,"name":"","lid":0,"cookies":{},"uid":0,"bid":0,"bdm":"","token":"","devid":""}}
    api_headers_ua={'User-Agent': 'LOFTER-Android 7.3.4 (PRA-AL00X; Android 8.0.0; null) WIFI'}
    def log_thread(self,*args,**kwds):
        self.log_lock.acquire()
        self.log_default(*args,**kwds)
        self.log_lock.release()
    def log_default(self,*args,**kwds):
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
        if self.config_get("account/login"):
            tnrmsg.showwarning("Warning","已经登陆\n若要切换账号,请先退出登陆")
        else:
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
            user=self.entry_login_user.get()
            pas=self.entry_login_pass.get()
            self.log("Account login",user,pas)
            pash=hashlib.sha256(pas.encode("utf-8"))
            pash=pash.hexdigest()
            if user and pas:
                ret=self.api_post("https://www.lofter.com/lpt/login.do?product=lofter-android-7.7.6","phone=%s&passport=%s&clientType=0&sourceType=0&type=0&deviceType=0"%(user,pash))
                ret=json.loads(ret)
                if ret["result"]==0:
                    self.log("Account login scucess")
                    self.label_login_status["text"]="登陆成功..."
                    self.tk.update()
                    self.config_set("account/login",True)
                    self.config_set("account/uid",ret["userid"])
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
        if self.config_get("account/login"):
            self.update_info()
        self.config_writeback()
        self.config_dump()
        self.update_statusbar()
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
        self.init_api()
        self.init_thread()
        self.init_log(True)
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
        self.config_load()
    def config_load(self):
        self.log("Config load")
        if not os.path.isfile(self.CONFIG_PATH):
            self.config_create()
        else:
            self.config_file_fp=open(self.CONFIG_PATH)
            self.config_file=self.config_file_fp.read()
            self.config_file_fp.close()
            self.config=json.loads(self.config_file)
        self.config_cache={}
    def config_create(self):
        self.log("Config create")
        self.config=self.CONFIG
        self.config_dump()
    def config_dump(self):
        self.log("Config dump")
        self.config_file=json.dumps(self.config)
        self.config_file_fp=open(self.CONFIG_PATH,"w")
        self.config_file_fp.write(self.config_file)
        self.config_file_fp.close()
    def config_writeback(self):
        self.log("Config writeback")
        self.config_set("account/cookies",self.api_cookies)
    def config_hit(self,key):
        self.log("Config hit",key)
        layers=key.split("/")
        current=self.config
        for layer in layers[:-1]:
            current=current[layer]
        if layers[-1] not in current:
            self.log("Config hit miss",key)
            miss_current=self.CONFIG
            for miss_layer in layers[:-1]:
                miss_current=miss_current[miss_layer]
            current[layers[-1]]=miss_current[layers[-1]]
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
    def init_api(self):
        self.log("API init")
        self.api_headers={}
        for key in self.api_headers_ua:
            self.api_headers[key]=self.api_headers_ua[key]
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
    def update_info(self):
        self.config_set("account/bid",json.loads(self.api_get("https://api.lofter.com/v1.1/usercount.api?product=lofter-android-7.7.6"))['response'][0]["blogId"])
    def update_statusbar(self):
        if self.config_get("account/login"):
            self.statusbar["text"]="已登录 名称:%s UID:%s BlogID:%s LID:%s BDM:%s"%(self.config_get("account/name"),self.config_get("account/uid"),self.config_get("account/bid"),self.config_get("account/lid"),self.config_get("account/bdm"))
        else:
            self.statusbar["text"]="未登录"
    def update_recommend(self,sync=False):
        if sync:
            self.log("Recommend update as sync mode")
            self.callback_update_recommand(self.api_get("https://api.lofter.com/recommend/exploreRecom.json?product=lofter-android-7.7.6&supportposttypes=1%2C2%2C3%2C4%2C5%2C6",False))
        else:
            self.log("Recommend update as ansync mode")
            self.api_get_ansync("https://api.lofter.com/recommend/exploreRecom.json?product=lofter-android-7.7.6&supportposttypes=1%2C2%2C3%2C4%2C5%2C6",self.callback_update_recommand)
    def callback_update_recommand(self,data):
        self.log("Recommend update api done")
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
                      [
                          post["postData"]["postCount"]["favoriteCount"],
                          post["postData"]["postCount"]["responseCount"],
                          post["postData"]["postCount"]["shareCount"],
                          post["postData"]["postCount"]["hotCount"],
                          post["postData"]["postCount"]["subscribeCount"],
                      ],
                      [post["blogInfo"]["blogName"],
                       post["blogInfo"]["blogNickName"],
                       post["blogInfo"]["bigAvaImg"],
                      ],
                      None
                    ]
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
        self.multi_api_push(0,url,"",self.api_get_callback)
        if tk:
            while not self.callback_api_get_event.is_set():
                self.tk.update()
                time.sleep(0.02)
        else:
            self.callback_api_get_event.wait()
        self.callback_api_get_event.clear()
        return self.callback_api_get_data_ret
    def api_get_ansync(self,url,callback):
        self.log("API get ansync",url)
        self.multi_api_push(0,url,"",callback)
    def api_post_ansync(self,url,data,callback):
        self.log("API post ansync",url)
        self.multi_api_push(1,url,data,callback)
    def api_post_callback(self,ret):
        self.callback_api_post_data_ret=ret
        self.callback_api_post_event.set()
    def api_post(self,url,data="",tk=True):
        self.log("API post",url,"data",data)
        self.multi_api_push(1,url,data,self.api_post_callback)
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
        self.multi_api_list=[]
        self.thread_api_list_lock=thr.RLock()
        self.thread_api_run=True
        self.thread_api=thr.Thread(target=self.multi_api,daemon=True)
        self.thread_api.start()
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
        self.update_statusbar()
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
        self.text_recommend_updating=False
        self.recommend_current_list=[]
        self.util_call_main(self.update_recommend_gui,10)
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
            if cur[3]:
                titlel=tnr.Label(cframe,text=cur[3],anchor="nw",font=("",20))
                titlel.pack(fill="x")
                titlel.bind("<Button-1>",callback)
            digestl=tnr.Label(cframe,height=3,text=self.util_text_autoreturn(cur[4],40),anchor="nw")
            digestl.pack(fill="x")
            digestl.bind("<Button-1>",callback)
            self.text_recommend_main.window_create(tnr.END,window=cframe)
            self.text_recommend_main.insert(tnr.END,"\n"+"="*30+"\n")
        self.text_recommend_main.mark_set("insert","end")
    def destroy(self):
        self.log("GUI destroy")
        self.run=False
    def multi_api_push(self,method,url,data,callback):
        self.thread_api_list_lock.acquire()
        self.multi_api_list.append((method,url,data,callback))
        self.thread_api_list_lock.release()
        self.thread_api_event.set()
    def multi_api(self):
        while self.thread_api_run:
            self.thread_api_event.wait()
            self.thread_api_event.clear()
            if not self.thread_api_run:
                break
            self.thread_api_list_lock.acquire()
            while self.multi_api_list:
                method,url,data,callback=self.multi_api_list[0]
                self.log("Multi api proc",method,url,data)
                if method==0:
                    resp=self.api_get_sync(url)
                if method==1:
                    resp=self.api_post_sync(url,data)
                callback(resp[0])
                self.update_api_cookies(resp[1])
                del self.multi_api_list[0]
            self.thread_api_list_lock.release()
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
                time.sleep(0.005)
        self.tk.destroy()
        self.log("Save onfig")
        self.config_writeback()
        self.config_dump()
        self.log("App close")
ldfter_python=LDFTER_Python()
ldfter_python()
