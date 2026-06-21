import os,time,random,logging
from datetime import datetime
from urllib.parse import quote
import uuid
from typing import Optional,List
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request, Response, File, Form, Query, UploadFile
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from pydantic import BaseModel
import uvicorn
import ujson
import aiofiles
from aiohttp import ClientSession
import aioredis

TMP_DIR="tmp"
CONFIG_PRD = {
    "name": "墨宇留香后端接口",
    "desc": "",
    "oss": "http://36.50.226.120:10095",
    "cache": 2 * 60 * 60
}
CONFIG_DEV = {
    "name": "墨宇留香后端接口",
    "desc": "",
    "oss": "http://10.0.0.2:32340/",
    "cache": 10
}

if os.path.isfile("debug"):
    CONFIG = CONFIG_DEV
else:
    CONFIG = CONFIG_PRD

DEFAULT_CACHE_TIME = CONFIG["cache"]

STAT_OK = 1
STAT_AUTH_ERR = 2
STAT_NO_ARG = 3
STAT_AUTH_ERR = 4
STAT_TOO_LARGE = 5
STAT_NO_EXISTS = 6

redis = None
session = None

class JsonModel:
    class AccountRegister(BaseModel):
        username: str
        password: str
        nickName: str = None
        bio: str = ""
    class AccountLogin(BaseModel):
        userName: str
        password: str
    class PostNew(BaseModel):
        title: str = ""
        content: str
        collectionId: int = 0
        imageList: List[str] = []
    class CommentNew(BaseModel):
        postId: int = 0
        content: str
    class SetAccountProfile(BaseModel):
        nickName: str
        bio: str

def get_client_ip(request: Request):
    x_forwarded_for = request.headers.get("x-forwarded-for")
    if x_forwarded_for:
        ip = x_forwarded_for.split(",")[0].strip()
    else:
        ip = request.client.host

    return ip

def get_data(request: Request):
    tim = time.time()
    ip = get_client_ip(request)
    token = request.headers.get("token",None)
    return tim, ip, token

async def file_stream(file_path):
    with open(file_path, "rb") as f:
        while chunk := f.read(65536):
            yield chunk

def gen_token(length=48):
    token = ""
    for i in range(length):
        token += random.choice("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ1234567890")
    return token


async def init_redis():
    global redis
    logger.info("Connect to redis.")
    redis = await aioredis.from_url("redis://localhost", encoding="utf-8", decode_responses=True)
    logger.info("Connected to redis.")

async def startup():
    global session
    session = ClientSession()
    logger.info("Wait for connection.")
    await init_redis()
    logger.info("Connections done.")
    
async def shutdown():
    logger.info("Disconnect from database.")
    await redis.close()
    logger.info("Disconnected from database.")
 
@asynccontextmanager
async def lifespan(app: FastAPI):
    await startup()
    yield
    await shutdown()

app = FastAPI(lifespan = lifespan)
logger = logging.getLogger("uvicorn")

