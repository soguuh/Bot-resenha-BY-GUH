from pathlib import Path
import sqlite3
import time

DB = Path(__file__).resolve().parent.parent / "leilao.db"
SALDO_INICIAL = 1000

CATALOGO = {
    "caixa misteriosa": {"buy": 500, "sell": 200, "desc": "Uma caixa de conteúdo desconhecido."},
    "cristal roxo": {"buy": 1200, "sell": 600, "desc": "Um cristal brilhante de coleção."},
    "chip antigo": {"buy": 800, "sell": 350, "desc": "Um chip eletrônico antigo."},
    "coroa digital": {"buy": 5000, "sell": 2000, "desc": "Uma coroa virtual de prestígio."},
    "reliquia dropzin": {"buy": 15000, "sell": 6000, "desc": "Uma relíquia rara do DROPZIN."},
}

def conectar():
    con = sqlite3.connect(DB, timeout=15)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys = ON")
    return con

def preparar_db():
    with conectar() as con:
        con.execute("""CREATE TABLE IF NOT EXISTS saldos (
            guild_id INTEGER, user_id INTEGER, moedas INTEGER NOT NULL DEFAULT 1000,
            PRIMARY KEY (guild_id, user_id))""")
        # Mantém compatibilidade com o inventário criado pelo leilao.py antigo.
        con.execute("""CREATE TABLE IF NOT EXISTS inventario (
            id INTEGER PRIMARY KEY AUTOINCREMENT, guild_id INTEGER, user_id INTEGER,
            item TEXT, valor INTEGER, data TEXT DEFAULT CURRENT_TIMESTAMP)""")
        con.execute("""CREATE TABLE IF NOT EXISTS economia_cooldowns (
            guild_id INTEGER, user_id INTEGER, tipo TEXT, timestamp REAL,
            PRIMARY KEY (guild_id, user_id, tipo))""")
        con.execute("""CREATE TABLE IF NOT EXISTS economia_transacoes (
            id INTEGER PRIMARY KEY AUTOINCREMENT, guild_id INTEGER, user_id INTEGER,
            tipo TEXT, valor INTEGER, detalhe TEXT, data TEXT DEFAULT CURRENT_TIMESTAMP)""")
        con.execute("""CREATE TABLE IF NOT EXISTS mercado_anuncios (
            id INTEGER PRIMARY KEY AUTOINCREMENT, guild_id INTEGER, vendedor INTEGER,
            item TEXT, quantidade INTEGER, preco INTEGER, criado REAL)""")
        con.execute("CREATE INDEX IF NOT EXISTS idx_inv_owner ON inventario(guild_id,user_id,item)")
        con.execute("CREATE INDEX IF NOT EXISTS idx_market_guild ON mercado_anuncios(guild_id)")

def garantir_usuario(con, guild_id, user_id):
    con.execute("INSERT OR IGNORE INTO saldos(guild_id,user_id,moedas) VALUES(?,?,?)",
                (guild_id, user_id, SALDO_INICIAL))

def saldo(con, guild_id, user_id):
    garantir_usuario(con, guild_id, user_id)
    row = con.execute("SELECT moedas FROM saldos WHERE guild_id=? AND user_id=?",
                      (guild_id, user_id)).fetchone()
    return int(row["moedas"])

def mudar_saldo(con, guild_id, user_id, valor):
    garantir_usuario(con, guild_id, user_id)
    con.execute("UPDATE saldos SET moedas=moedas+? WHERE guild_id=? AND user_id=?",
                (valor, guild_id, user_id))

def registrar(con, guild_id, user_id, tipo, valor, detalhe):
    con.execute("INSERT INTO economia_transacoes(guild_id,user_id,tipo,valor,detalhe) VALUES(?,?,?,?,?)",
                (guild_id, user_id, tipo, valor, detalhe[:200]))

def quantidade_item(con, guild_id, user_id, item):
    row = con.execute("""SELECT COUNT(*) AS qtd FROM inventario
        WHERE guild_id=? AND user_id=? AND lower(item)=lower(?)""",
        (guild_id, user_id, item)).fetchone()
    return int(row["qtd"])

def remover_itens(con, guild_id, user_id, item, quantidade):
    rows = con.execute("""SELECT id FROM inventario WHERE guild_id=? AND user_id=?
        AND lower(item)=lower(?) ORDER BY id LIMIT ?""",
        (guild_id, user_id, item, quantidade)).fetchall()
    if len(rows) < quantidade:
        return False
    ids = [row["id"] for row in rows]
    con.executemany("DELETE FROM inventario WHERE id=?", [(i,) for i in ids])
    return True

def adicionar_itens(con, guild_id, user_id, item, quantidade, valor=0):
    con.executemany("INSERT INTO inventario(guild_id,user_id,item,valor) VALUES(?,?,?,?)",
                    [(guild_id, user_id, item, valor) for _ in range(quantidade)])

def cooldown_restante(con, guild_id, user_id, tipo, cooldown):
    row = con.execute("""SELECT timestamp FROM economia_cooldowns
        WHERE guild_id=? AND user_id=? AND tipo=?""",
        (guild_id, user_id, tipo)).fetchone()
    if not row:
        return 0
    return max(0, int(cooldown - (time.time() - float(row["timestamp"]))))
def definir_cooldown(con, guild_id, user_id, tipo):
    con.execute("""INSERT INTO economia_cooldowns(guild_id,user_id,tipo,timestamp)
        VALUES(?,?,?,?) ON CONFLICT(guild_id,user_id,tipo)
        DO UPDATE SET timestamp=excluded.timestamp""",
        (guild_id, user_id, tipo, time.time()))
