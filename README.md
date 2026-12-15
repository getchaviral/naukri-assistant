# Naukri Job Application Assistant

A lightweight local Streamlit dashboard for opening Naukri search links and tracking jobs you select manually. It does not scrape pages, use private APIs, automate applications, or store login credentials.

## Run locally

Use Python 3.10 or newer. From PowerShell:

```powershell
cd C:\Users\shukl\naukri-assistant
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run app.py
```

The dashboard provides India-wide and remote-focused search links for all eight configured roles. Links request full-time and entry-level results using public search URL parameters; confirm Naukri's full-time and 0–1 year filters in the browser because filter support can change. Select jobs manually, save their title, company, URL, and status, and submit applications yourself. The local SQLite database is `jobs.sqlite3`.

Duplicate URLs are rejected. The app allows at most 50 successful applications per local calendar day and shows today's application count and remaining capacity.
