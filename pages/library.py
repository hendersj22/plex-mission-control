import dash
from dash import html, dcc, callback, Output, Input
import dash_bootstrap_components as dbc
import plotly.express as px
import pandas as pd
from data.plex_client import get_plex_connection

dash.register_page(__name__, path='/library')

def get_library_data():
    plex = get_plex_connection()
    
    # 1. Fetch Movies
    movies = plex.library.section('Movies').all()
    
    # 2. Fetch TV Shows (Notice we fetch 'Shows' now, not 'Episodes')
    # This is more efficient and ensures we get the metadata tags
    try:
        tv_shows = plex.library.section('TV Shows').all()
    except:
        tv_shows = []
    
    movie_data = []

    # Process Movies
    for m in movies:
        genre_list = [g.tag for g in m.genres] if m.genres else ['Uncategorized']
        movie_data.append({
            'Title': m.title,
            'Genre': ", ".join(genre_list),
            'Genre_List': genre_list,
            'Year': m.year,
            'Added': m.addedAt,
            'Type': 'Movie'
        })

    # Process TV Shows
    for s in tv_shows:
        # Genres live here on the Show object
        genre_list = [g.tag for g in s.genres] if s.genres else ['Uncategorized']
        movie_data.append({
            'Title': s.title,
            'Genre': ", ".join(genre_list),
            'Genre_List': genre_list,
            'Year': s.year,
            'Added': s.addedAt,
            'Type': 'TV Show'
        })
        
    return pd.DataFrame(movie_data)

def layout():
    df = get_library_data()
    
    # Explode the list column for the chart (from our previous fix)
    chart_df = df.explode('Genre_List')
    genre_counts = chart_df['Genre_List'].value_counts().reset_index()
    genre_counts.columns = ['Genre', 'Count']
    
    # Inside your library chart generation logic
    fig = px.bar(
        genre_counts, 
        x='Genre', 
        y='Count',
        template="plotly_dark", # Switch to dark template
        color_discrete_sequence=['#FFFFFF'] # High-contrast white bars
    )

# Apply this logic to ALL your Plotly charts
    fig.update_layout(
        template="plotly_dark",      # Use dark theme constants
        paper_bgcolor='rgba(0,0,0,0)', # Transparent outer area
        plot_bgcolor='rgba(0,0,0,0)',  # Transparent inner area
        font_color="#FFFFFF",         # Force labels to white
        xaxis=dict(gridcolor='#2A2A2A'), # Subtle dark grid
        yaxis=dict(gridcolor='#2A2A2A'),
        margin=dict(l=20, r=20, t=40, b=20)
    )

    return dbc.Container([        
        dbc.Row([
            dbc.Col([
                dbc.Card([
                    dbc.CardBody([
                        dcc.Graph(id='genre-bar-chart', figure=fig)
                    ])
                ], className="card p-4 shadow-sm")
            ], width=12)
        ]),
        
        dbc.Row([
            dbc.Col([
                dbc.Card([
                    dbc.CardBody([
                        html.H3("Recent Additions"),
                        dbc.Table.from_dataframe(
                            df.sort_values('Added', ascending=False).head(5)[['Title', 'Genre', 'Year']],
                            striped=True, bordered=True, hover=True
                        )
                    ])
                ], className="card p-4 shadow-sm mt-5")
            ], width=12)
        ])
    ], fluid=True)