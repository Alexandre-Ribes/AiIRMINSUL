import discord
from discord.ext import commands
import re
import economy, profile, admin  # tes modules

class HelpView(discord.ui.View):
    def __init__(self, embeds):
        super().__init__(timeout=90)
        self.embeds = embeds
        self.current_page = 0

    async def update_page(self, interaction):
        embed = self.embeds[self.current_page]
        await interaction.response.edit_message(embed=embed, view=self)

    @discord.ui.button(label="◀️", style=discord.ButtonStyle.secondary)
    async def previous(self, interaction: discord.Interaction, button: discord.ui.Button):
        self.current_page = (self.current_page - 1) % len(self.embeds)
        await self.update_page(interaction)

    @discord.ui.button(label="▶️", style=discord.ButtonStyle.secondary)
    async def next(self, interaction: discord.Interaction, button: discord.ui.Button):
        self.current_page = (self.current_page + 1) % len(self.embeds)
        await self.update_page(interaction)

    @discord.ui.button(label="❌ Fermer", style=discord.ButtonStyle.danger)
    async def close(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.message.delete()


def extract_examples(text):
    """Récupère toutes les lignes commençant par Exemple, Usage ou Ex"""
    if not text:
        return []
    matches = re.findall(r"(?:Exemple|Usage|Ex)[:：]\s*(.*)", text, re.IGNORECASE)
    return [m.strip() for m in matches if m.strip()]


def setup(bot):
    @bot.command(name="help")
    async def help_command(ctx):
        """
        Affiche un menu d’aide interactif par module.
        Exemple : !help
        """
        # récupère les modules et leurs commandes
        modules = [economy, profile, admin]
        embeds = []

        for module in modules:
            cmds = []
            # Cherche toutes les fonctions qui ont été enregistrées comme commandes dans ce module
            for attr_name in dir(module):
                attr = getattr(module, attr_name)
                if callable(attr) and hasattr(attr, "__doc__") and hasattr(attr, "setup"):  
                    # Les commandes sont enregistrées via setup(bot)
                    pass  # on ne récupère que via bot.commands
            # On récupère toutes les commandes déjà enregistrées dans bot qui appartiennent au module
            module_cmds = [cmd for cmd in bot.commands if cmd.cog is None and cmd.__module__ == module.__name__]

            if not module_cmds:
                continue

            embed = discord.Embed(
                title=f"📖 {module.__name__.capitalize()}",
                description=f"Commandes du module `{module.__name__}`",
                color=discord.Color.teal()
            )
            for cmd in sorted(module_cmds, key=lambda c: c.name):
                desc = cmd.help.split("\n")[0] if cmd.help else "Pas de description."
                examples = extract_examples(cmd.help)
                # marque admin si nécessaire
                if getattr(cmd, "checks", None):
                    for check in cmd.checks:
                        if "administrator" in str(check):
                            desc = "[ADMIN] " + desc
                field_value = desc
                if examples:
                    formatted = "\n".join(f"`{ex}`" for ex in examples)
                    field_value += f"\n🧩 **Exemples :**\n{formatted}"
                embed.add_field(name=f"`!{cmd.name}`", value=field_value, inline=False)
            embeds.append(embed)

        # Page d'accueil
        home = discord.Embed(
            title="📖 Aide du Bot",
            description="Utilise les boutons ◀️ et ▶️ pour naviguer entre les modules.\n\n"
                        "Tape `!help <commande>` pour plus de détails sur une commande spécifique.",
            color=discord.Color.blurple()
        )
        home.set_footer(text=f"Demandé par {ctx.author.display_name}")
        embeds.insert(0, home)

        view = HelpView(embeds)
        await ctx.send(embed=embeds[0], view=view)
