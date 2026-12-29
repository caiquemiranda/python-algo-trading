# Python Algo Trading

[![Testes](https://github.com/caiquemiranda/python-algo-trading/actions/workflows/testes.yml/badge.svg)](https://github.com/caiquemiranda/python-algo-trading/actions/workflows/testes.yml)

Scripts de estudo sobre trading algorítmico em Python: conexão com o MetaTrader 5, coleta de cotações, backtest de estratégias, envio de ordens e modelos de previsão.

> [!CAUTION]
> **Três arquivos enviam ordens para a conta aberta no MetaTrader 5:**
>
> - `12-envio_ordem_mt5.py`
> - `13-ordem_fechamento_mt5.py`
> - `notebook-03.ipynb`
>
> Eles só operam em **conta demo** e param se a conta for real. Se você remover essa trava, usam dinheiro real. Leia [Scripts que enviam ordens](#scripts-que-enviam-ordens) antes de abrir qualquer um deles.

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
Rebaixamento: 27.40%
Maior periodo sem novo pico: 1552 dias
```

## Como rodar

Você precisa de:

- Windows de 64 bits, porque o pacote `MetaTrader5` só existe para Windows
- Python 3.10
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

Sem Windows, dá para usar o [Docker](DOCKER_INSTRUCOES.md) com os scripts que não dependem do MetaTrader 5: `11` e `14`.

## O que há no repositório

| Arquivos | Conteúdo | Envia ordens? |
| --- | --- | --- |
| `00` e `01` | Conexão e dados da conta | Não |
| `02` a `07` | Lista de ativos, cotação atual e histórico | Não |
| `08` | Dados de ações brasileiras com investpy. **Fora do ar:** o Investing.com bloqueia a biblioteca com erro 403 | Não |
| `09` e `10` | Backtest do cruzamento de médias e rebaixamento | Não |
| `11` | Backtest de compra após um dia de queda, com PETR4 | Não |
| `12` e `13` | Abertura e fechamento de posições | **Sim** |
| `14` a `16` | Previsão com Prophet, regressão linear e rede neural | Não |
| `notebook-01` | Primeiros passos e coleta de dados | Não |
| `notebook-02` | Backtests | Não |
| `notebook-03` | Envio e fechamento de ordens | **Sim** |
| `notebook-04` | Previsão com Prophet | Não |

### O que esperar dos modelos

Os modelos de previsão servem para estudo e não encontraram vantagem no EUR/USD com os dados do Banco Central Europeu:

| Script | No treino | No teste |
| --- | --- | --- |
| `15`, regressão linear | R² de 0,021 | R² de -0,009 |
| `16`, rede neural | 54,5% de acerto da direção | 48,6% de acerto da direção |

R² negativo no teste significa que o modelo foi pior do que prever sempre a média. Acertar a direção em cerca de 50% dos dias equivale a um cara ou coroa.

## Scripts que enviam ordens

O que `12` e `13` fazem ao serem executados:

- **Exigem conta demo.** A conta é conferida no início e antes de cada ordem.
- **Compram 0,01 lote de EURUSD** entre 10h e 17h30, no horário do computador, se não houver ordem nem posição aberta. Em geral, isso equivale a 1.000 euros.
- **Continuam em loop** até você interromper com `Ctrl+C`. Interromper o script não fecha a posição aberta.
- **O `13` compra e fecha repetidamente.** Cada ciclo paga spread e, conforme a conta, comissão. Ele só fecha posições abertas por estes scripts.

Quantidade, stop, alvo e horário ficam no início de cada arquivo. Se aparecer `Ordem recusada: 10030`, sua corretora não aceita o tipo de preenchimento usado. Troque `ORDER_FILLING_RETURN` por `ORDER_FILLING_IOC` ou `ORDER_FILLING_FOK`.

## Aviso de risco

Este projeto é educacional e não é recomendação de investimento. Operações alavancadas podem causar perdas maiores que o valor depositado. O autor não se responsabiliza por perdas financeiras causadas pelo uso do código.

## Testes

Os testes usam um MetaTrader 5 e cotações simulados: não acessam a internet nem enviam ordens. Eles conferem a trava de conta demo, o conteúdo das ordens e os cálculos dos scripts 07 e 09 a 16.

```bash
pip install -r requirements.txt pytest
pytest
```

## Licença

Distribuído sob a licença MIT. Consulte [LICENSE](LICENSE).
