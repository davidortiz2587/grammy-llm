import csv
import time
import spotipy
from spotipy.oauth2 import SpotifyClientCredentials
import requests
import os

# ----------------------------
# Spotipy Authentication
# ----------------------------
sp = spotipy.Spotify(
    auth_manager=SpotifyClientCredentials()
)

# ----------------------------
# Last.fm API Setup
# ----------------------------
LASTFM_API_KEY = os.environ.get("LASTFM_API_KEY", "YOUR_LASTFM_API_KEY")
LASTFM_API_URL = "http://ws.audioscrobbler.com/2.0/"

# ----------------------------
# Helper: get Last.fm play count
# ----------------------------
def get_lastfm_plays(title, artist):
    if not title or not artist:
        return None
    
    # Try exact match first
    params = {
        "method": "track.getInfo",
        "api_key": LASTFM_API_KEY,
        "artist": artist,
        "track": title,
        "format": "json",
        "autocorrect": 1  # Enable Last.fm's autocorrect feature
    }
    
    try:
        response = requests.get(LASTFM_API_URL, params=params, timeout=10)
        data = response.json()
        
        if "track" in data:
            playcount = data["track"].get("playcount")
            listeners = data["track"].get("listeners")
            
            if playcount and listeners:
                print(f"  ✓ Last.fm: {int(playcount):,} plays, {int(listeners):,} listeners")
            elif playcount:
                print(f"  ✓ Last.fm: {int(playcount):,} plays")
            else:
                print("  → Last.fm: track found but no playcount")
                
            return int(playcount) if playcount else None
        
        # If no exact match, try searching
        search_params = {
            "method": "track.search",
            "api_key": LASTFM_API_KEY,
            "track": f"{artist} {title}",
            "format": "json",
            "limit": 1
        }
        
        search_response = requests.get(LASTFM_API_URL, params=search_params, timeout=10)
        search_data = search_response.json()
        
        if "results" in search_data and "trackmatches" in search_data["results"]:
            tracks = search_data["results"]["trackmatches"].get("track", [])
            if tracks:
                # Get the first result's info
                first_track = tracks[0] if isinstance(tracks, list) else tracks
                return get_lastfm_plays(first_track["name"], first_track["artist"])
        
        print(f"  → Last.fm: not found")
        return None
    except requests.exceptions.Timeout:
        print(f"  ✗ Last.fm timeout")
        return None
    except Exception as e:
        print(f"  ✗ Last.fm error: {e}")
        return None

# ----------------------------
# Helper: search Spotify track
# ----------------------------
def search_track(title, artist):
    if not title:
        return None
    
    query = f"track:{title} artist:{artist}" if artist else f"track:{title}"
    try:
        results = sp.search(q=query, type="track", limit=1)
        tracks = results.get("tracks", {}).get("items", [])
        return tracks[0] if tracks else None
    except Exception as e:
        print(f"  ✗ Search error: {e}")
        return None

# ------------------------------------------------------------
# Helper: get artist info with error handling
# ------------------------------------------------------------
def get_artist_info(artist_id):
    try:
        return sp.artist(artist_id)
    except Exception as e:
        print(f"  ✗ Artist info error: {e}")
        return None

# -------------------------------------------------------------
# Main: read existing CSV and enrich output
# -------------------------------------------------------------
input_csv = "grammy_song_of_year.csv"
output_csv = "spotify_enriched_songs.csv"

with open(input_csv, "r", newline="", encoding="utf-8") as infile, \
     open(output_csv, "w", newline="", encoding="utf-8") as outfile:

    reader = csv.DictReader(infile)
    fieldnames = reader.fieldnames + [
        "spotify_popularity",
        "release_date",
        "duration_ms",
        "album_name",
        "artist_followers",
        "lastfm_plays",
    ]

    writer = csv.DictWriter(outfile, fieldnames=fieldnames)
    writer.writeheader()

    count = 0
    found_on_spotify = 0
    
    for row in reader:
        count += 1
        title = row["song"]
        artist = row["artist"]

        print(f"[{count}] {title} — {artist}")

        track = search_track(title, artist)
        if track is None:
            print("  → Not found on Spotify")
            writer.writerow(row)
            continue

        found_on_spotify += 1
        artist_id = track["artists"][0]["id"]
        album = track["album"]

        # Add only the requested fields
        row.update({
            "spotify_popularity": track["popularity"],
            "release_date": album["release_date"],
            "duration_ms": track["duration_ms"],
            "album_name": album["name"],
        })

        # Try to get artist info
        artist_data = get_artist_info(artist_id)
        if artist_data:
            row["artist_followers"] = artist_data["followers"]["total"]

        # Get Last.fm play count
        lastfm_plays = get_lastfm_plays(title, artist)
        if lastfm_plays is not None:
            row["lastfm_plays"] = lastfm_plays
        else:
            row["lastfm_plays"] = ""

        writer.writerow(row)

        # Avoid rate limits
        time.sleep(0.2)

print(f"\n{'='*50}")
print(f"Enrichment complete!")
print(f"Total songs processed: {count}")
print(f"Found on Spotify: {found_on_spotify}")
print(f"Saved → {output_csv}")