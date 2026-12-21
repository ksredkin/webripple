import asyncio

from maxapi import Bot
from maxapi.dispatcher import Dispatcher
from maxapi.enums import ParseMode

from src.bot.routers.command import command_router
from src.bot.services.notify import NotifyService
from src.common.core.settings import settings
from src.common.utils.logger import Logger

logger = Logger(__name__)


async def main() -> None:
    logger.info("Запуск бота...")
    bot = Bot(token=settings.max_token, parse_mode=ParseMode.MARKDOWN)
    dp = Dispatcher()

    dp.include_routers(command_router)

    notify_service = NotifyService(bot)

    logger.info("Начата работа бота")
    await asyncio.gather(dp.start_polling(bot), notify_service.start())


if __name__ == "__main__":
    asyncio.run(main())
