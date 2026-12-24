import os, time
from collections import defaultdict
import telebot
from telebot.types import ChatPermissions

TOKEN = os.getenv("BOT_TOKEN")
bot = telebot.TeleBot(TOKEN)

user_msgs = defaultdict(list)
warnings = defaultdict(int)

def is_admin(chat_id, user_id):
    try:
        m = bot.get_chat_member(chat_id, user_id)
        return m.status in ['administrator', 'creator']
    except:
        return False

@bot.message_handler(content_types=['new_chat_members'])
def welcome(message):
    for user in message.new_chat_members:
        bot.send_message(message.chat.id, f"هلا فيك يا {user.first_name} نورت القروب")

@bot.message_handler(content_types=['text', 'photo', 'video', 'sticker', 'animation'])
def protect(message):
    if message.chat.type not in ['group', 'supergroup']:
        return
    if not message.from_user:
        return
    if is_admin(message.chat.id, message.from_user.id):
        return
    text = message.text or message.caption or ""
    if "http://" in text or "https://" in text or "t.me/" in text or "www." in text:
        try:
            bot.delete_message(message.chat.id, message.message_id)
            bot.send_message(message.chat.id, f"يا {message.from_user.first_name} الروابط ممنوعة")
        except:
            pass
        return
    now = time.time()
    uid = message.from_user.id
    user_msgs[uid] = [t for t in user_msgs[uid] if now - t < 10]
    user_msgs[uid].append(now)
    if len(user_msgs[uid]) > 5:
        try:
            bot.delete_message(message.chat.id, message.message_id)
            bot.restrict_chat_member(message.chat.id, uid, ChatPermissions(can_send_messages=False), until_date=int(now+300))
            bot.send_message(message.chat.id, f"تم كتم {message.from_user.first_name} 5 دقايق بسبب الازعاج")
            user_msgs[uid] = []
        except:
            pass

@bot.message_handler(commands=['ban'])
def ban(message):
    if not is_admin(message.chat.id, message.from_user.id):
        return
    if message.reply_to_message:
        bot.ban_chat_member(message.chat.id, message.reply_to_message.from_user.id)
        bot.reply_to(message, "تم حظر العضو")

@bot.message_handler(commands=['mute'])
def mute(message):
    if not is_admin(message.chat.id, message.from_user.id):
        return
    if message.reply_to_message:
        bot.restrict_chat_member(message.chat.id, message.reply_to_message.from_user.id, ChatPermissions(can_send_messages=False))
        bot.reply_to(message, "تم كتم العضو")

@bot.message_handler(commands=['unmute'])
def unmute(message):
    if not is_admin(message.chat.id, message.from_user.id):
        return
    if message.reply_to_message:
        bot.restrict_chat_member(message.chat.id, message.reply_to_message.from_user.id, ChatPermissions(can_send_messages=True, can_send_media_messages=True, can_send_other_messages=True))
        bot.reply_to(message, "تم فك الكتم")

@bot.message_handler(commands=['start'])
def start(message):
    bot.reply_to(message, "انا بوت حماية القروبات ضيفني لقروبك وخليني مشرف")

print("البوت شغال...")
bot.infinity_polling()
