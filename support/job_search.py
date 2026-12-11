
import os
import re
import json
import requests

from datetime import datetime, timedelta, date
from concurrent.futures import ThreadPoolExecutor, as_completed

from dotenv import load_dotenv
from langchain_core.tools import tool


load_dotenv()

SERPAPI_KEY = os.getenv("SERPAPI_KEY")


# --------------------------------------------------
# 1. LOCATIONS
# --------------------------------------------------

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
    "Hyderabad, Telangana",
]

LOCATION_MAP = {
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
    "chennai": "Chennai, Tamil Nadu",
    "coimbatore": "Coimbatore, Tamil Nadu",
    "hyderabad": "Hyderabad, Telangana",
}


# --------------------------------------------------
# 2. DETECT JOB KEYWORD
# --------------------------------------------------

JOB_KEYWORDS = {
    "full stack": "Full Stack Developer",
    "software developer": "Software Developer",
    "software engineer": "Software Engineer",
    "web developer": "Web Developer",
    "django": "Django Developer",
    "python": "Python Developer",
    "react": "React Developer",
    "frontend": "Frontend Developer",
    "front end": "Frontend Developer",
    "backend": "Backend Developer",
    "back end": "Backend Developer",
    "node.js": "Node.js Developer",
    "nodejs": "Node.js Developer",
    "javascript": "JavaScript Developer",
    "java": "Java Developer",
    "data analyst": "Data Analyst",
    "data scientist": "Data Scientist",
    "machine learning": "Machine Learning Engineer",
    "artificial intelligence": "AI Engineer",
    "ai engineer": "AI Engineer",
    "software tester": "Software Tester",
    "automation tester": "Automation Tester",
    "testing": "Software Tester",
    "devops": "DevOps Engineer",
    "ui ux": "UI UX Designer",
    "ui/ux": "UI UX Designer",
    "cyber security": "Cyber Security Engineer",
}


def detect_keyword(message):

    message = message.lower()

    for key in sorted(JOB_KEYWORDS, key=len, reverse=True):

        if key == "java":
            if re.search(r"\bjava\b", message):
                return JOB_KEYWORDS[key]
            continue

        if key == "ai engineer":
            if re.search(r"\bai engineer\b", message):
                return JOB_KEYWORDS[key]
            continue

        if key in ["node.js", "nodejs"]:
            if key in message:
                return JOB_KEYWORDS[key]
            continue

        if key in message:
            return JOB_KEYWORDS[key]

    return "Software Developer" if "developer" in message else "IT Jobs"


# --------------------------------------------------
# 3. DETECT LOCATION
# --------------------------------------------------

def detect_location(message):

    message = message.lower()

    for key, value in LOCATION_MAP.items():

        if re.search(r"\b" + re.escape(key) + r"\b", message):
            return value

    return None


# --------------------------------------------------
# 4. DETECT FRESHER REQUEST
# --------------------------------------------------

def is_fresher_request(message):

    message = message.lower()

    keywords = [
        "fresher",
        "freshers",
        "entry level",
        "entry-level",
        "junior",
        "internship",
        "intern",
        "no experience",
        "without experience",
        "0-1 year",
        "0 to 1 year",
    ]

    return any(word in message for word in keywords)


# --------------------------------------------------
# 5. CHECK FRESHER JOB
# --------------------------------------------------

def is_fresher_job(title, description):

    text = (title + " " + description).lower()

    keywords = [
        "fresher",
        "freshers",
        "entry level",
        "entry-level",
        "junior developer",
        "junior software",
        "intern",
        "internship",
        "graduate trainee",
        "graduate engineer trainee",
        "new graduate",
        "recent graduate",
        "0-1 year",
        "0 to 1 year",
        "0-2 years",
        "0 to 2 years",
        "no experience",
    ]

    return any(word in text for word in keywords)


# --------------------------------------------------
# 6. EXTRACT EXPERIENCE
# --------------------------------------------------

