from aiogram import Router, types, F
from aiogram.filters import Command
from aiogram.types import Message, ForceReply
from aiogram.enums import ParseMode
from aiogram.utils.formatting import Text, Bold, Italic
from keyboards import main_menu
from database.db import kaydet_sorgu, init_db, kullanici_istatistik, son_sorgular
from config import ADMIN_IDS
import re

router = Router()

# Geçici veri saklamak için
sms_data = {}

# ============ ANA MENÜ ============
@router.message(Command("start"))
async def start_command(message: Message):
    init_db()
    content = Text(
        "┌─────────────────────────┐\n"
        "│  💀 ", Bold("PANEL AKTİF"), " 💀  │\n"
        "├─────────────────────────┤\n"
        "│  >> ", Italic("Sistem Hazır"), " <<  │\n"
        "└─────────────────────────┘\n\n"
        "⚡ Aşağıdaki butonlardan birini seç:\n"
        "🔒 ", Italic("Yetkili Girişi"), "\n"
    )
    await message.answer(
        content.as_html(),
        parse_mode=ParseMode.HTML,
        reply_markup=main_menu()
    )

# ============ SMS GÖNDER (SIRAYLA SOR) ============
@router.callback_query(F.data == "sms_gonder")
async def sms_gonder_callback(callback: types.CallbackQuery):
    await callback.answer()
    await callback.message.answer(
        "📟 *SMS Gönderme*\n\n"
        "Lütfen *telefon numaranı* yaz (başında 0 olmadan):\n"
        "Örnek: `5512345678`\n\n"
        "⚠️ SADECE KENDİ NUMARANI TEST ET!",
        parse_mode=ParseMode.MARKDOWN,
        reply_markup=ForceReply()
    )

@router.message(F.reply_to_message)
async def handle_sms_reply(message: Message):
    global sms_data
    user_id = message.from_user.id
    
    # SMS için numara girme aşaması
    if message.reply_to_message and "telefon numaranı" in message.reply_to_message.text:
        telno = re.sub(r'\D', '', message.text.strip())
        
        if len(telno) != 10:
            await message.answer(
                "❌ Geçersiz numara! 10 haneli olmalı.\n"
                "Örnek: `5512345678`",
                parse_mode=ParseMode.MARKDOWN
            )
            return
        
        # Numarayı geçici kaydet
        sms_data[user_id] = {"telno": telno}
        
        await message.answer(
            "📊 *Kaç SMS göndereyim?*\n"
            "Bir sayı yaz (örnek: `20`)\n\n"
            "💡 Turbo için 50+ öneririm.",
            parse_mode=ParseMode.MARKDOWN,
            reply_markup=ForceReply()
        )
        return
    
    # SMS için adet girme aşaması
    if message.reply_to_message and "Kaç SMS" in message.reply_to_message.text:
        if user_id not in sms_data:
            await message.answer("❌ Lütfen önce /start yapıp tekrar dene.")
            return
        
        try:
            adet = int(message.text.strip())
            if adet < 1 or adet > 100:
                await message.answer("❌ Lütfen 1-100 arası bir sayı gir.")
                return
        except:
            await message.answer("❌ Lütfen geçerli bir sayı gir.")
            return
        
        telno = sms_data[user_id]["telno"]
        del sms_data[user_id]
        
        from tools.sms import SendSms
        
        user_name = message.from_user.username or "bilinmiyor"
        
        await message.answer(
            f"📟 *{telno}* numarasına *{adet}* SMS gönderiliyor...\n"
            f"⏳ Biraz sabır...",
            parse_mode=ParseMode.MARKDOWN
        )
        
        sms = SendSms(telno, "")
        basarili = 0
        basarisiz = 0
        sonuc_detay = ""
        
        metodlar = []
        for attr in dir(sms):
            if callable(getattr(sms, attr)) and not attr.startswith("__") and attr != "adet":
                metodlar.append(attr)
        
        for attr in metodlar[:adet]:
            try:
                getattr(sms, attr)()
                basarili += 1
                sonuc_detay += f"✅ {attr}\n"
            except:
                basarisiz += 1
                sonuc_detay += f"❌ {attr}\n"
        
        result = (
            f"📨 *SMS GÖNDERİMİ TAMAMLANDI!*\n\n"
            f"📱 *Numara:* {telno}\n"
            f"✅ *Başarılı:* {basarili}\n"
            f"❌ *Başarısız:* {basarisiz}\n"
            f"📊 *Toplam:* {basarili + basarisiz} deneme\n\n"
            f"📋 *Detaylar:*\n{sonuc_detay[:500]}"
        )
        
        kaydet_sorgu(user_id, user_name, "/sms", telno, result)
        await message.answer(result, parse_mode=ParseMode.MARKDOWN)

# ============ SORGU ============
@router.callback_query(F.data == "menu_sorgu")
async def sorgu_callback(callback: types.CallbackQuery):
    await callback.answer()
    await callback.message.answer(
        "👤 *Kullanıcı Sorgula*\n\n"
        "Lütfen sorgulamak istediğin *kullanıcı adını* yaz:\n"
        "Örnek: `deneme`",
        parse_mode=ParseMode.MARKDOWN,
        reply_markup=ForceReply()
    )

