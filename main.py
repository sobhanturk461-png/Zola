
import os
import logging

from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup
)
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    ContextTypes
)

logging.basicConfig(level=logging.INFO)

BOT_TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID", "0"))


def is_admin(update):
    return update.effective_user.id == ADMIN_ID


def main_menu():
    keyboard = [
        [
            InlineKeyboardButton("📢 بازاریابی", callback_data="marketing"),
            InlineKeyboardButton("💰 مدیریت فروش", callback_data="sales")
        ],
        [
            InlineKeyboardButton("📱 مدیریت کانال", callback_data="channel"),
            InlineKeyboardButton("📊 گزارش عملکرد", callback_data="reports")
        ],
        [
            InlineKeyboardButton("⚙️ تنظیمات آریا", callback_data="settings")
        ]
    ]
    return InlineKeyboardMarkup(keyboard)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update):
        await update.message.reply_text("دسترسی محدود است.")
        return

    await update.message.reply_text(
        "سلام مدیر ZOLA! 🤖\n\n"
        "من آریا هستم.\n"
        "پنل مدیریت آماده است.\n\n"
        "بخش مورد نظر را انتخاب کن:",
        reply_markup=main_menu()
    )


async def status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update):
        return

    await update.message.reply_text(
        "وضعیت آریا: فعال ✅\n"
        "پروژه: ZOLA\n"
        "اختیارات: محدود"
    )


async def menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update):
        return

    await update.message.reply_text(
        "پنل مدیریت ZOLA:",
        reply_markup=main_menu()
    )


async def button_handler(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):
    query = update.callback_query

    if not is_admin(update):
        await query.answer("دسترسی محدود است.", show_alert=True)
        return

    await query.answer()

    sections = {
        "marketing": "📢 بخش بازاریابی\n\nاین بخش در حال توسعه است.",
        "sales": "💰 بخش مدیریت فروش\n\nاین بخش در حال توسعه است.",
        "channel": "📱 مدیریت کانال\n\nاین بخش در حال توسعه است.",
        "reports": "📊 گزارش عملکرد\n\nاین بخش در حال توسعه است.",
        "settings": "⚙️ تنظیمات آریا\n\nاین بخش در حال توسعه است."
    }

    text = sections.get(query.data, "دستور نامعتبر است.")

    await query.edit_message_text(
        text,
        reply_markup=main_menu()
    )


def main():
    if not BOT_TOKEN:
        raise RuntimeError("BOT_TOKEN تنظیم نشده است")

    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("status", status))
    app.add_handler(CommandHandler("menu", menu))
    app.add_handler(CallbackQueryHandler(button_handler))

    app.run_polling()


if __name__ == "__main__":
    main()
