
import ast
import math
import operator

import discord
from discord import app_commands
from discord.ext import commands


OPERADORES = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
    ast.UAdd: operator.pos,
    ast.USub: operator.neg,
}

FUNCOES = {
    "sqrt": math.sqrt,
    "abs": abs,
    "round": round,
    "floor": math.floor,
    "ceil": math.ceil,
    "factorial": math.factorial,
    "log": math.log10,
    "ln": math.log,
    "exp": math.exp,
    "sin": lambda x: math.sin(math.radians(x)),
    "cos": lambda x: math.cos(math.radians(x)),
    "tan": lambda x: math.tan(math.radians(x)),
    "asin": lambda x: math.degrees(math.asin(x)),
    "acos": lambda x: math.degrees(math.acos(x)),
    "atan": lambda x: math.degrees(math.atan(x)),
}

CONSTANTES = {
    "pi": math.pi,
    "e": math.e,
    "tau": math.tau,
}


def avaliar(no, profundidade=0):
    if profundidade > 30:
        raise ValueError("Expressão muito complexa.")

    if isinstance(no, ast.Expression):
        return avaliar(no.body, profundidade + 1)

    if isinstance(no, ast.Constant):
        if isinstance(no.value, (int, float)):
            return no.value
        raise ValueError("Valor inválido.")

    if isinstance(no, ast.Name):
        nome = no.id.lower()

        if nome in CONSTANTES:
            return CONSTANTES[nome]

        raise ValueError(f"Constante desconhecida: {nome}")

    if isinstance(no, ast.BinOp):
        tipo = type(no.op)

        if tipo not in OPERADORES:
            raise ValueError("Operação não permitida.")

        esquerda = avaliar(no.left, profundidade + 1)
        direita = avaliar(no.right, profundidade + 1)

        if tipo is ast.Pow:
            if abs(direita) > 1000:
                raise ValueError("Expoente muito grande.")

            if abs(esquerda) > 1e100:
                raise ValueError("Número muito grande.")

        resultado = OPERADORES[tipo](esquerda, direita)

        if isinstance(resultado, complex):
            raise ValueError("Resultado complexo não suportado.")

        if abs(resultado) > 1e100:
            raise ValueError("Resultado muito grande.")

        return resultado

    if isinstance(no, ast.UnaryOp):
        tipo = type(no.op)

        if tipo not in OPERADORES:
            raise ValueError("Operação inválida.")

        return OPERADORES[tipo](avaliar(no.operand, profundidade + 1))

    if isinstance(no, ast.Call):
        if not isinstance(no.func, ast.Name):
            raise ValueError("Função inválida.")

        nome = no.func.id.lower()

        if nome not in FUNCOES:
            raise ValueError(f"Função desconhecida: {nome}")

        if no.keywords:
            raise ValueError("Argumentos inválidos.")

        argumentos = [
            avaliar(arg, profundidade + 1)
            for arg in no.args
        ]

        return FUNCOES[nome](*argumentos)

    raise ValueError("Expressão matemática inválida.")


def calcular(expressao):
    expressao = expressao.lower().strip()

    expressao = expressao.replace("×", "*")
    expressao = expressao.replace("÷", "/")
    expressao = expressao.replace("−", "-")
    expressao = expressao.replace("π", "pi")
    expressao = expressao.replace("^", "**")

    expressao = expressao.replace(" ", "")

    # Porcentagem: 50% de 800 = 50/100 * 800
    expressao = expressao.replace("%de", "/100*")
    expressao = expressao.replace("%", "/100")

    # Decimal brasileiro: 10,5 -> 10.5
    import re

    expressao = re.sub(
        r"(?<=\d),(?=\d)",
        ".",
        expressao
    )

    # Impede caracteres inesperados
    if len(expressao) > 200:
        raise ValueError("Expressão muito longa.")

    if not re.fullmatch(
        r"[0-9a-zA-Z.+\-*/()%]*",
        expressao
    ):
        raise ValueError("Caracteres inválidos.")

    arvore = ast.parse(expressao, mode="eval")

    resultado = avaliar(arvore)

    if isinstance(resultado, bool):
        raise ValueError("Resultado inválido.")

    if not math.isfinite(float(resultado)):
        raise ValueError("Resultado indefinido.")

    return resultado


class Calculadora(commands.Cog):

    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(
        name="calcular",
        description="Calculadora matemática avançada."
    )
    @app_commands.describe(
        expressao="Expressão matemática completa."
    )
    async def calcular_cmd(
        self,
        interaction: discord.Interaction,
        expressao: str
    ):

        try:
            resultado = calcular(expressao)

            if isinstance(resultado, float):
                resultado_texto = f"{resultado:.12g}"
            else:
                resultado_texto = str(resultado)

            embed = discord.Embed(
                title="Calculadora | DROPZIN",
                color=0x8B5CF6
            )

            embed.add_field(
                name="Expressão",
                value=f"```{expressao}```",
                inline=False
            )

            embed.add_field(
                name="Resultado",
                value=f"```{resultado_texto}```",
                inline=False
            )

            embed.set_footer(
                text="DROPZIN • Calculadora matemática"
            )

            await interaction.response.send_message(
                embed=embed
            )

        except ZeroDivisionError:
            await interaction.response.send_message(
                "❌ Não é possível dividir por zero.",
                ephemeral=True
            )

        except (ValueError, TypeError, OverflowError, SyntaxError):
            await interaction.response.send_message(
                "❌ Expressão inválida ou operação não suportada.",
                ephemeral=True
            )


async def setup(bot):
    await bot.add_cog(Calculadora(bot))
