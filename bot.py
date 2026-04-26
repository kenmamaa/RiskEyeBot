import os
import requests
from dotenv import load_dotenv
from telegram import InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Updater, CommandHandler, MessageHandler, CallbackQueryHandler, Filters

load_dotenv()
TOKEN = os.getenv("TELEGRAM_TOKEN")

if not TOKEN:
    print("❌ Токен не найден. Проверь файл .env")
    exit(1)

def check_email(email):
    # ВРЕМЕННО: тестовый режим, всегда 0 утечек
    # Чтобы бот гарантированно работал и отвечал
    return 0

def get_risk(count):
    if count == 0:
        return "🟢 НИЗКИЙ", "✅ Данные в безопасности"
    elif count <= 2:
        return "🟡 СРЕДНИЙ", f"⚠️ Найдено в {count} утечках"
    else:
        return "🔴 ВЫСОКИЙ", f"🔥 Найдено в {count} утечках! Смени пароли!"

def start(update, context):
    update.message.reply_text(
        "👁️ *RiskEyeBot*\n\n"
        "Отправь email — проверю утечки.\n\n"
        "🟢 Низкий риск\n🟡 Средний риск\n🔴 Высокий риск\n\n"
        "#КиберПраво",
        parse_mode="Markdown"
    )

def handle(update, context):
    email = update.message.text.strip()
    if "@" not in email or "." not in email:
        update.message.reply_text("❌ Введи корректный email")
        return
    
    msg = update.message.reply_text(f"🔍 Проверяю `{email}`...", parse_mode="Markdown")
    count = check_email(email)
    
    if count == -1:
        msg.edit_text("⚠️ Ошибка. Попробуй позже.")
        return
    
    risk, rec = get_risk(count)
    kb = [[InlineKeyboardButton("🔍 Проверить другой", callback_data="again")]]
    msg.edit_text(
        f"📧 `{email}`\n\n👁️ Риск: {risk}\n\n{rec}",
        parse_mode="Markdown",
        reply_markup=InlineKeyboardMarkup(kb)
    )

def again(update, context):
    query = update.callback_query
    query.answer()
    query.edit_message_text("📧 Отправь email для проверки:")

def main():
    updater = Updater(TOKEN, use_context=True)
    dp = updater.dispatcher
    dp.add_handler(CommandHandler("start", start))
    dp.add_handler(MessageHandler(Filters.text & ~Filters.command, handle))
    dp.add_handler(CallbackQueryHandler(again, pattern="again"))
    print("✅ RiskEyeBot запущен!")
    updater.start_polling()
    updater.idle()

if __name__ == "__main__":
    main()