def extract_experience(text):

    if not text:
        return "Not specified"

    text = text.lower()

    patterns = [
        r"(\d+\s*(?:-|–|to)\s*\d+\s*years?)\s*(?:of\s*)?experience",
        r"(\d+\+?\s*years?)\s*(?:of\s*)?experience",
        r"(\d+\s*(?:-|–|to)\s*\d+\s*yrs?)",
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
        "graduate trainee",
    ]):
        return "Fresher / Entry Level"

    return "Not specified"


# --------------------------------------------------
# 7. EXPERIENCE FILTER
# --------------------------------------------------

def is_experience_eligible(experience, text):

    text = text.lower()
    experience = experience.lower()

    if any(word in text for word in [
        "fresher",
        "freshers",
        "entry level",
        "entry-level",
        "no experience",
        "graduate trainee",
        "new graduate",
    ]):
        return True

    if experience == "not specified":
        return False

    match = re.search(
        r"(\d+)\s*(?:-|–|to)\s*(\d+)",
        experience
    )

    if match:

        minimum = int(match.group(1))
        maximum = int(match.group(2))

        return minimum <= 1 and maximum <= 2

    match = re.search(r"(\d+)\+?", experience)

    if match:

        years = int(match.group(1))

        return years <= 1

    return False


# --------------------------------------------------
# 8. CHECK JOB TITLE RELEVANCE
# --------------------------------------------------

def is_relevant_job(title, keyword):

    title = title.lower()
    keyword = keyword.lower()

    if keyword == "it jobs":

        excluded = [
            "clinical data coordinator",
            "data entry",
            "customer support",
            "sales executive",
            "business development",
            "technical support",
            "recruiter",
            "hr executive",
            "security analyst",
        ]

        return not any(word in title for word in excluded)

    role_terms = {

        "software developer": [
            "software developer",
            "software engineer",
            "developer",
            "programmer",
            "full stack",
            "frontend",
            "front end",
            "backend",
            "back end",
            "web developer",
        ],

        "software engineer": [
            "software engineer",
            "software developer",
            "developer",
            "programmer",
        ],

        "python developer": [
            "python",
            "django",
            "backend developer",
        ],

        "django developer": [
            "django",
            "python developer",
        ],

        "react developer": [
            "react",
            "frontend",
            "front end",
        ],

        "frontend developer": [
            "frontend",
            "front end",
            "react developer",
            "ui developer",
        ],

        "backend developer": [
            "backend",
            "back end",
            "python developer",
            "django developer",
            "node.js",
        ],

        "full stack developer": [
            "full stack",
            "fullstack",
        ],

        "java developer": [
            "java developer",
            "java engineer",
            "software engineer",
        ],

        "web developer": [
            "web developer",
            "full stack",
            "frontend developer",
            "backend developer",
        ],

        "data analyst": [
            "data analyst",
            "business analyst",
            "analytics analyst",
        ],

        "data scientist": [
            "data scientist",
            "data science",
        ],

        "machine learning engineer": [
            "machine learning",
            "ml engineer",
            "ai engineer",
        ],

        "ai engineer": [
            "ai engineer",
            "artificial intelligence",
            "machine learning engineer",
            "generative ai",
        ],

        "software tester": [
            "software tester",
            "qa engineer",
            "quality assurance",
            "testing engineer",
        ],

        "automation tester": [
            "automation tester",
            "automation testing",
            "qa automation",
        ],

        "devops engineer": [
            "devops",
            "site reliability engineer",
        ],

        "ui ux designer": [
            "ui designer",
            "ux designer",
            "ui/ux",
            "ui ux",
        ],

        "cyber security engineer": [
            "cyber security",
            "cybersecurity",
            "security engineer",
        ],

        "node.js developer": [
            "node.js",
            "nodejs",
            "node developer",
        ],

        "javascript developer": [
            "javascript",
            "frontend developer",
            "web developer",
        ],
    }

    terms = role_terms.get(keyword, [keyword])

    return any(term in title for term in terms)


