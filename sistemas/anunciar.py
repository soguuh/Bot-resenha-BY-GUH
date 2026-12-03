import discord
from discord.ext import commands
from discord import app_commands


class Anunciar(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(
        name="anunciar",
        description="Envia um anúncio para um canal deste servidor."
    )
    @app_commands.describe(
        canal="Canal onde o anúncio será enviado",
        mensagem="Texto do anúncio"
    )
    @app_commands.checks.has_permissions(manage_guild=True)
    @app_commands.guild_only()
    async def anunciar(
        self,
        interaction: discord.Interaction,
        canal: discord.TextChannel,
        mensagem: str
    ):
        mensagem = mensagem.strip()

        if not mensagem:
            await interaction.response.send_message(
                "Escreva o texto do anúncio.",
                ephemeral=True
            )
            return

        if len(mensagem) > 4000:
            await interaction.response.send_message(
                "O anúncio é muito longo. Use até 4.000 caracteres.",
                ephemeral=True
            )
            return

        embed = discord.Embed(
            title="📢 Anúncio",
            description=mensagem,
            color=0x8B5CF6
        )
        embed.set_footer(text=f"Enviado por {interaction.user.display_name}")

        try:
            await canal.send(
                embed=embed,
                allowed_mentions=discord.AllowedMentions.none()
            )
        except discord.Forbidden:
            await interaction.response.send_message(
                "Não tenho permissão para enviar mensagens nesse canal.",
                ephemeral=True
            )
            return
        except discord.HTTPException:
            await interaction.response.send_message(
                "Não consegui enviar o anúncio. Tente novamente.",
                ephemeral=True
            )
            return

        await interaction.response.send_message(
            f"Anúncio enviado para {canal.mention}.",
            ephemeral=True
        )


async def setup(bot):
    await bot.add_cog(Anunciar(bot))