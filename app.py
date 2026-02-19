import os
import dash
from flask import send_from_directory
from dash import Dash, html, dcc, Input, Output, State
import dash_bootstrap_components as dbc
from flask_caching import Cache
from waitress import serve

# Define the absolute path to your assets
KOMETA_ASSETS_PATH = r"C:\Users\Owner\scripts\Kometa\config\assets"

app = Dash(
    __name__, 
    use_pages=True, 
    external_stylesheets=[dbc.themes.BOOTSTRAP], 
    suppress_callback_exceptions=True,
    meta_tags=[
        {"name": "viewport", "content": "width=device-width, initial-scale=1"}
    ]
)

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
            # Brand
            dbc.NavbarBrand("SMEAGOL", href="/", className="navbar-brand"),
            
            # Toggler (The Hamburger Button)
            dbc.NavbarToggler(id="navbar-toggler", n_clicks=0),
            
            # Collapse (The hidden menu container)
            dbc.Collapse(
                dbc.Nav([
                    dbc.NavLink("Titles", href="/", className="nav-link-studio"),
                    dbc.NavLink("Library Analytics", href="/library", className="nav-link-studio"),
                    dbc.NavLink("Watch History", href="/analytics", className="nav-link-studio"),
                    dbc.NavLink("Recommendations", href="/recommendations", className="nav-link-studio"),
                    dbc.NavLink("Archives", href="/archives", className="nav-link-studio"),
                    dbc.NavLink("Storage", href="/system", className="nav-link-studio"),
                ], 
                # ADDED FLEX CLASSES: Forces horizontal on desktop, vertical on mobile
                className="ms-auto flex-column flex-lg-row", 
                navbar=True),
                
                id="navbar-collapse",
                is_open=False,
                navbar=True,
            ),
        ], fluid=True),
        dark=True,       # Forces the hamburger icon to be white/light
        color="dark",    # Tells Bootstrap to use dark-mode styling
        sticky="top",
        expand="lg", 
        className="navbar-studio mb-5"
    ),
    dash.page_container
], fluid=True)

# Callback to toggle navbar collapse on mobile
@app.callback(
    Output("navbar-collapse", "is_open"),
    [Input("navbar-toggler", "n_clicks")],
    [State("navbar-collapse", "is_open")],
)
def toggle_navbar_collapse(n_clicks, is_open):
    if n_clicks:
        return not is_open
    return is_open

if __name__ == "__main__":
    from waitress import serve
    # Adding threads=4 allows it to process multiple requests at once
    serve(app.server, host='127.0.0.1', port=8050, threads=4)