# --------------------------------------------------
# 9. PARSE POSTED DATE
# --------------------------------------------------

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
        "minute ago",
        "minutes ago",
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
            return datetime.strptime(text, fmt).date()

        except ValueError:
            continue

    return None


# --------------------------------------------------
# 10. EXTRACT APPLICATION DEADLINE
# --------------------------------------------------

def extract_deadline(description):

    if not description:
        return None

    patterns = [
        r"(?:last date to apply|application deadline|apply before|apply by|closing date|deadline|applications close|last date)[\s:,-]*(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})",

        r"(?:last date to apply|application deadline|apply before|apply by|closing date|deadline|applications close|last date)[\s:,-]*(\d{1,2}\s+[A-Za-z]+\s+\d{4})",

        r"(?:last date to apply|application deadline|apply before|apply by|closing date|deadline|applications close|last date)[\s:,-]*([A-Za-z]+\s+\d{1,2},?\s+\d{4})",
    ]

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

    for pattern in patterns:

        match = re.search(
            pattern,
            description,
            re.IGNORECASE
        )

        if match:

            deadline_text = match.group(1)

            for fmt in formats:

                try:
                    return datetime.strptime(
                        deadline_text,
                        fmt
                    ).date()

                except ValueError:
                    continue

    return None


# --------------------------------------------------
# 11. CHECK JOB VALIDITY
# --------------------------------------------------

def check_job_validity(posted_text, deadline):

    today = date.today()

    posted_date = parse_posted_date(posted_text)

    if posted_date and posted_date > today:
        return False, "Invalid posting date"

    if deadline and deadline < today:
        return False, "Expired"

    if deadline and deadline >= today:
        return True, "Active Deadline"

    if posted_date:

        days_old = (today - posted_date).days

        if 0 <= days_old <= 7:
            return True, "Recently Posted"

        return False, "Old Job"

    return False, "Date Not Verified"


# --------------------------------------------------
# 12. FETCH GOOGLE JOBS
# --------------------------------------------------

