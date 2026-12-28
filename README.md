# Python Algo Trading

Scripts de estudo sobre trading algorítmico em Python: conexão com o MetaTrader 5, coleta de cotações, backtest de estratégias, envio de ordens e modelos de previsão.

> [!CAUTION]
> **Três arquivos enviam ordens de verdade para a conta aberta no MetaTrader 5:**
>
> - `12-envio_ordem_mt5.py`
> - `13-ordem_fechamento_mt5.py`
> - `notebook-03.ipynb`
>
> Eles **não verificam se a conta é demo**. Em conta real, usam dinheiro real. Leia [Scripts que enviam ordens](#scripts-que-enviam-ordens) antes de abrir qualquer um deles.

## Exemplo: cruzamento de médias no EUR/USD

O script `10-rebaixamento_estrategia_cruzamento_media_mt5.py` fica comprado quando a média de 43 dias está acima da média de 252 dias e vendido no caso contrário.

![Gráfico do capital acumulado: a estratégia termina com ganho de 5,9% e o EUR/USD parado com perda de 13,2%](docs/backtest-eurusd.png)

| De 19/03/2018 a 28/12/2026 | Resultado |
| --- | --- |
| Estratégia | +5,9% |
| EUR/USD parado | -13,2% |
| Maior queda desde o pico | 27,4% |
| Último pico | 28/09/2022, ainda não recuperado |
| Trocas de posição | 13 |

**Como ler o resultado:** a estratégia rendeu 5,9% em quase nove anos e chegou a cair 27,4% no caminho. O cálculo não inclui spread, comissão nem swap, que reduziriam o ganho. Resultado passado não garante resultado futuro.

Para este exemplo, a lógica do script foi executada com a [cotação diária do Banco Central Europeu](https://data.ecb.europa.eu/data/datasets/EXR/EXR.D.USD.EUR.SP00.A). Com os preços da sua corretora, os números serão diferentes.

Saída do script:

```text
retornos     -0.132022
estrategia    0.059369
dtype: float64
Rebaixamento: 0.35%
493 days, 0:00:00
```

Os `493 days` são o maior intervalo entre dois picos já recuperados e não contam a queda iniciada em 28/09/2022.

O `Rebaixamento` impresso é uma fração do capital inicial, apesar do símbolo `%`: 0,35 equivale a 35% do valor investido no começo. Medida em relação ao pico, como na tabela, a queda é de 27,4%.

## Como rodar

Você precisa de:

- Windows de 64 bits, porque o pacote `MetaTrader5` só existe para Windows
- Python 3.8, 3.9 ou 3.10
- [MetaTrader 5](https://www.metatrader5.com/pt/download) instalado, aberto e conectado a uma **conta demo**

```powershell
git clone https://github.com/caiquemiranda/python-algo-trading.git
cd python-algo-trading
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Comece pelos scripts que só leem dados:

```powershell
python 01-informacoes_conta_mt5.py
python 06-coleta_ativos_olhc_mt5.py
python 10-rebaixamento_estrategia_cruzamento_media_mt5.py
```

No resultado do primeiro, `trade_mode` igual a `0` indica conta demo e `2` indica conta real.

O `Dockerfile` do repositório usa Linux e não consegue instalar o pacote `MetaTrader5`. Use a instalação no Windows.

## O que há no repositório

| Arquivos | Conteúdo | Envia ordens? |
| --- | --- | --- |
| `00` e `01` | Conexão e dados da conta | Não |
| `02` a `06` | Lista de ativos, cotação atual e histórico | Não |
| `08` | Dados de ações brasileiras com investpy | Não |
| `09` e `10` | Backtest do cruzamento de médias e rebaixamento | Não |
| `11` | Estudo de sinal diário com PETR4 | Não |
| `12` e `13` | Abertura e fechamento de posições | **Sim** |
| `14` a `16` | Previsão com Prophet, regressão linear e rede neural | Não |
| `notebook-01` | Primeiros passos e coleta de dados | Não |
| `notebook-02` | Backtests | Não |
| `notebook-03` | Envio e fechamento de ordens | **Sim** |
| `notebook-04` | Previsão com Prophet | Não |

### Limitações conhecidas

- `07` está vazio.
- `11` tem um erro no cálculo da coluna `position` e não deve ser usado para avaliar resultado.
- `14`, `15` e `16` ainda não rodam como estão. O `14` importa `fbprophet`, nome antigo do `prophet`. O `15` e o `16` têm erros de digitação no código e usam `talib` e `statsmodels`, que não estão no `requirements.txt`.

## Scripts que enviam ordens

O que `12` e `13` fazem ao serem executados:

- **Compram 1 lote de EURUSD** se não houver ordem nem posição aberta. Em geral, 1 lote equivale a 100.000 euros.
- **Continuam em loop** até você interromper com `Ctrl+C`. Interromper o script não fecha a posição aberta.
- **Não respeitam horário de mercado.** O horário é calculado, mas não é usado na decisão.
- **O `13` compra e fecha repetidamente.** Cada ciclo paga spread e, conforme a conta, comissão. Ele também pode fechar uma posição de EURUSD que você abriu manualmente.

Antes de executar:

1. Conecte o MetaTrader 5 a uma conta demo e confirme com `01-informacoes_conta_mt5.py`.
2. Reduza a quantidade em `ordem_compra(ativo, 1, 300, 300)`. O segundo valor é o número de lotes.
3. Acrescente esta trava logo depois de `mt5.initialize()`:

```python
conta = mt5.account_info()
if conta is None or conta.trade_mode != mt5.ACCOUNT_TRADE_MODE_DEMO:
    mt5.shutdown()
    raise SystemExit('Execução bloqueada: use uma conta demo.')
```

4. Acompanhe a execução e confira no MetaTrader 5 se alguma posição ficou aberta.

## Aviso de risco

Este projeto é educacional e não é recomendação de investimento. Operações alavancadas podem causar perdas maiores que o valor depositado. O autor não se responsabiliza por perdas financeiras causadas pelo uso do código.

## Licença

Distribuído sob a licença MIT.
