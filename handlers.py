from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes, CallbackQueryHandler, CommandHandler, MessageHandler, filters, Application
from quiz_data import QUESTIONS
from stats import save_stats, load_stats

# Прогресс и результаты пользователей
user_progress = {}
user_results = {}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Команда /start"""
    user_id = update.effective_user.id
    user_progress[user_id] = 0
    user_results[user_id] = 0
    await send_question(update, context, user_id)

async def send_question(update: Update, context: ContextTypes.DEFAULT_TYPE, user_id):
    q_index = user_progress.get(user_id, 0)
    
    if q_index >= len(QUESTIONS):
        # Сохраняем результат на диск
        correct_count = user_results.get(user_id, 0)
        save_stats(user_id, correct_count)

        await (update.callback_query.message if update.callback_query else update.message).reply_text(
            f"Вы прошли все вопросы! 🎉\nВаш результат: {correct_count}/{len(QUESTIONS)}"
        )
        return
    
    q = QUESTIONS[q_index]
    buttons = [[InlineKeyboardButton(text=opt, callback_data=str(i))] for i, opt in enumerate(q["options"])]
    keyboard = InlineKeyboardMarkup(buttons)
    
    if update.callback_query:
        await update.callback_query.message.reply_text(q["text"], reply_markup=keyboard)
        await update.callback_query.answer()
    else:
        await update.message.reply_text(q["text"], reply_markup=keyboard)

async def handle_answer(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Обработка нажатия кнопки с ответом"""
    query = update.callback_query
    user_id = query.from_user.id
    q_index = user_progress.get(user_id, 0)
    
    if q_index >= len(QUESTIONS):
        await query.answer()
        return

    selected = int(query.data)
    correct = QUESTIONS[q_index]["answer"]

    # Проверка ответа
    if selected == correct:
        reply = "✅ Правильно!"
        user_results[user_id] = user_results.get(user_id, 0) + 1
    else:
        reply = f"❌ Неправильно. Правильный ответ: {QUESTIONS[q_index]['options'][correct]}"
    
    await query.message.reply_text(reply)
    
    # Переходим к следующему вопросу
    user_progress[user_id] = q_index + 1
    await send_question(update, context, user_id)

async def show_stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Команда /stats"""
    user_id = update.effective_user.id
    data = load_stats()
    result = data.get(str(user_id))
    if result is None:
        await update.message.reply_text("Вы ещё не проходили квиз.")
    else:
        await update.message.reply_text(f"Ваш последний результат: {result}/{len(QUESTIONS)}")

def register_handlers(app: Application):
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("stats", show_stats))
    app.add_handler(CallbackQueryHandler(handle_answer))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, start))
