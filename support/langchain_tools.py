import json
import re

from langchain_core.tools import tool
from .job_search import search_jobs


@tool
def search_it_jobs(message: str) -> str:
    """
    Search recent and currently applicable IT jobs
    in Kerala and South India.

    Use this tool whenever the user asks for:
    - Get jobs
    - IT jobs
    - Fresher jobs
    - Python Developer jobs
    - Django Developer jobs
    - React Developer jobs
    - Backend or Frontend jobs
    - Location-based IT vacancies

    Prioritize Kerala jobs.

    Expand to other South Indian states when needed.

    Include jobs posted within the last 7 days
    or jobs with an active application deadline.

    Exclude expired jobs and old jobs with unknown dates.

    Return job title, company, location, experience,
    posting date, deadline, description and apply link.
    """

    jobs = search_jobs(message)

    result = {
        "total_jobs": len(jobs),
        "search_query": message,
        "jobs": jobs,
    }

    return json.dumps(
        result,
        ensure_ascii=False,
        indent=2
    )














def is_experience_eligible(experience):

    experience = experience.lower().strip()

    if experience == "not specified":
        return False

    if "fresher" in experience or "entry level" in experience:
        return True

    # More than 3 years
    if re.search(r"more than 3|above 3|over 3|3\+", experience):
        return False

    # Extract experience numbers
    numbers = re.findall(r"\d+", experience)

    if not numbers:
        return False

    max_years = max(map(int, numbers))

    return max_years <= 3


@tool
def search_kerala_fresher_jobs(message: str) -> str:
    """
    Search IT job vacancies in Kerala.

    Supports Python, Django, React, Java, MERN,
    Data Analyst, Data Scientist, Full Stack,
    AI/ML and Software Developer jobs.

    Only returns jobs requiring 0 to 3 years of experience.
    Excludes jobs requiring more than 3 years.
    Includes fresher and entry-level opportunities.

    Returns job title, company, location, experience,
    posted date, application deadline, status,
    source and application link.
    """

    try:

        print("Kerala job search started:", message)

        jobs = fetch_kerala_jobs(message)

        # Experience filtering
        filtered_jobs = []

        for job in jobs:

            experience = job.get(
                "experience",
                "Not specified"
            )

            if is_experience_eligible(experience):
                filtered_jobs.append(job)

        result = {
            "success": True,
            "total": len(filtered_jobs),
            "jobs": filtered_jobs,
            "message": (
                f"Found {len(filtered_jobs)} matching jobs "
                "with up to 3 years of experience."
                if filtered_jobs
                else "No matching jobs found."
            )
        }

        print("Eligible jobs:", len(filtered_jobs))

        return json.dumps(result, ensure_ascii=False)

    except Exception as error:

        print("Kerala job search error:", str(error))

        return json.dumps({
            "success": False,
            "total": 0,
            "jobs": [],
            "message": str(error)
        })


        
# import json
# import re

# from datetime import date
# from langchain_core.tools import tool

# # from .scraper import fetch_all_jobs, fetch_job_details
# from .job_search import fetch_kerala_jobs

# import json

# from langchain_core.tools import tool


# @tool
# def search_kerala_fresher_jobs(message: str) -> str:
#     """
#     Search fresher IT jobs in Kerala.
#     Supports Python, Django, React, Java, Mern, Data Analyst, Data Scientist, 
#     Full Stack, AI/ML and Software Developer jobs.
#     """

#     jobs = fetch_kerala_jobs(message)

#     result = {
#         "total": len(jobs),
#         "jobs": jobs
#     }

#     return json.dumps(result, ensure_ascii=False)


# @tool
# def scrap_jobs(message: str) -> str:
#     """
#     Search real job vacancies from Infopark Kochi Phase 1 and Phase 2.

#     Supports job title, skills, company, phase,
#     today's jobs, this week's jobs, active jobs and expired jobs.
#     """

#     try:

#         print("Job search started:", message)

#         jobs = fetch_all_jobs()

#         query = message.lower()

#         # Phase filtering
#         if "phase 1" in query or "phase-1" in query:

#             jobs = [
#                 job for job in jobs
#                 if job["phase"] == "Phase 1"
#             ]

#         elif "phase 2" in query or "phase-2" in query:

#             jobs = [
#                 job for job in jobs
#                 if job["phase"] == "Phase 2"
#             ]

#         # Posting date filtering
#         if "today" in query:

#             jobs = [
#                 job for job in jobs
#                 if job["category"] == "TODAY"
#             ]

#         elif "this week" in query or "this week's" in query:

#             jobs = [
#                 job for job in jobs
#                 if job["category"] in ["TODAY", "THIS_WEEK"]
#             ]

#         # Deadline filtering
#         if "expired" in query:

#             jobs = [
#                 job for job in jobs
#                 if job["status"] == "EXPIRED"
#             ]

#         elif "active" in query:

#             jobs = [
#                 job for job in jobs
#                 if job["status"] == "ACTIVE"
#             ]

#         # Extract keywords
#         stop_words = {
#             "get", "show", "find", "search", "fetch",
#             "give", "me", "all", "the", "in", "at",
#             "from", "for", "jobs", "job", "vacancies",
#             "vacancy", "infopark", "kochi", "today",
#             "posted", "this", "week", "phase", "1", "2",
#             "active", "expired", "latest", "please",
#             "openings", "roles", "role", "list",
#             "available", "available", "new"
#         }

#         keywords = re.findall(r"[a-zA-Z0-9+#.]+", query)

#         keywords = [
#             word for word in keywords
#             if word not in stop_words
#         ]

#         # Search title, company and description
#         if keywords:

#             matched_jobs = []

#             for job in jobs:

#                 searchable = " ".join([
#                     job.get("title", ""),
#                     job.get("company", ""),
#                     job.get("description", "")
#                 ]).lower()

#                 if any(keyword in searchable for keyword in keywords):
#                     matched_jobs.append(job)

#             jobs = matched_jobs

#         # Return structured results
#         result = {
#             "success": True,
#             "total": len(jobs),
#             "jobs": jobs[:30],
#             "message": (
#                 f"Found {len(jobs)} matching jobs."
#                 if jobs
#                 else "No matching jobs found."
#             )
#         }

#         print("Matching jobs:", len(jobs))

#         return json.dumps(result, ensure_ascii=False)

#     except Exception as error:

#         print("Job search error:", str(error))

#         return json.dumps({
#             "success": False,
#             "total": 0,
#             "jobs": [],
#             "message": str(error)
#         })


# @tool
# def get_job_details(job_url: str) -> str:
#     """
#     Fetch complete details and description of a specific Infopark job.
#     Use the job_link returned by scrap_jobs.
#     """

#     try:

#         description = fetch_job_details(job_url)

#         if not description:
#             return "Job description could not be retrieved."

#         return description

#     except Exception as error:

#         return f"Error fetching job details: {str(error)}"