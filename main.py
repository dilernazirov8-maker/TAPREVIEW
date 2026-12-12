
import asyncio
import os

from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton

TOKEN = os.getenv("BOT_TOKEN")

bot = Bot(token=TOKEN)
dp = Dispatcher()

menu = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="🛍 Каталог NFC-карт")],
        [KeyboardButton(text="📦 Мои заказы")],
        [KeyboardButton(text="⭐ Отзывы")],
        [KeyboardButton(text="💬 Поддержка")]
    ],
    resize_keyboard=True
)


@dp.message(CommandStart())
async def start(message: Message):
    await message.answer(
        "✨ Добро пожаловать в TAPREVIEW!\n\n"
        "NFC-карты для вашего бизнеса.\n"
        "Выберите нужный раздел:",
        reply_markup=menu
    )


@dp.message(F.text == "🛍 Каталог NFC-карт")
async def catalog(message: Message):
    await message.answer(
        "🛍 КАТАЛОГ TAPREVIEW\n\n"
        "Выберите NFC-карты для вашего бизнеса.\n\n"
        "Для заказа напишите в поддержку."
    )


@dp.message(F.text == "📦 Мои заказы")
async def orders(message: Message):
    await message.answer(
        "📦 МОИ ЗАКАЗЫ\n\n"
        "Пока у вас нет оформленных заказов."
    )


@dp.message(F.text == "⭐ Отзывы")
async def reviews(message: Message):
    await message.answer(
        "⭐ ОТЗЫВЫ TAPREVIEW\n\n"
        "Здесь скоро появятся отзывы наших клиентов."
    )


@dp.message(F.text == "💬 Поддержка")
async def support(message: Message):
    await message.answer(
        "💬 Поддержка TAPREVIEW\n\n"
        "Напишите ваш вопрос."
    )


async def main():
    if not TOKEN:
        raise RuntimeError("Не задан BOT_TOKEN")

    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
