from PySide6.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QPushButton, QLabel, QSizePolicy
)
from PySide6.QtGui import QFont, QPixmap, QIcon
from PySide6.QtCore import Qt
import sys
from pathlib import Path

from ui_registro import RegistroWindow
from ui_sorteio import SorteioWindow
from utils import COR_AZUL, COR_BRANCO, COR_LARANJA


def base_dir() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent

BASE_DIR = base_dir()
ASSETS_DIR = BASE_DIR / "assets"
DATA_DIR = BASE_DIR / "data"

DATA_DIR.mkdir(exist_ok=True)

LOGO_PATH = ASSETS_DIR / "logo_santamonica.png"
ICON_PATH = ASSETS_DIR / "smre_icon.ico"

class MenuInicial(QWidget):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("Festa SMRE - Menu Inicial")
        self.setStyleSheet(f"background-color: {COR_AZUL}; color: {COR_BRANCO};")
        self.setMinimumSize(900, 550)

        # ícone da janela
        if ICON_PATH.exists():
            self.setWindowIcon(QIcon(str(ICON_PATH)))

        layout = QVBoxLayout(self)
        layout.setSpacing(25)
        layout.setContentsMargins(40, 40, 40, 40)

        # Logo
        self.logo_label = QLabel()
        self.logo_label.setAlignment(Qt.AlignCenter)

        if LOGO_PATH.exists():
            pix = QPixmap(str(LOGO_PATH)).scaledToHeight(180, Qt.SmoothTransformation)
            self.logo_label.setPixmap(pix)

        layout.addWidget(self.logo_label)

        # Título e subtítulo
        titulo = QLabel("Festa SMRE")
        titulo.setFont(QFont("Segoe UI", 40, QFont.Bold))
        titulo.setAlignment(Qt.AlignCenter)

        subtitulo = QLabel("Escolha uma opção")
        subtitulo.setFont(QFont("Segoe UI", 22))
        subtitulo.setAlignment(Qt.AlignCenter)

        layout.addWidget(titulo)
        layout.addWidget(subtitulo)

        layout.addStretch()

        # Botões principais
        btn_registro = QPushButton("REGISTRAR PULSEIRAS")
        btn_sorteio = QPushButton("REALIZAR SORTEIO")

        for btn in (btn_registro, btn_sorteio):
            btn.setFont(QFont("Segoe UI", 22, QFont.Bold))
            btn.setStyleSheet(f"""
                QPushButton {{
                    background-color: {COR_LARANJA};
                    border-radius: 18px;
                    padding: 18px 20px;
                    color: white;
                }}
                QPushButton:hover {{
                    background-color: #ff8b40;
                }}
            """)

            # Responsividade real
            btn.setMinimumWidth(350)
            btn.setMaximumWidth(700)
            btn.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)

            layout.addWidget(btn, alignment=Qt.AlignCenter)

        btn_registro.clicked.connect(self.abrir_registro)
        btn_sorteio.clicked.connect(self.abrir_sorteio)

        layout.addStretch()

    # Abertura e retorno
    def abrir_registro(self):
        self.registro = RegistroWindow(retorno=self)
        self.registro.show()
        self.hide()

    def abrir_sorteio(self):
        self.sorteio = SorteioWindow(retorno=self)
        self.sorteio.show()
        self.hide()

    def showEvent(self, event):
        """Redesenha ao voltar para evitar layout bugado."""
        super().showEvent(event)
        self.adjustSize()
        self.repaint()

def main():
    app = QApplication(sys.argv)

    if ICON_PATH.exists():
        app.setWindowIcon(QIcon(str(ICON_PATH)))

    janela = MenuInicial()
    janela.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()