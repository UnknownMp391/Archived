import os,time,random,logging
from datetime import datetime
from typing import Optional
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request, Response, File, Form, Query
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from pydantic import BaseModel
import uvicorn
import ujson
import aiofiles
##from aiohttp import ClientSession
##import aioredis
import asyncpg

DEFAULT_CACHE_TIME = 100

db_pool = None
session = None

def get_id():
    tim = time.time()
    tim1 = int(tim)
    tim2 = int((tim - tim1) * 10 ** 7)
    return tim1 + tim2 + random.randint(min(tim1,tim2),max(tim1,tim2))

class JsonModel:
    class AccountLogin(BaseModel):
        token: str
        userName: str
        password: str
    class AccountLogout(BaseModel):
        token: str
    class CommentNew(BaseModel):
        userId: int
        postId: int
        content: str
    class PostNew(BaseModel):
        userId: int
        title: str
        content: str
        images: list = []
    class SetAccountProfile(BaseModel):
        userId: int
        nickName: str
        bio: str

async def init_db():
    global db_pool
    logger.info("Connect to database.")
    db_pool = await asyncpg.create_pool(
        host="default-ms7817.lan",
        user="mylx",
        password="Default",
        database="mylx2"
    )
    logger.info("Connected to database.")

async def startup():
    logger.info("Wait for connection.")
    await init_db()
    logger.info("Connections done.")
    
async def shutdown():
    logger.info("Disconnect from database.")
    await db_pool.close()
    logger.info("Disconnected from database.")
 
@asynccontextmanager
async def lifespan(app: FastAPI):
    await startup()
    yield
    await shutdown()

app = FastAPI(lifespan = lifespan)
logger = logging.getLogger("uvicorn")


# Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Update with specific origins as needed
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.add_middleware(GZipMiddleware,
    minimum_size=1024,
    compresslevel=9
)

@app.get('/check')
async def check_token(
    request: Request,
    response: Response,
    token: str = Query(None),
):
    if token:
        async with db_pool.acquire() as conn:
            result = await conn.fetchval("SELECT userid FROM session WHERE token = $1 LIMIT 1",token)
            if result:
                return {
                    "userId": result
                }
        response.status_code = 404
         
    else:
        response.status_code = 412
        

@app.get("/account/info")
async def get_account_info(
    request: Request,
    response: Response,
    userId: int = Query(0),
):
    async with db_pool.acquire() as conn:
        result = await conn.fetchrow("SELECT username,nickname,avatar,bio,createdat FROM public.user WHERE userid = $1 LIMIT 1",userId)
    if result:
        logger.info(f"[DB] UserID {userId} {result['username']} {result['nickname']}")
        return {
            "userId": userId,
            "nickName": result["nickname"],
            "userName": result["username"],
            "avatar": result["avatar"],
            "createdAt": result["createdat"].timestamp(),
            "bio": result["bio"],
        }
    else:
        response.status_code = 404
        

@app.get("/account/count")
async def get_account_count(
    request: Request,
    response: Response,
    userId: int = Query(0),
):
    post_count = follow_count = follower_count = 0
    async with db_pool.acquire() as conn:
        if await conn.fetchval("SELECT username FROM public.user WHERE userid = $1 LIMIT 1",userId):
            post_count = await conn.fetchval("SELECT COUNT(postid) FROM post WHERE userid = $1 LIMIT 1",userId)
            return {
                "userId": userId,
                "postCount": post_count,
                "followCount": follow_count,
                "followerCount": follower_count
            }
        else:
            return

@app.get("/post/account/time/desc")
async def post_1(
    request: Request,
    response: Response,
    userId: int = Query(),
    count: Optional[int] = Query(1),
    last: Optional[float] = Query(None)
):
    async with db_pool.acquire() as connection:
        query_conditions = [f"userId = {userId}"]
        query_params = []
        if last:
            query_conditions.append("createdat < $1")
            query_params.append(datetime.fromtimestamp(last))
        query_condition_str = " AND ".join(query_conditions)
        query_condition_str = f"WHERE {query_condition_str}" if query_condition_str else ""
        post_query = f"""
            SELECT postid,createdat
            FROM post
            {query_condition_str}
            ORDER BY createdAt DESC
            LIMIT ${len(query_params) + 1}
        """
        query_params.append(count)
        result = await connection.fetch(post_query, *query_params)
        posts = []
        for row in result:
            posts.append(row["postid"])
        more = len(posts) >= count
        last_timestamp = result[-1]["createdat"].timestamp() if posts else last if last else None
        return {
            "postsId": posts,
            "more": more,
            "last": last_timestamp
        }

