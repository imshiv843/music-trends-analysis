# Music Trends Analysis — Insights Memo

**To:** Hiring Team / Reviewer
**From:** Shiv Vendra Singh
**Re:** Key findings from a century of music data (1920–2020)

---

## The Question

There's a common claim that "music has gotten sadder over time." I set out to
test whether this holds up in the data — and along the way, found a more
interesting and more defensible story than the one everyone assumes.

## Method (brief)

Analyzed 155,000+ tracks (Spotify's 1921–2020 audio-features dataset) using
Python/Pandas for cleaning and exploratory analysis, SQL (window functions,
ranking queries) for aggregation, and statistical regression to separate
*real* trends from statistical noise.

## Key Findings

**1. Music hasn't gotten meaningfully "sadder" — that's a myth once you check
effect size, not just significance.**
A regression of musical positivity (valence) against year is technically
statistically significant (p < 0.001) — but explains only 0.17% of the
variation (R² = 0.002). With 155K+ data points, even a negligible trend
becomes "significant." The honest read: valence has stayed practically flat
for a century. **Lesson for stakeholders: statistical significance without
effect size is misleading — always check both.**

**2. Music has gotten meaningfully more energetic — and this trend is real.**
Unlike valence, energy shows a strong, consistent rise (R² = 0.276, a
substantial relationship for a single-variable model). Average energy
roughly tripled from the 1920s (0.24) to the 2000s (0.65).

**3. The single sharpest shift happened in the 1960s.**
Using a SQL window function to measure decade-over-decade change, the
1960s shows the largest single-decade jump in average energy (+0.128) of
any decade in the dataset — consistent with rock music's emergence into
the mainstream. The data independently surfaces a real, known music-history
inflection point, without being told to look for it.

**4. A trained model can identify a song's decade from audio features alone
— and its mistakes reveal *how* music changes.**
A classifier trained on 9 audio features predicts decade with 41% accuracy
(vs. 10% random baseline for 11 classes — a 4x improvement). More
importantly, its errors cluster almost entirely between *adjacent* decades
(e.g., 1990s mistaken for 2000s), never distant ones. This is strong
evidence the model learned a real, gradual signal — not noise — and that
musical style evolves as a continuum rather than in sharp jumps.

**5. The 2010s had the most consistent musical mood; the 1950s had the most
varied.**
Measuring valence variance by decade (excluding the partial 2020 bucket to
avoid sample-size bias), the 2010s shows the lowest spread — plausibly
reflecting streaming-era production converging toward similar loudness and
mood targets. The 1950s shows the highest spread, consistent with early
rock and roll emerging alongside still-dominant big-band and traditional
pop styles — genuinely disparate sounds coexisting in the same decade.

## Recommendation

If this analysis were feeding a product decision (e.g., a retro-playlist
or decade-classification feature), I'd recommend:
- Leaning on **energy and acousticness** as the primary signals for
  decade-based features or filters, since they carry the strongest,
  most reliable historical signal.
- Treating **valence-based "era mood" claims with caution** — the data
  doesn't support strong decade-based mood differences, despite popular
  narrative.
- Flagging **adjacent-decade ambiguity** as an expected limitation for
  any decade-classification feature, rather than a bug to "fix" — some
  genuine overlap between neighboring eras is real, not an error.

## Data Caveat

The 2020 "decade" bucket contains only 1,686 tracks (partial-year data)
versus ~18,000 for full decades, and was excluded from variance-sensitive
comparisons to avoid sample-size bias skewing results.

---

*Full technical analysis, code, and interactive dashboard available in the
accompanying repository.*
