import discord
from discord.ext import commands
from utils import get_user_char, save_user_char, load_data, save_data

def clean_name(name: str):
    """Nettoie un nom en retirant les guillemets"""
    return name.strip().strip('"').strip("'")

def setup(bot):

    @bot.command(name="create")
    async def create_character(ctx, *, character_name):
        """Crée un nouveau personnage avec 100$ en poche et 0$ en banque"""
        if not (character_name.startswith('"') and character_name.endswith('"')):
            return await ctx.send(
                "❌ Mets le nom du personnage entre guillemets.\nExemple : `!create \"TEST A\"`"
            )

        user_id = str(ctx.author.id)
        character_name_clean = clean_name(character_name).lower()

        user_data = load_data()
        if user_id not in user_data:
            user_data[user_id] = {}

        if character_name_clean in user_data[user_id]:
            return await ctx.send(f"❌ Le personnage **{character_name_clean}** existe déjà !")

        character_data = {
            "nom": clean_name(character_name),
            "affiliation": "",
            "pocket_money": 100,
            "bank_money": 0,
        }

        save_user_char(user_id, character_name_clean, character_data)

        embed = discord.Embed(
            title="✅ Personnage créé !",
            description=f"**{clean_name(character_name)}** a été créé avec succès !",
            color=discord.Color.green()
        )
        embed.add_field(name="Argent initial", value="100$ en poche", inline=False)
        await ctx.send(embed=embed)

    @bot.command(name="setname")
    async def set_name(ctx, old_name, *, new_name):
        """Modifie le nom d'un personnage"""
        if not (old_name.startswith('"') and new_name.endswith('"')):
            return await ctx.send(
                "❌ Utilise les guillemets pour le nom et le nouveau nom.\nExemple : `!setname \"TEST A\" \"TEST Z\"`"
            )

        user_id = str(ctx.author.id)
        old_name_clean = clean_name(old_name).lower()
        new_name_clean = clean_name(new_name)

        char = get_user_char(user_id, old_name_clean)
        if not char:
            return await ctx.send(f"❌ Le personnage **{clean_name(old_name)}** n'existe pas !")

        char["nom"] = new_name_clean
        save_user_char(user_id, new_name_clean.lower(), char)

        await ctx.send(f"✅ Le nom de **{clean_name(old_name)}** a été changé en **{new_name_clean}**")

    @bot.command(name="setaffiliation")
    async def set_affiliation(ctx, character_name, *, affiliation):
        """Modifie l'affiliation d'un personnage"""
        if not (character_name.startswith('"') and '"' in affiliation):
            return await ctx.send(
                "❌ Utilise les guillemets pour le nom et l’affiliation.\nExemple : `!setaffiliation \"TEST A\" \"Ordre de Lumina\"`"
            )

        # Séparation propre des deux chaînes entre guillemets
        try:
            parts = ctx.message.content.split('"')
            name = parts[1].strip()
            affiliation_text = parts[3].strip()
        except IndexError:
            return await ctx.send(
                "❌ Format invalide.\nExemple correct : `!setaffiliation \"TEST A\" \"Ordre de Lumina\"`"
            )

        user_id = str(ctx.author.id)
        char = get_user_char(user_id, name.lower())
        if not char:
            return await ctx.send(f"❌ Le personnage **{name}** n'existe pas !")

        char["affiliation"] = affiliation_text
        save_user_char(user_id, name.lower(), char)
        await ctx.send(f"✅ L'affiliation de **{name}** a été mise à jour en **{affiliation_text}**")

    @bot.command(name="profile")
    async def show_profile(ctx, *, character_name):
        """Affiche le profil complet d'un personnage"""
        if not (character_name.startswith('"') and character_name.endswith('"')):
            return await ctx.send(
                "❌ Mets le nom entre guillemets.\nExemple : `!profile \"TEST A\"`"
            )

        user_id = str(ctx.author.id)
        char = get_user_char(user_id, clean_name(character_name).lower())
        if not char:
            return await ctx.send(f"❌ Le personnage **{clean_name(character_name)}** n'existe pas !")

        embed = discord.Embed(title=f"Profil de {char['nom']}", color=discord.Color.blue())
        embed.add_field(name="Nom", value=char.get("nom", "Non défini"), inline=True)
        embed.add_field(name="Affiliation", value=char.get("affiliation", "Non définie"), inline=True)
        embed.add_field(name="💵 Argent en poche", value=f"{char.get('pocket_money', 0)}$", inline=True)
        embed.add_field(name="🏦 Argent en banque", value=f"{char.get('bank_money', 0)}$", inline=True)
        embed.add_field(name="💰 Total", value=f"{char.get('pocket_money',0) + char.get('bank_money',0)}$", inline=True)
        await ctx.send(embed=embed)

    @bot.command(name="characters")
    async def list_characters(ctx, target_user: discord.Member = None):
        """Liste tous les personnages d'un utilisateur"""
        user = target_user or ctx.author
        user_data = load_data()
        characters = user_data.get(str(user.id), {})

        if not characters:
            return await ctx.send(f"❌ {user.mention} n'a aucun personnage !")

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
