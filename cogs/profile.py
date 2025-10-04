import discord
from discord.ext import commands
from utils import get_user_char, save_user_char, load_data, save_data

def setup(bot):

    @bot.command(name="create")
    async def create_character(ctx, *, character_name):
        """Crée un nouveau personnage avec 100$ en poche et 0$ en banque"""
        user_id = str(ctx.author.id)
        character_name_lower = character_name.lower()

        user_data = load_data()
        if user_id not in user_data:
            user_data[user_id] = {}

        if character_name_lower in user_data[user_id]:
            await ctx.send(f"❌ Le personnage **{character_name}** existe déjà!")
            return

        character_data = {
            "nom": character_name,
            "affiliation": "",
            "pocket_money": 100,
            "bank_money": 0,
            "image_url": None
        }

        # Sauvegarde via Firebase
        save_user_char(user_id, character_name, character_data)

        embed = discord.Embed(
            title="✅ Personnage créé!",
            description=f"**{character_name}** a été créé avec succès!",
            color=discord.Color.green()
        )
        embed.add_field(name="Argent initial", value="100$ en poche", inline=False)
        await ctx.send(embed=embed)

    @bot.command(name="setname")
    async def set_name(ctx, old_name, *, new_name):
        """Modifie le nom d'un personnage"""
        user_id = str(ctx.author.id)
        char = get_user_char(user_id, old_name)
        if not char:
            return await ctx.send(f"❌ Le personnage **{old_name}** n'existe pas!")

        char["nom"] = new_name
        save_user_char(user_id, old_name, char)  # On peut conserver l'ancien key pour simplicité
        await ctx.send(f"✅ Le nom de **{old_name}** a été changé en **{new_name}**")

    @bot.command(name="setaffiliation")
    async def set_affiliation(ctx, character_name, *, affiliation):
        """Modifie l'affiliation d'un personnage"""
        user_id = str(ctx.author.id)
        char = get_user_char(user_id, character_name)
        if not char:
            return await ctx.send(f"❌ Le personnage **{character_name}** n'existe pas!")

        char["affiliation"] = affiliation
        save_user_char(user_id, character_name, char)
        await ctx.send(f"✅ L'affiliation de **{character_name}** a été mise à jour en **{affiliation}**")

    @bot.command(name="setimage")
    async def set_image(ctx, character_name, image_url=None):
        """Ajoute ou modifie l'image d'un personnage"""
        user_id = str(ctx.author.id)
        char = get_user_char(user_id, character_name)
        if not char:
            return await ctx.send(f"❌ Le personnage **{character_name}** n'existe pas!")

        # Si l'utilisateur envoie une image attachée
        if ctx.message.attachments:
            image_url = ctx.message.attachments[0].url

        if not image_url:
            return await ctx.send("❌ Merci de fournir une URL d'image ou joindre une image au message.")

        char["image_url"] = image_url
        save_user_char(user_id, character_name, char)
        await ctx.send(f"✅ L'image de **{character_name}** a été mise à jour!")

    @bot.command(name="profile")
    async def show_profile(ctx, *, character_name):
        """Affiche le profil complet d'un personnage"""
        user_id = str(ctx.author.id)
        char = get_user_char(user_id, character_name)
        if not char:
            return await ctx.send(f"❌ Le personnage **{character_name}** n'existe pas!")

        embed = discord.Embed(title=f"Profil de {char['nom']}", color=discord.Color.blue())
        embed.add_field(name="Nom", value=char.get("nom", "Non défini"), inline=True)
        embed.add_field(name="Affiliation", value=char.get("affiliation", "Non définie"), inline=True)
        embed.add_field(name="💵 Argent en poche", value=f"{char.get('pocket_money', 0)}$", inline=True)
        embed.add_field(name="🏦 Argent en banque", value=f"{char.get('bank_money', 0)}$", inline=True)
        embed.add_field(name="💰 Total", value=f"{char.get('pocket_money',0) + char.get('bank_money',0)}$", inline=True)
        if char.get("image_url"):
            embed.set_thumbnail(url=char["image_url"])

        await ctx.send(embed=embed)

    @bot.command(name="characters")
    async def list_characters(ctx, target_user: discord.Member = None):
        """Liste tous les personnages d'un utilisateur"""
        user = target_user or ctx.author
        user_data = load_data()
        characters = user_data.get(str(user.id), {})

        if not characters:
            await ctx.send(f"❌ {user.mention} n'a aucun personnage!")
            return

        embed = discord.Embed(title=f"📋 Personnages de {user.display_name}", color=discord.Color.purple())
        for char_name, char_data in characters.items():
            total_money = char_data["pocket_money"] + char_data["bank_money"]
            embed.add_field(
                name=char_data["nom"],
                value=f"💰 {total_money}$ total\n🏦 {char_data['bank_money']}$ en banque\n💵 {char_data['pocket_money']}$ en poche\nAffiliation: {char_data['affiliation']}",
                inline=False
            )
        await ctx.send(embed=embed)
