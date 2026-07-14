import hashlib


class TokenHasher:

    @staticmethod
    def hash(token: str) -> str:
        return hashlib.sha256(
            token.encode("utf-8"),
        ).hexdigest()
