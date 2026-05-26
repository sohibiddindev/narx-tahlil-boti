import sqlite3
import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime

def malumot_korish():
    conn = sqlite3.connect("narxlar.db")
    
    df = pd.read_sql_query("SELECT * FROM mahsulotlar", conn)
    conn.close()
    
    print("=== BAZADAGI MA'LUMOTLAR ===")
    print(f"Jami yozuvlar: {len(df)}")
    print("\nSo'nggi 10 ta mahsulot:")
    print(df[["id", "nomi", "narx", "vaqt"]].to_string(index=False))
    
    return df

def grafik_chizish(df):
    plt.figure(figsize=(12, 6))
    
    # Mahsulot nomlari (qisqartirish)
    nomlar = [n[:20] + "..." if len(n) > 20 else n for n in df["nomi"]]
    
    plt.barh(nomlar, range(len(nomlar)), color="steelblue")
    plt.xlabel("Tartib raqam")
    plt.title(f"OLX.uz mahsulotlar - {datetime.now().strftime('%Y-%m-%d')}")
    plt.tight_layout()
    plt.savefig("grafik.png")
    plt.show()
    print("\nGrafik 'grafik.png' fayliga saqlandi!")

df = malumot_korish()
grafik_chizish(df)