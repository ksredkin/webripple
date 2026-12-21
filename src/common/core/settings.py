from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    max_token: str | None = None

    api_port: int | None = None

    taskiq_workers: int = 1
    taskiq_max_async_tasks: int = 10

    db_host: str | None = None
    db_port: str | None = None
    db_name: str | None = None
    db_user: str | None = None
    db_password: str | None = None

    redis_host: str | None = None
    redis_port: int | None = None


settings = Settings()
