import os
import re
import time
import requests

from datetime import datetime, timedelta, date
from concurrent.futures import ThreadPoolExecutor, as_completed
from difflib import SequenceMatcher, get_close_matches

from dotenv import load_dotenv

load_dotenv()

SERPAPI_KEY = os.getenv("SERPAPI_KEY")

CACHE_TTL_SECONDS = 300
_JOB_CACHE = {}


# --------------------------------------------------
# 1. LOCATIONS (VALID GOOGLE JOBS CITIES ONLY)
# --------------------------------------------------

KERALA_CITIES = [
    "Kochi, Kerala",
    "Thiruvananthapuram, Kerala",
    "Kozhikode, Kerala",
    "Thrissur, Kerala",
    "Kollam, Kerala",
    "Kannur, Kerala",
    "Palakkad, Kerala",
    "Kottayam, Kerala",
    "Alappuzha, Kerala",
]

SOUTH_INDIA_CITIES = [
    "Chennai, Tamil Nadu",
    "Coimbatore, Tamil Nadu",
    "Bengaluru, Karnataka",
    "Hyderabad, Telangana",
]

KERALA_MATCH_TERMS = [
    "kerala",
    "kochi",
    "cochin",
    "ernakulam",
    "infopark",
    "kakkanad",
    "trivandrum",
    "thiruvananthapuram",
    "technopark",
    "kazhakkoottam",
    "calicut",
    "kozhikode",
    "cyberpark",
    "thrissur",
    "koratty",
    "kollam",
    "alappuzha",
    "kannur",
    "palakkad",
    "kottayam",
    "malappuram",
    "pathanamthitta",
    "idukki",
    "kasaragod",
    "wayanad",
]

LOCATION_MAP = {
    "kochi": "Kochi, Kerala",
    "cochin": "Kochi, Kerala",
    "ernakulam": "Kochi, Kerala",
    "infopark": "Kochi, Kerala",
    "kakkanad": "Kochi, Kerala",
    "trivandrum": "Thiruvananthapuram, Kerala",
    "thiruvananthapuram": "Thiruvananthapuram, Kerala",
    "technopark": "Thiruvananthapuram, Kerala",
    "calicut": "Kozhikode, Kerala",
    "kozhikode": "Kozhikode, Kerala",
    "cyberpark": "Kozhikode, Kerala",
    "thrissur": "Thrissur, Kerala",
    "koratty": "Thrissur, Kerala",
    "kollam": "Kollam, Kerala",
    "kannur": "Kannur, Kerala",
    "palakkad": "Palakkad, Kerala",
    "kottayam": "Kottayam, Kerala",
    "alappuzha": "Alappuzha, Kerala",
    "bangalore": "Bengaluru, Karnataka",
    "bengaluru": "Bengaluru, Karnataka",
    "chennai": "Chennai, Tamil Nadu",
    "coimbatore": "Coimbatore, Tamil Nadu",
    "hyderabad": "Hyderabad, Telangana",
}


def is_kerala_location(loc_text):
    text = (loc_text or "").lower()
    return any(term in text for term in KERALA_MATCH_TERMS)


# --------------------------------------------------
# 2. DETECT ANY IT JOB KEYWORD, QUERIES & DATE FILTER
# --------------------------------------------------

JOB_KEYWORDS = {
    "full stack": "Full Stack Developer",
    "fullstack": "Full Stack Developer",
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
    "typescript": "TypeScript Developer",
    "java": "Java Developer",
    "spring boot": "Spring Boot Developer",
    "mern": "MERN Stack Developer",
    "mean": "MEAN Stack Developer",
    "php": "PHP Developer",
    "laravel": "Laravel Developer",
    "dotnet": ".NET Developer",
    ".net": ".NET Developer",
    "c#": "C# Developer",
    "flutter": "Flutter Developer",
    "android": "Android Developer",
    "ios": "iOS Developer",
    "data analyst": "Data Analyst",
    "data scientist": "Data Scientist",
    "machine learning": "Machine Learning Engineer",
    "artificial intelligence": "AI Engineer",
    "ai engineer": "AI Engineer",
    "power bi": "Power BI Developer",
    "tableau": "Tableau Developer",
    "sql": "SQL Developer",
    "software tester": "Software Tester",
    "automation tester": "Automation Tester",
    "testing": "Software Tester",
    "qa": "QA Engineer",
    "devops": "DevOps Engineer",
    "cloud": "Cloud Engineer",
    "aws": "AWS Cloud Engineer",
    "azure": "Azure Cloud Engineer",
    "sap": "SAP Consultant",
    "salesforce": "Salesforce Developer",
    "ui ux": "UI UX Designer",
    "ui/ux": "UI UX Designer",
    "cyber security": "Cyber Security Engineer",
    "cybersecurity": "Cyber Security Engineer",
}

