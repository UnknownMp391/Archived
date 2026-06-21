import serial
import struct
import time 
import queue, threading
import signal
import sys
from enum import Enum
from dataclasses import dataclass, asdict
from pprint import pprint
from urllib.parse import urljoin
import httpx

from typing import Any

delay = 1
sample_per_package = 60 // delay

API_BASE = "http://10.0.0.3:10331/"

@dataclass
class DataPackage:
    package_id: int
    datas: dict[str, list[tuple[float, dict[str, Any]]]]
    min_timestamp: float
    max_timestamp: float

@dataclass
class FillDataPackageRequest:
    datas: dict[str, list[tuple[float, dict[str, Any]]]]
    min_timestamp: float
    max_timestamp: float

class SubmitStage(Enum):
    INITIAL = 0
    HAS_TOKEN = 1

def reader(stop_e, data_q):
    with serial.Serial('/dev/ttyUSB0', 9600) as ser:
        time.sleep(2)
        ser.write(b'\x01')
        ser.read(5)
        ser.write(b'\x02')
        ser.read(3)
        while not stop_e.is_set():
            start_t = time.time()
            try:
                ser.write(b'\x01')
                lux, *args = struct.unpack('<xf', ser.read(5))
                ser.write(b'\x02')
                temp, hum, *args = struct.unpack('<xBB', ser.read(3))
            except Exception as e:
                print('!E1', e)
            end_t = time.time()
            cal_t = end_t - start_t
            del_t = max(delay - cal_t, 0)
            stp_t = (start_t + end_t) / 2
            print('Mes', round(stp_t, 2), round(lux, 2), temp, hum)
            data_q.put(('lux', stp_t, {'bh1750': lux}))
            data_q.put(('temperature', stp_t, {'dht11': temp}))
            data_q.put(('humidity', stp_t, {'dht11': hum}))
            time.sleep(del_t)
            start_t = end_t

def composer(stop_e, data_q, sets_q):
    datas = {}
    package_id = 0
    min_ts = None
    max_ts = None
    count = 0
    while not stop_e.is_set():
        data = data_q.get()
        if data is None:
            data_q.task_done()
            if stop_e.is_set():
                break
        name, ts, data = data

        datas.setdefault(name, list()).append((ts, data))
        
        count += 1
        min_ts = ts if min_ts is None else min(ts, min_ts)
        max_ts = ts if max_ts is None else max(ts, max_ts)
        
        if count >= sample_per_package:
            print('Com', package_id, count)
            sets_q.put((DataPackage(
                package_id = package_id,
                datas = datas,
                min_timestamp = min_ts,
                max_timestamp = max_ts
            ),))
            datas = {}
            package_id += 1
            min_ts = None
            max_ts = None
            count = 0
        
        data_q.task_done()

def submitter_poster(multistage_q):
    print('Pos', 'S', multistage_q.qsize())
    try:
        while not multistage_q.empty():
            stage, payload, unique_id = multistage_q.get()
            
            stage = SubmitStage.INITIAL if unique_id is None else stage
            
            '''match stage:
                case SubmitStage.INITIAL:
                    resp = httpx.post(urljoin(API_BASE, '/package')).json()
                    unique_id = resp.get("unique_id")
                    print('Pos', 'i', payload.package_id, unique_id)
                    multistage_q.put((
                        SubmitStage.INITIAL if unique_id is None else SubmitStage.HAS_TOKEN,
                        payload,
                        unique_id
                    ))
                
                case SubmitStage.HAS_TOKEN:
                    print('Pos', 'h', payload.package_id)
                    resp = httpx.put(
                        urljoin(API_BASE, f'/package/{unique_id}'),
                        json = asdict(FillDataPackageRequest(
                            datas = payload.datas,
                            min_timestamp = payload.min_timestamp,
                            max_timestamp = payload.max_timestamp
                            ))
                        ).json()
                    
                case _: pass'''
            
            if stage == SubmitStage.INITIAL:
                resp = httpx.post(urljoin(API_BASE, '/package')).json()
                unique_id = resp.get("unique_id")
                print('Pos', 'i', payload.package_id, unique_id)
                multistage_q.put((
                    SubmitStage.INITIAL if unique_id is None else SubmitStage.HAS_TOKEN,
                    payload,
                    unique_id
                ))
            elif stage == SubmitStage.HAS_TOKEN:
                print('Pos', 'h', payload.package_id)
                resp = httpx.put(
                    urljoin(API_BASE, f'/package/{unique_id}'),
                    json = asdict(FillDataPackageRequest(
                        datas = payload.datas,
                        min_timestamp = payload.min_timestamp,
                        max_timestamp = payload.max_timestamp
                        ))
                    ).json()
            
            multistage_q.task_done()
    except httpx.HTTPError as e:
        print('!E2', e)
        multistage_q.put((stage, payload, unique_id))
        print('!Pos', 'E')

def submitter(stop_e, sets_q):
    post_multistage_q = queue.Queue()
    while not stop_e.is_set():
        data = sets_q.get()
        if data is None:
            submitter_poster(post_multistage_q)
            sets_q.task_done()
            if stop_e.is_set():
                break
        package, = data
        
        post_multistage_q.put((SubmitStage.INITIAL,package,None))
        
        sets_q.task_done()
        
        submitter_poster(post_multistage_q)

if __name__ == '__main__':
    data_q = queue.Queue()
    sets_q = queue.Queue()
    
    stop_e = threading.Event()
    
    reader_t = threading.Thread(target = reader, args = (stop_e, data_q))
    
    composer_t = threading.Thread(target = composer, args = (stop_e, data_q, sets_q))
    
    submitter_t = threading.Thread(target = submitter, args = (stop_e, sets_q))
    
    reader_t.start()
    composer_t.start()
    submitter_t.start()
    
    exit_e = threading.Event()
    
    double_request_quit = False
    def do_quit(sig, frame):
        global double_request_quit
        if double_request_quit:
            sys.exit()
        else:
            exit_e.set()
            double_request_quit = True
        
    signal.signal(signal.SIGINT, do_quit)
    
    exit_e.wait()
    
    stop_e.set()
    
    reader_t.join()
    
    data_q.put(None)
    
    data_q.join()
    composer_t.join()
    
    sets_q.put(None)
    
    sets_q.join()
    submitter_t.join()
