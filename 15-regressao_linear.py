# inportação bibliotecas necessarias
import matplotlib.pyplot as plt
import MetaTrader5 as mt5
import statsmodels.api as sm
import seaborn as sns
import pandas as pd
import numpy as np

# importando os dados
ativo = 'EURUSD'

if not mt5.initialize():
    raise SystemExit(f'Não foi possível conectar ao MetaTrader 5: {mt5.last_error()}')
mt5.symbol_select(ativo, True)
df_ativo = pd.DataFrame(mt5.copy_rates_from_pos(ativo, mt5.TIMEFRAME_D1, 0, 5_000))

# encerrando conexão
mt5.shutdown()

df_ativo['time'] = pd.to_datetime(df_ativo['time'], unit='s')
df_ativo = df_ativo.set_index('time')

# retorno passado (feature) e retorno futuro (alvo)
pacote_dias = 5
df_ativo['dias_atuais_retorno'] = df_ativo['close'].pct_change(pacote_dias)
df_ativo['dias_futuro_retorno'] = df_ativo['dias_atuais_retorno'].shift(-pacote_dias)


# indice de força relativa, com a suavização de Wilder
def rsi(close, periodo):
    diff = close.diff()
    ganho = diff.clip(lower=0).ewm(alpha=1 / periodo, min_periods=periodo, adjust=False).mean()
    perda = (-diff.clip(upper=0)).ewm(alpha=1 / periodo, min_periods=periodo, adjust=False).mean()
    return 100 * ganho / (ganho + perda)


features_names = ['dias_atuais_retorno']

for m in [7, 9, 21, 50, 200]:
    # distancia entre o preço e a média movel exponencial
    media = df_ativo['close'].ewm(span=m, min_periods=m, adjust=False).mean()
    df_ativo[f'mme {m}'] = df_ativo['close'] / media - 1

    # rsi
    df_ativo[f'rsi {m}'] = rsi(df_ativo['close'], m)

    features_names += [f'mme {m}', f'rsi {m}']

df_ativo = df_ativo[['dias_futuro_retorno'] + features_names].dropna()
features = df_ativo[features_names]
target = df_ativo['dias_futuro_retorno']

# correlação
plt.figure(figsize=(12, 9))
sns.heatmap(df_ativo.corr(), annot=True, fmt='.2f')

linear_features = sm.add_constant(features)

# tamanho treino/test: o intervalo evita que o alvo do treino use preços do teste
len_train = int(0.85 * len(features))
features_train = linear_features[: len_train - pacote_dias]
target_train = target[: len_train - pacote_dias]
features_test = linear_features[len_train:]
target_test = target[len_train:]

# modelo
model_rl = sm.OLS(target_train, features_train).fit()
print(model_rl.pvalues)

# previsões
prev_test = model_rl.predict(features_test)

# r2 fora da amostra: abaixo de zero é pior que prever a média do treino
erro_modelo = ((target_test - prev_test) ** 2).sum()
erro_media = ((target_test - target_train.mean()) ** 2).sum()
print(f'R2 treino: {model_rl.rsquared:.4f}')
print(f'R2 teste: {1 - erro_modelo / erro_media:.4f}')
print(f'Acerto de direção no teste: {np.mean(np.sign(prev_test) == np.sign(target_test)):.2%}')

# plot scatter
plt.figure(figsize=(8, 6))
plt.scatter(prev_test, target_test, s=8, alpha=0.5)
plt.xlabel('retorno previsto')
plt.ylabel('retorno real')
plt.show()
