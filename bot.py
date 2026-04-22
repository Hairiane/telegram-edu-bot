import logging
import os
from typing import Final

from dotenv import load_dotenv
from telegram import InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardMarkup, Update
from telegram.ext import (
    Application,
    CallbackQueryHandler,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

load_dotenv()

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

BOT_TOKEN: Final[str | None] = "8795160764:AAF5UrSsLG5_HRm4aIPGuU90nBGHTi4C2Y0"
BOT_USERNAME: Final[str] = "Estixz_bot"

PHOTO_URL: Final[str] = "https://picsum.photos/seed/telegram-edu-bot/900/600"
VIDEO_URL: Final[str] = "https://samplelib.com/lib/preview/mp4/sample-5s.mp4"

# Ключевые слова, на которые бот реагирует: помощь, автор, фото
KEYWORDS: Final[dict[str, str]] = {
    "помощь": "show_help",
    "автор": "show_authors",
    "фото": "show_media",
}

MENU_KEYBOARD = ReplyKeyboardMarkup(
    [
        ["О боте", "Медиа"],
        ["Авторы", "Ключевые слова"],
        ["Помощь"],
    ],
    resize_keyboard=True,
)

INLINE_MENU = InlineKeyboardMarkup(
    [
        [InlineKeyboardButton("О боте", callback_data="about")],
        [InlineKeyboardButton("Показать медиа", callback_data="media")],
        [InlineKeyboardButton("Авторы", callback_data="authors")],
        [InlineKeyboardButton("Ключевые слова", callback_data="keywords")],
    ]
)


async def reply_text(update: Update, text: str, **kwargs) -> None:
    if update.message is not None:
        await update.message.reply_text(text, **kwargs)
        return

    if update.callback_query is not None and update.callback_query.message is not None:
        await update.callback_query.message.reply_text(text, **kwargs)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    text = (
        "Привет. Это учебный Telegram-бот на Python.\n\n"
        "Что умеет бот:\n"
        "1. Показывает информацию о проекте.\n"
        "2. Отправляет фото и видео.\n"
        "3. Реагирует на ключевые слова.\n"
        "4. Показывает сведения об авторе-разработчике.\n"
        "5. Позволяет управлять сценариями через кнопки."
    )
    await reply_text(update, text, reply_markup=MENU_KEYBOARD)
    await reply_text(
        update,
        "Выберите действие через меню или inline-кнопки ниже.",
        reply_markup=INLINE_MENU,
    )


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await reply_text(
        update,
        "Доступные команды:\n"
        "/start - запуск бота\n"
        "/help - помощь\n"
        "/authors - авторы проекта\n"
        "/media - получить фото и видео\n\n"
        "Ключевые слова: помощь, автор, фото"
    )


async def show_about(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await reply_text(
        update,
        "Этот бот сделан как учебный проект на Python с библиотекой python-telegram-bot.\n"
        f"Ссылка на бота после настройки username: https://t.me/{BOT_USERNAME}"
    )


async def show_authors(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await reply_text(
        update,
        "Авторы-разработчики:\n"
        "Максим Шакиров"
    )


async def show_keywords(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await reply_text(
        update,
        "Ключевые слова, на которые реагирует бот:\n"
        "- помощь\n"
        "- автор\n"
        "- фото"
    )


async def show_media(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat = update.effective_chat
    if chat is None:
        return

    await context.bot.send_photo(
        chat_id=chat.id,
        photo=PHOTO_URL,
        caption="Пример изображения, которое отправляет бот.",
    )
    await context.bot.send_video(
        chat_id=chat.id,
        video=VIDEO_URL,
        caption="Пример короткого видео от бота.",
    )


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    print(update.message)
    if update.message is None or update.message.text is None:
        return

    incoming_text = update.message.text.lower().strip()

    if incoming_text in {"о боте", "about"}:
        await show_about(update, context)
        return

    if incoming_text in {"медиа", "media", "фото"}:
        await show_media(update, context)
        return

    if incoming_text in {"авторы", "author", "автор"}:
        await show_authors(update, context)
        return

    if incoming_text in {"ключевые слова", "keywords"}:
        await show_keywords(update, context)
        return

    if incoming_text in {"помощь", "help"}:
        await help_command(update, context)
        return

    await reply_text(
        update,
        "Я пока не знаю такой команды. Нажмите кнопку меню или используйте ключевые слова: помощь, автор, фото."
    )


async def handle_callback(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    if query is None:
        return

    await query.answer()
    data = query.data

    if data == "about":
        await query.message.reply_text("Открываю информацию о боте.")
        await show_about(update, context)
        return

    if data == "media":
        await query.message.reply_text("Отправляю медиа.")
        await show_media(update, context)
        return

    if data == "authors":
        await query.message.reply_text("Показываю авторов.")
        await show_authors(update, context)
        return

    if data == "keywords":
        await query.message.reply_text("Показываю ключевые слова.")
        await show_keywords(update, context)


def validate_environment() -> None:
    if not BOT_TOKEN:
        raise RuntimeError(
            "BOT_TOKEN is not set. Create a .env file based on .env.example and provide your bot token."
        )


def main() -> None:
    validate_environment()

    print(BOT_TOKEN)  # Вывод токена для проверки загрузки из .env
    print(BOT_USERNAME)  # Вывод токена для проверки загрузки из .env

    application = Application.builder().token(BOT_TOKEN).build()

    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("authors", show_authors))
    application.add_handler(CommandHandler("media", show_media))
    application.add_handler(CallbackQueryHandler(handle_callback))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))

    logger.info("Bot started")
    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
