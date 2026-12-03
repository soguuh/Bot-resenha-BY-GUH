import discord
from discord.ext import commands
from discord import app_commands


class Ajuda(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(
        name="ajuda",
        description="Explica como usar um comando do bot."
    )
    @app_commands.describe(
        comando="Nome do comando, com ou sem a barra. Ex.: perfil ou mercado comprar"
    )
    async def ajuda(self, interaction: discord.Interaction, comando: str):
        nome = comando.strip().lower().removeprefix("/")

        encontrado = None

        # Procura comandos e grupos, inclusive subcomandos.
        for comando_raiz in self.bot.tree.get_commands():
            if comando_raiz.name == nome:
                encontrado = comando_raiz
                break

            if isinstance(comando_raiz, app_commands.Group):
                for subcomando in comando_raiz.commands:
                    nome_completo = f"{comando_raiz.name} {subcomando.name}"

                    if nome_completo == nome:
                        encontrado = subcomando
                        break

            if encontrado:
                break

        if encontrado is None:
            await interaction.response.send_message(
                f"Não encontrei o comando `/{nome}`. Confira o nome e tente novamente.",
                ephemeral=True
            )
            return

        descricao = encontrado.description or "Este comando não tem descrição cadastrada."

        embed = discord.Embed(
            title=f"❔ Como usar /{nome}",
            description=descricao,
            color=0x8B5CF6
        )

        embed.set_footer(text="DROPZIN • Central de ajuda")

        await interaction.response.send_message(
            embed=embed,
            ephemeral=True
        )


async def setup(bot):
    await bot.add_cog(Ajuda(bot))