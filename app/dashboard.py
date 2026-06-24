import dash
from dash import dcc, html
from dash.dependencies import Input, Output
import plotly.express as px
import pandas as pd
from sqlalchemy import create_engine
import os

DB_URL = os.getenv("DATABASE_URL", "postgresql://admin:password123@localhost:5433/monitoreo_urbano")
engine = create_engine(DB_URL)

# Enlace a la tipografía premium Outfit
external_stylesheets = [
    'https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700;800&display=swap'
]

app = dash.Dash(__name__, external_stylesheets=external_stylesheets)
app.title = "Monitoreo Inteligente de Movilidad Urbana y Calidad del Aire"

# Diseño del dashboard interactivo
app.layout = html.Div(className='dashboard-container', children=[
    # Cabecera
    html.Div(className='dashboard-header', children=[
        html.H1("Monitoreo Inteligente de Movilidad Urbana"),
        html.P("Análisis en tiempo real de congestión vehicular, calidad del aire y clima")
    ]),

    # Panel de Filtros (Glassmorphism card)
    html.Div(className='glass-panel', children=[
        html.Div(className='filters-grid', children=[
            # Zona
            html.Div(className='filter-item', children=[
                html.Label("Zonas de Monitoreo:"),
                dcc.Dropdown(
                    id='filtro-zona',
                    options=[
                        {'label': 'Centro 🏢', 'value': 'Centro'},
                        {'label': 'Norte 🧭', 'value': 'Norte'},
                        {'label': 'Sur 🏔️', 'value': 'Sur'}
                    ],
                    value=['Centro', 'Norte', 'Sur'],
                    multi=True,
                    placeholder="Seleccione zonas..."
                ),
            ]),
            
            # Rango de Tiempo
            html.Div(className='filter-item', children=[
                html.Label("Rango de Tiempo:"),
                dcc.Dropdown(
                    id='filtro-rango',
                    options=[
                        {'label': 'Últimos 5 Minutos', 'value': '5m'},
                        {'label': 'Última 1 Hora', 'value': '1h'},
                        {'label': 'Últimas 24 Horas', 'value': '24h'}
                    ],
                    value='1h',
                    clearable=False
                ),
            ]),

            # Estado de Congestión
            html.Div(className='filter-item', children=[
                html.Label("Nivel de Congestión:"),
                dcc.Dropdown(
                    id='filtro-congestion',
                    options=[
                        {'label': 'Todos los niveles', 'value': 'Todos'},
                        {'label': 'Bajo (< 85 vehículos)', 'value': 'Bajo'},
                        {'label': 'Medio (85 - 115 vehículos)', 'value': 'Medio'},
                        {'label': 'Alto (>= 115 vehículos)', 'value': 'Alto'}
                    ],
                    value='Todos',
                    clearable=False
                ),
            ]),

            # Métrica de Calidad de Aire
            html.Div(className='filter-item', children=[
                html.Label("Métrica de Contaminación:"),
                dcc.Dropdown(
                    id='filtro-metrica',
                    options=[
                        {'label': 'PM2.5 (Material Particulado)', 'value': 'pm25'},
                        {'label': 'NO2 (Dióxido de Nitrógeno)', 'value': 'no2'},
                        {'label': 'O3 (Ozono)', 'value': 'o3'}
                    ],
                    value='pm25',
                    clearable=False
                ),
            ]),
        ]),
        
        # Filtros de Tipo de Métrica (Mostrar/Ocultar secciones)
        html.Div(style={'marginTop': '1.5rem', 'borderTop': '1px solid rgba(255,255,255,0.05)', 'paddingTop': '1rem'}, children=[
            html.Label("Secciones Visibles del Dashboard:", style={'fontSize': '0.85rem', 'fontWeight': '600', 'color': '#9ca3af', 'textTransform': 'uppercase', 'display': 'block', 'marginBottom': '0.5rem'}),
            dcc.Checklist(
                id='filtro-tipo-metrica',
                options=[
                    {'label': '📈 Tráfico y Flujo Vehicular', 'value': 'Trafico'},
                    {'label': '🍃 Calidad del Aire', 'value': 'Aire'},
                    {'label': '☀️ Clima y Relaciones', 'value': 'Clima'}
                ],
                value=['Trafico', 'Aire', 'Clima'],
                inline=True,
                className='dash-checklist-container'
            )
        ])
    ]),

    # Contenedor de KPIs
    html.Div(id='kpi-container', className='kpi-grid'),

    # Componente de actualización en tiempo real (10 segundos)
    dcc.Interval(id='interval-component', interval=10*1000, n_intervals=0),

    # Cuadrícula de Visualizaciones
    html.Div(className='charts-grid', children=[
        # Gráfico 1: Línea temporal de tráfico
        html.Div(id='container-trafico', className='glass-panel', children=[
            dcc.Graph(id='grafico-trafico-tiempo')
        ]),

        # Fila doble de gráficos de dispersión (Scatter plots)
        html.Div(className='chart-half-row', children=[
            html.Div(id='container-aire', className='glass-panel', children=[
                dcc.Graph(id='grafico-aire-trafico')
            ]),
            html.Div(id='container-clima', className='glass-panel', children=[
                dcc.Graph(id='grafico-clima-trafico')
            ])
        ])
    ])
])

