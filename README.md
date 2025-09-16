# Indeed Job Scraper (Playwright + Asyncio)

This project scrapes **Data Analyst job listings** from [Indeed](https://www.indeed.com/) using **Playwright** with asynchronous Python.

## Features
- Uses Playwright with async/await for fast, reliable scraping.
- Bypasses basic anti-bot detection (custom user-agent, viewport).
- Extracts job title, company, location, and salary (if available).
- Handles multiple pages of search results automatically.
- Saves results into a structured CSV file.

## Files
- `indeed_scraper.py` → Main scraper code.
- `data_analyst_jobs.csv` → Scraped job listings (sample output).

## How to Run
1. Clone the repository:
   ```bash
   git clone https://github.com/YOUR-USERNAME/indeed-job-scraper.git
   cd indeed-job-scraper
pip install playwright pandas
playwright install
python indeed_scraper.py
