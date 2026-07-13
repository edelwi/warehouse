from app.enums.permission_code import PermissionCode
from app.enums.role_code import RoleCode

ROLES = {
    RoleCode.ADMIN: {
        "name": "Administrator",
        "permissions": list(PermissionCode),
    },
    RoleCode.OPERATOR: {
        "name": "Operator",
        "permissions": [
            PermissionCode.USERS_READ,
            PermissionCode.ROLES_READ,
            PermissionCode.PERMISSIONS_READ,
        ],
    },
}