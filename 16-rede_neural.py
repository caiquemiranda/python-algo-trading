# inportação bibliotecas necessarias
import matplotlib.pyplot as plt
import MetaTrader5 as mt5
import pandas as pd
import numpy as np
import random

# rede neural
import tensorflow as tf
from keras.models import Sequential
from keras.layers import Dense
from keras.optimizers import Adam

# importando e preparando os dados
ativo = 'EURUSD'

if not mt5.initialize():
    raise SystemExit(f'Não foi possível conectar ao MetaTrader 5: {mt5.last_error()}')
mt5.symbol_select(ativo, True)
df_ativo = pd.DataFrame(mt5.copy_rates_from_pos(ativo, mt5.TIMEFRAME_D1, 0, 5_000))

# encerrando conexão
mt5.shutdown()

df_ativo['time'] = pd.to_datetime(df_ativo['time'], unit='s')
df_ativo = df_ativo.set_index('time')

# retorno log
df_ativo['return'] = np.log(df_ativo['close'] / df_ativo['close'].shift(1))

# retornos dos dias anteriores usados como entrada
lags = 5
cols = []
for lag in range(1, lags + 1):
    col = f'lag_{lag}'
    df_ativo[col] = df_ativo['return'].shift(lag)
    cols.append(col)

df_ativo = df_ativo[['return'] + cols].dropna()
df_ativo['direction'] = np.where(df_ativo['return'] > 0, 1, 0)


# semente para manter o mesmo valor
def set_seed(seed=100):
    random.seed(seed)
    np.random.seed(seed)
    tf.random.set_seed(seed)


set_seed()

# modelo
model = Sequential()
model.add(Dense(64, activation='relu', input_shape=(lags,)))
model.add(Dense(64, activation='relu'))
model.add(Dense(1, activation='sigmoid'))
model.compile(optimizer=Adam(learning_rate=0.0001), loss='binary_crossentropy', metrics=['accuracy'])

# separação de dados
cutoff = '2020-09-01'
training_data = df_ativo[df_ativo.index < cutoff].copy()
test_data = df_ativo[df_ativo.index >= cutoff].copy()

# normalização: o teste usa a média e o desvio do treino
mean = training_data[cols].mean()
std = training_data[cols].std()
training = (training_data[cols] - mean) / std
test = (test_data[cols] - mean) / std

# treino modelo
model.fit(training, training_data['direction'], epochs=50, verbose=0, validation_split=0.2, shuffle=False)
result = pd.DataFrame(model.history.history)

# visualização grafica
result[['accuracy', 'val_accuracy']].plot(figsize=(20, 10))


# avaliação, previsão e retorno da estratégia, sem custos
def avaliar(nome, entradas, dados):
    _, acerto = model.evaluate(entradas, dados['direction'], verbose=0)
    pred = model.predict(entradas, verbose=0).ravel()
    dados['prediction'] = np.where(pred > 0.5, 1, -1)
    dados['strategy'] = dados['prediction'] * dados['return']
    print(f'{nome}: acerto de direção {acerto:.2%}')
    print(dados[['return', 'strategy']].sum().apply(np.exp) - 1)
    dados[['return', 'strategy']].cumsum().apply(np.exp).plot(figsize=(20, 10), title=nome)


avaliar('Treino', training, training_data)
avaliar('Teste', test, test_data)
plt.show()
