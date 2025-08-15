import nest_asyncio
import asyncio
from telegram.ext import ApplicationBuilder
from handlers import register_handlers

TOKEN = "8215791916:AAH70_wGyCEh1_wcNrvLFiQ3AJxxpEyT7r8"

nest_asyncio.apply()  # исправляет проблему с event loop

async def main():
    if not TOKEN:
        raise RuntimeError("BOT_TOKEN не задан!")

    app = ApplicationBuilder().token(TOKEN).build()
    register_handlers(app)
    
    print("📢 Бот запущен!")
    await app.run_polling()

if __name__ == "__main__":
    asyncio.get_event_loop().run_until_complete(main())
