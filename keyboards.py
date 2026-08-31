from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

def main_menu():
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📱 SMS Gönder", callback_data="sms_gonder")],
        [InlineKeyboardButton(text="🔍 Kullanıcı Sorgula", callback_data="menu_sorgu")],
        [InlineKeyboardButton(text="🌐 IP Sorgu", callback_data="menu_ip")],
        [InlineKeyboardButton(text="🔓 Port Tara", callback_data="menu_port")],
        [InlineKeyboardButton(text="📊 İstatistik", callback_data="menu_istatistik")],
        [InlineKeyboardButton(text="❓ Yardım", callback_data="menu_yardim")]
    ])
    return keyboard