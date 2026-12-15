import os
import json
import gspread

from dotenv import load_dotenv
from langchain_core.tools import tool
from .job_search import search_jobs

load_dotenv()


def get_spreadsheet():
    """Connect to Google Sheets."""
    sheet_id = os.getenv("GOOGLE_SHEET_ID")

    if not sheet_id:
        raise ValueError("GOOGLE_SHEET_ID is missing in .env")

    gc = gspread.service_account(filename="credentials.json")
    return gc.open_by_key(sheet_id)


SHEET_NAME_MAP = {
    "Fee_Collections": "Fee_Collections tab",
    "Expenses": "Expenses tab",
    "Monthly_Summary": "Monthly_Summary tab",
    "Students": "Students tab",
}


@tool
def fetch_google_sheet_data(
    sheet_name: str,
    search_column: str = "",
    search_value: str = "",
) -> str:
    """
    Fetch data from a Google Sheet.

    Args:
        sheet_name: Worksheet tab name.
        search_column: Optional column to filter.
        search_value: Optional value to search.
    """
    try:
        spreadsheet = get_spreadsheet()

        actual_sheet_name = SHEET_NAME_MAP.get(
            sheet_name.strip(),
            sheet_name.strip(),
        )

        worksheet = spreadsheet.worksheet(actual_sheet_name)
        records = worksheet.get_all_records()

        if search_column and search_value:
            records = [
                row
                for row in records
                if str(row.get(search_column, "")).strip().lower()
                == search_value.strip().lower()
            ]

        return json.dumps(records, ensure_ascii=False)

    except Exception as e:
        return json.dumps(
            {
                "error": str(e),
                "sheet_name": sheet_name,
            },
            ensure_ascii=False,
        )


@tool("search_it_jobs")
def search_it_jobs(message: str) -> str:
    """
    Search current IT and software development job openings
    using Google Jobs through SerpAPI.

    Use this tool whenever the user asks about:
    - Fresher jobs
    - Software developer jobs
    - Python developer jobs
    - Django developer jobs
    - React developer jobs
    - Full stack developer jobs
    - IT jobs
    - Entry-level jobs
    - Internship opportunities
    - Jobs in Kerala or South India

    Returns matching job information.
    """
    try:
        jobs = search_jobs(message)
        return json.dumps(
            {
                "total_jobs": len(jobs),
                "search_query": message,
                "jobs": jobs,
            },
            ensure_ascii=False,
        )
    except Exception as error:
        print("Search tool error:", error)
        return json.dumps(
            {
                "total_jobs": 0,
                "search_query": message,
                "jobs": [],
                "error": str(error),
            },
            ensure_ascii=False,
        )



        



# import json
# import re

# from langchain_core.tools import tool
# from .job_search import search_jobs


# # ----------------------------------
# # 16. LANGCHAIN TOOL
# # ----------------------------------


# import os
# import gspread
# import json

# from dotenv import load_dotenv
# from langchain.tools import tool

# load_dotenv()


# def get_spreadsheet():
#     """Connect to Google Sheets."""
#     sheet_id = os.getenv("GOOGLE_SHEET_ID")

#     if not sheet_id:
#         raise ValueError("GOOGLE_SHEET_ID is missing in .env")

#     gc = gspread.service_account(
#         filename="credentials.json"
#     )

#     return gc.open_by_key(sheet_id)


# # Map simple names to actual Google Sheet tab names
# SHEET_NAME_MAP = {
#     "Fee_Collections": "Fee_Collections tab",
#     "Expenses": "Expenses tab",
#     "Monthly_Summary": "Monthly_Summary tab",
#     "Students": "Students tab"
# }


# @tool
# def fetch_google_sheet_data(
#     sheet_name: str,
#     search_column: str = "",
#     search_value: str = ""
# ) -> str:
#     """
#     Fetch data from a Google Sheet.

