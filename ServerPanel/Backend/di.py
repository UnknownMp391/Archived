from typing import Self, TypeVar
from fastapi import Depends

T = TypeVar("T")

class DIManager:
    def __init__(self: Self) -> None:
        self.services: dict = {}
    def get(self: Self, cls: type[T], *args, **kwargs) -> T:
        if cls in self.services:
            return self.services[cls]
        else:
            instance:T = cls(*args, **kwargs)
            self.services[cls] = instance
            return instance
    def set(self: Self, cls: type[T], obj: T) -> object | None:
        if cls in self.services:
            oobj = self.services[cls]
            self.services[cls] = obj
            return oobj
        else: 
            self.services[cls] = obj
    def __call__(self: Self, cls: type, *args, **kwargs):
        return self.get(cls)
    def as_fastapi_depends(self: Self, cls: type, *args, **kwargs):
        return Depends(lambda: self(cls, *args, **kwargs))        

di: DIManager = DIManager()