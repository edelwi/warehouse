import logging

from pwdlib import PasswordHash
from pwdlib.exceptions import UnknownHashError

logger = logging.getLogger(__name__)

class PasswordService:

    def __init__(self) -> None:
        self._hasher = PasswordHash.recommended()

    def hash(
        self,
        password: str,
    ) -> str:
        return self._hasher.hash(password)

    def verify(
        self,
        password: str,
        password_hash: str,
    ) -> bool:
        try:
            return self._hasher.verify(
                password,
                password_hash,
            )
        except UnknownHashError:
            logger.warning("Unknown password hash format")
            return False

    def needs_rehash(
        self,
        password_hash: str,
    ) -> bool:
        return self._hasher.needs_rehash(
            password_hash,
        )
