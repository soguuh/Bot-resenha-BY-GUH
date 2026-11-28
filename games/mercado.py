import discord
from discord import app_commands
from discord.ext import commands
from .economia_db import (
    preparar_db, conectar, saldo, mudar_saldo, registrar,
    quantidade_item, remover_itens, adicionar_itens
)

def fmt(n):
    return f"{n:,}".replace(",", ".")

class MercadoGrupo(app_commands.Group):
    def __init__(self):
        super().__init__(name="mercado", description="Mercado entre membros do servidor.")

class Mercado(commands.Cog):
    mercado = MercadoGrupo()

    def __init__(self, bot):
        self.bot = bot
        preparar_db()

    @mercado.command(name="anunciar", description="Anuncie itens do seu inventário.")
    @app_commands.describe(item="Nome exato do item", quantidade="Quantidade", preco="Preço por unidade")
    async def anunciar_cmd(self, interaction: discord.Interaction, item: str,
                           quantidade: app_commands.Range[int, 1, 25],
                           preco: app_commands.Range[int, 1, 1000000]):
        item = item.strip()
        if len(item) < 2 or len(item) > 100:
            return await interaction.response.send_message("Nome do item inválido.", ephemeral=True)
        with conectar() as con:
            con.execute("BEGIN IMMEDIATE")
            qtd = quantidade_item(con, interaction.guild_id, interaction.user.id, item)
            if qtd < quantidade:
                return await interaction.response.send_message(f"Você possui apenas {qtd} desse item.", ephemeral=True)
            remover_itens(con, interaction.guild_id, interaction.user.id, item, quantidade)
            cur = con.execute("""INSERT INTO mercado_anuncios(guild_id,vendedor,item,quantidade,preco,criado)
                VALUES(?,?,?,?,?,strftime('%s','now'))""",
                (interaction.guild_id, interaction.user.id, item, quantidade, preco))
            anuncio_id = cur.lastrowid
            registrar(con, interaction.guild_id, interaction.user.id, "mercado_anuncio", 0,
                     f"Anúncio #{anuncio_id}: {quantidade}x {item}")
        embed = discord.Embed(title="📦 Anúncio criado", color=0x8B5CF6)
        embed.description = f"**#{anuncio_id} — {item}**\\nQuantidade: **{quantidade}**\\nPreço por unidade: **{fmt(preco)} moedas**"
        await interaction.response.send_message(embed=embed)

    @mercado.command(name="comprar", description="Compre um anúncio do mercado.")
    @app_commands.describe(anuncio="Número do anúncio", quantidade="Quantidade que deseja comprar")
    async def comprar_cmd(self, interaction: discord.Interaction,
                          anuncio: app_commands.Range[int, 1, 1000000],
                          quantidade: app_commands.Range[int, 1, 25]):
        with conectar() as con:
            con.execute("BEGIN IMMEDIATE")
            row = con.execute("SELECT * FROM mercado_anuncios WHERE id=? AND guild_id=?",
                              (anuncio, interaction.guild_id)).fetchone()
            if not row:
                return await interaction.response.send_message("Anúncio não encontrado.", ephemeral=True)
            if row["vendedor"] == interaction.user.id:
                return await interaction.response.send_message("Você não pode comprar seu próprio anúncio.", ephemeral=True)
            if row["quantidade"] < quantidade:
                return await interaction.response.send_message(
                    f"Esse anúncio possui apenas {row['quantidade']} unidades.", ephemeral=True)
            total = row["preco"] * quantidade
            comprador_saldo = saldo(con, interaction.guild_id, interaction.user.id)
            if comprador_saldo < total:
                return await interaction.response.send_message(
                    f"Saldo insuficiente. Você precisa de {fmt(total)} moedas.", ephemeral=True)
            mudar_saldo(con, interaction.guild_id, interaction.user.id, -total)
            mudar_saldo(con, interaction.guild_id, row["vendedor"], total)
            adicionar_itens(con, interaction.guild_id, interaction.user.id, row["item"], quantidade, row["preco"])
            if row["quantidade"] == quantidade:
                con.execute("DELETE FROM mercado_anuncios WHERE id=?", (anuncio,))
            else:
                con.execute("UPDATE mercado_anuncios SET quantidade=quantidade-? WHERE id=?",
                            (quantidade, anuncio))
            registrar(con, interaction.guild_id, interaction.user.id, "mercado_compra", -total,
                      f"#{anuncio}: {quantidade}x {row['item']}")
            registrar(con, interaction.guild_id, row["vendedor"], "mercado_venda", total,
                      f"#{anuncio}: {quantidade}x {row['item']}")
        await interaction.response.send_message(
            f"🤝 {interaction.user.mention} comprou **{quantidade}x {row['item']}** de <@{row['vendedor']}> por **{fmt(total)} moedas**.")

    @mercado.command(name="meus", description="Veja seus anúncios ativos.")
    async def meus_cmd(self, interaction: discord.Interaction):
        with conectar() as con:
            rows = con.execute("""SELECT id,item,quantidade,preco FROM mercado_anuncios
                WHERE guild_id=? AND vendedor=? ORDER BY id DESC""",
                (interaction.guild_id, interaction.user.id)).fetchall()
        if not rows:
            return await interaction.response.send_message("Você não tem anúncios ativos.", ephemeral=True)
        embed = discord.Embed(title="📦 Seus anúncios", color=0x8B5CF6)
        for row in rows:
            embed.add_field(name=f"#{row['id']} — {row['item']}",
                            value=f"Quantidade: {row['quantidade']}\\nPreço/unit.: {fmt(row['preco'])} moedas",
                            inline=False)
        await interaction.response.send_message(embed=embed, ephemeral=True)

    @mercado.command(name="cancelar", description="Cancela um anúncio e devolve os itens.")
    @app_commands.describe(anuncio="ID do anúncio")
    async def cancelar_cmd(self, interaction: discord.Interaction,
                          anuncio: app_commands.Range[int, 1, 1000000]):
        with conectar() as con:
            con.execute("BEGIN IMMEDIATE")
            row = con.execute("""SELECT * FROM mercado_anuncios
                WHERE id=? AND guild_id=? AND vendedor=?""",
                (anuncio, interaction.guild_id, interaction.user.id)).fetchone()
            if not row:
                return await interaction.response.send_message("Anúncio não encontrado ou não é seu.", ephemeral=True)
            adicionar_itens(con, interaction.guild_id, interaction.user.id, row["item"], row["quantidade"], row["preco"])
            con.execute("DELETE FROM mercado_anuncios WHERE id=?", (anuncio,))
            registrar(con, interaction.guild_id, interaction.user.id, "mercado_cancelamento", 0,
                      f"Anúncio #{anuncio} cancelado")
        await interaction.response.send_message(
            f"↩️ Anúncio **#{anuncio}** cancelado. Os itens foram devolvidos.")

async def setup(bot):
    await bot.add_cog(Mercado(bot))