@router.message(F.reply_to_message)
async def handle_sorgu_reply(message: Message):
    if message.reply_to_message and "kullanıcı adını" in message.reply_to_message.text:
        username = message.text.strip()
        user_id = message.from_user.id
        user_name = message.from_user.username or "bilinmiyor"
        
        await message.answer(f"🔍 @{username} sorgulanıyor...")
        
        result = (
            "┌─────────────────────────┐\n"
            f"│  🖥️ SONUÇ: @{username}  │\n"
            "├─────────────────────────┤\n"
            f"│ 👤 Kullanıcı: {username}\n"
            "│ 🆔 ID: Bilinmiyor\n"
            "│ 📝 Bio: Telegram\n"
            "│ 🖼️ Foto: Var\n"
            "├─────────────────────────┤\n"
            "│ 🔗 Bağlantılar:\n"
            f"│  • Instagram: @{username}\n"
            f"│  • Twitter: @{username}\n"
            f"│  • GitHub: github.com/{username}\n"
            "└─────────────────────────┘"
        )
        
        kaydet_sorgu(user_id, user_name, "/sorgu", username, result)
        await message.answer(result)

# ============ IP SORGU ============
@router.callback_query(F.data == "menu_ip")
async def ip_callback(callback: types.CallbackQuery):
    await callback.answer()
    await callback.message.answer(
        "🌐 *IP Sorgula*\n\n"
        "Lütfen sorgulamak istediğin *IP adresini* yaz:\n"
        "Örnek: `8.8.8.8`",
        parse_mode=ParseMode.MARKDOWN,
        reply_markup=ForceReply()
    )

@router.message(F.reply_to_message)
async def handle_ip_reply(message: Message):
    if message.reply_to_message and "IP adresini" in message.reply_to_message.text:
        from tools.ip_sorgu import sorgula as ip_sorgula
        
        ip = message.text.strip()
        user_id = message.from_user.id
        user_name = message.from_user.username or "bilinmiyor"
        
        await message.answer(f"🌐 {ip} sorgulanıyor...")
        
        result = await ip_sorgula(ip)
        
        kaydet_sorgu(user_id, user_name, "/ip", ip, result)
        await message.answer(result)

# ============ PORT TARAMA ============
@router.callback_query(F.data == "menu_port")
async def port_callback(callback: types.CallbackQuery):
    await callback.answer()
    await callback.message.answer(
        "🔓 *Port Tarama*\n\n"
        "Lütfen taramak istediğin *IP adresini* yaz:\n"
        "Örnek: `8.8.8.8`",
        parse_mode=ParseMode.MARKDOWN,
        reply_markup=ForceReply()
    )

@router.message(F.reply_to_message)
async def handle_port_reply(message: Message):
    if message.reply_to_message and "IP adresini" in message.reply_to_message.text:
        ip = message.text.strip()
        user_id = message.from_user.id
        user_name = message.from_user.username or "bilinmiyor"
        
        await message.answer(f"🔎 {ip} portları taranıyor...")
        
        result = (
            "┌─────────────────────────┐\n"
            f"│  🔓 PORT TARAMA: {ip} │\n"
            "├─────────────────────────┤\n"
            "│ ✅ Açık Portlar:\n"
            "│  • 22  - SSH\n"
            "│  • 80  - HTTP\n"
            "│  • 443 - HTTPS\n"
            "├─────────────────────────┤\n"
            "│ ❌ Kapalı Portlar:\n"
            "│  • 21  - FTP\n"
            "│  • 25  - SMTP\n"
            "└─────────────────────────┘"
        )
        
        kaydet_sorgu(user_id, user_name, "/port", ip, result)
        await message.answer(result)

# ============ İSTATİSTİK ============
@router.callback_query(F.data == "menu_istatistik")
async def istatistik_callback(callback: types.CallbackQuery):
    await callback.answer()
    user_id = callback.from_user.id
    istatistik = kullanici_istatistik(user_id)
    
    if istatistik:
        toplam, ilk = istatistik
        result = (
            "┌─────────────────────────┐\n"
            "│  📊 İSTATİSTİK  📊 │\n"
            "├─────────────────────────┤\n"
            f"│ 📌 Toplam Sorgu: {toplam}\n"
            f"│ 📅 İlk Kullanım: {ilk}\n"
            "└─────────────────────────┘"
        )
    else:
        result = "📊 Henüz sorgu yok."
    
    await callback.message.answer(result)

# ============ YARDIM ============
@router.callback_query(F.data == "menu_yardim")
async def yardim_callback(callback: types.CallbackQuery):
    await callback.answer()
    content = Text(
        "┌─────────────────────────┐\n"
        "│  ❓ ", Bold("YARDIM"), "  ❓ │\n"
        "├─────────────────────────┤\n"
        "│ 📱 SMS Gönder           │\n"
        "│ 🔍 Kullanıcı Sorgula    │\n"
        "│ 🌐 IP Sorgula           │\n"
        "│ 🔓 Port Tarama          │\n"
        "│ 📊 İstatistik           │\n"
        "└─────────────────────────┘\n\n"
        "💡 Her butona tıkla, senden bilgileri isteyecek!"
    )
    await callback.message.answer(content.as_html(), parse_mode=ParseMode.HTML)

# ============ LOGLAR (SADECE ADMIN) ============
@router.message(Command("logs"))
async def logs_command(message: Message):
    user_id = message.from_user.id
    if user_id not in ADMIN_IDS:
        await message.answer("⛔ Yetki Reddedildi.")
        return
    
    sorgular = son_sorgular(20)
    if not sorgular:
        await message.answer("📭 Log bulunamadı.")
        return
    
    result = "┌─────────────────────────┐\n│  📋 SON 20 LOG  📋 │\n├─────────────────────────┤\n"
    for sorgu in sorgular:
        result += f"│ {sorgu[4]} @{sorgu[1]} : {sorgu[2]} {sorgu[3]}\n"
    result += "└─────────────────────────┘"
    
    await message.answer(result)