NOISE_WORDS = {
    "job", "jobs", "vacancy", "vacancies", "opening", "openings", "hiring",
    "fresher", "freshers", "entry", "level", "junior", "intern", "internship",
    "trainee", "experience", "exp", "year", "years", "yr", "yrs",
    "in", "at", "for", "from", "with", "and", "or", "the", "a", "an",
    "kerala", "south", "india", "today", "week", "month", "innu",
    "kochi", "cochin", "ernakulam", "infopark", "kakkanad",
    "trivandrum", "thiruvananthapuram", "technopark",
    "calicut", "kozhikode", "cyberpark", "thrissur", "koratty",
    "kollam", "kannur", "palakkad", "kottayam", "alappuzha",
    "bangalore", "bengaluru", "chennai", "coimbatore", "hyderabad",
}


def detect_keyword(message):
    message_lower = message.lower()

    for key in sorted(JOB_KEYWORDS, key=len, reverse=True):
        if key == "java":
            if re.search(r"\bjava\b", message_lower):
                return JOB_KEYWORDS[key]
            continue

        if key == "ai engineer":
            if re.search(r"\bai engineer\b", message_lower):
                return JOB_KEYWORDS[key]
            continue

        if key == "qa":
            if re.search(r"\bqa\b", message_lower):
                return JOB_KEYWORDS[key]
            continue

        if key in ["node.js", "nodejs"]:
            if key in message_lower:
                return JOB_KEYWORDS[key]
            continue

        if key in message_lower:
            return JOB_KEYWORDS[key]

    # Typo fallback against known IT keywords (e.g. "data anaylst" -> "Data Analyst")
    words = re.findall(r"[a-z0-9.+#-]+", message_lower)
    candidates = []
    for n in (2, 1):
        for i in range(len(words) - n + 1):
            candidates.append(" ".join(words[i : i + n]))

    best_key = None
    best_ratio = 0.0
    for cand in candidates:
        matches = get_close_matches(cand, JOB_KEYWORDS.keys(), n=1, cutoff=0.78)
        if matches:
            matched_key = matches[0]
            ratio = SequenceMatcher(None, cand, matched_key).ratio()
            if ratio > best_ratio:
                best_ratio = ratio
                best_key = matched_key

    if best_key:
        return JOB_KEYWORDS[best_key]

    # Dynamic IT role extraction for any stack/role not explicitly listed in JOB_KEYWORDS
    cleaned_words = [
        w for w in words
        if w not in NOISE_WORDS and not re.fullmatch(r"\d+", w)
    ]
    if cleaned_words:
        dynamic_role = " ".join(cleaned_words[:4]).strip()
        if len(dynamic_role) >= 2:
            return dynamic_role.title()

    return "IT Jobs"


def build_search_queries(message, keyword, fresher_only):
    msg_lower = message.lower()
    suffix = " fresher" if fresher_only else ""

    role_expansions = {
        "Data Analyst": [
            f"Data Analyst{suffix}",
            f"Business Analyst junior{suffix}" if not fresher_only else "Business Analyst junior",
        ],
        "Data Scientist": [
            f"Data Scientist{suffix}",
            f"Machine Learning junior{suffix}" if not fresher_only else "Machine Learning junior",
        ],
        "Python Developer": [
            f"Python Developer{suffix}",
            f"Django Developer{suffix}",
        ],
        "Django Developer": [
            f"Django Developer{suffix}",
            f"Python Developer{suffix}",
        ],
        "React Developer": [
            f"React Developer{suffix}",
            f"Frontend Developer{suffix}",
        ],
        "Frontend Developer": [
            f"Frontend Developer{suffix}",
            f"React Developer{suffix}",
        ],
        "Backend Developer": [
            f"Backend Developer{suffix}",
            f"Python Developer{suffix}",
        ],
        "Full Stack Developer": [
            f"Full Stack Developer{suffix}",
            f"MERN Stack Developer{suffix}",
        ],
        "Software Tester": [
            f"Software Tester{suffix}",
            f"QA Engineer{suffix}",
        ],
        "Automation Tester": [
            f"Automation Tester{suffix}",
            f"QA Engineer{suffix}",
        ],
        "QA Engineer": [
            f"QA Engineer{suffix}",
            f"Software Tester{suffix}",
        ],
    }

    if keyword in role_expansions:
        return role_expansions[keyword]

    if keyword != "IT Jobs":
        return [
            f"{keyword}{suffix}",
            f"Junior {keyword}" if "junior" not in keyword.lower() else f"{keyword} fresher",
        ]

    if fresher_only or "it" in msg_lower or "job" in msg_lower:
        return [
            "Software Developer fresher",
            "Junior Software Engineer trainee",
        ]

    return ["Software Developer"]


