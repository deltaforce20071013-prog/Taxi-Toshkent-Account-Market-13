import os
import logging
from aiogram import Bot, Dispatcher
from aiogram.filters import CommandStart
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton, WebAppInfo
from aiogram import Router

TOKEN = os.getenv("BOT_TOKEN", "")
MINI_APP_URL = os.getenv("MINI_APP_URL", "")

if not TOKEN:
    raise RuntimeError("BOT_TOKEN environment variable is required.")
if not MINI_APP_URL.startswith("https://"):
    raise RuntimeError("MINI_APP_URL must be a public HTTPS URL.")

logging.basicConfig(level=logging.INFO)
router = Router()

@router.message(CommandStart())
async def start(message: Message):
    keyboard = ReplyKeyboardMarkup(
        keyboard=[[
            KeyboardButton(
                text="🚕 Marketni ochish",
                web_app=WebAppInfo(url=MINI_APP_URL)
            )
        ]],
        resize_keyboard=True
    )
    await message.answer(
        "Taxi Toshkent Marketga xush kelibsiz!\n"
        "E’lonlarni ko‘rish uchun pastdagi tugmani bosing.",
        reply_markup=keyboard
    )

async def main():
    bot = Bot(TOKEN)
    dp = Dispatcher()
    dp.include_router(router)
    await dp.start_polling(bot)

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())
