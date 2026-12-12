
import os
import hmac
from aiohttp import web

from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command
from aiogram.types import (
    Message,
    Update,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
    CallbackQuery,
)

BOT_TOKEN = os.getenv("BOT_TOKEN")
HOST = os.getenv("RENDER_EXTERNAL_HOSTNAME")
WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET")

if not BOT_TOKEN:
    raise RuntimeError("BOT_TOKEN is missing")

if not HOST:
    raise RuntimeError("RENDER_EXTERNAL_HOSTNAME is missing")

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()


def main_menu():
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(
                text="🌐 Купить VPN",
                callback_data="plans"
            )
        ],
        [
            InlineKeyboardButton(
                text="👤 Мой аккаунт",
                callback_data="account"
            ),
            InlineKeyboardButton(
                text="📦 Мои подключения",
                callback_data="configs"
            )
        ],
        [
            InlineKeyboardButton(
                text="🎁 Пригласить друга",
                callback_data="invite"
            )
        ],
        [
            InlineKeyboardButton(
                text="💬 Поддержка",
                callback_data="support"
            )
        ]
    ])


def back_menu():
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(
                text="⬅️ Главное меню",
                callback_data="home"
            )
        ]
    ])


@dp.message(Command("start"))
async def start(message: Message):
    await message.answer(
        "🌐 WEXUS VPN\n\n"
        "Добро пожаловать!\n"
        "Управляй подписками и подключениями "
        "в одном месте.\n\n"
        "Выбери нужный раздел:",
        reply_markup=main_menu()
    )


@dp.message(Command("plans"))
async def plans_command(message: Message):
    await show_plans(message)


async def show_plans(target):
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(
                text="1 месяц",
                callback_data="plan_1"
            )
        ],
        [
            InlineKeyboardButton(
                text="3 месяца",
                callback_data="plan_3"
            )
        ],
        [
            InlineKeyboardButton(
                text="6 месяцев",
                callback_data="plan_6"
            )
        ],
        [
            InlineKeyboardButton(
                text="⬅️ Назад",
                callback_data="home"
            )
        ]
    ])

    await target.answer(
        "🌐 ТАРИФЫ WEXUS VPN\n\n"
        "Выбери интересующий срок подписки.\n\n"
        "Сейчас тарифы демонстрационные. "
        "Продажа и выдача доступа пока не подключены.",
        reply_markup=keyboard
    )


@dp.callback_query(F.data == "plans")
async def plans_callback(callback: CallbackQuery):
    await callback.answer()
    await callback.message.edit_text(
        "🌐 ТАРИФЫ WEXUS VPN\n\n"
        "Выбери срок подписки:",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(
                text="1 месяц",
                callback_data="plan_1"
            )],
            [InlineKeyboardButton(
                text="3 месяца",
                callback_data="plan_3"
            )],
            [InlineKeyboardButton(
                text="6 месяцев",
                callback_data="plan_6"
            )],
            [InlineKeyboardButton(
                text="⬅️ Назад",
                callback_data="home"
            )]
        ])
    )


@dp.callback_query(F.data.startswith("plan_"))
async def plan_selected(callback: CallbackQuery):
    await callback.answer()
    await callback.message.edit_text(
        "📦 Этот тариф пока находится в разработке.\n\n"
        "Мы подключим реальные подписки после настройки "
        "собственной VPN-инфраструктуры.",
        reply_markup=back_menu()
    )


@dp.callback_query(F.data == "account")
async def account(callback: CallbackQuery):
    await callback.answer()
    await callback.message.edit_text(
        "👤 МОЙ АККАУНТ\n\n"
        f"Ваш Telegram ID: {callback.from_user.id}\n"
        "Статус: тестовый аккаунт\n"
        "Подписка: отсутствует",
        reply_markup=back_menu()
    )


@dp.callback_query(F.data == "configs")
async def configs(callback: CallbackQuery):
    await callback.answer()
    await callback.message.edit_text(
        "📦 МОИ ПОДКЛЮЧЕНИЯ\n\n"
        "У вас пока нет активных VPN-подключений.\n"
        "Этот раздел заработает после настройки сервера.",
        reply_markup=back_menu()
    )


@dp.callback_query(F.data == "invite")
async def invite(callback: CallbackQuery):
    await callback.answer()
    await callback.message.edit_text(
        "🎁 ПРИГЛАСИТЬ ДРУГА\n\n"
        "Реферальная программа скоро появится.",
        reply_markup=back_menu()
    )


@dp.callback_query(F.data == "support")
async def support(callback: CallbackQuery):
    await callback.answer()
    await callback.message.edit_text(
        "💬 ПОДДЕРЖКА WEXUS VPN\n\n"
        "Если у тебя есть вопросы, напиши администратору сервиса.",
        reply_markup=back_menu()
    )


@dp.callback_query(F.data == "home")
async def home(callback: CallbackQuery):
    await callback.answer()
    await callback.message.edit_text(
        "🌐 WEXUS VPN\n\n"
        "Выбери нужный раздел:",
        reply_markup=main_menu()
    )


async def handle_webhook(request):
    if WEBHOOK_SECRET:
        received = request.headers.get(
            "X-Telegram-Bot-Api-Secret-Token", ""
        )
        if not hmac.compare_digest(received, WEBHOOK_SECRET):
            return web.Response(status=403)

    data = await request.json()
    update = Update.model_validate(data, context={"bot": bot})
    await dp.feed_update(bot, update)
    return web.Response(text="OK")


async def on_startup(app):
    await bot.set_webhook(
        url=f"https://{HOST}/webhook",
        secret_token=WEBHOOK_SECRET or None
    )


async def on_shutdown(app):
    await bot.session.close()


app = web.Application()
app.router.add_post("/webhook", handle_webhook)
app.router.add_get("/", lambda request: web.Response(
    text="WEXUS VPN bot is running"
))
app.on_startup.append(on_startup)
app.on_shutdown.append(on_shutdown)


if __name__ == "__main__":
    web.run_app(
        app,
        host="0.0.0.0",
        port=int(os.getenv("PORT", 10000))
    )

