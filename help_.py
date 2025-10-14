import discord
from discord.ext import commands
import re

def extract_examples(help_text: str):
    """Récupère toutes les lignes Exemple/Usage/Ex dans le help/docstring."""
    if not help_text:
        return []
    matches = re.findall(r"(?:Exemple|Usage|Ex)[:：]\s*(.*)", help_text, re.IGNORECASE)
    return [m.strip() for m in matches if m.strip()]

def get_main_description(help_text: str):
    """Renvoie la première ligne utile de description."""
    if not help_text:
        return "Pas de description."
    for line in help_text.splitlines():
        line = line.strip()
        if line:
            return line
    return "Pas de description."

def command_belongs_to_module(cmd: commands.Command, module_name: str) -> bool:
    """Vérifie si la commande vient (son callback) du module donné."""
    if not getattr(cmd, "callback", None):
        return False
    cb_module = getattr(cmd.callback, "__module__", "") or ""
    return module_name.lower() in cb_module.lower()

def create_usage(cmd: commands.Command) -> str:
    """Construit la syntaxe d'utilisation : !name <args...>"""
    if cmd.signature and cmd.signature.strip():
        return f"!{cmd.name} {cmd.signature}"
    return f"!{cmd.name}"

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
        # noms de modules/fichiers attendus (ajuste si tes fichiers ont des sous-packages)
        MODULES = {
            "admin": "admin",
            "economy": "economy",
            "profile": "profile"
        }

        # Récupère les commandes par module
        groups = {}
        for key, modname in MODULES.items():
            cmds = [
                cmd for cmd in bot.commands
                if not cmd.hidden and command_belongs_to_module(cmd, modname)
            ]
            # tri alphabétique
            cmds = sorted(cmds, key=lambda c: c.name)
            groups[key] = cmds

        # utilitaire pour construire embed d'une catégorie
        def build_embed(category_label: str, commands_list):
            embed = discord.Embed(
                title=f"📚 Aide — Catégorie : {category_label}",
                description=f"Voici les commandes de la catégorie **{category_label}**",
                color=discord.Color.teal()
            )
            if not commands_list:
                embed.add_field(name="Aucune commande", value="Aucune commande trouvée dans cette catégorie.", inline=False)
                return embed

            for cmd in commands_list:
                help_text = cmd.help or (cmd.callback.__doc__ or "")
                main_desc = get_main_description(help_text)
                examples = extract_examples(help_text)

                # Si il y a un exemple, on le met comme syntaxe à utiliser
                if examples:
                    usage = examples[0]  # premier exemple concret comme utilisation
                else:
                    usage = create_usage(cmd)  # fallback avec signature si pas d'exemple

                # Marque [ADMIN] si la commande a un check admin
                is_admin = False
                if getattr(cmd, "checks", None):
                    for check in cmd.checks:
                        if "administrator" in str(check).lower() or "has_permissions" in str(check):
                            is_admin = True
                if is_admin:
                    main_desc = "[ADMIN] " + main_desc

                field_value = f"{main_desc}\n\n**Utilisation :** `{usage}`"
                
                # Affiche les autres exemples si présents
                if len(examples) > 1:
                    field_value += "\n\n**Exemple(s) :**\n" + "\n".join(f"`{e}`" for e in examples[1:])

                embed.add_field(name=f"`{usage}`", value=field_value, inline=False)

        embeds = {
            "admin": build_embed("Admin", groups.get("admin", [])),
            "economy": build_embed("Économie", groups.get("economy", [])),
            "profile": build_embed("Profil", groups.get("profile", []))
        }

        # Vue avec boutons
        class HelpView(discord.ui.View):
            def __init__(self):
                super().__init__(timeout=300)
                self.current_key = "admin"

            async def show(self, interaction: discord.Interaction, key: str):
                await interaction.response.edit_message(embed=embeds[key], view=self)

            @discord.ui.button(label="Admin", style=discord.ButtonStyle.primary)
            async def admin_button(self, interaction: discord.Interaction, button: discord.ui.Button):
                await self.show(interaction, "admin")

            @discord.ui.button(label="Économie", style=discord.ButtonStyle.success)
            async def eco_button(self, interaction: discord.Interaction, button: discord.ui.Button):
                await self.show(interaction, "economy")

            @discord.ui.button(label="Profil", style=discord.ButtonStyle.secondary)
            async def profile_button(self, interaction: discord.Interaction, button: discord.ui.Button):
                await self.show(interaction, "profile")

            @discord.ui.button(label="❌ Fermer", style=discord.ButtonStyle.danger)
            async def close_button(self, interaction: discord.Interaction, button: discord.ui.Button):
                await interaction.message.delete()
                self.stop()

        view = HelpView()
        # envoie la page Admin par défaut (si vide, user peut changer)
        await ctx.send(embed=embeds["admin"], view=view)
