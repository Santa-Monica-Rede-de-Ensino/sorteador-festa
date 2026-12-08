const { test } = require("node:test");
const assert = require("node:assert/strict");
const L = require("./logica.js");

const comPulseiras = (ini, fim) => L.registrar(L.novoEstado(), ini, fim).estado;

test("registra intervalo e ignora repetidos", () => {
  const r = L.registrar(comPulseiras(1000, 1009), 1005, 1014);
  assert.equal(r.novos, 5);
  assert.equal(r.repetidos, 5);
  assert.equal(r.estado.pulseiras.length, 15);
});

test("recusa intervalo invertido, vazio ou grande demais", () => {
  assert.throws(() => L.registrar(L.novoEstado(), 10, 1), /inicial/);
  assert.throws(() => L.registrar(L.novoEstado(), NaN, 5), /números/);
  assert.throws(() => L.registrar(L.novoEstado(), 1, 100000), /5000/);
});

test("desfazer remove só o último lote", () => {
  const dois = L.registrar(comPulseiras(1, 3), 4, 6).estado;
  assert.deepEqual(L.desfazer(dois).pulseiras, [1, 2, 3]);
});

test("número sorteado não sai de novo", () => {
  let estado = comPulseiras(1, 3);
  const saiu = new Set();
  for (let i = 0; i < 3; i++) {
    const numero = L.sortear(estado);
    saiu.add(numero);
    estado = L.confirmar(estado, numero);
  }
  assert.equal(saiu.size, 3);
  assert.equal(L.sortear(estado), null);
});

test("estado sobrevive a salvar e carregar", () => {
  const estado = L.confirmar(comPulseiras(1, 3), 2);
  assert.deepEqual(L.carregar(JSON.stringify(estado)), estado);
  assert.deepEqual(L.carregar("lixo"), L.novoEstado());
  assert.deepEqual(L.carregar(null), L.novoEstado());
});

test("exporta e importa a planilha, inclusive a do programa instalado", () => {
  const estado = L.confirmar(comPulseiras(7, 9), 8);
  const volta = L.importar(L.novoEstado(), L.exportar(estado));
  assert.deepEqual(volta.estado.pulseiras, [7, 8, 9]);
  assert.deepEqual(volta.estado.sorteados, [8]);

  const desktop = L.importar(L.novoEstado(), "numero,hora\r\n1000,10:56:51\r\n1001,10:56:51\r\n");
  assert.deepEqual(desktop.estado.pulseiras, [1000, 1001]);
});

test("índice aleatório fica dentro da faixa", () => {
  for (let i = 0; i < 500; i++) {
    const n = L.indiceAleatorio(7);
    assert.ok(n >= 0 && n < 7);
  }
});
