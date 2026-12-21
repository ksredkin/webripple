from maxapi.dispatcher import Router
from maxapi.types import BotStarted, InputMedia

from src.bot.texts import START_TEXT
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

    await event.bot.send_message(
        user_id=event.user.user_id,
        text=START_TEXT,
        attachments=[InputMedia(path="src/bot/img/bot.png")],  # type: ignore
    )