@app.post("/account/login")
async def account_login(
    request: Request,
    response: Response,
    data: JsonModel.AccountLogin
):
    now = datetime.now()
    token = data.token
    async with db_pool.acquire() as conn:
        result = await conn.fetchval("SELECT userid FROM public.user WHERE username = $1 AND password = $2 LIMIT 1",data.userName,data.password)
        if result:
            logger.info(f"[DB] User {result} login success")
            if await conn.fetchval("SELECT userid FROM public.session WHERE token = $1 LIMIT 1",token):
                await conn.execute("UPDATE public.session SET userid = $2 WHERE token = $1",token,result)
            else:
                await conn.execute("INSERT INTO public.session (token, userid, loginat) VALUES($1, $2, $3)",token,result,now)
            return {
                "userId":result
            }
        else:
            response.status_code = 401
            

@app.post("/account/logout")
async def account_logout(
    request: Request,
    response: Response,
    data: JsonModel.AccountLogout
):
    now = datetime.now()
    token = data.token
    async with db_pool.acquire() as conn:
        result = await conn.fetchval("SELECT userid FROM public.session WHERE token = $1",token)
        if result:
            await conn.execute("DELETE FROM session WHERE token = $1 AND userid = $2",token,result)
            return {
                "userId": result
            }
        else:
            response.status_code = 404
            
    
@app.get("/post/detail")
async def get_post_detail(
    request: Request,
    response: Response,
    postId: int = Query(0),
):
    async with db_pool.acquire() as conn:
        result = await conn.fetchrow("SELECT userid,title,content,createdat FROM public.post WHERE postid = $1 LIMIT 1",postId)
        if result:
            logger.info(f"[DB] PostID {postId} {result['userid']} {result['title']} ")
            image_count = await conn.fetchval("SELECT COUNT(index) FROM postimage WHERE postid = $1",postId)
            images = []
            if image_count:
                for rec in await conn.fetch("SELECT id FROM postimage WHERE postid = $1 ORDER BY index ASC",postId):
                    iid = rec["id"]
                    images.append(iid)
            return {
                "postId": postId,
                "userId": result['userid'],
                "title": result["title"],
                "content": result["content"],
                "createdAt": result["createdat"].timestamp(),
                "imageCount": image_count,
                "images": images
            }
        else:
            response.status_code = 404
        

@app.get("/comment/detail")
async def get_comment_detail(
    request: Request,
    response: Response,
    commentId: int = Query(0),
):
    async with db_pool.acquire() as conn:
        result = await conn.fetchrow("SELECT userid,postid,content,createdat FROM public.comment WHERE commentid = $1 LIMIT 1",commentId)
    if result:
        logger.info(f"[DB] commentID {commentId} {result['postid']} {result['userid']} ")
        return {
            "commentId": commentId,
            "userId": result['userid'],
            "postId": result["postid"],
            "content": result["content"],
            "createdAt": result["createdat"].timestamp(),
        }
    else:
        response.status_code = 404
        

@app.get("/comment/time/desc")
async def comment_1(
    request: Request,
    response: Response,
    postId: int = Query(),
    count: Optional[int] = Query(1),
    userId: Optional[int] = Query(None),
    last: Optional[float] = Query(None)
):
    async with db_pool.acquire() as connection:
        exists = bool(await connection.fetchval("SELECT userid FROM post WHERE postid = $1",postId))
        if not exists:
            response.status_code = 404
            
        query_conditions = []
        query_params = []
        if userId:
            query_conditions.append("userid = $1")
            query_params.append(userId)
        if last:
            query_conditions.append("createdat < $2" if userId else "createdat < $1")
            query_params.append(datetime.fromtimestamp(last))
        query_conditions.append(f"postId = {postId}")
        query_condition_str = " AND ".join(query_conditions)
        query_condition_str = f"WHERE {query_condition_str}" if query_condition_str else ""
        comment_query = f"""
            SELECT commentid,createdat
            FROM comment
            {query_condition_str}
            ORDER BY createdAt DESC
            LIMIT ${len(query_params) + 1}
        """
        query_params.append(count)
        result = await connection.fetch(comment_query, *query_params)
        comments = []
        for row in result:
            comments.append(row["commentid"])
        more = len(comments) >= count
        last_timestamp = result[-1]["createdat"].timestamp() if comments else last if last else None
        return {
            "commentsId": comments,
            "more": more,
            "last": last_timestamp
        }

@app.post("/post/new")
async def post_new(
    request: Request,
    response: Response,
    data: JsonModel.PostNew
):
    now = datetime.now()
    async with db_pool.acquire() as conn:
        if bool(await conn.fetchval("SELECT userid FROM public.user WHERE userid = $1",data.userId)):
            run = True
            while run:
                postid = get_id()
                run = bool(await conn.fetchval("SELECT postid FROM public.post WHERE postid = $1 LIMIT 1",postid))
            await conn.execute("INSERT INTO public.post (postid, userid, title, content, createdat) VALUES ($1, $2, $3, $4, $5)",postid,data.userId,data.title,data.content,now)
            if data.images:
                dat = []
                index = 1
                for i in data.images:
                    dat.append((postid, index, i))
                    index += 1
                await conn.executemany("INSERT INTO postimage (postid, index, id) VALUES ($1,$2,$3)",dat)
        else:
            response.status_code = 404
            
    return {
        "post" :{
            "postId": postid,
            "createdAt": now.timestamp()
        }
    }

