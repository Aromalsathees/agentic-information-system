from support.job_search import fetch_kerala_jobs

jobs = fetch_kerala_jobs("Python Developer")

for job in jobs:

    print("\n--------------------------")

    print("Title:", job["title"])

    print("Company:", job["company"])

    print("Location:", job["location"])

    print("Experience:", job["experience"])

    print("Posted Date:", job["posted_date"])

    print("Deadline:", job["deadline"])

    print("Status:", job["application_status"])

    print("Source:", job["source"])

    print("Apply:", job["job_link"])

    print("--------------------------")

print("\nTOTAL ACTIVE/RECENT JOBS:", len(jobs))