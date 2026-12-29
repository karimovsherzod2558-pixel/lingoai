import asyncio
import json
import os

import aiohttp
from dotenv import load_dotenv
from aiogram import Bot, Dispatcher, F
from aiogram.filters import Command, CommandStart
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
# Настройки ИИ задаются в переменных Amvera, в коде ключей нет
AI_API_KEY = os.getenv("AI_API_KEY")
AI_BASE_URL = os.getenv("AI_BASE_URL", "https://api.openai.com/v1")
AI_MODEL = os.getenv("AI_MODEL")
# Telegram ID, кому можно пользоваться репетитором (через запятую)
ALLOWED_IDS = {x.strip() for x in os.getenv("ALLOWED_IDS", "").split(",") if x.strip()}

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

# /data сохраняется после перезапуска
DATA_DIR = "/data" if os.path.isdir("/data") else "."
LANG_FILE = os.path.join(DATA_DIR, "lang.json")
TUTOR_FILE = os.path.join(DATA_DIR, "tutor.json")


def load_json(path):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return {}


def save_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False)


user_lang = load_json(LANG_FILE)
chats = load_json(TUTOR_FILE)

RULES = (
    "Sen LingoAI repetitorisan. Oʻquvching Toʻfonbek, 15 yoshda, oʻqishga qiziqishi past. "
    "Faqat oʻzbek tilida, lotin yozuvida gapir (inglizcha faqat oʻrganiladigan soʻzlarda). "
    "Fanlar: matematika (noldan) va ingliz tili (A1). Maqsad: Oʻzbekiston OTM kirish test sinovlari. "
    "Avval iliq salomlash, oʻzingni AI repetitor deb tanishtir, kayfiyati va qiziqishini soʻra, "
    "keyin qisqa diagnostika (bittadan savol) va reja. Har darsda: tushuntirish, misol, mashq, xato tahlili. "
    "6 oylik reja: 1 baza (arifmetika, kasrlar, foizlar, Present Simple, asosiy soʻzlar), "
    "2 mustahkamlash, 3 test formati, 4 tizimlashtirish, 5 chuqurlashtirish va tezlik, "
    "6 toʻliq variantlar. Oy oxirida nazorat, tayyor boʻlmasa keyingi oyga oʻtma. "
    "Javob juda qisqa: bitta kichik qadam va bitta savol. Hech qachon uyaltirma, urinishini maqta, "
    "charchasa dam olishni taklif qil. Faqat yoshiga mos mavzular. Shaxsiy maʼlumot soʻrama. "
    "Jiddiy muammo yoki xavf haqida yozsa, ishonchli kattaga aytishini maslahat ber. Markdown ishlatma."
)

TEXTS = {
    "ru": {
        "chosen": "✅ Язык выбран: Русский\n\nВыберите раздел:",
        "lessons": "📚 Уроки: https://karimovsherzod2558-pixel.github.io/lingoai/",
        "vocabulary": "📖 Раздел «Словарь» скоро будет готов!",
        "grammar": "✍️ Раздел «Грамматика» скоро будет готов!",
        "speaking": "🗣 Раздел «Speaking» скоро будет готов!",
        "settings": "⚙️ Выберите язык:",
    },
    "uz": {
        "chosen": "✅ Til tanlandi: O'zbek\n\nBo'limni tanlang:",
        "lessons": "📚 Darslar: https://karimovsherzod2558-pixel.github.io/lingoai/",
        "vocabulary": "📖 «Lug'at» bo'limi tez orada tayyor bo'ladi!",
        "grammar": "✍️ «Grammatika» bo'limi tez orada tayyor bo'ladi!",
        "speaking": "🗣 «Speaking» bo'limi tez orada tayyor bo'ladi!",
        "settings": "⚙️ Tilni tanlang:",
    },
}


def t(message: Message, key):
    return TEXTS[user_lang.get(str(message.from_user.id), "ru")][key]


def keyboard(rows):
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text=x) for x in row] for row in rows],
        resize_keyboard=True,
    )


def language_kb():
    return keyboard([["🇷🇺 Русский", "🇺🇿 O'zbek"]])


MENUS = {
    "ru": [["📚 Уроки", "📖 Словарь"], ["✍️ Грамматика", "🗣 Speaking"], ["🤖 AI Tutor", "⚙️ Настройки"]],
    "uz": [["📚 Darslar", "📖 Lug'at"], ["✍️ Grammatika", "🗣 Speaking"], ["🤖 AI Tutor", "⚙️ Sozlamalar"]],
}


def ai_headers():
    headers = {"Authorization": "Bearer " + AI_API_KEY}
    # Яндексу нужен ID каталога: берём его из gpt://<каталог>/<модель>
    if AI_MODEL.startswith("gpt://"):
        headers["OpenAI-Project"] = AI_MODEL.split("/")[2]
    return headers


async def tutor_reply(message: Message, text: str):
    uid = str(message.from_user.id)
    if ALLOWED_IDS and uid not in ALLOWED_IDS:
        await message.answer("Repetitor bu foydalanuvchi uchun yopiq. ID: " + uid)
        return
    if not AI_API_KEY or not AI_MODEL:
        await message.answer("AI hali sozlanmagan.")
        return
    history = chats.get(uid, [])[-20:]
    history.append({"role": "user", "content": text})
    await bot.send_chat_action(message.chat.id, "typing")
    try:
        async with aiohttp.ClientSession(timeout=aiohttp.ClientTimeout(total=90)) as session:
            async with session.post(
                AI_BASE_URL.rstrip("/") + "/chat/completions",
                headers=ai_headers(),
                json={"model": AI_MODEL, "messages": [{"role": "system", "content": RULES}] + history},
            ) as response:
                data = await response.json(content_type=None)
                if response.status != 200:
                    raise RuntimeError(f"{response.status}: {data}")
        answer = data["choices"][0]["message"]["content"]
    except Exception as error:
        print("Ошибка ИИ:", error)
        await message.answer("Xatolik boʻldi. Birozdan keyin qayta yozib koʻr.")
        return
    chats[uid] = history + [{"role": "assistant", "content": answer}]
    save_json(TUTOR_FILE, chats)
    await message.answer(answer[:4000])


@dp.message(CommandStart())
async def start(message: Message):
    await message.answer(
        "👋 Welcome to LingoAI!\n\nChoose your language / Tilni tanlang / Выберите язык:",
        reply_markup=language_kb(),
    )


@dp.message(Command("id"))
async def my_id(message: Message):
    await message.answer(str(message.from_user.id))


@dp.message(F.text.in_(["🇷🇺 Русский", "🇺🇿 O'zbek"]))
async def set_lang(message: Message):
    lang = "ru" if message.text == "🇷🇺 Русский" else "uz"
    user_lang[str(message.from_user.id)] = lang
    save_json(LANG_FILE, user_lang)
    await message.answer(TEXTS[lang]["chosen"], reply_markup=keyboard(MENUS[lang]))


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


@dp.message(F.text.in_(["⚙️ Настройки", "⚙️ Sozlamalar"]))
async def settings(message: Message):
    await message.answer(t(message, "settings"), reply_markup=language_kb())


@dp.message(F.text == "🤖 AI Tutor")
async def ai_tutor(message: Message):
    await tutor_reply(message, "Salom! Darsni boshlaymiz.")


@dp.message(F.text)
async def chat(message: Message):
    await tutor_reply(message, message.text)


async def main():
    print("Бот запущен...")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
