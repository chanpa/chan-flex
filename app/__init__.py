import os


def is_prod() -> bool:
    return os.getenv("ENV", "dev") == "production"

