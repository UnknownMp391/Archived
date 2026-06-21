import asyncio
import logging
import psutil
from typing import Self, Any
from .base import TickableMetrics
from pydantic.dataclasses import dataclass
import psutil._common

@dataclass
class DiskInfo:
    read: float
    write: float
    read_iops: float
    write_iops: float
    read_latency: float
    write_latency: float
    percent: float


class DiskMetrics(TickableMetrics):
    def __init__(self) -> None:
        self.logger = logging.getLogger('metrics.disk')

        self.disk_info = DiskInfo(0,0,0,0,0,0,0)

        self.last_disk_data: psutil._pslinux.sdiskio | None = None
    async def tick(self: Self, last_time: float | None) -> None:
        self.logger.debug('Collecting disk metrics...')
        current: psutil._pslinux.sdiskio = psutil.disk_io_counters() # type: ignore
        if last_time:
            if current == None or self.last_disk_data == None: return
            read = (current.read_bytes - self.last_disk_data.read_bytes) / last_time
            write = (current.write_bytes - self.last_disk_data.write_bytes) // last_time
            read_iops = (current.read_count - self.last_disk_data.read_count) / last_time
            write_iops = (current.read_count - self.last_disk_data.read_count) / last_time
            try: write_latency = (current.write_time - self.last_disk_data.write_time) / (current.write_count - self.last_disk_data.write_count) if write_iops > 0 else 0
            except: write_latency = 0
            try: read_latency = (current.read_time - self.last_disk_data.read_time) / (current.read_count - self.last_disk_data.read_count) if read_iops > 0 else 0
            except: read_latency = 0
            self.disk_info = DiskInfo(
                read, write, read_iops, write_iops,
                read_latency, write_latency,
                percent = (current.busy_time - self.last_disk_data.busy_time) / last_time / 10
            )
        self.last_disk_data = current
        self.logger.debug('Finish collect disk metrics')
    
    @property
    def basic(self: Self):
        return self.disk_info
    
@dataclass
class FsInfo:
    device: str
    mount_point: str
    type: str
    options: dict[str, str | None]
    total: int
    used: int
    free: int
    reversed: int
    percent: float

def opts_to_options(opts: str) -> dict[str, str | None]:
    options: dict[str, str | None] = {}
    for sec in opts.split(','):
        if '=' in sec:
            key, value = sec.split('=', 1)
            options[key] = value
        else:
            options[sec] = None
    return options


class FsMetrics(TickableMetrics):
    MAX_TIME = 60
    def __init__(self) -> None:
        self.logger = logging.getLogger('metrics.disk')

        self.fs_info: list[FsInfo] = []

        self.total_time: float = 0

    async def tick(self: Self, last_time: float | None) -> None:
        if last_time != None:
            self.total_time += last_time
            if self.total_time < self.MAX_TIME: return
            self.total_time = 0
        infos: list[FsInfo] = []
        for part in psutil.disk_partitions():
            usage = psutil.disk_usage(part.mountpoint)
            infos.append(FsInfo(
                device=part.device,
                mount_point=part.mountpoint,
                type = part.fstype,
                options=opts_to_options(part.opts),
                total=usage.total,
                used=usage.used,
                free=usage.free,
                reversed=usage.total - usage.free - usage.used,
                percent=usage.percent
            ))
        self.fs_info = infos

    @property
    def basic(self: Self) -> list[FsInfo]:
        return self.fs_info