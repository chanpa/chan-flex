import os
from fastapi import FastAPI
from fastapi.middleware.trustedhost import TrustedHostMiddleware


def register_middleware(app: FastAPI):
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=_get_allowed_hosts())
    

def _get_allowed_hosts():
    env = os.getenv("ENV", "dev")
    if env == "prod":
        return ["flex.chanpalizer.com"]
    else:
        return ["*"]
