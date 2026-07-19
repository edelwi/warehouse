from datetime import datetime
from uuid import UUID

from pydantic import ConfigDict

from app.enums.product_file_kind import ProductFileKind
from app.schemas import Base
from app.schemas.product_short import ProductShort


class FileBase(Base):
    product_id: UUID
    kind: ProductFileKind
    original_name: str
    mime_type: str
    size: int
    sha256: str
    sort_order: int

    model_config = ConfigDict(from_attributes=True)


class File(FileBase):
    id: UUID
    created_at: datetime
    updated_at: datetime


class FileWithDetails(File):
    product: ProductShort


class FileUpdate(Base):
    sort_order: int

    model_config = ConfigDict(from_attributes=True)


class FileShort(Base):
    id: UUID
    kind: ProductFileKind
    original_name: str
    mime_type: str
    size: int

    model_config = ConfigDict(from_attributes=True)


class FileUpload(Base):
    kind: ProductFileKind
    sort_order: int = 0


class ProductFiles(Base):
    items: list[File]


class PaginatedFile(Base):
    items: list[File]
    total: int
    limit: int
    offset: int
