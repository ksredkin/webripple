from fastapi import Request
from fastapi.responses import JSONResponse

from src.common.core.exceptions import WebRippleError


async def handle_webripple_error(request: Request, exc: Exception) -> JSONResponse:
    assert isinstance(exc, WebRippleError)
    return JSONResponse(content={"error": str(exc)}, status_code=exc.status_code)