def detect_date_chip(message):
    msg = message.lower()
    if any(word in msg for word in ["today", "innu", "e day", "ee day", "24 hours"]):
        return "date_posted:today", 1
    return "date_posted:month", 30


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
# 4. DETECT FRESHER REQUEST (0-1 YEAR)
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
        "trainee",
        "no experience",
        "without experience",
        "0-1",
        "0 to 1",
    ]

    return any(word in message for word in keywords)


# --------------------------------------------------
# 5. EXTRACT & VALIDATE 0-1 YEAR EXPERIENCE
# --------------------------------------------------

def extract_experience(text):
    if not text:
        return "0-1 Year / Fresher"

    text_lower = text.lower()

    patterns = [
        r"(\d+\s*(?:-|–|to)\s*\d+\s*years?)\s*(?:of\s*)?experience",
        r"(\d+\+?\s*years?)\s*(?:of\s*)?experience",
        r"(\d+\s*(?:-|–|to)\s*\d+\s*yrs?)",
        r"(\d+\+?\s*yrs?)",
    ]

    for pattern in patterns:
        match = re.search(pattern, text_lower)
        if match:
            return match.group(1)

    if any(word in text_lower for word in [
        "fresher",
        "freshers",
        "entry level",
        "entry-level",
        "no experience",
        "graduate trainee",
        "trainee",
        "intern",
    ]):
        return "0-1 Year / Fresher"

    return "Not specified"


def is_strict_fresher_job(title, description, experience):
    title_lower = title.lower()
    text_lower = f"{title} {description}".lower()
    exp_lower = (experience or "").lower()

    disallowed_titles = [
        "senior",
        "sr.",
        "sr ",
        "lead",
        "principal",
        "architect",
        "manager",
        "director",
        "head of",
        "staff ",
        "ii",
        "iii",
        "specialist",
    ]
    if any(word in title_lower for word in disallowed_titles):
        return False

    range_matches = re.findall(
        r"(\d+)\s*(?:-|–|to)\s*(\d+)\s*(?:years?|yrs?)",
        text_lower,
    )
    for min_y, max_y in range_matches:
        if int(min_y) > 1 or int(max_y) > 1:
            return False

    single_matches = re.findall(
        r"(\d+)\+?\s*(?:years?|yrs?)\s*(?:of\s*)?(?:experience|exp)?",
        text_lower,
    )
    for y in single_matches:
        if int(y) > 1:
            return False

    if re.search(r"minimum\s*[2-9]|at\s*least\s*[2-9]", text_lower):
        return False

    if any(word in text_lower for word in [
        "fresher",
        "freshers",
        "0-1",
        "0 to 1",
        "entry level",
        "entry-level",
        "junior",
        "trainee",
        "intern",
        "internship",
        "graduate",
        "no experience",
    ]):
        return True

    return exp_lower in ["not specified", "0-1 year / fresher"]


# --------------------------------------------------
# 6. STRICT IT ROLE VALIDATION (ANY IT ROLE)
# --------------------------------------------------

