import discord
from discord.ext import commands
from utils import load_data, save_data


def setup(bot):

    @bot.command(name="create")
    async def create_character(ctx, character_name):
        """Crée un nouveau personnage avec 100$ en poche et 0$ en banque"""
        user_id = str(ctx.author.id)
        data = load_data()
        character_name_lower = character_name.lower()

        if user_id not in data:
            data[user_id] = {}

        if character_name_lower in data[user_id]:
            await ctx.send(
                f"❌ Le personnage **{character_name.title()}** existe déjà!")
            return

        data[user_id][character_name_lower] = {
            "nom": character_name.title(),
            "prenom": "",
            "affiliation": "",
            "pocket_money": 100,
            "bank_money": 0,
            "image_url": None
        }

        save_data(data)

        embed = discord.Embed(
            title="✅ Personnage créé!",
            description=f"**{character_name.title()}** a été créé avec succès!",
            color=discord.Color.green())
        embed.add_field(name="Argent initial",
                        value="100$ en poche",
                        inline=False)
        await ctx.send(embed=embed)

    @bot.command(name="setinfo")
    async def set_character_info(ctx,
                                 character_name,
                                 prenom=None,
                                 affiliation=None,
                                 image_url=None):
        """Configure les informations d'un personnage"""
        data = load_data()
        user_id = str(ctx.author.id)
        if user_id not in data or character_name.lower() not in data[user_id]:
            await ctx.send(
                f"❌ Le personnage **{character_name.title()}** n'existe pas!")
            return

        character = data[user_id][character_name.lower()]

        # Image attachée
        if ctx.message.attachments:
            image_url = ctx.message.attachments[0].url

        if prenom:
            character["prenom"] = prenom
        if affiliation:
            character["affiliation"] = affiliation
        if image_url:
            character["image_url"] = image_url

        save_data(data)

        embed = discord.Embed(
            title="✅ Informations mises à jour!",
            description=
            f"Les informations de **{character_name.title()}** ont été mises à jour.",
            color=discord.Color.green())
        if prenom:
            embed.add_field(name="Prénom", value=prenom, inline=True)
        if affiliation:
            embed.add_field(name="Affiliation", value=affiliation, inline=True)
        if image_url:
            embed.set_thumbnail(url=image_url)

        await ctx.send(embed=embed)

    @bot.command(name="profile")
    async def show_profile(ctx, character_name):
        """Affiche le profil complet d'un personnage"""
        data = load_data()
        character = data.get(str(ctx.author.id),
                             {}).get(character_name.lower())
        if not character:
            await ctx.send(
                f"❌ Le personnage **{character_name.title()}** n'existe pas!")
            return

        embed = discord.Embed(title=f"Profil de {character_name.title()}",
                              color=discord.Color.blue())
        embed.add_field(name="Nom",
                        value=character.get("nom", "Non défini"),
                        inline=True)
        embed.add_field(name="Prénom",
                        value=character.get("prenom", "Non défini"),
                        inline=True)
        embed.add_field(name="Affiliation",
                        value=character.get("affiliation", "Non définie"),
                        inline=True)
        embed.add_field(name="💵 Argent en poche",
                        value=f"{character.get('pocket_money', 0)}$",
                        inline=True)
        embed.add_field(name="🏦 Argent en banque",
                        value=f"{character.get('bank_money', 0)}$",
                        inline=True)
        embed.add_field(
            name="💰 Total",
            value=
            f"{character.get('pocket_money', 0) + character.get('bank_money', 0)}$",
            inline=True)

        if character.get("image_url"):
            embed.set_thumbnail(url=character["image_url"])

        await ctx.send(embed=embed)

    @bot.command(name="characters")
    async def list_characters(ctx, target_user: discord.Member = None):
        """Liste tous les personnages d'un utilisateur"""
        user = target_user or ctx.author
        data = load_data()
        characters = data.get(str(user.id), {})

        if not characters:
            await ctx.send(f"❌ {user.mention} n'a aucun personnage!")
            return

        embed = discord.Embed(title=f"📋 Personnages de {user.display_name}",
                              color=discord.Color.purple())

        for char_name, char_data in characters.items():
            total_money = char_data["pocket_money"] + char_data["bank_money"]
            embed.add_field(
                name=char_data["nom"],
                value=
                f"💰 {total_money}$ total\n🏦 {char_data['bank_money']}$ en banque\n💵 {char_data['pocket_money']}$ en poche",
                inline=False)

        await ctx.send(embed=embed)
