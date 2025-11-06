# inventory.py
import discord
from discord.ext import commands
from utils import get_user_char, save_user_char, get_main_description

def setup(bot):

    @bot.command(name="add", help='Ajoute un objet à l’inventaire d’un personnage.\nExemple : !add "TESTA" "Épée"')
    async def add_item(ctx, char_name: str, *, item_name: str):
        """Ajoute un objet à l’inventaire d’un personnage."""
        user_id = str(ctx.author.id)
        char = get_user_char(user_id, char_name.lower())
        if not char:
            return await ctx.send(f"❌ Le personnage **{char_name}** n'existe pas !")

        inventory = char.get("inventory", [])
        inventory.append(item_name)
        char["inventory"] = inventory
        save_user_char(user_id, char_name.lower(), char)
        await ctx.send(f"✅ L'objet **{item_name}** a été ajouté à **{char_name}**.")

    @bot.command(name="remove", help='Retire un objet de l’inventaire d’un personnage.\nExemple : !remove "TESTA" "Épée"')
    async def remove_item(ctx, char_name: str, *, item_name: str):
        """Retire un objet de l’inventaire d’un personnage."""
        user_id = str(ctx.author.id)
        char = get_user_char(user_id, char_name.lower())
        if not char:
            return await ctx.send(f"❌ Le personnage **{char_name}** n'existe pas !")

        inventory = char.get("inventory", [])
        if item_name not in inventory:
            return await ctx.send(f"❌ L'objet **{item_name}** n'est pas dans l’inventaire de **{char_name}**.")

        inventory.remove(item_name)
        char["inventory"] = inventory
        save_user_char(user_id, char_name.lower(), char)
        await ctx.send(f"✅ L'objet **{item_name}** a été retiré de **{char_name}**.")

    @bot.command(name="give", help='Donne un objet d’un personnage à un autre utilisateur.\nExemple : !give "TESTA" @User "TESTB" "Épée"')
    async def give_item(ctx, from_char: str, to_user: discord.Member, to_char: str, *, item_name: str):
        """Transfère un objet d’un personnage à un autre utilisateur."""
        from_user_id = str(ctx.author.id)
        to_user_id = str(to_user.id)

        giver_char = get_user_char(from_user_id, from_char.lower())
        if not giver_char:
            return await ctx.send(f"❌ Le personnage **{from_char}** n'existe pas !")

        receiver_char = get_user_char(to_user_id, to_char.lower())
        if not receiver_char:
            return await ctx.send(f"❌ Le personnage **{to_char}** de {to_user.display_name} n'existe pas !")

        giver_inventory = giver_char.get("inventory", [])
        if item_name not in giver_inventory:
            return await ctx.send(f"❌ L'objet **{item_name}** n'est pas dans l’inventaire de **{from_char}**.")

        # Retrait du personnage donneur
        giver_inventory.remove(item_name)
        giver_char["inventory"] = giver_inventory
        save_user_char(from_user_id, from_char.lower(), giver_char)

        # Ajout au personnage receveur
        receiver_inventory = receiver_char.get("inventory", [])
        receiver_inventory.append(item_name)
        receiver_char["inventory"] = receiver_inventory
        save_user_char(to_user_id, to_char.lower(), receiver_char)

        await ctx.send(f"✅ **{from_char}** a donné **{item_name}** à **{to_char}** de {to_user.display_name}.")

    @bot.command(name="inventory", help='Affiche l’inventaire d’un personnage.\nExemple : !inventory "TESTA"')
    async def show_inventory(ctx, char_name: str):
        """Affiche l’inventaire d’un personnage."""
        user_id = str(ctx.author.id)
        char = get_user_char(user_id, char_name.lower())
        if not char:
            return await ctx.send(f"❌ Le personnage **{char_name}** n'existe pas !")

        inventory = char.get("inventory", [])
        if not inventory:
            await ctx.send(f"📦 L’inventaire de **{char_name}** est vide.")
            return

        # Compter les objets identiques
        counts = {}
        for item in inventory:
            counts[item] = counts.get(item, 0) + 1

        inventory_text = "\n".join(f"{item} x{count}" for item, count in counts.items())
        embed = discord.Embed(
            title=f"📦 Inventaire de {char_name}",
            description=inventory_text,
            color=discord.Color.green()
        )
        await ctx.send(embed=embed)
