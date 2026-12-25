from maxapi.dispatcher import Router
from maxapi.enums.attachment import AttachmentType
from maxapi.types import (
    AttachmentPayload,
    AttachmentUpload,
    BotStarted,
    InputMedia,
    PhotoAttachmentPayload,
)

from src.bot.texts import START_TEXT
from src.common.services.cache import CacheService
from src.common.utils.logger import Logger

command_router = Router()
logger = Logger(__name__)


@command_router.bot_started()
async def start(event: BotStarted) -> None:
    logger.info(f"Пользователь {event.user.user_id} запустил бота")

    if not event.bot:
        logger.error(
            f"Объект bot отсутствует в событии BotStarted (user_id={event.user.user_id})"
        )
        return

    cache_service = CacheService()

    cached_token = await cache_service.get_cached_image_token("start")

    if cached_token:
        await event.bot.send_message(
            user_id=event.user.user_id,
            text=START_TEXT,
            attachments=[  # type: ignore
                AttachmentUpload(
                    type=AttachmentType.IMAGE,  # type: ignore
                    payload=AttachmentPayload(token=cached_token),
                )
            ],
        )
    else:
        sent = await event.bot.send_message(
            user_id=event.user.user_id,
            text=START_TEXT,
            attachments=[InputMedia(path="src/bot/img/bot.png")],  # type: ignore
        )

        if (
            not sent
            or not sent.message
            or not sent.message.body
            or not sent.message.body.attachments
        ):
            return

        for attachment in sent.message.body.attachments:
            if attachment.type == "image":
                if isinstance(attachment.payload, PhotoAttachmentPayload):
                    await cache_service.cache_image_token(
                        "start", attachment.payload.token
                    )
