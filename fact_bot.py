import os
import time
import requests
import pandas as pd
from datetime import datetime

API_KEY = os.environ.get("COINGECKO_API_KEY")
BASE_URL = "https://api.coingecko.com/api/v3/"
HEADERS = {"accept": "application/json", "x-cg-demo-api-key": API_KEY}

os.makedirs("data", exist_ok=True)

# 1. Pedimos las 20 monedas más grandes (Dimensión + Foto actual)
url_markets = f"{BASE_URL}/coins/markets"
params_markets = {
    "vs_currency": "usd",
    "order": "market_cap_desc",
    "per_page": 20,
    "page": 1,
    "sparkline": "false",
    "price_change_percentage": "24h,7d"
}

res_markets = requests.get(url_markets, headers=HEADERS, params=params_markets)
res_markets.raise_for_status()
coins_data = res_markets.json()

dim_cripto = []
fact_historial = []

# 2. Por cada moneda, guardamos su ficha y pedimos su historial de 30 días
for coin in coins_data:
    coin_id = coin["id"]
    
    # Guardamos en la tabla Dim_Cripto
    dim_cripto.append({
        "coin_id": coin_id,
        "simbolo": coin["symbol"].upper(),
        "nombre": coin["name"],
        "imagen_url": coin["image"],
        "precio_actual": coin["current_price"],
        "market_cap_actual": coin["market_cap"],
        "volumen_24h": coin["total_volume"],
        "cambio_24h_pct": coin["price_change_percentage_24h"],
        "cambio_7d_pct": coin["price_change_percentage_7d_in_currency"],
        "ranking": coin["market_cap_rank"]
    })
    
    # Pedimos el historial de 30 días (Fact_Mercado)
    url_chart = f"{BASE_URL}/coins/{coin_id}/market_chart"
    params_chart = {"vs_currency": "usd", "days": "30", "interval": "daily"}
    
    res_chart = requests.get(url_chart, headers=HEADERS, params=params_chart)
    if res_chart.status_code == 200:
        chart_data = res_chart.json()
        precios = chart_data.get("prices", [])
        caps = dict(chart_data.get("market_caps", []))
        volumenes = dict(chart_data.get("total_volumes", []))
        
        for timestamp_ms, precio in precios:
            fecha = datetime.utcfromtimestamp(timestamp_ms / 1000).strftime('%Y-%m-%d')
            fact_historial.append({
                "fecha": fecha,
                "coin_id": coin_id,
                "precio_usd": precio,
                "market_cap": caps.get(timestamp_ms, 0),
                "volumen": volumenes.get(timestamp_ms, 0)
            })
            
    # Pausa de 2.5 segundos para no molestar a la API gratuita
    time.sleep(2.5)

# 3. Guardamos todo en archivos CSV limpios dentro de la carpeta "data"
pd.DataFrame(dim_cripto).to_csv("data/dim_cripto.csv", index=False)
pd.DataFrame(fact_historial).to_csv("data/fact_historial.csv", index=False)
print("¡Datos actualizados con éxito!")
