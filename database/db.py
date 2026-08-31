import sqlite3
import datetime
from pathlib import Path

# Veritabanı dosyasının yolu
DB_PATH = Path(__file__).parent.parent / "sorgular.db"

def init_db():
    """Veritabanını oluştur"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Sorgular tablosu
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS sorgular (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            username TEXT,
            komut TEXT,
            sorgu TEXT,
            sonuc TEXT,
            tarih TEXT
        )
    ''')
    
    # Kullanıcılar tablosu
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS kullanicilar (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER UNIQUE,
            username TEXT,
            ilk_kullanim TEXT,
            toplam_sorgu INTEGER DEFAULT 0
        )
    ''')
    
    conn.commit()
    conn.close()
    print("✅ Veritabanı oluşturuldu!")

def kaydet_sorgu(user_id, username, komut, sorgu, sonuc):
    """Sorguyu veritabanına kaydet"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    tarih = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    # sonuc'u string'e çevir (tuple ise)
    if isinstance(sonuc, tuple):
        sonuc = str(sonuc)
    
    # Sorguyu kaydet
    cursor.execute('''
        INSERT INTO sorgular (user_id, username, komut, sorgu, sonuc, tarih)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (user_id, username, komut, sorgu, sonuc, tarih))
    
    # Kullanıcıyı güncelle veya ekle
    cursor.execute('''
        INSERT INTO kullanicilar (user_id, username, ilk_kullanim, toplam_sorgu)
        VALUES (?, ?, ?, 1)
        ON CONFLICT(user_id) DO UPDATE SET
            toplam_sorgu = toplam_sorgu + 1
    ''', (user_id, username, tarih))
    
    conn.commit()
    conn.close()

def son_sorgular(limit=10):
    """Son sorguları getir"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT user_id, username, komut, sorgu, tarih 
        FROM sorgular 
        ORDER BY id DESC 
        LIMIT ?
    ''', (limit,))
    
    results = cursor.fetchall()
    conn.close()
    return results

def kullanici_istatistik(user_id):
    """Kullanıcı istatistiklerini getir"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT toplam_sorgu, ilk_kullanim 
        FROM kullanicilar 
        WHERE user_id = ?
    ''', (user_id,))
    
    result = cursor.fetchone()
    conn.close()
    return result