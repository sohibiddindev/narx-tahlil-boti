import requests
from bs4 import BeautifulSoup
import sqlite3
from datetime import datetime

def baza_yaratish():
    conn = sqlite3.connect("narxlar.db")
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS mahsulotlar (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nomi TEXT,
            narx TEXT,
            url TEXT,
            vaqt TEXT
        )
    """)
    conn.commit()
    conn.close()
    print("Baza tayyor!")

def narx_olish():
    url = "https://www.olx.uz/elektronika/"
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
    
    response = requests.get(url, headers=headers)
    soup = BeautifulSoup(response.text, "html.parser")
    
    mahsulotlar = soup.find_all("div", class_="css-1sw3lwy")
    
    if not mahsulotlar:
        mahsulotlar = soup.find_all("div", {"data-cy": "l-card"})
    
    conn = sqlite3.connect("narxlar.db")
    cursor = conn.cursor()
    
    count = 0
    for m in mahsulotlar[:10]:
        nomi = m.find("h6") or m.find("h4") or m.find("h3")
        narx = m.find("p", class_="css-tyui9s") or m.find("span", string=lambda t: t and "so'm" in t.lower() if t else False)
        
        nomi_text = nomi.text.strip() if nomi else "Noma'lum"
        narx_text = narx.text.strip() if narx else "Narx ko'rsatilmagan"
        
        cursor.execute("INSERT INTO mahsulotlar (nomi, narx, url, vaqt) VALUES (?, ?, ?, ?)",
                      (nomi_text, narx_text, url, datetime.now().strftime("%Y-%m-%d %H:%M")))
        
        print(f"{count+1}. {nomi_text} | {narx_text}")
        count += 1
    
    conn.commit()
    conn.close()
    print(f"\nJami {count} ta mahsulot bazaga saqlandi!")

baza_yaratish()
narx_olish()