# What Bad Reviews Reveal: Usability Problems in India's UPI Payment Apps

Term project for the B.Sc. (Honours) in Data Science and Artificial Intelligence, Indian Institute of Technology Guwahati.

**Author:** Arshiya Dutta (Roll Number: 23035010681)

**Interactive dashboard:** https://arshi03.github.io/upi-ux-review-analysis/

## What this project shows

This project reads 5,877 low-star Google Play reviews of BHIM, Google Pay, Paytm and PhonePe and asks: which usability problems do unhappy users complain about most, and do the apps differ?

## Main findings

- Most reviews in the period were positive (81.0% gave 4 or 5 stars, 15.4% gave 1 or 2). This study looks at what goes wrong for the unhappy group.
- A usability problem came first in **44.6%** of low-star reviews.
- The biggest usability problem was being **stuck at login or a security check** (889 reviews, 15.1%).
- Each app has a different weak point (chi-square = 546.2, p < 0.001, Cramér's V = 0.26).

| App | Largest usability problem | Share of its usability complaints |
|---|---|---|
| BHIM | Stuck at login or security check | 42.9% |
| Google Pay | Unclear payment status | 28.7% |
| Paytm | Stuck at login or security check | 45.3% |
| PhonePe | Poor help and support | 25.4% |

![Usability problems by app](figures/fig3_heatmap.png)

![Redesigned screens](figures/fig4_redesign.png)

The screens are illustrative wireframes. They are not screenshots of real apps and have not been tested with users.

## How it works

1. **Filter:** keep reviews from 20 August to 13 October 2026, with 1 or 2 stars and at least five words.
2. **Label:** find the first problem named in each review, using the keyword list in `src/codebook.py`.
3. **Compare:** calculate percentages and run a chi-square test.
4. **Design:** redesign two screens based on the login and payment status complaints.

## Folders

| Path | Contents |
|---|---|
| `src/codebook.py` | Problem types, linked heuristics and keywords |
| `src/analyse.py` | Filtering, labelling, statistics and cross-checks |
| `src/figures.py` | Charts used in the report |
| `src/build_dashboard.py` | Builds the dashboard page |
| `results/` | Result tables and row-level labels (without review text) |
| `figures/` | Figures 1 to 4 |
| `docs/` | Dashboard, served by GitHub Pages |

## Run it again (optional)

All results are already included. To repeat the analysis:

```bash
pip install -r requirements.txt
python src/analyse.py
python src/figures.py
python src/build_dashboard.py
```

The first script downloads the dataset from its source and checks that it is the exact version used here.

## Data source

Mani Deepak Mathemsetty, [UPI App Complaint Analytics](https://github.com/manideepak1007/upi-complaint-analytics), GitHub, 2026, version `b8ff61f`. It contains public Google Play reviews with personal details masked. The dataset is not copied into this repository. The dashboard shows ten short anonymous examples.

## Limitations

- Low-star reviews do not represent all users.
- Keywords can miss sarcasm, spelling mistakes and Indian scripts. 28.9% of reviews have no specific label.
- Labels agree with the dataset's own themes 61.6% of the time (about 15.3% would be expected by chance).
