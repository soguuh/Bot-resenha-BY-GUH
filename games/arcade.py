import os
import sqlite3
import random
import asyncio
import discord
from discord import app_commands
from discord.ext import commands

DB_PATH = os.path.join(os.path.dirname(__file__), "arcade.db")

BONUS_INICIAL = 1000
PONTOS_POR_PARTIDA = 5

def conectar():
    return sqlite3.connect(DB_PATH)

def preparar_banco():
    with conectar() as db:
        db.execute("""
            CREATE TABLE IF NOT EXISTS arcade_pontos (
                guild_id INTEGER NOT NULL,
                user_id INTEGER NOT NULL,
                pontos INTEGER NOT NULL DEFAULT 0,
                partidas INTEGER NOT NULL DEFAULT 0,
                saldo INTEGER NOT NULL DEFAULT 0,
                PRIMARY KEY (guild_id, user_id)
            )
        """)
        try:
            db.execute("ALTER TABLE arcade_pontos ADD COLUMN saldo INTEGER NOT NULL DEFAULT 0")
        except sqlite3.OperationalError:
            pass

def get_user_data(guild_id: int, user_id: int):
    with conectar() as db:
        row = db.execute(
            "SELECT pontos, partidas, saldo FROM arcade_pontos WHERE guild_id = ? AND user_id = ?", 
            (guild_id, user_id)
        ).fetchone()
        if row:
            return {"pontos": row[0], "partidas": row[1], "saldo": row[2]}
        return None

def update_balance(guild_id: int, user_id: int, saldo_diff: int, pontos_diff: int = PONTOS_POR_PARTIDA, partidas_diff: int = 1):
    with conectar() as db:
        db.execute("""
            INSERT INTO arcade_pontos (guild_id, user_id, pontos, partidas, saldo)
            VALUES (?, ?, ?, ?, ?)
            ON CONFLICT(guild_id, user_id)
            DO UPDATE SET
                pontos = pontos + excluded.pontos,
                partidas = partidas + excluded.partidas,
                saldo = saldo + excluded.saldo
        """, (guild_id, user_id, pontos_diff, partidas_diff, saldo_diff))

def obter_ranking(guild_id: int, limite: int = 10):
    with conectar() as db:
        return db.execute(
            "SELECT user_id, saldo FROM arcade_pontos WHERE guild_id = ? ORDER BY saldo DESC LIMIT ?", 
            (guild_id, limite)
        ).fetchall()

## views do cassino

class BJView(discord.ui.View):
    def __init__(self, cog, inter, p_hand, d_hand, aposta):
        super().__init__(timeout=60)
        self.cog = cog
        self.inter = inter
        self.p_hand = p_hand
        self.d_hand = d_hand
        self.aposta = aposta

    def get_card(self):
        return random.randint(2, 11)

    @discord.ui.button(label="Hit 🃏", style=discord.ButtonStyle.green)
    async def hit(self, btn_inter: discord.Interaction, button: discord.ui.Button):
        self.p_hand.append(self.get_card())
        p_sum = sum(self.p_hand)
        
        if p_sum > 21:
            update_balance(self.inter.guild_id, self.inter.user.id, -self.aposta)
            await btn_inter.response.edit_message(content=f"💥 **ESTOUROU!** Soma: {p_sum}. Você perdeu {self.aposta}.", embed=None, view=None)
        else:
            await btn_inter.response.edit_message(content=f"🃏 **Blackjack!**\nSua mão: **{p_sum}**\nDealer mostra: **{self.d_hand[0]}**", view=self)

    @discord.ui.button(label="Stand ✋", style=discord.ButtonStyle.red)
    async def stand(self, btn_inter: discord.Interaction, button: discord.ui.Button):
        while sum(self.d_hand) < 17:
            self.d_hand.append(self.get_card())
        
        p_sum, d_sum = sum(self.p_hand), sum(self.d_hand)
        
        if d_sum > 21 or p_sum > d_sum:
            res, diff = "VITÓRIA", self.aposta
        elif p_sum < d_sum:
            res, diff = "DERROTA", -self.aposta
        else:
            res, diff = "EMPATE", 0
        
        update_balance(self.inter.guild_id, self.inter.user.id, diff)
        await btn_inter.response.edit_message(
            content=f"🃏 **Fim de Jogo!**\nVocê: {p_sum} | Dealer: {d_sum}\nResultado: **{res}** ({diff})", 
            embed=None, view=None
        )

