import discord
from discord.ext import commands
import re
import economy, profile, admin


class HelpView(discord.ui.View):
    def __init__(self, embeds):
        super().__init__(timeout=300)
        self.embeds = embeds
        self.current_page = 0

    async def update_page(self, interaction: discord.Interaction):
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
        self.stop()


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
        modules = [economy, profile, admin]
        embeds = []

        for module in modules:
            module_name = module.__name__.split('.')[-1]  # e.g., "economy"
            # Récupère les commandes définies dans le module
            module_cmds = [
                cmd for cmd in bot.commands
                if cmd.cog is None and module_name in cmd.callback.__module__
            ]
            if not module_cmds:
                continue

            embed = discord.Embed(
                title=f"📖 {module_name.capitalize()}",
                description=f"Commandes du module `{module_name}`",
                color=discord.Color.teal()
            )

            for cmd in sorted(module_cmds, key=lambda c: c.name):
                help_text = cmd.help or (cmd.callback.__doc__ or "")
                lines = help_text.split("\n")
                main_desc = lines[0].strip() if lines else "Pas de description."

                # Vérifie si commande admin
                if getattr(cmd, "checks", None):
                    for check in cmd.checks:
                        if "administrator" in str(check):
                            main_desc = "[ADMIN] " + main_desc

                # Récupère la syntaxe
                syntax = f"!{cmd.name} {cmd.signature}" if cmd.signature else f"!{cmd.name}"

                # Récupère les exemples
                examples = extract_examples(help_text)
                field_value = f"📜 **Description :** {main_desc}\n\n"
                field_value += f"🧠 **Utilisation :** `{syntax}`"

                if examples:
                    formatted = "\n".join(f"`{ex}`" for ex in examples)
                    field_value += f"\n\n🧩 **Exemple(s) :**\n{formatted}"

                embed.add_field(name=f"`{syntax}`", value=field_value, inline=False)

            embeds.append(embed)

        # Page d'accueil
        home = discord.Embed(
            title="📖 Aide du Bot",
            description="Utilise les boutons ◀️ et ▶️ pour naviguer entre les modules.\n\n"
                        "Tape `!help <commande>` pour plus d'informations sur une commande spécifique.",
            color=discord.Color.blurple()
        )
        home.set_footer(text=f"Demandé par {ctx.author.display_name}")
        embeds.insert(0, home)

        view = HelpView(embeds)
        await ctx.send(embed=embeds[0], view=view)
