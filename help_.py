import discord
from discord.ext import commands

def setup(bot):

    @bot.command(name="help")
    async def help_command(ctx):
        """
        Affiche les commandes triées par catégorie :
        - Admin
        - Économie
        - Profil
        Navigation possible via des boutons.
        """

        # Fonction utilitaire pour créer une page selon la catégorie
        def create_help_embed(category_name, commands_list):
            embed = discord.Embed(
                title=f"📚 Aide — Catégorie : {category_name}",
                description=f"Voici les commandes de la catégorie **{category_name}**",
                color=discord.Color.teal()
            )
            if not commands_list:
                embed.add_field(name="Aucune commande", value="Aucune commande trouvée dans cette catégorie.", inline=False)
            else:
                for command in commands_list:
                    usage = f"`!{command.name} {command.signature}`" if command.signature else f"`!{command.name}`"
                    desc = command.help if command.help else "Pas de description"
                    embed.add_field(name=usage, value=desc, inline=False)
            embed.set_footer(text="Utilise les boutons ci-dessous pour changer de catégorie.")
            return embed

        # On trie les commandes par "cog_name" (nom du module)
        admin_commands = [cmd for cmd in bot.commands if cmd.cog_name and cmd.cog_name.lower() == "admin"]
        economy_commands = [cmd for cmd in bot.commands if cmd.cog_name and cmd.cog_name.lower() == "economy"]
        profile_commands = [cmd for cmd in bot.commands if cmd.cog_name and cmd.cog_name.lower() == "profile"]

        # Crée les embeds
        embeds = {
            "admin": create_help_embed("Admin", admin_commands),
            "economy": create_help_embed("Économie", economy_commands),
            "profile": create_help_embed("Profil", profile_commands)
        }

        # Vue avec boutons
        class HelpView(discord.ui.View):
            def __init__(self):
                super().__init__(timeout=60)
                self.current = "admin"

            @discord.ui.button(label="Admin", style=discord.ButtonStyle.primary)
            async def admin_button(self, interaction: discord.Interaction, button: discord.ui.Button):
                await interaction.response.edit_message(embed=embeds["admin"], view=self)

            @discord.ui.button(label="Économie", style=discord.ButtonStyle.success)
            async def eco_button(self, interaction: discord.Interaction, button: discord.ui.Button):
                await interaction.response.edit_message(embed=embeds["economy"], view=self)

            @discord.ui.button(label="Profil", style=discord.ButtonStyle.secondary)
            async def profile_button(self, interaction: discord.Interaction, button: discord.ui.Button):
                await interaction.response.edit_message(embed=embeds["profile"], view=self)

        # Envoi du message initial (page Admin par défaut)
        view = HelpView()
        await ctx.send(embed=embeds["admin"], view=view)
