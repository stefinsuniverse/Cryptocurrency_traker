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
    labels={'Market_Cap_Cleaned': 'Market Cap'},
    color='24h_Change', 
    hover_data=['Symbol', 'Price', '24h_Change']
)

# Define the layout of the dashboard
app.layout = html.Div(children=[
    html.H1(children='Cryptocurrency Price Tracker Dashboard', style={'textAlign': 'center'}),
    html.Div(children=f'Data Scraped At: {df_latest["Timestamp"].iloc[-1]}', style={'textAlign': 'center', 'marginBottom': '20px'}),
    dcc.Graph(
        id='market-cap-graph',
        figure=fig
    )
])

# --- Run the App (Using the updated app.run() command) ---

if __name__ == '__main__':
    print("\nStarting Dash Server...")
    print("Dashboard is ready! Open your web browser and go to: http://127.0.0.1:8050/")
    
    # CORRECTED: Use app.run() instead of the obsolete app.run_server()
    # Adding host='0.0.0.0' to ensure the server listens correctly
    app.run(host='0.0.0.0', port=8050, debug=True)