import pandas as pd
import requests
import re
import time
from datetime import datetime

HEADERS = {"User-Agent": "Mozilla/5.0"}

def extract_salary(text):
    """Pull salary ranges from job description"""
    if not text:
        return None
    # patterns: $120k-$150k, $120,000 - $150,000, £50k, €60K
    patterns = [
        r'\$?(\d{2,3})[kK]?[-–to]+?\$??(\d{2,3})[kK]',
        r'\$?(\d{3},\d{3})?[-–]?\$?(\d{3},\d{3})',
        r'£?(\d{2,3})[kK]?[-–]?£??(\d{2,3})[kK]',
        r'€?(\d{2,3})[kK]?[-–]?€??(\d{2,3})[kK]',
    ]
    for pat in patterns:
        m = re.search(pat, text)
        if m:
            return f"{m.group(0)}"
    return None

def scrape_greenhouse(slug, company_name):
    url = f"https://boards-api.greenhouse.io/v1/boards/{slug}/jobs"
    try:
        jobs = requests.get(url, headers=HEADERS, timeout=10).json().get('jobs', [])
        out = []
        for j in jobs:
            content = j.get('content', '')
            out.append({
                "id": j['id'],
                "title": j['title'],
                "company_name": company_name,
                "location": {"name": j['location']['name']},
                "content": content[:2000], # trim for size
                "absolute_url": j['absolute_url'],
                "updated_at": j['updated_at'],
                "salary": extract_salary(content + " " + j.get('metadata', '')),
                "ats": "greenhouse"
            })
        return out
    except:
        return []

def scrape_lever(slug, company_name):
    url = f"https://api.lever.co/v0/postings/{slug}?mode=json"
    try:
        jobs = requests.get(url, headers=HEADERS, timeout=10).json()
        out = []
        for j in jobs:
            desc = j.get('description', '')
            out.append({
                "id": j['id'],
                "title": j['text'],
                "company_name": company_name,
                "location": {"name": j['categories'].get('location', 'Remote')},
                "content": desc[:2000],
                "absolute_url": j['hostedUrl'],
                "updated_at": j['createdAt'],
                "salary": extract_salary(desc + " " + j.get('additional', '')),
                "ats": "lever"
            })
        return out
    except:
        return []

def scrape_ashby(slug, company_name):
    url = f"https://api.ashbyhq.com/posting-api/job-board/{slug}"
    try:
        data = requests.get(url, headers=HEADERS, timeout=10).json()
        jobs = data.get('jobs', [])
        out = []
        for j in jobs:
            out.append({
                "id": j['id'],
                "title": j['title'],
                "company_name": company_name,
                "location": {"name": j.get('locationName', 'Remote')},
                "content": j.get('descriptionPlain', '')[:2000],
                "absolute_url": j['jobUrl'],
                "updated_at": j['updatedAt'],
                "salary": j.get('compensation', {}).get('salaryRange') or extract_salary(j.get('descriptionPlain','')),
                "ats": "ashby"
            })
        return out
    except:
        return []

# --- MAIN ---
df = pd.read_csv('companies_with_ats.csv')
df = df[df['ats_type'].isin(['greenhouse','lever','ashby'])]

raw_greenhouse_jobs = [] # we'll store ALL jobs here

for _, row in df.iterrows():
    slug = row['slug']
    name = row['company_name']
    ats = row['ats_type']

    if ats == 'greenhouse':
        jobs = scrape_greenhouse(slug, name)
    elif ats == 'lever':
        jobs = scrape_lever(slug, name)
    elif ats == 'ashby':
        jobs = scrape_ashby(slug, name)
    else:
        jobs = []

    raw_greenhouse_jobs.extend(jobs)
    print(f"{name} ({ats}): {len(jobs)} jobs")
    time.sleep(0.3)

print(f"\nTotal jobs scraped: {len(raw_greenhouse_jobs)}")

# save
import json
with open('raw_jobs.json', 'w') as f:
    json.dump(raw_greenhouse_jobs, f, indent=2)

# also to csv for quick view
pd.DataFrame(raw_greenhouse_jobs).to_csv('raw_jobs.csv', index=False)