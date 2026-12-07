import os
import re
import json
import requests

from datetime import datetime, timedelta, date
from dotenv import load_dotenv
from langchain_core.tools import tool

load_dotenv()

SERPAPI_KEY = os.getenv("SERPAPI_KEY")

# ----------------------------------
# 1. LOCATIONS
# ----------------------------------

KERALA_CITIES = [
    "Kochi, Kerala",
    "Thiruvananthapuram, Kerala",
    "Kozhikode, Kerala",
    "Thrissur, Kerala",
    "Kollam, Kerala",
    "Infopark Kochi, Kerala",
    "Technopark Trivandrum, Kerala",
]

SOUTH_INDIA_CITIES = [
    "Chennai, Tamil Nadu",
    "Coimbatore, Tamil Nadu",
    "Bangalore, Karnataka",
    "Mysore, Karnataka",
    "Hyderabad, Telangana",
    "Visakhapatnam, Andhra Pradesh",
    "Vijayawada, Andhra Pradesh",
    "Puducherry, India",
]


# ----------------------------------
# 2. DETECT JOB KEYWORD
# ----------------------------------

def detect_keyword(message):

    message = message.lower()

    keywords = {
        "python": "Python Developer",
        "django": "Django Developer",
        "react": "React Developer",
        "frontend": "Frontend Developer",
        "backend": "Backend Developer",
        "full stack": "Full Stack Developer",
        "java": "Java Developer",
        "data analyst": "Data Analyst",
        "machine learning": "Machine Learning Engineer",
        "ai": "AI Engineer",
        "software tester": "Software Tester",
        "testing": "Software Tester",
        "devops": "DevOps Engineer",
        "web developer": "Web Developer",
        "ui ux": "UI UX Designer",
    }

    for key, value in keywords.items():

        if key in message:
            return value

    return "IT Jobs"


# ----------------------------------
# 3. DETECT LOCATION
# ----------------------------------

def detect_location(message):

    message = message.lower()

    locations = {
        "kochi": "Kochi, Kerala",
        "ernakulam": "Kochi, Kerala",
        "infopark": "Infopark Kochi, Kerala",
        "trivandrum": "Thiruvananthapuram, Kerala",
        "thiruvananthapuram": "Thiruvananthapuram, Kerala",
        "technopark": "Technopark Trivandrum, Kerala",
        "calicut": "Kozhikode, Kerala",
        "kozhikode": "Kozhikode, Kerala",
        "thrissur": "Thrissur, Kerala",
        "kollam": "Kollam, Kerala",
        "bangalore": "Bangalore, Karnataka",
        "bengaluru": "Bangalore, Karnataka",
        "mysore": "Mysore, Karnataka",
        "chennai": "Chennai, Tamil Nadu",
        "coimbatore": "Coimbatore, Tamil Nadu",
        "hyderabad": "Hyderabad, Telangana",
        "visakhapatnam": "Visakhapatnam, Andhra Pradesh",
        "vijayawada": "Vijayawada, Andhra Pradesh",
        "puducherry": "Puducherry, India",
    }

    for key, value in locations.items():

        if key in message:
            return value

    return None


# ----------------------------------
# 4. FRESHER DETECTION
# ----------------------------------

def is_fresher_request(message):

    message = message.lower()

    words = [
        "fresher",
        "freshers",
        "entry level",
        "entry-level",
        "junior",
        "internship",
        "intern",
        "no experience",
    ]

    return any(word in message for word in words)


def is_fresher_job(title, description):

    text = (title + " " + description).lower()

    keywords = [
        "fresher",
        "freshers",
        "entry level",
        "entry-level",
        "junior developer",
        "intern",
        "internship",
        "graduate trainee",
        "graduate engineer",
        "new graduate",
        "0-1 year",
        "0 to 1 year",
        "0-2 years",
        "0 to 2 years",
        "no experience",
    ]

    return any(word in text for word in keywords)


# ----------------------------------
# 5. EXTRACT EXPERIENCE
# ----------------------------------

