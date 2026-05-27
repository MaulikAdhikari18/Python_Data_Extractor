import requests
import re
import csv
import time
import random
from bs4 import BeautifulSoup
from config import SCRAPER_DELAY_MIN, SCRAPER_DELAY_MAX, DATA_FILE

# ── Headers to mimic a real browser ──────────────────────────
HEADERS = {
    'User-Agent': (
        'Mozilla/5.0 (Windows NT 10.0; Win64; x64) '
        'AppleWebKit/537.36 (KHTML, like Gecko) '
        'Chrome/124.0.0.0 Safari/537.36'
    )
}

# ── 1. Extract emails from a single URL ──────────────────────
def extract_emails(url):
    try:
        res = requests.get(url, headers=HEADERS, timeout=10)
        res.raise_for_status()
        soup = BeautifulSoup(res.text, 'html.parser')
        raw  = soup.get_text()
        emails = set(re.findall(r'[\w.+-]+@[\w-]+\.[\w.]+', raw))
        # remove false positives (image filenames etc.)
        emails = {e for e in emails if '.' in e.split('@')[-1]}
        return list(emails)
    except Exception as e:
        print(f'  [email] Error on {url}: {e}')
        return []

# ── 2. Extract names & phones from a single URL ──────────────
def extract_contacts(url):
    try:
        res  = requests.get(url, headers=HEADERS, timeout=10)
        soup = BeautifulSoup(res.text, 'html.parser')
        text = soup.get_text()

        # names — tries common CSS selectors
        name_tags = soup.select(
            'h2.name, .contact-name, .team-member h3, '
            '.person-name, [class*="name"]'
        )
        names = [t.get_text(strip=True) for t in name_tags if t.get_text(strip=True)]

        # phones — international + local formats
        phones = re.findall(r'\+?[\d][\d\s().+-]{6,14}[\d]', text)
        phones = list(set(phones))

        return names, phones
    except Exception as e:
        print(f'  [contacts] Error on {url}: {e}')
        return [], []

# ── 3. Scrape one URL — emails + contacts combined ───────────
def scrape_page(url):
    print(f'Scraping → {url}')
    emails        = extract_emails(url)
    names, phones = extract_contacts(url)
    return {
        'url':    url,
        'emails': ', '.join(emails),
        'names':  ', '.join(names[:5]),   # cap at 5
        'phones': ', '.join(phones[:5]),
    }

# ── 4. Bulk scrape a list of URLs with polite delays ─────────
def bulk_scrape(urls):
    results = []
    for i, url in enumerate(urls, 1):
        print(f'[{i}/{len(urls)}]', end=' ')
        data = scrape_page(url)
        results.append(data)
        if i < len(urls):
            delay = random.uniform(SCRAPER_DELAY_MIN, SCRAPER_DELAY_MAX)
            print(f'  Waiting {delay:.1f}s...')
            time.sleep(delay)
    print(f'\nDone. {len(results)} pages scraped.')
    return results

# ── 5. Save results to CSV ───────────────────────────────────
def save_csv(data, filename=DATA_FILE):
    if not data:
        print('No data to save.')
        return
    with open(filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=data[0].keys())
        writer.writeheader()
        writer.writerows(data)
    print(f'Saved {len(data)} rows → {filename}')

# ── PHASE 2: JavaScript-rendered pages (Playwright) ──────────
from playwright.sync_api import sync_playwright

def scrape_dynamic(url):
    """Scrape pages that load content via JavaScript (React/Vue/Angular)"""
    print(f'  [dynamic] Loading {url}')
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            page = browser.new_page()

            # Set a real browser user agent
            page.set_extra_http_headers({'User-Agent': HEADERS['User-Agent']})

            # Wait until network is fully idle (all JS has loaded)
            page.goto(url, wait_until='networkidle', timeout=30000)

            html = page.content()
            browser.close()

        soup = BeautifulSoup(html, 'html.parser')
        text = soup.get_text()

        emails = set(re.findall(r'[\w.+-]+@[\w-]+\.[\w.]+', text))
        emails = {e for e in emails if '.' in e.split('@')[-1]}

        name_tags = soup.select(
            'h2.name, .contact-name, .team-member h3, '
            '.person-name, [class*="name"]'
        )
        names  = [t.get_text(strip=True) for t in name_tags if t.get_text(strip=True)]
        phones = list(set(re.findall(r'\+?[\d][\d\s().+-]{6,14}[\d]', text)))

        return {
            'url':    url,
            'emails': ', '.join(emails),
            'names':  ', '.join(names[:5]),
            'phones': ', '.join(phones[:5]),
        }

    except Exception as e:
        print(f'  [dynamic] Error on {url}: {e}')
        return {'url': url, 'emails': '', 'names': '', 'phones': ''}


def bulk_scrape_dynamic(urls):
    """Bulk version of dynamic scraper with polite delays"""
    results = []
    for i, url in enumerate(urls, 1):
        print(f'[{i}/{len(urls)}]', end=' ')
        data = scrape_dynamic(url)
        results.append(data)
        if i < len(urls):
            delay = random.uniform(SCRAPER_DELAY_MIN, SCRAPER_DELAY_MAX)
            print(f'  Waiting {delay:.1f}s...')
            time.sleep(delay)
    print(f'\nDone. {len(results)} pages scraped.')
    return results