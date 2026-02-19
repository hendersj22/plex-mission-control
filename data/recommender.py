import os
import random
import pandas as pd
from google import genai
from google.genai import types
from pydantic import BaseModel, Field # Standard for structured output
from diskcache import Cache
from datetime import datetime, timedelta

# 1. Define the Schema
class MovieRecommendation(BaseModel):
    title: str = Field(description="The exact title of the movie.")
    reason: str = Field(description="A punchy, unique 1-sentence recommendation.")

# Initialize caches
reason_library = Cache(".smeagol_library") 
recent_seen = Cache(".smeagol_recent")     

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
MODEL_ID = "gemini-3-flash-preview"

def get_recommendations(watch_history_df, library_df):
    start_total = datetime.now()
    print(f"\n[{start_total.strftime('%H:%M:%S')}] Structured Logic Start...")

    # --- STEP 1: Taste Profiling ---
    clean_history = watch_history_df.explode('Genre_List')
    clean_history = clean_history[clean_history['Genre_List'] != 'Uncategorized']
    genre_counts = clean_history['Genre_List'].value_counts().to_dict()
    top_genres = list(genre_counts.keys())[:3]
    print(f"Top Genres: {top_genres}")
    
    # --- STEP 2: Filter Matches ---
    watched_titles = watch_history_df['Title'].unique()
    print(f"Watched: {len(watched_titles)} titles")
    
    matches = library_df[
        (library_df['Genre_List'].apply(lambda x: any(g in x for g in top_genres))) &
        (~library_df['Title'].isin(watched_titles))
    ]
    print(f"Unwatched genre matches: {len(matches)}")
    
    if len(matches) == 0:
        print("No unwatched matches found!")
        return pd.DataFrame(), genre_counts, 0
    
    recs = matches.sample(min(3, len(matches)))
    print(f"Selected {len(recs)} for processing\n")
    
    final_recs = []
    titles_to_ask = []
    
    # --- STEP 3: Cache/Cycle Check ---
    for _, row in recs.iterrows():
        title = row['Title']
        all_reasons = reason_library.get(title, [])
        last_seen = recent_seen.get(title)
        
        fresh_options = []
        if last_seen and (datetime.now() - last_seen < timedelta(hours=48)):
            fresh_options = [r for r in all_reasons if len(all_reasons) > 1] 
        else:
            fresh_options = all_reasons

        if fresh_options:
            reason = random.choice(fresh_options)
            print(f"Cache Hit (Cycling): {title}")
            recent_seen.set(title, datetime.now()) 
            final_recs.append({**row.to_dict(), 'Reason': reason})
        else:
            print(f"API Required: {title}")
            titles_to_ask.append(row)

    # --- STEP 4: Structured Batch Generation ---
    if titles_to_ask:
        movie_str = ", ".join([m['Title'] for m in titles_to_ask])
        print(f"[{datetime.now().strftime('%H:%M:%S')}] 📋 Batch titles: {movie_str}")
        prompt = (f"Joshua loves {', '.join(top_genres)}. "
                  f"Generate a recommendation for each of these movies: {movie_str}")
        
        try:
            print(f"[{datetime.now().strftime('%H:%M:%S')}] 🤖 Calling Gemini API...")
            
            # Configure Structured Output
            config = types.GenerateContentConfig(
                response_mime_type="application/json",
                response_schema=list[MovieRecommendation], # Forces a list of objects
                thinking_config=types.ThinkingConfig(thinking_level="minimal")
            )
            
            response = client.models.generate_content(
                model=MODEL_ID, 
                contents=prompt,
                config=config
            )
            
            # response.parsed gives us a list of MovieRecommendation objects
            new_recs = response.parsed
            print(f"API Success! Got {len(new_recs)} responses")
            
            # Map the parsed objects back to our titles
            for i, m in enumerate(titles_to_ask):
                # Safely find the reason matching the current title from the JSON
                reason = "Great choice for your library!"
                if i < len(new_recs):
                    reason = new_recs[i].reason

                # Update Library
                current_list = reason_library.get(m['Title'], [])
                current_list.append(reason)
                reason_library.set(m['Title'], current_list)
                print(f"💾 Stored reason for: {m['Title']}")
                
                recent_seen.set(m['Title'], datetime.now())
                final_recs.append({**m.to_dict(), 'Reason': reason})
                
        except Exception as e:
            print(f"API Error: {str(e)[:100]}...")  # Print first 100 chars of error
            print(f"Attempting fallback strategy...\n")
            
            # --- FALLBACK: Use Cache or Default Reason ---
            for m in titles_to_ask:
                title = m['Title']
                
                # Try to get any cached reason for this title
                cached_reasons = reason_library.get(title, [])
                
                if cached_reasons:
                    reason = random.choice(cached_reasons)
                    print(f"Cache Fallback: {title}")
                else:
                    # Generate a generic fallback reason
                    reason = f"Matches your interest in {', '.join(top_genres)}. Worth a watch!"
                    print(f" Fallback Default: {title}")
                    
                    # Store this fallback for future use
                    reason_library.set(title, [reason])
                
                recent_seen.set(title, datetime.now())
                final_recs.append({**m.to_dict(), 'Reason': reason})
    else:
        print(f"ℹAll {len(final_recs)} recommendations from cache")

    print(f"\nDone! Generated {len(final_recs)} recommendations in {(datetime.now() - start_total).total_seconds():.2f}s\n")
    return pd.DataFrame(final_recs), genre_counts, len(matches)