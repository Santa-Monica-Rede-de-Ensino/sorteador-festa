# ui_registro.py
from pathlib import Path
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont, QPixmap, QColor, QPalette, QAction
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QPushButton, QMessageBox,
    QFrame
)

from utils import COR_AZUL, COR_LARANJA, COR_BRANCO
import storage


BASE_DIR = Path(__file__).resolve().parent
ASSETS_DIR = BASE_DIR / "assets"
LOGO_PATH = ASSETS_DIR / "logo_santamonica.png"

STYLE = f"""
QMainWindow {{
    background-color: {COR_AZUL};
}}

QWidget {{
    color: {COR_BRANCO};
    font-family: 'Segoe UI', 'Inter', sans-serif;
}}

QLabel#Title {{
    font-size: 26px;
    font-weight: 600;
}}

QLabel#Counter {{
    font-size: 18px;
    font-weight: 500;
}}

QLabel#Feedback {{
    font-size: 20px;
    font-weight: 600;
    margin-top: 12px;
}}

QFrame#Card {{
    background-color: rgba(255, 255, 255, 0.12);
    border-radius: 18px;
    padding: 24px;
}}

QLineEdit {{
    background-color: rgba(255, 255, 255, 0.18);
    border-radius: 14px;
    padding: 18px 20px;          /* ↑ mais altura visual */
    min-height: 64px;            /* ↑ altura real do campo */
    color: {COR_BRANCO};
    font-size: 24px;             /* levemente maior */
    border: 1px solid rgba(255,255,255,0.35);
}}

QLineEdit:focus {{
    border: 1px solid {COR_BRANCO};
}}

/* ================= BOTÕES ================= */

/* Botão padrão (ações principais) */
QPushButton {{
    background-color: {COR_LARANJA};
    border-radius: 10px;
    padding: 10px 22px;
    color: {COR_BRANCO};
    font-size: 16px;
    font-weight: 600;
    border: none;
}}

QPushButton:hover {{
    background-color: #ff8b40;
}}

/* Botão de navegação / perigo */
QPushButton#Danger {{
    background-color: #b83221;
    font-size: 14px;
    padding: 6px 16px;
    border-radius: 8px;
}}

QPushButton#Danger:hover {{
    background-color: #e04532;
}}
"""

