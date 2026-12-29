"""Executa os scripts com um MetaTrader 5 e um yfinance simulados.

Nenhum teste acessa a internet ou uma corretora.
"""
import runpy
import sys
import time
import types
from collections import namedtuple
from pathlib import Path

import matplotlib

matplotlib.use('Agg')
import matplotlib.pyplot
import numpy as np
import pandas as pd
import pytest

RAIZ = Path(__file__).parent.parent
Posicao = namedtuple('Posicao', 'ticket time type magic volume symbol')


def cotacoes(quantidade, semente=7):
    """Série diária sintética que termina em uma data fixa."""
    sorteio = np.random.default_rng(semente)
    preco = 1.2 * np.exp(np.cumsum(sorteio.normal(0, 0.005, quantidade)))
    datas = pd.bdate_range(end='2024-12-31', periods=quantidade)
    return datas, preco


class MetaTraderFalso(types.ModuleType):
    TIMEFRAME_M5, TIMEFRAME_H1, TIMEFRAME_D1 = 5, 16385, 16408
    ACCOUNT_TRADE_MODE_DEMO, ACCOUNT_TRADE_MODE_REAL = 0, 2
    ORDER_TYPE_BUY, ORDER_TYPE_SELL = 0, 1
    POSITION_TYPE_BUY, POSITION_TYPE_SELL = 0, 1
    TRADE_ACTION_DEAL, ORDER_TIME_GTC, ORDER_FILLING_RETURN = 1, 0, 2
    TRADE_RETCODE_DONE = 10009

    def __init__(self):
        super().__init__('MetaTrader5')
        self.modo_conta = self.ACCOUNT_TRADE_MODE_DEMO
        self.ordens, self.posicoes, self.encerrado = [], [], False

    def initialize(self):
        return True

    def shutdown(self):
        self.encerrado = True

    def last_error(self):
        return (1, 'Success')

    def account_info(self):
        return types.SimpleNamespace(trade_mode=self.modo_conta)

    def symbol_select(self, ativo, visivel):
        return True

    def symbol_info(self, ativo):
        return types.SimpleNamespace(point=0.00001)

    def symbol_info_tick(self, ativo):
        return types.SimpleNamespace(bid=1.10000, ask=1.10010)

    def copy_rates_from_pos(self, ativo, periodo, inicio, quantidade):
        datas, preco = cotacoes(quantidade)
        return pd.DataFrame({'time': datas.astype('int64') // 10**9, 'close': preco}).to_records(index=False)

    def copy_rates_from(self, ativo, periodo, ate, quantidade):
        return self.copy_rates_from_pos(ativo, periodo, 0, quantidade)

    def orders_total(self):
        return 0

    def positions_total(self):
        return len(self.posicoes)

    def positions_get(self, symbol):
        return tuple(p for p in self.posicoes if p.symbol == symbol)

    def order_send(self, ordem):
        self.ordens.append(ordem)
        if 'position' in ordem:
            self.posicoes = [p for p in self.posicoes if p.ticket != ordem['position']]
        else:
            self.posicoes.append(Posicao(len(self.ordens), 0, ordem['type'], ordem['magic'],
                                         ordem['volume'], ordem['symbol']))
        return types.SimpleNamespace(retcode=self.TRADE_RETCODE_DONE, order=len(self.ordens), comment='')


@pytest.fixture
def mt5(monkeypatch):
    falso = MetaTraderFalso()
    monkeypatch.setitem(sys.modules, 'MetaTrader5', falso)
    return falso


@pytest.fixture
def yfinance(monkeypatch):
    def download(ativo, start, end, auto_adjust):
        datas, preco = cotacoes(1500)
        # versões recentes devolvem uma coluna por ativo
        colunas = pd.MultiIndex.from_tuples([('Close', ativo)])
        return pd.DataFrame(preco.reshape(-1, 1), index=datas, columns=colunas)

    falso = types.ModuleType('yfinance')
    falso.download = download
    monkeypatch.setitem(sys.modules, 'yfinance', falso)


@pytest.fixture
def executar(monkeypatch):
    """Executa um script pelo número e devolve as variáveis dele."""
    def rodar(numero, pausas=0, ao_pausar=None):
        restantes = [pausas]

        def pausa(segundos):
            if ao_pausar:
                ao_pausar()
            restantes[0] -= 1
            if restantes[0] <= 0:
                raise KeyboardInterrupt

        if pausas:
            monkeypatch.setattr(time, 'sleep', pausa)
        script, = RAIZ.glob(f'{numero}-*.py')
        return runpy.run_path(str(script))
    yield rodar
    matplotlib.pyplot.close('all')
