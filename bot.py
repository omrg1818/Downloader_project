from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
import yt_dlp
import os
import requests

BOT_TOKEN = os.getenv("BOT_TOKEN")

# Upload function (using transfer.sh free file hosting)
def upload_to_transfersh(file_path):
    with open(file_path, "rb") as f:
        response = requests.put(f"https://transfer.sh/{os.path.basename(file_path)}", data=f)
    return response.text.strip()

# Download video
def download_video(url, filename="video.mp4"):
    ydl_opts = {
        'format': 'best[ext=mp4]',
        'outtmpl': filename,
    }
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        ydl.download([url])
    return filename

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("🎬 Send me a YouTube link and I’ll get you a high-quality MP4 download link!")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    url = update.message.text
    await update.message.reply_text("⏳ Downloading video, please wait...")
    try:
        filename = "video.mp4"
        download_video(url, filename)
        await update.message.reply_text("📤 Uploading to server...")
        link = upload_to_transfersh(filename)
        await update.message.reply_text(f"✅ Done!\nHere’s your download link:\n{link}")
        os.remove(filename)
    except Exception as e:
        await update.message.reply_text(f"❌ Error: {str(e)}")

def main():
    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message))
    app.run_polling()

if __name__ == "__main__":
    main()