from fastapi import FastAPI, HTTPException, Request, Response, File, Form, Query
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.responses import HTMLResponse
from fastapi.responses import RedirectResponse
import uvicorn
import ujson
import aiofiles
import asyncpg
import os
import time
from datetime import datetime
import random
from contextlib import asynccontextmanager
from typing import Optional
import logging

SERVICE_NAME = "Redirector"

MASK_M1 = '<!DOCTYPE html><html><head><meta http-equiv="refresh" content="%ILATENCY%;url=%TARGET%"><title>Redirecting...</title></head><body><header><h1>将会在 %LATENCY%s 后跳转</h1></header><main>跳转描述:<br/><pre>%DESC%</pre><br/>或者, <a href="%TARGET%">手动跳转</a></main><footer><p>Powered by <a href="https://www.unknownmp.top/service/redirector">UnknownMp Redirector Service</a></p></footer></body></html>'
MASK_M2 = MASK_M1


ORIGIN_NAME = [
	"redirect.unknownmp.top",
	"redirect.unknownmp.lol",
	"localhost:61000",
]

def get_info(request: Request):
	x_forwarded_for = request.headers.get("x-forwarded-for")
	if x_forwarded_for:
		ip = x_forwarded_for.split(",")[0].strip()
	else:
		ip = request.client.host
	host = request.headers.get("host")
	return ip, host

def warp(mask, target, latency, desc):
	return mask.replace("%TARGET%",target)\
			   .replace("%LATENCY%",str(latency))\
			   .replace("%ILATENCY%",str(round(latency)))\
			   .replace("%DESC%",desc if desc else "")\

logger = logging.getLogger("uvicorn")

db_pool = None

async def init_db():
	return await asyncpg.create_pool(
		host="default-ms7817.lan",
		user="redirector",
		password="Defalut",
		database="redirector"
	)

async def check_item(bid: str):
	if bid[0] not in ('@','/'): raise Exception
	async with db_pool.acquire() as conn:
		result = await conn.fetchrow("SELECT target,type,latency,\"desc\" FROM public.define WHERE name = $1 OFFSET floor(random() * (SELECT COUNT(*) FROM public.define WHERE name = $1)) LIMIT 1",bid)
		if not result: result = await conn.fetchrow("SELECT target,type,latency,\"desc\" FROM public.define WHERE name = $1 OFFSET floor(random() * (SELECT COUNT(*) FROM public.define WHERE name = $1)) LIMIT 1",bid[0])
	if not result: raise Exception
	return result['target'], result['type'], result['latency'], result['desc']

async def startup():
	global db_pool
	db_pool = await init_db()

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

@app.get("/{path:path}")
async def root(path: str, request: Request):
	ip, host = get_info(request)
	if host in ORIGIN_NAME:
		target, mode, latency, desc = await check_item(f'/{path}')
	else:
		target, mode, latency, desc = await check_item(f'@{path}')
	logger.info(f'{host}@{ip}/{path} => {latency}@{mode}:{target}')
	mode %= 3
	match mode:
		case 0:
			return RedirectResponse(url=target, status_code=301)
		case 1:
			return HTMLResponse(warp(MASK_M1, target, latency, desc))
		case 2:
			return HTMLResponse(warp(MASK_M2, target, latency, desc))
	return {
		"path": path,
		"ip": ip,
		"host": host
	}


# Run the app
if __name__ == "__main__":
	uvicorn.run("main:app", host="0.0.0.0", port=61000, log_level="info", reload=True)
