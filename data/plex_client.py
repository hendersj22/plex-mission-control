import os
from plexapi.server import PlexServer
from dotenv import load_dotenv

load_dotenv()

def get_plex_connection():
    baseurl = os.getenv('PLEX_URL')
    token = os.getenv('PLEX_TOKEN')
    return PlexServer(baseurl, token)

def get_library_stats():
    plex = get_plex_connection()
    # Logic to return DataFrames for your Plotly charts
    pass