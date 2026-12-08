# Sorteador da festa

Registra pulseiras por intervalo e sorteia os números na festa da Santa Mônica Rede de Ensino.

| Versão | Onde | Quando usar |
|---|---|---|
| Web | <https://santa-monica-rede-de-ensino.github.io/sorteador-festa/> | Com internet, ou copiando `apps/web` para o pendrive e abrindo `index.html` |
| Programa (Windows) | `apps/desktop` | Reserva, instalado no computador |

## Sem internet

Copie a pasta `apps/web` para o computador e dê dois cliques em **Abrir sorteador**. Ele abre no
Edge. A lista dessa janela é separada da lista do link e da lista do Chrome.

## No dia da festa

1. Use **o mesmo computador e o mesmo navegador** para registrar e sortear: a lista fica
   salva só nele.
2. Antes de começar, em **Pulseiras**, use **Apagar tudo (nova festa)** e confira o total.
3. Registre os intervalos entregues. Errou? **Desfazer último registro**.
4. Em **Sorteio**, ligue **Tela cheia** (os botões aparecem com o mouse no canto superior direito). Sorteie
   pelo botão, espaço, Enter ou passador de slides.
5. Número sorteado não sai de novo, mesmo fechando e abrindo.

**Ver planilha** mostra na tela a lista e o formato das colunas.

Para levar a lista a outro computador: **Baixar planilha** em um, **Carregar planilha** no outro.

No programa, a lista fica em `data/pulseiras.csv` e os sorteados em `data/sorteados.csv`. Antes
de uma festa nova, apague os dois.

## Desenvolvimento

Web (HTML, CSS e JavaScript, sem build e sem dependências):

```
cd apps/web
node --test
```

Programa (Python 3.13):

```
cd apps/desktop
python -m venv .venv
.venv\Scripts\pip install -r requirements-dev.txt
.venv\Scripts\python -m pytest
.venv\Scripts\python main.py
.venv\Scripts\pyinstaller --noconfirm FestaSMRE.spec
```

O executável sai em `apps/desktop/dist/FestaSMRE`: copie a pasta inteira.

## Publicação da página

O GitHub Pages serve a branch `gh-pages`, gerada a partir de `apps/web`:

```
git subtree push --prefix apps/web origin gh-pages
```
