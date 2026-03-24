import logging
import os

from dotenv import load_dotenv
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder,
    CallbackQueryHandler,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)

load_dotenv()

TOKEN = os.getenv("BOT_TOKEN")
BOT_USERNAME = "ruslan_smart_help_bot"   # без @
ADMIN_CHAT_ID = os.getenv("ADMIN_CHAT_ID")


logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    chat_id = update.effective_chat.id
    user = update.effective_user

    if context.args and context.args[0] == "contact":
        context.user_data["waiting_for_message"] = True
        await update.message.reply_text(
            "Hello! You opened the contact flow.\n"
            "Please send your message, and I will forward it to the admin."
        )
        return

    keyboard = [
        [
            InlineKeyboardButton(
                "Contact Admin",
                url=f"https://t.me/{BOT_USERNAME}?start=contact"
            )
        ],
        [
            InlineKeyboardButton("Help", callback_data="help"),
            InlineKeyboardButton("About", callback_data="about"),
        ],
    ]

    reply_markup = InlineKeyboardMarkup(keyboard)

    await update.message.reply_text(
        "Hi! 👋 I'm your assistant bot.\n"
        "Choose an option below:\n\n"
        f"Your chat ID: {chat_id}\n"
        f"Your user ID: {user.id}\n"
        f"Your name: {user.full_name}\n"
        f"Your username: @{user.username if user.username else 'no_username'}",
        reply_markup=reply_markup,
    )

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        "Use /start to open the main menu.\n"
        "Use the Contact Admin button if you want to send a message."
    )


async def about_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    await update.message.reply_text(
        "This bot was built using Python and the Telegram Bot API.\n"
        "It demonstrates commands, inline buttons, deep links, and message forwarding."
    )


async def stop(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    context.user_data["waiting_for_message"] = False
    await update.message.reply_text(
        "Conversation stopped. Type /start to begin again."
    )


async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    query = update.callback_query
    await query.answer()

    if query.data == "help":
        await query.message.reply_text(
            "I can help you interact with features using buttons.\nMore features coming soon!"
        )
    elif query.data == "about":
        await query.message.reply_text(
            "This bot was built using Python and the Telegram Bot API.\n"
            "It demonstrates inline buttons and callback handling."
        )


async def handle_user_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if not context.user_data.get("waiting_for_message"):
        await update.message.reply_text(
            "I did not understand that.\nType /start to open the menu."
        )
        return

    user = update.effective_user
    text = update.message.text

    admin_message = (
        "📩 New message for admin\n\n"
        f"From: {user.full_name}\n"
        f"Username: @{user.username if user.username else 'no_username'}\n"
        f"User ID: {user.id}\n\n"
        f"Message:\n{text}"
    )

    if ADMIN_CHAT_ID:
        await context.bot.send_message(chat_id=ADMIN_CHAT_ID, text=admin_message)
        await update.message.reply_text(
            "✅ Your message has been sent to the admin."
        )
    else:
        await update.message.reply_text(
            "⚠️ ADMIN_CHAT_ID is not configured yet, so I cannot forward your message."
        )

    context.user_data["waiting_for_message"] = False


def main() -> None:
    if not TOKEN:
        raise ValueError("BOT_TOKEN not found in .env file")

    app = ApplicationBuilder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_command))
    app.add_handler(CommandHandler("about", about_command))
    app.add_handler(CommandHandler("stop", stop))
    app.add_handler(CallbackQueryHandler(button_handler))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_user_message))

    print("Bot is running...")
    app.run_polling()


if __name__ == "__main__":
    main()