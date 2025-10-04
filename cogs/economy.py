import discord
from discord.ext import commands
import random
from utils import get_user_char, save_user_char

def setup(bot):

    @bot.command(name="deposit")
    async def deposit(ctx, character_name, amount):
        """Déposer de l'argent à la banque"""
        user_id = str(ctx.author.id)
        char = get_user_char(user_id, character_name)
        if not char:
            return await ctx.send("❌ Personnage introuvable.")

        # Gestion du mot clé "all"
        if str(amount).lower() == "all":
            amount = char["pocket_money"]
        else:
            try:
                amount = int(amount)
            except ValueError:
                return await ctx.send("❌ Montant invalide.")

        if amount <= 0 or char["pocket_money"] < amount:
            return await ctx.send("❌ Montant invalide ou insuffisant.")

        char["pocket_money"] -= amount
        char["bank_money"] += amount
        save_user_char(user_id, character_name, char)
        await ctx.send(f"🏦 {character_name} a déposé {amount}$ en banque.")

    @bot.command(name="withdraw")
    async def withdraw(ctx, character_name, amount):
        """Retirer de l'argent de la banque"""
        user_id = str(ctx.author.id)
        char = get_user_char(user_id, character_name)
        if not char:
            return await ctx.send("❌ Personnage introuvable.")

        if str(amount).lower() == "all":
            amount = char["bank_money"]
        else:
            try:
                amount = int(amount)
            except ValueError:
                return await ctx.send("❌ Montant invalide.")

        if amount <= 0 or char["bank_money"] < amount:
            return await ctx.send("❌ Montant invalide ou insuffisant.")

        char["bank_money"] -= amount
        char["pocket_money"] += amount
        save_user_char(user_id, character_name, char)
        await ctx.send(f"🏦 {character_name} a retiré {amount}$ de la banque.")

    @bot.command(name="pay")
    async def pay(ctx, giver_name, target: discord.Member, receiver_name, amount):
        """Un joueur paie un autre joueur"""
        giver_id = str(ctx.author.id)
        receiver_id = str(target.id)
        giver = get_user_char(giver_id, giver_name)
        receiver = get_user_char(receiver_id, receiver_name)

        if not giver:
            return await ctx.send("❌ Ton personnage n'existe pas.")
        if not receiver:
            return await ctx.send(f"❌ {target.mention} n’a pas ce personnage.")

        if str(amount).lower() == "all":
            amount = giver["pocket_money"]
        else:
            try:
                amount = int(amount)
            except ValueError:
                return await ctx.send("❌ Montant invalide.")

        if giver["pocket_money"] < amount or amount <= 0:
            return await ctx.send("❌ Pas assez d’argent.")

        giver["pocket_money"] -= amount
        receiver["pocket_money"] += amount
        save_user_char(giver_id, giver_name, giver)
        save_user_char(receiver_id, receiver_name, receiver)
        await ctx.send(f"💸 {giver_name} a payé {amount}$ à {receiver_name} ({target.mention}).")

    @bot.command(name="rob")
    async def rob(ctx, robber_name, target: discord.Member, victim_name):
        """Tente de voler un joueur avec confirmation de la victime"""
        robber_id = str(ctx.author.id)
        victim_id = str(target.id)
        robber = get_user_char(robber_id, robber_name)
        victim = get_user_char(victim_id, victim_name)

        if not robber:
            return await ctx.send("❌ Ton personnage n’existe pas.")
        if not victim:
            return await ctx.send(f"❌ {target.mention} n’a pas ce personnage.")
        if victim["pocket_money"] <= 0:
            return await ctx.send("❌ La victime n’a pas d’argent.")

        # Demande de confirmation à la victime
        await ctx.send(f"{target.mention}, {robber_name} veut te voler. Tape ✅ pour accepter ou ❌ pour refuser. (15 secondes)")

        def check(m):
            return m.author == target and m.content in ["✅", "❌"]

        try:
            msg = await bot.wait_for("message", timeout=15.0, check=check)
        except:
            return await ctx.send("⏱️ Temps écoulé, le vol a été annulé.")

        if msg.content == "❌":
            return await ctx.send(f"🚫 {target.mention} a refusé le vol!")

        # Tentative de vol
        success = random.choice([True, False])
        if success:
            stolen = random.randint(1, victim["pocket_money"])
            victim["pocket_money"] -= stolen
            robber["pocket_money"] += stolen
            save_user_char(robber_id, robber_name, robber)
            save_user_char(victim_id, victim_name, victim)
            await ctx.send(f"🕵️ {robber_name} a volé {stolen}$ à {victim_name} ({target.mention}) !")
        else:
            fine = min(20, robber["pocket_money"])
            robber["pocket_money"] -= fine
            save_user_char(robber_id, robber_name, robber)
            await ctx.send(f"🚨 {robber_name} a raté le vol et a perdu {fine}$ en amende !")
