"""Scripts que enviam ordens: a trava de conta demo e o conteúdo das ordens."""
import datetime

import pytest

from conftest import Posicao

SCRIPTS = ['12', '13']


@pytest.fixture(autouse=True)
def relogio(monkeypatch):
    def ajustar(hora):
        class Relogio(datetime.datetime):
            @classmethod
            def now(cls, tz=None):
                return cls(2024, 12, 2, hora, 0)
        monkeypatch.setattr(datetime, 'datetime', Relogio)
    ajustar(12)
    return ajustar


@pytest.mark.parametrize('script', SCRIPTS)
def test_conta_real_nao_envia_ordem(executar, mt5, script):
    mt5.modo_conta = mt5.ACCOUNT_TRADE_MODE_REAL
    with pytest.raises(SystemExit, match='conta demo'):
        executar(script, pausas=3)
    assert mt5.ordens == []
    assert mt5.encerrado


@pytest.mark.parametrize('script', SCRIPTS)
def test_para_se_a_conta_virar_real_no_meio(executar, mt5, script):
    def trocar_conta():
        mt5.modo_conta = mt5.ACCOUNT_TRADE_MODE_REAL
        mt5.posicoes = []

    with pytest.raises(SystemExit, match='conta demo'):
        executar(script, pausas=5, ao_pausar=trocar_conta)
    assert len(mt5.ordens) == 1


@pytest.mark.parametrize('script', SCRIPTS)
def test_fora_do_horario_nao_compra(executar, mt5, relogio, script):
    relogio(20)
    executar(script, pausas=3)
    assert mt5.ordens == []


def test_compra_uma_vez_com_lote_minimo_e_limites(executar, mt5):
    executar('12', pausas=3)
    ordem, = mt5.ordens
    assert ordem['type'] == mt5.ORDER_TYPE_BUY
    assert ordem['volume'] == 0.01
    assert ordem['sl'] < ordem['price'] < ordem['tp']


def test_fecha_a_propria_posicao_com_venda(executar, mt5):
    executar('13', pausas=3)
    compra, fechamento = mt5.ordens
    assert fechamento['position'] == 1
    assert fechamento['type'] == mt5.ORDER_TYPE_SELL
    assert fechamento['volume'] == compra['volume']


def test_nao_mexe_em_posicao_manual(executar, mt5):
    manual = Posicao(99, 0, mt5.POSITION_TYPE_BUY, 0, 1.0, 'EURUSD')
    mt5.posicoes = [manual]
    executar('13', pausas=3)
    assert mt5.ordens == []
    assert mt5.posicoes == [manual]
