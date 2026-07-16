from pathlib import Path
from uuid import UUID


class ProductStoragePath:

    @staticmethod
    def image(
        product_id: UUID,
        extension: str,
    ) -> str:
        return str(Path("products") / str(product_id) / f"image.{extension}")

    @staticmethod
    def video(
        product_id: UUID,
        extension: str,
    ) -> str:
        return str(Path("products") / str(product_id) / f"video.{extension}")
