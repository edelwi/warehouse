from pathlib import Path
from pathlib import Path
from typing import TYPE_CHECKING
from uuid import UUID, uuid4

from advanced_alchemy.exceptions import NotFoundError
from advanced_alchemy.filters import LimitOffset
from advanced_alchemy.repository import OrderingPair
from advanced_alchemy.service import SQLAlchemyAsyncRepositoryService
from fastapi import UploadFile
from sqlalchemy.exc import NoResultFound
from sqlalchemy.orm.interfaces import ORMOption

from app import models
from app.enums.product_file_kind import ProductFileKind
from app.exceptions.storage import InvalidFile, UnsupportedMediaType, FileNotFound
from app.repositories.file import FileRepository
from app.services import LogsService
from app.services.product import ProductsService
from app.services.storage.local import LocalStorageService
from app.settings import settings

if TYPE_CHECKING:
    pass


class FilesService(SQLAlchemyAsyncRepositoryService[models.File]):
    repository_type = FileRepository

    def __init__(
        self,
        *,
        session,
        auto_commit: bool,
        storage_service: LocalStorageService,
        products_service: ProductsService,
        logs_service: LogsService,
    ):
        super().__init__(
            session=session,
            auto_commit=auto_commit,
        )
        self.session = session
        self.products_service = products_service
        self.logs_service = logs_service
        self.storage_service = storage_service

    async def require(
        self,
        file_id: UUID,
        *,
        load: list[ORMOption] | None = None,
    ) -> models.File:
        try:
            file_obj = await self.get_one(
                models.File.id == file_id,
                load=load,
            )
        except NotFoundError:
            raise FileNotFound(id=file_id)
        return file_obj

    async def require_for_product(
            self,
            *,
            product_id: UUID,
            file_id: UUID,
    ) -> models.File:
        file = await self.require(file_id)

        if file.product_id != product_id:
            raise FileNotFound(id=file_id, product_id=product_id)
        return file

    async def list_for_product(
        self,
        product_id: UUID,
        *,
        order_by: OrderingPair | list[OrderingPair] | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> tuple[list[models.File], int]:
        return await self.list_and_count(
            models.File.product_id == product_id,
            LimitOffset(limit=limit, offset=offset),
            order_by=order_by,
        )

    # async def delete_file(
    #     self,
    #     file_id: UUID,
    # ) -> None:
    #     file = await self.require(file_id)
    #
    #     # позже здесь будет удаление физического файла
    #     # await self.storage.delete(file.object_path)
    #
    #     await self.delete(file.id)

    async def create_metadata(
        self,
        file: models.File,
    ) -> models.File:
        return await self.create(file)

    async def upload(
        self,
        *,
        product_id: UUID,
        kind: ProductFileKind,
        file: UploadFile,
        sort_order: int = 0,
    ) -> models.File:

        if not file.filename:
            raise InvalidFile("Filename is required.")

        content_type = file.content_type or ""

        allowed = settings.allowed_content_types[kind]

        if content_type not in allowed:
            raise UnsupportedMediaType(
                content_type=content_type,
                kind=kind,
            )
        # max_size = settings.max_file_size[kind]
        # if file.size is not None and file.size > max_size:
        #     raise FileIsTooLarge(
        #         actual_size=file.size,
        #         max_size=max_size,
        #     )

        await self.products_service.require(product_id)

        extension = Path(file.filename or "").suffix.lower()

        object_path = (
            f"products/" f"{product_id}/" f"{kind.value}/" f"{uuid4()}{extension}"
        )

        stored = await self.storage_service.save(
            object_path=object_path,
            file=file,
            max_size=settings.get_max_file_size(kind)
        )

        db_file = models.File(
            product_id=product_id,
            kind=kind,
            object_path=stored.object_path,
            original_name=file.filename or "",
            mime_type=file.content_type or "application/octet-stream",
            size=stored.size,
            sha256=stored.sha256,
            sort_order=sort_order,
        )

        return await self.create(db_file)

    async def download(
        self,
        *,
        file_id: UUID,
    ) -> bytes:
        file = await self.require(file_id)

        return await self.storage_service.read(
            object_path=file.object_path,
        )

    async def delete_file(
        self,
        *,
        file_id: UUID,
    ) -> None:
        file = await self.require(file_id)

        await self.storage_service.delete(
            object_path=file.object_path,
        )

        await self.delete(file.id)
