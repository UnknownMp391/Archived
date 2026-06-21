import asyncio
import logging
import time
from di import DIManager, di
from metrics.config import METRICS_INTERVAL
from metrics.base import TickableMetrics
from metrics.loadavg import LoadAvgMetrics
from metrics.cpu import CpuMetrics
from metrics.memory import MemoryMetrics
from metrics.storage import DiskMetrics, FsMetrics

metrics_logger = logging.getLogger('metrics')

async def update_metrics_periodically():
    # load_avg: LoadAvg = di(LoadAvg)
    metrics_logger.info('Litering metrics classes...')
    updates: tuple[TickableMetrics, ...] = \
        tuple(di(cls) for cls in (
            LoadAvgMetrics,
            CpuMetrics,
            MemoryMetrics,
            DiskMetrics,
            FsMetrics
        )
    )
    metrics_logger.info('Finish liter, found %i classes', len(updates))
    last_time: float | None = None
    while True:
        metrics_logger.debug('Start tick...')
        current_time: float = time.time()
        await asyncio.gather(*[obj.tick(current_time - last_time if last_time != None else None) for obj in updates])
        end_time: float = time.time()
        metrics_logger.debug('Finish tick in %.2fms...', (end_time - current_time) * 1000)
        last_time = current_time
        await asyncio.sleep(max(0, METRICS_INTERVAL - end_time + current_time))

def startup_update_metrics_periodically() -> None:
    di.set(LoadAvgMetrics, LoadAvgMetrics())
    di.set(CpuMetrics, CpuMetrics())
    asyncio.create_task(update_metrics_periodically())