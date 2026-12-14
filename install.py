
import os
import sys
import subprocess
import venv
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
VENV_DIR = BASE_DIR / ".venv"
REQUIREMENTS = BASE_DIR / "requirements.txt"

if os.name == "nt":
    PYTHON_VENV = VENV_DIR / "Scripts" / "python.exe"
else:
    PYTHON_VENV = VENV_DIR / "bin" / "python"


def executar(comando):
    subprocess.run(comando, cwd=BASE_DIR, check=True)


def verificar_python():
    if sys.version_info < (3, 10):
        raise RuntimeError("É necessário Python 3.10 ou superior.")

    print(f"[OK] Python {sys.version.split()[0]}")


def criar_ambiente():
    if not VENV_DIR.exists():
        print("\n[1/4] Criando ambiente virtual...")
        venv.create(VENV_DIR, with_pip=True)
    else:
        print("\n[1/4] Ambiente virtual encontrado.")

    if not PYTHON_VENV.exists():
        raise RuntimeError("Não foi possível criar o ambiente virtual.")

    print("[OK] Ambiente virtual pronto.")


def atualizar_pip():
    print("\n[2/4] Atualizando pip...")
    executar([
        str(PYTHON_VENV),
        "-m", "pip",
        "install", "--upgrade", "pip"
    ])


def instalar_dependencias():
    print("\n[3/4] Instalando dependências...")

    if not REQUIREMENTS.exists():
        raise FileNotFoundError("requirements.txt não encontrado.")

    executar([
        str(PYTHON_VENV),
        "-m", "pip",
        "install", "-r", str(REQUIREMENTS)
    ])

    print("[OK] Dependências instaladas.")


def verificar_configuracao():
    print("\n[4/4] Verificando configuração...")

    if not (BASE_DIR / ".env").exists():
        print("[AVISO] Arquivo .env não encontrado.")
        print("Copie .env.example para .env e configure suas chaves.")
    else:
        print("[OK] Arquivo .env encontrado.")

    if not (BASE_DIR / "bot.py").exists():
        raise FileNotFoundError("bot.py não encontrado.")

    print("[OK] Estrutura básica encontrada.")


def main():
    print("=" * 48)
    print("           BOT BY GUH - INSTALLER")
    print("=" * 48)

    try:
        verificar_python()
        criar_ambiente()
        atualizar_pip()
        instalar_dependencias()
        verificar_configuracao()

        print("\n" + "=" * 48)
        print(" INSTALAÇÃO CONCLUÍDA!")
        print(" Execute: python start.py")
        print("=" * 48)

    except (subprocess.CalledProcessError, OSError, RuntimeError) as erro:
        print(f"\n[ERRO] {erro}")
        sys.exit(1)


if __name__ == "__main__":
    main()
