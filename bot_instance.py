import os
from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")

if not BOT_TOKEN or BOT_TOKEN == "your_bot_token_here":
    print("WARNING: BOT_TOKEN is not set properly in .env")
    # Setting a dummy token just to let it compile during testing if needed
    BOT_TOKEN = "123456:ABC-DEF1234ghIkl-zyx57W2v1u123ew11"

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher(storage=MemoryStorage())
