import yfinance as yf
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
from dash import Dash, dcc, html, Input, Output

# === Cargar lista de tickers desde archivo CSV local ===
sp500_table = pd.read_csv("sp500_tickers.csv")
sp500_tickers = sp500_table["Symbol"].tolist()
sp500_names = sp500_table["Security"].tolist()

# Crear lista de opciones para el dropdown
tickers_list = [{"label": f"{name} ({symbol})", "value": symbol}
                for symbol, name in zip(sp500_tickers, sp500_names)]

# Agregar manualmente algunos extra
tickers_list.extend([
    {"label": "Nubank (NU)", "value": "NU"},
    {"label": "YPF (YPFD.BA)", "value": "YPFD.BA"},
    {"label": "Banco Macro (BMA)", "value": "BMA"},
    {"label": "Bitcoin (BTC-USD)", "value": "BTC-USD"},
    {"label": "Ethereum (ETH-USD)", "value": "ETH-USD"},
])

# Crear la app
app = Dash(__name__)

# Layout
app.layout = html.Div([
    html.H1("📊 Tablero de Acciones"),

    html.Div([
        html.Label("Buscar empresa / ticker:"),
        dcc.Dropdown(
            id="ticker-dropdown",
            options=tickers_list,
            value="AAPL",
            searchable=True,
            placeholder="Escribí el nombre o ticker..."
        ),

        html.Label("Tipo de gráfico:"),
        dcc.Dropdown(
            id="chart-type",
            options=[
                {"label": "Línea", "value": "line"},
                {"label": "Velas", "value": "candlestick"}
            ],
            value="line",
            clearable=False
        )
    ], style={"marginBottom": "20px"}),

    dcc.Graph(id="stock-graph")
])

# Callback que actualiza al cambiar ticker o tipo de gráfico
@app.callback(
    Output("stock-graph", "figure"),
    Input("ticker-dropdown", "value"),
    Input("chart-type", "value")
)
def update_graph(ticker, chart_type):
    try:
        df = yf.download(ticker, period="6mo", interval="1d", auto_adjust=True)

        if df.empty:
            return go.Figure().update_layout(title=f"⚠️ No se encontraron datos para '{ticker}'")

        if chart_type == "line":
            fig = px.line(df, x=df.index, y="Close", title=f"{ticker} (Línea)")
        else:
            fig = go.Figure(data=[go.Candlestick(
                x=df.index,
                open=df["Open"],
                high=df["High"],
                low=df["Low"],
                close=df["Close"]
            )])
            fig.update_layout(title=f"{ticker} (Velas)", xaxis_rangeslider_visible=False)

        return fig

    except Exception as e:
        return go.Figure().update_layout(title=f"❌ Error: {str(e)}")


if __name__ == "__main__":
    app.run(debug=True)