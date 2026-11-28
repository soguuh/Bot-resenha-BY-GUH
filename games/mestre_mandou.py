# games/mestre_mandou.py

import random
import asyncio
import time

import discord
from discord import app_commands
from discord.ext import commands


ORDENS_BOT = [
    "O mestre mandou mandar um emoji que representa sua segunda-feira.",
    "O mestre mandou inventar um nome para uma capivara astronauta.",
    "O mestre mandou escrever uma desculpa para chegar atrasado usando a palavra lasanha.",
    "O mestre mandou inventar um superpoder inútil.",
    "O mestre mandou descrever um robô que só sabe fazer uma coisa.",
    "O mestre mandou inventar o nome de um planeta.",
    "O mestre mandou escrever uma frase como se fosse um pirata.",
    "O mestre mandou inventar um título de filme absurdo.",
    "O mestre mandou criar um slogan para uma batata.",
    "O mestre mandou inventar um nome para uma banda de gatos.",
]

PREFIXO = "o mestre mandou"


class OrdemModal(discord.ui.Modal, title="Escrever a ordem"):
    ordem = discord.ui.TextInput(
        label="Sua ordem",
        placeholder="O mestre mandou...",
        max_length=300
    )

    def __init__(self, jogo):
        super().__init__()
        self.jogo = jogo

    async def on_submit(self, interaction: discord.Interaction):
        ordem = str(self.ordem.value).strip()

        if not ordem.lower().startswith(PREFIXO):
            await interaction.response.send_message(
                "Sua ordem precisa começar com **O mestre mandou**.",
                ephemeral=True
            )
            return

        await interaction.response.defer()

        await self.jogo.publicar_ordem(
            interaction.channel,
            ordem
        )


class EscolherVencedor(discord.ui.Select):

    def __init__(self, participantes):
        opcoes = [
            discord.SelectOption(
                label=nome[:100],
                value=str(uid)
            )
            for uid, nome in participantes.items()
        ]

        super().__init__(
            placeholder="Escolha quem cumpriu melhor...",
            options=opcoes[:25]
        )

    async def callback(self, interaction: discord.Interaction):
        jogo = self.view.jogo

        if interaction.user.id != jogo.mestre_id:
            await interaction.response.send_message(
                "Somente o mestre pode escolher o vencedor.",
                ephemeral=True
            )
            return

        vencedor_id = int(self.values[0])
        jogo.encerrado = True

        await interaction.response.send_message(
            f"🏆 O mestre escolheu <@{vencedor_id}> como vencedor!"
        )

        await jogo.finalizar()


class VencedorView(discord.ui.View):

    def __init__(self, jogo, participantes):
        super().__init__(timeout=60)
        self.jogo = jogo

        self.add_item(EscolherVencedor(participantes))


class MestreMandouView(discord.ui.View):

    def __init__(self, jogo):
        super().__init__(timeout=120)
        self.jogo = jogo

    @discord.ui.button(
        label="Escrever ordem",
        emoji="📝",
        style=discord.ButtonStyle.primary
    )
    async def escrever(
        self,
        interaction: discord.Interaction,
        button: discord.ui.Button
    ):
        if interaction.user.id != self.jogo.mestre_id:
            await interaction.response.send_message(
                "Somente o mestre pode escrever a ordem.",
                ephemeral=True
            )
            return

        await interaction.response.send_modal(
            OrdemModal(self.jogo)
        )


class Jogo:

    def __init__(self, bot, canal, mestre_id, bot_mestre, duracao):
        self.bot = bot
        self.canal = canal
        self.mestre_id = mestre_id
        self.bot_mestre = bot_mestre
        self.duracao = duracao

        self.participantes = {}
        self.respostas = {}
        self.encerrado = False
        self.ordem = None

    async def publicar_ordem(self, canal, ordem):
        if self.encerrado:
            return

        self.ordem = ordem

        embed = discord.Embed(
            title="👑 O mestre mandou!",
            description=ordem,
            color=0x8B5CF6
        )

        embed.add_field(
            name="Tempo",
            value=f"{self.duracao} segundos",
            inline=True
        )

        embed.add_field(
            name="Regra",
            value="Sua mensagem precisa começar com "
                  "**O mestre mandou** para valer.",
            inline=False
        )

        await canal.send(embed=embed)

        await asyncio.sleep(self.duracao)

        await self.finalizar()

    async def finalizar(self):
        if self.encerrado:
            return

        self.encerrado = True

        cumpriram = [
            uid for uid, resposta in self.respostas.items()
            if resposta["valida"]
        ]

        if not cumpriram:
            await self.canal.send(
                "⏰ Rodada encerrada! Ninguém cumpriu a ordem corretamente."
            )
            return

        if self.bot_mestre:
            vencedor_id = random.choice(cumpriram)

            await self.canal.send(
                f"🏆 O bot escolheu <@{vencedor_id}> "
                "como destaque da rodada!"
            )
        else:
            nomes = {
                uid: self.participantes[uid]
                for uid in cumpriram
            }

            await self.canal.send(
                "⏰ Tempo encerrado! O mestre pode escolher "
                "quem cumpriu melhor.",
                view=VencedorView(self, nomes)
            )


class MestreMandou(commands.Cog):

    def __init__(self, bot):
        self.bot = bot
        self.jogos = {}

    @app_commands.command(
        name="mestre-mandou",
        description="Inicia uma rodada de O Mestre Mandou."
    )
    @app_commands.describe(
        tempo="Tempo de resposta em segundos (15 a 120)"
    )
    async def mestre_mandou(
        self,
        interaction: discord.Interaction,
        tempo: app_commands.Range[int, 15, 120] = 30
    ):

        canal_id = interaction.channel_id

        if canal_id in self.jogos:
            jogo_existente = self.jogos[canal_id]

            if not jogo_existente.encerrado:
                await interaction.response.send_message(
                    "Já existe uma partida neste canal.",
                    ephemeral=True
                )
                return

        bot_mestre = random.choice([True, False])

        jogo = Jogo(
            self.bot,
            interaction.channel,
            interaction.user.id,
            bot_mestre,
            tempo
        )

        jogo.participantes[interaction.user.id] = (
            interaction.user.display_name
        )

        self.jogos[canal_id] = jogo

        if bot_mestre:
            ordem = random.choice(ORDENS_BOT)

            await interaction.response.send_message(
                "🤖 **O bot foi sorteado como mestre!**"
            )

            asyncio.create_task(
                jogo.publicar_ordem(
                    interaction.channel,
                    ordem
                )
            )

        else:
            await interaction.response.send_message(
                "👑 **Você foi sorteado como mestre!**\n"
                "Clique no botão para escrever sua ordem.",
                view=MestreMandouView(jogo)
            )

    @commands.Cog.listener()
    async def on_message(self, message):

        if message.author.bot:
            return

        jogo = self.jogos.get(message.channel.id)

        if not jogo or jogo.encerrado or not jogo.ordem:
            return

        if message.author.id == jogo.mestre_id:
            return

        if message.author.id not in jogo.participantes:
            jogo.participantes[message.author.id] = (
                message.author.display_name
            )

        valida = message.content.strip().lower().startswith(PREFIXO)

        jogo.respostas[message.author.id] = {
            "valida": valida,
            "mensagem": message.content
        }

        if valida:
            await message.add_reaction("✅")
        else:
            await message.add_reaction("❌")


async def setup(bot):
    await bot.add_cog(MestreMandou(bot))