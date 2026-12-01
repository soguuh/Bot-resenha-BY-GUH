import random 
import discord 

from discord.ext import commands
from discord import app_commands

COR = discord.Color.from_rgb(139, 92, 246)

def barra(valor):
    preenchido = round(valor / 10)
    return "🟪" * preenchido + "⬛" * (10 - preenchido)


class Interacoes(commands.Cog):

    def __init__(self, bot):
        self.bot = bot

    ## ship (/ship)

    @app_commands.command(
        name="ship",
        description="Cria uma dupla divertida entre dois membros. "
    )
    async def ship(
        self, 
        interaction: discord.Interaction,
        membro1: discord.Member,
        membro2: discord.Member

    ):
        if membro1.id == membro2.id:
            return await interaction.response.send_message(
                "Vocês precisam ser duas pessoas diferentes!",
                ephemeral=True
            )

        frases = [
            "Uma dupla que renderia um sitcom interia.",
            "A energia dessa dupla é imprevisível.",
            "Essa dupla com certeza sem pega no off.",
            "Essa dupla com certeza bate na mãe.",
            "Essa dupla com certeza tem falsidade no meio.",
            "Essa dupla se ama muito.",
            "Essa dupla é a melhor nos jogos quando estão jntas(o).",
            "Uma dupla com potencial enorme de crescer na vida.",
            "Uma dupla que se conhece desde criança.",
            "Uma dupla que faz coisas estranhas e bizarras.",
            "Essa dupla só tem viado.",
            "Uma dupla 100% parceria e confiança.",
            "Essa dupla é os melhores nos role.",
            "Uma dupla que nunca se separa.",
            "Uma dupla escumungada pra caralho.",
            "Uma dupla que certamente criaria histórias memoráveis.",
            "Essa combinação merece um episódio especial.",
            "Compatibilidade de broderagem detectada.",
            "Uma combinação que ninguém esperava.",
            "O servidor não estava preparado para essa dupla.",
            "Se fossem uma equipe, provavelmente dominariam os memes."

        ]

        porcentagem = random.randint(0, 100)

        embed = discord.Embed(
            tittle="💜 Bot By Guh • Ship",
            description=(
                f"**{membro1.display_name}** x "
                f"**{membro2.display_name}**\n\n"
                f"{random.choice(frases)}"
            ),
            color=COR
        )

        embed.add_field(
            name="💞 Índice",
            value=f"{barra(porcentagem)}\n**{porcentagem}%**",
            inline=False
        )

        embed.set_footer(
            text="Resultado aleatório de entreterimento."
        )

        await interaction.response.send_message(embed=embed)

    ## abraço (/abraco)

    @app_commands.command(
        name="abraco",
        description="Manda um abraço virtual para alguém."
    )

    async def abraco(
        self,
        interaction: discord.Interaction,
        membro: discord.Member
    ):

        frases = [
            "recebeu um abraço virtual cheio de carinho.",
            "ganhou um abraço daqueles que melhoram o dia.",
            "foi contemplado com um abraço comunitário.",
            "recebeu um abraço virtual do Jarvis Nordestino (BOT).",
            "ganhou um abraço simbólico de amizade.",
            "foi selecionado para o abraço do dia."
        ]

        embed = discord.Embed(
            tittle="🫂 Abraço virtual",
            description=(
                f"{interaction.user.mention} mandou um abraço para "
                f"{membro.choice(frases)}"
            ),
            color=COR
        )

        await interaction.response.send_message(embed=embed)

    ## tapa (/tapa)

    @app_commands.command(
        name="tapa",
        description="Uma brincadeira entre membros da resenha."
    )

    async def tapa(
        self,
        interaction: discord.Interaction,
        membro: discord.Member
    ):

        if membro.id == interaction.user.id:
            return await interaction.response.send_message(
                "Não vale escolher você mesmo para essa resenha, quer vacilar é?",
                ephemeral=True
            )

        frases = [
            "distribuiu um tapa.",
            "ativou o efeito sonoro imaginário: PÁ!",
            "lançou um tapa de novela, completamente chola.",
            "TA PORRA, meteu de bicho na cara dele.",
        ]

        embed = discord.Embed(
            title="🥊 Bot By Guh • Cena de comédia",
            description=(
                f"{interaction.user.mention} {random.choice(frases)}\n\n"
                f"🎭 Alvo da brincadeira: {membro.mention}"
            ),
            color=COR
        )

        embed.set_footer(
            text="Resenha máxima 🔥"
        )

        await interaction.response.send_message(embed=embed)

    ## roubar sorte (/roubar sorte)

    @app_commands.command(
        name="roubar-sorte",
        description="Tenta roubar uma quantidade fictícia de sorte."
    )
    async def roubar_sorte(
        self,
        interaction: discord.Interaction,
        membro: discord.Member
    ):

        if membro.id == interaction.user.id:
            return await interaction.response.send_message(
                "Você não pode roubar sua própria sorte!",
                ephemeral=True
            )

        sorte = random.randint(1, 100)

        resultados = [
            "A sorte escapou por pouco!",
            "O destino decidiu colaborar.",
            "Uma operação extremamente suspeita de sorte.",
            "O universo fez uma transferência simbólica.",
            "A sorte foi redistribuída pelo caos.",
            "O DROPZIN testemunhou uma movimentação cósmica."
        ]

        embed = discord.Embed(
            title="🍀 Roubo de sorte",
            description=(
                f"{interaction.user.mention} tentou roubar a sorte "
                f"de {membro.mention}!\n\n"
                f"🍀 **Sorte transferida ficticiamente:** {sorte}%\n"
                f"📜 {random.choice(resultados)}"
            ),
            color=COR
        )

        embed.set_footer(
            text="A sorte é fictícia e não altera nada."
        )

        await interaction.response.send_message(embed=embed)

    ## compatibilidade (/compatibilidade)

    @app_commands.command(
        name="compatibilidade",
        description="Calcula uma compatibilidade fictícia entre dois membros."
    )
    async def compatibilidade(
        self,
        interaction: discord.Interaction,
        membro1: discord.Member,
        membro2: discord.Member
    ):

        if membro1.id == membro2.id:
            return await interaction.response.send_message(
                "Escolha duas pessoas diferentes!",
                ephemeral=True
            )

        porcentagem = random.randint(0, 100)

        if porcentagem <= 20:
            mensagem = "Uma combinação caótica, segundo o algoritmo."
        elif porcentagem <= 40:
            mensagem = "Compatibilidade imprevisível."
        elif porcentagem <= 60:
            mensagem = "Uma parceria razoavelmente interessante."
        elif porcentagem <= 80:
            mensagem = "O algoritmo detectou uma boa combinação."
        else:
            mensagem = "Uma combinação fictícia digna de destaque!"

        embed = discord.Embed(
            title="🔮 Compatibilidade",
            description=(
                f"{membro1.mention} + {membro2.mention}\n\n"
                f"**{mensagem}**"
            ),
            color=COR
        )

        embed.add_field(
            name="📊 Resultado",
            value=f"{barra(porcentagem)}\n**{porcentagem}%**",
            inline=False
        )

        embed.set_footer(
            text="Cálculo aleatório • Apenas entretenimento"
        )

        await interaction.response.send_message(embed=embed)

   ## destino (/destino)

    @app_commands.command(
        name="destino",
        description="Gera uma previsão aleatória e engraçada."
    )
    async def destino(
        self,
        interaction: discord.Interaction,
        membro: discord.Member = None
    ):

        alvo = membro or interaction.user

        previsoes = [
            "Em breve, você será responsável por uma discussão sobre algo completamente inútil.",
            "Uma mensagem inesperada pode transformar seu dia em uma comédia.",
            "Seu futuro contém uma quantidade suspeita de memes.",
            "Você poderá descobrir uma habilidade que ninguém pediu.",
            "O destino prevê uma longa conversa que começou com 'oi'.",
            "Uma missão inesperada aparecerá no seu caminho.",
            "Sua próxima conquista será completamente imprevisível.",
            "Um dia você entenderá por que entrou neste servidor. Talvez.",
            "O universo está preparando uma coincidência estranha.",
            "Seu próximo grande feito pode ser simplesmente dormir cedo.",
            "Um meme será enviado no momento mais inoportuno.",
            "O destino recomenda não confiar em previsões feitas por bots."
        ]

        embed = discord.Embed(
            title="🔮 DROPZIN • Seu destino",
            description=(
                f"**Destino de {alvo.display_name}:**\n\n"
                f"{random.choice(previsoes)}"
            ),
            color=COR
        )

        embed.set_thumbnail(url=alvo.display_avatar.url)

        embed.set_footer(
            text="Previsão fictícia gerada pelo DROPZIN."
        )

        await interaction.response.send_message(embed=embed)

  ## desafio (/desafio)

    @app_commands.command(
        name="desafio",
        description="Cria um desafio divertido para um membro."
    )
    async def desafio(
        self,
        interaction: discord.Interaction,
        membro: discord.Member = None
    ):

        alvo = membro or interaction.user

        desafios = [
            "Escreva uma frase sem usar a letra A.",
            "Diga três filmes em menos de 10 segundos.",
            "Invente um nome para um planeta fictício.",
            "Crie uma frase usando as palavras: nuvem, relógio e pizza.",
            "Conte uma curiosidade interessante.",
            "Invente um título de filme completamente absurdo.",
            "Descreva um jogo usando apenas três palavras.",
            "Escreva uma mini-história de duas frases.",
            "Diga cinco animais sem repetir.",
            "Crie um slogan para o DROPZIN.",
            "Invente um superpoder inútil e explique como funciona.",
            "Escolha um emoji para representar seu dia e explique."
        ]

        embed = discord.Embed(
            title="🎯 Desafio do DROPZIN",
            description=(
                f"**Participante:** {alvo.mention}\n\n"
                f"📝 **Desafio:**\n{random.choice(desafios)}"
            ),
            color=COR
        )

        embed.set_footer(
            text="Desafio recreativo • Participação voluntária"
        )

        await interaction.response.send_message(embed=embed)

    ## quem (/quem)

    @app_commands.command(
        name="quem",
        description="Faz uma pergunta e sorteia um membro do servidor."
    )
    @app_commands.describe(
        pergunta="Pergunta divertida para o servidor."
    )
    async def quem(
        self,
        interaction: discord.Interaction,
        pergunta: str
    ):

        pergunta = pergunta.strip()

        if not pergunta or len(pergunta) > 180:
            return await interaction.response.send_message(
                "A pergunta precisa ter entre 1 e 180 caracteres.",
                ephemeral=True
            )

        membros = [
            membro
            for membro in interaction.guild.members
            if not membro.bot
        ]

        if not membros:
            return await interaction.response.send_message(
                "Não encontrei membros para o sorteio.",
                ephemeral=True
            )

        escolhido = random.choice(membros)

        embed = discord.Embed(
            title="👀 Quem...",
            description=(
                f"**{pergunta}**\n\n"
                f"🎲 Minha escolha: {escolhido.mention}"
            ),
            color=COR
        )

        embed.set_thumbnail(url=escolhido.display_avatar.url)

        embed.set_footer(
            text="Escolha completamente aleatória."
        )

        await interaction.response.send_message(embed=embed)


async def setup(bot):
    await bot.add_cog(Interacoes(bot))
