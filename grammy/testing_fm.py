import requests
import os

# ----------------------------
# Last.fm API Setup
# ----------------------------
LASTFM_API_KEY = os.environ.get("LASTFM_API_KEY", "YOUR_LASTFM_API_KEY")
LASTFM_API_URL = "http://ws.audioscrobbler.com/2.0/"

# ----------------------------
# Test with a specific song
# ----------------------------
artist = "The Beatles"
track = "Hey Jude"

print(f"Searching Last.fm for:")
print(f"  Artist: {artist}")
print(f"  Track: {track}")
print("-" * 50)

params = {
    "method": "track.getInfo",
    "api_key": LASTFM_API_KEY,
    "artist": artist,
    "track": track,
    "format": "json",
    "autocorrect": 1
}

try:
    response = requests.get(LASTFM_API_URL, params=params, timeout=10)
    print(f"Status Code: {response.status_code}")
    
    data = response.json()
    
    # Print the full response for debugging
    print(f"\nFull Response:")
    print(data)
    print("-" * 50)
    
    if "track" in data:
        track_info = data["track"]
        playcount = track_info.get("playcount")
        listeners = track_info.get("listeners")
        track_name = track_info.get("name")
        artist_name = track_info.get("artist", {}).get("name") if isinstance(track_info.get("artist"), dict) else track_info.get("artist")
        
        print(f"\n✓ SUCCESS!")
        print(f"  Track: {track_name}")
        print(f"  Artist: {artist_name}")
        print(f"  Total Plays: {int(playcount):,}" if playcount else "  Total Plays: N/A")
        print(f"  Listeners: {int(listeners):,}" if listeners else "  Listeners: N/A")
    elif "error" in data:
        print(f"\n✗ ERROR from Last.fm API:")
        print(f"  Error code: {data.get('error')}")
        print(f"  Message: {data.get('message')}")
    else:
        print(f"\n✗ Track not found on Last.fm")
        
except requests.exceptions.Timeout:
    print("\n✗ Request timed out")
except Exception as e:
    print(f"\n✗ Error: {e}")