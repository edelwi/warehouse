from abc import ABC, abstractmethod
from pathlib import Path
from typing import BinaryIO

from fastapi import UploadFile

from app.services import StoredObject


class StorageService(ABC):

    @abstractmethod
    async def save(
            self,
            *,
            object_path: str,
            file: UploadFile,
            max_size: int,
    ) -> StoredObject:
        ...

    @abstractmethod
    def absolute_path(
            self,
            *,
            object_path: str,
    ) -> Path:
        ...
    
    @abstractmethod
    async def delete(
        self,
        *,
        object_path: str,
    ) -> None: ...

    @abstractmethod
    async def exists(
        self,
        *,
        object_path: str,
    ) -> bool: ...

    # @abstractmethod
    # async def open(
    #     self,
    #     *,
    #     object_path: str,
    # ) -> BinaryIO: ...

    # @abstractmethod
    # def absolute_path(
    #     self,
    #     *,
    #     object_path: str,
    # ) -> Path: ...

    @abstractmethod
    def url(
        self,
        *,
        object_path: str,
    ) -> str: ...
