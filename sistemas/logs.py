import discord
from discord.ext import commands
from discord import app_commands


class Logs(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(
        name="logs",
        description="Consulta os registros de auditoria deste servidor."
    )
    @app_commands.checks.has_permissions(view_audit_log=True)
    @app_commands.guild_only()
    async def logs(self, interaction: discord.Interaction):
        await interaction.response.defer(ephemeral=True)

        try:
            registros = []

            async for entrada in interaction.guild.audit_logs(limit=10):
                autor = str(entrada.user) if entrada.user else "Desconhecido"
                
                try:
                    alvo = str(entrada.target) if entrada.target else "Não informado"
                except (TypeError, ValueError, AttributeError):
                    alvo = "Não Informado"
                    
                motivo = entrada.reason or "Sem motivo informado"
                horario = discord.utils.format_dt(
                    entrada.created_at,
                    style="R"
                )

                registros.append(
                    f"**Ação:** `{entrada.action.name}`\n"
                    f"**Autor:** {autor}\n"
                    f"**Alvo:** {alvo}\n"
                    f"**Quando:** {horario}\n"
                    f"**Motivo:** {motivo}"
                )

            if not registros:
                await interaction.followup.send(
                    "Não encontrei registros de auditoria recentes neste servidor.",
                    ephemeral=True
                )
                return

            embed = discord.Embed(
                title=f"📋 Auditoria • {interaction.guild.name}",
                description="\n\n".join(registros),
                color=0x8B5CF6
            )

            embed.set_footer(
                text="Exibindo até 10 registros recentes deste servidor"
            )

            await interaction.followup.send(
                embed=embed,
                ephemeral=True
            )

        except discord.Forbidden:
            await interaction.followup.send(
                "Não tenho permissão para ver o registro de auditoria deste servidor.",
                ephemeral=True
            )

        except discord.HTTPException:
            await interaction.followup.send(
                "O Discord não conseguiu fornecer os registros agora. Tente novamente.",
                ephemeral=True
            )


async def setup(bot):
    await bot.add_cog(Logs(bot))