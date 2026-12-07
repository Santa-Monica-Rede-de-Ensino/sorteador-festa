from pathlib import Path
import pandas as pd
from PySide6.QtWidgets import QFileDialog, QMessageBox, QWidget
from utils import generate_unified_filename
from storage import DATA_DIR 

def _carregar_csv(path: str) -> pd.DataFrame:
    df = pd.read_csv(path, dtype=str)
    if "sorteio" not in df.columns:
        raise ValueError(f"Arquivo {path} não possui a coluna obrigatória 'sorteio'.")
    df["sorteio"] = df["sorteio"].astype(str)
    return df

def unificar_planilhas_via_dialog(parent: QWidget | None = None) -> None:
    """
    Abre diálogos para selecionar as duas planilhas de presença (csv) e gera
    um arquivo unificado sorteio_unificado_XXXX.csv na pasta data/.
    """

    # Primeira planilha
    arq1, _ = QFileDialog.getOpenFileName(
        parent,
        "Selecione a planilha do Notebook 1",
        "",
        "Arquivos CSV (*.csv)"
    )
    if not arq1:
        return

    # Segunda planilha
    arq2, _ = QFileDialog.getOpenFileName(
        parent,
        "Selecione a planilha do Notebook 2",
        "",
        "Arquivos CSV (*.csv)"
    )
    if not arq2:
        return

    if Path(arq1).resolve() == Path(arq2).resolve():
        QMessageBox.warning(parent, "Aviso", "Você selecionou o mesmo arquivo duas vezes.")
        return

    try:
        df1 = _carregar_csv(arq1)
        df2 = _carregar_csv(arq2)
    except Exception as e:
        QMessageBox.critical(parent, "Erro", f"Erro ao carregar arquivos:\n{e}")
        return

    qtd1 = len(df1)
    qtd2 = len(df2)

    df_final = pd.concat([df1, df2], ignore_index=True)
    antes = len(df_final)
    df_final = df_final.drop_duplicates(subset="sorteio", keep="first")
    depois = len(df_final)
    duplicados = antes - depois

    df_final = df_final.sort_values(by="sorteio")

    DATA_DIR.mkdir(exist_ok=True)
    nome_final = generate_unified_filename()
    caminho_final = DATA_DIR / nome_final
    df_final.to_csv(caminho_final, index=False)

    QMessageBox.information(
        parent,
        "Unificação concluída",
        (
            f"Planilha A: {qtd1} registros\n"
            f"Planilha B: {qtd2} registros\n"
            f"Duplicidades removidas (por sorteio): {duplicados}\n"
            f"Total final: {depois} registros únicos.\n\n"
            f"Arquivo gerado:\n{caminho_final}"
        )
    )