 
import aiohttp
import ipaddress

async def sorgula(ip: str) -> str:
    """IP sorgulama - ip-api.com ücretsiz API"""
    
    # IP geçerli mi kontrol et
    try:
        ipaddress.ip_address(ip)
    except ValueError:
        return "❌ Geçersiz IP adresi!"
    
    try:
        async with aiohttp.ClientSession() as session:
            url = f"http://ip-api.com/json/{ip}?fields=status,message,country,regionName,city,zip,lat,lon,timezone,isp,org,as,query"
            
            async with session.get(url, timeout=10) as response:
                data = await response.json()
                
                if data.get('status') == 'success':
                    result = (
                        "┌─────────────────────────┐\n"
                        f"│  🌐  IP SONUCU: {data.get('query', ip)}  │\n"
                        "├─────────────────────────┤\n"
                        f"│ 🌍 Ülke: {data.get('country', 'Bilinmiyor')}\n"
                        f"│ 📌 Bölge: {data.get('regionName', 'Bilinmiyor')}\n"
                        f"│ 🏙️ Şehir: {data.get('city', 'Bilinmiyor')}\n"
                        f"│ 📮 Posta: {data.get('zip', 'Bilinmiyor')}\n"
                        f"│ 📍 Koordinat: {data.get('lat', '?')}, {data.get('lon', '?')}\n"
                        f"│ ⏰ Zaman: {data.get('timezone', 'Bilinmiyor')}\n"
                        f"│ 📡 ISP: {data.get('isp', 'Bilinmiyor')}\n"
                        f"│ 🏢 Org: {data.get('org', 'Bilinmiyor')}\n"
                        f"│ 🔢 ASN: {data.get('as', 'Bilinmiyor')}\n"
                        "└─────────────────────────┘"
                    )
                else:
                    result = (
                        "┌─────────────────────────┐\n"
                        "│  ❌ IP SORGULAMA HATASI │\n"
                        "├─────────────────────────┤\n"
                        f"│ {data.get('message', 'Bilinmeyen hata')}\n"
                        "└─────────────────────────┘"
                    )
                return result
                
    except aiohttp.ClientError:
        return "❌ Bağlantı hatası! İnternet bağlantını kontrol et."
    except Exception as e:
        return f"❌ Hata: {str(e)[:50]}"