import asyncio
import sqlite3
import time 

import discord
from discord import app_commands
from discord.ext import commands

DB = "leilao.db"
SALDO_INICIAL = 1000
LANCE_MINIMO = 320

def conectar():
    return sqlite3.connect(DB)

def preparar_db():
    with conectar() as con:
        con.execute("""
            CREATE TABLE IF NOT EXISTS saldos (
                guild_id INTEGER,
                user_id INTEGER,
                moedas INTEGER NOT NULL DEFAULT 1000,
                PRIMARY KEY (guild_id, user_id)
            )
        """)

        con.execute("""
            CREATE TABLE IF NOT EXISTS inventario (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                guild_id INTEGER,
                user_id INTEGER,
                item TEXT,
                valor INTEGER,
                data TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)


def obter_saldo(guild_id, user_id):
    with conectar() as con:
        con.execute("""
            INSERT OR IGNORE INTO saldos
            (guild_id, user_id, moedas)
            VALUES (?, ?, ?)
        """, (guild_id, user_id, SALDO_INICIAL))

        row = con.execute("""
            SELECT moedas FROM saldos
            WHERE guild_id = ? AND user_id = ?
        """, (guild_id, user_id)).fetchone()

        return row[0]


def alterar_saldo(guild_id, user_id, valor):
    with conectar() as con:
        con.execute("""
            INSERT OR IGNORE INTO saldos
            (guild_id, user_id, moedas)
            VALUES (?, ?, ?)
        """, (guild_id, user_id, SALDO_INICIAL))

        con.execute("""
            UPDATE saldos
            SET moedas = moedas + ?
            WHERE guild_id = ? AND user_id = ?
        """, (valor, guild_id, user_id))


def adicionar_item(guild_id, user_id, item, valor):
    with conectar() as con:
        con.execute("""
            INSERT INTO inventario
            (guild_id, user_id, item, valor)
            VALUES (?, ?, ?, ?)
        """, (guild_id, user_id, item, valor))


class Leilao(commands.Cog):

    def __init__(self, bot):
        self.bot = bot
        self.leiloes = {}
        preparar_db()

    leilao = app_commands.Group(
        name="leilao",
        description="Sistema de leilões virtuais."
    )

    @leilao.command(
        name="iniciar",
        description="Abre um novo leilão."
    )
    @app_commands.describe(
        item="Descrição do lote",
        duracao="Duração em segundos (30 a 300)"
    )
    async def iniciar(
        self,
        interaction: discord.Interaction,
        item: app_commands.Range[str, 3, 200],
        duracao: app_commands.Range[int, 30, 300] = 60
    ):

        guild_id = interaction.guild_id

        if guild_id in self.leiloes:
            if self.leiloes[guild_id]["ativo"]:
                await interaction.response.send_message(
                    "Já existe um leilão ativo neste servidor.",
                    ephemeral=True
                )
                return

        leilao_atual = {
            "item": item,
            "ativo": True,
            "guild_id": guild_id,
            "canal": interaction.channel,
            "duracao": duracao,
            "fim": time.time() + duracao,
            "lances": {},
            "maior_lance": 0,
            "vencedor": None
        }

        self.leiloes[guild_id] = leilao_atual

        embed = discord.Embed(
            title="🔨 LEILÃO DROPZIN",
            description=f"**Lote:** {item}",
            color=0x8B5CF6
        )

        embed.add_field(
            name="Lance mínimo",
            value=f"{LANCE_MINIMO} moedas",
            inline=True
        )

        embed.add_field(
            name="Duração",
            value=f"{duracao} segundos",
            inline=True
        )

        embed.add_field(
            name="Como participar",
            value="Use `/lance` para enviar seu lance.",
            inline=False
        )

        await interaction.response.send_message(embed=embed)

        asyncio.create_task(
            self.encerrar(guild_id, duracao)
        )

    async def encerrar(self, guild_id, duracao):

        await asyncio.sleep(duracao)

        leilao = self.leiloes.get(guild_id)

        if not leilao or not leilao["ativo"]:
            return

        leilao["ativo"] = False

        vencedor = leilao["vencedor"]
        valor = leilao["maior_lance"]
        item = leilao["item"]
        canal = leilao["canal"]

        if vencedor is None:
            await canal.send(
                f"🔨 O leilão de **{item}** terminou sem lances."
            )
            return

        # Revalidação de saldo antes do débito
        saldo = obter_saldo(guild_id, vencedor)

        if saldo < valor:
            await canal.send(
                "❌ O vencedor não possui saldo suficiente. "
                "O lote foi cancelado."
            )
            return

        alterar_saldo(guild_id, vencedor, -valor)

        adicionar_item(
            guild_id,
            vencedor,
            item,
            valor
        )

        embed = discord.Embed(
            title="🏆 LEILÃO ENCERRADO",
            description=f"**Lote:** {item}",
            color=0x8B5CF6
        )

        embed.add_field(
            name="Vencedor",
            value=f"<@{vencedor}>",
            inline=True
        )

        embed.add_field(
            name="Arremate",
            value=f"{valor:,} moedas".replace(",", "."),
            inline=True
        )

        embed.add_field(
            name="Recibo",
            value=(
                "Item adquirido com moedas virtuais.\n"
                "Nenhum dinheiro real envolvido."
            ),
            inline=False
        )

        await canal.send(embed=embed)

    @app_commands.command(
        name="lance",
        description="Faça um lance no leilão atual."
    )
    @app_commands.describe(
        valor="Valor total do seu lance"
    )
    async def lance(
        self,
        interaction: discord.Interaction,
        valor: app_commands.Range[int, 10, 1000000]
    ):

        guild_id = interaction.guild_id

        leilao = self.leiloes.get(guild_id)

        if not leilao or not leilao["ativo"]:
            await interaction.response.send_message(
                "Não existe leilão ativo.",
                ephemeral=True
            )
            return

        if time.time() >= leilao["fim"]:
            await interaction.response.send_message(
                "O tempo deste leilão acabou.",
                ephemeral=True
            )
            return

        user_id = interaction.user.id

        maior_lance = leilao["maior_lance"]

        if valor <= maior_lance:
            await interaction.response.send_message(
                f"Seu lance precisa superar "
                f"{maior_lance:,} moedas.".replace(",", "."),
                ephemeral=True
            )
            return

        saldo = obter_saldo(guild_id, user_id)

        if valor > saldo:
            await interaction.response.send_message(
                f"Saldo insuficiente! Você tem "
                f"{saldo:,} moedas.".replace(",", "."),
                ephemeral=True
            )
            return

        leilao["lances"][user_id] = valor
        leilao["maior_lance"] = valor
        leilao["vencedor"] = user_id

        await interaction.response.send_message(
            f"🔨 {interaction.user.mention} ofereceu "
            f"{valor:,} moedas!".replace(",", ".")
        )

    @app_commands.command(
        name="saldo",
        description="Consulte seu saldo de moedas."
    )
    async def saldo(self, interaction: discord.Interaction):

        saldo = obter_saldo(
            interaction.guild_id,
            interaction.user.id
        )

        embed = discord.Embed(
            title="💰 Carteira DROPZIN",
            color=0x8B5CF6
        )

        embed.add_field(
            name="Saldo",
            value=f"{saldo:,} moedas".replace(",", ".")
        )

        await interaction.response.send_message(
            embed=embed,
            ephemeral=True
        )

    @app_commands.command(
        name="inventario",
        description="Consulte os itens adquiridos."
    )
    async def inventario(
        self,
        interaction: discord.Interaction
    ):

        with conectar() as con:
            itens = con.execute("""
                SELECT item, valor, data
                FROM inventario
                WHERE guild_id = ? AND user_id = ?
                ORDER BY id DESC
                LIMIT 20
            """, (
                interaction.guild_id,
                interaction.user.id
            )).fetchall()

        if not itens:
            await interaction.response.send_message(
                "Seu inventário está vazio.",
                ephemeral=True
            )
            return

        embed = discord.Embed(
            title="🎒 Inventário",
            color=0x8B5CF6
        )

        for i, (item, valor, data) in enumerate(itens, 1):
            embed.add_field(
                name=f"{i}. {item[:200]}",
                value=f"Arrematado por {valor:,} moedas".replace(",", "."),
                inline=False
            )

        await interaction.response.send_message(
            embed=embed,
            ephemeral=True
        )

    @app_commands.command(
        name="leiloes",
        description="Consulte o estado do leilão atual."
    )
    async def leiloes(
        self,
        interaction: discord.Interaction
    ):

        leilao = self.leiloes.get(interaction.guild_id)

        if not leilao or not leilao["ativo"]:
            await interaction.response.send_message(
                "Não há leilão ativo neste servidor.",
                ephemeral=True
            )
            return

        embed = discord.Embed(
            title="🔨 Leilão em andamento",
            color=0x8B5CF6
        )

        embed.add_field(
            name="Lote",
            value=leilao["item"],
            inline=False
        )

        embed.add_field(
            name="Maior lance",
            value=f"{leilao['maior_lance']:,} moedas".replace(",", "."),
            inline=True
        )

        embed.add_field(
            name="Líder",
            value=(
                f"<@{leilao['vencedor']}>"
                if leilao["vencedor"]
                else "Ninguém"
            ),
            inline=True
        )

        embed.add_field(
            name="Tempo restante",
            value=f"{max(0, int(leilao['fim'] - time.time()))} segundos",
            inline=True
        )

        await interaction.response.send_message(
            embed=embed,
            ephemeral=True
        )


async def setup(bot):
    await bot.add_cog(Leilao(bot))