import csv
import os
from datetime import datetime

from utils import PASTA_APP

DATA_DIR = PASTA_APP / "data"
CSV_PATH = DATA_DIR / "pulseiras.csv"
SORTEADOS_PATH = DATA_DIR / "sorteados.csv"

# Um zero a mais no campo "Até" travaria o computador no meio da festa.
MAXIMO_POR_LOTE = 5000


def _ler(caminho) -> list[dict]:
    if not caminho.exists():
        return []
    # O Excel em português salva com BOM e ";".
    with caminho.open(encoding="utf-8-sig", errors="replace", newline="") as arquivo:
        separador = ";" if ";" in arquivo.readline() else ","
        arquivo.seek(0)
        linhas = csv.DictReader(arquivo, delimiter=separador)
        return [linha for linha in linhas if (linha.get("numero") or "").strip().isdigit()]


def _gravar(caminho, linhas: list[dict]) -> None:
    # Troca o arquivo inteiro de uma vez: queda de energia não deixa planilha pela metade.
    DATA_DIR.mkdir(exist_ok=True)
    temporario = caminho.with_suffix(".tmp")
    with temporario.open("w", encoding="utf-8", newline="") as arquivo:
        escritor = csv.DictWriter(arquivo, ["numero", "hora"], extrasaction="ignore")
        escritor.writeheader()
        escritor.writerows(linhas)
    os.replace(temporario, caminho)


def _agora() -> str:
    return datetime.now().strftime("%H:%M:%S")


def carregar_pulseiras() -> list[int]:
    return sorted({int(linha["numero"]) for linha in _ler(CSV_PATH)})


def registrar_intervalo(inicio: int, fim: int) -> tuple[list[int], list[int]]:
    """Devolve (registrados, ignorados por já existirem).

    Levanta ValueError se o intervalo passar do limite e OSError se a planilha estiver em uso.
    """
    if fim - inicio >= MAXIMO_POR_LOTE:
        raise ValueError(f"Registre no máximo {MAXIMO_POR_LOTE} por vez. Confira o número final.")

    linhas = _ler(CSV_PATH)
    existentes = {int(linha["numero"]) for linha in linhas}
    intervalo = range(inicio, fim + 1)
    registrados = [n for n in intervalo if n not in existentes]
    ignorados = [n for n in intervalo if n in existentes]

    if registrados:
        hora = _agora()
        linhas += [{"numero": str(n), "hora": hora} for n in registrados]
        _gravar(CSV_PATH, sorted(linhas, key=lambda linha: int(linha["numero"])))

    return registrados, ignorados


def carregar_sorteados() -> list[int]:
    """Na ordem em que saíram."""
    return [int(linha["numero"]) for linha in _ler(SORTEADOS_PATH)]


def registrar_sorteado(numero: int) -> None:
    linhas = _ler(SORTEADOS_PATH)
    if numero not in {int(linha["numero"]) for linha in linhas}:
        _gravar(SORTEADOS_PATH, linhas + [{"numero": str(numero), "hora": _agora()}])


def limpar_sorteados() -> None:
    SORTEADOS_PATH.unlink(missing_ok=True)


def abrir_planilha() -> None:
    if not CSV_PATH.exists():
        _gravar(CSV_PATH, [])
    os.startfile(CSV_PATH)
