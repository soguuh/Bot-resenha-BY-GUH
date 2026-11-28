from playwright.async_api import async_playwright
from bs4 import BeautifulSoup
from urllib.parse import quote

async def buscar(produto: str):
    async with async_playwright() as p:
        # Lança o navegador Chrome em modo headless (invisível)
        browser = await p.chromium.launch(headless=True)
        
        # Cria um contexto com User-Agent de navegador real para evitar detecção
        context = await browser.new_context(
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
        )
        
        page = await context.new_page()
        url = "https://lista.mercadolivre.com.br/" + quote(produto.strip().replace(" ", "-"))
        
        try:
            # Vai para a página e espera ela carregar completamente
            await page.goto(url, wait_until="domcontentloaded", timeout=15000)
            
            # Pequena pausa para garantir que o JS do preço carregou
            await page.wait_for_timeout(1000)
            
            # Pega o HTML final renderizado pelo navegador
            content = await page.content()
            soup = BeautifulSoup(content, "html.parser")
            
            card = soup.select_one(".ui-search-layout__item")
            if not card:
                return None

            nome = card.select_one(".ui-search-item__title")
            fracao = card.select_one(".andes-money-amount__fraction")
            centavos = card.select_one(".andes-money-amount__cents")
            link_tag = card.select_one("a.ui-search-link")

            if not (nome and fracao):
                return None

            preco = f"R$ {fracao.get_text(strip=True)}"
            if centavos:
                preco += f",{centavos.get_text(strip=True)}"

            return {
                "loja": "Mercado Livre",
                "produto": nome.get_text(strip=True)[:55],
                "preco": preco,
                "link": link_tag["href"] if link_tag else None,
            }
        except Exception as e:
            print(f"Erro Playwright ML: {e}")
            return None
        finally:
            await browser.close()
