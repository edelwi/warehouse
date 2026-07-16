from app.exceptions.base import ApplicationError


class InvalidStoragePath(ApplicationError):
    detail = "Invalid storage path."

    def __init__(self, path: str):
        super().__init__(detail=f"Invalid storage path: {path}")


class StorageObjectNotFound(ApplicationError):
    detail = "Storage object not found."

    def __init__(self, path: str):
        super().__init__(detail=f"Storage object not found: {path}")