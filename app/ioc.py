from modern_di import Group, Scope, providers

from app.messaging.dlq_publisher import DeadLetterPublisher
from app.messaging.event_dispatcher import EventDispatcher
from app.messaging.kafka_event_bus import KafkaEventBus
from app.notifications.service import NotificationService
from app.publishers.outbox import OutboxPublisher
from app.repositories.role import RoleRepository
from app.resources.db import (
    close_sa_engine,
    close_session,
    create_sa_engine,
    create_session,
)
from app.resources.kafka import create_kafka_producer
from app.services import (
    RolesService,
    UsersService,
    LogsService,
    PasswordService,
    JwtService, TokenHasher, AuthService, PermissionsService,
)
from app.services.clock import Clock
from app.services.inventory import InventoriesService
from app.services.outbox import OutboxService
from app.services.password_policy import PasswordPolicy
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
    # kafka_producer = providers.Factory(
    #     creator=create_kafka_producer,
    #     cache=True,
    # )
    #
    # event_bus = providers.Factory(
    #     creator=KafkaEventBus,
    #     kwargs={
    #         "producer": kafka_producer,
    #     },
    #     cache=True,
    # )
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
    products_service = providers.Factory(
        scope=Scope.REQUEST,
        creator=ProductsService,
        kwargs={
            "session": session,
            "auto_commit": False,
            "logs_service": logs_service,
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
    outbox_service = providers.Factory(
        scope=Scope.REQUEST,
        creator=OutboxService,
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

    notification_service = providers.Factory(
        scope=Scope.REQUEST,
        creator=NotificationService,
        kwargs={
            "products_service": products_service,
            "warehouses_service": warehouses_service,
        },
    )

    # outbox_publisher = providers.Factory(
    #     scope=Scope.REQUEST,
    #     creator=OutboxPublisher,
    #     kwargs={
    #         "outbox_service": outbox_service,
    #         "event_bus": event_bus,
    #     }
    # )
    stock_movement_recorded_handler = providers.Factory(
        scope=Scope.REQUEST,
        creator=StockMovementRecordedHandler,
        kwargs={
            "notification_service": notification_service,
        },
    )

    # dead_letter_publisher = providers.Factory(
    #     creator=DeadLetterPublisher,
    #     kwargs={
    #         "event_bus": event_bus,
    #     },
    #     cache=True
    # )