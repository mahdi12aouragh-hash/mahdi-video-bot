from http.server import BaseHTTPRequestHandler, HTTPServer
import os
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
import os
import threading


class HealthHandler(BaseHTTPRequestHandler):

  def do_GET(self):
    self.send_response(200)
    self.end_headers()
    self.wfile.write(b"OK")

  def log_message(self, format, *args):
    pass


def start_health_server():
  port = int(os.environ.get("PORT", 10000))
  server = HTTPServer(("0.0.0.0", port), HealthHandler)
  server.serve_forever()


threading.Thread(target=start_health_server, daemon=True).start()


class HealthHandler(BaseHTTPRequestHandler):

  def do_GET(self):
    self.send_response(200)
    self.end_headers()
    self.wfile.write(b"OK")

  def log_message(self, format, *args):
    pass


def start_health_server():
  port = int(os.environ.get("PORT", 10000))
  server = HTTPServer(("0.0.0.0", port), HealthHandler)
  server.serve_forever()


threading.Thread(target=start_health_server, daemon=True).start()
 os
import re
import shutil
import tempfile
import telebot
import yt_dlp

BOT_TOKEN = os.getenv("BOT_TOKEN", "ضع_التوكن_الجديد_هنا")
bot = telebot.TeleBot(BOT_TOKEN)

URL_PATTERN = re.compile(r"(https?://\S+)")


def extract_url(text: str):
    if not text:
        return None
    match = URL_PATTERN.search(text.strip())
    return match.group(1) if match else None


@bot.message_handler(commands=["start", "help"])
def send_welcome(message):
    bot.reply_to(
        message,
        "أهلاً بك في بوت تحميل الفيديوهات.\n"
        "أرسل رابطاً عاماً من TikTok أو Instagram Reels وسأحاول تجهيزه لك.\n\n"
        "الأوامر المتاحة:\n"
        "/start - بدء الاستخدام\n"
        "/download - تحميل فيديو من رابط\n"
        "/tiktok - تحميل من تيك توك\n"
        "/instagram - تحميل من إنستغرام\n"
        "/reels - تحميل ريلز إنستغرام\n"
        "/audio - استخراج الصوت\n"
        "/help - المساعدة",
    )


@bot.message_handler(commands=["download", "tiktok", "instagram", "reels", "audio"])
def ask_for_link(message):
    bot.reply_to(message, "أرسل الآن رابط الفيديو المطلوب.")


@bot.message_handler(func=lambda m: True)
def handle_message(message):
    url = extract_url(message.text)
    if not url:
        bot.reply_to(message, "يرجى إرسال رابط صحيح يبدأ بـ http:// أو https://")
        return

    status_msg = bot.reply_to(message, "جاري معالجة الرابط وتحميل الفيديو، انتظر قليلاً...")
    temp_dir = tempfile.mkdtemp(prefix="tg_vid_")

    try:
        ydl_opts = {
            "outtmpl": os.path.join(temp_dir, "%(title).40s.%(ext)s"),
            "format": "best[ext=mp4]/best",
            "noplaylist": True,
            "quiet": True,
            "no_warnings": True,
        }

        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            downloaded_file = ydl.prepare_filename(info)

        if not os.path.exists(downloaded_file):
            files = os.listdir(temp_dir)
            if files:
                downloaded_file = os.path.join(temp_dir, files[0])

        if os.path.exists(downloaded_file):
            file_size_mb = os.path.getsize(downloaded_file) / (1024 * 1024)
            if file_size_mb > 49:
                bot.edit_message_text(
                    "حجم الفيديو كبير جداً ولا يمكن إرساله مباشرة عبر البوت (أكبر من ~50 ميجابايت).",
                    chat_id=message.chat.id,
                    message_id=status_msg.message_id,
                )
            else:
                with open(downloaded_file, "rb") as vid:
                    bot.send_video(message.chat.id, vid, reply_to_message_id=message.message_id)
                bot.delete_message(message.chat.id, status_msg.message_id)
        else:
            bot.edit_message_text(
                "تعذر العثور على ملف الفيديو بعد التحميل.",
                chat_id=message.chat.id,
                message_id=status_msg.message_id,
            )

    except Exception:
        bot.edit_message_text(
            "تعذر تحميل هذا الرابط حالياً. تأكد أن المنشور عام وأن الرابط صحيح.",
            chat_id=message.chat.id,
            message_id=status_msg.message_id,
        )
    finally:
        shutil.rmtree(temp_dir, ignore_errors=True)


bot.infinity_polling(skip_pending=True)
