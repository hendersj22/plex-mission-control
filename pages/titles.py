import os
import dash
from dash import html
import dash_bootstrap_components as dbc

dash.register_page(__name__, path='/')

KOMETA_ASSETS_PATH = r"C:\Users\Owner\scripts\Kometa\config\assets"

def layout():
    media_cards = []
    
    if os.path.exists(KOMETA_ASSETS_PATH):
        folders = sorted([f for f in os.listdir(KOMETA_ASSETS_PATH) if os.path.isdir(os.path.join(KOMETA_ASSETS_PATH, f))])
        
        for folder in folders:
            poster_path = f"/posters/{folder}/poster.jpg"
            
            # The structure for the hover effect
            card = dbc.Col([
                # Inside your loop
                html.Div([
                    # 1. The Image
                    html.Img(src=poster_path, className="poster-img-fixed"),
                    
                    # 2. The Container that fades in
                    html.Div([
                        html.P(folder.replace(".", " "), className="poster-title-text"),
                    ], className="poster-title-container") # Matches the CSS above
                    
                ], className="poster-container-fixed")
            ], xs=6, sm=4, md=3, lg=2, className="mb-4")
            
            media_cards.append(card)

    return dbc.Container([
        html.H1("COLLECTION", className="mb-5 text-center"),
        dbc.Row(media_cards, className="g-4")
    ], fluid=True, className="px-5")