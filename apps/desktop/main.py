"""Abre a página de apps/web em janela própria, sem internet."""

import sys
from pathlib import Path

import webview

EMPACOTADO = getattr(sys, "frozen", False)
PASTA_PROGRAMA = Path(sys.executable if EMPACOTADO else __file__).resolve().parent
PASTA_WEB = Path(sys._MEIPASS) / "web" if EMPACOTADO else PASTA_PROGRAMA.parent / "web"
# Ao lado do executável: copiar a pasta leva a lista junto.
PASTA_DADOS = PASTA_PROGRAMA / "dados"


def acompanhar_tela_cheia(janela):
    """O WebView2 não redimensiona a janela quando a página pede tela cheia."""
    from System import Action

    def ligar():
        pagina = janela.native.webview.CoreWebView2

        def ajustar(*_):
            if pagina.ContainsFullScreenElement != janela.native.is_fullscreen:
                janela.native.toggle_fullscreen()

        pagina.ContainsFullScreenElementChanged += ajustar

    janela.native.Invoke(Action(ligar))


def criar_janela():
    # Sem isto o botão "Baixar planilha" não faz nada.
    webview.settings["ALLOW_DOWNLOADS"] = True
    # file:// mantém a mesma origem a cada abertura, e com ela a lista salva.
    janela = webview.create_window(
        "Sorteio da festa | Santa Mônica",
        url=(PASTA_WEB / "index.html").as_uri(),
        width=1280,
        height=800,
        min_size=(900, 600),
        maximized=True,
    )
    janela.events.loaded += lambda: acompanhar_tela_cheia(janela)
    return janela


def main():
    criar_janela()
    # Sem edgechromium o pywebview cai no Internet Explorer, que não roda a página.
    webview.start(gui="edgechromium", private_mode=False, storage_path=str(PASTA_DADOS))


if __name__ == "__main__":
    main()
