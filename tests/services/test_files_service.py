from io import BytesIO
from uuid import uuid4

import pytest
from advanced_alchemy.exceptions import IntegrityError
from fastapi.datastructures import UploadFile
from fastapi.datastructures import Headers

from app import models
from app.enums.product_file_kind import ProductFileKind
from app.exceptions.common import ProductNotFound
from app.exceptions.storage import InvalidFile, UnsupportedMediaType, FileIsTooLarge, FileNotFound
from app.services.file import FilesService
from app.settings import settings
from tests.factories.file import FileFactory
from tests.factories.product import ProductFactory


def make_upload_file(
    *,
    filename: str = "image.jpg",
    content_type: str = "image/jpeg",
    content: bytes = b"image",
) -> UploadFile:
    upload = UploadFile(
        filename=filename,
        file=BytesIO(content),
        headers=Headers({
            "content-type": content_type,
        }),
    )
    # FastAPI не всегда заполняет size при ручном создании
    upload.size = len(content)
    return upload


async def test_upload_file(
    files_service: FilesService,
):
    product = await ProductFactory.create_async()

    upload = make_upload_file()

    result = await files_service.upload(
        product_id=product.id,
        kind=ProductFileKind.IMAGE,
        file=upload,
    )

    assert result.id is not None
    assert result.product_id == product.id
    assert result.kind == ProductFileKind.IMAGE
    assert result.original_name == "image.jpg"
    assert result.mime_type == "image/jpeg"
    assert result.size == len(b"image")
    assert result.sha256
    assert result.object_path.startswith(
        f"products/{product.id}/image/"
    )

    assert await files_service.storage_service.exists(
        object_path=result.object_path,
    )

async def test_upload_unknown_product(
    files_service: FilesService,
):
    upload = make_upload_file()

    with pytest.raises(ProductNotFound):
        await files_service.upload(
            product_id=uuid4(),
            kind=ProductFileKind.IMAGE,
            file=upload,
        )

async def test_upload_without_filename(
    files_service: FilesService,
):
    product = await ProductFactory.create_async()

    upload = make_upload_file(
        filename="",
    )

    with pytest.raises(InvalidFile):
        await files_service.upload(
            product_id=product.id,
            kind=ProductFileKind.IMAGE,
            file=upload,
        )

async def test_upload_unsupported_media_type(
    files_service: FilesService,
):
    product = await ProductFactory.create_async()

    upload = make_upload_file(
        filename="file.exe",
        content_type="application/octet-stream",
    )

    with pytest.raises(UnsupportedMediaType):
        await files_service.upload(
            product_id=product.id,
            kind=ProductFileKind.IMAGE,
            file=upload,
        )


async def test_upload_file_too_large(
    files_service: FilesService,
    monkeypatch,
):
    monkeypatch.setattr(
        settings,
        "max_image_size",
        10,
    )

    product = await ProductFactory.create_async()

    upload = make_upload_file(
        content=b"x" * 20,
    )

    with pytest.raises(FileIsTooLarge):
        await files_service.upload(
            product_id=product.id,
            kind=ProductFileKind.IMAGE,
            file=upload,
        )

async def test_download_file(
    files_service: FilesService,
):
    product = await ProductFactory.create_async()

    upload = make_upload_file(
        content=b"hello world",
    )

    created = await files_service.upload(
        product_id=product.id,
        kind=ProductFileKind.IMAGE,
        file=upload,
    )

    data = await files_service.download(
        file_id=created.id,
    )

    assert data == b"hello world"


async def test_download_not_found(
    files_service: FilesService,
):
    with pytest.raises(FileNotFound):
        await files_service.download(
            file_id=uuid4(),
        )


