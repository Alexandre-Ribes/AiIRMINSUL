import os
import asyncio
from dotenv import load_dotenv

import discord
from discord.ext import commands

# Extensions
import economy, profile,admin, help_

from keep_alive import keep_alive  # keep_alive.py

import firebase_admin
from firebase_admin import credentials, db

def check_and_fix_database():
    print("🔍 Vérification de la base de données Firebase...")

    ref = db.reference("/users")
    users_data = ref.get()

    if not users_data:
        print("⚠️ Aucun utilisateur trouvé dans la base.")
        return

    updated_count = 0

    for user_id, user_data in users_data.items():
        chars_ref = db.reference(f"/users/{user_id}/characters")
        characters = user_data.get("characters", {})

        for char_name, char_data in characters.items():
            # Valeurs par défaut attendues
            default_fields = {
                "nom": char_name.upper(),
                "pocket_money": 0,
                "bank_money": 0,
                "affiliation": "",
                "inventory": {}
            }

            modified = False

            for key, default_value in default_fields.items():
                if key not in char_data:
                    print(f"🩹 Ajout du champ manquant '{key}' pour {char_name} (user {user_id})")
                    char_data[key] = default_value
                    modified = True

            # Mise à jour dans Firebase uniquement si nécessaire
            if modified:
                chars_ref.child(char_name).update(char_data)
                updated_count += 1

    print(f"✅ Vérification terminée : {updated_count} personnage(s) mis à jour.")

# ===================== CHARGEMENT DES VARIABLES =====================
load_dotenv()
TOKEN = os.getenv("TOKEN")


# ===================== CONFIGURATION DU BOT =====================
intents = discord.Intents.default()
intents.message_content = True
intents.members = True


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
    keep_alive()  # Lance le mini-serveur Flask pour UptimeRobot
    check_and_fix_database()
    if not TOKEN:
        print("❌ Erreur : le token n'a pas été défini !")
    else:
        bot.run(TOKEN)