def is_strict_it_role(title, keyword):
    title_lower = title.lower()
    keyword_lower = (keyword or "").lower().strip()

    non_it_terms = [
        "clinical",
        "data entry",
        "customer support",
        "customer service",
        "sales",
        "business development",
        "bde",
        "bda",
        "telecaller",
        "bpo",
        "voice process",
        "non voice",
        "recruiter",
        "hr ",
        "human resource",
        "accountant",
        "accounting",
        "finance",
        "marketing",
        "seo ",
        "content writer",
        "graphic designer",
        "video editor",
        "receptionist",
        "office admin",
        "coordinator",
        "teacher",
        "faculty",
        "trainer",
    ]
    if any(term in title_lower for term in non_it_terms):
        return False

    core_it_terms = [
        "software",
        "developer",
        "engineer",
        "programmer",
        "full stack",
        "fullstack",
        "frontend",
        "front end",
        "backend",
        "back end",
        "web ",
        "python",
        "django",
        "react",
        "node",
        "javascript",
        "typescript",
        "java",
        "spring",
        "mern",
        "mean",
        "php",
        "laravel",
        "dotnet",
        ".net",
        "c#",
        "flutter",
        "android",
        "ios",
        "mobile app",
        "data analyst",
        "data scientist",
        "machine learning",
        "ai ",
        "artificial intelligence",
        "power bi",
        "tableau",
        "sql",
        "tester",
        "testing",
        "qa ",
        "quality assurance",
        "devops",
        "cloud",
        "aws",
        "azure",
        "sap",
        "salesforce",
        "ui/ux",
        "ui ux",
        "ux designer",
        "ui designer",
        "cyber security",
        "cybersecurity",
        "system admin",
        "network engineer",
        "database",
        "it intern",
        "it trainee",
    ]
    if not any(term in title_lower for term in core_it_terms):
        return False

    specific_role_terms = {
        "python developer": ["python", "django", "flask", "fastapi", "backend", "software"],
        "django developer": ["django", "python", "backend", "full stack"],
        "react developer": ["react", "frontend", "front end", "ui", "javascript", "full stack"],
        "frontend developer": ["frontend", "front end", "react", "angular", "vue", "ui", "web"],
        "backend developer": ["backend", "back end", "python", "django", "node", "java", "api"],
        "full stack developer": ["full stack", "fullstack", "mern", "mean", "software", "web"],
        "mern stack developer": ["mern", "full stack", "fullstack", "react", "node"],
        "java developer": ["java", "spring", "software"],
        "flutter developer": ["flutter", "dart", "mobile", "android", "ios"],
        "data analyst": ["data analyst", "analytics", "bi ", "power bi", "tableau", "sql"],
        "data scientist": ["data scientist", "data science", "machine learning", "ai "],
        "machine learning engineer": ["machine learning", "ml ", "ai ", "data scientist"],
        "ai engineer": ["ai ", "artificial intelligence", "machine learning", "llm", "genai"],
        "software tester": ["tester", "testing", "qa", "quality assurance"],
        "automation tester": ["automation", "selenium", "qa", "tester"],
        "qa engineer": ["qa", "tester", "testing", "quality assurance"],
        "devops engineer": ["devops", "cloud", "aws", "azure", "kubernetes", "docker"],
        "ui ux designer": ["ui", "ux", "product designer"],
        "cyber security engineer": ["cyber", "security", "soc ", "penetration"],
    }

    if keyword_lower in specific_role_terms:
        return any(term in title_lower for term in specific_role_terms[keyword_lower])

    if keyword_lower and keyword_lower != "it jobs":
        tokens = [t for t in re.findall(r"[a-z0-9.+#-]+", keyword_lower) if len(t) >= 2]
        if tokens and not any(t in title_lower for t in tokens):
            return False

    return True


# --------------------------------------------------
# 7. PARSE POSTED DATE & DEADLINE (TODAY / THIS MONTH)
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

    match = re.search(r"(\d+)\s*(day|week|month)s?\s*ago", text)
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
        match = re.search(pattern, description, re.IGNORECASE)
        if match:
            deadline_text = match.group(1)
            for fmt in formats:
                try:
                    return datetime.strptime(deadline_text, fmt).date()
                except ValueError:
                    continue

    return None


def check_job_validity(posted_text, deadline, max_days_old=30):
    today = date.today()
    posted_date = parse_posted_date(posted_text)

    if posted_date and posted_date > today:
        return False, "Invalid posting date"

    if deadline and deadline < today:
        return False, "Expired"

    if posted_date:
        days_old = (today - posted_date).days
        if 0 <= days_old <= max_days_old:
            status = "Active Deadline" if (deadline and deadline >= today) else "Posted This Month"
            return True, status
        return False, "Older Than Allowed Window"

    return False, "Date Not Verified"


# --------------------------------------------------
# 8. FETCH GOOGLE JOBS (WITH CACHE + DATE CHIP)
# --------------------------------------------------

