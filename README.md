# Data analytics portfolio

Interactive dashboards by Anish Bhuptani, built as plain HTML, CSS and JavaScript.

| Page | What it shows | Data |
| --- | --- | --- |
| Monthly performance pack | A care group's homes ranked against break-even, with a what-if tool | Invented |
| Care group scorecard | CQC ratings for 737 groups in England with 3 to 20 homes, compared with similar homes within ten miles | Public |
| Occupancy tracker | Care home occupancy by council area, monthly since January 2023 | Public |

## Method

- `build/` holds the Python scripts that prepare the public data. Put the CQC files in `build/raw/cqc/` and the occupancy file at `build/raw/occ/occ.ods`, then run `python build/prep.py` and `python build/data.py`.
- Homes registered twice are counted once.
- Withheld occupancy values stay as gaps, not zeros.

## Sources

Contains public sector information licensed under the [Open Government Licence v3.0](https://www.nationalarchives.gov.uk/doc/open-government-licence/version/3/): Care Quality Commission active locations and ratings (1 December 2026), and Department of Health and Social Care occupancy figures (to 16 November 2026).

AI tools were used to help build and check these pages.
