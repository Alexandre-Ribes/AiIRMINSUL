import discord
from discord.ext import commands
import random
import re
import asyncio
from utils import get_user_char, save_user_char
import datetime

def extract_quotes(text):
    """Extrait tout ce qui est entre guillemets doubles ("...")"""
    return re.findall(r'"([^"]+)"', text)


def setup(bot):

    @bot.command(
        name="deposit",
        help='Dépose de l’argent à la banque.\nExemple : !deposit "TEST A" 200 ou !deposit "TEST A" all'
    )
    async def deposit(ctx, *, args):
        """Déposer de l'argent à la banque"""
        parts = extract_quotes(args)
        if len(parts) < 1:
            return await ctx.send('❌ Utilise : `!deposit "Nom du perso" <montant|all>`')

        character_name = parts[0]
        amount_part = args.replace(f'"{character_name}"', "").strip()
        user_id = str(ctx.author.id)
        char = get_user_char(user_id, character_name)

        if not char:
            return await ctx.send("❌ Personnage introuvable.")

        if amount_part.lower() == "all":
            amount = char["pocket_money"]
        else:
            try:
                amount = int(amount_part)
            except ValueError:
                return await ctx.send("❌ Montant invalide.")

        if amount <= 0 or char["pocket_money"] < amount:
            return await ctx.send("❌ Montant invalide ou insuffisant.")

        char["pocket_money"] -= amount
        char["bank_money"] += amount
        save_user_char(user_id, character_name, char)
        await ctx.send(f"🏦 **{character_name}** a déposé {amount}$ en banque.")

    # ----------------------------------------------------

    @bot.command(
        name="withdraw",
        help='Retire de l’argent de la banque.\nExemple : !withdraw "TEST A" 100 ou !withdraw "TEST A" all'
    )
    async def withdraw(ctx, *, args):
        """Retirer de l'argent de la banque"""
        parts = extract_quotes(args)
        if len(parts) < 1:
            return await ctx.send('❌ Utilise : `!withdraw "Nom du perso" <montant|all>`')

        character_name = parts[0]
        amount_part = args.replace(f'"{character_name}"', "").strip()
        user_id = str(ctx.author.id)
        char = get_user_char(user_id, character_name)

        if not char:
            return await ctx.send("❌ Personnage introuvable.")

        if amount_part.lower() == "all":
            amount = char["bank_money"]
        else:
            try:
                amount = int(amount_part)
            except ValueError:
                return await ctx.send("❌ Montant invalide.")

        if amount <= 0 or char["bank_money"] < amount:
            return await ctx.send("❌ Montant invalide ou insuffisant.")

        char["bank_money"] -= amount
        char["pocket_money"] += amount
        save_user_char(user_id, character_name, char)
        await ctx.send(f"🏦 **{character_name}** a retiré {amount}$ de la banque.")

    # ----------------------------------------------------

    @bot.command(
        name="pay",
        help='Permet de payer un autre joueur.\nExemple : !pay "TEST A" @User "TEST B" 150'
    )
    async def pay(ctx, *, args):
        """Un joueur paie un autre joueur"""
        parts = extract_quotes(args)
        if len(parts) < 2:
            return await ctx.send('❌ Utilise : `!pay "Ton perso" @User "Son perso" <montant|all>`')

        giver_name, receiver_name = parts[:2]
        rest = args
        for p in parts:
            rest = rest.replace(f'"{p}"', "")
        mentions = ctx.message.mentions
        if not mentions:
            return await ctx.send("❌ Mentionne la personne à payer.")

        target = mentions[0]
        amount_part = rest.replace(target.mention, "").strip()

        giver_id = str(ctx.author.id)
        receiver_id = str(target.id)
        giver = get_user_char(giver_id, giver_name)
        receiver = get_user_char(receiver_id, receiver_name)

        if not giver:
            return await ctx.send("❌ Ton personnage n'existe pas.")
        if not receiver:
            return await ctx.send(f"❌ {target.mention} n’a pas ce personnage.")

        if amount_part.lower() == "all":
            amount = giver["pocket_money"]
        else:
            try:
                amount = int(amount_part)
            except ValueError:
                return await ctx.send("❌ Montant invalide.")

        if giver["pocket_money"] < amount or amount <= 0:
            return await ctx.send("❌ Pas assez d’argent.")

        giver["pocket_money"] -= amount
        receiver["pocket_money"] += amount
        save_user_char(giver_id, giver_name, giver)
        save_user_char(receiver_id, receiver_name, receiver)
        await ctx.send(f"💸 **{giver_name}** a payé {amount}$ à **{receiver_name}** ({target.mention}).")


    # ----------------------------------------------------

    @bot.command(
        name="buy",
        help='Permet d’acheter un objet (confirmation requise).\nExemple : !buy "TEST A" 250'
    )
    async def buy(ctx, *, args):
        """Permet d'acheter quelque chose avec confirmation"""
        quotes = extract_quotes(args)
        if not quotes:
            return await ctx.send('❌ Utilise : `!buy "Nom du personnage" <montant>`')

        character_name = quotes[0]
        remaining = args.replace(f'"{character_name}"', '').strip()

        try:
            amount = int(remaining.split()[0])
        except (ValueError, IndexError):
            return await ctx.send("❌ Montant invalide. Ex : `!buy \"TEST A\" 250`")

        if amount <= 0:
            return await ctx.send("❌ Le montant doit être positif.")

        user_id = str(ctx.author.id)
        char = get_user_char(user_id, character_name)
        if not char:
            return await ctx.send(f"❌ Le personnage **{character_name}** n'existe pas.")

        if char.get("pocket_money", 0) < amount:
            return await ctx.send(f"❌ {character_name} n’a pas assez d’argent (disponible : {char.get('pocket_money', 0)}$).")

        await ctx.send(f"{ctx.author.mention}, confirme l'achat de **{amount}$** avec **{character_name}** ?\n✅ pour confirmer, ❌ pour annuler (15 secondes).")

        def check(m):
            return m.author == ctx.author and m.channel == ctx.channel and m.content in ["✅", "❌"]

        try:
            reply = await bot.wait_for("message", timeout=15.0, check=check)
        except asyncio.TimeoutError:
            return await ctx.send("⏱️ Temps écoulé, achat annulé.")

        if reply.content == "❌":
            return await ctx.send("❌ Achat annulé.")

        char["pocket_money"] -= amount
        save_user_char(user_id, character_name, char)

        await ctx.send(f"✅ Achat confirmé ! **{character_name}** a dépensé **{amount}$**.\n💰 Nouveau solde : {char['pocket_money']}$")

    # ----------------------------------------------------

    @bot.command(name="set_salary",help='Definir le salaire d un personnage.\nExemple: !set_salary "TEST A" 500')
    async def det_salary(ctx, *,args):
        parts = extract_quotes(args)
        if not parts:
            return await ctx.send('Utilise : `!set_salary "Nom du perso" <montant>`')
        
        character_name = parts[0]
        remaining = args.replace(f'"{character_name}"', '').strip()


        try:
            salary = int(remaining.split()[0])
        except (ValueError, IndexError):
            return await ctx.send("❌ Montant invalide. Ex : `!set_salary \"TEST A\" 500`")

        if salary < 0:
            return await ctx.send("❌ Le salaire ne peut pas être négatif.")

        user_id = str(ctx.author.id)
        char = get_user_char(user_id, character_name)
        if not char:
            return await ctx.send(f"❌ Le personnage **{character_name}** n'existe pas.")

        char["Salaire"] = salary
        save_user_char(user_id, character_name, char)
        await ctx.send(f"💼 Le salaire de **{character_name}** a été défini à **{salary}$**.")


async def monthly_salary_task(bot):
    await bot.wait_until_ready()

    while not bot.is_closed():
        now = datetime.datetime.now()
        current_month = f"{now.year}-{now.month}"

        if now.day == 1:
            all_users_chars = get_all_user_chars()

            for user_id, chars in all_users_chars.items():
                for char in chars:
                    salaire = char.get("Salaire", 0)
                    last_paid = char.get("last_salary_month")

                    if salaire > 0 and last_paid != current_month:
                        char["bank_money"] += salaire
                        char["last_salary_month"] = current_month
                        save_user_char(user_id, char["nom"], char)

        await asyncio.sleep(3600)  # vérifie chaque heure