import requests
import csv
import time
from concurrent.futures import ThreadPoolExecutor

# --- CONFIG ---
INPUT_FILE = 'companies.txt'   # one company name per line
OUTPUT_FILE = 'companies_with_ats.csv'
MAX_WORKERS = 20

HEADERS = {"User-Agent": "Mozilla/5.0 (compatible; JobScanner/1.0)"}

ATS_CHECKS = [
    ('greenhouse', 'https://boards-api.greenhouse.io/v1/boards/{slug}/jobs'),
    ('lever', 'https://api.lever.co/v0/postings/{slug}?mode=json'),
    ('ashby', 'https://api.ashbyhq.com/posting-api/job-board/{slug}'),
    # workday skipped
]

def make_slug(name):
    """Turn '10 Up' or '1Password' into likely ATS slug"""
    slug = name.lower().strip()
    slug = slug.replace(' ', '').replace('.', '').replace(',', '')
    slug = slug.replace('&', 'and').replace("'", "")
    return slug

def detect_ats(slug):
    for ats_name, url_template in ATS_CHECKS:
        url = url_template.format(slug=slug)
        try:
            r = requests.get(url, headers=HEADERS, timeout=4)
            if r.status_code == 200:
                # quick validation
                if ats_name == 'greenhouse' and '"jobs"' in r.text:
                    return ats_name, url
                if ats_name == 'lever' and r.json():
                    return ats_name, url
                if ats_name == 'ashby' and '"jobPostings"' in r.text:
                    return ats_name, url
        except:
            continue
        time.sleep(0.1)  # be nice
    return None, None

def process_company(slug):
    slug = slug.strip()
    ats, api_url = detect_ats(slug)
    return {
        'slug': slug,
        'company_name': slug.replace('-', ' ').title(),
        'ats_type': ats or '',
        'api_url': api_url or ''
    }



# --- MAIN ---
if __name__ == '__main__':
    with open(INPUT_FILE, 'r', encoding='utf-8') as f:
        companies = [line.strip() for line in f if line.strip()]

    print(f"Checking {len(companies)} companies...")

    results = []
    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as ex:
        for res in ex.map(process_company, companies):
            results.append(res)
            if res['ats_type']:
                print(f"✓ {res['company_name']} → {res['ats_type']}")

    # save to CSV
    with open(OUTPUT_FILE, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=['company_name', 'slug', 'ats_type', 'api_url'])
        writer.writeheader()
        writer.writerows(results)

    print(f"\nDone! Saved to {OUTPUT_FILE}")
    found = sum(1 for r in results if r['ats_type'])
    print(f"ATS found for {found}/{len(companies)} companies")