"""
Grammy Song of the Year Predictor
Complete script to predict the 2026 Grammy winner using Gemini AI
"""

import pandas as pd
import google.generativeai as genai
import os

# ============================================================================
# CONFIGURATION
# ============================================================================

MY_GOOGLE_API_KEY = os.environ.get("MY_GOOGLE_API_KEY", "GOOGLE_API_KEY")
CSV_FILE_PATH = "spotify_enriched_songs.csv"
PREDICTION_YEAR = 2026

# ============================================================================
# SETUP
# ============================================================================

genai.configure(api_key=MY_GOOGLE_API_KEY)
model = genai.GenerativeModel('gemini-2.5-flash')

# ============================================================================
# LOAD AND ANALYZE DATA
# ============================================================================

print("Loading Grammy data...")
df = pd.read_csv(CSV_FILE_PATH)

# Separate winners and current year nominees
winners = df[df['winner'] == 1]
nominees_current_year = df[df['year'] == PREDICTION_YEAR]

print(f"Loaded {len(df)} total nominations")
print(f"Found {len(winners)} historical winners")
print(f"Found {len(nominees_current_year)} nominees for {PREDICTION_YEAR}")

# Calculate statistics for winners
winner_stats = {
    'avg_popularity': winners['popularity'].mean(),
    'median_popularity': winners['popularity'].median(),
    'avg_duration': winners['duration_ms'].mean(),
    'avg_followers': winners['artist_followers'].mean(),
    'min_year': winners['year'].min(),
    'max_year': winners['year'].max(),
}

print("\n" + "="*70)
print("HISTORICAL WINNER STATISTICS")
print("="*70)
print(f"Average Popularity: {winner_stats['avg_popularity']:.1f}")
print(f"Median Popularity: {winner_stats['median_popularity']:.1f}")
print(f"Average Duration: {winner_stats['avg_duration']/1000:.1f} seconds")
print(f"Average Artist Followers: {winner_stats['avg_followers']:,.0f}")
print(f"Years analyzed: {winner_stats['min_year']} - {winner_stats['max_year']}")

# ============================================================================
# CREATE PREDICTION PROMPT
# ============================================================================

print("\n" + "="*70)
print("CREATING PREDICTION PROMPT")
print("="*70)

# Get recent winners (last 10 years) for context
recent_winners = winners[winners['year'] >= PREDICTION_YEAR - 10].sort_values('year', ascending=False)

prompt = f"""You are a Grammy Awards expert analyzing Song of the Year nominations for the {PREDICTION_YEAR} Grammy Awards.

TASK: Predict which song will win Song of the Year at the {PREDICTION_YEAR} Grammy Awards.

HISTORICAL CONTEXT:
I have complete data from {df['year'].min()} to {PREDICTION_YEAR-1} showing all Song of the Year nominees and winners.

KEY PATTERNS IN PAST WINNERS:
- Average Spotify Popularity: {winner_stats['avg_popularity']:.1f} (median: {winner_stats['median_popularity']:.1f})
- Average Artist Followers: {winner_stats['avg_followers']:,.0f}
- Average Song Duration: {winner_stats['avg_duration']/1000:.1f} seconds

RECENT WINNERS (Last 10 Years):
{recent_winners[['year', 'song_title', 'artist', 'popularity', 'artist_followers']].to_string(index=False)}

{PREDICTION_YEAR} NOMINEES:
{nominees_current_year[['song_title', 'artist', 'popularity', 'release_date', 'duration_ms', 'artist_followers']].to_string(index=False)}

ANALYSIS INSTRUCTIONS:
1. Analyze each {PREDICTION_YEAR} nominee considering:
   - Historical patterns from past winners
   - Cultural impact and relevance
   - Commercial success (Spotify metrics)
   - Critical acclaim
   - Artistic merit and innovation
   - Grammy voting trends (they often favor established artists but also recognize breakthrough moments)

2. For each nominee, provide:
   - Key strengths
   - Potential weaknesses
   - Alignment with historical winner patterns

3. Make your final prediction with:
   - Your predicted winner
   - Confidence level (percentage)
   - Detailed reasoning

4. Rank ALL {len(nominees_current_year)} nominees from most to least likely to win

Remember: The Grammys consider both artistic excellence and cultural impact. Numbers tell part of the story, but the Recording Academy also values innovation, songwriting craft, and cultural significance."""

# ============================================================================
# GENERATE PREDICTION
# ============================================================================

print("\nGenerating prediction with Gemini AI...")
print("This may take a moment...\n")

try:
    response = model.generate_content(prompt)
    prediction = response.text
    
    print("="*70)
    print(f"GEMINI'S PREDICTION FOR {PREDICTION_YEAR} GRAMMY SONG OF THE YEAR")
    print("="*70)
    print()
    print(prediction)
    print()
    print("="*70)
    
    # Save prediction to file
    output_filename = f"grammy_prediction_{PREDICTION_YEAR}.txt"
    with open(output_filename, 'w') as f:
        f.write(f"Grammy Song of the Year {PREDICTION_YEAR} - Prediction\n")
        f.write("="*70 + "\n\n")
        f.write(prediction)
    
    print(f"\nPrediction saved to: {output_filename}")
    
    # Troubleshooting info
except Exception as e:
    print(f"Error generating prediction: {e}")
    print("\nTroubleshooting:")
    print("1. Check your API key is correct")
    print("2. Try a different model: 'gemini-pro', 'gemini-1.5-flash', or 'gemini-1.5-pro-latest'")
    print("3. Check your internet connection")
    
    try:
        print("\nAvailable models:")
        for m in genai.list_models():
            if 'generateContent' in m.supported_generation_methods:
                print(f"  - {m.name}")
    except:
        pass

# ============================================================================
# ADDITIONAL ANALYSIS (Optional)
# ============================================================================

print("\n" + "="*70)
print("NOMINEE COMPARISON TABLE")
print("="*70)
print()

# Create comparison table
comparison = nominees_current_year[['song_title', 'artist', 'popularity', 'artist_followers', 'duration_ms']].copy()
comparison['duration_sec'] = (comparison['duration_ms'] / 1000).round(1)
comparison['followers_millions'] = (comparison['artist_followers'] / 1_000_000).round(2)

# Add comparison to winner averages
comparison['pop_vs_avg'] = comparison['popularity'] - winner_stats['avg_popularity']
comparison['followers_vs_avg'] = comparison['artist_followers'] - winner_stats['avg_followers']

print(comparison[['song_title', 'artist', 'popularity', 'followers_millions', 'duration_sec']].to_string(index=False))

print("\n" + "="*70)
print("Done!")
print("="*70)