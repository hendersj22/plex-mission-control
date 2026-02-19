from data.plex_client import get_plex_connection
from collections import Counter
import pandas as pd

def test_metadata():
    error_summary = Counter()
    success_count = 0
    
    try:
        plex = get_plex_connection()
        history = plex.history()
        print(f"🚀 Testing {len(history)} history entries with hierarchical fetching...\n")

        for entry in history:
            # 1. Check for valid ID (Prevents the 'ekey' error)
            key = getattr(entry, 'ratingKey', None)
            if not key:
                error_summary["Skipped: No RatingKey"] += 1
                continue

            try:
                # 2. Re-fetch the actual item
                item = plex.fetchItem(key)
                media_type = getattr(item, 'type', 'unknown')

                # 3. TV Show Logic: Traverse to Series level for genres
                if media_type == 'episode':
                    show = item.show()
                    genre_list = [g.tag for g in show.genres] if show.genres else []
                    display_name = f"{show.title} - {entry.title}"
                else:
                    genre_list = [g.tag for g in item.genres] if item.genres else []
                    display_name = entry.title

                # 4. Check Duration
                raw_duration = getattr(item, 'duration', 0)
                duration_min = (raw_duration / 60000) if raw_duration else 0

                # Log results
                if not genre_list:
                    error_summary["Success but Genre Empty"] += 1
                elif duration_min == 0:
                    error_summary["Success but Duration Zero"] += 1
                else:
                    success_count += 1
                    # Optional: Print the first few successes to verify
                    if success_count <= 5:
                        print(f"✅ FOUND: {display_name} | Genres: {genre_list} | Dur: {duration_min:.1f}m")

            except Exception as e:
                error_summary[f"Fetch Failed: {type(e).__name__}"] += 1
            
        print("\n" + "="*30)
        print("📊 FINAL VALIDATION SUMMARY")
        print("="*30)
        print(f"Total Entries:    {len(history)}")
        print(f"Perfect Matches:  {success_count}")
        print("-" * 30)
        for error, count in error_summary.items():
            print(f"  - {error}: {count}")
        print("="*30)

    except Exception as e:
        print(f"💥 Connection Error: {e}")

if __name__ == "__main__":
    test_metadata()