def extract_experience(text):

    if not text:
        return "Not specified"

    text = text.lower()

    patterns = [
        r"(\d+\s*[-–to]+\s*\d+\s*years?)\s*(?:of\s*)?experience",
        r"(\d+\+?\s*years?)\s*(?:of\s*)?experience",
        r"(\d+\s*[-–to]+\s*\d+\s*yrs?)",
        r"(\d+\+?\s*yrs?)",
    ]

    for pattern in patterns:

        match = re.search(pattern, text)

        if match:
            return match.group(1)

    if any(word in text for word in [
        "fresher",
        "freshers",
        "entry level",
        "entry-level",
        "no experience",
    ]):
        return "Fresher / Entry Level"

    return "Not specified"


# ----------------------------------
# 6. PARSE POSTED DATE
# ----------------------------------

def parse_posted_date(posted_text):

    if not posted_text:
        return None

    text = posted_text.lower().strip()

    today = date.today()

    if any(word in text for word in [
        "today",
        "just posted",
        "hour ago",
        "hours ago",
    ]):
        return today

    if "yesterday" in text:
        return today - timedelta(days=1)

    match = re.search(
        r"(\d+)\s*(day|week|month)s?\s*ago",
        text
    )

    if match:

        number = int(match.group(1))
        unit = match.group(2)

        if unit == "day":
            return today - timedelta(days=number)

        if unit == "week":
            return today - timedelta(weeks=number)

        if unit == "month":
            return today - timedelta(days=number * 30)

    # Try absolute dates
    formats = [
        "%Y-%m-%d",
        "%d-%m-%Y",
        "%d/%m/%Y",
        "%d %b %Y",
        "%d %B %Y",
        "%b %d, %Y",
        "%B %d, %Y",
    ]

    for fmt in formats:

        try:
            return datetime.strptime(
                posted_text.strip(), fmt
            ).date()

        except ValueError:
            continue

    return None


# ----------------------------------
# 7. EXTRACT APPLICATION DEADLINE
# ----------------------------------

def extract_deadline(description):

    if not description:
        return None

    patterns = [
        r"(?:last date to apply|application deadline|"
        r"apply before|apply by|closing date|deadline|"
        r"applications close|last date)[\s:,-]*"
        r"(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})",

        r"(?:last date to apply|application deadline|"
        r"apply before|apply by|closing date|deadline|"
        r"applications close|last date)[\s:,-]*"
        r"(\d{1,2}\s+[A-Za-z]+\s+\d{4})",

        r"(?:last date to apply|application deadline|"
        r"apply before|apply by|closing date|deadline|"
        r"applications close|last date)[\s:,-]*"
        r"([A-Za-z]+\s+\d{1,2},?\s+\d{4})",
    ]

    for pattern in patterns:

        match = re.search(
            pattern,
            description,
            re.IGNORECASE
        )

        if match:

            deadline_text = match.group(1)

            formats = [
                "%d-%m-%Y",
                "%d/%m/%Y",
                "%d-%m-%y",
                "%d/%m/%y",
                "%d %b %Y",
                "%d %B %Y",
                "%B %d, %Y",
                "%B %d %Y",
                "%b %d, %Y",
            ]

            for fmt in formats:

                try:
                    return datetime.strptime(
                        deadline_text, fmt
                    ).date()

                except ValueError:
                    continue

    return None


# ----------------------------------
# 8. CHECK JOB ELIGIBILITY
# ----------------------------------

def check_job_validity(posted_text, deadline):

    today = date.today()

    posted_date = parse_posted_date(posted_text)

    # Reject future posting dates
    if posted_date and posted_date > today:
        return False, "Invalid posting date"

    # Reject expired application deadlines
    if deadline and deadline < today:
        return False, "Expired"

    # Accept jobs with active application deadlines
    if deadline and deadline >= today:

        return True, "Active Deadline"

    # Accept jobs posted within the last 7 days
    if posted_date:

        days_old = (today - posted_date).days

        if 0 <= days_old <= 7:

            return True, "Recently Posted"

    # Old jobs with unknown deadline are excluded
    return False, "Old or Date Not Verified"


# ----------------------------------
# 9. FETCH GOOGLE JOBS
# ----------------------------------

