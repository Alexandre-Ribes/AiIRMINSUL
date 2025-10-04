import discord
from discord.ext import commands

def setup(bot):

    @bot.command(name="help")
    async def help_command(ctx, command_name: str = None):
        """
        Affiche toutes les commandes ou l'aide pour une commande spécifique.
        Usage:
        !help → liste toutes les commandes
        !help <commande> → détail d'une commande
        """
        # Affiche l'aide pour une commande spécifique
        if command_name:
            command = bot.get_command(command_name)
            if not command:
                return await ctx.send(f"❌ La commande `{command_name}` n'existe pas.")

            embed = discord.Embed(
                title=f"📖 Aide : !{command.name}",
                description=command.help if command.help else "Pas de description disponible",
                color=discord.Color.teal()
            )
            if command.signature:
                embed.add_field(name="Usage", value=f"`!{command.name} {command.signature}`", inline=False)
            await ctx.send(embed=embed)

        # Affiche toutes les commandes
        else:
            embed = discord.Embed(
                title="📋 Liste des commandes disponibles",
                description="Tape `!help <commande>` pour plus d'infos sur une commande.",
                color=discord.Color.teal()
            )
            for command in bot.commands:
                if not command.hidden:
                    usage = f"`!{command.name} {command.signature}`" if command.signature else f"`!{command.name}`"
                    desc = command.help if command.help else "Pas de description"
                    embed.add_field(name=usage, value=desc, inline=False)
            await ctx.send(embed=embed)
