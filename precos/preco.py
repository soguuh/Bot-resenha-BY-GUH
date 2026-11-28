import asyncio
import json
import re
from urllib.parse import quote

from bs4 import BeautifulSoup
import discord
from discord.ext import commands
import requests

# Importando a função do arquivo mercadolivre.py
from precos.lojas.mercadolivre import buscar as buscar_mercadolivre

HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) "
        "Chrome/124.0 Safari/537.36"
    ),
    "Accept-Language": "pt-BR,pt;q=0.9",
}

def _resultado(loja, produto, preco, link):
    """Padroniza a resposta de cada loja. None se faltar algo."""
    if not (produto and preco):
        return None
    return {
        "loja": loja,
        "produto": produto[:60],
        "preco": preco,
        "link": link,
    }

def _extrair_valor_preco(texto_preco: str):
    """Converte 'R$ 1.299,90' em 1299.90 (float). None se falhar."""
    digitos = re.sub(r"[^\d,]", "", texto_preco or "")
    if not digitos:
        return None
    try:
        return float(digitos.replace(",", "."))
    except ValueError:
        return None

# ============================================================
# SCRAPERS SÍNCRONOS (Kabum e Terabyte)
# ============================================================

def buscar_kabum(produto):
    try:
        url = "https://www.kabum.com.br/busca/" + quote(produto)
        r = requests.get(url, headers=HEADERS, timeout=15)
        r.raise_for_status()
        soup = BeautifulSoup(r.text, "html.parser")

        tag = soup.find("script", id="__NEXT_DATA__")
        if not tag or not tag.string:
            return None

        dados = json.loads(tag.string)
        catalogos = (
            dados.get("props", {})
            .get("pageProps", {})
            .get("data", {})
            .get("catalog", [])
        )

        registros = []
        for secao in catalogos:
            registros.extend(secao.get("records", []) or [])

        if not registros:
            return None

        p = registros[0]
        preco = p.get("price")
        if preco is None:
            return None

        valor = (
            f"R$ {preco:,.2f}"
            .replace(",", "X")
            .replace(".", ",")
            .replace("X", ".")
        )
        link = f"https://www.kabum.com.br/produto/{p.get('id', '')}"

        return _resultado("Kabum", p.get("name", ""), valor, link)
    except:
        return None

def buscar_terabyte(produto):
    try:
        url = "https://www.terabyteshop.com.br/busca?str=" + quote(produto)
        r = requests.get(url, headers=HEADERS, timeout=15)
        r.raise_for_status()
        soup = BeautifulSoup(r.text, "html.parser")

        card = soup.select_one("div.pbox")
        if not card:
            return None

        nome_tag = card.select_one(".pbtitulo a, a[title]")
        preco_tag = card.select_one("[class*='price'], .pv")
        link_tag = card.select_one("a[href]")

        if not (nome_tag and preco_tag and link_tag):
            return None

        href = link_tag["href"]
        if not href.startswith("http"):
            href = "https://www.terabyteshop.com.br" + href

        return _resultado(
            "Terabyte",
            nome_tag.get_text(strip=True) or (nome_tag.get("title") or ""),
            preco_tag.get_text(strip=True),
            href,
        )
    except:
        return None

# ============================================================
# REGISTRO DAS LOJAS
# ============================================================

LOJAS_NOMES = [
    ("Mercado Livre", buscar_mercadolivre), # Esta agora é ASYNC (Playwright)
    ("Kabum", buscar_kabum),               # Esta é SYNC (Requests)
    ("Terabyte", buscar_terabyte),         # Esta é SYNC (Requests)
]

# ============================================================
# COG DO DISCORD
# ============================================================

class Preco(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    async def _consultar_loja(self, nome_loja, funcao_busca, produto):
        try:
            # --- AQUI ESTÁ A MUDANÇA CRUCIAL ---
            # Verifica se a função é assíncrona (async def)
            if asyncio.iscoroutinefunction(funcao_busca):
                # Se for async (Mercado Livre), chama com await direto
                item = await funcao_busca(produto)
            else:
                # Se for síncrona (Kabum/Terabyte), roda em thread para não travar o bot
                item = await asyncio.to_thread(funcao_busca, produto)
            # ------------------------------------

            if not item:
                return {
                    "loja": nome_loja,
                    "produto": None,
                    "preco": "Não encontrado / bloqueado",
                    "link": None,
                    "_valor_num": None,
                }
            item["_valor_num"] = _extrair_valor_preco(item["preco"])
            return item
        except Exception as e:
            print(f"[Preco] Erro em {nome_loja}: {e}")
            return {
                "loja": nome_loja,
                "produto": None,
                "preco": "Não encontrado / bloqueado",
                "link": None,
                "_valor_num": None,
            }

    @commands.command(name="preco")
    async def cmd_preco(self, ctx, *, produto: str = None):
        if not produto:
            await ctx.send("Use: `!preco <nome do produto>`")
            return

        msg = await ctx.send(f"Buscando **{produto}** nas lojas...")

        tarefas = [
            self._consultar_loja(nome_loja, funcao, produto)
            for nome_loja, funcao in LOJAS_NOMES
        ]
        resultados = [r for r in await asyncio.gather(*tarefas) if r]

        if not resultados:
            await msg.edit(content=f"Nenhum resultado encontrado para **{produto}**.")
            return

        resultados.sort(
            key=lambda x: x["_valor_num"] if x["_valor_num"] is not None else float("inf")
        )

        embed = discord.Embed(
            title=f"Preços para: {produto[:100]}",
            color=discord.Color.green(),
        )

        for item in resultados:
            if item.get("link") and item.get("produto"):
                campo_valor = f"**{item['preco']}**\n[{item['produto']}]({item['link']})"
            else:
                campo_valor = f"**{item['preco']}**"
            embed.add_field(name=item["loja"], value=campo_valor, inline=False)

        await msg.edit(content=None, embed=embed)

async def setup(bot):
    await bot.add_cog(Preco(bot))
