import json
from fs import fs

class API:
        def __init__(self,env,fileapi):
                self.env=env
                self.file=fileapi
        def _getnewenv(self,env={},pwd="/"):
                fapi=FileAPI(fs,pwd)
                renv={}
                for k,v in self.env.items():
                        renv[k]=v
                for k,v in env.items():
                        renv[k]=v
                sapi=API(renv,fapi)
                fapi._=sapi
                btln={
                        "print":print,
                        "input":input,
                        "len":len,
                        "int":str,
                        "float":float,
                        "bool":bool,
                        "list":list,
                        "dict":dict,
                        "set":set,
                        "range":range,
                        "KeyboardInterrupt":KeyboardInterrupt,
                        "EOFError":EOFError
                        }
                env={"__builtins__":btln,"api":sapi}
                return env
        def run(self,path,argv='',pwd=None,env={}):
                if pwd==None:
                        pwd=self.file.pwd
                ret=self.file.getstat(path)
                if ret[0]:
                        perm=self.file._checkperm(self.env["user"],self.env["group"],ret[1][1:])
                        if perm[0]:
                                ret=self.file.readall(path)
                                if ret[0]:
                                        api=self._getnewenv(env,pwd)
                                        lenv={}
                                        api["api"].argv=argv
                                        try:
                                                rett=exec(ret[1],api,lenv)
                                        except EOFError:
                                                rett=-2
                                        except KeyboardInterrupt:
                                                rett=-1
                                        return (True,rett)
                                else:
                                        return ret
                        else:
                                return (False,2)
                else:
                        return ret
        def getenv(self,name):
                try:
                        return self.env[name]
                except:
                        return ""
class FileAPI:
        def __init__(self,fs,pwd="/"):
                self._fs=fs
                self._=None
                self.pwd=pwd
        def _checkperm(self,user,group,mod):
                if user=="root":
                        prt=mod[4] or mod[7] or mod[10]
                        return (True,True,prt)
                else:
                        out=(False,False,False)
                        if mod[0]==user:
                                return mod[2:5]
                        elif mod[1]==group:
                                return mod[5:8]
                        else:
                                return mod[8:11]
                        return out
        def _gettarget(self,path):
                fl=path.split("/")
                if fl[0]=="":
                        del fl[0]
                        i=0
                        stack=[self._fs]
                        while i<len(fl):
                                if fl[i]=='':
                                        pass
                                elif fl[i]=='.':
                                        pass
                                elif fl[i]=='..':
                                        if len(stack)>1:
                                                del stack[-1]
                                else:
                                        cf=stack[-1][0]
                                        sf=stack[-1][1:]
                                        if fl[i] in cf:
                                                if i!=len(fl)-1:
                                                        if sf[0]==0:
                                                                return (False,1)
                                                stack.append(cf[fl[i]])
                                        else:
                                                return (False,0)
                                i+=1
                        return (True,stack[-1])
                else:
                        return self._gettarget(self.pwd+"/"+path)
        def listdir(self,path):
                ret=self._gettarget(path)
                if ret[0]:
                        if ret[1][1]==1:
                                perm=self._checkperm(self._.env["user"],self._.env["group"],ret[1][2:])
                                if perm[1]:
                                        return (True,list(ret[1][0].keys()))
                                else:
                                        return (False,1)
                        else:
                                return (False,2)
                else:
                        return ret
        def getstat(self,path):
                ret=self._gettarget(path)
                if ret[0]:
                        return (True,ret[1][1:])
                else:
                        return ret
        def getmod(self,path,stat):
                ret=self._gettarget(path)
                if ret[0]:
                        return (True,ret[1][4:14])
                else:
                        return ret
        def setmod(self,path,stat):
                ret=self._gettarget(path)
                if ret[0]:
                        if ret[1][2]==self._.env["user"] or self._.env["user"]=="root":
                                ret[1][4:13]=stat
                                return (True)
                        return (False,2)
                else:
                        return ret
        def readall(self,path):
                ret=self._gettarget(path)
                if ret[0]:
                        if ret[1][1]==0:
                                perm=self._checkperm(self._.env["user"],self._.env["group"],ret[1][2:])
                                if perm[0]:
                                        return (True,ret[1][0])
                                else:
                                        return (False,2)
                        else:
                                return (False,1)
                else:
                        return ret
fapi=FileAPI(fs)
#sapi=API({"user":"boot","group":"boot"},fapi)
sapi=API({"user":"root","group":"root","path":"/boot"},fapi)
fapi._=sapi
sapi.run("/boot/init")
