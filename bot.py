import os
import asyncio
import threading
from flask import Flask
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
import edge_tts

app = Flask(__name__)

@app.route('/')
def home():
    return "Bot is running!"

def run_flask():
    port = int(os.environ.get("PORT", 8080))
    app.run(host="0.0.0.0", port=port)

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("မင်္ဂလာပါဗျ! မြန်မာစာသား ပို့ပေးလိုက်ပါ၊ အသံဖိုင် ပြန်ထုတ်ပေးပါမယ်။")

async def text_to_speech(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = update.message.text
    output_file = f"voice_{update.message.chat_id}.mp3"
    
    communicate = edge_tts.Communicate(text, "my-MM-NilarNeural")
    await communicate.save(output_file)
    
    with open(output_file, "rb") as audio:
        await update.message.reply_voice(voice=audio)
    
    os.remove(output_file)

def main():
    threading.Thread(target=run_flask, daemon=True).start()
    token = os.environ.get("BOT_TOKEN")
    application = Application.builder().token(token).build()
    
    application.add_handler(CommandHandler("start", start))
    application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, text_to_speech))
    
    application.run_polling()

if __name__ == "__main__":
    main()
