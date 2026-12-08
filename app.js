(function () {
  const CHAVE = "sorteador-festa";
  const LARGURA_MINIMA = 4;
  // Passador de slides costuma mandar dois toques seguidos.
  const PAUSA_APOS_SORTEIO = 1500;

  const $ = (id) => document.getElementById(id);
  const preferencias = { som: true, animacao: true };
  let emMemoria = Logica.novoEstado();
  let girando = false;

  // Lê sempre do navegador: duas abas abertas não podem sortear o mesmo número.
  function ler() {
    try {
      const texto = localStorage.getItem(CHAVE);
      if (texto) emMemoria = Logica.carregar(texto);
    } catch {
      $("aviso-gravacao").hidden = false;
    }
    return emMemoria;
  }

  function gravar(estado) {
    emMemoria = estado;
    try {
      localStorage.setItem(CHAVE, JSON.stringify(estado));
    } catch {
      $("aviso-gravacao").hidden = false;
    }
    desenhar();
  }

  const largura = (estado) =>
    Math.max(LARGURA_MINIMA, String(estado.pulseiras.at(-1) ?? 0).length);

  const formatar = (numero, estado) => String(numero).padStart(largura(estado), "0");

  // ---------- Tela ----------

  function desenharPlanilha(estado) {
    const sorteados = new Set(estado.sorteados);
    // Sem pulseiras, linhas de exemplo mostram o formato esperado.
    const numeros = estado.pulseiras.length ? estado.pulseiras : [1000, 1001, 1002];
    const linhas = numeros.map((numero, i) => {
      const linha = document.createElement("tr");
      linha.classList.toggle("sorteada", sorteados.has(numero));
      linha.classList.toggle("exemplo", !estado.pulseiras.length);
      const celulas = [i + 2, numero, sorteados.has(numero) ? "sim" : ""].map((valor, coluna) => {
        const celula = document.createElement(coluna ? "td" : "th");
        celula.textContent = valor;
        return celula;
      });
      linha.append(...celulas);
      return linha;
    });
    $("planilha").querySelector("tbody").replaceChildren(...linhas);
  }

  function desenhar() {
    const estado = ler();
    const total = estado.pulseiras.length;
    const livres = Logica.disponiveis(estado).length;

    $("total").textContent = total
      ? `${total} registradas, da ${estado.pulseiras[0]} à ${estado.pulseiras.at(-1)}`
      : "Nenhuma pulseira registrada";
    $("situacao").textContent = total
      ? `${livres} de ${total} pulseiras concorrendo`
      : "Registre as pulseiras para começar";
    $("sortear").disabled = girando || !livres;
    $("desfazer").disabled = !estado.lotes.length;
    $("exportar").disabled = !total;
    if (!$("planilha").hidden) desenharPlanilha(estado);

    $("lista-sorteados").replaceChildren(
      ...estado.sorteados.map((numero) => {
        const item = document.createElement("li");
        item.textContent = formatar(numero, estado);
        return item;
      }),
    );
    $("ganhadores").scrollTop = $("ganhadores").scrollHeight;
    if (!girando) {
      const ultimo = estado.sorteados.at(-1);
      mostrar(ultimo === undefined ? "-".repeat(largura(estado)) : formatar(ultimo, estado));
    }
  }

  function criarTambor(simbolos) {
    const tambor = document.createElement("div");
    tambor.className = "tambor";
    const fita = document.createElement("div");
    fita.append(
      ...simbolos.map((simbolo) => {
        const celula = document.createElement("span");
        celula.textContent = simbolo;
        return celula;
      }),
    );
    tambor.append(fita);
    return tambor;
  }

  function mostrar(texto) {
    $("tambores").replaceChildren(...[...texto].map((c) => criarTambor([c])));
  }

  /** Gira um tambor por dígito, parando da esquerda para a direita. */
  function girar(texto) {
    const tambores = [...texto].map((alvo, i) => {
      const voltas = 3 + i * 2;
      const simbolos = [];
      for (let n = 0; n < voltas * 10; n++) simbolos.push(String(n % 10));
      for (let n = 0; n <= Number(alvo); n++) simbolos.push(String(n));
      return criarTambor(simbolos);
    });
    $("tambores").replaceChildren(...tambores);

    const paradas = tambores.map((tambor, i) => {
      const fita = tambor.firstChild;
      const fim = `translateY(calc(var(--digito) * -${fita.childElementCount - 1}))`;
      const animacao = fita.animate([{ transform: "translateY(0)" }, { transform: fim }], {
        duration: 2200 + i * 900,
        easing: "cubic-bezier(.12, .6, .12, 1.02)",
        fill: "forwards",
      });
      return animacao.finished.then(() => tocar(330 + i * 110, 0.12));
    });
    return Promise.all(paradas);
  }

  async function sortearNumero() {
    if (girando || $("tela-sorteio").hidden || $("confirmacao").open) return;
    const estado = ler();
    const numero = Logica.sortear(estado);
    if (numero === null) return;

    girando = true;
    $("sortear").disabled = true;
    $("anuncio").textContent = "";
    document.querySelector(".pulseira").classList.remove("revelado");
    const texto = formatar(numero, estado);

    if (preferencias.animacao) {
      rufar(2200 + (texto.length - 1) * 900);
      await girar(texto);
    }

    girando = false;
    gravar(Logica.confirmar(ler(), numero));
    $("anuncio").textContent = `Número sorteado: ${texto}`;
    fanfarra();
    if (preferencias.animacao) {
      document.querySelector(".pulseira").classList.add("revelado");
      soltarConfete();
    }

    girando = true;
    $("sortear").disabled = true;
    setTimeout(() => {
      girando = false;
      $("sortear").disabled = !Logica.disponiveis(ler()).length;
    }, PAUSA_APOS_SORTEIO);
  }

  // ---------- Som (gerado na hora, sem arquivo) ----------

  let audio;

  function tocar(frequencia, duracao, atraso = 0, volume = 0.2) {
    if (!preferencias.som) return;
    audio ??= new AudioContext();
    const inicio = audio.currentTime + atraso;
    const nota = audio.createOscillator();
    const ganho = audio.createGain();
    nota.type = "triangle";
    nota.frequency.value = frequencia;
    ganho.gain.setValueAtTime(volume, inicio);
    ganho.gain.exponentialRampToValueAtTime(0.001, inicio + duracao);
    nota.connect(ganho).connect(audio.destination);
    nota.start(inicio);
    nota.stop(inicio + duracao);
  }

  function rufar(duracaoMs) {
    // Os toques ficam mais espaçados conforme os tambores perdem velocidade.
    for (let t = 0, passo = 0.06; t < duracaoMs / 1000; t += passo, passo *= 1.035) {
      tocar(180, 0.05, t, 0.1);
    }
  }

  function fanfarra() {
    [523, 659, 784].forEach((nota, i) => tocar(nota, 0.25, i * 0.12));
    [523, 659, 784, 1047].forEach((nota) => tocar(nota, 1.1, 0.4, 0.12));
  }

  // ---------- Confete com o formato das formas do logo ----------

  const tela = $("confete");
  const pincel = tela.getContext("2d");
  const CORES = ["#fbc290", "#f9a057", "#f58220", "#ee520c", "#ffffff"];
  let pecas = [];

  function soltarConfete() {
    tela.width = innerWidth;
    tela.height = innerHeight;
    pecas = Array.from({ length: 260 }, (_, i) => {
      const daEsquerda = i % 2 === 0;
      return {
        x: daEsquerda ? 0 : tela.width,
        y: tela.height * 0.75,
        vx: (daEsquerda ? 1 : -1) * (3 + Math.random() * 14),
        vy: -(8 + Math.random() * 18),
        angulo: Math.random() * Math.PI * 2,
        giro: (Math.random() - 0.5) * 0.3,
        tamanho: 8 + Math.random() * 16,
        cor: CORES[i % CORES.length],
      };
    });
    requestAnimationFrame(animarConfete);
  }

  function animarConfete() {
    pincel.clearRect(0, 0, tela.width, tela.height);
    pecas = pecas.filter((p) => p.y < tela.height + 40);
    for (const p of pecas) {
      p.vy += 0.35;
      p.vx *= 0.985;
      p.vy = Math.min(p.vy, 5);
      p.x += p.vx;
      p.y += p.vy;
      p.angulo += p.giro;
      pincel.save();
      pincel.translate(p.x, p.y);
      pincel.rotate(p.angulo);
      pincel.fillStyle = p.cor;
      pincel.beginPath();
      pincel.roundRect(-p.tamanho / 2, -p.tamanho / 2, p.tamanho, p.tamanho * 1.4, [p.tamanho, 0, 0, 0]);
      pincel.fill();
      pincel.restore();
    }
    if (pecas.length) requestAnimationFrame(animarConfete);
  }

  // ---------- Controles ----------

  function confirmar(pergunta) {
    const caixa = $("confirmacao");
    caixa.querySelector("p").textContent = pergunta;
    caixa.returnValue = "nao";
    caixa.showModal();
    return new Promise((resolver) => {
      caixa.addEventListener("close", () => resolver(caixa.returnValue === "sim"), { once: true });
    });
  }

  function avisar(texto, erro = false) {
    $("retorno").textContent = texto;
    $("retorno").classList.toggle("erro", erro);
  }

  for (const botao of document.querySelectorAll("[data-tela]")) {
    botao.addEventListener("click", () => {
      if (girando) return;
      for (const outro of document.querySelectorAll("[data-tela]")) {
        const ativo = outro === botao;
        outro.setAttribute("aria-pressed", ativo);
        $(`tela-${outro.dataset.tela}`).hidden = !ativo;
      }
      botao.blur();
    });
  }

  for (const id of ["som", "animacao"]) {
    $(id).addEventListener("click", () => {
      preferencias[id] = !preferencias[id];
      $(id).setAttribute("aria-pressed", preferencias[id]);
      $(id).blur();
    });
  }

  $("tela-cheia").addEventListener("click", () => {
    if (document.fullscreenElement) document.exitFullscreen();
    else document.documentElement.requestFullscreen();
    $("tela-cheia").blur();
  });

  // F11 não preenche fullscreenElement: só o display-mode enxerga os dois jeitos.
  const modoTelaCheia = matchMedia("(display-mode: fullscreen)");
  let esconderControles;

  function ajustarTelaCheia() {
    const cheia = Boolean(document.fullscreenElement) || modoTelaCheia.matches;
    document.documentElement.classList.toggle("tela-cheia", cheia);
    $("tela-cheia").textContent = document.fullscreenElement ? "Sair da tela cheia" : "Tela cheia";
  }

  document.addEventListener("fullscreenchange", ajustarTelaCheia);
  modoTelaCheia.addEventListener("change", ajustarTelaCheia);
  document.addEventListener("mousemove", () => {
    document.documentElement.classList.add("mexendo");
    clearTimeout(esconderControles);
    esconderControles = setTimeout(() => document.documentElement.classList.remove("mexendo"), 2500);
  });
  ajustarTelaCheia();

  $("sortear").addEventListener("click", sortearNumero);

  document.addEventListener("keydown", (evento) => {
    const passador = evento.key === "PageDown";
    const teclado = evento.key === " " || evento.key === "Enter";
    if (evento.repeat || !(passador || teclado)) return;
    // Em botão ou campo focado, espaço e Enter já têm função própria.
    if (teclado && evento.target.closest("button, input, label, dialog")) return;
    if ($("tela-sorteio").hidden) return;
    evento.preventDefault();
    sortearNumero();
  });

  $("registro").addEventListener("submit", (evento) => {
    evento.preventDefault();
    const inicio = $("inicio").valueAsNumber;
    const fim = $("fim").valueAsNumber;
    try {
      const { estado, novos, repetidos } = Logica.registrar(ler(), inicio, fim);
      gravar(estado);
      const extra = repetidos ? `, ${repetidos} já estavam na lista` : "";
      avisar(`Registradas ${novos} pulseiras, de ${inicio} a ${fim}${extra}.`);
      $("registro").reset();
      $("inicio").focus();
    } catch (erro) {
      avisar(erro.message, true);
    }
  });

  $("desfazer").addEventListener("click", () => {
    const estado = ler();
    const lote = estado.lotes.at(-1);
    gravar(Logica.desfazer(estado));
    avisar(`Removidas ${lote.length} pulseiras, de ${lote[0]} a ${lote.at(-1)}.`);
  });

  $("ver-planilha").addEventListener("click", () => {
    const abrir = $("planilha").hidden;
    $("planilha").hidden = !abrir;
    $("ver-planilha").setAttribute("aria-expanded", abrir);
    $("ver-planilha").textContent = abrir ? "Esconder planilha" : "Ver planilha";
    desenhar();
  });

  $("exportar").addEventListener("click", () => {
    const link = document.createElement("a");
    link.href = URL.createObjectURL(new Blob([Logica.exportar(ler())], { type: "text/csv" }));
    link.download = "pulseiras.csv";
    link.click();
    URL.revokeObjectURL(link.href);
  });

  $("importar").addEventListener("change", async () => {
    const arquivo = $("importar").files[0];
    if (!arquivo) return;
    try {
      const { estado, lidos } = Logica.importar(ler(), await arquivo.text());
      gravar(estado);
      avisar(`Planilha carregada: ${lidos} pulseiras lidas.`);
    } catch (erro) {
      avisar(erro.message, true);
    }
    $("importar").value = "";
  });

  $("limpar-sorteio").addEventListener("click", async () => {
    if (!(await confirmar("Limpar os sorteados? Todos os números voltam a concorrer."))) return;
    gravar({ ...ler(), sorteados: [] });
    avisar("Sorteados limpos.");
  });

  $("apagar-tudo").addEventListener("click", async () => {
    if (!(await confirmar("Apagar todas as pulseiras e os sorteados deste computador?"))) return;
    gravar(Logica.novoEstado());
    avisar("Lista apagada.");
  });

  window.addEventListener("storage", desenhar);
  desenhar();
})();
