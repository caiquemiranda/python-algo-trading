# importação das bibliotecas necessarias
import matplotlib.pyplot as plt
from prophet import Prophet
from datetime import datetime
import yfinance as yf
import pandas as pd

# importando os dados MGLU3
ativo = 'MGLU3.SA'
data = yf.download(ativo, start='2018-01-01', end=datetime.today(), auto_adjust=True)
if data.empty:
    raise SystemExit(f'Nenhum dado recebido para {ativo}.')

# versões recentes do yfinance devolvem uma coluna por ativo
if isinstance(data.columns, pd.MultiIndex):
    data.columns = data.columns.get_level_values(0)

# preparando os dados
df_ativo = pd.DataFrame({'ds': pd.DatetimeIndex(data.index).tz_localize(None), 'y': data['Close'].values})

# treinando o modelo: os dados são diarios, então não ha sazonalidade dentro do dia
model = Prophet(daily_seasonality=False)
model.fit(df_ativo)

# previsoes para os proximos 35 dias uteis
futuro = model.make_future_dataframe(periods=35, freq='B')
previsoes = model.predict(futuro)
print(previsoes[['ds', 'yhat', 'yhat_lower', 'yhat_upper']].tail())

# visialização grafica
model.plot(previsoes)
plt.show()
