from abc import ABC
from typing import Self, Any, Protocol

class Metrics(Protocol):
    @property
    def basic(self: Self) -> Any: ...
    
class TickableMetrics(Metrics):
    async def tick(self: Self, last_time: float | None) -> None: ...