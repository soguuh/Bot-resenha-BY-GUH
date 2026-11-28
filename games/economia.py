import random
import time
import discord
from discord import app_commands
from discord.ext import commands
from .economia_db import (
    preparar_db, conectar, saldo, mudar_saldo, registrar,
    cooldown_restante, definir_cooldown
)

DAILY = 86400
TRABALHO = 3600
TRABALHOS = [
    ("Programador freelancer", 180, 350),
    ("Designer", 150, 300),
    ("Entregador", 100, 220),
    ("Caçador de bugs fictício", 200, 380),
    ("Organizador de eventos", 120, 280),
    ("Editor de vídeo", 160, 320),
    ("Assistente virtual", 100, 240),
]

def fmt(n):
    return f"{n:,}".replace(",", ".")

class Economia(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        preparar_db()

    @app_commands.command(name="daily", description="Resgate sua recompensa diária.")
    async def daily(self, interaction: discord.Interaction):
        if not interaction.guild_id:
            return await interaction.response.send_message("Use este comando em um servidor.", ephemeral=True)
        with conectar() as con:
            con.execute("BEGIN IMMEDIATE")
            restante = cooldown_restante(con, interaction.guild_id, interaction.user.id, "daily", DAILY)
            if restante:
                horas, minutos = divmod(restante, 3600)
                minutos = minutos // 60
                await interaction.response.send_message(
                    f"⏳ Seu daily já foi resgatado. Tente novamente em **{horas}h {minutos}min**.",
                    ephemeral=True)
                return
            valor = random.randint(200, 350)
            mudar_saldo(con, interaction.guild_id, interaction.user.id, valor)
            definir_cooldown(con, interaction.guild_id, interaction.user.id, "daily")
            registrar(con, interaction.guild_id, interaction.user.id, "daily", valor, "Recompensa diária")
        await interaction.response.send_message(f"💰 Você recebeu **{fmt(valor)} moedas** no daily!")

    @app_commands.command(name="trabalhar", description="Faça um trabalho fictício e ganhe moedas.")
    async def trabalhar(self, interaction: discord.Interaction):
        if not interaction.guild_id:
            return await interaction.response.send_message("Use este comando em um servidor.", ephemeral=True)
        with conectar() as con:
            con.execute("BEGIN IMMEDIATE")
            restante = cooldown_restante(con, interaction.guild_id, interaction.user.id, "trabalho", TRABALHO)
            if restante:
                minutos = restante // 60
                await interaction.response.send_message(
                    f"⏳ Você já trabalhou recentemente. Volte em **{minutos} min**.",
                    ephemeral=True)
                return
            trabalho, minimo, maximo = random.choice(TRABALHOS)
            valor = random.randint(minimo, maximo)
            mudar_saldo(con, interaction.guild_id, interaction.user.id, valor)
            definir_cooldown(con, interaction.guild_id, interaction.user.id, "trabalho")
            registrar(con, interaction.guild_id, interaction.user.id, "trabalho", valor, trabalho)
        await interaction.response.send_message(
            f"🧰 Você trabalhou como **{trabalho}** e recebeu **{fmt(valor)} moedas**!")

    @app_commands.command(name="transferir", description="Transfira moedas virtuais para outro membro.")
    @app_commands.describe(membro="Quem receberá", valor="Quantidade de moedas")
    async def transferir(self, interaction: discord.Interaction, membro: discord.Member,
                         valor: app_commands.Range[int, 1, 1000000]):
        if not interaction.guild_id:
            return await interaction.response.send_message("Use este comando em um servidor.", ephemeral=True)
        if membro.bot or membro.id == interaction.user.id:
            return await interaction.response.send_message("Escolha outro membro que não seja bot nem você.", ephemeral=True)
        with conectar() as con:
            con.execute("BEGIN IMMEDIATE")
            atual = saldo(con, interaction.guild_id, interaction.user.id)
            if atual < valor:
                return await interaction.response.send_message("Saldo insuficiente.", ephemeral=True)
            mudar_saldo(con, interaction.guild_id, interaction.user.id, -valor)
            mudar_saldo(con, interaction.guild_id, membro.id, valor)
            registrar(con, interaction.guild_id, interaction.user.id, "transferencia_enviada", -valor, f"Para {membro.id}")
            registrar(con, interaction.guild_id, membro.id, "transferencia_recebida", valor, f"De {interaction.user.id}")
        await interaction.response.send_message(
            f"💸 {interaction.user.mention} transferiu **{fmt(valor)} moedas** para {membro.mention}.")

    @app_commands.command(name="ranking_economia", description="Veja os maiores saldos deste servidor.")
    async def ranking_economia(self, interaction: discord.Interaction):
        if not interaction.guild_id:
            return await interaction.response.send_message("Use este comando em um servidor.", ephemeral=True)
        with conectar() as con:
            rows = con.execute("SELECT user_id,moedas FROM saldos WHERE guild_id=? ORDER BY moedas DESC LIMIT 10",
                               (interaction.guild_id,)).fetchall()
        embed = discord.Embed(title="🏆 Ranking de moedas DROPZIN", color=0x8B5CF6)
        if not rows:
            embed.description = "Ainda não há saldos registrados."
        else:
            embed.description = "\\n".join(
                f"**{i}.** <@{row['user_id']}> — **{fmt(row['moedas'])}** moedas"
                for i, row in enumerate(rows, 1))
        await interaction.response.send_message(embed=embed)

    @app_commands.command(name="historico_economia", description="Veja suas transações recentes.")
    async def historico_economia(self, interaction: discord.Interaction):
        if not interaction.guild_id:
            return await interaction.response.send_message("Use este comando em um servidor.", ephemeral=True)
        with conectar() as con:
            rows = con.execute("""SELECT tipo,valor,detalhe,data FROM economia_transacoes
                WHERE guild_id=? AND user_id=? ORDER BY id DESC LIMIT 10""",
                (interaction.guild_id, interaction.user.id)).fetchall()
        if not rows:
            return await interaction.response.send_message("Você ainda não possui transações.", ephemeral=True)
        embed = discord.Embed(title="📜 Histórico de economia", color=0x8B5CF6)
        for row in rows:
            sinal = "+" if row["valor"] >= 0 else ""
            embed.add_field(name=f"{row['tipo']} • {sinal}{fmt(row['valor'])}",
                            value=f"{row['detalhe']}\\n{row['data']}", inline=False)
        await interaction.response.send_message(embed=embed, ephemeral=True)


async def setup(bot):
    await bot.add_cog(Economia(bot))
