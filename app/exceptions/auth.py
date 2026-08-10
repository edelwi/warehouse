from __future__ import annotations

from http import HTTPStatus

from app.exceptions.base import ApplicationError


# ============================================================================
# JWT (internal)
# ============================================================================

class JwtError(ApplicationError):
    """Base JWT exception."""
    status_code = HTTPStatus.UNAUTHORIZED
    detail = "Invalid token"

class InvalidTokenError(JwtError):
    """Token is invalid."""
    detail = "Invalid token"


class ExpiredTokenError(JwtError):
    """Token has expired."""
    detail = "Token has expired"

class InvalidTokenTypeError(JwtError):
    """Unexpected token type."""
    detail = "Invalid token type"


# ============================================================================
# Authentication
# ============================================================================

class AuthError(ApplicationError):
    status_code = HTTPStatus.UNAUTHORIZED
    detail = "Authentication failed"


class InvalidCredentials(AuthError):
    detail = "Invalid email or password"


class InvalidToken(AuthError):
    detail = "Invalid token"


class RefreshTokenNotFound(AuthError):
    detail = "Refresh token not found"


class RefreshTokenRevoked(AuthError):
    detail = "Refresh token has been revoked"


class RefreshTokenExpired(AuthError):
    detail = "Refresh token has expired"


class InvalidRefreshToken(AuthError):
    detail = "Invalid refresh token"


class UserInactive(ApplicationError):
    status_code = HTTPStatus.FORBIDDEN
    detail = "User account is inactive"


class UserNotVerified(ApplicationError):
    status_code = HTTPStatus.FORBIDDEN
    detail = "User account is not verified"

class MCPAuthenticationError(AuthError):
    ...
