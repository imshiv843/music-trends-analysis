"""
Music Trends — SQL Analysis Layer
====================================
Same core findings as spotify_decades_analysis.py, but implemented as
real SQL queries against a local SQLite database instead of Pandas
groupby(). This demonstrates SQL proficiency directly, since several
target roles (ION, Grexa, Amex) explicitly require it.

SETUP:
    pip install pandas sqlite3   # sqlite3 is built into Python, no install needed

RUN:
    python sql_analysis.py
"""

import pandas as pd
import sqlite3

# ----------------------------------------------------------------------
# STEP 1: Load CSV and push into a local SQLite database
# ----------------------------------------------------------------------
print("=" * 60)
print("STEP 1: Loading data into SQLite")
print("=" * 60)

df = pd.read_csv("data.csv")
df = df.dropna(subset=["year", "valence", "energy", "danceability", "acousticness"])
df = df[(df["year"] >= 1920) & (df["year"] <= 2020)]
if "name" in df.columns and "artists" in df.columns:
    df = df.drop_duplicates(subset=["name", "artists"])
df["decade"] = (df["year"] // 10) * 10

conn = sqlite3.connect("music.db")
df.to_sql("tracks", conn, if_exists="replace", index=False)

print(f"Loaded {len(df):,} rows into music.db (table: tracks)")

# ----------------------------------------------------------------------
# STEP 2: Core aggregation — decade-level averages, in pure SQL
# ----------------------------------------------------------------------
print("\n" + "=" * 60)
print("STEP 2: Decade-level averages (SQL GROUP BY)")
print("=" * 60)

query_decade_trends = """
SELECT
    decade,
    COUNT(*) AS track_count,
    ROUND(AVG(valence), 4) AS avg_valence,
    ROUND(AVG(energy), 4) AS avg_energy,
    ROUND(AVG(danceability), 4) AS avg_danceability,
    ROUND(AVG(acousticness), 4) AS avg_acousticness
FROM tracks
GROUP BY decade
ORDER BY decade;
"""

decade_trends = pd.read_sql(query_decade_trends, conn)
print(decade_trends.to_string(index=False))

# ----------------------------------------------------------------------
# STEP 3: Window function — decade-over-decade change (real SQL skill)
# ----------------------------------------------------------------------
print("\n" + "=" * 60)
print("STEP 3: Decade-over-decade change (SQL Window Function)")
print("=" * 60)

query_decade_change = """
WITH decade_avg AS (
    SELECT
        decade,
        ROUND(AVG(energy), 4) AS avg_energy
    FROM tracks
    GROUP BY decade
)
SELECT
    decade,
    avg_energy,
    ROUND(avg_energy - LAG(avg_energy) OVER (ORDER BY decade), 4) AS energy_change_vs_prev_decade
FROM decade_avg
ORDER BY decade;
"""

decade_change = pd.read_sql(query_decade_change, conn)
print(decade_change.to_string(index=False))

biggest_jump = decade_change.loc[decade_change["energy_change_vs_prev_decade"].idxmax()]
print(f"\nBiggest single-decade energy jump: {int(biggest_jump['decade'])}s "
      f"(+{biggest_jump['energy_change_vs_prev_decade']})")

# ----------------------------------------------------------------------
# STEP 4: Ranking within groups — top tracks per decade by popularity
# ----------------------------------------------------------------------
if "popularity" in df.columns and "name" in df.columns:
    print("\n" + "=" * 60)
    print("STEP 4: Top 3 most popular tracks per decade (SQL RANK)")
    print("=" * 60)

    query_top_tracks = """
    WITH ranked AS (
        SELECT
            decade,
            name,
            artists,
            popularity,
            RANK() OVER (PARTITION BY decade ORDER BY popularity DESC) AS rank_in_decade
        FROM tracks
    )
    SELECT decade, name, artists, popularity
    FROM ranked
    WHERE rank_in_decade <= 3
    ORDER BY decade, rank_in_decade;
    """

    top_tracks = pd.read_sql(query_top_tracks, conn)
    print(top_tracks.to_string(index=False))

# ----------------------------------------------------------------------
# STEP 5: A business-style query — "which decade had the most
# 'consistent' sound?" (lowest variance in valence)
# ----------------------------------------------------------------------
print("\n" + "=" * 60)
print("STEP 5: Which decade had the most consistent musical mood?")
print("=" * 60)

query_consistency = """
SELECT
    decade,
    ROUND(AVG(valence), 4) AS avg_valence,
    COUNT(*) AS track_count,
    ROUND(
        SQRT(
            AVG(valence * valence) - AVG(valence) * AVG(valence)
        ), 4
    ) AS valence_stddev
FROM tracks
WHERE decade != 2020
GROUP BY decade
ORDER BY valence_stddev ASC;
"""

consistency = pd.read_sql(query_consistency, conn)
print(consistency.to_string(index=False))
print(f"\n(Note: 2020s excluded -- only 1,686 tracks vs. ~18,000 for full")
print(f"decades, which would artificially deflate variance and bias the result.)")
print(f"\nMost consistent decade (lowest valence variance): "
      f"{int(consistency.iloc[0]['decade'])}s")
print(f"Most varied decade (highest valence variance): "
      f"{int(consistency.iloc[-1]['decade'])}s")

conn.close()
print("\n" + "=" * 60)
print("Done. Database saved as music.db -- you can also open this in")
print("any SQLite browser (e.g. DB Browser for SQLite) to run your own")
print("ad-hoc queries interactively.")
print("=" * 60)