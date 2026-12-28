# inportação bibliotecas necessarias
from datetime import datetime, time as horario
import MetaTrader5 as mt5
import pandas as pd
import time

# configuração parametros do pandas
pd.set_option('display.max_columns', 500)
pd.set_option('display.width', 1500)

# parametros da operação
ATIVO = 'EURUSD'
LOTE = 0.01                 # 1 lote de EURUSD equivale a 100.000 euros
STOP_LOSS = 300             # em pontos
TAKE_PROFIT = 300           # em pontos
MAGIC = 10132021            # identifica as ordens enviadas por este script
ABERTURA = horario(10, 0)
FECHAMENTO = horario(17, 30)


# trava: só permite operar em conta demo
def exigir_conta_demo():
    conta = mt5.account_info()
    if conta is None or conta.trade_mode != mt5.ACCOUNT_TRADE_MODE_DEMO:
        raise SystemExit('Execução bloqueada: conecte o MetaTrader 5 a uma conta demo.')


# envio com conferência da conta e do retorno da corretora
def enviar_ordem(request):
    # a conta pode ser trocada no terminal durante a execução
    exigir_conta_demo()
    resultado = mt5.order_send(request)
    if resultado is None:
        print(f'Ordem não enviada: {mt5.last_error()}')
    elif resultado.retcode != mt5.TRADE_RETCODE_DONE:
        print(f'Ordem recusada: {resultado.retcode} - {resultado.comment}')
    else:
        print(f'Ordem executada: {resultado.order}')
    return resultado


# ordem de compra
def ordem_compra(ativo, quantidade=LOTE, sl1=STOP_LOSS, tp1=TAKE_PROFIT):
    price = mt5.symbol_info_tick(ativo).ask
    point = mt5.symbol_info(ativo).point

    # dicionario enviado para ordem de compra
    return enviar_ordem({
        'action': mt5.TRADE_ACTION_DEAL,
        'symbol': ativo,
        'volume': float(quantidade),
        'type': mt5.ORDER_TYPE_BUY,
        'price': price,
        'sl': price - sl1 * point,
        'tp': price + tp1 * point,
        'deviation': 0,
        'magic': MAGIC,
        'comment': 'Ordem de Compra Enviada',
        'type_time': mt5.ORDER_TIME_GTC,
        'type_filling': mt5.ORDER_FILLING_RETURN
    })


# ordem de venda
def ordem_venda(ativo, quantidade=LOTE, sl1=STOP_LOSS, tp1=TAKE_PROFIT):
    price = mt5.symbol_info_tick(ativo).bid
    point = mt5.symbol_info(ativo).point

    # dicionario enviado na ordem de venda
    return enviar_ordem({
        'action': mt5.TRADE_ACTION_DEAL,
        'symbol': ativo,
        'volume': float(quantidade),
        'type': mt5.ORDER_TYPE_SELL,
        'price': price,
        'sl': price + sl1 * point,
        'tp': price - tp1 * point,
        'deviation': 0,
        'magic': MAGIC,
        'comment': 'Ordem de Venda Enviada',
        'type_time': mt5.ORDER_TIME_GTC,
        'type_filling': mt5.ORDER_FILLING_RETURN
    })


# ordem de fechamento
def ordem_fechamento(posicao):
    tick = mt5.symbol_info_tick(posicao.symbol)

    # posição comprada fecha com venda; posição vendida fecha com compra
    if posicao.type == mt5.POSITION_TYPE_BUY:
        print('ORDEM DE VENDA - FECHAMENTO')
        tipo, price = mt5.ORDER_TYPE_SELL, tick.bid
    else:
        print('ORDEM DE COMPRA - FECHAMENTO')
        tipo, price = mt5.ORDER_TYPE_BUY, tick.ask

    return enviar_ordem({
        'action': mt5.TRADE_ACTION_DEAL,
        'position': posicao.ticket,
        'symbol': posicao.symbol,
        'volume': posicao.volume,
        'type': tipo,
        'price': price,
        'deviation': 0,
        'magic': MAGIC,
        'type_time': mt5.ORDER_TIME_GTC,
        'type_filling': mt5.ORDER_FILLING_RETURN
    })


# posições abertas por este script, sem incluir as manuais
def posicoes_do_script(ativo):
    return [p for p in (mt5.positions_get(symbol=ativo) or ()) if p.magic == MAGIC]


# visualização das posições em dataframe
def mostrar_posicoes(posicoes):
    if not posicoes:
        print('Nenhuma posição aberta por este script.')
        return
    data_frame = pd.DataFrame([p._asdict() for p in posicoes])
    data_frame['time'] = pd.to_datetime(data_frame['time'], unit='s')
    print(data_frame)


# inicialização da plataforma
if not mt5.initialize():
    raise SystemExit(f'Não foi possível conectar ao MetaTrader 5: {mt5.last_error()}')

try:
    exigir_conta_demo()
    if not mt5.symbol_select(ATIVO, True):
        raise SystemExit(f'Ativo não encontrado: {ATIVO}')

    # condição bot
    while True:
        # verificação se está dentro do horario de operação definido acima
        horario_mercado = ABERTURA <= datetime.now().time() <= FECHAMENTO

        # ordens e posiçoes
        ordens_abertas = mt5.orders_total()
        posicoes_abertas = mt5.positions_total()
        print(f'Ordens abertas: {ordens_abertas}')
        print(f'Posições abertas: {posicoes_abertas}')

        posicoes = posicoes_do_script(ATIVO)

        # condições de posições e ordens
        if posicoes:
            time.sleep(10)
            for posicao in posicoes:
                ordem_fechamento(posicao)
        elif horario_mercado and ordens_abertas == 0 and posicoes_abertas == 0:
            ordem_compra(ATIVO)
        else:
            print('Sem parametros para entrada de ordem.')

        time.sleep(3)
        mostrar_posicoes(posicoes_do_script(ATIVO))

except KeyboardInterrupt:
    print('Interrompido. Confira no MetaTrader 5 se alguma posição ficou aberta.')

finally:
    # encerrando conexão
    mt5.shutdown()