@app.post("/comment/new")
async def comment_new(
    request: Request,
    response: Response,
    data: JsonModel.CommentNew
):
    now = datetime.now()
    async with db_pool.acquire() as conn:
        if bool(await conn.fetchval("SELECT userid FROM public.user WHERE userid = $1",data.userId)) and \
           bool(await conn.fetchval("SELECT postid FROM public.post WHERE postid = $1",data.postId)):
            run = True
            while run:
                commentid = get_id()
                run = bool(await conn.fetchval("SELECT postid FROM public.comment WHERE commentid = $1 LIMIT 1",commentid))
            await conn.execute("INSERT INTO public.comment (commentid, postid, userid, content, createdat) VALUES ($1, $2, $3, $4, $5)",commentid,data.postId,data.userId,data.content,now)
        else:
            response.status_code = 404
            

    return {
        "comment" :{
            "commentId": commentid,
            "postId": data.postId,
            "userId": data.userId,
            "content": data.content,
            "createdAt": now.timestamp()
        }
    }

@app.get("/comment/delete")
async def comment_delete(
    request: Request,
    response: Response,
    commentId: int = Query(0),
):
    async with db_pool.acquire() as conn:
        result = await conn.fetchval('SELECT postid FROM comment WHERE commentid = $1 LIMIT 1',commentId)
        if result:
            await conn.execute('DELETE FROM comment WHERE commentid = $1 AND userid = $2', commentId, result)
            return {"commentId":commentId}
        else:
            response.status_code = 404
            

@app.get("/post/delete")
async def post_delete(
    request: Request,
    response: Response,
    postId: int = Query(0),
):
    async with db_pool.acquire() as conn:
        result = await conn.fetchval('SELECT userid FROM post WHERE postid = $1 LIMIT 1',postId)
        if result:
            await conn.execute('DELETE FROM post WHERE postid = $1 AND userid = $2', postId, result)
            return {"postId":postId}
        else:
            response.status_code = 404
            

@app.get("/recommend/time/desc")
async def recommend_1(
    request: Request,
    response: Response,
    count: Optional[int] = Query(1),
    last: Optional[float] = Query(None)
):
    async with db_pool.acquire() as connection:
        query_conditions = []
        query_params = []
        if last:
            query_conditions.append("createdat < $1")
            query_params.append(datetime.fromtimestamp(last))
        query_condition_str = " AND ".join(query_conditions)
        query_condition_str = f"WHERE {query_condition_str}" if query_condition_str else ""
        recommend_query = f"""
            SELECT postid,createdat
            FROM post
            {query_condition_str}
            ORDER BY createdAt DESC
            LIMIT ${len(query_params) + 1}
        """
        query_params.append(count)
        result = await connection.fetch(recommend_query, *query_params)
        recommends = []
        for row in result:
            recommends.append(row["postid"])
        more = len(recommends) >= count
        last_timestamp = result[-1]["createdat"].timestamp() if recommends else last if last else None
        return {
            "recommendsId": recommends,
            "more": more,
            "last": last_timestamp
        }

@app.post("/account/profile")
async def account_profile(
    request: Request,
    response: Response,
    data: JsonModel.SetAccountProfile
):
    #now = datetime.now()
    async with db_pool.acquire() as conn:
        result = await conn.fetchval("SELECT userid FROM public.user WHERE userid = $1 LIMIT 1",data.userId)
        if result:
            await conn.execute("UPDATE public.user SET nickname = $2, bio = $3 WHERE userid = $1",data.userId,data.nickName,data.bio)
            return {
                "userId": data.userId,
                "nickName": data.nickName,
                "bio": data.bio
            }
        else:
            response.status_code = 404
from fastapi import FastAPI, UploadFile
import shutil
from pathlib import Path

UPLOAD_DIR = Path("images")
UPLOAD_DIR.mkdir(exist_ok=True)

@app.post("/upload/image")
async def upload_file(file: UploadFile):
    # 确保保存路径存在
    file_path = UPLOAD_DIR / file.filename
    with file_path.open("wb") as f:
        # 按块写入文件，模拟流式写入
        while chunk := await file.read(65536):
            f.write(chunk)
    return {"size": file.size,"fileName": file.filename}

# Run the app
if __name__ == "__main__":
    uvicorn.run("backend:app", host="0.0.0.0", port=35005, log_level="info", reload=True)
