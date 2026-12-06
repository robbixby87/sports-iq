# Sports IQ — NFL and UFC statistics dashboard

## Quick start on Windows

1. Install Python 3.11 or newer from https://www.python.org/downloads/ (check **Add Python to PATH**).
2. Unzip this folder.
3. Double-click `START_WINDOWS.bat` (first run installs dependencies).
4. A browser window should open. If not, go to http://localhost:8501.
5. Click **Download / refresh all data** in the left sidebar. Internet access is needed.
6. Select NFL or UFC and search an athlete.

## Alternative command-line start

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

## Data sources

- NFL weekly player statistics: https://github.com/nflverse/nflverse-data/releases/tag/stats_player
- UFC fights, fighters and events: https://github.com/larissapavan/ufc-historical-fight-dataset

The dashboard downloads NFL season files for 2021 through the current year and three UFC CSV files. It stores them in the `data/` folder. Source availability, format and update frequency are outside this project's control. The UFC dataset is a third-party repository and should be independently checked for completeness and accuracy. The latest NFL season may be incomplete.

This is a descriptive historical statistics dashboard. It does not estimate wagering probabilities or provide betting recommendations.
