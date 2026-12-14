
import subprocess
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

if sys.platform == "win32":
    PYTHON = BASE_DIR / ".venv" / "Scripts" / "python.exe"
else:
    PYTHON = BASE_DIR / ".venv" / "bin" / "python"

BOT = BASE_DIR / "bot.py"

if not PYTHON.exists():
    print("Ambiente virtual não encontrado. Execute install.py primeiro.")
    raise SystemExit(1)

if not BOT.exists():
    print("Arquivo bot.py não encontrado.")
    raise SystemExit(1)

subprocess.run([str(PYTHON), str(BOT)], cwd=BASE_DIR)