#     Args:
#         sheet_name: Worksheet tab name.
#         search_column: Optional column to filter.
#         search_value: Optional value to search.
#     """

#     try:
#         spreadsheet = get_spreadsheet()

#         # Convert requested name to actual worksheet name
#         actual_sheet_name = SHEET_NAME_MAP.get(
#             sheet_name.strip(),
#             sheet_name.strip()
#         )

#         worksheet = spreadsheet.worksheet(actual_sheet_name)

#         records = worksheet.get_all_records()

#         # Optional filtering
#         if search_column and search_value:
#             records = [
#                 row for row in records
#                 if str(row.get(search_column, "")).strip().lower()
#                 == search_value.strip().lower()
#             ]

#         return json.dumps(records, ensure_ascii=False)

#     except Exception as e:
#         return json.dumps({
#             "error": str(e),
#             "sheet_name": sheet_name
#         }, ensure_ascii=False)





# @tool("search_it_jobs")
# def search_it_jobs(message: str) -> str:
#     """
#     Search current IT and software development job openings
#     using Google Jobs through SerpAPI.

#     Use this tool whenever the user asks about:
#     - Fresher jobs
#     - Software developer jobs
#     - Python developer jobs
#     - Django developer jobs
#     - React developer jobs
#     - Full stack developer jobs
#     - IT jobs
#     - Entry-level jobs
#     - Internship opportunities
#     - Jobs in Kerala or South India

#     The tool filters jobs based on:
#     - Job title relevance
#     - Fresher experience
#     - Posting date
#     - Application deadline
#     - Requested location

#     Returns matching job information.
#     """

#     jobs = search_jobs(message)

#     import json

#     return json.dumps({
#         "total_jobs": len(jobs),
#         "search_query": message,
#         "jobs": jobs
#     }, ensure_ascii=False)





# def is_experience_eligible(experience):

#     experience = experience.lower().strip()

#     if experience == "not specified":
#         return False

#     if "fresher" in experience or "entry level" in experience:
#         return True

#     # More than 3 years
#     if re.search(r"more than 3|above 3|over 3|3\+", experience):
#         return False

#     # Extract experience numbers
#     numbers = re.findall(r"\d+", experience)

#     if not numbers:
#         return False

#     max_years = max(map(int, numbers))

#     return max_years <= 3


# @tool
# def search_kerala_fresher_jobs(message: str) -> str:
#     """
#     Search IT job vacancies in Kerala.

#     Supports Python, Django, React, Java, MERN,
#     Data Analyst, Data Scientist, Full Stack,
#     AI/ML and Software Developer jobs.

#     Only returns jobs requiring 0 to 3 years of experience.
#     Excludes jobs requiring more than 3 years.
#     Includes fresher and entry-level opportunities.

#     Returns job title, company, location, experience,
#     posted date, application deadline, status,
#     source and application link.
#     """

#     try:

#         print("Kerala job search started:", message)

#         jobs = fetch_kerala_jobs(message)

#         # Experience filtering
#         filtered_jobs = []

#         for job in jobs:

#             experience = job.get(
#                 "experience",
#                 "Not specified"
#             )

#             if is_experience_eligible(experience):
#                 filtered_jobs.append(job)

#         result = {
#             "success": True,
#             "total": len(filtered_jobs),
#             "jobs": filtered_jobs,
#             "message": (
#                 f"Found {len(filtered_jobs)} matching jobs "
#                 "with up to 3 years of experience."
#                 if filtered_jobs
#                 else "No matching jobs found."
#             )
#         }

#         print("Eligible jobs:", len(filtered_jobs))

#         return json.dumps(result, ensure_ascii=False)

#     except Exception as error:

#         print("Kerala job search error:", str(error))

#         return json.dumps({
#             "success": False,
#             "total": 0,
#             "jobs": [],
#             "message": str(error)
#         })



# # INFORMATION_FETCHING_TOOLS 

    