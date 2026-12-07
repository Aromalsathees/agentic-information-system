from .scrapers.technopark_scraper import fetch_technopark_jobs

def fecth_infopark_jobs():

    all_jobs = []

    # Infopark jobs
    try:
        infopark_jobs = fetch_infopark_jobs()
        all_jobs.extend(infopark_jobs)

    except Exception as error:
        print("Infopark error:", error)

    # Technopark jobs
    try:
        technopark_jobs = fetch_technopark_jobs()
        all_jobs.extend(technopark_jobs)

    except Exception as error:
        print("Technopark error:", error)

    # Remove duplicate jobs
    unique_jobs = {}

    for job in all_jobs:

        key = (
            job.get("title", "").lower().strip(),
            job.get("company", "").lower().strip()
        )

        unique_jobs[key] = job

    return list(unique_jobs.values())



def fetch_all_jobs():

    infopark_jobs = fetch_infopark_jobs()

    technopark_jobs = fetch_technopark_jobs()

    all_jobs = infopark_jobs + technopark_jobs

    return all_jobs
    
    
# import requests
# from bs4 import BeautifulSoup
# from urllib.parse import urljoin
# from datetime import datetime, date
# import re

# URLS = {
#     "Phase 1": "https://infopark.in/companies-job/infopark-kochi-phase-1",
#     "Phase 2": "https://infopark.in/companies-job/infopark-kochi-phase-2"
# }

# HEADERS = {
#     "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120.0 Safari/537.36"
# }

# session = requests.Session()
# session.headers.update(HEADERS)


# def clean_text(value):
#     return re.sub(r"\s+", " ", value).strip()


# def parse_date(value):
#     value = clean_text(value)

#     formats = [
#         "%d-%m-%Y",
#         "%d/%m/%Y",
#         "%d %b %Y",
#         "%d %B %Y",
#         "%d-%b-%Y",
#         "%Y-%m-%d"
#     ]

#     for fmt in formats:
#         try:
#             return datetime.strptime(value, fmt).date()
#         except ValueError:
#             continue

#     return None


# def get_job_description(job_url):
#     try:
#         response = session.get(job_url, timeout=8)
#         response.raise_for_status()

#         soup = BeautifulSoup(response.text, "html.parser")

#         for element in soup([
#             "script", "style", "nav",
#             "footer", "header"
#         ]):
#             element.decompose()

#         main = soup.find("main")

#         if main:
#             content = main.get_text(" ", strip=True)
#         else:
#             content = soup.body.get_text(" ", strip=True) if soup.body else ""

#         return clean_text(content)[:5000]

#     except requests.RequestException as error:
#         print("Description error:", error)
#         return ""


# def extract_jobs(url, phase):

#     jobs = []

#     try:
#         print(f"Fetching {phase}...")

#         response = session.get(url, timeout=12)
#         response.raise_for_status()

#         soup = BeautifulSoup(response.text, "html.parser")

#         tables = soup.find_all("table")
#         table = None

#         for current_table in tables:
#             headers = clean_text(
#                 current_table.get_text(" ", strip=True)
#             ).lower()

#             if (
#                 "date of posting" in headers
#                 and "job title" in headers
#                 and "company name" in headers
#             ):
#                 table = current_table
#                 break

#         if not table:
#             print(f"Job table not found: {phase}")
#             return jobs

#         for row in table.find_all("tr"):

#             cells = row.find_all("td")

#             if len(cells) < 4:
#                 continue

#             posted_date = clean_text(cells[0].get_text(" ", strip=True))
#             title = clean_text(cells[1].get_text(" ", strip=True))
#             company = clean_text(cells[2].get_text(" ", strip=True))
#             deadline = clean_text(cells[3].get_text(" ", strip=True))

#             # Find the actual job detail link
#             links = row.find_all("a", href=True)

#             job_url = ""

#             for link in links:
#                 candidate = urljoin(url, link["href"])

#                 if "/company-jobs/details/" in candidate:
#                     job_url = candidate
#                     break

#             if not job_url:
#                 continue

#             if not title or not company:
#                 continue

#             if title.lower() in ["details", "view", "read more"]:
#                 continue

#             posted = parse_date(posted_date)
#             last_date = parse_date(deadline)

#             today = date.today()

#             if last_date:
#                 status = "EXPIRED" if last_date < today else "ACTIVE"
#             else:
#                 status = "UNKNOWN"

#             if posted == today:
#                 category = "TODAY"
#             elif posted and 0 <= (today - posted).days <= 7:
#                 category = "THIS_WEEK"
#             else:
#                 category = "OLDER"

#             jobs.append({
#                 "title": title,
#                 "company": company,
#                 "location": "Infopark Kochi",
#                 "phase": phase,
#                 "posted_date": posted_date,
#                 "deadline": deadline,
#                 "status": status,
#                 "category": category,
#                 "description": "",
#                 "job_link": job_url
#             })

#         print(f"{phase}: {len(jobs)} jobs found")

#     except requests.RequestException as error:
#         print(f"{phase} request error: {error}")

#     except Exception as error:
#         print(f"{phase} scraping error: {error}")

#     return jobs


# def fetch_all_jobs():

#     all_jobs = []

#     for phase, url in URLS.items():

#         jobs = extract_jobs(url, phase)
#         all_jobs.extend(jobs)

#     # Remove duplicate job links
#     unique_jobs = {}

#     for job in all_jobs:
#         unique_jobs[job["job_link"]] = job

#     result = list(unique_jobs.values())

#     print("Total jobs fetched:", len(result))

#     return result


# def fetch_job_details(job_url):

#     return get_job_description(job_url)