class Network:
    def __init__(self,endpoint):
        self.endpoint = endpoint
    def url(self,uri): return os.path.join(self.endpoint,uri)
    async def account_info(self,userid: int):
        async with session.get(self.url(f"account/info?userId={userid}")) as resp:
            if resp.status == 404: return False
            return await resp.json()
    async def account_count(self,userid: int):
        async with session.get(self.url(f"account/count?userId={userid}")) as resp:
            if resp.status == 404: return False
            return await resp.json()
    async def post_detail(self,postid: int):
        async with session.get(self.url(f"post/detail?postId={postid}")) as resp:
            if resp.status == 404: return False
            return await resp.json()
    async def comment_detail(self,commentid: int):
        async with session.get(self.url(f"comment/detail?commentId={commentid}")) as resp:
            if resp.status == 404: return False
            return await resp.json()
    async def comment_fetch_time_desc(self,postid:int,count:int=1,last:float=0,userid:int=0):
        query = [f"postId={postid}",f"count={count}"]
        if last:
            query.append(f"last={last}")
        if userid:
            query.append(f"userId={userid}")
        async with session.get(self.url(f"comment/time/desc?{'&'.join(query)}")) as resp:
            if resp.status == 404: return False
            return await resp.json()
    async def check(self,token:str):
        async with session.get(self.url(f"check?token={quote(token)}")) as resp:
            if resp.status == 404: return False
            return await resp.json()
    async def account_login(self,token:str,username:str,password:str):
        async with session.post(self.url(f"account/login"),json={"token":token,"userName":username,"password":password}) as resp:
            if resp.status in (404,401): return False
            return (await resp.json())["userId"]
    async def account_logout(self,token:str):
        async with session.post(self.url(f"account/logout"),json={"token":token}) as resp:
            if resp.status in (404,401): return False
            return (await resp.json())["userId"]
    async def account_set_profile(self,userid:int,nickname:str,bio:str):
        async with session.post(self.url(f"account/profile"),json={"userId":userid,"nickName":nickname,"bio":bio}) as resp:
            if resp.status in (404,401): return False
            return (await resp.json())
    async def recommend_fetch_time_desc(self,count:int=1,last:float=0):
        query = [f"count={count}"]
        if last:
            query.append(f"last={last}")
        async with session.get(self.url(f"recommend/time/desc?{'&'.join(query)}")) as resp:
            if resp.status == 403: return False
            return await resp.json()
    async def account_post_fetch_time_desc(self,userid:int,count:int=1,last:float=0):
        query = [f"count={count}",f"userId={userid}"]
        if last:
            query.append(f"last={last}")
        async with session.get(self.url(f"post/account/time/desc?{'&'.join(query)}")) as resp:
            if resp.status in (403,404): return False
            return await resp.json()
    async def post_new(self,userid:int,title:str,content:str,images:list=[]):
        async with session.post(self.url(f"post/new"),json={"userId":userid,"title":title,"content":content,"images":images}) as resp:
            if resp.status in (404,401): return False
            return await resp.json()
    async def upload_image(self,file_path: str):
        with open(file_path, "rb") as f:
            async with session.post(self.url(f"upload/image"), data={"file": f}) as response:
                return await response.json()
    async def post_delete(self,postid: int):
        async with session.get(self.url(f"post/delete?postId={postid}")) as resp:
            if resp.status == 404: return False
            return await resp.json()
    async def comment_new(self,userid:int,postid:int,content:str):
        async with session.post(self.url(f"comment/new"),json={"userId":userid,"postId":postid,"content":content}) as resp:
            if resp.status in (404,401): return False
            return await resp.json()
    async def comment_delete(self,commentid: int):
        async with session.get(self.url(f"comment/delete?commentId={commentid}")) as resp:
            if resp.status == 404: return False
            return await resp.json()
network = Network("http://localhost:35005")

class AccountCache:
    CACHE_TIME = DEFAULT_CACHE_TIME
    def __init__(self):
        pass
    async def dict(self,userid,bio=False):
        rkey = f"u{userid}"
        if await redis.exists(rkey):
            async with redis.pipeline() as pipe:
                pipe.hget(rkey,"u")
                pipe.hget(rkey,"n")
                pipe.hget(rkey,"Tc")
                pipe.hget(rkey,"aI")
                if bio:pipe.hget(rkey,"b")
                result = await pipe.execute()
            info = {
                "userId": userid,
                "userName": result[0],
                "nickName": result[1],
                "createdAt": float(result[2]),
                "avatar": result[3]
            }
            if bio:
                info["bio"] = result[4]
            return info
        result = await network.account_info(userid)
        if result:
            async with redis.pipeline() as pipe:
                pipe.hset(rkey,"u",result["userName"])
                pipe.hset(rkey,"n",result["nickName"])
                pipe.hset(rkey,"Tc",result["createdAt"])
                if result["avatar"]: pipe.hset(rkey,"aI",result["avatar"])
                if result["bio"]: pipe.hset(rkey,"b",result["bio"])
                pipe.expire(rkey,self.CACHE_TIME)
                pipe.hset("u-i",result["userName"],userid)
                if not bio: del result["bio"]
                await pipe.execute()
            return result
        else:
            return False
    async def count(self,userid):
        rkey = f"Cu{userid}"
        if await redis.exists(rkey):
            async with redis.pipeline() as pipe:
                pipe.hget(rkey,"p")
                pipe.hget(rkey,"fi")
                pipe.hget(rkey,"fr")
                result = await pipe.execute()
            return {
                "userId": userid,
                "postCount": result[0],
                "followCount": result[1],
                "followerCount": result[2]
            }        
        result = await network.account_count(userid)
        if result:
            async with redis.pipeline() as pipe:
                pipe.hset(rkey,"p",result["postCount"])
                pipe.hset(rkey,"fi",result["followCount"])
                pipe.hset(rkey,"fr",result["followerCount"])
                pipe.expire(rkey,self.CACHE_TIME)
                await pipe.execute()
            return result
        else:
            return False
    async def token(self,token):
        if not token:
            return
        if await redis.hexists('t-u',token):
            return int(await redis.hget('t-u',token))
        else:
            result = await network.check(token)
            if result:
                await redis.hset('t-u',token,result["userId"])
                return result["userId"]
            else:
                return
    async def login(self,token,username,password):
        result = await network.account_login(token,username,password)
        if result:
            await redis.hset('t-u',token,result)
            return result
        else:
            return False
    async def logout(self,token):
        result = await network.account_logout(token)
        if result:
            try:
                await redis.hdel('t-u',token)
            except:
                pass
            return result
        else:
            return False
    async def set_profile(self,userid,nickname,bio):
        result = await network.account_set_profile(userid,nickname,bio)
        if result:
            rkey = f"u{userid}"
            async with redis.pipeline() as pipe:
                pipe.hset(rkey,"n",result["nickName"])
                pipe.hset(rkey,"b",result["bio"]) if result["bio"] else pipe.hset(rkey,"b","")
                pipe.expire(rkey,self.CACHE_TIME)
                await pipe.execute()
            return result
        else:
            return False
