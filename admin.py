import discord
from discord.ext import commands
import re
from utils import get_user_char, save_user_char


def extract_quotes(text):
    """Extrait le texte entre guillemets doubles ("...")"""
    return re.findall(r'"([^"]+)"', text)


def setup(bot):

    # -------------------------------------------------------------------

    @bot.command(name="announce")
        @commands.has_permissions(administrator=True)
        async def announce(ctx, *, args):
            """
            Envoie une annonce du bot dans le salon actuel.
            Exemple: !announce "Titre de l'annonce" "Ceci est un message important !"
            """
            quotes = extract_quotes(args)
            if len(quotes) < 2:
                return await ctx.send('❌ Utilise : `!announce "Titre" "Contenu"`')

            title, content = quotes[0], quotes[1]

            embed = discord.Embed(
                title=f"📢 {title}",
                description=content,
                color=discord.Color.orange()
            )
            embed.set_footer(text=f"Annonce publiée par {ctx.author.display_name}")

            await ctx.send(embed=embed)

    @bot.command(
            name="generate",
            help='[ADMIN] Ajoute de l’argent à un personnage.\nExemple : !generate @User "TEST A" 500'
        )
        @commands.has_permissions(administrator=True)
        async def generate_money(ctx, *, args):
            """Permet à un administrateur de générer de l’argent pour un personnage"""
            mentions = ctx.message.mentions
            if not mentions:
                return await ctx.send("❌ Mentionne l'utilisateur. Ex : `!generate @User \"Nom\" 500`")
            target = mentions[0]

            quotes = extract_quotes(args)
            if not quotes:
                return await ctx.send('❌ Indique le nom du personnage entre guillemets. Ex : `!generate @User "Nom du perso" 500`')

            char_name = quotes[0]
            remaining = args.replace(f'"{char_name}"', '').replace(target.mention, '').strip()

            try:
                amount = int(remaining.split()[0])
            except Exception:
                return await ctx.send('❌ Montant invalide. Ex : `!generate @User "Nom" 500`')

            if amount <= 0:
                return await ctx.send("❌ Le montant doit être positif.")

            user_id = str(target.id)
            char = get_user_char(user_id, char_name)
            if not char:
                return await ctx.send(f"❌ {target.mention} n'a pas de personnage **{char_name}**.")

            char['pocket_money'] = char.get('pocket_money', 0) + amount
            save_user_char(user_id, char_name, char)

            await ctx.send(f"✅ {amount}$ ajoutés à **{char_name}** ({target.mention}). Nouveau solde en poche : {char['pocket_money']}$")

