import discord
from discord.ext import commands
import random
from utils import load_data, save_data


def setup(bot):

    @bot.command(name="deposit")
    async def deposit(ctx, character_name, amount: int):
        data = load_data()
        user_id = str(ctx.author.id)
        char = data.get(user_id, {}).get(character_name.lower())
        if not char:
            return await ctx.send("❌ Personnage introuvable.")
        if amount <= 0 or char["pocket_money"] < amount:
            return await ctx.send("❌ Montant invalide ou insuffisant.")
        char["pocket_money"] -= amount
        char["bank_money"] += amount
        save_data(data)
        await ctx.send(
            f"🏦 {character_name.title()} a déposé {amount}$ en banque.")

    @bot.command(name="withdraw")
    async def withdraw(ctx, character_name, amount: int):
        data = load_data()
        user_id = str(ctx.author.id)
        char = data.get(user_id, {}).get(character_name.lower())
        if not char:
            return await ctx.send("❌ Personnage introuvable.")
        if amount <= 0 or char["bank_money"] < amount:
            return await ctx.send("❌ Montant invalide ou insuffisant.")
        char["bank_money"] -= amount
        char["pocket_money"] += amount
        save_data(data)
        await ctx.send(
            f"🏦 {character_name.title()} a retiré {amount}$ de la banque.")

    @bot.command(name="generate")
    @commands.has_permissions(administrator=True)
    async def generate(ctx, character_name, amount: int):
        """Ajoute de l’argent à un personnage (ADMIN ONLY)"""
        data = load_data()
        user_id = str(ctx.author.id)
        char = data.get(user_id, {}).get(character_name.lower())
        if not char:
            return await ctx.send("❌ Personnage introuvable.")
        char["pocket_money"] += amount
        save_data(data)
        await ctx.send(f"💵 {amount}$ ajoutés à {character_name.title()}.")

    @bot.command(name="pay")
    async def pay(ctx, giver_name, target: discord.Member, receiver_name,
                  amount: int):
        """Un joueur paie un autre joueur"""
        data = load_data()
        giver_id = str(ctx.author.id)
        receiver_id = str(target.id)
        giver = data.get(giver_id, {}).get(giver_name.lower())
        receiver = data.get(receiver_id, {}).get(receiver_name.lower())

        if not giver:
            return await ctx.send("❌ Ton personnage n'existe pas.")
        if not receiver:
            return await ctx.send(f"❌ {target.mention} n’a pas ce personnage.")
        if giver["pocket_money"] < amount or amount <= 0:
            return await ctx.send("❌ Pas assez d’argent.")

        giver["pocket_money"] -= amount
        receiver["pocket_money"] += amount
        save_data(data)
        await ctx.send(
            f"💸 {giver_name.title()} a payé {amount}$ à {receiver_name.title()} ({target.mention})."
        )

    @bot.command(name="rob")
    async def rob(ctx, robber_name, target: discord.Member, victim_name):
        """Tente de voler un joueur"""
        data = load_data()
        robber_id = str(ctx.author.id)
        victim_id = str(target.id)
        robber = data.get(robber_id, {}).get(robber_name.lower())
        victim = data.get(victim_id, {}).get(victim_name.lower())

        if not robber:
            return await ctx.send("❌ Ton personnage n’existe pas.")
        if not victim:
            return await ctx.send(f"❌ {target.mention} n’a pas ce personnage.")

        if victim["pocket_money"] <= 0:
            return await ctx.send("❌ La victime n’a pas d’argent.")

        success = random.choice([True, False])
        if success:
            stolen = random.randint(1, victim["pocket_money"])
            victim["pocket_money"] -= stolen
            robber["pocket_money"] += stolen
            save_data(data)
            await ctx.send(
                f"🕵️ {robber_name.title()} a volé {stolen}$ à {victim_name.title()} ({target.mention}) !"
            )
        else:
            fine = 20
            robber["pocket_money"] = max(0, robber["pocket_money"] - fine)
            save_data(data)
            await ctx.send(
                f"🚨 {robber_name.title()} a raté le vol et a perdu {fine}$ en amende !"
            )