def style_figure(fig, title):
    fig.update_layout(
        title={
            'text': title,
            'y': 0.92,
            'x': 0.5,
            'xanchor': 'center',
            'yanchor': 'top',
            'font': {'size': 16, 'color': '#ffffff', 'family': 'Outfit'}
        },
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font={'color': '#9ca3af', 'family': 'Outfit'},
        margin={'t': 60, 'r': 25, 'b': 50, 'l': 50},
        xaxis={
            'gridcolor': 'rgba(255,255,255,0.05)',
            'zerolinecolor': 'rgba(255,255,255,0.08)',
            'linecolor': 'rgba(255,255,255,0.08)',
            'title': {'font': {'size': 12}}
        },
        yaxis={
            'gridcolor': 'rgba(255,255,255,0.05)',
            'zerolinecolor': 'rgba(255,255,255,0.08)',
            'linecolor': 'rgba(255,255,255,0.08)',
            'title': {'font': {'size': 12}}
        },
        legend={
            'bgcolor': 'rgba(17, 24, 39, 0.6)',
            'bordercolor': 'rgba(255, 255, 255, 0.05)',
            'borderwidth': 1
        }
    )
    return fig

@app.callback(
    [Output('grafico-trafico-tiempo', 'figure'),
     Output('grafico-aire-trafico', 'figure'),
     Output('grafico-clima-trafico', 'figure'),
     Output('kpi-container', 'children'),
     Output('container-trafico', 'style'),
     Output('container-aire', 'style'),
     Output('container-clima', 'style')],
    [Input('interval-component', 'n_intervals'),
     Input('filtro-zona', 'value'),
     Input('filtro-metrica', 'value'),
     Input('filtro-rango', 'value'),
     Input('filtro-congestion', 'value'),
     Input('filtro-tipo-metrica', 'value')]
)
def update_graphs(n, zonas_seleccionadas, metrica, rango_tiempo, nivel_congestion, secciones_visibles):
    # Valores de control de visibilidad
    if not secciones_visibles:
        secciones_visibles = []
        
    style_trafico = {'display': 'block'} if 'Trafico' in secciones_visibles else {'display': 'none'}
    style_aire = {'display': 'block'} if 'Aire' in secciones_visibles else {'display': 'none'}
    style_clima = {'display': 'block'} if 'Clima' in secciones_visibles else {'display': 'none'}

    # Establecer la duración del rango de tiempo
    if rango_tiempo == '5m':
        interval_str = "5 minutes"
    elif rango_tiempo == '1h':
        interval_str = "1 hour"
    else:
        interval_str = "24 hours"

    # Consultas robustas que mitigan cualquier desfase de zona horaria usando MAX(timestamp) como punto de referencia
    query_trafico = f"SELECT * FROM trafico WHERE timestamp >= (SELECT COALESCE(MAX(timestamp), NOW()) FROM trafico) - INTERVAL '{interval_str}'"
    query_aire = f"SELECT * FROM calidad_aire_hist WHERE timestamp >= (SELECT COALESCE(MAX(timestamp), NOW()) FROM calidad_aire_hist) - INTERVAL '{interval_str}'"
    query_clima = f"SELECT * FROM condiciones_clima WHERE timestamp >= (SELECT COALESCE(MAX(timestamp), NOW()) FROM condiciones_clima) - INTERVAL '{interval_str}'"

    empty_fig = px.line(title="Inicializando base de datos...")
    empty_fig = style_figure(empty_fig, "Aún no hay datos disponibles")

    try:
        df_trafico = pd.read_sql(query_trafico, engine)
        df_aire = pd.read_sql(query_aire, engine)
        df_clima = pd.read_sql(query_clima, engine)
    except Exception as e:
        print(f"Error al leer de la base de datos: {e}")
        return empty_fig, empty_fig, empty_fig, [], style_trafico, style_aire, style_clima

    if df_trafico.empty or df_aire.empty or df_clima.empty:
        return empty_fig, empty_fig, empty_fig, [], style_trafico, style_aire, style_clima

    # Calcular columna de nivel de congestión
    def classify_congestion(v):
        if v < 85:
            return 'Bajo'
        elif v < 115:
            return 'Medio'
        else:
            return 'Alto'
    
    df_trafico['nivel_congestion'] = df_trafico['vehiculos'].apply(classify_congestion)

    # Filtrar por zona seleccionada
    if not zonas_seleccionadas:
        df_trafico_f = pd.DataFrame(columns=df_trafico.columns)
        df_aire_f = pd.DataFrame(columns=df_aire.columns)
    else:
        if not isinstance(zonas_seleccionadas, list):
            zonas_seleccionadas = [zonas_seleccionadas]
        df_trafico_f = df_trafico[df_trafico['zona'].isin(zonas_seleccionadas)].copy()
        df_aire_f = df_aire[df_aire['zona'].isin(zonas_seleccionadas)].copy()

    # Filtrar por nivel de congestión
    if nivel_congestion != 'Todos':
        df_trafico_f = df_trafico_f[df_trafico_f['nivel_congestion'] == nivel_congestion].copy()

    df_clima_f = df_clima.copy()

    # Si no quedan datos para graficar tras los filtros
    if df_trafico_f.empty:
        fig_tiempo = style_figure(px.line(title="Sin datos para los filtros seleccionados"), "Tráfico a lo largo del tiempo")
        fig_aire = style_figure(px.scatter(title="Sin datos para los filtros seleccionados"), f"{metrica.upper()} vs Volumen de Vehículos")
        fig_clima = style_figure(px.scatter(title="Sin datos para los filtros seleccionados"), "Temperatura vs Volumen de Vehículos")
        
        # Valores KPI en 0
        kpis = [
            html.Div(className='kpi-card', children=[
                html.P("Promedio Vehículos", className='kpi-title'),
                html.P("0", className='kpi-value'),
                html.P("Sin datos", className='kpi-subtitle neutral')
            ]),
            html.Div(className='kpi-card', children=[
                html.P("Velocidad Promedio", className='kpi-title'),
                html.P("0 km/h", className='kpi-value'),
                html.P("Sin datos", className='kpi-subtitle neutral')
            ]),
            html.Div(className='kpi-card', children=[
                html.P(f"Promedio {metrica.upper()}", className='kpi-title'),
                html.P("0", className='kpi-value'),
                html.P("Sin datos", className='kpi-subtitle neutral')
            ]),
            html.Div(className='kpi-card', children=[
                html.P("Temperatura Promedio", className='kpi-title'),
                html.P("0 °C", className='kpi-value'),
                html.P("Sin datos", className='kpi-subtitle neutral')
            ])
        ]
        return fig_tiempo, fig_aire, fig_clima, kpis, style_trafico, style_aire, style_clima

    # Redondear y alinear timestamps para los joins (scatters)
    df_trafico_f['timestamp_trunc'] = df_trafico_f['timestamp'].dt.round('10s')
    df_aire_f['timestamp_trunc'] = df_aire_f['timestamp'].dt.round('10s')
    df_clima_f['timestamp_trunc'] = df_clima_f['timestamp'].dt.round('10s')

    df_merge_aire = pd.merge(df_trafico_f, df_aire_f, on=['timestamp_trunc', 'zona'])
    df_merge_clima = pd.merge(df_trafico_f, df_clima_f, on='timestamp_trunc')

    # 1. Gráfico temporal de tráfico (vehículos vs tiempo)
    fig_tiempo = px.line(df_trafico_f, x='timestamp', y='vehiculos', color='zona',
                         color_discrete_map={'Centro': '#60a5fa', 'Norte': '#34d399', 'Sur': '#fbbf24'},
                         labels={'timestamp': 'Tiempo', 'vehiculos': 'Volumen de Vehículos', 'zona': 'Zona'},
                         template="plotly_dark")
    fig_tiempo = style_figure(fig_tiempo, 'Tráfico a lo largo del tiempo')

    # 2. Scatter: Contaminación vs Tráfico
    if df_merge_aire.empty:
        fig_aire = style_figure(px.scatter(title="Alineando timestamps..."), f'{metrica.upper()} vs Volumen de Vehículos')
    else:
        fig_aire = px.scatter(df_merge_aire, x='vehiculos', y=metrica, color='zona',
                              color_discrete_map={'Centro': '#60a5fa', 'Norte': '#34d399', 'Sur': '#fbbf24'},
                              labels={'vehiculos': 'Volumen de Vehículos', metrica: metrica.upper(), 'zona': 'Zona'},
                              template="plotly_dark")
        fig_aire = style_figure(fig_aire, f'{metrica.upper()} vs Volumen de Vehículos')

    # 3. Scatter: Clima vs Tráfico
    if df_merge_clima.empty:
        fig_clima = style_figure(px.scatter(title="Alineando timestamps..."), 'Temperatura vs Volumen de Vehículos')
    else:
        fig_clima = px.scatter(df_merge_clima, x='temperatura', y='vehiculos', color='zona',
                               color_discrete_map={'Centro': '#60a5fa', 'Norte': '#34d399', 'Sur': '#fbbf24'},
                               labels={'temperatura': 'Temperatura (°C)', 'vehiculos': 'Volumen de Vehículos', 'zona': 'Zona'},
                               template="plotly_dark")
        fig_clima = style_figure(fig_clima, 'Temperatura vs Volumen de Vehículos')

    # Calcular Métricas KPI
    avg_vehiculos = df_trafico_f['vehiculos'].mean()
    avg_velocidad = df_trafico_f['velocidad_promedio'].mean()
    
    # Promedio de aire
    avg_aire = df_merge_aire[metrica].mean() if not df_merge_aire.empty else (df_aire_f[metrica].mean() if not df_aire_f.empty else 0)
    unit_str = "µg/m³" if metrica != 'o3' else "ppb"
    
    # Estado de calidad de aire
    if metrica == 'pm25':
        aire_estado = "Buena" if avg_aire < 12 else ("Aceptable" if avg_aire < 35 else "Preemergencia")
        aire_clase = "kpi-subtitle" if avg_aire < 35 else "kpi-subtitle negative"
    elif metrica == 'no2':
        aire_estado = "Buena" if avg_aire < 53 else "Alerta"
        aire_clase = "kpi-subtitle" if avg_aire < 53 else "kpi-subtitle negative"
    else:
        aire_estado = "Buena" if avg_aire < 70 else "Alerta"
        aire_clase = "kpi-subtitle" if avg_aire < 70 else "kpi-subtitle negative"

    avg_temp = df_clima_f['temperatura'].mean()

    # Construir tarjetas KPI
    kpis = [
        html.Div(className='kpi-card', children=[
            html.P("Vehículos Promedio", className='kpi-title'),
            html.P(f"{int(avg_vehiculos)}", className='kpi-value'),
            html.P(f"Zonas: {', '.join(zonas_seleccionadas) if zonas_seleccionadas else 'Ninguna'}", className='kpi-subtitle neutral')
        ]),
        html.Div(className='kpi-card', children=[
            html.P("Velocidad Promedio", className='kpi-title'),
            html.P(f"{avg_velocidad:.1f} km/h", className='kpi-value'),
            html.P("Flujo continuo" if avg_velocidad > 40 else "Congestión moderada", 
                   className=f"kpi-subtitle {'negative' if avg_velocidad <= 30 else 'neutral'} ")
        ]),
        html.Div(className='kpi-card', children=[
            html.P(f"Promedio {metrica.upper()}", className='kpi-title'),
            html.P(f"{avg_aire:.1f} {unit_str}", className='kpi-value'),
            html.P(f"Estado: {aire_estado}", className=aire_clase)
        ]),
        html.Div(className='kpi-card', children=[
            html.P("Temperatura Promedio", className='kpi-title'),
            html.P(f"{avg_temp:.1f} °C", className='kpi-value'),
            html.P("Santiago de Chile (API)", className='kpi-subtitle neutral')
        ])
    ]

    return fig_tiempo, fig_aire, fig_clima, kpis, style_trafico, style_aire, style_clima

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=8050)