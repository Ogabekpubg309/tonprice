import requests
import time
from telebot import TeleBot

# 🔹 Telegram bot tokeningizni kiriting
BOT_TOKEN = "8463402209:AAEInsBcOlnDmdls7MLAuOGvyMI6KoxHRiM"  # bu joyga tokeningizni yozasiz

# 🔹 Kanal username (masalan: "@nwdeve_owner")
CHANNEL_USERNAME = "@TonPriceDurov"

# 🔹 Botni ishga tushiramiz
bot = TeleBot(BOT_TOKEN)

def get_ton_price():
    """CoinGecko API orqali TON narxini olish"""
    url = "https://api.coingecko.com/api/v3/simple/price?ids=the-open-network&vs_currencies=usd"
    try:
        response = requests.get(url)
        data = response.json()
        ton_price = data["the-open-network"]["usd"]
        return ton_price
    except Exception as e:
        print("Xatolik:", e)
        return None

def send_price():
    """TON narxini kanalga yuborish"""
    price = get_ton_price()
    if price:
        text = f"💰 TON narxi: {price} USD"
        try:
            bot.send_message(CHANNEL_USERNAME, text)
            print("✅ Kanalga yuborildi:", text)
        except Exception as e:
            print("❌ Yuborishda xatolik:", e)
    else:
        print("❌ Narxni olishda muammo yuz berdi")

# 🔁 Botni cheksiz aylantiramiz
while True:
    send_price()
    time.sleep(180)  # 180 soniya = 3 daqiqa
