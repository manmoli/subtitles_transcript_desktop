from __future__ import annotations

import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from . import __version__
from .api import routes_diagnostics, routes_export, routes_health, routes_jobs, routes_subtitles
from .config import load_config
from .jobs.job_manager import JobManager
from .logging_config import configure_logging


config = load_config()
log_file = configure_logging(config.logs_dir)
logger = logging.getLogger(__name__)
job_manager = JobManager(config)


def create_app() -> FastAPI:
    app = FastAPI(title="SubtitleGen2 Backend", version=__version__)
    app.state.config = config
    app.state.job_manager = job_manager
    app.state.log_file = log_file

    app.add_middleware(
        CORSMiddleware,
        allow_origins=["http://localhost:5173", "http://127.0.0.1:5173", "app://subtitlegen2"],
        allow_credentials=False,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(routes_health.router)
    app.include_router(routes_jobs.router)
    app.include_router(routes_subtitles.router)
    app.include_router(routes_export.router)
    app.include_router(routes_diagnostics.router)

    @app.on_event("startup")
    async def on_startup() -> None:
        logger.info("app_start version=%s log_file=%s", __version__, log_file)

    @app.on_event("shutdown")
    async def on_shutdown() -> None:
        logger.info("app_shutdown")
        job_manager.shutdown()

    return app


app = create_app()


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("subtitlegen.main:app", host=config.host, port=config.port, reload=False)

