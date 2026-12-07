# utils.py
import secrets
import re

# ======================
# Cores padrão do app
# ======================

COR_AZUL = "#036bb4"
COR_LARANJA = "#f3731b"
COR_BRANCO = "#FFFFFF"


# ======================
# Utilidades genéricas
# ======================

def normalize_sorteio(entrada: str, width: int = 4) -> str:
    """
    Normaliza um número apenas para exibição (zeros à esquerda).
    Não aplica regra de negócio.
    """
    entrada = entrada.strip()
    if entrada.isdigit():
        return entrada.zfill(width)
    return entrada


def generate_unified_filename(prefix: str = "sorteio_unificado") -> str:
    """
    Gera nome de arquivo do tipo: sorteio_unificado_AB12.csv
    Mantido apenas por compatibilidade.
    """
    hash_curto = secrets.token_hex(2).upper()
    return f"{prefix}_{hash_curto}.csv"


def sanitize_hostname(hostname: str) -> str:
    """
    Sanitiza hostname para uso seguro em nome de arquivo.
    Mantido apenas por compatibilidade com código antigo.
    """
    hostname = hostname.strip().upper()
    hostname = re.sub(r"[^A-Z0-9_-]", "_", hostname)
    return hostname or "MACHINE"
