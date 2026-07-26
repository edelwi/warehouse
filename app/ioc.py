from modern_di import Group, Scope, providers

from app.messaging.handlers.new_product import NewProductRecordedHandler
from app.notifications.services.product_notification import ProductNotificationService
from app.notifications.services.stock_notification import StockNotificationService
from app.resources.db import (
    close_sa_engine,
    close_session,
    create_sa_engine,
    create_session,
)
from app.services import (
    RolesService,
    UsersService,
    LogsService,
    PasswordService,
    JwtService, TokenHasher, AuthService, PermissionsService,
)
from app.services.clock import Clock
from app.services.idempotency_service import IdempotencyService
from app.services.inventory import InventoriesService
from app.services.outbox import OutboxService
from app.services.password_policy import PasswordPolicy
from app.services.processed_event import ProcessedEventsService
from app.services.product import ProductsService
from app.services.refresh_token import RefreshTokensService
from app.services.stock_movement import StockMovementsService
from app.services.storage.models import LocalStorageService
from app.services.warehouse import WarehousesService
from app.settings import settings, PasswordPolicySettings
from app.messaging.handlers.stock import StockMovementRecordedHandler

class Dependencies(Group):
    database_engine = providers.Factory(
        creator=create_sa_engine,
        cache_settings=providers.CacheSettings(finalizer=close_sa_engine),
    )
    session = providers.Factory(
        scope=Scope.REQUEST,
        creator=create_session,
        cache_settings=providers.CacheSettings(finalizer=close_session),
    )
    permissions_service = providers.Factory(
        scope=Scope.REQUEST,
        creator=PermissionsService,
        kwargs={
            "session": session,
            "auto_commit": True,
        },
    )
    password_service = providers.Factory(
        creator=PasswordService,
    )
    roles_service = providers.Factory(
        scope=Scope.REQUEST,
        creator=RolesService,
        kwargs={
            "session": session,
            "auto_commit": True,
        },
    )
    password_policy = providers.Factory(
        scope=Scope.REQUEST,
        creator=PasswordPolicy,
        kwargs={"settings": PasswordPolicySettings()},
    )
    users_service = providers.Factory(
        scope=Scope.REQUEST,
        creator=UsersService,
        kwargs={
            "auto_commit": True,
            "session": session,
            "roles_service": roles_service,
            "password_service": password_service,
            "password_policy": password_policy,
        },
    )
    logs_service = providers.Factory(
        scope=Scope.REQUEST,
        creator=LogsService,
        kwargs={"auto_commit": False, "session": session},
    )
    clock = providers.Factory(
        creator=Clock,
    )
    jwt_service = providers.Factory(
        creator=JwtService,
        kwargs={
            "settings": settings,
            "clock": clock,
        },
    )
    token_hasher = providers.Factory(
        creator=TokenHasher,
    )

    refresh_tokens_service = providers.Factory(
        scope=Scope.REQUEST,
        creator=RefreshTokensService,
        kwargs={
            "session": session,
            "auto_commit": True,
            "clock": clock,
            "token_hasher": token_hasher,
        },
    )
    auth_service = providers.Factory(
        scope=Scope.REQUEST,
        creator=AuthService,
        kwargs={
            "users_service": users_service,
            "refresh_tokens_service": refresh_tokens_service,
            "password_service": password_service,
            "jwt_service": jwt_service,
        },
    )
    storage_service = providers.Factory(
        creator=LocalStorageService,
        kwargs={
            "media_root": settings.media_root,
            "media_url": settings.media_url,
        },
    )
    warehouses_service = providers.Factory(
        scope=Scope.REQUEST,
        creator=WarehousesService,
        kwargs={
            "session": session,
            "auto_commit": False,
            "logs_service": logs_service,
        }
    )
    outbox_service = providers.Factory(
        scope=Scope.REQUEST,
        creator=OutboxService,
        kwargs={
            "session": session,
            "auto_commit": False,
        }
    )
    products_service = providers.Factory(
        scope=Scope.REQUEST,
        creator=ProductsService,
        kwargs={
            "session": session,
            "auto_commit": False,
            "logs_service": logs_service,
            "outbox_service": outbox_service,
        }
    )
    inventories_service = providers.Factory(
        scope=Scope.REQUEST,
        creator=InventoriesService,
        kwargs={
            "session": session,
            "auto_commit": False,
        }
    )

    stock_movements_service = providers.Factory(
        scope=Scope.REQUEST,
        creator=StockMovementsService,
        kwargs={
            "session": session,
            "auto_commit": False,
            "warehouses_service": warehouses_service,
            "inventories_service": inventories_service,
            "products_service": products_service,
            "logs_service": logs_service,
            # "event_bus": event_bus,
            "outbox_service": outbox_service,
        }
    )

    stock_notification_service = providers.Factory(
        scope=Scope.REQUEST,
        creator=StockNotificationService,
        kwargs={
            "products_service": products_service,
            "warehouses_service": warehouses_service,
        },
    )
    product_notification_service = providers.Factory(
        scope=Scope.REQUEST,
        creator=ProductNotificationService,
        kwargs={
            "products_service": products_service,
        }
    )
    processed_events_service = providers.Factory(
        scope=Scope.REQUEST,
        creator=ProcessedEventsService,
        kwargs={
            "session": session,
            "auto_commit": False,
        }
    )
    idempotency_service = providers.Factory(
        scope=Scope.REQUEST,
        creator=IdempotencyService,
        kwargs={
            "processed_events": processed_events_service,
            "session": session,
        },
    )
    stock_movement_recorded_handler = providers.Factory(
        scope=Scope.REQUEST,
        creator=StockMovementRecordedHandler,
        kwargs={
            "stock_notification_service": stock_notification_service,
            "idempotency_service": idempotency_service,
        },
    )
    new_product_recorded_handler = providers.Factory(
        scope=Scope.REQUEST,
        creator=NewProductRecordedHandler,
        kwargs={
            "product_notification_service": product_notification_service,
            "idempotency_service": idempotency_service,
        }
    )