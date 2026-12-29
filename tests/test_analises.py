"""Scripts de coleta, backtest e previsão, com cotações sintéticas."""
import numpy as np
import pandas as pd
import pytest


def test_coleta_converte_o_horario(executar, mt5):
    tabela = executar('07')['olhc_ativo_frame']
    assert pd.api.types.is_datetime64_any_dtype(tabela['time'])
    assert mt5.encerrado


@pytest.mark.parametrize('script', ['09', '10'])
def test_cruzamento_usa_so_a_media_do_dia_anterior(executar, mt5, script):
    dados = executar(script)['data']
    sinal = np.where(dados['sma_rapida'] > dados['sma_lenta'], 1, -1)
    assert (dados['posicao'].values[1:] == sinal[:-1]).all()
    assert np.allclose(dados['estrategia'], dados['posicao'] * dados['retornos'])


def test_rebaixamento_confere_com_calculo_direto(executar, mt5):
    saida = executar('10')
    pico = maior_queda = 0
    for valor in saida['data']['retorno_acumulado']:
        pico = max(pico, valor)
        maior_queda = max(maior_queda, 1 - valor / pico)
    assert saida['drawdown'].max() == pytest.approx(maior_queda)
    assert 0 < maior_queda < 1


def test_compra_na_queda_confere_com_calculo_direto(executar, yfinance):
    saida = executar('11')
    precos = saida['data_signal']['price'].values
    capital = saida['capital_inicial']
    for anterior, ontem, hoje in zip(precos, precos[1:], precos[2:]):
        if ontem < anterior:
            capital *= hoje / ontem
    assert saida['portifolio']['estrategia'].iloc[-1] == pytest.approx(capital)


def test_prophet_preve_35_dias_uteis(executar, yfinance):
    saida = executar('14')
    futuras = saida['previsoes'][saida['previsoes']['ds'] > saida['df_ativo']['ds'].max()]
    assert len(futuras) == 35
    assert futuras['yhat'].notna().all()


def test_regressao_separa_treino_e_teste(executar, mt5):
    saida = executar('15')
    datas = saida['linear_features'].index
    fim_treino = datas.get_loc(saida['features_train'].index[-1])
    inicio_teste = datas.get_loc(saida['features_test'].index[0])
    assert inicio_teste - fim_treino > saida['pacote_dias']


def test_rede_neural_separa_treino_e_teste(executar, mt5):
    saida = executar('16')
    assert saida['training_data'].index.max() < saida['test_data'].index.min()
    assert set(saida['test_data']['prediction']) <= {-1, 1}
