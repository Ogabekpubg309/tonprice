import requests
import time
import random
from telebot import TeleBot

# 🔹 Demo token
BOT_TOKEN = "8463402209:AAEInsBcOlnDmdls7MLAuOGvyMI6KoxHRiM"
CHANNEL_USERNAME = "@TonPriceDurov"

bot = TeleBot(BOT_TOKEN, parse_mode="HTML")

# 🔹 Foydalanuvchi alertlari
user_alerts = {}

# 🔹 TON narxini olish
def get_ton_price():
    try:
        url = "https://api.coingecko.com/api/v3/simple/price?ids=the-open-network&vs_currencies=usd"
        res = requests.get(url, timeout=10)
        data = res.json()
        return float(data["the-open-network"]["usd"])
    except Exception as e:
        print("❌ Internet yoki API xato:", e)
        return None

# 🔹 Kanalga narx yuborish
def send_price():
    price = get_ton_price()
    if price:
        text = f"💎: {price}$"
        try:
            bot.send_message(CHANNEL_USERNAME, text)
            print("✅ Kanalga yuborildi:", text)
        except Exception as e:
            print("❌ Yuborishda xato:", e)
    return price

# 🔹 /start buyrug‘i
@bot.message_handler(commands=['start'])
def start_message(msg):
    bot.reply_to(msg,
        "👋 Salom! Men TON narx botman.\n\n"
        "Buyruqlar:\n"
        "• /ton — hozirgi TON narxini bilish\n"
        "• /alert <narx> — belgilangan narxga yetganda ogohlantirish\n\n"
        f"📢 Yangiliklar: {CHANNEL_USERNAME}"
    )

# 🔹 /ton buyrug‘i
@bot.message_handler(commands=['ton'])
def send_current_price(msg):
    price = get_ton_price()
    if price:
        bot.reply_to(msg, f"💰 TON hozirgi narxi: <b>{price}$</b>")
    else:
        bot.reply_to(msg, "❌ Narxni olishda xato bo‘ldi.")

# 🔹 /alert buyrug‘i
@bot.message_handler(commands=['alert'])
def set_alert(msg):
    parts = msg.text.split()
    if len(parts) != 2:
        bot.reply_to(msg, "Foydalanish: /alert <narx>\nMasalan: /alert 5.2")
        return
    try:
        target = float(parts[1])
        user_alerts[msg.from_user.id] = target
        bot.reply_to(msg, f"🔔 Ogohlantirish o‘rnatildi: {target}$ ga yetganda sizga yozaman.")
    except ValueError:
        bot.reply_to(msg, "❌ Iltimos, to‘g‘ri raqam kiriting.")

# 🔹 Bitta sikl ichida ham kanalga narx yuborish, ham alert tekshirish
def main_loop():
    count = 0
    while True:
        # 1) Kanalga narx yuborish
        price = send_price()
        count += 1
        if count % 10 == 0:
            global bot
            bot = TeleBot(BOT_TOKEN, parse_mode="HTML")
        
        # 2) Alertlarni tekshirish
        if price:
            to_remove = []
            for uid, target in user_alerts.items():
                if price >= target:
                    try:
                        bot.send_message(uid, f"🚨 TON narxi {price}$ ga yetdi! (so‘ralgan: {target}$)")
                        to_remove.append(uid)
                    except Exception as e:
                        print("❌ Foydalanuvchiga yuborishda xato:", e)
            for uid in to_remove:
                user_alerts.pop(uid, None)

        # 3) Tasodifiy 1–3 daqiqa kutish
        wait_time = random.randint(60, 180)
        print(f"⏳ Keyingi yuborish {wait_time // 60} daqiqa {wait_time % 60} soniyadan so‘ng...")
        time.sleep(wait_time)

print("🚀 Bot ishga tushdi!")
# Pydroid 3 da polling + loop birga ishlaydi
import threading
threading.Thread(target=bot.polling, kwargs={"none_stop": True}, daemon=True).start()
main_loop()