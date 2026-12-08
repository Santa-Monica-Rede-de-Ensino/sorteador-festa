import re
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
WEB = RAIZ.parent / "web"


def test_executavel_leva_todos_os_arquivos_da_pagina():
    html = (WEB / "index.html").read_text(encoding="utf-8")
    usados = set(re.findall(r'(?:src|href)="([^"#:]+)"', html)) | {"index.html"}
    spec = (RAIZ / "FestaSMRE.spec").read_text(encoding="utf-8")
    for nome in usados:
        assert (WEB / nome).is_file()
        assert f"'{nome}'" in spec