def fetch_google_jobs(keyword, location, fresher_only=False):

    if not SERPAPI_KEY:
        print("SERPAPI_KEY missing")
        return []

    search_query = keyword

    if fresher_only:
        search_query += " fresher entry level graduate"

    params = {
        "engine": "google_jobs",
        "q": search_query,
        "location": location,
        "gl": "in",
        "hl": "en",
        "api_key": SERPAPI_KEY,
    }

    try:

        print(f"Searching jobs: {search_query} in {location}")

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

        raw_jobs = data.get("jobs_results", [])

        print(f"Raw jobs received from {location}: {len(raw_jobs)}")

        for item in raw_jobs:

            title = item.get("title", "Not specified")

            company = item.get("company_name", "Not specified")

            job_location = item.get("location", location)

            description = item.get("description", "")

            extensions = item.get("detected_extensions", {})

            posted_date = extensions.get(
                "posted_at",
                "Not specified"
            )

            experience = extract_experience(
                description + " " + title
            )

            # Check role relevance

            if not is_relevant_job(title, keyword):
                continue

            # Fresher filtering

            if fresher_only:

                if not is_fresher_job(title, description):

                    if not is_experience_eligible(
                        experience,
                        title + " " + description
                    ):
                        continue

            # Check deadline and posting date

            deadline = extract_deadline(description)

            valid, status = check_job_validity(
                posted_date,
                deadline
            )

            if not valid:
                continue

            # Extract application link

            apply_options = item.get("apply_options", [])

            apply_link = None
            apply_source = None

            for option in apply_options:

                link = option.get("link")

                if link and link.startswith("https://"):

                    apply_link = link

                    apply_source = option.get(
                        "title",
                        "Application Website"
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


# --------------------------------------------------
# 13. PARALLEL SEARCH
# --------------------------------------------------

def parallel_search(keyword, locations, fresher_only):

    all_jobs = []

    print("\nStarting parallel search...")

    with ThreadPoolExecutor(max_workers=4) as executor:

        future_to_city = {

            executor.submit(
                fetch_google_jobs,
                keyword,
                city,
                fresher_only
            ): city

            for city in locations
        }

        for future in as_completed(future_to_city):

            city = future_to_city[future]

            try:

                results = future.result()

                print(f"{city}: {len(results)} jobs")

                all_jobs.extend(results)

            except Exception as error:

                print(f"Error searching {city}: {error}")

    return all_jobs


# --------------------------------------------------
# 14. REMOVE DUPLICATE JOBS
# --------------------------------------------------

def remove_duplicate_jobs(jobs):

    unique_jobs = []

    seen = set()

    for job in jobs:

        key = (
            job["title"].lower().strip(),
            job["company"].lower().strip(),
            job["location"].lower().strip()
        )

        if key not in seen:

            seen.add(key)

            unique_jobs.append(job)

    return unique_jobs


# --------------------------------------------------
# 15. MAIN JOB SEARCH
# --------------------------------------------------

def search_jobs(message):

    message_lower = message.lower()

    keyword = detect_keyword(message)

    location = detect_location(message)

    fresher_only = is_fresher_request(message)

    wants_south_india = any(word in message_lower for word in [
        "south india",
        "south indian",
        "all south india",
    ])

    # Decide locations

    if location:

        search_locations = [location]

    elif wants_south_india:

        search_locations = KERALA_CITIES[:4] + SOUTH_INDIA_CITIES

    elif "kerala" in message_lower:

        search_locations = KERALA_CITIES[:4]

    else:

        search_locations = KERALA_CITIES[:4]

    # Search selected locations simultaneously

    all_jobs = parallel_search(
        keyword,
        search_locations,
        fresher_only
    )

    print("\nSelected location search completed.")

    print("Total jobs:", len(all_jobs))

    # Expand search to South India when appropriate

    if (
        not location
        and "kerala" not in message_lower
        and not wants_south_india
        and len(all_jobs) < 8
    ):

        print("\nExpanding search to South India...")

        south_jobs = parallel_search(
            keyword,
            SOUTH_INDIA_CITIES,
            fresher_only
        )

        all_jobs.extend(south_jobs)

    # Remove duplicates

    unique_jobs = remove_duplicate_jobs(all_jobs)

    # Kerala jobs first, then active deadlines

    unique_jobs.sort(
        key=lambda job: (
            "kerala" not in job["location"].lower(),
            job["job_status"] != "Active Deadline",
        )
    )

    print("\nTotal unique jobs:", len(unique_jobs))

    return unique_jobs[:30]


# --------------------------------------------------
# 16. LANGCHAIN TOOL
# --------------------------------------------------

@tool("search_it_jobs")
def search_it_jobs(message: str) -> str:
    """
    Search current IT and software development job openings
    using Google Jobs through SerpAPI.

    Use this tool whenever the user asks about:

    - IT jobs
    - Software developer jobs
    - Software engineer jobs
    - Python developer jobs
    - Django developer jobs
    - React developer jobs
    - Full stack developer jobs
    - Frontend or backend developer jobs
    - Fresher jobs
    - Entry-level jobs
    - Internship opportunities
    - Jobs in Kerala
    - Jobs in South India
    - Jobs in a specific city

    Pass the user's original job search query as the message.
    """

    try:

        jobs = search_jobs(message)

        result = {
            "total_jobs": len(jobs),
            "search_query": message,
            "jobs": jobs,
        }

        return json.dumps(result, ensure_ascii=False)

    except Exception as error:

        print("Search tool error:", error)

        return json.dumps({
            "total_jobs": 0,
            "search_query": message,
            "jobs": [],
            "error": str(error),
        }, ensure_ascii=False)
