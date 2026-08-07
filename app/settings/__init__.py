from datetime import timedelta
from pathlib import Path

import pydantic_settings
from lite_bootstrap import FastAPIConfig
from pydantic_settings import SettingsConfigDict
from sqlalchemy.engine.url import URL, make_url

from app.enums.product_file_kind import ProductFileKind


class Settings(pydantic_settings.BaseSettings):
    service_name: str = "Warehouse (protype)"
    service_version: str = "1.0.0"
    service_environment: str = "local"
    service_debug: bool = False
    log_level: str = "info"

    db_dsn: str = "postgresql+asyncpg://postgres:password@db/postgres"
    db_pool_size: int = 5
    db_max_overflow: int = 0
    db_pool_pre_ping: bool = True

    app_host: str = "0.0.0.0"  # noqa: S104
    app_port: int = 8000

    opentelemetry_endpoint: str = ""
    sentry_dsn: str = ""
    logging_buffer_capacity: int = 0
    swagger_offline_docs: bool = True

    cors_allowed_origins: list[str] = ["http://localhost:5173"]
    cors_allowed_methods: list[str] = ["*"]
    cors_allowed_headers: list[str] = ["*"]
    cors_exposed_headers: list[str] = []

    jwt_secret_key: str = "supersecretkey_j20eoqothxD8zlyRry9wD5DTxtRAmzDhemwhXiA4h90jPBIB3pgiNF0nlJttki9VDwhZXB22opXuePExZ5fOuWdDeUcdTpk5FIIELfU7lNgAxU1ITUF8nHSi"

    jwt_algorithm: str = "HS256"

    jwt_access_token_ttl: timedelta = timedelta(minutes=15)
    jwt_refresh_token_ttl: timedelta = timedelta(days=30)

    jwt_issuer: str = "wh-api"
    jwt_audience: str = "wh-api"

    media_root: Path = Path("./media")

    media_url: str = "/media"

    max_image_size: int = 10 * 1024 * 1024
    max_video_size: int = 200 * 1024 * 1024
    max_document_size: int = 20 * 1024 * 1024

    allowed_image_content_types: tuple[str, ...] = (
        "image/jpeg",
        "image/png",
        "image/webp",
    )

    allowed_video_content_types: tuple[str, ...] = (
        "video/mp4",
        "video/webm",
        "video/quicktime",
    )

    allowed_document_content_types: tuple[str, ...] = (
        "application/pdf",
    )

    @property
    def allowed_content_types(self) -> dict[ProductFileKind, frozenset[str]]:
        return {
            ProductFileKind.IMAGE: frozenset(self.allowed_image_content_types),
            ProductFileKind.VIDEO: frozenset(self.allowed_video_content_types),
            ProductFileKind.DOCUMENT: frozenset(self.allowed_document_content_types),
        }
    
    # @property
    # def max_file_size(self) -> dict[ProductFileKind, int]:
    #     return {
    #         ProductFileKind.IMAGE: self.max_image_size,
    #         ProductFileKind.VIDEO: self.max_video_size,
    #         ProductFileKind.DOCUMENT: self.max_document_size,
    #     }

    def get_max_file_size(
            self,
            kind: ProductFileKind,
    ) -> int:
        match kind:
            case ProductFileKind.IMAGE:
                return self.max_image_size
            case ProductFileKind.VIDEO:
                return self.max_video_size
            case ProductFileKind.DOCUMENT:
                return self.max_document_size

    ## kafka
    kafka_bootstrap_servers: str
    outbox_batch_size: int = 100
    model_config = SettingsConfigDict(
        env_file=(
            ".env",
            ".env.seed",
        ),
    )



    @property
    def db_dsn_parsed(self) -> URL:
        return make_url(self.db_dsn)

    @property
    def api_bootstrapper_config(self) -> FastAPIConfig:
        return FastAPIConfig(
            service_name=self.service_name,
            service_version=self.service_version,
            service_environment=self.service_environment,
            service_debug=self.service_debug,
            opentelemetry_endpoint=self.opentelemetry_endpoint,
            sentry_dsn=self.sentry_dsn,
            cors_allowed_origins=self.cors_allowed_origins,
            cors_allowed_methods=self.cors_allowed_methods,
            cors_allowed_headers=self.cors_allowed_headers,
            cors_exposed_headers=self.cors_exposed_headers,
            logging_buffer_capacity=self.logging_buffer_capacity,
            swagger_offline_docs=self.swagger_offline_docs,
        )

class TestSettings(Settings):
    db_dsn: str = "postgresql+asyncpg://postgres:password@db/warehouse_test"

    model_config = SettingsConfigDict(
        env_file=(
            ".env.test",
        ),
    )

class PasswordPolicySettings(pydantic_settings.BaseSettings):
    min_length: int = 10
    max_length: int = 128

    require_lowercase: bool = True
    require_uppercase: bool = True
    require_digit: bool = True
    require_special: bool = True

    forbidden_passwords: tuple[str, ...] = (
        "password",
        "123456",
        "qwerty",
    )

settings = Settings()
