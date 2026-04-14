import json
import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    ApplicationBuilder, CommandHandler, CallbackQueryHandler,
    MessageHandler, ConversationHandler, ContextTypes, filters
)

TOKEN = "8696504518:AAEXpS7IpzImdGmNLgLLfXjJOzn8qlELBWk"
DATA_FILE = "responses.json"
WAITING_ANSWER = 1

keyboard = [
    [InlineKeyboardButton("Холодильник", callback_data="Холодильник")],
    [InlineKeyboardButton("Пилосос", callback_data="Пилосос")],
    [InlineKeyboardButton("Теливізор", callback_data="Теливізор")],
    [InlineKeyboardButton("Пральна машина", callback_data="Пральна машина")],
    [InlineKeyboardButton("Чайник", callback_data="Чайник")]
]
markup = InlineKeyboardMarkup(keyboard)

def save_response(model: str, answer: str):
    data = []
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
    data.append({"model": model, "answer": answer})
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Привіт! Оберіть модель:", reply_markup=markup)

async def button_click(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    model = query.data
    context.user_data["selected_model"] = model
    await query.message.reply_text(f"Яка у вас модель {model}? Введіть відповідь:")
    return WAITING_ANSWER

async def receive_answer(update: Update, context: ContextTypes.DEFAULT_TYPE):
    answer = update.message.text
    model = context.user_data.get("selected_model", "невідомо")
    save_response(model, answer)
    await update.message.reply_text(f"Збережено! Модель: {model}, відповідь: {answer}", reply_markup=markup)
    return ConversationHandler.END

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("тест")

async def cancel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Скасовано.", reply_markup=markup)
    return ConversationHandler.END

conv_handler = ConversationHandler(
    entry_points=[CallbackQueryHandler(button_click)],
    states={WAITING_ANSWER: [MessageHandler(filters.TEXT & ~filters.COMMAND, receive_answer)]},
    fallbacks=[CommandHandler("cancel", cancel)]
)

app = ApplicationBuilder().token(TOKEN).build()
app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("help", help_command))
app.add_handler(CommandHandler("cancel", cancel))
app.add_handler(conv_handler)
app.run_polling()