class CrashView(discord.ui.View):
    def __init__(self, cog, aposta, crash_point, inter):
        super().__init__(timeout=60)
        self.cog = cog
        self.aposta = aposta
        self.crash_point = crash_point
        self.inter = inter
        self.cashed_out = False

    @discord.ui.button(label="SACAR! 💰", style=discord.ButtonStyle.success)
    async def cashout(self, btn_inter: discord.Interaction, button: discord.ui.Button):
       
        current_mult = getattr(self, 'current_mult', 1.0)
        
        if current_mult >= self.crash_point:
            await btn_inter.response.edit_message(content="💥 Tarde demais! O sistema crashou!", view=None)
            return
        
        self.cashed_out = True
        ganho = int(self.aposta * current_mult)
        update_balance(self.inter.guild_id, self.inter.user.id, ganho - self.aposta)
        await btn_inter.response.edit_message(content=f"✅ **SACAO!** Você saiu em {current_mult}x e ganhou **{ganho}**!", view=None)

## cog principal

class Casino(commands.Cog):
    casino = app_commands.Group(
        name="casino",
        description="🎰 Bem-vindo ao Cassino High-Roller. Onde a sorte é a única lei."
    )

    def __init__(self, bot: commands.Bot):
        self.bot = bot
        preparar_banco()

    async def check_balance(self, interaction: discord.Interaction, aposta: int):
        if aposta <= 0:
            await interaction.response.send_message("❌ A aposta deve ser maior que 0!", ephemeral=True)
            return False
        
        data = get_user_data(interaction.guild_id, interaction.user.id)
        if data is None:
            update_balance(interaction.guild_id, interaction.user.id, BONUS_INICIAL, 0, 0)
            await interaction.response.send_message(f"🎁 Você é novo aqui! Recebeu **{BONUS_INICIAL}** de bônus de boas-vindas.", ephemeral=False)
            return True
        
        if data['saldo'] < aposta:
            await interaction.response.send_message(f"❌ Saldo insuficiente! Você tem apenas **{data['saldo']}**.", ephemeral=True)
            return False
        
        return True

    @casino.command(name="perfil", description="Veja seu saldo e estatísticas no cassino.")
    async def perfil(self, interaction: discord.Interaction):
        data = get_user_data(interaction.guild_id, interaction.user.id)
        if not data:
            update_balance(interaction.guild_id, interaction.user.id, BONUS_INICIAL, 0, 0)
            data = get_user_data(interaction.guild_id, interaction.user.id)

        embed = discord.Embed(title=f"💳 Conta de {interaction.user.display_name}", color=discord.Color.gold())
        embed.add_field(name="💰 Saldo", value=f"**{data['saldo']}**", inline=False)
        embed.add_field(name="🏆 Pontos de XP", value=f"**{data['pontos']}**", inline=True)
        embed.add_field(name="🎮 Partidas", value=f"**{data['partidas']}**", inline=True)
        await interaction.response.send_message(embed=embed, ephemeral=True)

    @casino.command(name="add_money", description="[ADMIN] Adiciona saldo a um usuário. ")
    @app_commands.describe(usuario="Mencione o usuário", quantia="Quantidade de dinheiro")
    async def add_money(self, interaction: discord.Interaction, usuario: discord.Member, quantia: int):
        ## verificar se quem usou o comando foi o dono do bot ou algum admin

        if not interaction.user.guild_permissions.administrator:
            await interaction.response.send_message("Voçe Não tem permissão para imprimir dinheiro ou adicionar a carteira de alguém!", ephemeral=True)
            return

        update_balance(interaction.guild_id, usuario.id, quantia, 0, 0)
        await interaction.response.send_message(f"💰 **{quantia}** foram injetados na  conta de {usuario.mention}!")

    @casino.command(name="slots", description="Gire a roleta dos símbolos!")
    @app_commands.describe(aposta="Quanto você deseja apostar?")
    async def slots(self, interaction: discord.Interaction, aposta: int):
        if not await self.check_balance(interaction, aposta): return

        symbols = ["🍒", "🍋", "🔔", "💎", "7️⃣"]
        weights = [40, 30, 15, 10, 5] 
        res = random.choices(symbols, weights=weights, k=3)
        res_str = " | ".join(res)
        
        ganho = 0
        if res[0] == res[1] == res[2]:
            mult = {"🍒": 5, "🍋": 10, "🔔": 20, "💎": 50, "7️⃣": 100}[res[0]]
            ganho = aposta * mult
        elif res[0] == res[1] or res[1] == res[2] or res[0] == res[2]:
            ganho = int(aposta * 1.5)

        saldo_diff = ganho - aposta if ganho > 0 else -aposta
        update_balance(interaction.guild_id, interaction.user.id, saldo_diff)

        embed = discord.Embed(title="🎰 SLOTS", color=discord.Color.blue())
        embed.add_field(name="Resultado", value=f"```\n {res_str} \n```", inline=False)
        if ganho > 0:
            embed.description = f"🎉 **VITÓRIA!** Você ganhou **{ganho}**!"
            embed.color = discord.Color.green()
        else:
            embed.description = f"💀 **DERROTA!** Você perdeu **{aposta}**."
            embed.color = discord.Color.red()

        await interaction.response.send_message(embed=embed)

    @casino.command(name="coinflip", description="Cara ou Coroa.")
    @app_commands.describe(aposta="Valor da aposta", lado="Cara ou Coroa")
    async def coinflip(self, interaction: discord.Interaction, aposta: int, lado: str):
        lado = lado.lower()
        if lado not in ["cara", "coroa"]:
            await interaction.response.send_message("❌ Escolha entre `cara` ou `coroa`!", ephemeral=True)
            return
        if not await self.check_balance(interaction, aposta): return

        resultado = random.choice(["cara", "coroa"])
        venceu = lado == resultado
        saldo_diff = aposta if venceu else -aposta
        update_balance(interaction.guild_id, interaction.user.id, saldo_diff)

        msg = f"🪙 A moeda girou... caiu **{resultado.upper()}**!"
        msg += f"\n✅ **Você venceu e ganhou {aposta}!**" if venceu else f"\n❌ **Você perdeu {aposta}!**"
        await interaction.response.send_message(msg)

    @casino.command(name="blackjack", description="O jogo do 21.")
    @app_commands.describe(aposta="Valor da aposta")
    async def blackjack(self, interaction: discord.Interaction, aposta: int):
        if not await self.check_balance(interaction, aposta): return

        p_hand = [random.randint(2, 11), random.randint(2, 11)]
        d_hand = [random.randint(2, 11), random.randint(2, 11)]

        await interaction.response.send_message(
            f"🃏 **Blackjack!**\nSua mão inicial: **{sum(p_hand)}**\nDealer mostra: **{d_hand[0]}**", 
            view=BJView(self, interaction, p_hand, d_hand, aposta)
        )

    @casino.command(name="crash", description="Saia antes que exploda!")
    @app_commands.describe(aposta="Valor da aposta")
    async def crash(self, interaction: discord.Interaction, aposta: int):
        if not await self.check_balance(interaction, aposta): return

        crash_point = round(random.uniform(1.0, 5.0), 2)
        if random.random() < 0.1: crash_point = 1.0

        current_mult = 1.0
        view = CrashView(self, aposta, crash_point, interaction)
        
        await interaction.response.send_message(f"🚀 **O foguete subiu!**\nMultiplicador: **{current_mult}x**", view=view)

        while current_mult < crash_point:
            await asyncio.sleep(0.8)
            current_mult = round(current_mult + 0.1, 2)
            view.current_mult = current_mult # Injeta o valor atual na View para o botão de sacar
            try:
                await interaction.edit_original_response(content=f"🚀 **O foguete subiu!**\nMultiplicador: **{current_mult}x**", view=view)
            except:
                break
            if view.cashed_out: return

        if not view.cashed_out:
            update_balance(interaction.guild_id, interaction.user.id, -aposta)
            await interaction.edit_original_response(content=f"💥 **CRASHED!** O foguete explodiu em **{current_mult}x**. Você perdeu {aposta}!", view=None)

    @casino.command(name="ranking", description="Veja os milionários do cassino.")
    async def ranking(self, interaction: discord.Interaction):
        ranking = obter_ranking(interaction.guild_id)
        if not ranking:
            await interaction.response.send_message("O cassino está vazio...", ephemeral=True)
            return

        linhas = [f"**{i+1}.** <@{u}> — **{s}**" for i, (u, s) in enumerate(ranking)]
        embed = discord.Embed(title="🏆 High-Rollers Ranking", description="\n".join(linhas), color=discord.Color.gold())
        await interaction.response.send_message(embed=embed)

async def setup(bot: commands.Bot):
    await bot.add_cog(Casino(bot))
