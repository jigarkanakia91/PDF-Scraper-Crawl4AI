# PDF-Scraper-Crawl4AI

A small, async PDF scraper built on top of Crawl4AI and Playwright. This project crawls a single web page, extracts links to PDF files, and (optionally) downloads them to a local directory. It's implemented in `app.py` and uses Crawl4AI's AsyncWebCrawler to render pages (so pages that require JavaScript are handled correctly).

Features
- Uses Crawl4AI + Playwright for headless browsing and rendering.
- Extracts PDF links from HTML and from the crawler's discovered links.
- Converts relative links to absolute URLs and deduplicates results.
- Optionally downloads PDFs using aiohttp.
- Async implementation for efficient I/O.

When to use
- Scraping pages that list or link to PDF resources (reports, manuals, guides).
- Pages that require JavaScript rendering (single-page apps or pages with dynamic link injection).

Prerequisites
- Python 3.8+
- pip
- Internet access to download Playwright browsers and to fetch target pages/PDFs

Quick install

```bash
# Install crawl4ai (includes playwright)
pip install crawl4ai

# Install playwright browsers
playwright install chromium

# Optional: for downloading PDFs
pip install aiohttp
```

Usage

1. Clone or download this repository.
2. Ensure the Playwright browsers are installed (`playwright install chromium`).
3. Run the script:

```bash
python app.py
```

The script is interactive: it will prompt for a URL (press Enter to use the demo URL included in the script). After scraping it will list found PDFs and ask whether to download them.

Example run

```
============================================================
🔗 PDF Scraper using Crawl4AI
============================================================

📎 Enter URL to scrape (or press Enter for demo): https://example.com/documents

🔍 Scraping PDFs from: https://example.com/documents
--------------------------------------------------

📄 Found 3 PDF file(s):
--------------------------------------------------
  1. report-2024.pdf
     URL: https://example.com/documents/report-2024.pdf

  2. guidelines.pdf
     URL: https://example.com/documents/guidelines.pdf

  3. manual.pdf
     URL: https://example.com/files/manual.pdf

📥 Download all PDFs? (y/n): y

📥 Downloading 3 PDFs to 'downloaded_pdfs/'
--------------------------------------------------
  ✅ [1/3] report-2024.pdf
  ✅ [2/3] guidelines.pdf
  ✅ [3/3] manual.pdf

✅ Download complete! Files saved to 'downloaded_pdfs/'

============================================================
👋 Done!
============================================================
```

Files
- `app.py` — main script that performs crawling, PDF extraction, and optional downloading.

Notes & troubleshooting
- Crawl4AI uses Playwright under the hood. If you see errors related to Playwright or browser installation, run `playwright install` to install browsers.
- If downloads fail with an ImportError, install `aiohttp`.
- Some websites block crawlers or return PDFs via redirects or authentication. This script does not handle authentication or sites that require login.

Extending the project
- Add support for crawling multiple pages / site-wide crawling.
- Add concurrency for downloads (currently sequential).
- Validate and sanitize filenames to avoid filesystem issues.
- Add logging and configurable timeouts / retry logic.

Contributing
- Contributions, bug reports and feature requests are welcome. Please open an issue or submit a pull request.

License
- MIT

Author
- jigarkanakia91
