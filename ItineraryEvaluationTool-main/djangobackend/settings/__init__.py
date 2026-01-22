import os
from typing import Optional


def get_secret(secret_id: str, default: Optional[str] = None) -> str:
    return os.environ.get(secret_id, default)


def is_production() -> bool:
    return get_secret("ENV") == "production"


if is_production():
    from .production import *
else:
    from .local import *
