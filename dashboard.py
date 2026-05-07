import pandas as pd
import dash
from dash import dcc
from dash import html
import plotly.express as px # CORRECTED: Import Plotly Express with the standard alias 'px'
import os

# --- Configuration ---
OUTPUT_FILENAME = 'crypto_prices_log.csv' 

# Load the data
try:
    df = pd.read_csv(OUTPUT_FILENAME)
except FileNotFoundError:
    print(f"Error: The data file '{OUTPUT_FILENAME}' was not found.")
    print("Please ensure your scraping script (crpt.py) has run successfully.")
    exit()

# --- Data Cleaning and Filtering ---

# Filter for the latest scrape (assumes the last 10 rows are the most recent)
df_latest = df.tail(10).copy()

# Prepare Price and Market Cap for numeric plotting
df_latest['Price_Cleaned'] = df_latest['Price'].astype(str).str.replace('$', '', regex=False).str.replace(',', '', regex=False).astype(float)
df_latest['Market_Cap_Cleaned'] = df_latest['Market_Cap'].astype(str).str.replace('$', '', regex=False).str.replace(',', '', regex=False)

# --- Dash App Setup ---

# Initialize the Dash application
app = dash.Dash(__name__)

# Create the visualization figure (Bar Chart: Market Cap vs. Coin)
fig = px.bar( 
    df_latest, 
    x='Name', 
    y='Market_Cap_Cleaned', 
    title='Top 10 Cryptocurrencies Market Capitalization',
    labels={'Market_Cap_Cleaned': 'Market Cap (USD)'},
    color='Market_Cap_Cleaned', # Color by market cap for a nice gradient
    color_continuous_scale='Blues', # Blue color scale
    hover_data=['Symbol', 'Price', '24h_Change']
)

# Update figure layout for dark theme
fig.update_layout(
    template='plotly_dark',
    plot_bgcolor='rgba(0,0,0,0)',
    paper_bgcolor='rgba(0,0,0,0)',
    font_color='#e0e6ed',
    title_font_size=24,
    title_x=0.5,
    margin=dict(l=40, r=40, t=80, b=40),
)


# Define the layout of the dashboard
app.layout = html.Div(
    style={
        'backgroundColor': '#0a0e14',
        'color': '#e0e6ed',
        'minHeight': '100vh',
        'padding': '40px',
        'fontFamily': '"Inter", -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif'
    },
    children=[
        html.H1(
            children='Cryptocurrency Price Tracker Dashboard', 
            style={
                'textAlign': 'center', 
                'color': '#3498db',
                'marginBottom': '10px',
                'fontWeight': '700',
                'letterSpacing': '-0.5px'
            }
        ),
        html.Div(
            children=f'Last Scraped At: {df_latest["Timestamp"].iloc[-1]}', 
            style={
                'textAlign': 'center', 
                'marginBottom': '40px',
                'color': '#8892b0',
                'fontSize': '1.1rem'
            }
        ),
        html.Div(
            style={
                'backgroundColor': '#11171f',
                'borderRadius': '12px',
                'padding': '20px',
                'boxShadow': '0 10px 30px rgba(0,0,0,0.5)',
                'border': '1px solid #1e293b'
            },
            children=[
                dcc.Graph(
                    id='market-cap-graph',
                    figure=fig,
                    config={'displayModeBar': False}
                )
            ]
        )
    ]
)

# --- Run the App (Using the updated app.run() command) ---

if __name__ == '__main__':
    print("\nStarting Dash Server...")
    print("Dashboard is ready! Open your web browser and go to: http://127.0.0.1:8050/")
    
    # CORRECTED: Use app.run() instead of the obsolete app.run_server()
    # Adding host='0.0.0.0' to ensure the server listens correctly
    app.run(host='0.0.0.0', port=8050, debug=True)