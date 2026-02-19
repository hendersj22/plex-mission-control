import pandas as pd
from data.plex_client import get_plex_connection

def get_watch_history():
    plex = get_plex_connection()
    history = plex.history()
    data = []

    for entry in history:
        key = getattr(entry, 'ratingKey', None)
        if not key:
            continue

        try:
            item = plex.fetchItem(key)
            # Hierarchical Genre Fetching
            if item.type == 'episode':
                show = item.show()
                genre_list = [g.tag for g in show.genres] if show.genres else []
            else:
                genre_list = [g.tag for g in item.genres] if item.genres else []
            
            # Use Episode title but Show genre
            duration_min = (item.duration / 60000) if hasattr(item, 'duration') else 0
            
            data.append({
                'Title': entry.title,
                'Date': pd.to_datetime(entry.viewedAt).normalize(),
                'Hour': entry.viewedAt.hour,
                'Duration_Min': duration_min,
                'Genre_List': genre_list if genre_list else ['Uncategorized'],
                'Type': item.type
            })
        except:
            continue
            
    return pd.DataFrame(data)