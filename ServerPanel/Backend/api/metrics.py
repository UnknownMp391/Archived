from metrics.cpu import CpuMetrics
from metrics.loadavg import LoadAvgMetrics
from metrics.memory import MemoryMetrics
from metrics.storage import DiskMetrics, FsMetrics
from .base import router

from di import di

@router.get("/metrics")
def get_metrics(
    load_metrics = di.as_fastapi_depends(LoadAvgMetrics),
    cpu_metrics = di.as_fastapi_depends(CpuMetrics),
    memory_metrics = di.as_fastapi_depends(MemoryMetrics),
    disk_metrics = di.as_fastapi_depends(DiskMetrics),
    fs_metrics = di.as_fastapi_depends(FsMetrics)
):
    return {
        'load': load_metrics.basic,
        'cpu': cpu_metrics.basic,
        'cpuCore': cpu_metrics.core,
        'memory': memory_metrics.basic,
        'disk': disk_metrics.basic,
        'fs': fs_metrics.basic
    }

