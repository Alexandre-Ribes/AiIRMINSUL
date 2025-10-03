import discord
from discord.ext import commands
from keep_alive import keep_alive
import os
from dotenv import load_dotenv
import asyncio

import economy
import profile
import help_  # rename de help.py

# Charger les variables depuis le .env
load_dotenv()

# ===================== CONFIGURATION =====================
intents = discord.Intents.default()
intents.message_content = True
intents.members = True


# Utiliser une sous-classe pour setup_hook
class MyBot(commands.Bot):

    async def setup_hook(self):
        # Lance la boucle keep_alive_loop après que le bot soit prêt
        asyncio.create_task(self.keep_bot_alive_loop())

    async def keep_bot_alive_loop(self):
        """Boucle qui tourne en arrière-plan pour garder le bot actif"""
        await self.wait_until_ready()
        while not self.is_closed():
            print("🟢 Bot actif")
            await asyncio.sleep(240)  # toutes les 4 minutes


bot = MyBot(command_prefix="!", intents=intents, help_command=None)

# ===================== IMPORTS DES EXTENSIONS =====================
economy.setup(bot)
profile.setup(bot)
help_.setup(bot)

print("✅ Toutes les extensions ont été chargées")


# ===================== EVENEMENTS =====================
@bot.event
async def on_ready():
    print(f"{bot.user} est en ligne et prêt !")


# ===================== ERREURS GLOBALES =====================
@bot.event
async def on_command_error(ctx, error):
    if isinstance(error, commands.CommandNotFound):
        return
    elif isinstance(error, commands.MissingRequiredArgument):
        await ctx.send(
            "❌ Argument manquant. Tape `!help` pour voir les commandes.")
    elif isinstance(error, commands.BadArgument):
        await ctx.send("❌ Argument invalide. Vérifie ta commande.")
    elif isinstance(error, commands.MissingPermissions):
        await ctx.send("❌ Tu n’as pas la permission d’utiliser cette commande."
                       )
    else:
        print(f"Erreur: {error}")
        await ctx.send("❌ Une erreur s’est produite.")


# ===================== LANCEMENT =====================
if __name__ == "__main__":
    keep_alive()  # Lance le mini-serveur Flask pour UptimeRobot
    token = os.getenv("TOKEN")
    if not token:
        print("❌ Erreur : le token n'a pas été défini !")
    else:
        bot.run(token)
