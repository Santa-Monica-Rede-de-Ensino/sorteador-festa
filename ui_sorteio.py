import storage
from pathlib import Path
import secrets
import pandas as pd
import winsound
import sys
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QFont, QPixmap  # <- ADICIONE QPixmap AQUI
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QListWidget, QListWidgetItem, QMessageBox
)
from utils import COR_AZUL, COR_LARANJA, COR_BRANCO

def base_dir() -> Path:
    # Se estiver rodando como .exe (PyInstaller)
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    # Se estiver rodando via Python normal
    return Path(__file__).resolve().parent

BASE_DIR = base_dir()
ASSETS_DIR = BASE_DIR / "assets"
DATA_DIR = BASE_DIR / "data"

LOGO_PATH = ASSETS_DIR / "logo_santamonica.png"
ICON_PATH = ASSETS_DIR / "smre_icon.ico"

STYLE = f"""
QMainWindow {{
    background-color: {COR_AZUL};
}}
QWidget {{
    color: {COR_BRANCO};
    font-family: 'Segoe UI', 'Inter', sans-serif;
}}
QLabel#Titulo {{
    font-size: 32px;
    font-weight: 700;
}}
QLabel#Info {{
    font-size: 18px;
}}
QListWidget {{
    background-color: rgba(255,255,255,0.12);
    border-radius: 12px;
    font-size: 32px;
    padding: 10px;
}}
QListWidget::item {{
    border-bottom: 1px solid rgba(255,255,255,0.22);
    padding: 6px;
}}
QPushButton {{
    background-color: {COR_LARANJA};
    border-radius: 10px;
    padding: 12px 20px;
    color: {COR_BRANCO};
    font-size: 17px;
    font-weight: 600;
}}
QPushButton:hover {{
    background-color: #ff8b40;
}}
QPushButton#Danger {{
    background-color: #b83221;
}}
QPushButton#Danger:hover {{
    background-color: #e04532;
}}
QPushButton#BtnSortear {{
    font-size: 50px;
    font-weight: 700;
    padding: 22px 32px;
}}
"""

