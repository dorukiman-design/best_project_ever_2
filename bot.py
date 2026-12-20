from sqlite3 import connect
import discord
from discord.ext import commands
from logic import DB_Manager
from config import DATABASE, TOKEN

intents = discord.Intents.default()
intents.messages = True
intents.message_content = True

bot = commands.Bot(command_prefix='!', intents=intents)
manager = DB_Manager(DATABASE)

@bot.event
async def on_ready():
    print(f'Bot hazır! {bot.user} olarak giriş yapıldı.')

@bot.command(name='start')
async def start_command(ctx):
    await ctx.send("Esselamualeküm ve rahmedullah, ben ram fiyatlarını size olabilecek en uygun şekilde sunan bir discord botuyum. Kullanabileceğiniz komutlar için !info yazabilirsiniz.")
    await info(ctx)

@bot.command(name='info')
async def info(ctx):
    await ctx.send("""
Kullanabileceğiniz komutlar şunlardır:

!fiyat: Sizin belirlediğiniz bir fiyata göre uygun ramleri gösterir. Örnek kullanım: !fiyat 2000
!uretim_tarihi: Sizin belirlediğiniz bir üretim tarihine uygun ramleri gösterir. Örnek kullanım: !uretim_tarihi 1

Ayrıca, proje adını yazarak projeyle ilgili tüm bilgilere göz atabilirsiniz!""")

@bot.command(name="uretim_tarihi")
async def uretim_tarihi(ctx, yil: str):
    """Belirtilen üretim tarihine (yıla) uygun RAM fiyatlarını gösterir."""
    try:
        # Veri tabanına bağlan
        conn = connect("ram_price.db")
        cursor = conn.cursor()

        # Girilen yıla ait kayıtları getir (date sütununda örn: 1975.08 gibi ondalıklı yıllar olduğu için LIKE veya BETWEEN kullanıyoruz)
        cursor.execute(
            "SELECT id, date, price FROM ram_price WHERE CAST(date AS TEXT) LIKE ?",
            (f"{yil}%",)
        )
        sonuclar = cursor.fetchall()
        conn.close()

        if not sonuclar:
            await ctx.send(f"**{yil}** yılına ait bir RAM kaydı bulunamadı.")
            return

        # İlk 10 sonucu listele (Discord mesaj sınırını aşmamak için)
        mesaj = f"**{yil}** yılına ait RAM kayıtları (ilk {min(len(sonuclar), 10)} sonuç):\n"
        for ram_id, tarih, fiyat in sonuclar[:10]:
            mesaj += f"- **ID:** {ram_id} | **Tarih:** {tarih} | **Fiyat:** {fiyat:,.4f} $/MB\n"

        await ctx.send(mesaj)

    except Exception as e:
        await ctx.send(f"Bir hata oluştu: {e}")


@bot.command(name="uretim_tarihi")
async def uretim_tarihi(ctx, yil: str):
    """Belirtilen üretim tarihine (yıla) uygun RAM'leri ID, tarih ve fiyat bilgisiyle gösterir."""
    try:
        conn = connect("ram_price.db")
        cursor = conn.cursor()

        # Girilen değerin tam yıl mı yoksa kısmi başlangıç mı olduğuna göre sorgu
        if yil.isdigit() and len(yil) == 4:
            baslangic = int(yil)
            cursor.execute(
                "SELECT id, date, price FROM ram_price WHERE date >= ? AND date < ? ORDER BY id ASC",
                (baslangic, baslangic + 1)
            )
        else:
            cursor.execute(
                "SELECT id, date, price FROM ram_price WHERE CAST(date AS TEXT) LIKE ? ORDER BY id ASC",
                (f"{yil}%",)
            )

        sonuclar = cursor.fetchall()
        conn.close()

        if not sonuclar:
            await ctx.send(f"**{yil}** tarihine uygun RAM kaydı bulunamadı.")
            return

        mesaj = f"**{yil}** için RAM kayıtları (ilk {min(len(sonuclar), 10)} sonuç):\n"
        for ram_id, tarih, fiyat in sonuclar[:10]:
            mesaj += f"- **ID:** `{ram_id}` | **Tarih:** {tarih} | **Fiyat:** {fiyat:,.4f} $/MB\n"

        await ctx.send(mesaj)

    except Exception as e:
        await ctx.send(f"Bir hata oluştu: {e}")

bot.run(TOKEN)
