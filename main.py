from scraper.web_scraper import bulk_scrape, save_csv

if __name__ == '__main__':
    # Test with real public pages that have contact info
    urls = [
        'https://webscraper.io/test-sites/e-commerce/allinone',
        'https://books.toscrape.com',
    ]

    print('=== Python Data Extractor — Phase 1 ===\n')
    results = bulk_scrape(urls)

    print('\n--- Results Preview ---')
    for r in results:
        print(f"URL:    {r['url']}")
        print(f"Emails: {r['emails'] or 'none found'}")
        print(f"Names:  {r['names']  or 'none found'}")
        print(f"Phones: {r['phones'] or 'none found'}")
        print()

    save_csv(results)
    print('Done! Check data/leads.csv')