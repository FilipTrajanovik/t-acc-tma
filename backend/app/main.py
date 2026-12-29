from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.interfaces.api.v1 import admin, auth, invites, me, owner, shop, telegram_webhook
from app.settings import settings


def create_app() -> FastAPI:
    app = FastAPI(title="MY ACCOUNT API")

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_allow_origins,
        allow_credentials=False,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(auth.router, prefix="/api/v1")
    app.include_router(invites.router, prefix="/api/v1")
    app.include_router(me.router, prefix="/api/v1")
    app.include_router(admin.router, prefix="/api/v1")
    app.include_router(owner.router, prefix="/api/v1")
    app.include_router(shop.router, prefix="/api/v1")
    app.include_router(telegram_webhook.router, prefix="/api/v1")

    return app


app = create_app()
