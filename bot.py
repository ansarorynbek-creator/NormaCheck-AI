"""Telegram-бот NormaCheck AI. Запуск: python bot.py"""
import os, asyncio, io, logging
from dotenv import load_dotenv
from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command
from aiogram.types import Message
import core

load_dotenv()
logging.basicConfig(level=logging.INFO)
bot = Bot(os.getenv("TELEGRAM_BOT_TOKEN"))
dp = Dispatcher()

WELCOME = ("Сәлем! Мен NormaCheck AI — жоспарлауыңызды ҚР нормалары бойынша тексеремін.\n\n"
           "Жіберіңіз:\n• мәтін: бөлме аудандары, өтпе мен есік ені, қабат саны\n"
           "  Мысалы: «Тұрғын бөлме 8 м², дәліз ені 0,8 м, есік ені 0,7 м, 2 қабат»\n"
           "• немесе эскиз фотосы (қаласаңыз, астына мәтін жазыңыз)\n\n"
           "Нәтиже кеңес беру сипатында және сараптаманы алмастырмайды.")

async def send_long(m: Message, text: str):
    for i in range(0, len(text), 4000):      # лимит Telegram 4096
        await m.answer(text[i:i+4000])

async def run_check(m: Message, text: str, img=None):
    wait = await m.answer("⏳ Тексеріп жатырмын...")
    try:
        answer = await asyncio.to_thread(core.check_plan, text, img)
    except Exception as e:
        logging.exception("check failed")
        answer = f"Қате болды: {e}"
    await wait.delete()
    await send_long(m, answer)
    await m.answer("Жоспарды түзетіп, жаңа параметрлерді жіберіңіз — қайта тексеремін.")

@dp.message(Command("start", "help"))
async def start(m: Message):
    await m.answer(WELCOME)

@dp.message(F.photo)
async def on_photo(m: Message):
    buf = io.BytesIO()
    await bot.download(m.photo[-1], destination=buf)
    await run_check(m, m.caption or "", buf.getvalue())

@dp.message(F.text)
async def on_text(m: Message):
    await run_check(m, m.text)

async def main():
    await asyncio.to_thread(core.load_base)   # прогрев базы норм
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