class SorteioWindow(QMainWindow):
    def __init__(self, retorno=None):
        super().__init__()
        self.retorno = retorno

        self.setWindowTitle("Sorteio - Santa Mônica")
        self.setStyleSheet(STYLE)

        self.setWindowFlag(Qt.FramelessWindowHint)
        self.showFullScreen()

        # estado base (OBRIGATÓRIO antes de qualquer uso)
        self.largura_numero = 4
        self.presentes = []
        self.sorteados = []
        self.disponiveis_atual = []

        self.shuffle_timer = QTimer(self)
        self.shuffle_timer.timeout.connect(self._shuffle_numero)

        self.digito_timer = QTimer(self)
        self.digito_timer.timeout.connect(self._desacelerar_digitos)

        self.animando = False
        self.numero_final = ""
        self.estado_digito = 0

        self._setup_ui()
        self._carregar_planilha_pulseiras()

    def _setup_ui(self):
        central = QWidget()
        layout = QHBoxLayout(central)
        layout.setContentsMargins(20, 10, 20, 10)
        layout.setSpacing(0)
        self.setCentralWidget(central)

        # ================= COLUNA ESQUERDA (LOGO) =================
        self.logo_label = QLabel()
        self._update_logo_size()

        logo_layout = QVBoxLayout()
        logo_layout.addWidget(self.logo_label, alignment=Qt.AlignTop | Qt.AlignLeft)

        logo_widget = QWidget()
        logo_widget.setFixedWidth(220)
        logo_widget.setLayout(logo_layout)

        layout.addWidget(logo_widget)

        # ================= COLUNA CENTRAL =================
        center_container = QWidget()
        center_layout = QVBoxLayout(center_container)
        center_layout.setContentsMargins(0, 0, 0, 0)
        center_layout.setSpacing(0)

        # ---------- TOPO ----------
        top_widget = QWidget()
        top_layout = QVBoxLayout(top_widget)
        top_layout.setSpacing(10)

        self.label_titulo = QLabel("Sorteio de Prêmios")
        self.label_titulo.setObjectName("Titulo")
        self.label_titulo.setAlignment(Qt.AlignCenter)

        self.label_info = QLabel("Carregando…")
        self.label_info.setObjectName("Info")
        self.label_info.setAlignment(Qt.AlignCenter)

        top_layout.addWidget(self.label_titulo)
        top_layout.addWidget(self.label_info)

        center_layout.addWidget(top_widget)

        # ---------- CENTRO ABSOLUTO (NÚMERO) ----------
        center_layout.addStretch(1)

        self.label_numero = QLabel("----")
        self.label_numero.setAlignment(Qt.AlignCenter)
        self._atualizar_tamanho_numero()

        center_layout.addWidget(self.label_numero, alignment=Qt.AlignCenter)

        center_layout.addStretch(1)

        # ---------- RODAPÉ (BOTÕES) ----------
        bottom_widget = QWidget()
        bottom_layout = QVBoxLayout(bottom_widget)
        bottom_layout.setSpacing(18)

        self.btn_sortear = QPushButton("Sortear")
        self.btn_sortear.setObjectName("BtnSortear")
        self.btn_sortear.clicked.connect(self.iniciar_sorteio)
        self.btn_sortear.setFont(QFont("Segoe UI", 60, QFont.Bold))
        self.btn_sortear.setFixedSize(420, 120)

        bottom_layout.addWidget(self.btn_sortear, alignment=Qt.AlignCenter)

        self.btn_reset = QPushButton("Reset")
        self.btn_reset.setObjectName("Danger")
        self.btn_reset.clicked.connect(self.resetar_sorteio)
        self.btn_reset.setFont(QFont("Segoe UI", 14, QFont.Bold))
        self.btn_reset.setFixedSize(140, 52)

        reset_layout = QHBoxLayout()
        reset_layout.addStretch()
        reset_layout.addWidget(self.btn_reset)
        reset_layout.addStretch()

        bottom_layout.addLayout(reset_layout)

        center_layout.addWidget(bottom_widget)
        center_layout.addSpacing(20)  # margem inferior

        layout.addWidget(center_container, stretch=1)

        # ================= COLUNA DIREITA (SORTEADOS) =================
        sorteio_widget = QWidget()
        sorteio_widget.setFixedWidth(220)

        sorteio_layout = QVBoxLayout(sorteio_widget)
        sorteio_layout.setSpacing(10)
        sorteio_layout.setContentsMargins(8, 8, 8, 8)

        lbl = QLabel("Sorteados")
        lbl.setFont(QFont("Segoe UI", 20, QFont.Bold))
        lbl.setAlignment(Qt.AlignCenter)
        sorteio_layout.addWidget(lbl)

        self.lista_sorteados = QListWidget()
        self.lista_sorteados.setSpacing(4)
        sorteio_layout.addWidget(self.lista_sorteados, stretch=1)

        layout.addWidget(sorteio_widget)

    # Responsividade
    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._atualizar_tamanho_numero()
        self._update_logo_size()

    def _atualizar_tamanho_numero(self):
        altura = max(self.height(), 300)
        tamanho = int(altura * 0.25)  # 22% da altura do telão
        self.label_numero.setFont(QFont("Segoe UI", tamanho, QFont.Bold))

    def _update_logo_size(self):
        if LOGO_PATH.exists():
            pix = QPixmap(str(LOGO_PATH))
            if not pix.isNull():
                max_height = max(60, int(self.height() * 0.20))
                pix = pix.scaledToHeight(max_height, Qt.SmoothTransformation)
                self.logo_label.setPixmap(pix)
                self.logo_label.setAlignment(Qt.AlignCenter)

    def _placeholder(self) -> str:
        return "-" * self.largura_numero

    def _carregar_planilha_pulseiras(self):
        arquivo = storage.CSV_PATH  # data/pulseiras.csv (fonte única)

        if not arquivo.exists():
            QMessageBox.information(
                self,
                "Planilha não encontrada",
                "Não encontrei o arquivo 'data/pulseiras.csv'.\n\n"
                "Registre as pulseiras na tela de registro antes de abrir o sorteador."
            )
            self.close()
            return

        try:
            df = pd.read_csv(arquivo, dtype=str)
        except Exception as e:
            QMessageBox.critical(
                self,
                "Erro ao abrir planilha",
                f"Falha ao ler o arquivo '{arquivo.name}':\n{e}"
            )
            self.close()
            return

        if "numero" not in df.columns:
            QMessageBox.critical(
                self,
                "Erro",
                f"O arquivo '{arquivo.name}' não contém a coluna obrigatória 'numero'."
            )
            self.close()
            return

        # pega únicos, ordena numericamente, e volta pra string
        nums = pd.to_numeric(df["numero"], errors="coerce").dropna().astype(int).unique().tolist()
        nums.sort()
        self.presentes = [str(n) for n in nums]

        self.sorteados = []
        self.lista_sorteados.clear()
        self.largura_numero = max(4, len(str(max(nums))) if nums else 4)

        self.label_numero.setText(self._placeholder())
        self._atualizar_info()

    def _atualizar_info(self):
        total = len(self.presentes)
        usados = len(self.sorteados)
        rest = total - usados
        self.label_info.setText(f"Disponíveis: {rest} / {total}")


    # Shuffle turbo (80ms, mais legível)
    def iniciar_sorteio(self):
        if self.animando:
            return

        disponiveis = [n for n in self.presentes if n not in self.sorteados]
        if not disponiveis:
            QMessageBox.information(self, "Fim", "Todos os números já foram sorteados.")
            return

        self.disponiveis_atual = disponiveis
        self.animando = True

        self.shuffle_timer.start(80)  # mudança de número mais suave

        QTimer.singleShot(2500, self._iniciar_desaceleracao)


    def _shuffle_numero(self):
        # mostra somente números válidos (dos disponíveis)
        self.label_numero.setText(
            secrets.choice(self.disponiveis_atual).zfill(self.largura_numero)
        )


    # Desaceleração estilo slot
    def _iniciar_desaceleracao(self):
        self.shuffle_timer.stop()

        self.numero_final = secrets.choice(self.disponiveis_atual).zfill(self.largura_numero)
        self.estado_digito = 0

        self.digito_timer.start(250)  # primeira parada de dígito

    def _desacelerar_digitos(self):
        nf = self.numero_final
        L = len(nf)

        def mask(k: int) -> str:
            return nf[:k] + ("?" * (L - k))

        if self.estado_digito < L - 1:
            self.label_numero.setText(mask(self.estado_digito + 1))
            winsound.Beep(500, 80)
            self.digito_timer.setInterval(250 + self.estado_digito * 120)
            self.estado_digito += 1
            return

        self.digito_timer.stop()
        self.label_numero.setText(nf)
        winsound.Beep(900, 150)
        self._revelar_final()

    # Revelação final
    def _revelar_final(self):
        altura = max(self.height(), 300)
        maior = int(altura * 0.40)
        normal = int(altura * 0.30)

        self.label_numero.setStyleSheet(
            f"font-size: {maior}px; color: {COR_LARANJA}; font-weight: 900;"
        )

        QTimer.singleShot(300, lambda: self.label_numero.setStyleSheet(
            f"font-size: {normal}px; color: white; font-weight: 900;"
        ))

        # registrar
        self.sorteados.append(self.numero_final)

        item = QListWidgetItem(self.numero_final)
        item.setTextAlignment(Qt.AlignCenter)
        self.lista_sorteados.addItem(item)

        self._atualizar_info()

        self.animando = False

    # Reset
    def resetar_sorteio(self):
        if QMessageBox.question(
            self,
            "Confirmar reset",
            "Deseja resetar o sorteio?"
        ) != QMessageBox.Yes:
            return

        self.sorteados = []
        self.lista_sorteados.clear()
        self.label_numero.setText(self._placeholder())

        self._atualizar_info()

    # ESC sai do fullscreen
    def keyPressEvent(self, event):
        if event.key() == Qt.Key_Escape:

            resposta = QMessageBox.question(
                self,
                "Sair do modo apresentação",
                "Deseja realmente sair do modo apresentação?",
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.No
            )

            if resposta == QMessageBox.Yes:
                self.showNormal()
                self.setWindowFlag(Qt.FramelessWindowHint, False)
                self.show()
                
                if self.retorno:
                    self.close()
                    self.retorno.show()
            return

        super().keyPressEvent(event)