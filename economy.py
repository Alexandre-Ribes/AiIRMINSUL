import discord
from discord.ext import commands
import random
import re
from utils import get_user_char, save_user_char


def extract_quotes(text):
    """Extrait tout ce qui est entre guillemets doubles ("...")"""
    return re.findall(r'"([^"]+)"', text)


def setup(bot):

    @bot.command(name="deposit")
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

    @bot.command(name="withdraw")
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

    @bot.command(name="pay")
    async def pay(ctx, *, args):
        """Un joueur paie un autre joueur"""
        # Format attendu : !pay "Nom du perso" @User "Nom du perso" <montant>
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

    @bot.command(name="rob")
    async def rob(ctx, *, args):
        """Tente de voler un joueur avec confirmation"""
        # Format : !rob "Ton perso" @User "Son perso"
        parts = extract_quotes(args)
        if len(parts) < 2:
            return await ctx.send('❌ Utilise : `!rob "Ton perso" @User "Son perso"`')

        robber_name, victim_name = parts[:2]
        mentions = ctx.message.mentions
        if not mentions:
            return await ctx.send("❌ Mentionne la victime à voler.")
        target = mentions[0]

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

        await ctx.send(f"{target.mention}, **{robber_name}** veut te voler. Tape ✅ pour accepter ou ❌ pour refuser. (15 secondes)")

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
            await ctx.send(f"🕵️ **{robber_name}** a volé {stolen}$ à **{victim_name}** ({target.mention}) !")
        else:
            fine = min(20, robber["pocket_money"])
            robber["pocket_money"] -= fine
            save_user_char(robber_id, robber_name, robber)
            await ctx.send(f"🚨 **{robber_name}** a raté le vol et a perdu {fine}$ en amende !")


    @bot.command(name="buy")
    async def buy(ctx, *, args):
        """
        Permet d'acheter quelque chose (confirme avant de retirer l'argent)
        Usage : !buy "Nom du personnage" 250
        """
        quotes = extract_quotes(args)
        if not quotes:
            return await ctx.send('❌ Utilise : `!buy "Nom du personnage" <montant>`')

        character_name = quotes[0]

        # Supprimer le nom cité pour isoler le montant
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
            return await ctx.send(
                f"❌ {character_name} n’a pas assez d’argent (disponible : {char.get('pocket_money', 0)}$)."
            )

        # Confirmation
        await ctx.send(
            f"{ctx.author.mention}, confirme l'achat de **{amount}$** avec **{character_name}** ?\n"
            "✅ pour confirmer, ❌ pour annuler (15 secondes)."
        )

        def check(m):
            return m.author == ctx.author and m.channel == ctx.channel and m.content in ["✅", "❌"]

        try:
            reply = await bot.wait_for("message", timeout=15.0, check=check)
        except asyncio.TimeoutError:
            return await ctx.send("⏱️ Temps écoulé, achat annulé.")

        if reply.content == "❌":
            return await ctx.send("❌ Achat annulé.")

        # Achat confirmé
        char["pocket_money"] -= amount
        save_user_char(user_id, character_name, char)

        await ctx.send(
            f"✅ Achat confirmé ! **{character_name}** a dépensé **{amount}$**.\n"
            f"💰 Nouveau solde : {char['pocket_money']}$"
        )


    @bot.command(name="generate")
    @commands.has_permissions(administrator=True)
    async def generate_money(ctx, *, args):
        """
        ADMIN ONLY
        Usage: !generate @User "Nom du personnage" <montant>
        Ex : !generate @Jaerod "TEST B" 500
        """
        # Récupère mentions et quoted names
        mentions = ctx.message.mentions
        if not mentions:
            return await ctx.send("❌ Mentionne l'utilisateur qui doit recevoir l'argent. Ex: `!generate @User \"Nom\" 500`")
        target = mentions[0]

        quotes = extract_quotes(args)
        if not quotes:
            return await ctx.send('❌ Indique le nom du personnage entre guillemets. Ex: `!generate @User \"Nom du perso\" 500`')

        # on prend le premier quoted text comme nom du personnage
        char_name = quotes[0]
        # retire les quoted parts et la mention pour isoler le montant
        remaining = args
        remaining = remaining.replace(f'"{char_name}"', '')
        remaining = remaining.replace(target.mention, '').strip()

        try:
            amount = int(remaining.split()[0])
        except Exception:
            return await ctx.send('❌ Montant invalide. Ex : `!generate @User "Nom" 500`')

        if amount <= 0:
            return await ctx.send("❌ Le montant doit être positif.")

        # récupération du personnage
        user_id = str(target.id)
        char = get_user_char(user_id, char_name)
        if not char:
            return await ctx.send(f"❌ {target.mention} n'a pas de personnage **{char_name}**.")

        # ajoute l'argent
        char['pocket_money'] = char.get('pocket_money', 0) + amount
        save_user_char(user_id, char_name, char)

        await ctx.send(f"✅ {amount}$ ajoutés à **{char_name}** ({target.mention}). Nouveau solde en poche: {char['pocket_money']}$")