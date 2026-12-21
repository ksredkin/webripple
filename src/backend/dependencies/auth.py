import hashlib
import hmac
import json
import time
from typing import Annotated, Any
from urllib.parse import parse_qsl

from fastapi import Depends, Header, HTTPException

from src.backend.dependencies.database import get_user_repository
from src.backend.repositories.user import UserRepository
from src.common.core.settings import settings
from src.common.db.models import User


class InvalidMaxInitData(Exception):
    pass


def validate_max_init_data(
    init_data: str,
    bot_token: str,
    max_age: int = 3600,
) -> dict[str, Any]:
    if not init_data or len(init_data) > 16_384:
        raise InvalidMaxInitData

    try:
        pairs = parse_qsl(
            init_data,
            keep_blank_values=True,
            strict_parsing=True,
        )
    except ValueError as exc:
        raise InvalidMaxInitData from exc

    keys = [key for key, _ in pairs]

    if len(keys) != len(set(keys)):
        raise InvalidMaxInitData

    params = dict(pairs)

    received_hash = params.pop("hash", None)

    if not received_hash:
        raise InvalidMaxInitData

    data_check_string = "\n".join(
        f"{key}={value}" for key, value in sorted(params.items())
    )

    secret_key = hmac.new(
        key=b"WebAppData",
        msg=bot_token.encode("utf-8"),
        digestmod=hashlib.sha256,
    ).digest()

    expected_hash = hmac.new(
        key=secret_key,
        msg=data_check_string.encode("utf-8"),
        digestmod=hashlib.sha256,
    ).hexdigest()

    if not hmac.compare_digest(expected_hash, received_hash):
        raise InvalidMaxInitData

    try:
        auth_date = int(params["auth_date"])
        user = json.loads(params["user"])
    except (KeyError, ValueError, TypeError) as exc:
        raise InvalidMaxInitData from exc

    now = int(time.time())

    if auth_date > now + 60 or now - auth_date > max_age:
        raise InvalidMaxInitData

    if not isinstance(user, dict) or type(user.get("id")) is not int:
        raise InvalidMaxInitData

    return user


async def get_current_user(
    x_max_init_data: Annotated[str | None, Header()] = None,
    user_repository: UserRepository = Depends(get_user_repository),
) -> User:
    if not settings.max_token:
        raise HTTPException(status_code=500)

    if not x_max_init_data:
        raise HTTPException(
            status_code=401,
            detail="MAX authorization required",
        )

    try:
        max_user = validate_max_init_data(
            x_max_init_data,
            settings.max_token,
        )
    except InvalidMaxInitData:
        raise HTTPException(
            status_code=401,
            detail="Invalid MAX authorization",
        )

    user = await user_repository.get_or_create(max_id=max_user["id"])

    return user
