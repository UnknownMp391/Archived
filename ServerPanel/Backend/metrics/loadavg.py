import logging
import os
from typing import Self
from .base import TickableMetrics
from pydantic.dataclasses import dataclass

@dataclass
class LoadData:
    load1: float
    load5: float
    load15: float

class LoadAvgMetrics(TickableMetrics):
    def __init__(self):
        self.logger = logging.getLogger('metrics.loadavg')
        self.logger.info('Setup Load Avg metrics')

    async def tick(self: Self, last_time: float | None) -> None:
        self.logger.debug('Collecting load avg data...')
        load1, load5, load15 = os.getloadavg()
        self.loadavg = LoadData(load1, load5, load15)
        self.logger.debug('Finish collect load avg data')

    @property
    def basic(self) -> LoadData:
        return self.loadavg

    