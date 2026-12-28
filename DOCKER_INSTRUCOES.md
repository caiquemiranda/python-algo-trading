# Uso com Docker

O pacote `MetaTrader5` só existe para Windows. Por isso, a imagem Docker roda apenas os scripts que não dependem da plataforma:

- `11-estrategia_compra_queda_yfinance.py`
- `14-previ_prophet.py`

Para os demais, siga a [instalação no Windows](README.md#como-rodar).

## Construir a imagem

```bash
docker build -t python-algo-trading .
```

## Abrir o Jupyter

```bash
docker run --rm -it -p 127.0.0.1:8888:8888 python-algo-trading
```

Copie para o navegador o endereço com o token mostrado no terminal. O que você alterar dentro do container se perde quando ele for encerrado.

## Executar um script

```bash
docker run --rm python-algo-trading python 11-estrategia_compra_queda_yfinance.py
```

O container não tem tela, então os gráficos dos scripts não aparecem. Para vê-los, use os notebooks.
