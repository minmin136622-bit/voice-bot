import os
import threading
import requests
from flask import Flask
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes

app = Flask(__name__)

@app.route('/')
def home():
    return "Voice Clone Bot is running!"

def run_flask():
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=port)

FISH_API_KEY = os.environ.get("FISH_API_KEY")
user_voices = {}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🎙 Voice Clone Pro Bot မှ ကြိုဆိုပါတယ်!\n\n"
        "၁။ အရင်ဆုံး ၁၀-၁၅ စက္ကန့်စာ အသံဖိုင် (Voice Note သို့မဟုတ် MP3) ပို့ပေးပါ။\n"
        "၂။ ပြီးရင် စာသား ပို့လိုက်တာနဲ့ အဲဒီအသံအတိုင်း ပြန်ပြောပေးပါမယ်ဗျ!"
    )

async def handle_voice(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.message.chat_id
    await update.message.reply_text("⏳ အသံကို လေ့လာနေပါတယ် ခဏစောင့်ပါ...")
    
    voice_obj = update.message.voice or update.message.audio
    file = await context.bot.get_file(voice_obj.file_id)
    file_path = f"sample_{chat_id}.ogg"
    await file.download_to_drive(file_path)
    
    headers = {"Authorization": f"Bearer {FISH_API_KEY}"}
    with open(file_path, "rb") as f:
        files = {"voices": f}
        data = {
            "title": f"user_{chat_id}",
            "visibility": "private",
            "type": "tts",
            "train_mode": "fast"
        }
        res = requests.post("https://api.fish.audio/model", headers=headers, files=files, data=data)
    
    os.remove(file_path)
    
    if res.status_code in (200, 201):
        model_id = res.json().get("_id")
        user_voices[chat_id] = model_id
        await update.message.reply_text("✅ Voice Clone အောင်မြင်ပါပြီ!\nအခု ပြောခိုင်းချင်တဲ့ စာသား ပို့ပေးလိုက်ပါဗျ။")
    else:
        await update.message.reply_text(f"❌ အသံသွင်းရာတွင် အမှားရှိနေပါသည်: {res.text}")

async def handle_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    chat_id = update.message.chat_id
    if chat_id not in user_voices:
        await update.message.reply_text("⚠️ အရင်ဆုံး အသံဖိုင် (Voice Note / Audio) တစ်ခု အရင်ပို့ပေးပါဗျ။")
        return

    text = update.message.text
    model_id = user_voices[chat_id]
    
    headers = {
        "Authorization": f"Bearer {FISH_API_KEY}",
        "Content-Type": "application/json",
                "model": "s2.1-pro-free"

    }
    payload = {
        "text": text,
        "reference_id": model_id,
        "format": "mp3"
    }
    res = requests.post("https://api.fish.audio/v1/tts", headers=headers, json=payload)
    
    if res.status_code == 200:
        out_file = f"out_{chat_id}.mp3"
        with open(out_file, "wb") as f:
            f.write(res.content)
        with open(out_file, "rb") as audio:
            await update.message.reply_voice(voice=audio)
        os.remove(out_file)
    else:
        await update.message.reply_text(f"❌ အသံထုတ်ရာတွင် Error တက်နေပါသည်: {res.text}")

def main():
    threading.Thread(target=run_flask, daemon=True).start()
    token = os.environ.get("BOT_TOKEN")
    application = Application.builder().token(token).build()
    
    application.add_handler(CommandHandler("start", start))
    application.add_handler(MessageHandler(filters.VOICE | filters.AUDIO, handle_voice))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_text))
    
    application.run_polling()

if __name__ == "__main__":
    main()
