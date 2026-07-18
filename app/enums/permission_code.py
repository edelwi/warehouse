from enum import StrEnum


class PermissionCode(StrEnum):
    USERS_READ = "users:read"
    USERS_CREATE = "users:create"
    USERS_UPDATE = "users:update"
    USERS_DELETE = "users:delete"

    ROLES_READ = "roles:read"
    ROLES_CREATE = "roles:create"
    ROLES_UPDATE = "roles:update"
    ROLES_DELETE = "roles:delete"

    PERMISSIONS_READ = "permissions:read"
    PERMISSIONS_UPDATE = "permissions:update"
    PERMISSIONS_DELETE = "permissions:delete"
    PERMISSIONS_CREATE = "permissions:create"
    
    LOGS_READ = "logs:read"
    LOGS_DELETE = "logs:delete"

    WAREHOUSES_READ = "warehouses:read"
    WAREHOUSES_CREATE = "warehouses:create"
    WAREHOUSES_UPDATE = "warehouses:update"
    WAREHOUSES_DELETE = "warehouses:delete"

    PRODUCTS_READ = "products:read"
    PRODUCTS_CREATE = "products:create"
    PRODUCTS_UPDATE = "products:update"
    PRODUCTS_DELETE = "products:delete"

    STOCK_MOVEMENTS_READ = "stock-movements:read"
    STOCK_MOVEMENTS_CREATE = "stock-movements:create"
    STOCK_MOVEMENTS_UPDATE = "stock-movements:update"
    STOCK_MOVEMENTS_DELETE = "stock-movements:delete"
    STOCK_MOVEMENTS_ISSUE = "stock-movements:issue"
    STOCK_MOVEMENTS_RECEIPT = "stock-movements:receipt"

    INVENTORIES_READ = "inventories:read"

USER_READ_PERMISSIONS = [
    PermissionCode.USERS_READ,
    PermissionCode.ROLES_READ,
    PermissionCode.PERMISSIONS_READ,
]

USER_WRITE_PERMISSIONS = [
    PermissionCode.USERS_READ,
    PermissionCode.USERS_CREATE,
    PermissionCode.USERS_UPDATE,
    PermissionCode.USERS_DELETE,
    PermissionCode.ROLES_READ,
    PermissionCode.ROLES_CREATE,
    PermissionCode.ROLES_UPDATE,
    PermissionCode.ROLES_DELETE,
    PermissionCode.PERMISSIONS_READ,
    PermissionCode.PERMISSIONS_CREATE,
    PermissionCode.PERMISSIONS_UPDATE,
    PermissionCode.PERMISSIONS_DELETE,
]
ROLE_READ_PERMISSIONS = [
    PermissionCode.ROLES_READ,
]

ROLE_WRITE_PERMISSIONS = [
    PermissionCode.ROLES_READ,
    PermissionCode.ROLES_CREATE,
    PermissionCode.ROLES_UPDATE,
    PermissionCode.PERMISSIONS_DELETE,
    PermissionCode.PERMISSIONS_CREATE,
]

PERMISSION_READ_PERMISSIONS = [
    PermissionCode.PERMISSIONS_READ,
]

PERMISSION_WRITE_PERMISSIONS = [
    PermissionCode.PERMISSIONS_READ,
    PermissionCode.PERMISSIONS_UPDATE,
    PermissionCode.PERMISSIONS_CREATE,
    PermissionCode.PERMISSIONS_DELETE,
]
LOG_READ_PERMISSIONS = [
    PermissionCode.LOGS_READ,
]

ADMIN_PERMISSIONS = list(PermissionCode)