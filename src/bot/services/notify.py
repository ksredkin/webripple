import asyncio

from maxapi import Bot

from src.backend.repositories.outbox import OutboxRepository
from src.backend.repositories.user import UserRepository
from src.common.db.connection import get_session
from src.common.enums import OutboxStatus


class NotifyService:
    def __init__(self, bot: Bot) -> None:
        self.bot = bot

    async def start(self) -> None:
        while True:
            async with get_session() as session:
                outbox_repository = OutboxRepository(session)
                user_repo = UserRepository(session)
                pending_outboxes = await outbox_repository.get_pending()

                for outbox in pending_outboxes:
                    user = await user_repo.get(outbox.user_id)

                    if user:
                        text = f"""🌊 **WebRipple**

🔔 Обнаружено изменение!

**Монитор:** `{outbox.payload.get("name", "Ошибка")}`
**Сайт:** {outbox.payload.get("source_url", "Ошибка")}"""

                        await self.bot.send_message(
                            user_id=user.max_id, text=text, disable_link_preview=True
                        )
                        await outbox_repository.update(
                            outbox.id, new_status=OutboxStatus.SENT
                        )

            await asyncio.sleep(60)
