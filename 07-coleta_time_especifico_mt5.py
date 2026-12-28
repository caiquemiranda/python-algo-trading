# inportação bibliotecas necessarias
from datetime import datetime
import MetaTrader5 as mt5
import pandas as pd

# propriedades de exibição dos dados pandas
pd.set_option('display.max_columns', 500)
pd.set_option('display.width', 1500)

# configurações da coleta: do horario de inicio até agora
agora = datetime.now()
inicio = agora.replace(hour=10, minute=0, second=0, microsecond=0)
time_frame = 5  # minutos

# quantidade de barras entre o inicio e agora, no minimo 1
quantidade_barras = max(1, int((agora - inicio).total_seconds() / (time_frame * 60)))

# inicialização da plataforma
if not mt5.initialize():
    raise SystemExit(f'Não foi possível conectar ao MetaTrader 5: {mt5.last_error()}')

# seleção do ativo
ativo = 'EURUSD'
mt5.symbol_select(ativo, True)

# ultimas barras de 5 minutos
olhc_ativo = mt5.copy_rates_from_pos(ativo, mt5.TIMEFRAME_M5, 0, quantidade_barras)
olhc_ativo_frame = pd.DataFrame(olhc_ativo)

# transformação do time
olhc_ativo_frame['time'] = pd.to_datetime(olhc_ativo_frame['time'], unit='s')
print(olhc_ativo_frame)

# encerrando a plataforma
mt5.shutdown()
