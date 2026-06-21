from urllib import request as ulib
from urllib import parse as ulibp
import hashlib,os,sys,json,threading as thr,time,pprint,bs4,shutil,copy
import webbrowser
#LDFTER/Python(LDP)
class LDFTER_wxPython:
    CONFIG_PATH="./config.json"
    CONFIG_RAW={
            "config":{
                "chuck_size":1024*1024*2,
                "api_header":{
                    "UA":{
                        'User-Agent': 'LOFTER-Android 7.3.4 (PRA-AL00X; Android 8.0.0; null) WIFI'
                    }
                },
                "log_thread_sleep":0.5,
                "log_level":1,#0:Info -1:Debug 1:Error 2:Deep Error(Trig)
                "log_format":"%d %.4f %s %s(%X)/%s %s",
                "log_levels":{0:"INFO",-1:"DEBUG",1:"ERROR",2:"DEEP ERROR"},
                "log_levels_trig":[2]
                },
            }
    #Class funtions
    def __init__(self):
        #Init submodules
        self.config_init()
        self.log_init()
        self.log("App init","Main")
    def __call__(self):
        self.log_start()
        self.run()
        self.log_flush()
    def run(self):
        self.log("App run","Main")
    #Log
    def log_init(self):
        self.log_level=self.config_get("config/log_level")
        self.log_levels=self.config_get("config/log_levels")
        self.log_levels_trig=self.config_get("config/log_levels_trig")
        self.log_format=self.config_get("config/log_format")
        self.log_timeout=self.config_get("config/log_thread_sleep")
        self.log_run=True
        self.log_lock=thr.RLock()
        self.log_event=thr.Event()
        self.log_time=time.time()
        self.log_count=0
        self.log_buffer=[]
        self.log_buffer_current=[]
        self.log_thread=thr.Thread(name="Log",target=self.log_handle,daemon=True)
    def log_start(self):
        self.log_thread.start()
    def log_flush(self):
        self.log_run=False
        self.log_event.set()
        self.log_thread.join()
    def log_handle(self):
        while self.log_run:
            if self.log_event.wait(timeout=self.log_timeout):
                self.log_event.clear()
            if self.log_buffer:
                self.log_lock.acquire()
                self.log_buffer_current,self.log_buffer=self.log_buffer,[]
                self.log_lock.release()
                for cnt,tim,lev,thn,desc,data in self.log_buffer_current:
                    if lev in self.log_levels:
                        lev=self.log_levels[lev]
                    else:
                        lev="UNKNOWN"
                    print(self.log_format%(cnt,(tim-self.log_time)*1000,lev,thn.name,thn.native_id,desc,data))
    def log(self,data="",desc="",level=0):
        self.log_lock.acquire()
        cnt=self.log_count
        self.log_count+=1
        self.log_lock.release()
        tim=time.time()
        thn=thr.current_thread()
        self.log_buffer.append((cnt,tim,level,thn,desc,data))
        if lev in self.log_levels_trig:
            self.log_event.set()
    #Config
    def config_init(self):
        self.config={}
        self.config_cache={}
        if os.path.isfile(self.CONFIG_PATH):
            self.config_load()
        else:
            self.config_create()
    def config_create(self):
        self.config=self.CONFIG_RAW
        self.config_dump()
    def config_load(self):
        with open(self.CONFIG_PATH) as file:
            self.config=json.load(file)
    def config_dump(self):
        with open(self.CONFIG_PATH,"w") as file:
            json.dump(self.config,file)
    def config_writeback(self):
        pass
    def config_save(self):
        self.config_writeback()
        self.config_dump()
    def config_get(self,key):
        if key in self.config_cache:
            return self.config_cache[key][0]
        else:
            return self.config_hit(key)[0]
    def config_set(self,key,value):
        if key in self.config_cache:
            self.config_cache[key][0]=value
            self.config_cache[key][1][key.split("/")[-1]]=value
        else:
            self.config_hit(key)[1]=value
    def config_hit(self,key):
        layers=key.split("/")
        try:
            current=self.config
            for layer in layers[:-1]:
                current=current[layer]
            self.config_cache[key]=[current[layers[-1]],current]
        except KeyError:
            miss_current=self.config
            current=copy.deepcopy(self.CONFIG_RAW)
            for layer in layers[:-1]:
                if layer in miss_current:
                    current=current[layer]
                    miss_current=miss_current[layer]
                else:
                    miss_current[layer]=current[layer]
                    miss_current=miss_current[layer]
            if layers[-1] not in miss_current:
                miss_current[layers[-1]]=current[layers[-1]]
            self.config_cache[key]=[miss_current[layers[-1]],miss_current]
        return self.config_cache[key]
ldfter_wxpython=LDFTER_wxPython()
ldfter_wxpython()
