import discord
from discord import app_commands
from discord.ext import commands
from .economia_db import (
    preparar_db, conectar, saldo, mudar_saldo, registrar,
    quantidade_item, remover_itens, adicionar_itens, CATALOGO
)

def fmt(n):
    return f"{n:,}".replace(",", ".")

class Loja(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        preparar_db()

    @app_commands.command(name="loja", description="Veja os itens disponíveis na loja DROPZIN.")
    async def loja_cmd(self, interaction: discord.Interaction):
        embed = discord.Embed(title="🛒 Loja DROPZIN", color=0x8B5CF6,
                              description="Use `/comprar` para adquirir um item.")
        for nome, dados in CATALOGO.items():
            embed.add_field(name=nome.title(),
                           value=f"**Preço:** {fmt(dados['buy'])} moedas\\n**Venda:** {fmt(dados['sell'])} moedas\\n{dados['desc']}",
                           inline=False)
        await interaction.response.send_message(embed=embed, ephemeral=True)

    @app_commands.command(name="comprar", description="Compre itens na loja virtual.")
    @app_commands.describe(item="Nome do item", quantidade="Quantidade")
    async def comprar(self, interaction: discord.Interaction, item: str,
                      quantidade: app_commands.Range[int, 1, 25]):
        nome = item.strip().lower()
        dados = CATALOGO.get(nome)
        if not dados:
            return await interaction.response.send_message(
                "Item não encontrado. Use `/loja` e digite o nome exatamente como aparece.", ephemeral=True)
        total = dados["buy"] * quantidade
        with conectar() as con:
            con.execute("BEGIN IMMEDIATE")
            atual = saldo(con, interaction.guild_id, interaction.user.id)
            if atual < total:
                return await interaction.response.send_message(
                    f"Saldo insuficiente. Você possui {fmt(atual)} moedas; precisa de {fmt(total)}.",
                    ephemeral=True)
            mudar_saldo(con, interaction.guild_id, interaction.user.id, -total)
            adicionar_itens(con, interaction.guild_id, interaction.user.id, nome.title(), quantidade, dados["buy"])
            registrar(con, interaction.guild_id, interaction.user.id, "compra_loja", -total,
                      f"{quantidade}x {nome.title()}")
        await interaction.response.send_message(
            f"🛒 Compra realizada: **{quantidade}x {nome.title()}** por **{fmt(total)} moedas**.")

    @app_commands.command(name="vender", description="Venda itens do inventário para a loja.")
    @app_commands.describe(item="Nome do item", quantidade="Quantidade a vender")
    async def vender(self, interaction: discord.Interaction, item: str,
                     quantidade: app_commands.Range[int, 1, 25]):
        nome = item.strip().lower()
        dados = CATALOGO.get(nome)
        if not dados:
            return await interaction.response.send_message(
                "Esse item não é comprado pela loja. Confira `/loja`.", ephemeral=True)
        total = dados["sell"] * quantidade
        with conectar() as con:
            con.execute("BEGIN IMMEDIATE")
            qtd = quantidade_item(con, interaction.guild_id, interaction.user.id, nome.title())
            if qtd < quantidade:
                return await interaction.response.send_message(
                    f"Você possui apenas **{qtd}x** desse item.", ephemeral=True)
            remover_itens(con, interaction.guild_id, interaction.user.id, nome.title(), quantidade)
            mudar_saldo(con, interaction.guild_id, interaction.user.id, total)
            registrar(con, interaction.guild_id, interaction.user.id, "venda_loja", total,
                      f"{quantidade}x {nome.title()}")
        await interaction.response.send_message(
            f"💰 Você vendeu **{quantidade}x {nome.title()}** e recebeu **{fmt(total)} moedas**.")

async def setup(bot):
    await bot.add_cog(Loja(bot))
