# inportação bibliotecas necessarias
import matplotlib.pyplot as plt
from datetime import datetime
import yfinance as yf
import pandas as pd
import numpy as np

# parametros do backtest
ativo = 'PETR4.SA'
capital_inicial = 1_000.00

# baixando dados pelo yfinance, com preços ajustados por proventos
ativo_df = yf.download(ativo, start='2020-02-02', end=datetime.today(), auto_adjust=True)
if ativo_df.empty:
    raise SystemExit(f'Nenhum dado recebido para {ativo}.')

# versões recentes do yfinance devolvem uma coluna por ativo
if isinstance(ativo_df.columns, pd.MultiIndex):
    ativo_df.columns = ativo_df.columns.get_level_values(0)

# dataframe com o sinal da estratégia
data_signal = pd.DataFrame(index=ativo_df.index)
data_signal['price'] = ativo_df['Close']

# retornos diarios
data_signal['retorno'] = data_signal['price'].pct_change()

# estrategia: compra depois de um dia de queda
data_signal['signal'] = np.where(data_signal['retorno'] < 0, 1.0, 0.0)

# o sinal de hoje só vale para o pregão seguinte
data_signal['position'] = data_signal['signal'].shift(1).fillna(0.0)

# evolução do capital, sem custos
portifolio = pd.DataFrame(index=data_signal.index)
portifolio['estrategia'] = capital_inicial * (1 + data_signal['position'] * data_signal['retorno'].fillna(0.0)).cumprod()
portifolio['ativo_parado'] = capital_inicial * (1 + data_signal['retorno'].fillna(0.0)).cumprod()

# resultado estratégia
print(portifolio[-1:])

# visualização grafica
portifolio.plot(figsize=(12, 6), title=f'Compra na queda - {ativo}')
plt.show()
