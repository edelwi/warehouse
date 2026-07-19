from dataclasses import dataclass


@dataclass
class StorageResult:
    storage_key: str
    size: int
    sha256: str