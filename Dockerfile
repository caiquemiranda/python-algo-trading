FROM python:3.10-slim

WORKDIR /app

# O pacote MetaTrader5 só existe para Windows e é ignorado no requirements.txt.
# Nesta imagem funcionam os scripts que não usam a plataforma: 11 e 14.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8888

CMD ["jupyter", "notebook", "--ip=0.0.0.0", "--port=8888", "--no-browser", "--allow-root"]