def fetch_google_jobs(keyword, location, fresher_only=False):

    if not SERPAPI_KEY:
        print("SERPAPI_KEY missing")
        return []

    search_query = keyword

    if fresher_only:
        search_query += " fresher entry level"

    params = {
        "engine": "google_jobs",
        "q": search_query,
        "location": location,
        "gl": "in",
        "hl": "en",
        "api_key": SERPAPI_KEY,
    }

    try:

        print(f"Searching jobs: {keyword} in {location}")

        response = requests.get(
            "https://serpapi.com/search.json",
            params=params,
            timeout=(10, 60)
        )

        response.raise_for_status()

        data = response.json()

        if data.get("error"):
            print("SerpAPI Error:", data["error"])
            return []

        jobs = []

        for item in data.get("jobs_results", []):

            title = item.get("title", "Not specified")
            company = item.get("company_name", "Not specified")
            job_location = item.get("location", location)

            description = item.get("description", "")

            extensions = item.get("detected_extensions", {})

            posted_date = extensions.get(
                "posted_at", "Not specified"
            )

            experience = extract_experience(
                description + " " + title
            )

            if fresher_only:

                if not is_fresher_job(title, description):
                    continue

            deadline = extract_deadline(description)

            valid, status = check_job_validity(
                posted_date,
                deadline
            )

            if not valid:
                continue

            apply_options = item.get("apply_options", [])

            apply_link = None
            apply_source = None

            for option in apply_options:

                link = option.get("link")

                if link and link.startswith("https://"):
                    apply_link = link
                    apply_source = option.get(
                        "title", "Application Website"
                    )
                    break

            jobs.append({

                "title": title,
                "company": company,
                "location": job_location,
                "experience": experience,
                "posted_date": posted_date,

                "deadline": (
                    deadline.isoformat()
                    if deadline else "Not specified"
                ),

                "deadline_status": (
                    "Active" if deadline else "Unknown"
                ),

                "job_status": status,
                "description": description[:1200],
                "apply_link": apply_link,
                "apply_source": apply_source,
                "source": item.get("via", "Google Jobs"),

            })

        print(f"Valid jobs found: {len(jobs)}")

        return jobs

    except requests.exceptions.Timeout:

        print(f"Timeout while searching: {location}")
        return []

    except requests.exceptions.RequestException as error:

        print("Google Jobs API Error:", error)
        return []

    except Exception as error:

        print("Job Processing Error:", error)
        return []


# ----------------------------------
# 10. MAIN JOB SEARCH
# ----------------------------------

def search_jobs(message):

    keyword = detect_keyword(message)

    location = detect_location(message)

    fresher_only = is_fresher_request(message)

    message_lower = message.lower()

    all_jobs = []

    # If user specifies location
    if location:

        search_locations = [
            "Kochi, Kerala",
            "Thiruvananthapuram, Kerala",
            "Kozhikode, Kerala",
        ]

    # If user requests all South Indian jobs
    elif any(word in message_lower for word in [
        "south india",
        "south indian",
        "all south india",
    ]):

        search_locations = (
            KERALA_CITIES[:4] + SOUTH_INDIA_CITIES
        )

    else:

        # Kerala priority
        search_locations = KERALA_CITIES[:4]

    # First search
    for city in search_locations:

        results = fetch_google_jobs(
            keyword,
            city,
            fresher_only
        )

        all_jobs.extend(results)

        if len(all_jobs) >= 20:
            break

    # Expand to South India if Kerala results are low
    if not location and len(all_jobs) < 8:

        for city in SOUTH_INDIA_CITIES:

            results = fetch_google_jobs(
                keyword,
                city,
                fresher_only
            )

            all_jobs.extend(results)

            if len(all_jobs) >= 20:
                break

    # Remove duplicate jobs
    unique_jobs = []

    seen = set()

    for job in all_jobs:

        key = (
            job["title"].lower(),
            job["company"].lower(),
            job["location"].lower()
        )

        if key not in seen:

            seen.add(key)

            unique_jobs.append(job)

    # Kerala jobs first
    unique_jobs.sort(
        key=lambda job: (
            "kerala" not in job["location"].lower(),
            job["job_status"] != "Active Deadline",
        )
    )

    return unique_jobs[:30]


# ----------------------------------
# 11. LANGCHAIN TOOL
# ----------------------------------