class PostCache:
    CACHE_TIME = DEFAULT_CACHE_TIME
    def __init__(self):
        pass
    async def dict(self,postid: int,content_limit: int = 0):
        rkey = f"p{postid}"
        if await redis.exists(rkey):
            async with redis.pipeline() as pipe:
                pipe.hget(rkey,"u")
                pipe.hget(rkey,"t")
                pipe.hget(rkey,"c")
                pipe.hget(rkey,"Tc")
                pipe.hget(rkey,"Ci")
                result = await pipe.execute()
            image_count = int(result[4])
            images=[]
            if image_count:
                ikey = f"pi{postid}"
                if await redis.exists(ikey):
                    for i in await redis.lrange(ikey, 0, -1):
                        images.append(i)
            result = {
                "postId": postid,
                "authorInfo": await accountc.dict(result[0]),
                "title": result[1],
                "content": result[2][:min(content_limit,len(result[2]))] if content_limit else result[2],
                "createdAt": float(result[3]),
                "imageCount": image_count,
                "images":images
            }
            if image_count:
                result["images"] = images
            return result
        result = await network.post_detail(postid)
        if result:
            async with redis.pipeline() as pipe:
                pipe.hset(rkey,"u",result["userId"])
                pipe.hset(rkey,"t",result["title"])
                pipe.hset(rkey,"c",result["content"])
                pipe.hset(rkey,"Tc",result["createdAt"])
                pipe.hset(rkey,"Ci",result["imageCount"])
                if result["images"]:
                    ikey=f"pi{postid}"
                    for i in result["images"]:
                        pipe.rpush(ikey,i)
                    pipe.expire(ikey,self.CACHE_TIME)
                pipe.expire(rkey,self.CACHE_TIME)
                await pipe.execute()
            result["authorInfo"] = await accountc.dict(result["userId"])
            result["postId"] = postid
            if content_limit:
                result["content"] = result["content"][:min(content_limit,len(result["content"]))]
            del result["userId"]
            return result
        else:
            return False
    async def recommend_time_desc_fetch(self,count=1,last:float=0,content_limit:int=0):
        result = await network.recommend_fetch_time_desc(count,last)
        if not result:
            return
        data = []
        for c in result["recommendsId"]:
            data.append(await self.dict(c,content_limit))
        return data,result["last"],result["more"]
    async def account_post_time_desc_fetch(self,userid:int,count:int=1,last:float=0,content_limit:int=0):
        result = await network.account_post_fetch_time_desc(userid,count,last)
        if not result:
            return
        data = []
        for c in result["postsId"]:
            data.append(await self.dict(c,content_limit))
        return data,result["last"],result["more"]
    async def new(self,userid:int,title:str,content:str,image:list = []):
        if image:
            for i in image:
                pth = os.path.join(TMP_DIR,i)
                if os.path.isfile(pth):
                    result = await network.upload_image(pth)
                    if result:
                        if result["fileName"] != quote(i): return False
                    else:
                        return False
                else:
                    return False
        result = await network.post_new(userid,title,content,image)
        if result:
            post = {
                "postId": result["post"]["postId"],
                "title": title,
                "content": content,
                "createdAt": result["post"]["createdAt"],
                "images":image
            }
            rkey=f"p{post['postId']}"
            async with redis.pipeline() as pipe:
                pipe.hset(rkey,"u",userid)
                pipe.hset(rkey,"t",title)
                pipe.hset(rkey,"c",content)
                pipe.hset(rkey,"Tc",post["createdAt"])
                pipe.hset(rkey,"Ci",len(image))
                if image:
                    ikey=f"pi{post['postId']}"
                    for i in image:
                        pipe.rpush(ikey,i)
                    pipe.expire(ikey,self.CACHE_TIME)
                pipe.expire(rkey,self.CACHE_TIME)
                await pipe.execute()
            return post
        return False
    async def delete(self,postid:int):
        result = await network.post_delete(postid)
        if result:
            try:
                await redis.delete(f"p{result['postId']}")
                await redis.delete(f"pi{result['postId']}")
            except:
                pass
            return result
        else:
            return False
    async def get_userid(self,postid:int):
        rkey = f"p{postid}"
        if await redis.exists(rkey):
            return int(await redis.hget(rkey,'u'))
        else:
            return int((await self.dict(postid))["authorInfo"]["userId"])
