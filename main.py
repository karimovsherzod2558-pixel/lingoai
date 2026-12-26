import asyncio
import json
import os
from dotenv import load_dotenv
from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

# Файл с выбранными языками (/data сохраняется после перезапуска)
LANG_FILE = "/data/lang.json" if os.path.isdir("/data") else "lang.json"

try:
    with open(LANG_FILE, encoding="utf-8") as f:
        user_lang = json.load(f)
except (OSError, ValueError):
    user_lang = {}

def save_lang(user_id, lang):
    user_lang[str(user_id)] = lang
    with open(LANG_FILE, "w", encoding="utf-8") as f:
        json.dump(user_lang, f)

TEXTS = {
    "ru": {
        "chosen": "✅ Язык выбран: Русский\n\nВыберите раздел:",
        "lessons": "📚 Раздел «Уроки» скоро будет готов!",
        "vocabulary": "📖 Раздел «Словарь» скоро будет готов!",
        "grammar": "✍️ Раздел «Грамматика» скоро будет готов!",
        "speaking": "🗣 Раздел «Speaking» скоро будет готов!",
        "tutor": "🤖 AI Tutor скоро будет готов!",
        "settings": "⚙️ Выберите язык:",
        "other": "Я пока только учусь. Скоро здесь будет AI-тьютор 😊",
    },
    "uz": {
        "chosen": "✅ Til tanlandi: O'zbek\n\nBo'limni tanlang:",
        "lessons": "📚 «Darslar» bo'limi tez orada tayyor bo'ladi!",
        "vocabulary": "📖 «Lug'at» bo'limi tez orada tayyor bo'ladi!",
        "grammar": "✍️ «Grammatika» bo'limi tez orada tayyor bo'ladi!",
        "speaking": "🗣 «Speaking» bo'limi tez orada tayyor bo'ladi!",
        "tutor": "🤖 AI Tutor tez orada tayyor bo'ladi!",
        "settings": "⚙️ Tilni tanlang:",
        "other": "Men hali o'rganyapman. Tez orada bu yerda AI-repetitor bo'ladi 😊",
    },
}

def t(message: Message, key):
    lang = user_lang.get(str(message.from_user.id), "ru")
    return TEXTS[lang][key]

def language_kb():
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="🇷🇺 Русский"), KeyboardButton(text="🇺🇿 O'zbek")]],
        resize_keyboard=True
    )

def main_menu_ru():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📚 Уроки"), KeyboardButton(text="📖 Словарь")],
            [KeyboardButton(text="✍️ Грамматика"), KeyboardButton(text="🗣 Speaking")],
            [KeyboardButton(text="🤖 AI Tutor"), KeyboardButton(text="⚙️ Настройки")]
        ],
        resize_keyboard=True
    )

def main_menu_uz():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📚 Darslar"), KeyboardButton(text="📖 Lug'at")],
            [KeyboardButton(text="✍️ Grammatika"), KeyboardButton(text="🗣 Speaking")],
            [KeyboardButton(text="🤖 AI Tutor"), KeyboardButton(text="⚙️ Sozlamalar")]
        ],
        resize_keyboard=True
    )

@dp.message(CommandStart())
async def start(message: Message):
    await message.answer(
        "👋 Welcome to LingoAI!\n\n"
        "Choose your language / Tilni tanlang / Выберите язык:",
        reply_markup=language_kb()
    )

@dp.message(F.text.in_(["🇷🇺 Русский", "🇺🇿 O'zbek"]))
async def set_lang(message: Message):
    lang = "ru" if message.text == "🇷🇺 Русский" else "uz"
    save_lang(message.from_user.id, lang)
    menu = main_menu_ru() if lang == "ru" else main_menu_uz()
    await message.answer(TEXTS[lang]["chosen"], reply_markup=menu)

@dp.message(F.text.in_(["📚 Уроки", "📚 Darslar"]))
async def lessons(message: Message):
    await message.answer(t(message, "lessons"))

@dp.message(F.text.in_(["📖 Словарь", "📖 Lug'at"]))
async def vocabulary(message: Message):
    await message.answer(t(message, "vocabulary"))

@dp.message(F.text.in_(["✍️ Грамматика", "✍️ Grammatika"]))
async def grammar(message: Message):
    await message.answer(t(message, "grammar"))

@dp.message(F.text == "🗣 Speaking")
async def speaking(message: Message):
    await message.answer(t(message, "speaking"))

@dp.message(F.text == "🤖 AI Tutor")
async def ai_tutor(message: Message):
    await message.answer(t(message, "tutor"))

@dp.message(F.text.in_(["⚙️ Настройки", "⚙️ Sozlamalar"]))
async def settings(message: Message):
    await message.answer(t(message, "settings"), reply_markup=language_kb())

@dp.message()
async def echo(message: Message):
    await message.answer(t(message, "other"))

async def main():
    print("Бот запущен...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
