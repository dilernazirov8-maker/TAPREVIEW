
import os
from aiohttp import web

from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import (
    Message,
    Update,
    ReplyKeyboardMarkup,
    KeyboardButton
)

TOKEN = os.getenv("BOT_TOKEN")
HOST = os.getenv("RENDER_EXTERNAL_HOSTNAME")
SECRET = os.getenv("WEBHOOK_SECRET")

if not TOKEN or not HOST or not SECRET:
    raise RuntimeError("Не настроены переменные окружения")

bot = Bot(token=TOKEN)
dp = Dispatcher()

WEBHOOK_PATH = "/webhook"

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
        "Скоро здесь появятся наши NFC-карты."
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
        "Скоро здесь появятся отзывы клиентов."
    )


@dp.message(F.text == "💬 Поддержка")
async def support(message: Message):
    await message.answer(
        "💬 Поддержка TAPREVIEW\n\n"
        "Напишите ваш вопрос."
    )


async def handle_webhook(request):
    if request.headers.get(
        "X-Telegram-Bot-Api-Secret-Token"
    ) != SECRET:
        raise web.HTTPForbidden()

    data = await request.json()
    update = Update.model_validate(data, context={"bot": bot})
    await dp.feed_update(bot, update)

    return web.Response(text="OK")


async def on_startup(app):
    await bot.set_webhook(
        url=f"https://{HOST}{WEBHOOK_PATH}",
        secret_token=SECRET
    )


async def on_cleanup(app):
    await bot.delete_webhook()
    await bot.session.close()


app = web.Application()
app.router.add_post(WEBHOOK_PATH, handle_webhook)
app.router.add_get("/", lambda request: web.Response(text="TAPREVIEW is running"))
app.on_startup.append(on_startup)
app.on_cleanup.append(on_cleanup)


if __name__ == "__main__":
    web.run_app(
        app,
        host="0.0.0.0",
        port=int(os.getenv("PORT", 10000))
    )
