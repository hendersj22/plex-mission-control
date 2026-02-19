# Import from the data folder, NOT the pages folder
from data.plex_data import get_watch_history
from data.recommender import get_recommendations
# Update library.py to also move its fetching logic to data/ if needed, 
# but for now, let's just test history.

def audit_pipeline():
    print("🔍 Auditing Genre Pipeline...")
    df = get_watch_history()
    
    if df.empty:
        print("❌ History is empty.")
        return

    # Count actual genre tags vs Uncategorized
    genres_exploded = df.explode('Genre_List')
    counts = genres_exploded['Genre_List'].value_counts()
    
    print(f"Total Entries: {len(df)}")
    print("\n--- Genre Distribution ---")
    print(counts)
    
    if "Uncategorized" in counts and counts["Uncategorized"] > (len(df) * 0.5):
        print("\n⚠️ WARNING: More than 50% of items are Uncategorized.")
        print("This usually means item.show().genres is failing.")

if __name__ == "__main__":
    audit_pipeline()