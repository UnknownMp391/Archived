import sys,os
sys.path.append(os.path.join(os.path.dirname(__file__),"venv/lib/python3.13/site-packages"))

from fastapi import FastAPI, HTTPException, Request, Response, File, Form, Query
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
import uvicorn
import ujson
import aiofiles
#import aioredis
import asyncpg
import os
import time
from datetime import datetime
import random
from contextlib import asynccontextmanager
from typing import Optional
import logging

SERVICE_NAME = "UnknownMp's Metrics Service"

STAT_OK = 1

def get_time_str(tim):
    return time.asctime(time.localtime(tim))

def get_client_ip(request: Request):
    x_forwarded_for = request.headers.get("x-forwarded-for")
    if x_forwarded_for:
        ip = x_forwarded_for.split(",")[0].strip()
    else:
        ip = request.client.host

    return ip

async def gen_token(length=48):
    token = ""
    for i in range(48):
        token += random.choice("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ1234567890")
    return token

async def get_data(request: Request):
    tim = time.time()
    ip = get_client_ip(request)
    token = request.headers.get("token",None)
    return tim, ip, token

logger = logging.getLogger("uvicorn")

db_pool = None

async def init_db():
    return await asyncpg.create_pool(
        host="default-ms7817.lan",
        user="metrics",
        password="Metrics",
        database="metrics1"
    )

async def check_item(typ,appId,partId):
    async with db_pool.acquire() as conn:
        appex = bool(await conn.fetchval("SELECT name FROM appinfo WHERE appid = $1 LIMIT 1",appId))
        if appex:
            partex = bool(await conn.fetchval(f"SELECT name FROM {typ}part WHERE appid = $1 AND partid=$2 LIMIT 1",appId,partId))
            return partex
        else:
            return None

async def tag_ip(ip,token):
    async with db_pool.acquire() as conn:
        count = await conn.fetchval("SELECT count FROM token WHERE token=$1 AND ip=$2 LIMIT 1",token,ip)
        if count:
            count += 1
            await conn.execute("UPDATE token SET count=$1 WHERE token=$2 AND ip=$3",count,token,ip)
        else:
            count = 1
            await conn.execute("INSERT INTO token (token,ip,count) VALUES ($1,$2,$3)",token,ip,count)
    return count

async def startup():
    global db_pool
    logger.info(f"Startup {SERVICE_NAME}.")
    
    logger.info("Connect to database.")
    db_pool = await init_db()
    logger.info("Connected to database.")
    
    logger.info(f"Startuped {SERVICE_NAME}.")
    
async def shutdown():
    logger.info(f"Shutdown {SERVICE_NAME}.")
    
    logger.info("Disconnect from database.")
    await db_pool.close()
    logger.info("Disconnected from database.")

    logger.info(f"Shutdowned {SERVICE_NAME}.")
    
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

app.add_middleware(GZipMiddleware,
    minimum_size=1024,
    compresslevel=6
)

app.add_middleware(TrustedHostMiddleware,
    allowed_hosts=["*"]
)

@app.get("/")
async def root():
    return {"desc": f"Welcome to {SERVICE_NAME}","desc_cn": "UnknownMp 的网站访问统计 API 使用 Python FastAPI 构建"}

@app.get("/robots.txt")
async def robots(
    request: Request,
    response: Response,
    ):
    
    tim, ip, token = await get_data(request)

    logger.info(f"[{get_time_str(tim)}] 爬虫 {request.headers.get('User-Agent')}")
    return Response(content="User-Agent: *\nAllow: /", media_type="text/plain")

@app.get("/token")
async def token(
    request: Request,
    response: Response,
    ):
    
    tim, ip, token = await get_data(request)
    
    if token:
        return {"status": STAT_OK, "token": token}
    else:
        async with db_pool.acquire() as conn:
            while True:
                token = await gen_token()
                row = await conn.fetchval("SELECT ip FROM token WHERE token = $1 LIMIT 1", token)
                if not row:
                    break
        logger.info(f"New token for {ip} is {token}.")
        return {"status": STAT_OK, "token": token}

@app.get("/visit")
async def visit(
    request: Request,
    response: Response,
    appId: int = Query(),
    partId: Optional[int] = Query(0),
    token: str = Query()
    ):

    tim, ip, token = await get_data(request)
    acount = await tag_ip(ip,token)
    
    if token:
        if await check_item("visit",appId,partId):
            logger.info(f"[{get_time_str(tim)}] {ip} {token} 访问了 {appId}:{partId}")
            async with db_pool.acquire() as conn:
                count = await conn.fetchval("SELECT count FROM visit WHERE token = $1 AND appid = $2 AND partid = $3 LIMIT 1",token,appId,partId)
                if count != None:
                    count += 1
                    await conn.execute("UPDATE visit SET count=$1 WHERE token=$2 AND appid=$3 AND partid=$4",count,token,appId,partId)
                else:
                    await conn.execute("INSERT INTO visit (token,appid,partid,count) VALUES ($1,$2,$3,$4)",token,appId,partId,1)
            return {"status": STAT_OK}
        else:
            response.status_code = 404
            return {}
    else:
        response.status_code = 401
        return {}

@app.get("/download")
async def download(
    request: Request,
    response: Response,
    appId: int = Query(),
    partId: Optional[int] = Query(0),
    platform: Optional[str] = Query(''),
    version: Optional[str] = Query(''),
    token: str = Query()
    ):

    tim, ip, token = await get_data(request)
    acount = await tag_ip(ip,token)

    if token:
        if await check_item("download",appId,partId):
            logger.info(f"[{get_time_str(tim)}] {ip} {token} 下载了 {appId}:{partId}")
            async with db_pool.acquire() as conn:
                count = await conn.fetchval("SELECT count FROM download WHERE token = $1 AND appid = $2 AND partid = $3 AND platform = $4 AND version = $5 LIMIT 1",token,appId,partId,platform,version)
                if count != None:
                    count += 1
                    await conn.execute("UPDATE download SET count=$1 WHERE token=$2 AND appid=$3 AND partid=$4 AND platform = $5 AND version = $6",count,token,appId,partId,platform,version)
                else:
                    await conn.execute("INSERT INTO download (token,appid,partid,platform,version,count) VALUES ($1,$2,$3,$4,$5,$6)",token,appId,partId,platform,version,1)
            return {"status": STAT_OK}
        else:
            response.status_code = 404
            return {}
    else:
        response.status_code = 401
        return {}

# Run the app
if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=32000, log_level="info", reload=False)
