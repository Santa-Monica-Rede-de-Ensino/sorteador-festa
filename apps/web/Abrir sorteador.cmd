@echo off
rem Abre a pagina desta pasta em janela propria no Edge, sem internet.
set "PASTA=%~dp0"
start "" msedge --app="file:///%PASTA:\=/%index.html"
