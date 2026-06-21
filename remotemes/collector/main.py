#!/bin/python3
from fastapi import FastAPI, HTTPException, status as HTTP_STATUS
from contextlib import asynccontextmanager
import asyncio
from asyncio import to_thread

import asyncpg
from influxdb_client_3 import InfluxDBClient3
from redis import asyncio as aioredis

from pydantic.dataclasses import dataclass
from typing import Any

import random
import string
from datetime import datetime

from more_itertools import batched

from pprint import pprint

import time

LINE_PER_BATCH = 100

@dataclass
class FillDataPackageRequest:
    datas: dict[str, list[tuple[float, dict[str, Any]]]]
    min_timestamp: float
    max_timestamp: float

@dataclass
class CreatePackageResponse:
    unique_id: str

def generate_random_string(length):
    return ''.join(random.choices(string.ascii_letters + string.digits, k=length))

def generate_package_unique_id():
    return generate_random_string(32)

async def generate_package_unique_id_disinct(conn):
    while True:
        unique_id = generate_package_unique_id()
        if not await conn.fetchval('''SELECT EXISTS(SELECT 1 FROM packages WHERE package_unique_id = $1)''', unique_id):
            break
    return unique_id

pgsql = None
influx = None
redis = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    global pgsql, influx, redis
    
    pgsql = await asyncpg.create_pool(
        "postgresql://measure:Default@10.250.0.1/measure"
    )
    
    influx = InfluxDBClient3(
        host="http://10.250.0.7:8181",
        database="measure"
    )
    
    redis = await aioredis.from_url(
        "redis://localhost",
        encoding="utf-8",
        decode_responses=True,
        max_connections=20,
    )
    
    yield
    
    await asyncio.gather(pgsql.close(), redis.close())

app = FastAPI(
    lifespan = lifespan
)

@app.post("/")
def read_root():
    return "Remote measure collector endpoint"

@app.post("/package")
async def create_package() -> CreatePackageResponse:
    async with pgsql.acquire() as conn:
        unique_id = await generate_package_unique_id_disinct(conn)
        
        await conn.fetchval('''
            INSERT INTO packages (status, package_unique_id)
            VALUES ('initial'::status_type, $1)
            RETURNING package_unique_id
        ''', unique_id)
        
        return CreatePackageResponse(unique_id = unique_id)

@app.put('/package/{unique_id}')
async def fill_package(unique_id: str, data: FillDataPackageRequest) -> None:
    timd = datetime.now()
    async with pgsql.acquire() as conn:
        if not await conn.fetchval('''SELECT EXISTS(SELECT 1 FROM packages WHERE package_unique_id = $1)''', unique_id):
            raise HTTPException(status_code = HTTP_STATUS.HTTP_404_NOT_FOUND)
        
        for index, batch in enumerate(batched(
            ([name, ts, data]
                for name, values in data.datas.items()
                for ts, data in values
            ), LINE_PER_BATCH
        )):
            st = time.time()
            await to_thread(lambda: influx.write('\n'.join((f'{name} {",".join((k + "=" + repr(v) for k, v in data.items()))} {round(ts * 1_000_000_000)}' for name, ts, data in batch))))
            et = time.time()
            print('Package', unique_id, 'batch', index, 'done', round((et - st) * 1000, 2), 'ms')
        
        await conn.execute('''UPDATE packages SET status = 'ready', filled_at = $1, minimum_at = $2, maximum_at = $3 WHERE package_unique_id = $4''', timd, datetime.fromtimestamp(data.min_timestamp), datetime.fromtimestamp(data.max_timestamp), unique_id)
        
