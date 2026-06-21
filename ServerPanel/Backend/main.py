import base64
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, Response
from fastapi.staticfiles import StaticFiles
from httpx import AsyncClient
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.status import HTTP_401_UNAUTHORIZED

from metrics import startup_update_metrics_periodically
from api import router

VITE_DEV_SERVER = "http://localhost:5173"

uvicorn_logger = logging.getLogger("uvicorn.error")
logging.basicConfig(
    level=uvicorn_logger.level,
    format="%(name)s [%(levelname)s] %(message)s",  # 日志格式
    datefmt="%Y-%m-%d %H:%M:%S",      # 时间格式
)

@asynccontextmanager
async def lifespan(app: FastAPI):
    startup_update_metrics_periodically()
    yield

app = FastAPI(lifespan=lifespan, title="My API", version="1.0")


USERNAME = "admin"
PASSWORD = "Shitangadmin123"

class BasicAuthMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        if request.url.path.startswith("/"):
            auth = request.headers.get("Authorization")
            if auth is None or not auth.startswith("Basic "):
                return Response(
                    status_code=HTTP_401_UNAUTHORIZED,
                    headers={"WWW-Authenticate": "Basic realm='Secure Area'"}
                )
            # 解码 Base64
            encoded = auth.split(" ")[1]
            decoded = base64.b64decode(encoded).decode()
            username, password = decoded.split(":", 1)
            if username != USERNAME or password != PASSWORD:
                return Response(
                    status_code=HTTP_401_UNAUTHORIZED,
                    headers={"WWW-Authenticate": "Basic realm='Secure Area'"}
                )

        # 继续处理请求
        response = await call_next(request)
        return response

# app.add_middleware(BasicAuthMiddleware)

app.include_router(router=router)

class CachedStaticFiles(StaticFiles):
    async def get_response(self, path, scope):
        response = await super().get_response(path, scope)
        # 只对静态文件添加 Cache-Control
        if isinstance(response, Response):
            response.headers["Cache-Control"] = "public, max-age=864000000"
        return response

if uvicorn_logger.level != logging.DEBUG:
    app.mount("/", CachedStaticFiles(directory="dist", html=True), name="frontend")
