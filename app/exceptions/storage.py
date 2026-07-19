from app.enums.product_file_kind import ProductFileKind
from app.exceptions.base import ApplicationError
from app.exceptions.common import EntityNotFound


class InvalidStoragePath(ApplicationError):
    detail = "Invalid storage path."

    def __init__(self, path: str):
        super().__init__(detail=f"Invalid storage path: {path}")


class StorageObjectNotFound(ApplicationError):
    detail = "Storage object not found."

    def __init__(self, path: str):
        super().__init__(detail=f"Storage object not found: {path}")


class InvalidFile(ApplicationError):
    detail = "Invalid uploaded file."


class FileIsTooLarge(ApplicationError):
    detail = "File is too large."

    def __init__(self, **kwargs):
        criteria = [f"{k}={v}" for k, v in kwargs.items() if v is not None]
        message = ", ".join(criteria) if criteria else ""
        super().__init__(f"{self.detail} {message}")

        
class UnsupportedMediaType(ApplicationError):

    def __init__(
        self,
        *,
        content_type: str,
        kind: ProductFileKind,
    ):
        super().__init__(
            detail=(
                f"Unsupported media type '{content_type}' "
                f"for file kind '{kind.value}'."
            )
        )

class FileNotFound(EntityNotFound):
    entity_name = "File"
