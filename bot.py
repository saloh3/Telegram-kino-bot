import telebot
from telebot import types
import json
import os

# ================= SOZLAMALAR =================
BOT_TOKEN = "8503468475:AAEPtdaCvqbzOeFqdswFySfkCz2zGrfWK74"  # Sizning bot token
ADMIN_ID = 6601936722  # Telegram ID admin
CHANNEL = "@salikhkino"  # Kanal username yoki chat_id (-100XXXXXXXXX)
DB_FILE = "movies.json"

bot = telebot.TeleBot(BOT_TOKEN)

# ================= KINO BAZA =================
if os.path.exists(DB_FILE):
    with open(DB_FILE, "r") as f:
        movies = json.load(f)
else:
    movies = {}

def save_movies():
    with open(DB_FILE, "w") as f:
        json.dump(movies, f, indent=4)

# ================= START =================
@bot.message_handler(commands=["start"])
def start(message):
    bot.send_message(
        message.chat.id,
        f"🌿🎬 Kino kodi yuboring\nMasalan: 136\nBrend: {CHANNEL}"
    )

# ================= ADMIN PANEL =================
@bot.message_handler(commands=["admin"])
def admin_panel(message):
    if message.from_user.id != ADMIN_ID:
        return
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    markup.row("/add", "/del", "/list")
    bot.send_message(
        message.chat.id,
        "🎛 ADMIN PANEL\n➕ /add - Kino qo‘shish\n➖ /del KOD - O‘chirish\n📋 /list - Ro‘yxat",
        reply_markup=markup
    )

# ================= KINO QO‘SHISH =================
pending = {}

@bot.message_handler(commands=["add"])
def add_start(message):
    if message.from_user.id != ADMIN_ID:
        return
    msg = bot.send_message(message.chat.id, "🎬 Kodi kiriting (masalan: 136)")
    bot.register_next_step_handler(msg, add_code)

def add_code(message):
    code = message.text.strip()
    pending[message.chat.id] = {"code": code}
    msg = bot.send_message(message.chat.id, "🎬 Videoni yuboring")
    bot.register_next_step_handler(msg, add_video)

def add_video(message):
    if message.chat.id not in pending:
        return
    if not message.video:
        bot.reply_to(message, "❌ Faqat video yuboring")
        return
    pending[message.chat.id]["file_id"] = message.video.file_id
    msg = bot.send_message(message.chat.id, "🎬 Kino nomini kiriting")
    bot.register_next_step_handler(msg, add_title)

def add_title(message):
    pending[message.chat.id]["title"] = message.text.strip()
    msg = bot.send_message(message.chat.id, "📅 Kino yilini kiriting")
    bot.register_next_step_handler(msg, add_year)

def add_year(message):
    pending[message.chat.id]["year"] = message.text.strip()
    msg = bot.send_message(message.chat.id, "🗣 Kino tilini kiriting")
    bot.register_next_step_handler(msg, add_language)

def add_language(message):
    pending[message.chat.id]["language"] = message.text.strip()
    msg = bot.send_message(message.chat.id, "🎞 Sifatni kiriting (HD, FullHD)")
    bot.register_next_step_handler(msg, add_quality)

def add_quality(message):
    pending[message.chat.id]["quality"] = message.text.strip()
    data = pending.pop(message.chat.id)
    code = data["code"]
    movies[code] = {
        "file_id": data["file_id"],
        "title": data.get("title", "Noma'lum nom"),
        "year": data.get("year", "Noma'lum yil"),
        "language": data.get("language", "Noma'lum til"),
        "quality": data.get("quality", "Noma'lum sifat")
    }
    save_movies()
    bot.send_message(message.chat.id, f"✅ Kino {data.get('title','')} saqlandi!")

# ================= O‘CHIRISH =================
@bot.message_handler(commands=["del"])
def delete_movie(message):
    if message.from_user.id != ADMIN_ID:
        return
    try:
        _, code = message.text.split()
        if code in movies:
            del movies[code]
            save_movies()
            bot.reply_to(message, "🗑 Kino o‘chirildi")
        else:
            bot.reply_to(message, "❌ Bunday kod topilmadi")
    except:
        bot.reply_to(message, "❌ Format: /del 136")
# ================= RO‘YXAT =================
@bot.message_handler(commands=["list"])
def list_movies(message):
    if message.from_user.id != ADMIN_ID:
        return
    if not movies:
        bot.send_message(message.chat.id, "📭 Hozircha kino yo‘q")
        return
    text = "🎬 KINOLAR:\n\n"
    for code, movie in movies.items():
        title = movie.get("title", "Noma'lum nom")
        year = movie.get("year", "Noma'lum yil")
        language = movie.get("language", "Noma'lum til")
        quality = movie.get("quality", "Noma'lum sifat")
        text += f"• {code} | {title} | {year} | {language} | {quality}\n"
    bot.send_message(message.chat.id, text)

# ================= USER QIDIRUV =================
@bot.message_handler(func=lambda message: True)
def search_movie(message):
    text = message.text.strip()
    if not movies:
        bot.send_message(message.chat.id, "📭 Kino bazasi bo‘sh")
        return

    # Kanalga azo bo‘lish tekshiruvi
    try:
        member = bot.get_chat_member(CHANNEL, message.from_user.id)
        if member.status not in ["member", "administrator", "creator"]:
            bot.send_message(
                message.chat.id,
                "❌ Kino olish uchun @salikhfilm kanaliga azo bo‘ling!\nKod yozib keyin kino olish mumkin."
            )
            return
    except:
        bot.send_message(message.chat.id, "❌ Kanalga azo bo‘lishni tekshirib bo‘lmadi, keyinroq urinib ko‘ring.")
        return

    # Kodi bo‘yicha qidirish
    if text in movies:
        movie = movies[text]
        caption = (
            "🌿🎬 NOMI: " + movie.get("title", "Noma'lum nom") + "\n"
            "🌿📅 YILI: " + movie.get("year", "Noma'lum yil") + "\n"
            "🌿🗣 TILI: " + movie.get("language", "Noma'lum til") + "\n"
            "🌿🎞 SIFAT: " + movie.get("quality", "Noma'lum sifat") + "\n\n"
            "🌿 " + CHANNEL
        )
        bot.send_video(chat_id=message.chat.id, video=movie["file_id"], caption=caption)
    else:
        bot.send_message(message.chat.id, "❌ Kino topilmadi")

bot.polling(none_stop=True)