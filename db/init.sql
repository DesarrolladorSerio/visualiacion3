CREATE TABLE Condiciones_Clima (
    id SERIAL PRIMARY KEY,
    timestamp TIMESTAMP,
    temperatura FLOAT,
    humedad FLOAT,
    viento FLOAT
);

CREATE TABLE Calidad_Aire_Hist (
    id SERIAL PRIMARY KEY,
    timestamp TIMESTAMP,
    zona VARCHAR(50),
    pm25 FLOAT,
    no2 FLOAT,
    o3 FLOAT
);

CREATE TABLE Trafico (
    id SERIAL PRIMARY KEY,
    timestamp TIMESTAMP,
    zona VARCHAR(50),
    vehiculos INT,
    velocidad_promedio FLOAT
);