class CommentCache:
    CACHE_TIME = DEFAULT_CACHE_TIME
    def __init__(self):
        pass
    async def dict(self,commentid: int,content_limit: int = 0):
        rkey = f"c{commentid}"
        if await redis.exists(rkey):
            async with redis.pipeline() as pipe:
                pipe.hget(rkey,"u")
                pipe.hget(rkey,"p")
                pipe.hget(rkey,"c")
                pipe.hget(rkey,"Tc")
                result = await pipe.execute()
            return {
                "userInfo": await accountc.dict(result[0]),
                "postId": result[1],
                "content": result[2][:min(content_limit,len(result[2]))] if content_limit else result[2],
                "createdAt": float(result[3]),
                "commentId": commentid
            }
        result = await network.comment_detail(commentid)
        if result:
            async with redis.pipeline() as pipe:
                pipe.hset(rkey,"u",result["userId"])
                pipe.hset(rkey,"p",result["postId"])
                pipe.hset(rkey,"c",result["content"])
                pipe.hset(rkey,"Tc",result["createdAt"])
                pipe.expire(rkey,self.CACHE_TIME)
                await pipe.execute()
            result["userInfo"] = await accountc.dict(result["userId"])
            del result["userId"]
            return result
        else:
            return False
    async def time_desc_fetch(self,postid:int,count=1,last:float=0,userid:int=0):
        result = await network.comment_fetch_time_desc(postid,count,last,userid)
        data = []
        for c in result["commentsId"]:
            data.append(await self.dict(c))
        return data,result["last"],result["more"]
    async def new(self,userid:int,postid:int,content:str):
        result = await network.comment_new(userid,postid,content)
        if result:
            comment = result["comment"]
            rkey=f"c{comment['commentId']}"
            async with redis.pipeline() as pipe:
                pipe.hset(rkey,"u",comment["userId"])
                pipe.hset(rkey,"p",comment["postId"])
                pipe.hset(rkey,"c",comment["content"])
                pipe.hset(rkey,"Tc",comment["createdAt"])
                pipe.expire(rkey,self.CACHE_TIME)
                await pipe.execute()
            return comment
        return False
    async def delete(self,commentid:int):
        result = await network.comment_delete(commentid)
        if result:
            try:
                await redis.delete(f"c{result['commentId']}")
            except:
                pass
            return result
        else:
            return False
    async def get_userid(self,commentid:int):
        rkey = f"c{commentid}"
        if await redis.exists(rkey):
            return int(await redis.hget(rkey,'u'))
        else:
            return int((await self.dict(commentid))["userInfo"]["userId"])
    async def get_postid(self,commentid:int):
        rkey = f"c{commentid}"
        if await redis.exists(rkey):
            return int(await redis.hget(rkey,'p'))
        else:
            return int((await self.dict(commentid))["postId"])

        
