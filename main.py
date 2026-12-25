import asyncio
import os
from dotenv import load_dotenv
from aiogram import Bot, Dispatcher, F
from aiogram.filters import CommandStart
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

# Клавиатура выбора языка
def language_kb():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="🇷🇺 Русский"), KeyboardButton(text="🇺🇿 O'zbek")]
        ],
        resize_keyboard=True
    )

# Главное меню (русский)
def main_menu_ru():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📚 Уроки"), KeyboardButton(text="📖 Словарь")],
            [KeyboardButton(text="✍️ Грамматика"), KeyboardButton(text="🗣 Speaking")],
            [KeyboardButton(text="🤖 AI Tutor"), KeyboardButton(text="⚙️ Настройки")]
        ],
        resize_keyboard=True
    )

# Главное меню (узбекский)
def main_menu_uz():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="📚 Darslar"), KeyboardButton(text="📖 Lug'at")],
            [KeyboardButton(text="✍️ Grammatika"), KeyboardButton(text="🗣 Speaking")],
            [KeyboardButton(text="🤖 AI Tutor"), KeyboardButton(text="⚙️ Sozlamalar")]
        ],
        resize_keyboard=True
    )

# Хранилище языка пользователя (пока в памяти)
user_lang = {}

@dp.message(CommandStart())
async def start(message: Message):
    await message.answer(
        "👋 Welcome to LingoAI!\n\n"
        "Choose your language / Tilni tanlang / Выберите язык:",
        reply_markup=language_kb()
    )

@dp.message(F.text.in_(["🇷🇺 Русский", "🇺🇿 O'zbek"]))
async def set_lang(message: Message):
    if message.text == "🇷🇺 Русский":
        user_lang[message.from_user.id] = "ru"
        await message.answer(
            "✅ Язык выбран: Русский\n\nВыберите раздел:",
            reply_markup=main_menu_ru()
        )
    else:
        user_lang[message.from_user.id] = "uz"
        await message.answer(
            "✅ Til tanlandi: O'zbek\n\nBo'limni tanlang:",
            reply_markup=main_menu_uz()
        )

@dp.message(F.text.in_(["📚 Уроки", "📚 Darslar"]))
async def lessons(message: Message):
    await message.answer("📚 Раздел «Уроки» скоро будет готов!")

@dp.message(F.text.in_(["📖 Словарь", "📖 Lug'at"]))
async def vocabulary(message: Message):
    await message.answer("📖 Раздел «Словарь» скоро будет готов!")

@dp.message(F.text.in_(["✍️ Грамматика", "✍️ Grammatika"]))
async def grammar(message: Message):
    await message.answer("✍️ Раздел «Грамматика» скоро будет готов!")

@dp.message(F.text.in_(["🗣 Speaking"]))
async def speaking(message: Message):
    await message.answer("🗣 Раздел «Speaking» скоро будет готов!")

@dp.message(F.text.in_(["🤖 AI Tutor"]))
async def ai_tutor(message: Message):
    await message.answer("🤖 AI Tutor скоро будет готов!\nПока просто пиши мне сообщения.")

@dp.message(F.text.in_(["⚙️ Настройки", "⚙️ Sozlamalar"]))
async def settings(message: Message):
    await message.answer("⚙️ Настройки пока в разработке.")

@dp.message()
async def echo(message: Message):
    await message.answer("Я пока только учусь. Скоро здесь будет полноценный AI-тьютор 😊")

async def main():
    print("Бот запущен...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())