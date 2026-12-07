import sys
from pathlib import Path
from datetime import datetime
import pandas as pd


def base_dir() -> Path:
    """
    Pasta base do app.
    - .py: pasta do arquivo
    - .exe (PyInstaller): pasta do executável
    """
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent


BASE_DIR = base_dir()
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

CSV_PATH = DATA_DIR / "pulseiras.csv"


def load_log() -> pd.DataFrame:
    """
    Carrega o CSV e GARANTE ordenação por número.
    """
    if not CSV_PATH.exists():
        return pd.DataFrame(columns=["numero", "hora"])

    df = pd.read_csv(CSV_PATH, dtype=str)

    if not df.empty:
        df["numero_int"] = df["numero"].astype(int)
        df = df.sort_values("numero_int").drop(columns="numero_int").reset_index(drop=True)

    return df


def save_log(df: pd.DataFrame) -> None:
    """
    Salva o CSV SEMPRE ordenado por número.
    """
    if not df.empty:
        df["numero_int"] = df["numero"].astype(int)
        df = df.sort_values("numero_int").drop(columns="numero_int").reset_index(drop=True)

    df.to_csv(CSV_PATH, index=False)


def registrar_intervalo(inicio: int, fim: int):
    """
    Registra um intervalo de números (sem limite superior).
    Retorna:
        registrados: list[int]
        ignorados: list[int]
    """
    if inicio > fim:
        inicio, fim = fim, inicio  # segurança extra

    df = load_log()

    existentes = set(df["numero"].astype(str)) if not df.empty else set()

    registrados = []
    ignorados = []

    hora = datetime.now().strftime("%H:%M:%S")
    novos = []

    for n in range(inicio, fim + 1):
        n_str = str(n)
        if n_str in existentes:
            ignorados.append(n)
        else:
            registrados.append(n)
            novos.append({"numero": n_str, "hora": hora})

    if novos:
        df = pd.concat([df, pd.DataFrame(novos)], ignore_index=True)
        save_log(df)  # <- já salva ordenado

    return registrados, ignorados


def abrir_planilha():
    """
    Abre o CSV no sistema operacional.
    """
    if not CSV_PATH.exists():
        save_log(load_log())

    try:
        if sys.platform.startswith("win"):
            import os
            os.startfile(CSV_PATH)
        elif sys.platform.startswith("darwin"):
            import subprocess
            subprocess.call(["open", CSV_PATH])
        else:
            import subprocess
            subprocess.call(["xdg-open", CSV_PATH])
    except Exception:
        pass