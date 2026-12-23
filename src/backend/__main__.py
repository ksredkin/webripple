import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from src.backend.exception_handlers import handle_webripple_error
from src.backend.routers.monitor import monitor_router
from src.backend.routers.rule import rule_router
from src.common.core.exceptions import WebRippleError
from src.common.core.settings import settings

origins = [
    "http://localhost:5173",
    "https://webripple.ksredkin.ru",
]


def create_app() -> FastAPI:
    app = FastAPI(debug=True)
    app.add_exception_handler(WebRippleError, handle_webripple_error)
    app.include_router(monitor_router)
    app.include_router(rule_router)
    return app


def main() -> None:
    app = create_app()

    app.add_middleware(
        CORSMiddleware,
        allow_origins=origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    if not settings.api_port:
        raise ValueError("API_PORT не установлен в .env!")

    uvicorn.run(app=app, host="0.0.0.0", port=settings.api_port)


if __name__ == "__main__":
    main()
