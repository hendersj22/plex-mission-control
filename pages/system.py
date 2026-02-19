import dash
from dash import html, dcc
import dash_bootstrap_components as dbc
import plotly.graph_objects as go
import psutil
import shutil

dash.register_page(__name__, path='/system')

def get_disk_info(drive_letter):
    # shutil.disk_usage works perfectly with Windows "C:/" or "D:/" strings
    try:
        total, used, free = shutil.disk_usage(f"{drive_letter}:/")
        return {
            'total': total // (2**30),
            'used': used // (2**30),
            'free': free // (2**30),
            'percent': (used / total) * 100
        }
    except FileNotFoundError:
        return None

def create_gauge(drive_name, percent):
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=percent,
        title={'text': f"{drive_name} Usage (%)", 'font': {'size': 18}},
        number={'suffix': '%'},
        gauge={
            'axis': {'range': [None, 100]},
            'bar': {'color': "#4A4E69" if drive_name == 'D' else "#9A8C98"}, # D is Slate, C is Muted Rose
            'threshold': {
                'line': {'color': "red", 'width': 4},
                'thickness': 0.75,
                'value': 90
            }
        }
    ))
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
    return fig

def layout():
    # Data Science approach: Store drives in a list for easy iteration
    drives = ['C', 'D']
    drive_cards = []

    for d in drives:
        info = get_disk_info(d)
        if info:
            drive_cards.append(
                dbc.Col([
                    dbc.Card([
                        dbc.CardHeader(f"Local Disk ({d}:)"),
                        dbc.CardBody([
                            dcc.Graph(figure=create_gauge(d, info['percent']), config={'displayModeBar': False}),
                            html.P(f"Free: {info['free']} GB / {info['total']} GB", 
                                   className="text-center font-weight-bold")
                        ])
                    ], className="card p-4 shadow-sm mb-4")
                ], width=6)
            )

    return dbc.Container([
        html.H1("System Health", className="mt-4 mb-4"),
        
        # Row for Disk Gauges
        dbc.Row(drive_cards),
        
        # Row for Hardware Stats
        dbc.Row([
            dbc.Col([
                dbc.Card([
                    dbc.CardHeader("Resource Monitor"),
                    dbc.CardBody([
                        dbc.Row([
                            dbc.Col([
                                html.H5("CPU"),
                                html.P(f"{psutil.cpu_percent()}%", className="display-6")
                            ]),
                            dbc.Col([
                                html.H5("RAM"),
                                html.P(f"{psutil.virtual_memory().percent}%", className="display-6")
                            ])
                        ])
                    ])
                ], className="card p-4 shadow-sm")
            ], width=12)
        ])
    ], fluid=True)