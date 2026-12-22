PEO retention rankings and white-paper analysis (2026 edition).
Inputs (not committed): DOL EBSA Form 5500 "Latest" files for 2023 and 2024 (F_5500, F_SCH_H, F_SCH_MEP, F_SCH_MEP_PART2, F_5500_SF 2024)
from https://www.dol.gov/agencies/ebsa/about-ebsa/our-activities/public-disclosure/foia/form-5500-datasets
and the IRS active CPEO list, https://www.irs.gov/pub/irs-sbse/active-cpeos.pdf (report date 2026-08-07).
load.py reads a year; ret.py maps brands to plans; final.py scores; wp.py builds the white-paper panel.
Then run export.py from the data folder to write data/peo-rankings-2026.*, and build_research.py + build_home.py.
