import asyncio
import logging
import psutil
from typing import Self, Any
from .base import TickableMetrics
from pydantic.dataclasses import dataclass

@dataclass
class SwapInfo:
    total: int
    used: int
    swap_in: int
    swap_out: int

@dataclass
class MemoryInfo:
    total: int
    used: int
    cache: int | None
    buffer: int | None
    kernel: int | None
    swap: SwapInfo
    @property
    def used_total(self) -> int:
        return self.used + \
            self.cache if self.cache != None else 0 + \
            self.buffer if self.buffer != None else 0
    @classmethod
    def from_psutil_mem(cls, mem: Any, swap: Any) -> 'MemoryInfo':
        return cls(
            total = mem.total,
            used = mem.used,
            cache = getattr(mem, "cached", None),
            buffer = getattr(mem, "buffers", None),
            kernel = getattr(mem, "slab", 0),
            swap = SwapInfo(
                total=swap.total,
                used = swap.used,
                swap_in=swap.sin,
                swap_out=swap.sout
            )
        )
    
class MemoryMetrics(TickableMetrics):
    def __init__(self: Self):
        self.logger = logging.getLogger('metrics.memory')
        self.logger.info('Setup memory metrics')
    async def tick(self: Self, last_time: float | None):
        self.logger.debug('Collecting memory usage...')
        mem = psutil.virtual_memory()
        swap = psutil.swap_memory()
        self.memory: MemoryInfo = MemoryInfo.from_psutil_mem(mem, swap)
        self.logger.debug('Finish collect memory usage')
    @property
    def basic(self: Self) -> MemoryInfo:
        return self.memory