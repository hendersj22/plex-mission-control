import os
import dash
from flask import send_from_directory
from dash import Dash, html, dcc
import dash_bootstrap_components as dbc
from flask_caching import Cache
from waitress import serve

# Define the absolute path to your assets
KOMETA_ASSETS_PATH = r"C:\Users\Owner\scripts\Kometa\config\assets"

# Initialize the app with a clean theme (Bootstrap LUX or Slate fits Industrial)
app = Dash(__name__, use_pages=True, external_stylesheets=[dbc.themes.BOOTSTRAP], suppress_callback_exceptions=True)

# Configure the cache (using simple in-memory storage)
cache = Cache(app.server, config={
    'CACHE_TYPE': 'SimpleCache',
    'CACHE_DEFAULT_TIMEOUT': (3600*12) # 12 hours
})

# Create a custom route to serve the posters
@app.server.route('/posters/<path:path>')
def serve_poster(path):
    return send_from_directory(KOMETA_ASSETS_PATH, path)

app.layout = dbc.Container([
    dbc.Navbar(
        dbc.Container([
            # 1. Brand on the Left
            dbc.NavbarBrand("SMEAGOL", href="/", className="navbar-brand"),
            
            # 2. Links on the Right
            dbc.Nav([
                dbc.NavLink("Titles", href="/", className="nav-link-studio"),
                dbc.NavLink("Library Analytics", href="/library", className="nav-link-studio"),
                dbc.NavLink("Watch History", href="/analytics", className="nav-link-studio"),
                dbc.NavLink("Recommendations", href="/recommendations", className="nav-link-studio"),
                dbc.NavLink("Archives", href="/archives", className="nav-link-studio"),
                dbc.NavLink("Storage", href="/system", className="nav-link-studio"),
                
            ], className="ms-auto", navbar=True), # ms-auto anchors to the right
        ], fluid=True, className="justify-content-between"), # Flexbox edge-to-edge
        sticky="top",
        className="navbar-studio mb-5"
    ),
    dash.page_container
], fluid=True)

if __name__ == "__main__":
    from waitress import serve
    # Adding threads=4 allows it to process multiple requests at once
    serve(app.server, host='127.0.0.1', port=8050, threads=4)