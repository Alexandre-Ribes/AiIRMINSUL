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
        if command_name:  # Si l'utilisateur demande une commande spécifique
            command = bot.get_command(command_name)
            if command:
                embed = discord.Embed(title=f"📖 Aide : !{command_name}",
                                      description=command.help if command.help
                                      else "Pas de description disponible",
                                      color=discord.Color.teal())
                embed.add_field(name="Usage",
                                value=f"`!{command_name} {command.signature}`"
                                if command.signature else f"`!{command_name}`",
                                inline=False)
                await ctx.send(embed=embed)
            else:
                await ctx.send(f"❌ La commande `{command_name}` n'existe pas.")
        else:  # Liste toutes les commandes
            embed = discord.Embed(
                title="📋 Liste des commandes disponibles",
                description=
                "Tape `!help <commande>` pour plus d'infos sur une commande.",
                color=discord.Color.teal())
            for command in bot.commands:
                if not command.hidden:  # Ignore les commandes cachées
                    usage = f"`!{command.name} {command.signature}`" if command.signature else f"`!{command.name}`"
                    desc = command.help if command.help else "Pas de description"
                    embed.add_field(name=usage, value=desc, inline=False)
            await ctx.send(embed=embed)
