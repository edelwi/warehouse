from fastapi import Depends, HTTPException

from app.auth.current_user import CurrentUser
from app.auth.dependencies import get_current_user
from fastapi import status


from abc import ABC, abstractmethod

from app.enums.permission_code import PermissionCode


class PermissionRequirement(ABC):

    async def __call__(
        self,
        current_user: CurrentUser = Depends(get_current_user),
    ) -> CurrentUser:
        if not self.check(current_user.permissions):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Permission denied",
            )

        return current_user

    @abstractmethod
    def check(
        self,
        permissions: frozenset[str],
    ) -> bool:
        raise NotImplementedError


class RequirePermission(PermissionRequirement):

    def __init__(
        self,
        permission: PermissionCode,
    ) -> None:
        self.permission = permission

    def check(
        self,
        permissions: frozenset[str],
    ) -> bool:
        return self.permission in permissions


class RequireAnyPermission(PermissionRequirement):

    def __init__(
        self,
        *permissions: PermissionCode,
    ) -> None:
        self.permissions = frozenset(permissions)

    def check(
        self,
        permissions: frozenset[str],
    ) -> bool:
        return bool(self.permissions & permissions)


class RequireAllPermissions(PermissionRequirement):

    def __init__(
        self,
        *permissions: PermissionCode,
    ) -> None:
        self.permissions = frozenset(permissions)

    def check(
        self,
        permissions: frozenset[str],
    ) -> bool:
        return self.permissions <= permissions
