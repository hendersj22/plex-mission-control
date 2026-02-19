import dash
from dash import html, dcc, callback, Output, Input
import dash_bootstrap_components as dbc
from data.recommender import get_recommendations # type: ignore
# Assuming you've combined your library/history fetching into one helper
from pages.analytics import get_watch_history
from pages.library import get_library_data 

dash.register_page(__name__, path='/recommendations')

def layout():
    return dbc.Container([
        html.H1("Bluey's Corner", className="mt-4 mb-2"),
        html.P("AI-driven suggestions based on Bluey's thoughts.", className="mb-4"),
        
        dbc.Button("Generate New Suggestions", id="regen-btn", color="primary", className="mb-4"),
        
        dcc.Loading(
            html.Div(id="recommendation-cards-container"),
            type="dot"
        )
    ], fluid=True)

@callback(
    Output("recommendation-cards-container", "children"),
    Input("regen-btn", "n_clicks")
)
def update_recs(n_clicks):
    history_df = get_watch_history()
    library_df = get_library_data()
    
    # get_recommendations returns (recs_df, genre_counts_dict, matched_count)
    recs, genre_counts, matched = get_recommendations(history_df, library_df)
    
    # 1. Format Detailed Genre String
    # Creates a list: ["Drama: 45", "Thriller: 12", ...]
    genre_details = [f"{k}: {v}" for k, v in genre_counts.items()]
    genre_summary = " | ".join(genre_details[:5]) # Show top 5 genres
    
    # 2. Basic Stats
    num_history = len(history_df)
    num_library = len(library_df)
    top_genres = list(genre_counts.keys())[:3]
    watched_titles = history_df['Title'].unique() if not history_df.empty else []
    
    if top_genres:
        unwatched_in_genres = library_df[
            (library_df['Genre_List'].apply(lambda x: any(g in x for g in top_genres))) &
            (~library_df['Title'].isin(watched_titles))
        ]
        num_unwatched_in_genres = len(unwatched_in_genres)
    else:
        num_unwatched_in_genres = 0
    
    # 3. Construct Debug Text
    debug_content = html.Div([
        html.Strong("Bluey's Tips: "),
        html.Span(f"Total History: {num_history}  •  Library: {num_library}  •  Eligible Unwatched: {num_unwatched_in_genres}"),
        html.Br(),
        html.Small(f"Genre Distribution: {genre_summary}", className="text-muted")
    ])
    
    if recs.empty:
        return html.Div([
            dbc.Alert(debug_content, color="info", className="mt-3"),
            html.P("No suggestions found. Try watching more of your sci-fi collection to train the model!", 
                   className="text-center mt-5 text-muted")
        ])
    
    cards = []
    for _, row in recs.iterrows():
        # Define the card
        card = dbc.Card([
            dbc.CardBody([
                dbc.Row([
                    # Column 1: Metadata
                    dbc.Col([
                        html.Div(f"{row['Year']} • {row['Genre']}", className="movie-meta"),
                        html.H5(row['Title'], className="movie-title-minimal"),
                        dbc.Button("View on Plex", color="link", className="p-0 small text-decoration-none mt-2")
                    ], width=4),
                    
                    # Column 2: The Hairline Separator and Reason
                    dbc.Col([
                        html.P(row['Reason'], className="mb-0") # Removed 'small' for better readability
                    ], width=8, className="hairline-separator d-flex align-items-center")
                ])
            ])
        ], className="mb-4 card-glass") # Added card-glass for specific CSS targeting
        
        # THIS IS THE MISSING STEP: Append the card to the list
        cards.append(dbc.Col(card, width=12))
    
    return html.Div([
        dbc.Alert(debug_content, color="secondary", className="mb-5 small py-3 border-0"),
        dbc.Row(cards)
    ])