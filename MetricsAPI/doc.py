from fastapi import FastAPI, HTTPException, Request, UploadFile, File, Form, Query
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
import ujson
import aiofiles
#import aioredis
#import asyncpg
import os
import time
from datetime import datetime
import random
from contextlib import asynccontextmanager
from typing import Optional
import logging

logger = logging.getLogger("uvicorn")

async def startup():
    pass

async def shutdown():
    pass

@asynccontextmanager
async def lifespan(app: FastAPI):
    await startup()
    yield
    await shutdown()

app = FastAPI(lifespan = lifespan)

# Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Update with specific origins as needed
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)




@app.post("/account/login")
async def login(request: Request):
    data = await request.json()
    username = data.get("username")
    password = data.get("password")
    
    async with db_pool.acquire() as connection:
        row = await connection.fetchrow("SELECT userId, password FROM userData WHERE userName = $1", username)
        if row and row["password"] == password:
            return {"status": 1, "userId": row["userid"]}
        else:
            return {"status": STAT_AUTH_FAIL}
            # raise HTTPException(status_code=401, detail="Authentication failed")


# Account registration endpoint
@app.post("/account/register")
async def register(request: Request):
    data = await request.json()
    username = data.get("userName")
    password = data.get("password")
    nickname = data.get("nickName")
    if username and password and nickname:
        async with db_pool.acquire() as connection:
            existing_user = await connection.fetchval("SELECT userId FROM userData WHERE userName = $1", username)
            if existing_user:
                #raise HTTPException(status_code=400, detail="User already exists")
                return {"status": STAT_EXISTS}
            user_id = generate_id()
            await connection.execute(
                "INSERT INTO userData (userId, userName, password, nickName, createdAt) VALUES ($1, $2, $3, $4, $5)",
                user_id, username, password, nickname, datetime.now()
            )
            return {"status": 1, "userId": user_id}
    else:
        return {"status": STAT_FMT_ERR}

# File upload endpoint
"""@app.post("/upload/")
async def upload_file(file: UploadFile = File(...)):
    file_location = os.path.join(UPLOAD_FOLDER, file.filename)
    async with aiofiles.open(file_location, 'wb') as out_file:
        content = await file.read()  # async read
        await out_file.write(content)  # async write
    return {"status": 1, "file_name": file.filename}"""

# Example of retrieving post details
@app.get("/post/detail")
async def post_detail(postid: int = Query(..., alias="postId")):
    logger.info("Get post detail %i", postid)
    async with db_pool.acquire() as connection:
        post = await connection.fetchrow("SELECT userId, title, content FROM postData WHERE postId = $1", postid)
        if post:
            images = await connection.fetch("SELECT image FROM imageData WHERE postId = $1", postid)
            image_list = [image["image"] for image in images]
            comment_count = await connection.fetchval("SELECT COUNT(commentId) FROM commentData WHERE postId = $1", postid)
            comment_count = comment_count if comment_count is not None else 0
            return {
                "status": 1,
                "userId": post["userid"],
                "title": post["title"],
                "content": post["content"],
                "images": image_list,
                "count": {
                    "comment": comment_count
                    }
            }
        else:
            logger.warn("Cannot get post detail %i", postid)
            return {"status": STAT_NO_EXISTS}
            #raise HTTPException(status_code=404, detail="Post not found")
@app.get("/account/information")
async def account_information(userid: int = Query(..., alias="userId")):
    logger.info("Get account information %i", userid)
    async with db_pool.acquire() as connection:
        result = await connection.fetchrow("SELECT userName,nickName,bio FROM userData WHERE userId = $1 LIMIT 1", userid)
        if result:
            return {"status": STAT_OK,
                    "userName": result["username"],
                    "nickName": result["nickname"],
                    "bio": result["bio"],
                    "userId": userid
                    }
        else:
            logger.warn("Cannot get account information %i", userid)
            return {"status": STAT_NO_EXISTS}
        

@app.get("/post/get/time/dec")
async def get_posts_by_time_dec(
    count: int = Query(...),
    content_limit: Optional[int] = Query(0, alias="contentLimit"),
    images_limit: Optional[int] = Query(0, alias="imagesLimit"),
    userid: Optional[int] = Query(None),
    last: Optional[float] = Query(None)
):
    if count <= 0:
        raise {"status": STAT_FMT_ERROR}

    # Convert last timestamp if provided
    tsp = datetime.fromtimestamp(last) if last else None

    try:
        # Retrieve posts from the database (async)
        async with db_pool.acquire() as connection:
            if userid:
                if last:
                    result = await connection.fetch("SELECT postId,userId,title,content,createdAt FROM postData WHERE createdAt < $1 AND userId = $2 ORDER BY createdAt DESC LIMIT $3", last, userid, count)
                else:
                    result = await connection.fetch("SELECT postId,userId,title,content,createdAt FROM postData WHERE userId = $1 ORDER BY createdAt DESC LIMIT $2", userid, count)
            else:
                if last:
                    result = await connection.fetch("SELECT postId,userId,title,content,createdAt FROM postData WHERE createdAt < $1 ORDER BY createdAt DESC LIMIT $2", last, count)
                else:
                    result = await connection.fetch("SELECT postId,userId,title,content,createdAt FROM postData ORDER BY createdAt DESC LIMIT $1", count)
            posts = []
            for postid, user_id, title, content, created_at in result:
                if images_limit:
                    images = await connection.fetch("SELECT image FROM imageData WHERE postId = $1 ORDER BY index ASC LIMIT $2", postid, images_limit)
                else:
                    images = await connection.fetch("SELECT image FROM imageData WHERE postId = $1 ORDER BY index ASC ", postid)
                posts.append({
                    "userId": user_id,
                    "postId": postid,
                    "title": title,
                    "images": [image["image"] for image in images],
                    "content": tunc_text(content, content_limit)
                })

        more = len(posts) >= count
        last_timestamp = created_at.timestamp() if posts else 0

        return {
            "status": 1,
            "posts": posts,
            "last": last_timestamp,
            "more": more
        }

    except Exception as e:
        raise #HTTPException(status_code=500, detail=str(e))

@app.get("/comment/get")
async def get_comment(
    postid: int = Query(..., alias="postId"),
    count: int = Query(...),
    last: Optional[float] = Query(None)
):
    logger.info("Get comment data for %i"%postid)
    if count <= 0:
        raise {"status": STAT_FMT_ERROR}

    # Convert last timestamp if provided
    tsp = datetime.fromtimestamp(last) if last else None

    try:
        # Retrieve posts from the database (async)
        async with db_pool.acquire() as connection:
            if last:
                result = await connection.fetch("SELECT commentId,userId,content,createdAt FROM commentData WHERE createdAt < $1 AND postId = $2 ORDER BY createdAt DESC LIMIT $3",
                                                last, postid, count)
            else:
                result = await connection.fetch("SELECT commentId,userId,content,createdAt FROM commentData WHERE postId = $1 ORDER BY createdAt DESC LIMIT $2",
                                                postid, count)
            comments = []
            
            for commentid, user_id, comment, created_at in result:
                comments.append({"commentId":commentid,"userId":user_id,"comment":comment})

        more = len(comments) >= count
        last_timestamp = created_at.timestamp() if comments else 0

        return {
            "status": 1,
            "comments": comments,
            "last": last_timestamp,
            "more": more
        }
    
    except Exception as e:
        logger.error("Comment get failed", e)
        return {
            "status": -1,
        }
# Run the app
if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=33000, log_level="info")
