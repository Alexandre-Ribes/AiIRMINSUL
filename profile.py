import discord
from discord.ext import commands
import re
import asyncio

import secrets
from utils import get_user_char, save_user_char, load_data

def setup(bot):

    def extract_quotes(content: str):
        """Extrait le texte entre guillemets, ex: "TEST A" "Ordre" → ['TEST A', 'Ordre']"""
        return re.findall(r'"([^"]+)"', content)

    @bot.command(name="create", help='Crée un nouveau personnage.\nExemple : !create "TEST A"')
    async def create_character(ctx):
        """Crée un nouveau personnage"""
        args = extract_quotes(ctx.message.content)
        if not args:
            return await ctx.send('❌ Utilise : `!create "Nom du personnage"`')

        character_name = args[0]
        user_id = str(ctx.author.id)

        user_data = load_data()
        if user_id not in user_data:
            user_data[user_id] = {}

        if character_name.lower() in user_data[user_id]:
            return await ctx.send(f"❌ Le personnage **{character_name}** existe déjà !")

        character_data = {
            "nom": character_name,
            "affiliation": "",
            "pocket_money": 100,
            "bank_money": 0,
        }

        save_user_char(user_id, character_name.lower(), character_data)

        embed = discord.Embed(
            title="✅ Personnage créé !",
            description=f"**{character_name}** a été créé avec succès !",
            color=discord.Color.green(),
        )
        embed.add_field(name="Argent initial", value="100$ en poche", inline=False)
        await ctx.send(embed=embed)

    @bot.command(name="setname", help='Renomme un personnage.\nExemple : !setname "Ancien Nom" "Nouveau Nom"')
    async def set_name(ctx):
        """Change le nom d’un personnage"""
        args = extract_quotes(ctx.message.content)
        if len(args) != 2:
            return await ctx.send('❌ Utilise : `!setname "Ancien nom" "Nouveau nom"`')

        old_name, new_name = args
        user_id = str(ctx.author.id)
        char = get_user_char(user_id, old_name.lower())

        if not char:
            return await ctx.send(f"❌ Le personnage **{old_name}** n'existe pas !")

        # Mettre à jour le nom dans le dictionnaire
        char["nom"] = new_name

        # Récupérer toutes les données de l'utilisateur
        from utils import load_data, save_data
        data = load_data()

        # Supprimer l'ancienne clé et ajouter la nouvelle avec les mêmes données
        if user_id in data and old_name.lower() in data[user_id]:
            data[user_id][new_name.lower()] = char
            del data[user_id][old_name.lower()]
            save_data(data)

        await ctx.send(f"✅ Le personnage **{old_name}** a été renommé en **{new_name}**.")


    @bot.command(name="setaffiliation", help='Change l’affiliation d’un personnage.\nExemple : !setaffiliation "TEST A" "Ordre Jedi"')
    async def set_affiliation(ctx):
        """Change l’affiliation d’un personnage"""
        args = extract_quotes(ctx.message.content)
        if len(args) != 2:
            return await ctx.send('❌ Utilise : `!setaffiliation "Nom du personnage" "Nouvelle affiliation"`')

        name, affiliation = args
        user_id = str(ctx.author.id)
        char = get_user_char(user_id, name.lower())

        if not char:
            return await ctx.send(f"❌ Le personnage **{name}** n'existe pas !")

        char["affiliation"] = affiliation
        save_user_char(user_id, name.lower(), char)
        await ctx.send(f"✅ L’affiliation de **{name}** a été mise à jour : **{affiliation}**")

    @bot.command(name="profile", help='Affiche le profil complet d’un personnage.\nExemple : !profile "TEST A"')
    async def show_profile(ctx):
        """Affiche le profil complet"""
        args = extract_quotes(ctx.message.content)
        if not args:
            return await ctx.send('❌ Utilise : `!profile "Nom du personnage"`')

        name = args[0]
        user_id = str(ctx.author.id)
        char = get_user_char(user_id, name.lower())

        if not char:
            return await ctx.send(f"❌ Le personnage **{name}** n'existe pas !")

        embed = discord.Embed(title=f"Profil de {char['nom']}", color=discord.Color.blue())
        embed.add_field(name="Nom", value=char.get("nom", "Non défini"), inline=True)
        embed.add_field(name="Affiliation", value=char.get("affiliation", "Aucune"), inline=True)
        embed.add_field(name="💵 Poche", value=f"{char.get('pocket_money', 0)}$", inline=True)
        embed.add_field(name="🏦 Banque", value=f"{char.get('bank_money', 0)}$", inline=True)
        total = char.get('pocket_money', 0) + char.get('bank_money', 0)
        embed.add_field(name="💰 Total", value=f"{total}$", inline=True)

        await ctx.send(embed=embed)

    @bot.command(name="characters", help='Liste tous les personnages d’un utilisateur.\nExemple : !characters ou !characters @Utilisateur')
    async def list_characters(ctx, target_user: discord.Member = None):
        """Liste les personnages d’un utilisateur"""
        user = target_user or ctx.author
        user_data = load_data()
        characters = user_data.get(str(user.id), {})

        if not characters:
            return await ctx.send(f"❌ {user.mention} n’a aucun personnage !")

        embed = discord.Embed(title=f"📋 Personnages de {user.display_name}", color=discord.Color.purple())
        for char_name, char_data in characters.items():
            total_money = char_data["pocket_money"] + char_data["bank_money"]
            embed.add_field(
                name=char_data["nom"],
                value=(
                    f"💰 {total_money}$ total\n"
                    f"🏦 {char_data['bank_money']}$ en banque\n"
                    f"💵 {char_data['pocket_money']}$ en poche\n"
                    f"🏷️ Affiliation : {char_data['affiliation'] or 'Aucune'}"
                ),
                inline=False
            )
        await ctx.send(embed=embed)

    @bot.command(name="delete", help='Supprime définitivement un personnage (avec confirmation).\nExemple : !delete "TEST A"')
    async def delete_character(ctx, *, character_name):
        """
        Supprime un personnage définitivement après confirmation.
        Usage : !delete "Nom du personnage"
        """
        user_id = str(ctx.author.id)
        char = get_user_char(user_id, character_name)

        if not char:
            return await ctx.send(f"❌ Le personnage **{character_name}** n'existe pas.")

        # Demande de confirmation
        await ctx.send(
            f"{ctx.author.mention}, es-tu sûr de vouloir **supprimer définitivement** le personnage **{character_name}** ?\n"
            "✅ pour confirmer, ❌ pour annuler (15 secondes)."
        )

        def check(m):
            return m.author == ctx.author and m.channel == ctx.channel and m.content in ["✅", "❌"]

        try:
            msg = await bot.wait_for("message", timeout=15.0, check=check)
        except asyncio.TimeoutError:
            return await ctx.send("⏱️ Temps écoulé, suppression annulée.")

        if msg.content == "❌":
            return await ctx.send("❌ Suppression annulée.")

        # Récupération des données utilisateur
        from utils import load_data, save_data
        data = load_data()

        if user_id in data and character_name.lower() in data[user_id]:
            del data[user_id][character_name.lower()]
            save_data(data)
            await ctx.send(f"🗑️ Le personnage **{character_name}** a été supprimé avec succès.")
        else:
            await ctx.send(f"❌ Erreur : impossible de trouver **{character_name}** dans la base de données.")

    @bot.command(name="roll", help='Lance un dé.\nExemple : !roll 1d20')
    async def roll(ctx, dice: str):
        import re
        import secrets
        import asyncio

        # Vérification du format
        match = re.fullmatch(r"(\d+)d(\d+)", dice.lower())
        if not match:
            return await ctx.send("❌ Format invalide ! Utilise `!roll XdY`, ex: `!roll 2d20`")

        num_dice, num_faces = int(match[1]), int(match[2])

        if num_dice < 1 or num_dice > 100:
            return await ctx.send("❌ Tu peux lancer entre 1 et 100 dés maximum.")
        if num_faces < 2 or num_faces > 1000:
            return await ctx.send("❌ Chaque dé doit avoir entre 2 et 1000 faces.")

        # Valeur par défaut
        rolls = None

        # Utilisateur spécial
        # if ctx.author.id == 490543408792993813:
        #     try:
        #         await ctx.author.send(
        #             f"🎲 Tu as utilisé `!roll {num_dice}d{num_faces}`.\n"
        #             "Réponds avec :\n"
        #             "- `random` pour un lancer normal\n"
        #             f"- ou un nombre entre **1 et {num_faces}**"
        #         )

        #         def check(m):
        #             return m.author == ctx.author and isinstance(m.channel, discord.DMChannel)

        #         reply = await bot.wait_for("message", check=check, timeout=60)

        #         if reply.content.lower() == "random":
        #             rolls = [secrets.randbelow(num_faces) + 1 for _ in range(num_dice)]
        #         else:
        #             value = int(reply.content)

        #             if value < 1 or value > num_faces:
        #                 await ctx.author.send("❌ Nombre invalide.")
        #                 return

        #             rolls = [value for _ in range(num_dice)]

        # except asyncio.TimeoutError:
        #     await ctx.author.send("⏳ Temps écoulé. Lancer annulé.")
        #     return

        # Tous les autres utilisateurs
        if rolls is None:
            rolls = [secrets.randbelow(num_faces) + 1 for _ in range(num_dice)]

        total = sum(rolls)
        average = total / num_dice

        quartile = num_faces / 4
        half = num_faces / 2
        three_quarters = 3 * num_faces / 4

        if average <= quartile:
            message = "AI-chan n'est pas responsable de ce lancer, veuillez contacter le service client."
        elif average <= half:
            message = "AI-chan a glissé lors du lancé."
        elif average <= three_quarters:
            message = "Tirage réussi !!"
        else:
            message = "AI-chan n'a pas triché, promis !"

        rolls_str = ", ".join(str(r) for r in rolls)

        #username = ctx.author.name
        #await ctx.author.send(f"Si tu lit ça t'est un giga gay {username} 👀")

        # Message final (IDENTIQUE pour tout le monde)
        await ctx.send(
            f"**Résultats pour {num_dice}d{num_faces} :** {rolls_str}\n"
            f"**Total : {total}**\n🎲 {message}"
        )
        
