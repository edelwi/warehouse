class WHBaseException(Exception):
    pass

class RoleNotFound(WHBaseException):
    pass

class UserAlreadyExists(WHBaseException):
    pass


class PermissionNotFound(WHBaseException):
    pass
