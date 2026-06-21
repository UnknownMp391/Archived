import asyncio
import logging
import psutil
from typing import Optional, Self
from .base import TickableMetrics
from pydantic.dataclasses import dataclass

async def cpu_percent(interval=1) -> tuple[float]:
    loop = asyncio.get_running_loop()
    # run_in_executor 在后台线程运行阻塞函数
    return await loop.run_in_executor(None, psutil.cpu_percent, interval, True) # pyright: ignore[reportArgumentType]

@dataclass
class CpuCoreData:
    phsyics_core: int | None
    logical_core: int | None

@dataclass
class CpuData:
    avg_usage: float
    core_usages: tuple[float, ...]
    freq: float | None = None

class CpuMetrics(TickableMetrics):
    def __init__(self: Self) -> None:
        self.core = CpuCoreData(
            phsyics_core=psutil.cpu_count(logical=False),
            logical_core=psutil.cpu_count(logical=True)
        )
        self.logger = logging.getLogger('metrics.cpu')
        self.logger.info(
            'Setup CPU Info metrics on a %s/%s (L/P) core machine',
            self.core.logical_core,
            self.core.phsyics_core
        )
        # 上一次 CPU 时间采样
        self._last_cpu_times: Optional[tuple[psutil._pslinux.scputimes, ...]] = None
        # 上一次采样时间间隔（秒）
        self._last_tick_interval: Optional[float] = None
        # 最新 CPU 使用率
        self.cpu_usages: tuple[float, ...] = tuple([0.0] * (self.core.logical_core if self.core.logical_core != None else 0))

    async def tick(self: Self, last_time: Optional[float]) -> None:
        self.logger.debug('Collecting CPU usage...')

        current_cpu_times: tuple[psutil._pslinux.scputimes, ...] = tuple(psutil.cpu_times(percpu=True))
        interval = last_time if last_time is not None else 0.0

        if self._last_cpu_times is None or interval == 0.0:
            # 首次采样，无法计算使用率，初始化为 0
            self.cpu_usages = tuple([0.0] * (self.core.logical_core if self.core.logical_core != None else 0))
        else:
            usages: list[float] = []
            for prev, curr in zip(self._last_cpu_times, current_cpu_times):
                busy_delta = (curr.user - prev.user) + (curr.system - prev.system)
                total_delta = sum(curr) - sum(prev)
                usage = (busy_delta / total_delta) * 100 if total_delta > 0 else 0.0
                usages.append(usage)
            self.cpu_usages = tuple(usages)

        # 更新上次采样
        self._last_cpu_times = current_cpu_times
        self._last_tick_interval = interval

        self.logger.debug('Finish collect CPU usage')

    @property
    def basic(self: Self) -> CpuData:
        avg_usage = sum(self.cpu_usages) / len(self.cpu_usages) if self.cpu_usages else 0.0
        freq = psutil.cpu_freq().current if hasattr(psutil, 'cpu_freq') else None
        return CpuData(
            core_usages=self.cpu_usages,
            avg_usage=avg_usage,
            freq=freq
        )