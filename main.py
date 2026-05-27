from scraper.web_scraper import bulk_scrape, bulk_scrape_dynamic, save_csv

if __name__ == '__main__':

    # ── Phase 1: Static pages ─────────────────────────────────
    print('=== Phase 1 — Static Scraper ===\n')
    static_urls = [
        'https://webscraper.io/test-sites/e-commerce/allinone',
    ]
    static_results = bulk_scrape(static_urls)

    # ── Phase 2: JavaScript pages ─────────────────────────────
    print('\n=== Phase 2 — Dynamic Scraper (Playwright) ===\n')
    dynamic_urls = [
        'https://quotes.toscrape.com/js/',   # JS-rendered quotes site
        'https://webscraper.io/test-sites/e-commerce/scroll',  # infinite scroll
    ]
    dynamic_results = bulk_scrape_dynamic(dynamic_urls)

    # ── Merge all results & save ──────────────────────────────
    all_results = static_results + dynamic_results
    print('\n--- Results Preview ---')
    for r in all_results:
        print(f"URL:    {r['url']}")
        print(f"Emails: {r['emails'] or 'none found'}")
        print(f"Names:  {r['names']  or 'none found'}")
        print(f"Phones: {r['phones'] or 'none found'}")
        print()

    save_csv(all_results)
    print('Done! Check data/leads.csv')