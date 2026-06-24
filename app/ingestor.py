import time
import random
import requests
import pandas as pd
from datetime import datetime
from sqlalchemy import create_engine
import os

DB_URL = os.getenv("DATABASE_URL", "postgresql://admin:password123@localhost:5433/monitoreo_urbano")
engine = create_engine(DB_URL)
ZONAS = ["Centro", "Norte", "Sur"]

def fetch_clima():
    # Coordenadas de ejemplo (Santiago)
    url = "https://api.open-meteo.com/v1/forecast?latitude=-33.45&longitude=-70.66&current_weather=true&hourly=relativehumidity_2m"
    try:
        res = requests.get(url).json()
        temp = res['current_weather']['temperature']
        viento = res['current_weather']['windspeed']
        humedad = res['hourly']['relativehumidity_2m'][0] # Aproximación
        return temp, humedad, viento
    except:
        return 20.0, 50.0, 10.0 # Fallback en caso de error de API

def fetch_aire():
    # OpenAQ puede ser inestable o no tener datos de la zona exacta siempre, 
    # simulamos pequeñas variaciones basadas en una lectura base si falla.
    try:
        url = "https://api.openaq.org/v2/latest?city=Santiago&limit=1"
        res = requests.get(url, timeout=5).json()
        # Simplificación para el ejercicio
        pm25 = random.uniform(10, 50) 
        no2 = random.uniform(5, 30)
        o3 = random.uniform(15, 60)
        return pm25, no2, o3
    except:
        return random.uniform(10, 50), random.uniform(5, 30), random.uniform(15, 60)

def simular_trafico():
    vehiculos = int(random.gauss(100, 20)) # Media 100, desv 20
    velocidad = max(10, 60 - (vehiculos * 0.2) + random.uniform(-5, 5)) # A más autos, menos velocidad
    return max(0, vehiculos), round(velocidad, 2)

def ingest_data():
    while True:
        now = datetime.now()
        
        # 1. Clima (Global por timestamp)
        temp, hum, viento = fetch_clima()
        pd.DataFrame([{
            "timestamp": now, "temperatura": temp, "humedad": hum, "viento": viento
        }]).to_sql('condiciones_clima', engine, if_exists='append', index=False)

        # 2. Aire y 3. Tráfico (Por zona)
        aire_data = []
        trafico_data = []
        
        for zona in ZONAS:
            pm25, no2, o3 = fetch_aire()
            aire_data.append({"timestamp": now, "zona": zona, "pm25": pm25, "no2": no2, "o3": o3})
            
            vehiculos, velocidad = simular_trafico()
            trafico_data.append({"timestamp": now, "zona": zona, "vehiculos": vehiculos, "velocidad_promedio": velocidad})
            
        pd.DataFrame(aire_data).to_sql('calidad_aire_hist', engine, if_exists='append', index=False)
        pd.DataFrame(trafico_data).to_sql('trafico', engine, if_exists='append', index=False)

        print(f"[{now}] Datos ingresados correctamente.")
        time.sleep(10) # Simulación en tiempo real cada 10 seg

if __name__ == "__main__":
    time.sleep(10) # Esperar a que la DB inicie completamente
    ingest_data()