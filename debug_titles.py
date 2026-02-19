from data.plex_client import get_plex_connection
from pages.library import get_library_data
import pandas as pd

def get_watch_history():
    plex = get_plex_connection()
    history = plex.history()
    
    data = []
    for entry in history:
        data.append({
            'Title': entry.title,
            'Date': pd.to_datetime(entry.viewedAt).normalize(),
            'Hour': entry.viewedAt.hour,
            'Duration_Min': 0,  # Not needed
            'Type': entry.type
        })
    
    return pd.DataFrame(data)

# Get data
history_df = get_watch_history()
library_df = get_library_data()

print("History titles (first 10):")
for title in history_df['Title'].head(10):
    print(f"  '{title}'")

print("\nLibrary titles (first 10):")
for title in library_df['Title'].head(10):
    print(f"  '{title}'")

print("\nLibrary genres (first 10):")
for _, row in library_df.head(10).iterrows():
    print(f"  '{row['Title']}': {row['Genre_List']}")

print(f"\nTotal history: {len(history_df)}, Total library: {len(library_df)}")

# Check matches
history_titles_lower = set(history_df['Title'].str.lower())
library_titles_lower = set(library_df['Title'].str.lower())
matches = history_titles_lower & library_titles_lower
print(f"\nMatching titles (case insensitive): {len(matches)}")
if matches:
    print("Sample matches:", list(matches)[:5])