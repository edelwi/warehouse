import modern_di

from app import ioc


def build_container() -> modern_di.Container:
    return modern_di.Container(
        groups=[ioc.Dependencies],
        validate=True
    )
