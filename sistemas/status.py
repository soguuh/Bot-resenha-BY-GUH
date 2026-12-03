import discord
from discord.ext import commands
from discord import app_commands


class Status(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(
        name="status",
        description="Mostra o estado e a latência do bot."
    )
    async def status(self, interaction: discord.Interaction):
        latencia = round(self.bot.latency * 1000)

        embed = discord.Embed(
            title="📡 Status do Bot By Guh",
            color=0x8B5CF6
        )

        embed.add_field(
            name="🏓 Latência",
            value=f"`{latencia} ms`",
            inline=True
        )

        embed.add_field(
            name="🌐 Servidores",
            value=f"`{len(self.bot.guilds)}`",
            inline=True
        )

        embed.add_field(
            name="👥 Membros",
            value=f"`{sum(g.member_count or 0 for g in self.bot.guilds):,}`",
            inline=True
        )

        embed.set_footer(
            text="Bot By Guh • Monitoramento"
        )

        await interaction.response.send_message(
            embed=embed,
            ephemeral=True
        )


async def setup(bot):
    await bot.add_cog(Status(bot))