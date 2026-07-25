import asyncio
import re
import os
from urllib.parse import urljoin, urlparse
from typing import List, Dict
from crawl4ai import AsyncWebCrawler, BrowserConfig, CrawlerRunConfig


class PDFScraper:
    """A class to scrape PDF links from webpages using Crawl4AI."""
    
    def __init__(self, download_dir: str = "downloads"):
        """
        Initialize the PDF scraper.
        
        Args:
            download_dir: Directory to save downloaded PDFs
        """
        self.download_dir = download_dir
        self.pdf_pattern = re.compile(r'href=["\']([^"\']*\.pdf)["\']', re.IGNORECASE)
        
    async def scrape_pdfs(self, url: str) -> List[Dict[str, str]]:
        """
        Scrape all PDF links from a given URL.
        
        Args:
            url: The webpage URL to scrape
            
        Returns:
            List of dictionaries containing PDF info (name, url)
        """
        print(f"\nScraping PDFs from: {url}")
        
        # Configure browser
        browser_config = BrowserConfig(
            headless=True,
            verbose=False
        )
        
        # Configure crawler
        crawler_config = CrawlerRunConfig(
            wait_until="networkidle",
            page_timeout=30000
        )
        
        pdf_links = []
        
        async with AsyncWebCrawler(config=browser_config) as crawler:
            # Crawl the page
            result = await crawler.arun(
                url=url,
                config=crawler_config
            )
            
            if not result.success:
                print(f"Failed to crawl: {result.error_message}")
                return []
            
            # Extract PDF links from HTML
            html_content = result.html or ""
            
            # Find all PDF links using regex
            pdf_matches = self.pdf_pattern.findall(html_content)
            
            # Also check links from the crawl result
            if result.links:
                for link in result.links.get("external", []) + result.links.get("internal", []):
                    href = link.get("href", "")
                    if href.lower().endswith(".pdf"):
                        pdf_matches.append(href)
            
            # Process and deduplicate PDF links
            seen_urls = set()
            for pdf_path in pdf_matches:
                # Convert relative URLs to absolute
                full_url = urljoin(url, pdf_path)
                
                if full_url not in seen_urls:
                    seen_urls.add(full_url)
                    
                    # Extract filename from URL
                    parsed = urlparse(full_url)
                    filename = os.path.basename(parsed.path)
                    
                    if filename:  # Only add if we have a valid filename
                        pdf_links.append({
                            "name": filename,
                            "url": full_url
                        })
        
        return pdf_links
    
    async def download_pdfs(self, pdf_links: List[Dict[str, str]]) -> None:
        """
        Download PDFs from the scraped links.
        
        Args:
            pdf_links: List of PDF info dictionaries
        """
        import aiohttp
        
        if not pdf_links:
            print("No PDFs to download.")
            return
            
        # Create download directory
        os.makedirs(self.download_dir, exist_ok=True)
        
        print(f"Downloading {len(pdf_links)} PDFs to '{self.download_dir}/'")
        
        async with aiohttp.ClientSession() as session:
            for i, pdf in enumerate(pdf_links, 1):
                filepath = os.path.join(self.download_dir, pdf["name"])
                
                try:
                    async with session.get(pdf["url"]) as response:
                        if response.status == 200:
                            content = await response.read()
                            with open(filepath, "wb") as f:
                                f.write(content)
                            print(f"  [{i}/{len(pdf_links)}] {pdf['name']}")
                        else:
                            print(f"  [{i}/{len(pdf_links)}] {pdf['name']} (HTTP {response.status})")
                except Exception as e:
                    print(f"  [{i}/{len(pdf_links)}] {pdf['name']} - Error: {str(e)}")


def print_results(pdf_links: List[Dict[str, str]]) -> None:
    """Print the scraped PDF links in a formatted way."""
    if not pdf_links:
        print("\n No PDF files found on this page.")
        return
    
    print(f"\n Found {len(pdf_links)} PDF file(s):")
    print("-" * 50)
    
    for i, pdf in enumerate(pdf_links, 1):
        print(f"  {i}. {pdf['name']}")
        print(f"     URL: {pdf['url']}\n")


async def main():
    """Main entry point for the PDF scraper."""
    
    print(" PDF Scraper using Crawl4AI")
    
    # Example URLs to try (you can modify this)
    # Using a sample page that typically has PDFs
    url = input("\n Enter URL to scrape (or press Enter for demo): ").strip()
    
    if not url:
        # Default demo URL - W3C has some PDFs
        url = "https://www.abbottisd.org/apps/pages/index.jsp?uREC_ID=142049&type=d&pREC_ID=276374"
        print(f"   Using demo URL: {url}")
    
    # Initialize scraper
    scraper = PDFScraper(download_dir="downloaded_pdfs")
    
    # Scrape PDFs
    pdf_links = await scraper.scrape_pdfs(url)
    
    # Print results
    print_results(pdf_links)
    
    # Ask user if they want to download
    if pdf_links:
        download = input(" Download all PDFs? (y/n): ").strip().lower()
        if download == 'y':
            # Need aiohttp for downloading
            try:
                import aiohttp
                await scraper.download_pdfs(pdf_links)
                print(f"\n Download complete! Files saved to '{scraper.download_dir}/'")
            except ImportError:
                print("\n  Install 'aiohttp' to enable downloads: pip install aiohttp")
    
    print(" Done!")


if __name__ == "__main__":
    asyncio.run(main())