accountc = AccountCache()
postc = PostCache()
commentc = CommentCache()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_middleware(GZipMiddleware,
    minimum_size=1024,
    compresslevel=6
)

@app.get("/user/info")
async def account_info(
    request: Request,
    response: Response,
    userId: int = Query()
):
    info = await accountc.dict(userId,True)
    if info == False:
        response.status_code = 404

    return {
        "status": STAT_OK,
        "userInfo": info,
        "userCount": await accountc.count(userId)
    }

@app.post("/account/login")
async def account_login(
    request: Request,
    response: Response,
    data: JsonModel.AccountLogin
):
    tim, ip, token = get_data(request)
    if token:
        result = await accountc.login(token, data.userName, data.password)
        if result:
            return {
                "status": STAT_OK,
                "userInfo": await accountc.dict(result)
            }
        else:
            response.status_code = 401
            
    else:
        response.status_code = 412
        

@app.post("/account/logout")
async def account_logout(
    request: Request,
    response: Response,
):
    tim, ip, token = get_data(request)
    if token:
        result = await accountc.logout(token)
        if result:
            return {
                "status": STAT_OK,
                "userId": result
            }
        else:
            response.status_code = 401
            
    else:
        response.status_code = 412
        

@app.get("/post/detail")
async def post_detail(
    request: Request,
    response: Response,
    postId: int = Query()
):
    result = await postc.dict(postId)
    if result == False:
        response.status_code = 404
        return {
            "status": STAT_NO_EXISTS
        }
    result["status"] = STAT_OK
    return result

@app.get("/post/user")
async def post_user(
    request: Request,
    response: Response,
    userId: int = Query(),
    count: Optional[int] = Query(1),
    last: Optional[float] = Query(None),
    contentLimit: Optional[int] = Query(0)
):
    result = await postc.account_post_time_desc_fetch(userId, count, last, contentLimit)
    if result == False:
        response.status_code = 404
        
    posts, last, more = result
    return {
        "status": STAT_OK,
        "posts": posts,
        "last": last,
        "more": more
    }

@app.get("/comment/1")
async def comment_1(
    request: Request,
    response: Response,
    postId: int = Query(),
    count: Optional[int] = Query(1),
    userId: Optional[int] = Query(None),
    last: Optional[float] = Query(None)
):
    result = await commentc.time_desc_fetch(postId, count, last, userId)
    if result == False:
        response.status_code = 404
        
    comments, last, more = result
    return {
        "status": STAT_OK,
        "comments": comments,
        "last": last,
        "more": more
    }

@app.get("/post/account")
async def post_account(
    request: Request,
    response: Response,
    count: Optional[int] = Query(1),
    last: Optional[float] = Query(None),
    contentLimit: Optional[int] = Query(0)
):
    tim, ip, token = get_data(request)
    if token:
        userid = await accountc.token(token)
        if userid:
            result = await postc.account_post_time_desc_fetch(userid, count, last, contentLimit)
            if result == False:
                response.status_code = 404
                
            posts, last, more = result
            return {
                "status": STAT_OK,
                "posts": posts,
                "last": last,
                "more": more
            }
        else:
            response.status_code = 401
            
    else:
        response.status_code = 412
        



@app.post("/post/new")
async def post_new(
    request: Request,
    response: Response,
    data: JsonModel.PostNew
):
    tim, ip, token = get_data(request)
    if token:
        userid = await accountc.token(token)
        if userid:
            result = await postc.new(userid,data.title,data.content,data.imageList)
            if result:
                result["status"] = STAT_OK
                return result
            else:
                response.status_code = 500
                
        else:
            response.status_code = 401
            
    else:
        response.status_code = 412
        

@app.post("/comment/new")
async def comment_new(
    request: Request,
    response: Response,
    data: JsonModel.CommentNew
):
    tim, ip, token = get_data(request)
    if token:
        userid = await accountc.token(token)
        if userid:
            result = await commentc.new(userid,data.postId,data.content)
            if result:
                return {
                    "status": STAT_OK,
                    "comment": result
                }
            else:
                response.status_code = 500
                
        else:
            response.status_code = 401
            
    else:
        response.status_code = 412
        

