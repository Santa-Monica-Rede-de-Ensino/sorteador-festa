import sys
from pathlib import Path

COR_AZUL = "#036bb4"
COR_LARANJA = "#f3731b"
COR_BRANCO = "#FFFFFF"

_PASTA_DO_CODIGO = Path(__file__).resolve().parent

# No executável, os dados ficam ao lado do .exe e os assets, dentro do pacote do PyInstaller.
if getattr(sys, "frozen", False):
    PASTA_APP = Path(sys.executable).resolve().parent
else:
    PASTA_APP = _PASTA_DO_CODIGO

ASSETS_DIR = Path(getattr(sys, "_MEIPASS", _PASTA_DO_CODIGO)) / "assets"
LOGO_PATH = ASSETS_DIR / "logo_santamonica.png"
ICON_PATH = ASSETS_DIR / "smre_icon.ico"
