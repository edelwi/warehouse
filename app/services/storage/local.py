from pathlib import Path
from typing import BinaryIO

import anyio
from fastapi import UploadFile

from app.exceptions.storage import (
    InvalidStoragePath,
    StorageObjectNotFound,
)
from .base import StorageService

_CHUNK_SIZE = 8 * 1024 * 1024

class LocalStorageService(StorageService):

    def __init__(
        self,
        *,
        media_root: Path,
        media_url: str,
    ):
        self._root = media_root.resolve()
        self._url = media_url.rstrip("/")

    def _resolve(
        self,
        *,
        object_path: str,
    ) -> Path:

        path = (self._root / object_path).resolve()

        try:
            path.relative_to(self._root)
        except ValueError:
            raise InvalidStoragePath(object_path)

        return path

    async def save(
        self,
        *,
        object_path: str,
        file: UploadFile,
    ) -> str:

        path = self._resolve(
            object_path=object_path,
        )

        await anyio.Path(path.parent).mkdir(
            parents=True,
            exist_ok=True,
        )

        await anyio.to_thread.run_sync(
            self._write_file,
            path,
            file,
        )

        return object_path

    @staticmethod
    def _write_file(
            path: Path,
            file: UploadFile,
    ) -> None:

        file.file.seek(0)

        with path.open("wb") as destination:
            while chunk := file.file.read(_CHUNK_SIZE):
                destination.write(chunk)

        file.file.seek(0)

    async def delete(
        self,
        *,
        object_path: str,
    ) -> None:

        path = self._resolve(
            object_path=object_path,
        )

        file = anyio.Path(path)

        if await file.exists():
            await file.unlink()

    async def exists(
        self,
        *,
        object_path: str,
    ) -> bool:

        return await anyio.Path(
            self._resolve(
                object_path=object_path,
            )
        ).exists()

    async def read(
        self,
        *,
        object_path: str,
    ) -> bytes:

        path = self._resolve(
            object_path=object_path,
        )

        file = anyio.Path(path)

        if not await file.exists():
            raise StorageObjectNotFound(object_path)

        return await file.read_bytes()

    def url(
        self,
        *,
        object_path: str,
    ) -> str:

        return f"{self._url}/{object_path}"
