import modern_di

def build_container() -> modern_di.Container:
    from app import ioc

    return modern_di.Container(
        groups=[ioc.Dependencies],
        validate=True
    )
