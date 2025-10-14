import discord
from discord.ext import commands
import re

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


def extract_example(text):
    """Cherche une ligne d’exemple dans la docstring, ex: Usage: ou Ex:"""
    if not text:
        return None
    match = re.search(r"(?:Exemple|Usage|Ex)[:：]\s*(.*)", text, re.IGNORECASE)
    return match.group(1).strip() if match else None


def categorize_command(cmd_name):
    """Détermine la catégorie d'une commande selon son nom."""
    name = cmd_name.lower()
    if name in ["create", "profile", "characters", "setname", "setaffiliation", "delete"]:
        return "🧍 Profil"
    elif name in ["deposit", "withdraw", "pay", "rob", "buy"]:
        return "💰 Économie"
    elif name in ["generate", "announce", "annonce"]:
        return "⚙️ Admin"
    else:
        return "📦 Autres"


def setup(bot):
    @bot.command(name="help")
    async def help_command(ctx, *, command_name: str = None):
        """
        Affiche un menu d’aide interactif organisé par catégorie.
        Exemple: !help
        """

        # Si l'utilisateur demande une commande spécifique
        if command_name:
            command = bot.get_command(command_name)
            if not command:
                return await ctx.send(f"❌ La commande `{command_name}` n'existe pas.")

            desc = command.help.split("\n")[0] if command.help else "Pas de description."
            example = extract_example(command.help)
            if getattr(command, "checks", None):
                for check in command.checks:
                    if "administrator" in str(check):
                        desc = "[ADMIN] " + desc

            embed = discord.Embed(
                title=f"📖 Aide : !{command.name}",
                description=desc,
                color=discord.Color.teal()
            )
            if example:
                embed.add_field(name="🧩 Exemple", value=f"`{example}`", inline=False)
            await ctx.send(embed=embed)
            return  # <- important pour éviter d'envoyer la liste complète après

        # Sinon, affiche toutes les commandes avec navigation par catégorie
        commands_by_category = {}
        for cmd in bot.commands:
            if cmd.hidden:
                continue
            cat = categorize_command(cmd.name)
            commands_by_category.setdefault(cat, []).append(cmd)

        embeds = []

        # Page d'accueil
        home = discord.Embed(
            title="📖 Aide du Bot",
            description="Utilise les boutons ◀️ et ▶️ pour naviguer entre les catégories.\n\n"
                        "Tape `!help <commande>` pour plus de détails sur une commande spécifique.",
            color=discord.Color.blurple()
        )
        home.add_field(name="🧍 Profil", value="Gestion des personnages.", inline=True)
        home.add_field(name="💰 Économie", value="Gestion de l'argent et transactions.", inline=True)
        home.add_field(name="⚙️ Admin", value="Commandes réservées aux admins.", inline=True)
        home.set_footer(text=f"Demandé par {ctx.author.display_name}")
        embeds.append(home)

        # Pages par catégorie
        for category, cmds in commands_by_category.items():
            embed = discord.Embed(title=category, color=discord.Color.teal())
            for cmd in sorted(cmds, key=lambda c: c.name):
                desc = cmd.help.split("\n")[0] if cmd.help else "Pas de description."
                example = extract_example(cmd.help)
                # Marque [ADMIN] si nécessaire
                if getattr(cmd, "checks", None):
                    for check in cmd.checks:
                        if "administrator" in str(check):
                            desc = "[ADMIN] " + desc
                field_value = desc
                if example:
                    field_value += f"\n🧩 **Exemple :** `{example}`"
                embed.add_field(name=f"`!{cmd.name}`", value=field_value, inline=False)
            embeds.append(embed)

        # Envoie le message avec boutons
        view = HelpView(embeds)
        await ctx.send(embed=embeds[0], view=view)
