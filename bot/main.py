import asyncio
import logging
import os
import sys

from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup, Message, WebAppInfo

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

BOT_TOKEN = os.getenv("BOT_TOKEN", "")
MINI_APP_URL = os.getenv("MINI_APP_URL", "http://localhost:5173")


def main_keyboard() -> InlineKeyboardMarkup:
  return InlineKeyboardMarkup(
    inline_keyboard=[
      [
        InlineKeyboardButton(
          text="Open Instanalize",
          web_app=WebAppInfo(url=MINI_APP_URL),
        )
      ],
    ]
  )


async def cmd_start(message: Message) -> None:
  await message.answer(
    "👋 <b>Instanalize</b>\n\n"
    "Export your Instagram followers (official download), upload the .zip, and score usernames against your ideal audience.\n\n"
    "Tap the button below to open the app.",
    reply_markup=main_keyboard(),
    parse_mode="HTML",
  )


async def main() -> None:
  if not BOT_TOKEN:
    logger.error("Set BOT_TOKEN in environment")
    sys.exit(1)

  bot = Bot(token=BOT_TOKEN)
  dp = Dispatcher()
  dp.message.register(cmd_start, CommandStart())

  logger.info("Bot started. Mini App URL: %s", MINI_APP_URL)
  await dp.start_polling(bot)


if __name__ == "__main__":
  asyncio.run(main())
