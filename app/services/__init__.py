from contextlib import asynccontextmanager
from dataclasses import dataclass
from decimal import Decimal

from .permission import PermissionsService
from .role import RolesService
from .user import UsersService
from .log import LogsService
from .password import PasswordService
from .password_policy import PasswordPolicy
from .jwt import JwtService
from .clock import Clock
from .token_hasher import TokenHasher
from .refresh_token import RefreshTokensService
from .auth import AuthService


DECIMAL_ZERO = Decimal("0")

# @asynccontextmanager
# async def transactional(session):
#     if session.in_transaction():
#         yield
#     else:
#         async with session.begin():
#             yield

@dataclass(slots=True)
class StoredObject:
    object_path: str
    size: int
    sha256: str