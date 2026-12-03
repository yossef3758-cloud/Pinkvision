"""FastAPI application entry point for PinkVision Multimedia Studio."""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from .config import API_PREFIX, APP_TITLE, APP_VERSION, FRONTEND_DIR
from .routers import (
    assets,
    color_models,
    dct,
    histogram,
    image_basics,
    oop,
    pinkvision,
    quantization,
    sound,
    wavelet,
)
from .utils.image_store import image_store


@asynccontextmanager
async def lifespan(_: FastAPI):
    """Ensure sample image presets are generated/cached on startup."""
    image_store.ensure_samples()
    yield


def create_app() -> FastAPI:
    app = FastAPI(title=APP_TITLE, version=APP_VERSION, lifespan=lifespan)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=False,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.get(f"{API_PREFIX}/health", tags=["Health"])
    def health_check() -> dict:
        return {"status": "ok", "version": APP_VERSION}

    for router in (
        assets.router,
        oop.router,
        sound.router,
        image_basics.router,
        histogram.router,
        color_models.router,
        quantization.router,
        dct.router,
        wavelet.router,
        pinkvision.router,
    ):
        app.include_router(router, prefix=API_PREFIX)

    if FRONTEND_DIR.exists():
        app.mount("/assets", StaticFiles(directory=FRONTEND_DIR / "assets"), name="assets")
        app.mount("/css", StaticFiles(directory=FRONTEND_DIR / "css"), name="css")
        app.mount("/js", StaticFiles(directory=FRONTEND_DIR / "js"), name="js")

        @app.get("/", include_in_schema=False)
        def serve_index():
            return FileResponse(FRONTEND_DIR / "index.html")

    return app


app = create_app()
