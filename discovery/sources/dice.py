import requests, time
from bs4 import BeautifulSoup
from config import is_target_title

HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/119.0.0.0"}

def get_job_ids(query, page=1):
    """Step 1: get IDs from search results"""
    url = f"https://www.dice.com/jobs?q={query}&page={page}"
    r = requests.get(url, headers=HEADERS, timeout=15)
    soup = BeautifulSoup(r.text, "html.parser")

    # current cards contain links like /job-detail/<uuid>
    ids = []
    for a in soup.select("a.card-title-link"):
        href = a.get("href", "")
        if "/job-detail/" in href:
            ids.append(href.split("/job-detail/")[-1].split("?")[0])
    return ids

def fetch_detail(job_id):
    """Step 2: your code, with safety checks"""
    url = f"https://www.dice.com/job-detail/{job_id}"
    r = requests.get(url, headers=HEADERS, timeout=15)
    if r.status_code!= 200:
        return None

    soup = BeautifulSoup(r.content, "html.parser")
    title = soup.find("h1", {"data-cy": "jobTitle"})
    company = soup.find(attrs={"data-cy": "companyName"})
    location = soup.find(attrs={"data-cy": "location"})

    return {
        "title": title.get_text(strip=True) if title else "",
        "company": company.get_text(strip=True) if company else "",
        "location": location.get_text(strip=True) if location else "",
        "url": url
    }

def discover_dice_companies():
    companies = []
    seen = set()

    for role in ["data scientist", "analytics engineer", "machine learning engineer"]:
        for page in range(1, 3): # keep it light
            for job_id in get_job_ids(role.replace(" ", "+"), page):
                detail = fetch_detail(job_id)
                if not detail or not is_target_title(detail["title"]):
                    continue

                if detail["company"].lower() not in seen:
                    seen.add(detail["company"].lower())
                    companies.append(detail)
                time.sleep(1.5) # be extra polite on detail pages
    return companies