@app.get("/comment/delete")
async def comment_delete(
    request: Request,
    response: Response,
    commentId: int = Query(0),
):
    tim, ip, token = get_data(request)
    if token:
        userid = await accountc.token(token)
        if userid:
            suser = await commentc.get_userid(commentId)
            if userid == suser:
                result = await commentc.delete(commentId)
                return {
                    "status": STAT_OK,
                    "commentId": result["commentId"]
                }
            else:
                auser = await postc.get_userid(await commentc.get_postid(commentId))
                if userid == auser:
                    result = await commentc.delete(commentId)
                    return {
                        "status": STAT_OK,
                        "commentId": result["commentId"]
                    }
                else:
                    response.status_code = 403
                    
        else:
            response.status_code = 401
            
    else:
        response.status_code = 412
        

@app.get("/post/delete")
async def post_delete(
    request: Request,
    response: Response,
    postId: int = Query(0),
):
    tim, ip, token = get_data(request)
    if token:
        userid = await accountc.token(token)
        if userid:
            suser = await postc.get_userid(postId)
            if userid == suser:
                result = await postc.delete(postId)
                return {
                    "status": STAT_OK,
                    "postId": result["postId"]
                }
        else:
            response.status_code = 401
            
    else:
        response.status_code = 412
        
    
@app.post("/account/login")
async def account_login(
    request: Request,
    response: Response,
    data: JsonModel.CommentNew
):
    tim, ip, token = get_data(request)
    if token:
        result = await accountc.login(token, data.userName, data.password)
        if result:
            return {
                "status": STAT_OK,
                "userInfo": await accountc.dict(result)
            }
        else:
            response.status_code = 401
            
    else:
        response.status_code = 412
        

@app.get("/recommend/1")
async def recommend_1(
    request: Request,
    response: Response,
    count: Optional[int] = Query(1),
    last: Optional[float] = Query(None),
    contentLimit: Optional[int] = Query(None),
):
    result = await postc.recommend_time_desc_fetch(count, last, contentLimit)
    if result == False:
        response.status_code = 404
    
    recommends, last, more = result
    return {
        "status": STAT_OK,
        "recommends": recommends,
        "last": last,
        "more": more
    }

@app.post("/account/profile")
async def profile(
    request: Request,
    response: Response,
    data: JsonModel.SetAccountProfile
):
    tim, ip, token = get_data(request)
    if token:
        userid = await accountc.token(token)
        if userid:
            result = await accountc.set_profile(userid, data.nickName, data.bio)
            if result:
                return {
                    "status": STAT_OK,
                    "nickName": result["nickName"],
                    "bio": result["bio"]
                }
            else:
                response.status_code = 401
        else:
            response.status_code = 401
    else:
        response.status_code = 412

CHUCK = 512 * 1024
@app.post("/upload/image")
async def upload_image(
    request: Request,
    response: Response,
    file: UploadFile = File(...)
):
    tim, ip, token = get_data(request)
    if token:
        userid = await accountc.token(token)
        if userid:
            try:
                uid = str(uuid.uuid4())
                fn = f"{userid}_{uid}_{file.filename}"
                file_path = f"./{TMP_DIR}/{fn}"
                buf = True
                with open(file_path, "wb") as f:
                    while buf:
                        buf = await file.read(CHUCK)
                        f.write(buf)
                return {
                    "status": STAT_OK,
                    "id": fn
                }
            except Exception as e:
                response.status_code = 500
                raise
        else:
            response.status_code = 401
    else:
        response.status_code = 412


@app.get("/token")
async def token(
    request: Request,
    response: Response,
    ):
    tim, ip, token = get_data(request)
    return {"status": STAT_OK, "token": gen_token()}
@app.get("/config")
async def get_config(
    request: Request,
    response: Response,
):
    tim, ip, token = get_data(request)
    userid = 0
    if token:
        userid = await accountc.token(token)
    config = {
        "ossEndpoint": CONFIG["oss"],
        "defaultAvatarID": "avatar.svg",
        "recommendContentLimit": 300,
        "recommendPostPerLoad": 10,
        "postCommentPerLoad": 10,
        "myPostPerLoad": 10,
        "myPostContentLimit": 100
    }
    if userid:
        config["accountInfo"] = await accountc.dict(userid, bio = True)
    else:
        config["accountInfo"] = dict()
    config["isLogin"] = bool(userid)

    return config 
# Run the app
if __name__ == "__main__":
    uvicorn.run("frontend:app", host="0.0.0.0", port=35501, log_level="info", reload=True)
