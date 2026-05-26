import telebot
import sqlite3
import requests
from bs4 import BeautifulSoup
from datetime import datetime
import schedule
import time
import threading

TOKEN = "8858414715:AAHh2QZu40Fw-TAb3nSyD0SsHVd58xsfGrE"
bot = telebot.TeleBot(TOKEN)

ADMIN_ID = None  # /start bosganda to'ldiriladi

def narx_olish_olx():
    url = "https://www.olx.uz/elektronika/"
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
    response = requests.get(url, headers=headers)
    soup = BeautifulSoup(response.text, "html.parser")
    mahsulotlar = soup.find_all("div", {"data-cy": "l-card"})
    natija = []
    for m in mahsulotlar[:5]:
        nomi = m.find("h6") or m.find("h4") or m.find("h3")
        nomi_text = nomi.text.strip() if nomi else "Noma'lum"
        natija.append(("OLX.uz", nomi_text))
    return natija

def narx_olish_uzum():
    url = "https://uzum.uz/uz/category/smartfony-i-telefony"
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
    try:
        response = requests.get(url, headers=headers, timeout=10)
        soup = BeautifulSoup(response.text, "html.parser")
        mahsulotlar = soup.find_all("span", class_="product-title")
        natija = []
        for m in mahsulotlar[:5]:
            natija.append(("Uzum.uz", m.text.strip()))
        if not natija:
            natija.append(("Uzum.uz", "Ma'lumot topilmadi"))
        return natija
    except:
        return [("Uzum.uz", "Ulanib bo'lmadi")]

def bazaga_saqlash(sayt, nomi):
    conn = sqlite3.connect("narxlar.db")
    cursor = conn.cursor()
    cursor.execute("INSERT INTO mahsulotlar (nomi, narx, url, vaqt) VALUES (?, ?, ?, ?)",
                  (nomi, "Kuzatilmoqda", sayt, datetime.now().strftime("%Y-%m-%d %H:%M")))
    conn.commit()
    conn.close()

def avtomatik_hisobot():
    global ADMIN_ID
    if ADMIN_ID:
        olx = narx_olish_olx()
        uzum = narx_olish_uzum()
        
        xabar = "🤖 AVTOMATIK HISOBOT\n"
        xabar += f"🕐 {datetime.now().strftime('%Y-%m-%d %H:%M')}\n\n"
        
        xabar += "📦 OLX.uz:\n"
        for sayt, nom in olx:
            xabar += f"• {nom[:40]}\n"
            bazaga_saqlash(sayt, nom)
        
        xabar += "\n🛍 Uzum.uz:\n"
        for sayt, nom in uzum:
            xabar += f"• {nom[:40]}\n"
        
        bot.send_message(ADMIN_ID, xabar)
        print(f"Avtomatik hisobot yuborildi: {datetime.now()}")

def scheduler_thread():
    schedule.every(1).hours.do(avtomatik_hisobot)
    while True:
        schedule.run_pending()
        time.sleep(60)

@bot.message_handler(commands=["start"])
def start(message):
    global ADMIN_ID
    ADMIN_ID = message.chat.id
    bot.reply_to(message,
        "👋 Salom! Men Narx Tahlil Botman!\n\n"
        "📊 Buyruqlar:\n"
        "/narxlar - OLX + Uzum mahsulotlar\n"
        "/baza - Baza statistikasi\n"
        "/hisobot - Hozir hisobot ol\n"
        "/avtomatik - Har soatda xabar yoq/yoq\n"
        "/yordam - Yordam"
    )

@bot.message_handler(commands=["narxlar"])
def narxlar(message):
    bot.reply_to(message, "⏳ Ma'lumot olyapman...")
    
    olx = narx_olish_olx()
    uzum = narx_olish_uzum()
    
    xabar = "📊 So'nggi mahsulotlar:\n\n"
    xabar += "🟠 OLX.uz:\n"
    for i, (sayt, nom) in enumerate(olx, 1):
        xabar += f"{i}. {nom[:50]}\n"
    
    xabar += "\n🟣 Uzum.uz:\n"
    for i, (sayt, nom) in enumerate(uzum, 1):
        xabar += f"{i}. {nom[:50]}\n"
    
    xabar += f"\n🕐 {datetime.now().strftime('%Y-%m-%d %H:%M')}"
    bot.reply_to(message, xabar)

@bot.message_handler(commands=["hisobot"])
def hisobot(message):
    global ADMIN_ID
    ADMIN_ID = message.chat.id
    avtomatik_hisobot()
    bot.reply_to(message, "✅ Hisobot yuborildi!")

@bot.message_handler(commands=["baza"])
def baza(message):
    conn = sqlite3.connect("narxlar.db")
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM mahsulotlar")
    son = cursor.fetchone()[0]
    cursor.execute("SELECT vaqt FROM mahsulotlar ORDER BY id DESC LIMIT 1")
    oxirgi = cursor.fetchone()
    conn.close()
    
    xabar = f"📦 Baza statistikasi:\n\n"
    xabar += f"Jami mahsulotlar: {son} ta\n"
    if oxirgi:
        xabar += f"Oxirgi yangilanish: {oxirgi[0]}"
    bot.reply_to(message, xabar)

@bot.message_handler(commands=["avtomatik"])
def avtomatik(message):
    global ADMIN_ID
    ADMIN_ID = message.chat.id
    t = threading.Thread(target=scheduler_thread, daemon=True)
    t.start()
    bot.reply_to(message, "✅ Avtomatik rejim yoqildi! Har soatda hisobot olasiz.")

@bot.message_handler(commands=["yordam"])
def yordam(message):
    bot.reply_to(message,
        "📖 Yordam:\n\n"
        "/narxlar - OLX va Uzum'dan narxlar\n"
        "/hisobot - Hoziroq hisobot\n"
        "/baza - Baza statistikasi\n"
        "/avtomatik - Har soatda avtomatik\n"
        "/start - Boshlash"
    )

print("✅ Bot ishga tushdi!")
bot.polling()