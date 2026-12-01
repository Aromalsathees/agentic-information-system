import json
import re

from datetime import date
from langchain_core.tools import tool

from .scraper import fetch_all_jobs, fetch_job_details


@tool
def scrap_jobs(message: str) -> str:
    """
    Search real job vacancies from Infopark Kochi Phase 1 and Phase 2.

    Supports job title, skills, company, phase,
    today's jobs, this week's jobs, active jobs and expired jobs.
    """

    try:

        print("Job search started:", message)

        jobs = fetch_all_jobs()

        query = message.lower()

        # Phase filtering
        if "phase 1" in query or "phase-1" in query:

            jobs = [
                job for job in jobs
                if job["phase"] == "Phase 1"
            ]

        elif "phase 2" in query or "phase-2" in query:

            jobs = [
                job for job in jobs
                if job["phase"] == "Phase 2"
            ]

        # Posting date filtering
        if "today" in query:

            jobs = [
                job for job in jobs
                if job["category"] == "TODAY"
            ]

        elif "this week" in query or "this week's" in query:

            jobs = [
                job for job in jobs
                if job["category"] in ["TODAY", "THIS_WEEK"]
            ]

        # Deadline filtering
        if "expired" in query:

            jobs = [
                job for job in jobs
                if job["status"] == "EXPIRED"
            ]

        elif "active" in query:

            jobs = [
                job for job in jobs
                if job["status"] == "ACTIVE"
            ]

        # Extract keywords
        stop_words = {
            "get", "show", "find", "search", "fetch",
            "give", "me", "all", "the", "in", "at",
            "from", "for", "jobs", "job", "vacancies",
            "vacancy", "infopark", "kochi", "today",
            "posted", "this", "week", "phase", "1", "2",
            "active", "expired", "latest", "please",
            "openings", "roles", "role", "list",
            "available", "available", "new"
        }

        keywords = re.findall(r"[a-zA-Z0-9+#.]+", query)

        keywords = [
            word for word in keywords
            if word not in stop_words
        ]

        # Search title, company and description
        if keywords:

            matched_jobs = []

            for job in jobs:

                searchable = " ".join([
                    job.get("title", ""),
                    job.get("company", ""),
                    job.get("description", "")
                ]).lower()

                if any(keyword in searchable for keyword in keywords):
                    matched_jobs.append(job)

            jobs = matched_jobs

        # Return structured results
        result = {
            "success": True,
            "total": len(jobs),
            "jobs": jobs[:30],
            "message": (
                f"Found {len(jobs)} matching jobs."
                if jobs
                else "No matching jobs found."
            )
        }

        print("Matching jobs:", len(jobs))

        return json.dumps(result, ensure_ascii=False)

    except Exception as error:

        print("Job search error:", str(error))

        return json.dumps({
            "success": False,
            "total": 0,
            "jobs": [],
            "message": str(error)
        })


@tool
def get_job_details(job_url: str) -> str:
    """
    Fetch complete details and description of a specific Infopark job.
    Use the job_link returned by scrap_jobs.
    """

    try:

        description = fetch_job_details(job_url)

        if not description:
            return "Job description could not be retrieved."

        return description

    except Exception as error:

        return f"Error fetching job details: {str(error)}"