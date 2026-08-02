# Music Trends Analysis: Has Music Really Changed Over a Century?

A data analysis project testing the popular claim that "music has gotten
sadder over time" against 155,000+ tracks spanning 1920–2020 — and finding
a more interesting, more defensible story along the way.

## TL;DR

- **Music hasn't gotten meaningfully sadder.** The "sadder music" trend is
  statistically significant (p < 0.001) but explains only 0.17% of variation
  (R² = 0.002) — a textbook case of significance without effect size.
- **Music HAS gotten meaningfully more energetic.** A real, strong trend
  (R² = 0.276), roughly tripling from the 1920s to the 2000s.
- **The sharpest single-decade shift was the 1960s** (+0.128 energy jump),
  independently surfacing rock music's mainstream emergence — without being
  told to look for it.
- **A classifier can guess a song's decade from audio alone** with 41%
  accuracy (4x better than the 10% random baseline for 11 classes), and its
  mistakes cluster almost entirely between *adjacent* decades — evidence
  that musical style evolves as a continuum, not in sharp jumps.
- **The 2010s had the most consistent musical mood; the 1950s the most
  varied** — plausibly reflecting streaming-era production convergence vs.
  early rock-and-roll colliding with still-dominant traditional pop styles.

Full writeup: [`insights_memo.md`](./insights_memo.md)

## What's in this repo

| File | What it does |
|---|---|
| `spotify_decades_analysis.py` | Core cleaning, decade-level trends, and regression analysis (significance vs. effect size) |
| `sql_analysis.py` | Same findings reinforced via SQL — window functions (`LAG`, `RANK`), aggregate queries, variance analysis |
| `music_trends_dashboard.py` | Interactive Streamlit BI dashboard — KPI cards, filterable trend charts, era segmentation, distribution explorer |
| `insights_memo.md` | One-page, stakeholder-facing summary with a business recommendation |
| `decade_trends.png` | Static preview of the core trend chart |

## Dataset

[Spotify Dataset 1921–2020, 160k+ Tracks](https://www.kaggle.com/datasets/yamaerenay/spotify-dataset-1921-2020-160k-tracks)
(Kaggle, by Yamac Eren Ay). Not included in this repo due to size/license —
download `data.csv` from the link above and place it in the project root
before running any script.

## Setup

```bash
pip install pandas numpy matplotlib seaborn scipy streamlit
python spotify_decades_analysis.py   # core analysis + regression
python sql_analysis.py               # SQL layer
streamlit run music_trends_dashboard.py   # interactive dashboard
```

## Methodology Notes

- **Deduplication:** re-released/remastered tracks were deduplicated by
  (name, artist) to avoid skewing decade averages.
- **2020 decade caveat:** the "2020s" bucket contains only 1,686 tracks
  (partial-year data) vs. ~18,000 for full decades, and was excluded from
  variance-sensitive comparisons to avoid sample-size bias.
- **Significance vs. effect size:** with 155K+ data points, even negligible
  trends become "statistically significant" — R² (effect size) was checked
  alongside p-values throughout to avoid overstating weak trends.

## Author

Shiv Vendra Singh — [LinkedIn](https://tinyurl.com/shivl) · [GitHub](https://github.com/imshiv843)