async def test_delete_file(
    files_service: FilesService,
):
    product = await ProductFactory.create_async()

    upload = make_upload_file()

    created = await files_service.upload(
        product_id=product.id,
        kind=ProductFileKind.IMAGE,
        file=upload,
    )

    assert await files_service.storage_service.exists(
        object_path=created.object_path,
    )

    await files_service.delete_file(
        file_id=created.id,
    )

    assert not await files_service.storage_service.exists(
        object_path=created.object_path,
    )

    with pytest.raises(FileNotFound):
        await files_service.require(
            created.id,
        )


async def test_delete_not_found(
    files_service: FilesService,
):
    with pytest.raises(FileNotFound):
        await files_service.delete_file(
            file_id=uuid4(),
        )


async def test_list_for_product(
    files_service: FilesService,
):
    product = await ProductFactory.create_async()

    await files_service.upload(
        product_id=product.id,
        kind=ProductFileKind.IMAGE,
        file=make_upload_file(
            filename="1.jpg",
        ),
    )

    await files_service.upload(
        product_id=product.id,
        kind=ProductFileKind.VIDEO,
        file=make_upload_file(
            filename="1.mp4",
            content_type="video/mp4",
        ),
    )

    items, total = await files_service.list_for_product(
        product.id,
    )
    print('*'*25)
    print(f"{total=} {items}")
    assert total == 2
    assert len(items) == 2

    assert {item.kind for item in items} == {
        ProductFileKind.IMAGE,
        ProductFileKind.VIDEO,
    }


async def test_list_for_product_empty(
    files_service: FilesService,
):
    product = await ProductFactory.create_async()

    items, total = await files_service.list_for_product(
        product.id,
    )

    assert total == 0
    assert items == []


async def test_require(
    files_service: FilesService,
):
    file = await FileFactory.create_async()

    result = await files_service.require(
        file.id,
    )

    assert result.id == file.id


async def test_require_not_found(
    files_service: FilesService,
):
    with pytest.raises(FileNotFound):
        await files_service.require(
            uuid4(),
        )


async def test_create_metadata(
    files_service: FilesService,
):
    product = await ProductFactory.create_async()

    file = models.File(
        product_id=product.id,
        kind=ProductFileKind.DOCUMENT,
        object_path="products/test/document/test.pdf",
        original_name="test.pdf",
        mime_type="application/pdf",
        size=123,
        sha256="abcd",
        sort_order=0,
    )

    created = await files_service.create_metadata(file)

    assert created.id is not None
    assert created.object_path == "products/test/document/test.pdf"
    assert created.mime_type == "application/pdf"
    assert created.size == 123


async def test_create_metadata_duplicate_object_path(
    files_service: FilesService,
):
    product = await ProductFactory.create_async()

    await FileFactory.create_async(
        product=product,
        object_path="products/test/image/file.jpg",
    )

    with pytest.raises(IntegrityError):
        await files_service.create_metadata(
            models.File(
                product_id=product.id,
                kind=ProductFileKind.IMAGE,
                object_path="products/test/image/file.jpg",
                original_name="another.jpg",
                mime_type="image/jpeg",
                size=100,
                sha256="123",
                sort_order=1,
            )
        )


async def test_list_for_product_ordering(
    files_service: FilesService,
):
    product = await ProductFactory.create_async()

    await FileFactory.create_async(
        product=product,
        sort_order=2,
    )

    await FileFactory.create_async(
        product=product,
        sort_order=1,
    )

    items, _ = await files_service.list_for_product(
        product.id,
        order_by=[
            ("sort_order", False),
        ],
    )

    assert [x.sort_order for x in items] == [1, 2]


async def test_list_for_product_limit_offset(
    files_service: FilesService,
):
    product = await ProductFactory.create_async()

    for i in range(5):
        await FileFactory.create_async(
            product=product,
            sort_order=i,
        )

    items, total = await files_service.list_for_product(
        product.id,
        limit=2,
        offset=2,
        order_by=[
            ("sort_order", False),
        ],
    )

    assert total == 5
    assert len(items) == 2
    assert items[0].sort_order == 2
    assert items[1].sort_order == 3