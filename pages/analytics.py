import dash
from dash import html, dcc, callback, Output, Input
import dash_bootstrap_components as dbc
import plotly.express as px
import pandas as pd
from datetime import timedelta
from data.plex_client import get_plex_connection

dash.register_page(__name__, path='/analytics')

def get_watch_history():
    plex = get_plex_connection()
    # Optimization: limit the history fetch to only what you actually display
    history = plex.history(maxresults=150)
    
    data = []
    for entry in history:
        try:
            # OPTIMIZATION: Only fetchItem if we are missing the Duration or Genre
            # Most Plex history entries for movies have the basics already
            item = entry 
            if not hasattr(entry, 'duration') or not hasattr(entry, 'genres'):
                item = plex.fetchItem(entry.ratingKey)

            media_type = getattr(item, 'type', 'unknown')
        
        except Exception:
            continue

        key = getattr(entry, 'ratingKey', None)

        if not key:
            continue

        try:
            item = plex.fetchItem(key)
            media_type = getattr(item, 'type', 'unknown')
            
            # Default to the entry title
            display_title = entry.title

            if media_type == 'episode':
                parent_show = item.show()
                # Prepend the Show Name to the Episode Name
                display_title = f"{parent_show.title}: {entry.title}"
                genre_list = [g.tag for g in parent_show.genres] if parent_show.genres else []
            else:
                genre_list = [g.tag for g in item.genres] if item.genres else []
            
            if not genre_list:
                genre_list = ['Uncategorized']

            raw_duration = getattr(item, 'duration', 0)
            duration_min = (raw_duration / 60000) if raw_duration else 0
            
            data.append({
                'Title': display_title, # Updated hierarchical title
                'Date': pd.to_datetime(entry.viewedAt).normalize(),
                'Hour': entry.viewedAt.hour,
                'Duration_Min': duration_min,
                'Genre_List': genre_list, 
                'Type': media_type
            })
            
        except Exception:
            continue
    
    return pd.DataFrame(data)

def layout():
    return dbc.Container([
        html.H1("ANALYTICS", className="mb-5"),
        
        # This Row shows up instantly
        dbc.Row([
            dbc.Col([
                dbc.Card([
                    dbc.CardBody([
                        html.H3("Recent Watches", className="movie-meta mb-3"),
                        # Loading spinner wraps the content that takes time
                        dcc.Loading(
                            html.Div(id='recent-watches-table'),
                            type="dot",
                            color="#FFFFFF"
                        )
                    ])
                ], className="card mb-4")
            ], width=12)
        ]),
        
        dbc.Row([
            dbc.Col([
                dbc.Card([
                    dbc.CardBody([
                        html.H3("Viewing Habits", className="movie-meta mb-3"),
                        dcc.Loading(
                            dcc.Graph(id='hourly-habit-chart'),
                            type="dot",
                            color="#FFFFFF"
                        )
                    ])
                ], className="card")
            ], width=12)
        ])
    ], fluid=True, className="px-5")

# Update the callback to trigger on PAGE LOAD automatically
@callback(
    [Output('recent-watches-table', 'children'),
     Output('hourly-habit-chart', 'figure')],
    Input('recent-watches-table', 'id') # Triggers as soon as the element exists
)
def update_charts(trigger):
    days_count = 30  # Fixed to last 30 days
    df = get_watch_history()
    
    # Calculate cutoff based on toggle selection
    cutoff_date = pd.Timestamp.now().normalize() - timedelta(days=days_count)
    filtered_df = df[df['Date'] >= cutoff_date]
    
    # 1. Recent Watches Table
    recent_watches = filtered_df.sort_values('Date', ascending=False).head(10)[['Title', 'Date']]
    recent_watches['Date'] = recent_watches['Date'].dt.strftime('%A %b %d, %Y')
    
    table_recent = dbc.Table.from_dataframe(
        recent_watches,
        striped=True, bordered=True, hover=True
    )
    
    # 2. Hourly Habit Logic
    hourly_stats = filtered_df.groupby('Hour').size().reset_index(name='Count')
    
    # Update for Dark Mode
    fig_bar = px.bar(
        hourly_stats,
        x='Hour',
        y='Count',
        title="Viewing Habits",
        template="plotly_dark", # Use Plotly's built-in dark template
        color_discrete_sequence=['#FFFFFF'] # Pure white bars for maximum pop
    )

    # Apply this logic to ALL your Plotly charts
    fig_bar.update_layout(
        template="plotly_dark",      # Use dark theme constants
        paper_bgcolor='rgba(0,0,0,0)', # Transparent outer area
        plot_bgcolor='rgba(0,0,0,0)',  # Transparent inner area
        font_color="#FFFFFF",         # Force labels to white
        xaxis=dict(gridcolor='#2A2A2A'), # Subtle dark grid
        yaxis=dict(gridcolor='#2A2A2A'),
        margin=dict(l=20, r=20, t=40, b=20)
    )
    
    return table_recent, fig_bar