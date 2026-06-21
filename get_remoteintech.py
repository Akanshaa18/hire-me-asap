import requests
import re
import time

HEADERS = {"User-Agent": "Mozilla/5.0"}

def get_remoteintech_companies():
    url = "https://api.github.com/repos/remoteintech/remote-jobs/contents/src/companies"
    files = requests.get(url, headers=HEADERS).json()
    
    companies = []
    
    for f in files:
        if not f["name"].endswith(".md"):
            continue
            
        remote_slug = f["name"][:-3]  # e.g. "a-1-auto-transport"
        
        # fetch the markdown content
        md = requests.get(f["download_url"], headers=HEADERS, timeout=10).text
        
        # pretty name from frontmatter if available
        name_match = re.search(r'title:\s*"?(.*?)"?\n', md)
        company_name = name_match.group(1) if name_match else remote_slug.replace("-", " ").title()
        
        # --- extract REAL ATS slug ---
        ats_slug = None
        ats_type = None
        
        # 1. Lever: https://jobs.lever.co/company-slug
        lever = re.search(r'jobs\.lever\.co/([a-z0-9-]+)', md, re.I)
        if lever:
            ats_slug = lever.group(1).lower()
            ats_type = 'lever'
        
        # 2. Greenhouse: https://boards.greenhouse.io/company or /embed
        if not ats_slug:
            gh = re.search(r'boards\.greenhouse\.io/(?:embed/)?([a-z0-9-]+)', md, re.I)
            if gh:
                ats_slug = gh.group(1).lower()
                ats_type = 'greenhouse'
        
        # 3. Ashby: https://jobs.ashbyhq.com/company
        if not ats_slug:
            ashby = re.search(r'jobs\.ashbyhq\.com/([a-z0-9-]+)', md, re.I)
            if ashby:
                ats_slug = ashby.group(1).lower()
                ats_type = 'ashby'
        
        # 4. Workday (we'll skip but still capture)
        if not ats_slug:
            wd = re.search(r'([a-z0-9-]+)\.wd\d\.myworkdayjobs\.com', md, re.I)
            if wd:
                ats_slug = wd.group(1).lower()
                ats_type = 'workday'
        
        # fallback to filename slug
        if not ats_slug:
            ats_slug = remote_slug
            ats_type = 'unknown'
        
        companies.append({
            "company_name": company_name,
            "remoteintech_slug": remote_slug,
            "ats_slug": ats_slug,
            "ats_type_guess": ats_type,
            "github_path": f["download_url"]
        })
        
        time.sleep(0.2)  # be nice to GitHub
    
    return companies

# usage
companies = get_remoteintech_companies()
print(f"Found {len(companies)} companies")

# save to CSV for your detector
import csv
with open('companies_real_slugs.csv', 'w', newline='', encoding='utf-8') as f:
    writer = csv.DictWriter(f, fieldnames=['company_name','remoteintech_slug','ats_slug','ats_type_guess','github_path'])
    writer.writeheader()
    writer.writerows(companies)

print("Saved to companies_real_slugs.csv")