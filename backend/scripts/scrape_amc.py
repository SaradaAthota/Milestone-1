"""
Script to scrape AMC, SEBI, and AMFI websites for mutual fund information.
"""

import requests
from bs4 import BeautifulSoup
import csv
from pathlib import Path
from datetime import datetime


def scrape_url(url: str, output_file: str):
    """
    Scrape a URL and save content to file.
    
    Args:
        url: URL to scrape
        output_file: Output file path
    """
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Extract text content
        text = soup.get_text(separator='\n', strip=True)
        
        # Save to file
        output_path = Path(__file__).parent.parent / "data" / "processed" / output_file
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(text)
        
        print(f"Scraped: {url} -> {output_file}")
        return True
    except Exception as e:
        print(f"Error scraping {url}: {e}")
        return False


def main():
    """Main scraping function."""
    # Sample URLs for HDFC Mutual Fund
    # In production, these would be actual URLs from AMC/SEBI/AMFI websites
    sources = [
        {
            "url": "https://www.hdfcfund.com/fund/hdfc-bluechip-fund",
            "title": "HDFC Bluechip Fund - Factsheet",
            "scheme": "HDFC Bluechip Fund",
            "type": "factsheet",
            "file_name": "hdfc_bluechip_factsheet.txt"
        },
        {
            "url": "https://www.hdfcfund.com/fund/hdfc-flexi-cap-fund",
            "title": "HDFC Flexi Cap Fund - Factsheet",
            "scheme": "HDFC Flexi Cap Fund",
            "type": "factsheet",
            "file_name": "hdfc_flexi_cap_factsheet.txt"
        },
        {
            "url": "https://www.hdfcfund.com/fund/hdfc-taxsaver-fund",
            "title": "HDFC TaxSaver Fund - Factsheet",
            "scheme": "HDFC TaxSaver Fund",
            "type": "factsheet",
            "file_name": "hdfc_taxsaver_factsheet.txt"
        },
        {
            "url": "https://www.amfiindia.com/investor-corner/faqs",
            "title": "AMFI Investor FAQs",
            "scheme": "General",
            "type": "faq",
            "file_name": "amfi_faqs.txt"
        }
    ]
    
    # Save sources to CSV
    sources_file = Path(__file__).parent.parent / "data" / "sources.csv"
    sources_file.parent.mkdir(parents=True, exist_ok=True)
    
    with open(sources_file, 'w', newline='', encoding='utf-8') as f:
        fieldnames = ["url", "title", "scheme", "type", "file_name", "last_updated", "section"]
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        
        for source in sources:
            source["last_updated"] = datetime.now().strftime("%b %Y")
            source["section"] = ""
            writer.writerow(source)
    
    print(f"Saved {len(sources)} sources to {sources_file}")
    print("\nNote: Actual scraping requires valid URLs and may need authentication.")
    print("For prototype, create sample data files in data/processed/ directory.")


if __name__ == "__main__":
    main()

