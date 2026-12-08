# -*- mode: python ; coding: utf-8 -*-
from pathlib import Path

web = Path(SPECPATH).parent / 'web'
pagina = ['index.html', 'style.css', 'app.js', 'logica.js', 'logo.png']

a = Analysis(['main.py'], datas=[(str(web / nome), 'web') for nome in pagina])
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.datas,
    name='FestaSMRE',
    console=False,
    upx=False,
    icon=['assets/smre_icon.ico'],
)
