import pytest

import storage


@pytest.fixture(autouse=True)
def pasta_temporaria(tmp_path, monkeypatch):
    monkeypatch.setattr(storage, "DATA_DIR", tmp_path)
    monkeypatch.setattr(storage, "CSV_PATH", tmp_path / "pulseiras.csv")
    monkeypatch.setattr(storage, "SORTEADOS_PATH", tmp_path / "sorteados.csv")


def test_registra_intervalo_e_ignora_repetidos():
    storage.registrar_intervalo(1000, 1009)
    registrados, ignorados = storage.registrar_intervalo(1005, 1014)
    assert (len(registrados), len(ignorados)) == (5, 5)
    assert storage.carregar_pulseiras() == list(range(1000, 1015))


def test_recusa_intervalo_grande_demais():
    with pytest.raises(ValueError, match="5000"):
        storage.registrar_intervalo(1, 100000)
    assert storage.carregar_pulseiras() == []


def test_sorteados_sobrevivem_a_reabrir_e_nao_repetem():
    storage.registrar_sorteado(1002)
    storage.registrar_sorteado(1001)
    storage.registrar_sorteado(1002)
    assert storage.carregar_sorteados() == [1002, 1001]
    storage.limpar_sorteados()
    assert storage.carregar_sorteados() == []


@pytest.mark.parametrize("separador", [",", ";"])
def test_le_planilha_salva_pelo_excel(separador):
    storage.CSV_PATH.write_text(
        f"numero{separador}hora\n12{separador}10:00:00\n\nabc{separador}x\n7{separador}\n",
        encoding="utf-8-sig",
    )
    assert storage.carregar_pulseiras() == [7, 12]


def test_planilha_bloqueada_levanta_erro_e_preserva_dados(monkeypatch):
    storage.registrar_intervalo(1, 3)

    def bloqueado(*_):
        raise PermissionError("arquivo em uso")

    monkeypatch.setattr(storage.os, "replace", bloqueado)
    with pytest.raises(PermissionError):
        storage.registrar_intervalo(4, 6)
    assert storage.carregar_pulseiras() == [1, 2, 3]