class RegistroWindow(QMainWindow):
    def __init__(self, retorno=None):
        self.retorno = retorno
        super().__init__()

        self.setWindowTitle("Santa Mônica | Registro de Pulseiras")
        self.setMinimumSize(900, 520)
        self.setStyleSheet(STYLE)

        self.df_log = storage.load_log()

        self._setup_ui()
        self.atualizar_contador()

    # UI -------------------------------------------------

    def _setup_ui(self):
        central = QWidget()
        layout = QVBoxLayout(central)
        self.setCentralWidget(central)

        layout.addStretch()

        wrapper = QWidget()
        wrapper_layout = QVBoxLayout(wrapper)
        wrapper_layout.setSpacing(20)
        wrapper.setMaximumWidth(1100)
        wrapper.setMinimumWidth(900)

        layout.addWidget(wrapper, alignment=Qt.AlignCenter)
        layout.addStretch()

        # Logo
        self.logo_label = QLabel()
        self._update_logo_size()
        self.logo_label.setAlignment(Qt.AlignCenter)
        wrapper_layout.addWidget(self.logo_label)

        # Título
        title = QLabel("Registro de Pulseiras")
        title.setObjectName("Title")
        title.setAlignment(Qt.AlignCenter)
        wrapper_layout.addWidget(title)

        self.label_contador = QLabel()
        self.label_contador.setObjectName("Counter")
        self.label_contador.setAlignment(Qt.AlignCenter)
        wrapper_layout.addWidget(self.label_contador)

        # Card
        card = QFrame()
        card.setObjectName("Card")
        card_layout = QVBoxLayout(card)
        card_layout.setSpacing(18)

        # Inputs
        inputs = QHBoxLayout()

        self.input_inicio = QLineEdit()
        self.input_inicio.setPlaceholderText("Intervalo de...")
        inputs.addWidget(self.input_inicio)

        self.input_fim = QLineEdit()
        self.input_fim.setPlaceholderText("Até")
        inputs.addWidget(self.input_fim)

        card_layout.addLayout(inputs)

        # Feedback
        self.label_feedback = QLabel("")
        self.label_feedback.setObjectName("Feedback")
        self.label_feedback.setAlignment(Qt.AlignCenter)
        card_layout.addWidget(self.label_feedback)

        # Botões
        btn_row = QHBoxLayout()

        btn_registrar = QPushButton("Registrar intervalo")
        btn_registrar.setFixedHeight(52)
        btn_registrar.clicked.connect(self.registrar_intervalo)
        btn_row.addWidget(btn_registrar)

        btn_abrir = QPushButton("Visualizar / Editar planilha")
        btn_abrir.setFixedHeight(52)
        btn_abrir.clicked.connect(storage.abrir_planilha)
        btn_row.addWidget(btn_abrir)

        card_layout.addLayout(btn_row)

        btn_voltar = QPushButton("Voltar ao Menu")
        btn_voltar.setObjectName("Danger")
        btn_voltar.setFixedHeight(38)
        btn_voltar.setMaximumWidth(240)
        btn_voltar.clicked.connect(self.voltar_menu)
        btn_row_voltar = QHBoxLayout()
        btn_row_voltar.addStretch()
        btn_row_voltar.addWidget(btn_voltar)
        btn_row_voltar.addStretch()

        card_layout.addLayout(btn_row_voltar)

        wrapper_layout.addWidget(card)

        # Menu
        menu = self.menuBar()
        menu_arquivo = menu.addMenu("Arquivo")

        act_abrir = QAction("Abrir planilha", self)
        act_abrir.triggered.connect(storage.abrir_planilha)
        menu_arquivo.addAction(act_abrir)

        act_sair = QAction("Voltar ao menu", self)
        act_sair.triggered.connect(self.voltar_menu)
        menu_arquivo.addAction(act_sair)

    def _update_logo_size(self):
        if LOGO_PATH.exists():
            pix = QPixmap(str(LOGO_PATH))
            if not pix.isNull():
                pix = pix.scaledToHeight(
                    max(60, int(self.height() * 0.20)),
                    Qt.SmoothTransformation
                )
                self.logo_label.setPixmap(pix)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._update_logo_size()

    # Lógica -------------------------------------------------

    def atualizar_contador(self):
        self.df_log = storage.load_log()
        total = len(self.df_log.index)
        self.label_contador.setText(f"{total} pulseiras registradas no TOTAL")

    def set_feedback(self, texto: str, cor: str):
        pal = self.label_feedback.palette()
        pal.setColor(QPalette.WindowText, QColor(cor))
        self.label_feedback.setPalette(pal)
        self.label_feedback.setText(texto)

    def registrar_intervalo(self):
        ini = self.input_inicio.text().strip()
        fim = self.input_fim.text().strip()

        if not ini.isdigit() or not fim.isdigit():
            self.set_feedback("Digite apenas números válidos.", "#ffd4d4")
            return

        ini = int(ini)
        fim = int(fim)

        if ini > fim:
            self.set_feedback("O valor inicial deve ser menor ou igual ao final.", "#ffd4d4")
            return

        if ini > fim:
            self.set_feedback("O valor inicial deve ser menor ou igual ao final.", "#ffd4d4")
            return

        registrados, ignorados = storage.registrar_intervalo(ini, fim)

        msg = f"Você acabou de registrar: {len(registrados)} pulseiras"
        if ignorados:
            msg += f" · {len(ignorados)} ignorados"

        self.set_feedback(msg, "#A7FF83")
        self.atualizar_contador()

        self.input_inicio.clear()
        self.input_fim.clear()

    # Navegação ---------------------------------------------

    def voltar_menu(self):
        if self.retorno:
            self.close()
            self.retorno.show()