def fetch_google_jobs(
    query_text,
    role_keyword,
    location,
    fresher_only=False,
    date_chip="date_posted:month",
    max_days_old=30,
):
    if not SERPAPI_KEY:
        print("SERPAPI_KEY missing")
        return []

    cache_key = (query_text.lower(), location.lower(), date_chip, fresher_only)
    now = time.time()
    cached = _JOB_CACHE.get(cache_key)
    if cached and (now - cached["ts"]) < CACHE_TTL_SECONDS:
        return cached["jobs"]

    params = {
        "engine": "google_jobs",
        "q": query_text,
        "location": location,
        "chips": date_chip,
        "gl": "in",
        "hl": "en",
        "api_key": SERPAPI_KEY,
    }

    try:
        print(f"Searching jobs: {query_text} | {location} | {date_chip}")

        response = requests.get(
            "https://serpapi.com/search.json",
            params=params,
            timeout=(5, 25),
        )
        response.raise_for_status()
        data = response.json()

        if data.get("error"):
            print("SerpAPI Error:", data["error"])
            return []

        jobs = []
        raw_jobs = data.get("jobs_results", [])
        print(f"Raw jobs received from {location} ({query_text}): {len(raw_jobs)}")

        for item in raw_jobs:
            title = item.get("title", "Not specified")
            company = item.get("company_name", "Not specified")
            job_location = item.get("location", location)
            description = item.get("description", "")

            extensions = item.get("detected_extensions", {})
            posted_date = extensions.get("posted_at", "Not specified")

            experience = extract_experience(description + " " + title)

            if not is_strict_it_role(title, role_keyword):
                continue

            if fresher_only and not is_strict_fresher_job(title, description, experience):
                continue

            deadline = extract_deadline(description)
            valid, status = check_job_validity(posted_date, deadline, max_days_old=max_days_old)
            if not valid:
                continue

            apply_options = item.get("apply_options", [])
            apply_link = None
            apply_source = None

            for option in apply_options:
                link = option.get("link")
                if link and link.startswith("https://"):
                    apply_link = link
                    apply_source = option.get("title", "Application Website")
                    break

            jobs.append({
                "title": title,
                "company": company,
                "location": job_location,
                "experience": "0-1 Year / Fresher" if fresher_only else experience,
                "posted_date": posted_date,
                "deadline": deadline.isoformat() if deadline else "Not specified",
                "deadline_status": "Active" if deadline else "Unknown",
                "job_status": status,
                "description": description[:1200],
                "apply_link": apply_link,
                "apply_source": apply_source,
                "source": item.get("via", "Google Jobs"),
            })

        print(f"Valid jobs found in {location} ({query_text}): {len(jobs)}")
        _JOB_CACHE[cache_key] = {"ts": now, "jobs": jobs}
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
# 9. STREAMING JOB GENERATOR (YIELDS IMMEDIATELY)
# --------------------------------------------------

def iter_jobs(message, max_jobs=40):
    message_lower = message.lower()
    keyword = detect_keyword(message)
    location = detect_location(message)
    fresher_only = is_fresher_request(message)
    date_chip, max_days_old = detect_date_chip(message)
    queries = build_search_queries(message, keyword, fresher_only)

    wants_south_india = any(
        word in message_lower
        for word in ["south india", "south indian", "all south india"]
    )

    kerala_only = ("kerala" in message_lower) or (
        location is not None and is_kerala_location(location)
    )

    if location:
        search_locations = [location]
    elif wants_south_india:
        search_locations = KERALA_CITIES + SOUTH_INDIA_CITIES
    else:
        search_locations = KERALA_CITIES

    tasks = [(q, city) for q in queries for city in search_locations]

    seen = set()
    yielded = 0

    with ThreadPoolExecutor(max_workers=8) as executor:
        future_to_task = {
            executor.submit(
                fetch_google_jobs,
                q_text,
                keyword,
                city,
                fresher_only,
                date_chip,
                max_days_old,
            ): (q_text, city)
            for q_text, city in tasks
        }

        for future in as_completed(future_to_task):
            if yielded >= max_jobs:
                break

            q_text, city = future_to_task[future]
            try:
                results = future.result()
                for job in results:
                    if kerala_only and not is_kerala_location(job.get("location", "")):
                        continue

                    key = (
                        job["title"].lower().strip(),
                        job["company"].lower().strip(),
                        job["location"].lower().strip(),
                    )
                    if key in seen:
                        continue

                    seen.add(key)
                    yielded += 1
                    yield job

                    if yielded >= max_jobs:
                        break
            except Exception as error:
                print(f"Error searching {q_text} in {city}: {error}")


# --------------------------------------------------
# 10. BATCH FALLBACK (FOR LANGCHAIN AGENT)
# --------------------------------------------------

def search_jobs(message):
    unique_jobs = list(iter_jobs(message, max_jobs=40))
    unique_jobs.sort(
        key=lambda job: (
            "kerala" not in job["location"].lower(),
            job["job_status"] != "Active Deadline",
        )
    )
    return unique_jobs[:40]