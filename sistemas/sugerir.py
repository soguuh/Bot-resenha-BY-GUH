import discord
from discord.ext import commands
from discord import app_commands


class Sugerir(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(
        name="sugerir",
        description="Envia uma sugestão para um canal deste servidor."
    )
    @app_commands.describe(
        canal="Canal onde a sugestão será publicada",
        sugestao="Sua ideia ou sugestão"
    )
    @app_commands.guild_only()
    async def sugerir(
        self,
        interaction: discord.Interaction,
        canal: discord.TextChannel,
        sugestao: str
    ):
        sugestao = sugestao.strip()

        if not sugestao:
            await interaction.response.send_message(
                "Escreva sua sugestão antes de enviar.",
                ephemeral=True
            )
            return

        if len(sugestao) > 3000:
            await interaction.response.send_message(
                "A sugestão é muito longa. Use até 3.000 caracteres.",
                ephemeral=True
            )
            return

        embed = discord.Embed(
            title="💡 Nova sugestão",
            description=sugestao,
            color=0x8B5CF6
        )
        embed.add_field(
            name="Enviada por",
            value=interaction.user.mention,
            inline=False
        )
        embed.set_footer(text=f"ID do usuário: {interaction.user.id}")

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
                "Não consegui enviar a sugestão. Tente novamente.",
                ephemeral=True
            )
            return

        await interaction.response.send_message(
            f"Sugestão enviada para {canal.mention}. Obrigado pela ideia!",
            ephemeral=True
        )


async def setup(bot):
    await bot.add_cog(Sugerir(bot))