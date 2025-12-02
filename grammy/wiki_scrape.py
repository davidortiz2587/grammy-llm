import requests
from bs4 import BeautifulSoup
import csv
import re

def clean_song(text):
    if not text:
        return ""

    # Remove Wikipedia reference tags like [1], [2]
    text = re.sub(r"\[\d+\]", "", text)

    # Remove surrounding quotes (straight or curly)
    text = text.strip(' "\'“”‘’')

    # Remove stray punctuation at start/end
    text = re.sub(r"^[^\w]+", "", text)   # leading junk
    text = re.sub(r"[^\w]+$", "", text)   # trailing junk

    # Remove stray asterisks or daggers
    text = text.replace("*", "").replace("†", "")

    # Collapse double spaces
    text = re.sub(r"\s+", " ", text)

    return text.strip()


URL = "https://en.wikipedia.org/wiki/Grammy_Award_for_Song_of_the_Year"

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"
}

response = requests.get(URL, headers=headers)
soup = BeautifulSoup(response.text, "html.parser")

def clean(text):
    return re.sub(r"\[\d+\]", "", text).strip()

tables = soup.find_all("table", class_="wikitable")

print(f"Found {len(tables)} tables")

rows = []

for table in tables:
    trs = table.find_all("tr")[1:]
    for tr in trs:
        tds = tr.find_all("td")
        if len(tds) < 4:
            continue

        # Inline year extraction
        year_text = tds[0].get_text(" ", strip=True)  # get all text in the cell
        year_text = re.sub(r"\[\d+\]", "", year_text)  # remove references like [1]

        # If cell is empty, try looking for 'Year' template in HTML
        if not year_text.strip():
            # Sometimes the year is inside a <span> or <b> tag
            span = tds[0].find(['span', 'b'])
            if span:
                year_text = span.get_text(" ", strip=True)

        # Finally, extract the first 4-digit number
        year_match = re.search(r"\b(\d{4})\b", year_text)
        year = year_match.group(1) if year_match else ""


        work = clean(tds[1].get_text(" ", strip=True)).strip('"')
        performer = clean(tds[2].get_text(" ", strip=True))

        # Winner row
        rows.append({
            "year": year,
            "song": work,
            "artist": performer,
            "won": 1
        })

        # Nominees
        nominee_cell = tds[3]
        for li in nominee_cell.find_all("li"):
            text = clean(li.get_text(" ", strip=True))
            song = ""
            artist = ""

            if "performed by" in text:
                parts = text.split("performed by")
                artist = parts[1].strip()

                m = re.search(r'"(.*?)"', text)
                if m:
                    song = m.group(1)
                else:
                    song = parts[0].strip()
            else:
                song = text

            rows.append({
                "year": year,
                "song": song,
                "artist": artist,
                "won": 0
            })

print(f"Extracted {len(rows)} rows total")

# Show preview
for r in rows[:10]:
    print(r)

# Save CSV ONLY if rows exist
if rows:
    with open("grammy_song_of_year.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["year", "song", "artist", "won"])
        writer.writeheader()
        writer.writerows(rows)
    print("CSV saved as grammy_song_of_year.csv")
else:
    print("No data extracted — CSV not written.")
