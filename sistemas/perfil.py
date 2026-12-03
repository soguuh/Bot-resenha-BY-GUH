import random
import sqlite3
import time
from pathlib import Path

import discord
from discord.ext import commands
from discord import app_commands


DB_PATH = Path(__file__).resolve().parent / "perfil.db"
COOLDOWN_XP = 60


def conectar():
    conexao = sqlite3.connect(DB_PATH)
    conexao.execute("""
        CREATE TABLE IF NOT EXISTS perfis (
            guild_id INTEGER NOT NULL,
            user_id INTEGER NOT NULL,
            xp INTEGER NOT NULL DEFAULT 0,
            mensagens INTEGER NOT NULL DEFAULT 0,
            PRIMARY KEY (guild_id, user_id)
        )
    """)
    return conexao


class Perfil(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.ultimo_xp = {}

        with conectar():
            pass

    @commands.Cog.listener()
    async def on_message(self, mensagem: discord.Message):
        if mensagem.guild is None or mensagem.author.bot:
            return

        chave = (mensagem.guild.id, mensagem.author.id)
        agora = time.time()

        if agora - self.ultimo_xp.get(chave, 0) < COOLDOWN_XP:
            return

        self.ultimo_xp[chave] = agora
        ganho = random.randint(5, 15)

        with conectar() as conexao:
            conexao.execute("""
                INSERT INTO perfis (guild_id, user_id, xp, mensagens)
                VALUES (?, ?, ?, 1)
                ON CONFLICT(guild_id, user_id)
                DO UPDATE SET
                    xp = xp + excluded.xp,
                    mensagens = mensagens + 1
            """, (mensagem.guild.id, mensagem.author.id, ganho))

    @app_commands.command(
        name="perfil",
        description="Mostra o perfil, XP e nível de um membro."
    )
    @app_commands.describe(
        membro="Membro cujo perfil você quer consultar"
    )
    @app_commands.guild_only()
    async def perfil(
        self,
        interaction: discord.Interaction,
        membro: discord.Member = None
    ):
        membro = membro or interaction.user

        with conectar() as conexao:
            resultado = conexao.execute("""
                SELECT xp, mensagens
                FROM perfis
                WHERE guild_id = ? AND user_id = ?
            """, (interaction.guild.id, membro.id)).fetchone()

        xp, mensagens = resultado or (0, 0)

        nivel = int((xp / 100) ** 0.5)
        xp_nivel_atual = nivel ** 2 * 100
        xp_proximo_nivel = (nivel + 1) ** 2 * 100
        progresso = xp - xp_nivel_atual
        necessario = xp_proximo_nivel - xp_nivel_atual

        embed = discord.Embed(
            title=f"👤 Perfil de {membro.display_name}",
            color=0x8B5CF6
        )
        embed.set_thumbnail(url=membro.display_avatar.url)

        embed.add_field(
            name="⭐ Nível",
            value=f"`{nivel}`",
            inline=True
        )
        embed.add_field(
            name="✨ XP total",
            value=f"`{xp}`",
            inline=True
        )
        embed.add_field(
            name="💬 Mensagens contabilizadas",
            value=f"`{mensagens}`",
            inline=True
        )

        embed.add_field(
            name="📈 Progresso para o próximo nível",
            value=f"`{progresso}/{necessario} XP`",
            inline=False
        )

        embed.set_footer(text=f"Servidor: {interaction.guild.name}")

        await interaction.response.send_message(
            embed=embed,
            ephemeral=True
        )


async def setup(bot):
    await bot.add_cog(Perfil(bot))