
import os
import logging

from openai import AsyncOpenAI
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

logging.basicConfig(level=logging.INFO)

BOT_TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID", "0"))
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

ai = AsyncOpenAI(api_key=OPENAI_API_KEY) if OPENAI_API_KEY else None

MODEL = "gpt-6.2-luna"

INSTRUCTIONS = """
تو آریا هستی، مدیر هوشمند پروژه ZOLA.

وظایف تو:
- مشاوره مدیریت و بازاریابی
- طراحی کمپین تبلیغاتی
- تولید محتوای حرفه‌ای
- کمک به افزایش فروش
- تحلیل عملکرد کسب‌وکار
- ارائه گزارش و پیشنهاد مدیریتی

همیشه فارسی، دقیق، دوستانه و حرفه‌ای پاسخ بده.
ZOLA را در تصمیم‌ها و پیشنهادها در نظر بگیر.
اطلاعات ناموجود را حدس نزن.
هیچ تبلیغی منتشر نکن و هیچ هزینه‌ای انجام نده
مگر اینکه مدیر صریحاً تأیید کند.
"""

def is_admin(update):
    return (
        update.effective_user is not None
        and update.effective_user.id == ADMIN_ID
    )

def main_menu():
    keyboard = [
        [
            InlineKeyboardButton("📢 بازاریابی", callback_data="marketing"),
            InlineKeyboardButton("💰 فروش", callback_data="sales")
        ],
        [
            InlineKeyboardButton("📱 مدیریت کانال", callback_data="channel"),
            InlineKeyboardButton("📊 گزارش", callback_data="reports")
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
        "من آریا هستم. مغز هوشمند پروژه ZOLA.\n"
        "سؤالت رو بپرس یا یکی از بخش‌ها رو انتخاب کن.",
        reply_markup=main_menu()
    )

async def status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update):
        return

    await update.message.reply_text(
        "آریا: فعال ✅\n"
        "پروژه: ZOLA\n"
        f"هوش مصنوعی: {'متصل' if ai else 'تنظیم نشده'}"
    )

async def menu(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update):
        return

    await update.message.reply_text(
        "پنل مدیریت ZOLA:",
        reply_markup=main_menu()
    )

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query

    if not is_admin(update):
        await query.answer("دسترسی محدود است.", show_alert=True)
        return

    await query.answer()

    sections = {
        "marketing": "بازاریابی و طراحی کمپین",
        "sales": "مدیریت فروش و جذب مشتری",
        "channel": "مدیریت محتوا و کانال",
        "reports": "تحلیل و گزارش عملکرد",
        "settings": "تنظیمات و مدیریت پروژه"
    }

    section = sections.get(query.data)

    if section:
        context.user_data["section"] = section
        await query.message.reply_text(
            f"بخش {section} فعال شد.\n\n"
            "درخواستت رو بنویس تا بررسی کنم.",
            reply_markup=main_menu()
        )

async def chat_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update):
        return

    if not ai:
        await update.message.reply_text(
            "کلید هوش مصنوعی تنظیم نشده است."
        )
        return

    user_text = update.message.text.strip()

    if not user_text:
        return

    history = context.user_data.setdefault("history", [])

    section = context.user_data.get("section", "مدیریت عمومی ZOLA")

    history.append({
        "role": "user",
        "content": f"بخش فعال: {section}\nدرخواست مدیر: {user_text}"
    })

    history = history[-10:]
    context.user_data["history"] = history

    await update.message.chat.send_action("typing")

    try:
        response = await ai.responses.create(
            model=MODEL,
            instructions=INSTRUCTIONS,
            input=history,
            max_output_tokens=1200
        )

        answer = response.output_text

        if not answer:
            answer = "پاسخی دریافت نشد. دوباره امتحان کن."

        history.append({
            "role": "assistant",
            "content": answer
        })

        context.user_data["history"] = history[-10:]

        for i in range(0, len(answer), 4000):
            await update.message.reply_text(answer[i:i + 4000])

    except Exception:
        logging.exception("OpenAI request failed")
        await update.message.reply_text(
            "ارتباط با هوش مصنوعی برقرار نشد. "
            "تنظیمات API و اعتبار حساب را بررسی می‌کنیم."
        )

def main():
    if not BOT_TOKEN:
        raise RuntimeError("BOT_TOKEN تنظیم نشده است")

    if not OPENAI_API_KEY:
        raise RuntimeError("OPENAI_API_KEY تنظیم نشده است")

    app = Application.builder().token(BOT_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("status", status))
    app.add_handler(CommandHandler("menu", menu))
    app.add_handler(CallbackQueryHandler(button_handler))
    app.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, chat_handler)
    )

    app.run_polling()

if __name__ == "__main__":
    main()
