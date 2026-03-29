import os
import asyncio
from dotenv import load_dotenv

import discord
from discord.ext import commands

# Extensions
import economy, profile,admin, help_ , inventory

from keep_alive import keep_alive  # keep_alive.py
from utils import check_and_fix_database

import threading
# ===================== CHARGEMENT DES VARIABLES =====================
TOKEN = os.getenv("TOKEN")


# ===================== CONFIGURATION DU BOT =====================
intents = discord.Intents.default()
intents.message_content = True
intents.members = True

# ===================== TEST DE CONNEXION AU BOT =====================
async def test_discord_connection(token):
    """Teste si le token Discord est valide et si l'IP n'est pas bloquée."""
    import aiohttp

    url = "https://discord.com/api/v10/users/@me"
    headers = {"Authorization": f"Bot {token}"}

    async with aiohttp.ClientSession() as session:
        async with session.get(url, headers=headers) as resp:
            if resp.status == 200:
                data = await resp.json()
                print(f"✅ Connexion réussie : {data['username']}#{data['discriminator']}")
            elif resp.status == 429:
                print("⚠️ Rate limit ou Cloudflare bloqué (429)")
            else:
                print(f"❌ Impossible de se connecter à Discord (HTTP {resp.status})")


class MyBot(commands.Bot):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

    async def setup_hook(self):
        """Lance la boucle de keep_alive après que le bot soit prêt"""
        asyncio.create_task(self.keep_bot_alive_loop())

    async def keep_bot_alive_loop(self):
        """Boucle qui tourne en arrière-plan pour garder le bot actif"""
        await self.wait_until_ready()
        while not self.is_closed():
            print("🟢 Bot actif")
            await asyncio.sleep(240)  # toutes les 4 minutes


bot = MyBot(command_prefix="!", intents=intents, help_command=None)


# ===================== CHARGEMENT DES EXTENSIONS =====================
economy.setup(bot)
profile.setup(bot)
help_.setup(bot)
admin.setup(bot)
inventory.setup(bot)

print("✅ Toutes les extensions ont été chargées")


# ===================== EVENEMENTS =====================
@bot.event
async def on_ready():
    print(f"{bot.user} est en ligne et prêt !")
    bot.loop.create_task(economy.monthly_salary_task(bot))


# ===================== ERREURS GLOBALES =====================
@bot.event
async def on_command_error(ctx, error):
    if isinstance(error, commands.CommandNotFound):
        return
    elif isinstance(error, commands.MissingRequiredArgument):
        await ctx.send("❌ Argument manquant. Tape `!help` pour voir les commandes.")
    elif isinstance(error, commands.BadArgument):
        await ctx.send("❌ Argument invalide. Vérifie ta commande.")
    elif isinstance(error, commands.MissingPermissions):
        await ctx.send("❌ Tu n’as pas la permission d’utiliser cette commande.")
    else:
        print(f"Erreur: {error}")
        await ctx.send("❌ Une erreur s’est produite.")


# ===================== LANCEMENT =====================
if __name__ == "__main__":
    print(TOKEN)
    threading.Thread(target=keep_alive).start()
    if not TOKEN:
        print("❌ Erreur : le token n'a pas été défini !")
    else:
        print("🔎 Vérification automatique de Firestore...")
        check_and_fix_database()
        
        async def main():
            await test_discord_connection(TOKEN)
            await bot.start(TOKEN)

        asyncio.run(main())
