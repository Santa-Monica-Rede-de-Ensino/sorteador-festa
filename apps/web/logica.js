// Script clássico, sem módulos ES: a página precisa abrir direto do pendrive (file://).
(function (raiz) {
  // Um zero a mais no campo "até" travaria o computador no meio da festa.
  const MAXIMO_POR_LOTE = 5000;

  const novoEstado = () => ({ pulseiras: [], sorteados: [], lotes: [] });

  const ordenar = (numeros) => [...new Set(numeros)].sort((a, b) => a - b);

  function registrar(estado, inicio, fim) {
    if (!Number.isInteger(inicio) || !Number.isInteger(fim) || inicio < 0) {
      throw new Error("Preencha os dois números.");
    }
    if (inicio > fim) throw new Error("O número inicial precisa ser menor que o final.");
    if (fim - inicio >= MAXIMO_POR_LOTE) {
      throw new Error(`Registre no máximo ${MAXIMO_POR_LOTE} por vez. Confira o número final.`);
    }

    const existentes = new Set(estado.pulseiras);
    const lote = [];
    for (let n = inicio; n <= fim; n++) if (!existentes.has(n)) lote.push(n);

    return {
      estado: {
        ...estado,
        pulseiras: ordenar([...estado.pulseiras, ...lote]),
        lotes: lote.length ? [...estado.lotes, lote] : estado.lotes,
      },
      novos: lote.length,
      repetidos: fim - inicio + 1 - lote.length,
    };
  }

  function desfazer(estado) {
    const ultimo = new Set(estado.lotes.at(-1));
    return {
      ...estado,
      pulseiras: estado.pulseiras.filter((n) => !ultimo.has(n)),
      lotes: estado.lotes.slice(0, -1),
    };
  }

  const disponiveis = (estado) => {
    const sorteados = new Set(estado.sorteados);
    return estado.pulseiras.filter((n) => !sorteados.has(n));
  };

  // Descarta a sobra do intervalo de 32 bits para nenhum número ter chance maior.
  function indiceAleatorio(tamanho) {
    const limite = Math.floor(2 ** 32 / tamanho) * tamanho;
    const sorteio = new Uint32Array(1);
    do crypto.getRandomValues(sorteio);
    while (sorteio[0] >= limite);
    return sorteio[0] % tamanho;
  }

  function sortear(estado) {
    const livres = disponiveis(estado);
    return livres.length ? livres[indiceAleatorio(livres.length)] : null;
  }

  const confirmar = (estado, numero) =>
    estado.sorteados.includes(numero)
      ? estado
      : { ...estado, sorteados: [...estado.sorteados, numero] };

  function carregar(texto) {
    try {
      const dados = JSON.parse(texto);
      const listas = [dados.pulseiras, dados.sorteados, dados.lotes];
      return listas.every(Array.isArray) ? dados : novoEstado();
    } catch {
      return novoEstado();
    }
  }

  function exportar(estado) {
    const sorteados = new Set(estado.sorteados);
    const linhas = estado.pulseiras.map((n) => `${n},${sorteados.has(n) ? "sim" : ""}`);
    return ["numero,sorteado", ...linhas].join("\r\n") + "\r\n";
  }

  /** Soma à lista atual a planilha deste app ou a do programa instalado (`,` ou `;`). */
  function importar(estado, texto) {
    const [cabecalho = "", ...linhas] = texto.replace(/^﻿/, "").split(/\r?\n/);
    const separador = cabecalho.includes(";") ? ";" : ",";
    const colunas = cabecalho.split(separador).map((c) => c.trim().toLowerCase());
    const colunaNumero = colunas.indexOf("numero");
    const colunaSorteado = colunas.indexOf("sorteado");
    if (colunaNumero < 0) throw new Error("A planilha precisa ter a coluna 'numero'.");

    const lidos = [];
    const sorteados = [];
    for (const linha of linhas) {
      const celulas = linha.split(separador).map((c) => c.trim());
      if (!/^\d+$/.test(celulas[colunaNumero] ?? "")) continue;
      const numero = Number(celulas[colunaNumero]);
      lidos.push(numero);
      if (celulas[colunaSorteado] === "sim") sorteados.push(numero);
    }

    return {
      estado: {
        ...estado,
        pulseiras: ordenar([...estado.pulseiras, ...lidos]),
        sorteados: [...new Set([...estado.sorteados, ...sorteados])],
      },
      lidos: lidos.length,
    };
  }

  const api = {
    novoEstado, registrar, desfazer, disponiveis, indiceAleatorio,
    sortear, confirmar, carregar, exportar, importar,
  };
  if (typeof module !== "undefined") module.exports = api;
  else raiz.Logica = api;
})(this);
