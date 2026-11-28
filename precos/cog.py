import discord
from discord import app_commands
from discord.ext import commands

from precos.preco import buscar_todas_lojas


class PrecoCog(commands.Cog):
    def __init__(self, bot: commands.Bot):
        self.bot = bot

    @app_commands.command(name="preco", description="Busca o preço de um produto em várias lojas")
    @app_commands.describe(produto="Nome do produto (ex: rx 6600)")
    async def preco(self, interaction: discord.Interaction, produto: str):
        await interaction.response.defer(thinking=True)

        resultados = await buscar_todas_lojas(produto)

        linhas = []
        for loja, valor, link in resultados:
            if link:
                linhas.append(f"**{loja}:** [{valor}]({link})")
            else:
                linhas.append(f"**{loja}:** {valor}")

        embed = discord.Embed(
            title=f"Preços: {produto}",
            description="\n".join(linhas),
            color=discord.Color.blurple(),
        )
        await interaction.followup.send(embed=embed)


async def setup(bot: commands.Bot):
    await bot.add_cog(PrecoCog(bot))